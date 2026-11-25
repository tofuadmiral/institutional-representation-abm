"""Trace who gained from greater precision among teams moving or waiting."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from dose_readout import describe
from overlap import DOSES, run


def measure(seed, draws):
    doses = [DOSES[0], DOSES[-1]]
    total = {dose: np.zeros(200) for dose in doses}
    eligible = {dose: [] for dose in doses}
    waiting = {dose: [] for dose in doses}

    def observe(t, dose, active, utilities):
        if t < 40:
            return
        inactive = np.ones(200, dtype=bool)
        inactive[active] = False
        total[dose] += utilities
        eligible[dose].append(utilities[active].mean())
        waiting[dose].append(utilities[inactive].mean())

    run(seed, draws, draw_budget=400, doses=doses, on_outcome=observe)
    return {
        dose[0]: (total[dose] / 40, np.mean(eligible[dose]), np.mean(waiting[dose]))
        for dose in doses
    }


def main(reference, output):
    core = pd.read_csv(reference).set_index(["seed", "largest", "draws"])
    rows = []
    for seed in sorted(core.index.unique("seed")):
        low, high = (measure(seed, draws) for draws in (20, 100))
        for size in low:
            teams = high[size][0] - low[size][0]
            moving = high[size][1] - low[size][1]
            waiting = high[size][2] - low[size][2]
            recorded = (
                core.at[(seed, size, 100), "utility"]
                - core.at[(seed, size, 20), "utility"]
            )
            np.testing.assert_allclose(
                [teams.mean(), 0.25 * moving + 0.75 * waiting], recorded, atol=1e-12
            )
            rows.append(
                (
                    seed,
                    size,
                    teams.mean(),
                    moving,
                    waiting,
                    (teams > 0).mean(),
                    (teams == 0).mean(),
                )
            )
    frame = pd.DataFrame(
        rows,
        columns="seed largest overall eligible waiting fraction_gaining fraction_tied".split(),
    )
    frame.to_csv(
        output / "permission-welfare-worlds.csv.gz",
        index=False,
        compression={"method": "gzip", "mtime": 0},
    )
    summary = []
    for size, data in frame.groupby("largest"):
        for metric in frame.columns[2:]:
            summary.append((size, metric, *describe(data[metric])))
    pd.DataFrame(summary, columns="largest measure n mean low high".split()).to_csv(
        output / "permission-welfare.csv", index=False
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("worlds", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    main(args.worlds, args.output)
