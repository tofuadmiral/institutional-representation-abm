"""Transplant 200 learned policies across institutions, resetting the physical state."""

import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from dose_readout import describe


def step(pos, trust, layout, update, tastes, cap, active, sample, shocks):
    survey = np.stack([np.bincount(x, minlength=4) for x in pos[sample]]) * 10
    receiver = active // 50 if layout == "nested" else active % 4
    feature = survey[receiver] / cap - 1
    prediction = np.maximum(0, 1 + trust[active, None] * feature)
    choices = (4 * (tastes[active] - prediction**2) + shocks).argmax(axis=1)
    prev = pos[active].copy()
    pos[active] = choices
    count = np.bincount(pos, minlength=4)
    if update:
        ix = np.arange(50), choices
        x = feature[ix]
        gain = 0.2 * x * (count[choices] / cap[choices] - prediction[ix]) / (1 + x * x)
        trust[active] = np.clip(trust[active] + gain, 0, 1.5)
    return np.maximum(0, count - cap).sum() / 200, np.sum(prev != choices) / 200


def run(seed):
    rng = np.random.default_rng(seed)
    tastes = rng.normal(0, 0.3, (200, 4))
    initial = rng.integers(4, size=200)
    train = {l: (initial.copy(), np.ones(200)) for l in ["nested", "crossed"]}
    cap = np.array([25, 75, 50, 50])
    for t in range(160):
        if t % 4 == 0:
            order = rng.permutation(4)
        active = 50 * order[t % 4] + np.arange(50)
        sample = rng.integers(200, size=(4, 20))
        shocks = rng.gumbel(size=(50, 4))
        for layout, (pos, trust) in train.items():
            step(pos, trust, layout, True, tastes, cap, active, sample, shocks)
    initial = rng.integers(4, size=200)
    transplants = {
        (origin, target, learning): (initial.copy(), train[origin][1].copy())
        for origin in train
        for target in train
        for learning in (False, True)
    }
    rows = {a: [] for a in transplants}
    for t in range(80):
        if t % 4 == 0:
            order = rng.permutation(4)
        active = 50 * order[t % 4] + np.arange(50)
        sample = rng.integers(200, size=(4, 20))
        shocks = rng.gumbel(size=(50, 4))
        for arm, (pos, trust) in transplants.items():
            _, target, learning = arm
            excess, churn = step(
                pos, trust, target, learning, tastes, cap, active, sample, shocks
            )
            rows[arm].append((excess, churn, trust.mean()))
    for (origin, target, learn), outcomes in rows.items():
        for period, part in [("early", outcomes[:16]), ("late", outcomes[-16:])]:
            yield (
                seed,
                origin,
                target,
                learn,
                period,
                train[origin][1].mean(),
                *np.mean(part, axis=0),
            )


def evaluate(output):
    data = pd.DataFrame(
        [row for seed in range(26000, 26128) for row in run(seed)],
        columns="seed origin target learn period start_trust excess churn trust".split(),
    )
    data.to_csv(
        output / "transfer-worlds.csv.gz",
        index=False,
        compression={"method": "gzip", "mtime": 0},
    )
    rows = []
    for (target, learn, period), g in data.groupby(["target", "learn", "period"]):
        v = g.pivot(index="seed", columns="origin", values="excess")
        rows.append(
            [
                target,
                learn,
                period,
                v.nested.mean(),
                v.crossed.mean(),
                *describe(v.nested - v.crossed),
            ]
        )
    pd.DataFrame(
        rows,
        columns="test_layout learning period nested_origin crossed_origin n difference low high".split(),
    ).to_csv(output / "transfer-contrasts.csv", index=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    evaluate(output)
