"""Independent mechanism audit at equal depot load, before repeated interaction."""

import csv
from argparse import ArgumentParser
from pathlib import Path
import numpy as np
from overlap import DOSES


def action(rng, report):
    taste = rng.normal(0, 0.3, report.shape)
    noise = rng.gumbel(size=report.shape)
    return (4 * (taste - (report / 5.0) ** 2) + noise).argmax(axis=-1) == 0


def measure():
    rng = np.random.default_rng(91006)
    estimate = rng.multinomial(20, [0.25] * 4, size=500000)
    first = action(rng, estimate)
    second = action(rng, estimate)
    cov = np.mean((first - 0.25) * (second - 0.25))
    # Independently draw complete one-step panels to check the variance calculation.
    for dose in DOSES:
        counts = []
        reader = np.repeat(np.arange(4), dose)
        for _ in range(100):
            reports = rng.multinomial(20, [0.25] * 4, size=(500, 4))
            counts.extend(action(rng, reports[:, reader, :]).sum(axis=1))
        pairs = sum(m * (m - 1) for m in dose)
        yield (
            dose[0],
            pairs / (50 * 49),
            cov,
            50 * 0.25 * 0.75 + pairs * cov,
            np.var(counts, ddof=1),
            np.mean(counts),
        )


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with args.output.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "largest",
                "elig_pair_same_report",
                "pair_covariance",
                "predicted_variance",
                "measured_variance",
                "mean_arrivals",
            ]
        )
        w.writerows(measure())
