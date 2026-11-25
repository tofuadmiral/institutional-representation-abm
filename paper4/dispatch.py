"""200-team congestion experiment. Run python paper4/dispatch.py --help."""

import argparse
import csv
from pathlib import Path

import numpy as np


def run(
    seed,
    n=200,
    beta=4.0,
    fractions=(1.0, 0.25),
    rounds=80,
    survey=20,
    shock=True,
    labels=("public", "private"),
):
    rng = np.random.default_rng(seed)
    taste = rng.normal(0, 0.30, (n, 4))
    initial = rng.integers(4, size=n)
    results = []
    arms = [(label, f) for label in labels for f in fractions]
    locations = {arm: initial.copy() for arm in arms}
    for t in range(rounds):
        capacity = np.full(4, n / 4)
        if shock and t >= 40:
            capacity[:2] += [-n / 8, n / 8]
        sample = rng.integers(n, size=(n, survey))
        lottery = rng.permutation(n)
        noise = rng.gumbel(size=(n, 4))
        for arm, pos in locations.items():
            label, fraction = arm
            counts = np.bincount(pos, minlength=4)
            seen = counts
            if label != "public":
                if label == "broadcast":
                    draws = sample[:1]
                elif label == "district":
                    draws = sample[(np.arange(n) * 10 // n) * n // 10]
                elif label == "private":
                    draws = sample
                else:
                    raise ValueError(label)
                surveyed = pos[draws]
                seen = np.stack(
                    [(surveyed == depot).sum(axis=1) for depot in range(4)], axis=1
                ) * (n / survey)
            choice = np.argmax(beta * (taste - (seen / capacity) ** 2) + noise, axis=1)
            eligible = lottery[: round(n * fraction)]
            new = pos.copy()
            new[eligible] = choice[eligible]
            after = np.bincount(new, minlength=4)
            moved = new != pos
            departed = moved & (counts[pos] > capacity[pos])
            crossed = (
                departed & (counts[new] <= capacity[new]) & (after[new] > capacity[new])
            )
            results.append(
                (
                    seed,
                    n,
                    beta,
                    label,
                    fraction,
                    t,
                    np.maximum(after - capacity, 0).sum() / n,
                    moved.mean(),
                    departed.sum(),
                    crossed.sum(),
                    *after,
                )
            )
            locations[arm] = new
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--seeds", type=int, default=32)
    parser.add_argument("--agents", type=int, default=200)
    parser.add_argument("--beta", type=float, default=4.0)
    parser.add_argument("--fractions", type=float, nargs="+", default=[1.0, 0.25])
    parser.add_argument("--no-shock", action="store_true")
    parser.add_argument(
        "--reports",
        nargs="+",
        choices=["public", "private", "district", "broadcast"],
        default=["public", "private"],
    )
    parser.add_argument("--survey", type=int, default=20)
    args = parser.parse_args()
    with args.output.open("x", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(
            "seed n beta report fraction round excess turnover departures crossed site0 site1 site2 site3".split()
        )
        for seed in range(args.start, args.start + args.seeds):
            writer.writerows(
                run(
                    seed,
                    args.agents,
                    args.beta,
                    args.fractions,
                    shock=not args.no_shock,
                    survey=args.survey,
                    labels=args.reports,
                )
            )
