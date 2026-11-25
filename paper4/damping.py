"""Matched constant-trust policy controls, fresh seeds 14000-14127."""

import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from learning import run
from dose_readout import describe


def evaluate(output):
    output.mkdir(parents=True, exist_ok=True)
    rows = []
    for seed in range(14000, 14128):
        for trust in [0.0, 0.25, 0.50, 0.75, 1.0]:
            values = {}
            for _, _, layout, s, t, excess, weight in run(seed, fixed_trust=trust):
                assert np.isclose(trust, weight)
                if t >= 80:
                    values.setdefault((layout, s), []).append(excess)
            if trust == 0:
                assert all(v == values["nested", 20] for v in values.values())
            for (layout, s), trajectory in values.items():
                assert len(trajectory) == 80
                rows.append((seed, trust, layout, s, np.mean(trajectory)))
    data = pd.DataFrame(rows, columns=["seed", "trust", "layout", "draws", "excess"])
    data.to_csv(
        output / "damping-worlds.csv.gz",
        index=False,
        compression={"method": "gzip", "mtime": 0},
    )
    reports = []
    for trust, g in data.groupby("trust"):
        v = g.pivot(index="seed", columns=["layout", "draws"], values="excess")
        for layout in ["crossed", "nested"]:
            reports.append(
                (
                    trust,
                    layout,
                    v[layout, 20].mean(),
                    v[layout, 100].mean(),
                    *describe(v[layout, 100] - v[layout, 20]),
                )
            )
    pd.DataFrame(
        reports, columns="trust layout mean20 mean100 n difference low high".split()
    ).to_csv(output / "damping-contrasts.csv", index=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    evaluate(parser.parse_args().output)
