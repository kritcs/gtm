"""Round 5 Tier C1, pre-registered in results/round5_preregistration.md (Amendment 6).

In the registered cells, P3 holds if E1 at n=0 gives BO >=0.5 lift and FT <=0.1 lift over L.
P4 holds if E2's BO gain at n=500 is <=0.1 and E1's BO gain at n=500 is >=half its gain at n=20.
P6 holds if at n>=100 LF trails BO by >=0.2 lift on E2 and is within 0.2 lift of BO on E1.
P7 holds if at n=500 on E4 the harms of BO, GE, and PL are <=0.1, <=0.2, and >=0.5 respectively.
K2 triggers if BO, BO-D, BO-H, BO-MIX, and FT differ by at most 0.1 lift in every cell.
Use paired point estimates. This script records results for Claude's scoring.

Usage: OMP_NUM_THREADS=2 .venv/bin/python scripts/round5_tierC1.py --dataset trial --out results/round5_tierC1_trial
"""

from __future__ import annotations

import argparse
import json
import resource
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace

import duckdb
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy.special import logit
from scipy.stats import rankdata
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from fprior.inject import Model, fit_mixture, method_specs  # noqa: E402
from fprior.real_bank import DEFAULT_CSV, HILLSTROM_CSV, load_bank, load_hillstrom, split_pool  # noqa: E402
from fprior.sim_tierB import stated  # noqa: E402

NS = (0, 5, 20, 100, 500)
EXPERTS = ("E1", "E2", "E4", "E5", "E0", "E1sh")
METHODS = ("L", "FT", "BO", "BO-D", "BO-H", "BO-MIX", "BO-R", "FX", "LF", "GE", "PL")
CONTROLS = ("HIST", "POP-SEG", "RARE")
DATASETS = ("trial", "hm", "stack", "bank", "hill")
POOL_CAP = 20_000
FEATURE_CAP = 64
LEVEL_CAP = 20
NUMERIC_CAP = 5
LABEL_DRAWS = 10
EXPERT_DRAWS = 3
SEED = 55061
MISSING = "<missing>"
OTHER = "<other>"


@dataclass(frozen=True)
class Task:
    name: str
    entity: str
    target: str


TASKS = {
    "trial": Task("study-outcome", "nct_id", "outcome"),
    "hm": Task("user-churn", "customer_id", "churn"),
    "stack": Task("user-engagement", "OwnerUserId", "contribution"),
}


@dataclass(frozen=True)
class Relation:
    table: str
    entity: str
    timestamp: str
    numeric: tuple[str, ...] = ()


RELATIONS = {
    "hm": (Relation("transactions", "customer_id", "t_dat", ("price",)),),
    "stack": (
        Relation("posts", "OwnerUserId", "CreationDate"),
        Relation("comments", "UserId", "CreationDate"),
        Relation("votes", "UserId", "CreationDate"),
        Relation("badges", "UserId", "Date"),
    ),
    "trial": tuple(Relation(table, "nct_id", "date") for table in (
        "designs", "sponsors_studies", "conditions_studies", "interventions_studies",
        "facilities_studies", "eligibilities",
    )),
}
TRIAL_CATEGORIES = ("phase", "study_type")
DESIGN_CATEGORIES = ("allocation", "intervention_model", "primary_purpose", "masking")
HM_CATEGORIES = ("FN", "Active", "club_member_status", "fashion_news_frequency")
BANK_CATEGORIES = ("job", "marital", "education", "default", "housing", "loan", "contact", "poutcome")
BANK_NUMERICS = ("age", "campaign", "pdays", "previous", "emp.var.rate", "cons.price.idx",
                 "cons.conf.idx", "euribor3m", "nr.employed")
HILL_CATEGORIES = ("history_segment", "mens", "womens", "zip_code", "newbie", "channel")
HILL_NUMERICS = ("recency", "history")
DETERMINANTS = {"hill": {"history_segment": ("history",)}}


def ident(name):
    return '"' + name.replace('"', '""') + '"'


