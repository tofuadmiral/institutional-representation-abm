"""Holdout on an eight-depot ring, with and without local access rights."""

import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from dose_readout import describe


def run(seed):
    rng = np.random.default_rng(seed)
    home = rng.permutation(np.repeat(np.arange(8), 25))
    tastes = rng.normal(0, 0.30, (200, 8))
    distance = abs(home[:, None] - np.arange(8))
    distance = np.minimum(distance, 8 - distance)
    arms = [
        (rule, layout, s)
        for rule in ["global", "local", "travel"]
        for layout in ["nested", "crossed"]
        for s in [40, 200]
    ]
    locations = {a: home.copy() for a in arms}
    metrics = {a: [] for a in arms}
    for t in range(80):
        if t % 4 == 0:
            shifts = rng.permutation(4)
        eligible = 50 * shifts[t % 4] + np.arange(50)
        sample = rng.integers(200, size=(4, 200))
        noise = rng.gumbel(size=(50, 8))
        cap = np.full(8, 25) if t < 40 else np.array([15, 35, 25, 25, 25, 25, 25, 25])
        for arm in arms:
            rule, layout, s = arm
            pos = locations[arm]
            inputs = pos[sample[:, :s]]
            survey = np.stack([np.bincount(x, minlength=8) * 200 / s for x in inputs])
            group = eligible // 50 if layout == "nested" else eligible % 4
            base = tastes[eligible] - (survey[group] / cap) ** 2
            if rule == "travel":
                base -= 0.35 * distance[eligible]
            score = 4 * base + noise
            if rule != "global":
                score[distance[eligible] > 1] = -np.inf
            dest = score.argmax(axis=1)
            pos[eligible] = dest
            counts = np.bincount(pos, minlength=8)
            if t >= 40:
                ids = np.arange(200)
                trips = distance[ids, pos]
                utility = tastes[ids, pos] - (counts[pos] / cap[pos]) ** 2
                if rule == "travel":
                    utility -= 0.35 * trips
                if rule != "global":
                    assert trips.max() <= 1
                arrivals = np.bincount(dest, minlength=8)
                metrics[arm].append(
                    [
                        np.maximum(0, counts - cap).sum() / 200,
                        np.dot(arrivals, arrivals - 1) / (50 * 49),
                        trips.mean(),
                        utility.mean(),
                    ]
                )
    for arm in arms:
        yield seed, *arm, *np.mean(metrics[arm], axis=0)


def evaluate(output):
    data = pd.DataFrame(
        [r for seed in range(18000, 18128) for r in run(seed)],
        columns="seed rule layout draws excess agreement distance utility".split(),
    )
    data.to_csv(
        output / "spatial-worlds.csv.gz",
        index=False,
        compression={"method": "gzip", "mtime": 0},
    )
    rows = []
    for (rule, layout), g in data.groupby(["rule", "layout"]):
        v = g.pivot(index="seed", columns="draws", values="excess")
        rows.append(
            (rule, layout, v[40].mean(), v[200].mean(), *describe(v[200] - v[40]))
        )
    pd.DataFrame(
        rows, columns="rule layout mean40 mean200 n difference low high".split()
    ).to_csv(output / "spatial-contrasts.csv", index=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    evaluate(output)
