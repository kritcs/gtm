"""Deterministic, ratings-only features for a single prediction origin."""

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix


def _collaborative(u, i, ratings, user_mean, user_prior, qu, qi, shape):
    """Score queried users in blocks, retaining only their user-user cosines."""
    scores = np.zeros((4, len(qu)))
    scores[3] = user_prior[qu]
    if not len(u) or not len(qu):
        return scores

    # Repeated ratings are one edge for similarity, with average stars for
    # prediction. CSR and CSC share the same sorted edge order within each row
    # and column respectively when built from the same unique coordinates.
    edges = csr_matrix((np.ones(len(u)), (u, i)), shape=shape)
    stars = csr_matrix((ratings, (u, i)), shape=shape)
    stars.data /= edges.data
    stars = stars.tocsc()
    stars.data -= user_mean[stars.indices]
    degree = np.diff(stars.indptr)
    # Discount ubiquitous movies. Two users' dot product gets 1/sqrt(d)
    # per common movie of degree d, before L2 normalization.
    edges.data[:] = degree[edges.indices] ** -0.25
    norms = np.sqrt(np.asarray(edges.multiply(edges).sum(axis=1)).ravel())
    edges.data /= np.repeat(norms, np.diff(edges.indptr))
    transpose = edges.T.tocsr()

    order = np.argsort(qu, kind="stable")
    users, starts = np.unique(qu[order], return_index=True)
    groups = np.split(order, starts[1:])
    k = min(50, np.count_nonzero(norms))
    for first in range(0, len(users), 128):
        block = users[first:first + 128]
        similarities = (edges[block] @ transpose).toarray()
        for user, sim, rows in zip(block, similarities, groups[first:first + len(block)]):
            sim[user] = 0.0
            # Stable ties by sorted string ID. Zero-weight neighbors contribute
            # nothing even if fewer than k users have shared movies.
            top = np.argsort(-sim, kind="stable")[:k]
            local = np.zeros_like(sim)
            local[top] = sim[top]
            total = local.sum()
            if total == 0:
                continue
            for row in rows:
                movie = qi[row]
                start, end = stars.indptr[movie:movie + 2]
                raters = stars.indices[start:end]
                weights = sim[raters]
                mass = weights.sum()
                scores[0, row] = mass
                scores[1, row] = weights.max(initial=0)
                scores[2, row] = local[raters].sum() / total
                # One unit of cosine mass as a zero-residual prior.
                scores[3, row] += weights @ stars.data[start:end] / (mass + 1)
    return scores


def graph_features(history, queries, cutoff):
    """Return features aligned positionally to queries, including duplicate indices.

    Caller supplies eligible respondents' rating events (string u/i, epoch
    seconds t, finite stars r), novel u/i pairs and one epoch-second cutoff.
    Only events strictly before cutoff contribute. The query set supplies no
    counts. Unknown entities have zero counts and span, -1 recency, and pooled
    stars (3.0 for empty history). Each shrunk mean adds ten pooled ratings.
    """
    past = history.loc[history["t"] < cutoff, ["u", "i", "t", "r"]]
    times = past["t"].to_numpy(dtype=float)
    ratings = past["r"].to_numpy(dtype=float)
    pooled = ratings.mean() if len(ratings) else 3.0
    recent = times >= cutoff - 28 * 86400
    result = {}

    def summarize(key):
        ids, labels = pd.factorize(past[key], sort=True)
        # One extra index represents every unseen ID for this endpoint.
        size = len(labels) + 1
        query = labels.get_indexer(queries[key])
        query[query == -1] = size - 1
        count = np.bincount(ids, minlength=size)
        sums = np.bincount(ids, weights=ratings, minlength=size)
        mean = np.divide(sums, count, out=np.full(size, pooled), where=count > 0)
        prior = (sums + 10 * pooled) / (count + 10)
        first = np.full(size, float(cutoff))
        last = np.full(size, -np.inf)
        np.minimum.at(first, ids, times)
        np.maximum.at(last, ids, times)
        last[count == 0] = cutoff
        prefix = f"g_{key}_"
        result[prefix + "count"] = count[query]
        result[prefix + "count28"] = np.bincount(ids[recent], minlength=size)[query]
        result[prefix + "recency_days"] = np.where(count > 0, (cutoff - last) / 86400, -1)[query]
        result[prefix + "span_days"] = ((last - first) / 86400)[query]
        result[prefix + "mean"] = mean[query]
        result[prefix + "shrunk"] = prior[query]
        return ids, query, mean, prior

    u, qu, mean, prior = summarize("u")
    i, qi, movie_mean, _ = summarize("i")
    scores = _collaborative(u, i, ratings, mean, prior, qu, qi, (len(mean), len(movie_mean)))
    for name, values in zip(("mass", "max", "top50", "stars"), scores):
        result["g_cf_" + name] = values
    return pd.DataFrame(result, index=queries.index, dtype=float)