def parquet(path):
    return "read_parquet('" + str(path).replace("'", "''") + "')"


def aggregate(con, source, relation):
    """Precompute one cumulative record per entity and event timestamp for an inclusive as-of join."""
    if len(relation.numeric) > NUMERIC_CAP:
        raise ValueError("Related table exceeds the registered numeric cap")
    entity, stamp = ident(relation.entity), ident(relation.timestamp)
    daily = ["count(*) AS n_rows"]
    cumulative = ["sum(n_rows) OVER w AS n_events"]
    for i, name in enumerate(relation.numeric):
        column = ident(name)
        daily.extend((f"sum({column}) AS sum_{i}", f"count({column}) AS n_{i}"))
        cumulative.append(f"sum(sum_{i}) OVER w / nullif(sum(n_{i}) OVER w, 0) AS mean_{i}")
    con.execute(f"""
        CREATE TEMP TABLE {ident(relation.table)} AS
        SELECT entity, event_time, {", ".join(cumulative)}
        FROM (
            SELECT {entity} AS entity, {stamp} AS event_time, {", ".join(daily)}
            FROM {source}
            WHERE {entity} IS NOT NULL AND {stamp} IS NOT NULL
                AND {stamp} <= (SELECT max(cutoff) FROM task)
            GROUP BY 1, 2
        )
        WINDOW w AS (PARTITION BY entity ORDER BY event_time ROWS UNBOUNDED PRECEDING)
    """)


def aggregate_join(relation, index):
    alias = f"history_{index}"
    join = (f"ASOF LEFT JOIN {ident(relation.table)} {alias} "
            f"ON q.entity = {alias}.entity AND q.cutoff >= {alias}.event_time")
    name = relation.table
    selected = [
        f"coalesce({alias}.n_events, 0)::DOUBLE AS {ident(name + '.count')}",
        f"epoch(q.cutoff - {alias}.event_time) / 86400 AS {ident(name + '.recency')}",
    ]
    selected.extend(f"{alias}.mean_{i} AS {ident(name + '.mean_' + field)}"
                    for i, field in enumerate(relation.numeric))
    return join, selected


def trial_features(db):
    """Use only the registered Trial fields, with a deterministic representative per descriptor."""
    cols = [f"e.{ident(name)}" for name in (*TRIAL_CATEGORIES, "number_of_arms")]
    joins = [f"LEFT JOIN {parquet(db / 'studies.parquet')} e "
             "ON q.entity = e.nct_id AND e.start_date <= q.cutoff"]
    design = parquet(db / "designs.parquet")
    joins.append(f"""
        LEFT JOIN LATERAL (
            SELECT {", ".join(map(ident, DESIGN_CATEGORIES))}
            FROM {design} r WHERE r.nct_id = q.entity AND r.date <= q.cutoff
            ORDER BY r.date, r.id LIMIT 1
        ) d ON true
    """)
    cols.extend(f"d.{ident(name)}" for name in DESIGN_CATEGORIES)
    for kind, lookup, key, value, name, priority in (
        ("sponsors", "sponsors", "sponsor_id", "agency_class", "sponsor_class",
         "CASE WHEN lower(r.lead_or_collaborator) = 'lead' THEN 0 ELSE 1 END, "),
        ("conditions", "conditions", "condition_id", "mesh_term", "condition_category", ""),
        ("interventions", "interventions", "intervention_id", "mesh_term", "intervention_category", ""),
    ):
        link = parquet(db / f"{kind}_studies.parquet")
        desc = parquet(db / f"{lookup}.parquet")
        joins.append(f"""
            LEFT JOIN LATERAL (
                SELECT a.{ident(value)} AS category
                FROM {link} r JOIN {desc} a USING ({ident(key)})
                WHERE r.nct_id = q.entity AND r.date <= q.cutoff AND a.{ident(value)} IS NOT NULL
                ORDER BY {priority}r.date, r.id LIMIT 1
            ) {kind} ON true
        """)
        cols.append(f"{kind}.category AS {ident(name)}")
    return joins, cols


