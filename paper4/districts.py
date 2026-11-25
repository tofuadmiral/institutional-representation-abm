"""Information districts crossed with decision shifts; paired paths and controls."""

import argparse
import csv
from pathlib import Path
import numpy as np


def simulate(
    seed, responsiveness=4.0, cost_power=2.0, friction=0.0, forecast=0.0, n=200
):
    if n % 4:
        raise ValueError("Four equal shifts required")
    rng = np.random.default_rng(seed)
    taste = rng.normal(0, 0.30, (n, 4))
    ids = np.arange(n)
    shift = ids // (n // 4)
    report_group = {"nested": shift, "crossed": ids % 4}
    initial = rng.integers(4, size=n)
    positions = {
        (source, layout): initial.copy()
        for source in ("four", "one", "individual")
        for layout in report_group
    }
    results = []
    for t in range(80):
        cap = n * (
            np.array([0.125, 0.375, 0.25, 0.25]) if t >= 40 else np.full(4, 0.25)
        )
        eligible = np.flatnonzero(shift == rng.integers(4))
        sample = rng.integers(n, size=(n, 20))
        noise = rng.gumbel(size=(n, 4))
        for (source, layout), pos in positions.items():
            board = report_group[layout][eligible]
            if source == "one":
                board = np.zeros_like(eligible)
            elif source == "individual":
                board = eligible
            sampled = pos[sample[board]]
            seen = np.stack([(sampled == k).mean(axis=1) * n for k in range(4)], axis=1)
            # Sophisticated baseline: predict the other active teams' choices
            # from the same signal, averaging over unknown tastes and response noise.
            if forecast:
                logits = -responsiveness * (seen / cap) ** cost_power
                weights = np.exp(logits - logits.max(axis=1, keepdims=True))
                forecast_counts = 0.75 * seen + len(eligible) * weights / weights.sum(
                    axis=1, keepdims=True
                )
                seen = (1 - forecast) * seen + forecast * forecast_counts
            prev = pos[eligible].copy()
            score = (
                taste[eligible]
                - (seen / cap) ** cost_power
                + friction * (prev[:, None] == np.arange(4))
            )
            dest = (responsiveness * score + noise[eligible]).argmax(axis=1)
            pos[eligible] = dest
            counts = np.bincount(pos, minlength=4)
            excess = np.maximum(0, counts - cap).sum() / n
            destinations = np.bincount(dest, minlength=4)
            # Probability two distinct eligible agents select the same destination.
            agreement = (destinations * (destinations - 1)).sum() / (
                len(dest) * (len(dest) - 1)
            )
            results.append(
                (
                    seed,
                    source,
                    layout,
                    t,
                    excess,
                    np.sum(prev != dest) / n,
                    agreement,
                    *counts,
                )
            )
        for control in ("one", "individual"):
            assert np.array_equal(
                positions[control, "nested"], positions[control, "crossed"]
            )
    return results


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("output", type=Path)
    ap.add_argument("--start", type=int, default=6000)
    ap.add_argument("--seeds", type=int, default=128)
    ap.add_argument("--power", type=float, default=2.0)
    ap.add_argument("--friction", type=float, default=0.0)
    ap.add_argument("--forecast", type=float, default=0.0)
    args = ap.parse_args()
    with args.output.open("x", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            "seed source layout round excess turnover agreement site0 site1 site2 site3".split()
        )
        for seed in range(args.start, args.start + args.seeds):
            w.writerows(
                simulate(
                    seed,
                    cost_power=args.power,
                    friction=args.friction,
                    forecast=args.forecast,
                )
            )
