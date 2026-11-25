"""Trust learning using only the realized load at one's own destination."""

import argparse
import csv
from pathlib import Path
import numpy as np


def run(seed, fixed_trust=None):
    rng = np.random.default_rng(seed)
    tastes = rng.normal(0, 0.3, (200, 4))
    initial = rng.integers(4, size=200)
    arms = [
        (learning, layout, draws)
        for learning in ([False, True] if fixed_trust is None else [False])
        for layout in ["nested", "crossed"]
        for draws in [20, 100]
    ]
    locations = {arm: initial.copy() for arm in arms}
    trust = {
        arm: np.full(200, 1.0 if fixed_trust is None else fixed_trust) for arm in arms
    }
    for t in range(160):
        if t % 4 == 0:
            order = rng.permutation(4)
        active = order[t % 4] * 50 + np.arange(50)
        sample = rng.integers(200, size=(4, 100))
        noise = rng.gumbel(size=(50, 4))
        cap = np.full(4, 50) if t < 80 else np.array([25, 75, 50, 50])
        for arm in arms:
            learn, layout, draws = arm
            pos = locations[arm]
            report_ids = active // 50 if layout == "nested" else active % 4
            sampled = pos[sample[:, :draws]]
            ratios = np.stack(
                [(sampled == k).mean(axis=1) * 200 / cap[k] for k in range(4)], axis=1
            )
            features = ratios[report_ids] - 1
            predicted = 1 + trust[arm][active, None] * features
            predicted = np.maximum(0, predicted)
            dest = (4 * (tastes[active] - predicted**2) + noise).argmax(axis=1)
            pos[active] = dest
            counts = np.bincount(pos, minlength=4)
            observed = counts[dest] / cap[dest]
            index = np.arange(len(active)), dest
            if learn:
                correction = (
                    0.20
                    * features[index]
                    * (observed - predicted[index])
                    / (1 + features[index] ** 2)
                )
                trust[arm][active] = np.clip(trust[arm][active] + correction, 0, 1.5)
            yield (
                seed,
                learn,
                layout,
                draws,
                t,
                np.maximum(0, counts - cap).sum() / 200,
                trust[arm].mean(),
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with args.output.open("x", newline="") as f:
        w = csv.writer(f)
        w.writerow("seed learn layout draws round excess trust".split())
        for seed in range(12000, 12128):
            w.writerows(run(seed))