def source_columns(db, table, kept):
    schema = pq.read_schema(db / f"{table}.parquet")
    return sorted(set(schema.names) - set(kept))


def load_relbench(dataset):
    spec = TASKS[dataset]
    base = ROOT / "data/relbench" / f"rel-{dataset}"
    db = base / "db"
    split_dir = base / "tasks" / spec.name
    split_queries = [
        f"SELECT {ident(spec.entity)} AS entity, timestamp AS cutoff, "
        f"{ident(spec.target)} AS y, {i} AS is_test FROM {parquet(split_dir / (split + '.parquet'))}"
        for i, split in enumerate(("train", "test"))
    ]
    exclusions = {}
    if dataset == "trial":
        joins, selection = trial_features(db)
        candidates = TRIAL_CATEGORIES
        categorical = (*candidates, *DESIGN_CATEGORIES, "sponsor_class", "condition_category",
                       "intervention_category")
        numeric = ("number_of_arms",)
        exclusions["studies"] = source_columns(db, "studies", (*candidates, *numeric, "nct_id", "start_date"))
        exclusions["designs"] = source_columns(db, "designs", (*DESIGN_CATEGORIES, "id", "nct_id", "date"))
        exclusions["tables"] = ["outcome_analyses", "outcomes", "reported_event_totals", "drop_withdrawals"]
    elif dataset == "hm":
        numeric, categorical = ("age",), HM_CATEGORIES
        candidates = categorical
        joins = [f"LEFT JOIN {parquet(db / 'customer.parquet')} e ON q.entity = e.customer_id"]
        selection = [f"e.{ident(name)}" for name in (*categorical, *numeric)]
        exclusions["customer"] = source_columns(db, "customer", (*categorical, *numeric, "customer_id"))
        exclusions["transactions"] = ["article_id", "sales_channel_id"]
        exclusions["tables"] = ["article"]
    else:
        numeric, categorical, candidates = ("account_age_days",), (), ()
        joins = [f"LEFT JOIN {parquet(db / 'users.parquet')} e "
                 "ON q.entity = e.Id AND e.CreationDate <= q.cutoff"]
        selection = ["epoch(q.cutoff - e.CreationDate) / 86400 AS account_age_days"]
        exclusions["users"] = source_columns(db, "users", ("Id", "CreationDate"))
        exclusions["tables"] = ["postLinks", "postHistory"]

    for relation in RELATIONS[dataset]:
        if relation.table not in exclusions:
            kept = (relation.entity, relation.timestamp, *relation.numeric)
            exclusions[relation.table] = source_columns(db, relation.table, kept)
    scratch = ROOT / "runs/round5_tierC1"
    scratch.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="features-", dir=scratch) as temp:
        with duckdb.connect(config={"threads": 2, "memory_limit": "1200MB", "temp_directory": temp}) as con:
            con.execute("CREATE TEMP TABLE task AS " + " UNION ALL ".join(split_queries))
            for index, relation in enumerate(RELATIONS[dataset]):
                aggregate(con, parquet(db / f"{relation.table}.parquet"), relation)
                join, columns = aggregate_join(relation, index)
                joins.append(join)
                selection.extend(columns)
            features = con.execute(
                f'SELECT q.*, {", ".join(selection)} FROM task q {" ".join(joins)} '
                "ORDER BY q.is_test, q.cutoff, q.entity"
            ).df()
            task_sizes = con.execute("SELECT count(*) FROM task GROUP BY is_test ORDER BY is_test").fetchall()
    train_size, test_size = (size for size, in task_sizes)
    if len(features) != train_size + test_size:
        raise ValueError("Feature join changed the task row count")
    train = features.iloc[:train_size].drop(columns="is_test")
    test = features.iloc[train_size:].drop(columns="is_test")
    if train["cutoff"].max() >= test["cutoff"].min():
        raise ValueError("Official training and test cutoffs overlap")
    split = {
        part: {"first_cutoff": str(rows["cutoff"].min().date()),
               "last_cutoff": str(rows["cutoff"].max().date()),
               "n_entities": int(rows["entity"].nunique()),
               "n_cutoffs": int(rows["cutoff"].nunique())}
        for part, rows in (("train", train), ("test", test))
    }
    split["test_entities_seen_in_train"] = int(test["entity"].isin(train["entity"]).sum())
    aggregate_cols = tuple(name for name in features.columns if "." in name)
    return train, test, candidates, categorical, (*numeric, *aggregate_cols), exclusions, split


