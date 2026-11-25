"""Who benefits when only one quarter of agents can recalibrate their trust?"""

import argparse
from pathlib import Path
import pandas as pd
import numpy as np
from dose_readout import describe


def run(seed):
    rng = np.random.default_rng(seed)
    design_rng = np.random.default_rng([seed, 451])
    ids = np.arange(200)
    tastes = rng.normal(0, 0.3, (200, 4))
    initial = rng.integers(4, size=200)
    single = ids // 50 == design_rng.integers(4)
    spread = np.zeros(200, dtype=bool)
    for shift, slots in enumerate(design_rng.permutation([12, 12, 13, 13])):
        spread[shift * 50 + design_rng.choice(50, size=slots, replace=False)] = True
    assert spread.sum() == single.sum() == 50
    sentinel = ~(single | spread)
    masks = {
        "none": np.zeros(200, dtype=bool),
        "concentrated": single,
        "spread": spread,
    }
    arms = [
        (policy, layout, size)
        for policy in masks
        for layout in ["nested", "crossed"]
        for size in [20, 100]
    ]
    state = {a: (initial.copy(), np.ones(200)) for a in arms}
    metrics = {a: [] for a in arms}
    for t in range(160):
        if t % 4 == 0:
            order = rng.permutation(4)
        active = np.arange(50) + 50 * order[t % 4]
        sample = rng.integers(200, size=(4, 100))
        noise = rng.gumbel(size=(50, 4))
        cap = np.full(4, 50) if t < 80 else np.array([25, 75, 50, 50])
        for arm in arms:
            policy, layout, size = arm
            pos, trust = state[arm]
            reports = pos[sample[:, :size]]
            seen = np.stack(
                [(reports == j).mean(axis=1) * 200 / cap[j] for j in range(4)], axis=1
            )
            group = active // 50 if layout == "nested" else active % 4
            feature = seen[group] - 1
            estimate = np.maximum(0, 1 + trust[active, None] * feature)
            dest = (4 * (tastes[active] - estimate**2) + noise).argmax(axis=1)
            pos[active] = dest
            count = np.bincount(pos, minlength=4)
            selected = np.arange(50), dest
            x = feature[selected]
            update = (
                0.20 * x * (count[dest] / cap[dest] - estimate[selected]) / (1 + x * x)
            )
            trust[active] = np.clip(
                trust[active] + update * masks[policy][active], 0, 1.5
            )
            if t >= 80:
                realized = tastes[ids, pos] - (count[pos] / cap[pos]) ** 2
                metrics[arm].append(
                    [
                        np.maximum(0, count - cap).sum() / 200,
                        realized.mean(),
                        realized[sentinel].mean(),
                        realized.reshape(4, 50).mean(axis=1).min(),
                    ]
                )
    for arm in arms:
        yield seed, *arm, sentinel.sum(), *np.mean(metrics[arm], axis=0)


def evaluate(output):
    rows = [row for seed in range(16000, 16128) for row in run(seed)]
    data = pd.DataFrame(
        rows,
        columns="seed policy layout draws sentinels excess utility sentinel_utility worst_shift".split(),
    )
    data.to_csv(
        output / "spillover-worlds.csv.gz",
        index=False,
        compression={"method": "gzip", "mtime": 0},
    )
    summary = []
    for (layout, draws), g in data.groupby(["layout", "draws"]):
        for metric in ["excess", "utility", "sentinel_utility", "worst_shift"]:
            v = g.pivot(index="seed", columns="policy", values=metric)
            for a, b in [
                ("spread", "concentrated"),
                ("spread", "none"),
                ("concentrated", "none"),
            ]:
                summary.append(
                    [
                        layout,
                        draws,
                        metric,
                        a + "-" + b,
                        v[a].mean(),
                        v[b].mean(),
                        *describe(v[a] - v[b]),
                    ]
                )
    pd.DataFrame(
        summary,
        columns="layout draws metric contrast first second n difference low high".split(),
    ).to_csv(output / "spillover-contrasts.csv", index=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    evaluate(output)
