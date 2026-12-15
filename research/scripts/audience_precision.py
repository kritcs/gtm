"""Prospective sensitivity, fixed before scoring. One answer changes 20 slots.

P1 tower joint detection below 50% at 60% accuracy at 728 answers
in both dependence models. P2 tower joint detection below 80% at
70% at 728 in both models. P3 at 50%, maximum joint detection and
maximum shuffle rejection each <= .08 over both sources, all sizes and
models. Each prediction fails if any listed condition fails. Flag an
individual fixed-policy test if its rejection exceeds .08 when its
population contrast is nonpositive. No retuning. See results/audience_sprint.md.
"""
import argparse

import numpy as np
import pandas as pd
from scipy.stats import t

SIZES = (100, 300, 728, 1500)
ACCURACY = (40, 50, 60, 70)
TRIALS = 4000
SEED = 91372


def validate(frame):
    fields = "date product source W L old offer discordant gain_possible".split()
    if frame[fields].isna().any().any() or frame.duplicated(["source", "product"]).any():
        raise ValueError("missing field or repeated launch")
    counts = frame[fields[3:]].to_numpy(dtype=float)
    if not ((counts >= 0) & (counts <= 20) & (counts == np.floor(counts))).all():
        raise ValueError("invalid slot counts")
    if not ((frame.offer - frame.old == frame.W - frame.L)
            & (frame.W <= frame.offer) & (frame.L <= frame.old)
            & (frame.W + frame.old <= 20)
            & (frame.discordant == (frame.W + frame.L > 0))
            & (frame.gain_possible == (frame.W > 0))).all():
        raise ValueError("inconsistent pair accounting")


def draw_blocks(frame, rng, shape):
    """Draw origin proportional to launches, then four launches iid within origin."""
    groups = list(frame.groupby("date", sort=True))
    sizes = np.array([len(group) for _, group in groups])
    origins = rng.choice(len(groups), size=shape, p=sizes / sizes.sum())
    offsets = sizes.cumsum() - sizes
    values = np.concatenate([(g.offer - g.old).to_numpy() for _, g in groups])
    indices = rng.integers(sizes[origins][..., None], size=(*shape, 4))
    return values[offsets[origins][..., None] + indices]


def contrasts(delta, correct, tie_replace):
    """Per block, compare to keep, replace and exact average shuffled answer."""
    replace = np.where(delta == 0, tie_replace, correct == (delta > 0))
    gain = (delta * replace).sum(axis=-1)
    total = delta.sum(axis=-1)
    shuffled = total * replace.mean(axis=-1)
    return np.stack([gain, gain - total, gain - shuffled], axis=-1)


def reject(scores, cutoff):
    # trials x independent blocks x comparators. Require observed variation.
    sd = scores.std(axis=1, ddof=1)
    return (sd > 0) & (scores.mean(axis=1) > cutoff * sd / np.sqrt(scores.shape[1]))


def simulate(frame, n, rng, trials=TRIALS):
    if n < 8 or n % 4 or trials < 1:
        raise ValueError("need >=2 whole blocks and positive trial count")
    blocks = n // 4
    cutoff = t.ppf(.95, blocks - 1)
    totals = {(p, shared): np.zeros(4, dtype=int) for p in ACCURACY for shared in (False, True)}
    for start in range(0, trials, 128):
        shape = (min(128, trials - start), blocks)
        delta = draw_blocks(frame, rng, shape)
        uniforms = rng.random(delta.shape)
        ties = rng.random(delta.shape) < .5
        for (p, shared), counts in totals.items():
            correct = (uniforms[..., :1] if shared else uniforms) < p / 100
            passed = reject(contrasts(delta, correct, ties), cutoff)
            counts[:3] += passed.sum(axis=0)
            counts[3] += passed.all(axis=1).sum()
    return {key: value / trials for key, value in totals.items()}


def report(frame):
    validate(frame)
    print("|source|launches|businesses|shared errors|accuracy %|keep|replace|shuffle|joint|flag|")
    print("|---|---:|---:|---|---:|---:|---:|---:|---:|---|")
    for source_id, source in enumerate(("tower", "nearby")):
        group = frame.loc[frame.source == source].sort_values(["date", "product"])
        if len(group) != 728:
            raise ValueError(f"expected 728 launches for {source}")
        delta = (group.offer - group.old).to_numpy()
        g, h = delta.clip(min=0).sum(), (-delta).clip(min=0).sum()
        for n in SIZES:
            rates = simulate(group, n, np.random.default_rng([SEED, source_id, n]))
            for (p, shared), row in rates.items():
                value = p * (g + h)
                nulls = [value <= 100*h, value <= 100*g, p <= 50, value <= 100*max(g, h)]
                flags = [name for name, null, rate in zip(
                    ("keep", "replace", "shuffle", "joint"), nulls, row
                ) if null and rate > .08]
                cells = [source, n, n//4 if shared else n, "yes" if shared else "no", p,
                         *(f"{rate:.5f}" for rate in row), ", ".join(flags)]
                print("|" + "|".join(map(str, cells)) + "|")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pairs")
    report(pd.read_csv(parser.parse_args().pairs))