def load_marketing(dataset):
    if dataset == "bank":
        raw = pd.read_csv(DEFAULT_CSV, sep=";")
        categorical, numeric = BANK_CATEGORIES, BANK_NUMERICS
        pool = load_bank()
        midpoint = len(pool.y) // 2
        train_idx, test_idx = np.arange(midpoint), np.arange(midpoint, len(pool.y))
        y = raw["y"].eq("yes").to_numpy()
        split = {"rule": "chronological halves in source date order", "source_rows_excluded": 0}
    else:
        source = pd.read_csv(HILLSTROM_CSV)
        raw = source.loc[source["segment"].ne("No E-Mail")].reset_index(drop=True)
        categorical, numeric = HILL_CATEGORIES, HILL_NUMERICS
        pool = load_hillstrom()
        train_idx, test_idx = split_pool(pool)
        y = raw["visit"].to_numpy()
        split = {"rule": "same-campaign random halves, split_pool seed 12345",
                 "source_rows_excluded": len(source) - len(raw)}
    np.testing.assert_array_equal(y, pool.y)
    exclusions = {"source": sorted(set(raw.columns) - set(categorical) - set(numeric))}
    frame = raw.loc[:, [*categorical, *numeric]].assign(y=pool.y)
    return (frame.iloc[train_idx], frame.iloc[test_idx], categorical, categorical, numeric,
            exclusions, split)


def category(series):
    # Keep nulls distinct from literal dataset values such as "unknown" and "NONE".
    return series.astype("string").fillna(MISSING)


def candidate_info(train, candidates):
    results = []
    for name in candidates:
        column = category(train[name])
        counts = pd.crosstab(column, train["y"])
        table = counts.to_numpy(dtype=float)
        expected = np.outer(table.sum(axis=1), table.sum(axis=0)) / table.sum()
        dof_factor = min(table.shape) - 1
        value = np.sqrt(np.sum((table - expected) ** 2 / expected) / (table.sum() * dof_factor)) if dof_factor else None
        results.append({"name": name, "levels": len(counts),
                        "cramers_v": float(value) if value is not None else None,
                        "eligible": 3 <= len(counts) <= LEVEL_CAP and value is not None})
    return sorted(results, key=lambda row: (-(row["cramers_v"] or 0.0), row["name"]))


@dataclass
class Feature:
    name: str
    source: str
    values: np.ndarray
    mean: float
    variance: float


def public_features(train, test, categorical, numeric, hidden=None, public=None, determinants=()):
    excluded = {hidden, *determinants}
    columns = []
    for name in categorical:
        if name in excluded:
            continue
        train_cat, test_cat = category(train[name]), category(test[name])
        counts = train_cat.value_counts()
        top = sorted(counts.index, key=lambda level: (-int(counts[level]), level))[:LEVEL_CAP]
        for level in top:
            fraction = int(counts[level]) / len(train)
            columns.append(Feature(f"{name}={level}", name, test_cat.eq(level).to_numpy(dtype=float),
                                   fraction, fraction * (1 - fraction)))
        other = 1 - sum(int(counts[level]) for level in top) / len(train)
        columns.append(Feature(f"{name}={OTHER}", name, (~test_cat.isin(top)).to_numpy(dtype=float),
                               other, other * (1 - other)))
    for name in numeric:
        if name in excluded:
            continue
        x = train[name].to_numpy(dtype=float, na_value=np.nan)
        x = x[np.isfinite(x)]
        mean = float(x.mean()) if len(x) else 0.0
        # Mean imputation leaves zero residual on missing rows, which remain in the variance denominator.
        var = float(np.sum((x - mean) ** 2) / len(train))
        values = test[name].to_numpy(dtype=float, na_value=np.nan).copy()
        values[~np.isfinite(values)] = mean
        columns.append(Feature(name, name, values, mean, var))
    order = sorted(columns, key=lambda col: (col.source != public, -col.variance, col.name))
    kept, dropped = order[:FEATURE_CAP], order[FEATURE_CAP:]
    H = np.column_stack([(col.values - col.mean) / (np.sqrt(col.variance) if col.variance else 1.0)
                         for col in kept])
    return H, kept, dropped


