"""Freeze the marginal number of readers per bulletin and vary same-shift overlap."""

import argparse
import csv
from pathlib import Path
import numpy as np

DOSES = [(50, 0, 0, 0), (35, 5, 5, 5), (23, 9, 9, 9), (13, 13, 12, 12)]


def run(
    seed,
    survey=20,
    lag=0,
    crowded=False,
    draw_budget=None,
    doses=DOSES,
    on_outcome=None,
):
    rng = np.random.default_rng(seed)
    tastes = rng.normal(0, 0.3, (200, 4))
    initial = rng.integers(4, size=200)
    if crowded:
        initial[:] = 0
    readers = {}
    paths = {}
    for dose in doses:
        row = np.repeat(np.arange(4), dose)
        assignment = np.concatenate([(row + shift) % 4 for shift in range(4)])
        assert np.array_equal(np.bincount(assignment), [50] * 4)
        readers[dose] = assignment
        paths[dose] = [initial.copy()]
    means = []
    for t in range(80):
        if t % 4 == 0:
            cycle = rng.permutation(4)
        active = np.arange(50) + 50 * cycle[t % 4]
        survey_ids = rng.integers(200, size=(4, draw_budget or survey))[:, :survey]
        noise = rng.gumbel(size=(50, 4))
        cap = np.array([25, 75, 50, 50]) if t >= 40 else np.full(4, 50)
        for dose in doses:
            history = paths[dose]
            pos = history[-1].copy()
            observed = history[max(0, t - lag)]
            if survey:
                sampled = observed[survey_ids]
                seen = np.stack(
                    [(sampled == i).mean(axis=1) * 200 for i in range(4)], axis=1
                )
            else:
                seen = np.tile(np.bincount(observed, minlength=4), (4, 1))
            score = tastes[active] - (seen[readers[dose][active]] / cap) ** 2
            dest = (4 * score + noise).argmax(axis=1)
            pos[active] = dest
            history.append(pos)
            counts = np.bincount(pos, minlength=4)
            utilities = tastes[np.arange(200), pos] - (counts[pos] / cap[pos]) ** 2
            if on_outcome is not None:
                on_outcome(t, dose, active, utilities)
            agreement = np.bincount(dest, minlength=4)
            pair_share = np.dot(agreement, agreement - 1) / (50 * 49)
            means.append(
                (
                    seed,
                    dose[0],
                    t,
                    np.maximum(0, counts - cap).sum() / 200,
                    pair_share,
                    utilities.mean(),
                    utilities.reshape(4, 50).mean(axis=1).min(),
                )
            )
    return means


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--start", type=int, default=8000)
    parser.add_argument("--seeds", type=int, default=256)
    parser.add_argument("--lag", type=int, default=0)
    parser.add_argument("--survey", type=int, default=20)
    parser.add_argument("--crowded", action="store_true")
    args = parser.parse_args()
    with args.output.open("x", newline="") as f:
        w = csv.writer(f)
        w.writerow("seed largest round excess agreement utility worst_shift".split())
        for seed in range(args.start, args.start + args.seeds):
            w.writerows(run(seed, args.survey, args.lag, args.crowded))
