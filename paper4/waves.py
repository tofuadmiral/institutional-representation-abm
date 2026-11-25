"""Separate sequencing of permissions from observation of moves between waves."""

from pathlib import Path
import argparse
import itertools
import numpy as np
import pandas as pd
from dose_readout import describe


def run(seed):
    rng = np.random.default_rng(seed)
    tastes = rng.normal(0, 0.3, (200, 4))
    initial = rng.integers(4, size=200)
    arms = list(
        itertools.product(["nested", "crossed"], [20, 100, 0], [1, 2, 5], [False, True])
    )
    state = np.tile(initial, (len(arms), 1))
    ids = np.arange(len(arms))
    # Use the same ten time slots per round in all arms. A batch of size 50,
    # 25 or 10 is executed in its first slot. No updates for ineligible slots.
    cohorts = {}
    for waves in [1, 2, 5]:
        cohorts[waves] = ids[[a[2] == waves for a in arms]]
    totals = np.zeros((len(arms), 3))
    for t in range(80):
        if t % 4 == 0:
            shifts = rng.permutation(4)
        eligible = shifts[t % 4] * 50 + rng.permutation(50)
        sample = rng.integers(200, size=(4, 100))
        noise = rng.gumbel(size=(200, 4))
        cap = np.full(4, 50) if t < 40 else np.array([25, 75, 50, 50])
        prior = state.copy()
        for waves, group in cohorts.items():
            for move in np.array_split(eligible, waves):
                for arm_id in group:
                    layout, draws, _, refresh = arms[arm_id]
                    pos = state[arm_id]
                    observed = pos if refresh else prior[arm_id]
                    if draws:
                        reports = (
                            np.stack(
                                [
                                    np.bincount(x, minlength=4)
                                    for x in observed[sample[:, :draws]]
                                ]
                            )
                            * 200
                            / draws
                        )
                        reading = reports[
                            move // 50 if layout == "nested" else move % 4
                        ]
                    else:
                        reading = np.bincount(observed, minlength=4)
                    choice = np.argmax(
                        4 * (tastes[move] - (reading / cap) ** 2) + noise[move], axis=1
                    )
                    pos[move] = choice
        for layout, draws in itertools.product(["nested", "crossed"], [20, 100, 0]):
            reference = state[arms.index((layout, draws, 1, False))]
            for waves, refresh in [(1, True), (2, False), (5, False)]:
                assert np.array_equal(
                    reference, state[arms.index((layout, draws, waves, refresh))]
                )
        if t >= 40:
            counts = np.stack([(state == j).sum(axis=1) for j in range(4)], axis=1)
            totals[:, 0] += np.maximum(0, counts - cap).sum(axis=1) / 200
            totals[:, 1] += (state != prior).mean(axis=1)
            totals[:, 2] += (
                tastes[np.arange(200), state] - (counts / cap)[ids[:, None], state] ** 2
            ).mean(axis=1)
    for arm, total in zip(arms, totals):
        yield seed, *arm, *(total / 40)


def evaluate(output):
    frame = pd.DataFrame(
        [row for seed in range(21000, 21128) for row in run(seed)],
        columns="seed layout draws waves refresh excess turnover utility".split(),
    )
    frame.to_csv(
        output / "waves-worlds.csv.gz",
        index=False,
        compression={"method": "gzip", "mtime": 0},
    )
    rows = []
    for (layout, draws), g in frame[frame.refresh].groupby(["layout", "draws"]):
        v = g.pivot(index="seed", columns="waves", values="excess")
        for waves in [2, 5]:
            rows.append(
                [
                    layout,
                    draws,
                    waves,
                    v[1].mean(),
                    v[waves].mean(),
                    *describe(v[waves] - v[1]),
                ]
            )
    pd.DataFrame(
        rows,
        columns="layout draws waves one_wave staggered n difference low high".split(),
    ).to_csv(output / "waves-contrasts.csv", index=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    evaluate(output)