@dataclass
class Dimension:
    codes: np.ndarray
    counts: np.ndarray
    rates: np.ndarray

    def history_scores(self):
        return np.r_[self.rates, 0.5][self.codes]

    def hist_column(self):
        mean = np.average(self.rates, weights=self.counts)
        sd = np.sqrt(np.average((self.rates - mean) ** 2, weights=self.counts))
        return (self.history_scores() - mean) / (sd if sd else 1.0)

    def rare_scores(self):
        return np.r_[self.counts == self.counts.min(), False][self.codes].astype(float)

    def beliefs(self, pool, rho, rng, placebo=False):
        codes = self.codes[pool]
        levels = len(self.rates)
        logits = logit(self.rates)
        known = codes >= 0
        if not known.any():
            return np.zeros(len(pool)), None
        weights = np.bincount(codes[known], minlength=levels) / known.sum()
        scale = np.sqrt(weights @ (logits - weights @ logits) ** 2)
        # Uniform representative codes let stated return every category's value for the placebo,
        # including categories absent from this pool. Restore its pool-weighted scale afterwards.
        categories = np.arange(levels)
        market = SimpleNamespace(eff={"segment": logits}, cat={"segment": categories})
        values = stated(market, "segment", rho, rng) * (scale / logits.std())
        shuffled = rng.permutation(values) if placebo else None

        def expand(category_values):
            result = np.zeros(len(pool))
            result[known] = category_values[codes[known]] - weights @ category_values
            return result

        return expand(values), expand(shuffled) if placebo else None


def dimension(train, test, name):
    if name is None:
        return None
    groups = train["y"].groupby(category(train[name])).agg(["count", "sum"])
    rates = ((groups["sum"] + 1) / (groups["count"] + 2)).to_numpy()
    return Dimension(groups.index.get_indexer(category(test[name])), groups["count"].to_numpy(), rates)


@dataclass(frozen=True)
class TrainingFeatures:
    H: np.ndarray
    y: np.ndarray
    raw_test: np.ndarray


def prepare(dataset, *, training_rows=None):
    loader = load_relbench if dataset in TASKS else load_marketing
    train, test, candidates, categorical, numeric, exclusions, split = loader(dataset)
    if not train["y"].isin([0, 1]).all() or not test["y"].isin([0, 1]).all():
        raise ValueError("Expected realised binary outcomes")
    info = candidate_info(train, candidates)
    eligible = [row["name"] for row in info if row["eligible"]]
    hidden = eligible[0] if eligible else None
    determinants = DETERMINANTS.get(dataset, {}).get(hidden, ())
    public = next((name for name in eligible[1:] if name not in determinants), None)
    selected = train.iloc[training_rows(len(train))] if training_rows is not None else None
    to_encode = pd.concat((test, selected), ignore_index=True) if selected is not None else test
    H, kept, dropped = public_features(train, to_encode, categorical, numeric, hidden, public, determinants)
    private_dim, public_dim = (dimension(train, test, name) for name in (hidden, public))
    for dim in (private_dim, public_dim):
        if dim is not None and np.ptp(dim.rates) == 0:
            raise ValueError("Constant empirical logits cannot be corrupted to the registered reliability")
    split.update(train_rows=len(train), train_pos=int(train["y"].sum()),
                 test_rows=len(test), test_pos=int(test["y"].sum()))
    metadata = {
        "split": split, "candidate_attributes": info, "hidden": hidden, "public": public,
        "hidden_determinants_removed": list(determinants),
        "excluded_source_columns": exclusions, "public_categoricals": [col for col in categorical
            if col not in {hidden, *determinants}], "public_numerics": [col for col in numeric
            if col not in {hidden, *determinants}], "d": H.shape[1],
        "retained_columns": [col.name for col in kept], "dropped_columns": [col.name for col in dropped],
        "train_constant_columns": [col.name for col in kept if col.variance == 0],
        "test_unseen_hidden_rows": int((private_dim.codes < 0).sum()) if private_dim else 0,
        "test_unseen_public_rows": int((public_dim.codes < 0).sum()) if public_dim else 0,
        "test_missing_numeric_rows": {name: int(test[name].isna().sum()) for name in numeric},
        "test_pool_cap": POOL_CAP if dataset in {"hm", "stack"} else None,
    }
    result = (H[:len(test)], test["y"].to_numpy(dtype=float), private_dim, public_dim, metadata)
    if selected is None:
        return result
    return (*result, TrainingFeatures(H[len(test):], selected["y"].to_numpy(dtype=float),
                                      np.column_stack([col.values[:len(test)] for col in kept])))


def label_model(H, intercept):
    Z = np.column_stack((np.ones(len(H)), H))
    return [(1.0, Model(Z, np.r_[intercept, np.zeros(H.shape[1])],
                        np.diag(np.r_[1.5**2, np.full(H.shape[1], 1 / H.shape[1])])))]


def measure(scores, y, tie_order, k):
    if not np.isfinite(scores).all():
        raise ValueError("Nonfinite predictive probability or control score")
    n_pos = int(y.sum())
    n_neg = len(y) - n_pos
    top = np.lexsort((tie_order, -scores))[:k]
    ranks = rankdata(scores)
    lift = float(y[top].mean() / y.mean()) if n_pos else None
    auroc = float((ranks[y == 1].sum() - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg)) if n_pos and n_neg else None
    boundary = scores[top[-1]]
    return {"lift": lift, "auroc": auroc, "n_unique_scores": int(np.unique(scores).size),
            "n_at_top_k_boundary": int(np.count_nonzero(scores == boundary))}


def draw_pool(dataset, n_rows, pool_size, label_draw):
    rng = np.random.default_rng([SEED, DATASETS.index(dataset), label_draw])
    pool = np.sort(rng.choice(n_rows, pool_size, replace=False)) if pool_size < n_rows else np.arange(pool_size)
    return pool, rng.permutation(pool_size), rng.permutation(pool_size)


def draw_experts(dataset, hidden, public, pool, label_draw, expert_draw):
    rng = np.random.default_rng([SEED, DATASETS.index(dataset), label_draw, expert_draw, 1])
    experts = {}
    if hidden:
        h_good, h_sh = hidden.beliefs(pool, 0.9, rng, placebo=True)
        experts.update(E1=[h_good], E1sh=[h_sh], E4=[hidden.beliefs(pool, -0.5, rng)[0]],
                       E0=[hidden.beliefs(pool, 0.0, rng)[0]])
    if public:
        experts["E2"] = [public.beliefs(pool, 0.9, rng)[0]]
        if hidden:
            experts["E5"] = [h_good, public.beliefs(pool, -0.5, rng)[0]]
    return experts


def slice_draw(dataset, label_draw, label_order, y, cap):
    for n in NS:
        idx, eval_idx = np.sort(label_order[:n]), np.sort(label_order[n:])
        y_eval, y_label = y[eval_idx], y[idx]
        n_eval = len(eval_idx)
        k = max(1, n_eval // 100) if cap else min(100, n_eval)
        common = dict(dataset=dataset, n=n, label_draw=label_draw, n_eval=n_eval, k=k,
                      n_pos_labelled=int(y_label.sum()), n_pos_eval=int(y_eval.sum()),
                      lift_ceiling=float(min(k, y_eval.sum()) / k / y_eval.mean()) if y_eval.any() else None)
        yield idx, eval_idx, y_label, common


def run(dataset, *, label_draws=range(LABEL_DRAWS)):
    H, outcome, hidden, public, metadata = prepare(dataset)
    split = metadata["split"]
    intercept = logit(split["train_pos"] / split["train_rows"])
    cap = metadata["test_pool_cap"]
    pool_size = min(cap, len(outcome)) if cap else len(outcome)
    if pool_size <= max(NS):
        raise ValueError("The evaluation pool cannot support n=500 plus an evaluation remainder")
    print(json.dumps({"dataset": dataset, "prepared": metadata}), flush=True)
    rows = []
    for label_draw in label_draws:
        pool, label_order, tie_order = draw_pool(dataset, len(outcome), pool_size, label_draw)
        y, X = outcome[pool], H[pool]
        base = label_model(X, intercept)
        baseline = {}
        hist = label_model(np.column_stack((X, public.hist_column()[pool])), intercept) if public else None
        pop = public.history_scores()[pool] if public else None
        rare = hidden.rare_scores()[pool] if hidden else None

        def eval_score(scores, eval_idx, k):
            return measure(scores[eval_idx], y[eval_idx], tie_order[eval_idx], k)

        for idx, eval_idx, y_label, common in slice_draw(dataset, label_draw, label_order, y, cap):
            k = common["k"]
            baseline[common["n"]] = (idx, eval_idx, y_label, common, {
                "L": eval_score(fit_mixture(base, idx, y_label)[0], eval_idx, k),
                **({"HIST": eval_score(fit_mixture(hist, idx, y_label)[0], eval_idx, k),
                    "POP-SEG": eval_score(pop, eval_idx, k)}
                   if public else {}),
                **({"RARE": eval_score(rare, eval_idx, k)} if hidden else {}),
            })

        for expert_draw in range(EXPERT_DRAWS):
            experts = draw_experts(dataset, hidden, public, pool, label_draw, expert_draw)

            for expert in tuple(name for name in EXPERTS if name in experts) or ("none",):
                specs = method_specs(X, experts[expert], 1 / X.shape[1], (intercept, 1.5),
                                     names=METHODS) if expert in experts else {}
                for n in NS:
                    idx, eval_idx, y_label, common, controls = baseline[n]
                    scores = {"L": controls["L"]}
                    for name in METHODS[1:]:
                        if name in specs:
                            scores[name] = eval_score(fit_mixture(specs[name], idx, y_label)[0],
                                                      eval_idx, common["k"])
                    for name in CONTROLS:
                        if name in controls and (name != "HIST" or expert in {"E2", "E5"}):
                            scores[name] = controls[name]
                    rows.extend(dict(common, expert=expert, expert_draw=expert_draw, method=name, **metric)
                                for name, metric in scores.items())
        print(f"{dataset}: finished label draw {label_draw + 1}/{LABEL_DRAWS}", flush=True)
    return dict(metadata=metadata, rows=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", choices=DATASETS, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    start = time.monotonic()
    with threadpool_limits(limits=2):
        result = run(args.dataset)
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    peak_bytes = peak if sys.platform == "darwin" else peak * 1024
    result.update(dataset=args.dataset, runtime_seconds=time.monotonic() - start,
                  peak_rss_bytes=peak_bytes, seed=SEED)
    out = args.out if args.out.suffix == ".json" else args.out.with_suffix(".json")
    temp = out.with_suffix(".json.tmp")
    temp.write_text(json.dumps(result, allow_nan=False) + "\n")
    temp.replace(out)
    print(f"{out}: {len(result['rows'])} rows, {result['runtime_seconds']:.2f}s, "
          f"{peak_bytes / 2**30:.2f} GiB RSS", flush=True)


if __name__ == "__main__":
    main()
