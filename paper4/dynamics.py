"""Inspect time-order in saved occupancy traces and make a prespecified example plot."""

import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def readout(trace, output):
    data = pd.read_csv(trace)
    cap = np.array([25, 75, 50, 50])
    records = []
    fig, axes = plt.subplots(
        2, 1, figsize=(8, 5), layout="constrained", sharex=True, sharey=True
    )
    for (seed, report, fraction), g in data[data["round"] >= 40].groupby(
        ["seed", "report", "fraction"]
    ):
        g = g.sort_values("round")
        counts = g[["site0", "site1", "site2", "site3"]].to_numpy()
        assert (
            np.array_equal(g["round"], np.arange(40, 80))
            and (counts.sum(axis=1) == 200).all()
        )
        centered = counts - counts.mean(axis=0)
        correlations = [
            np.corrcoef(centered[:-lag].ravel(), centered[lag:].ravel())[0, 1]
            for lag in [1, 2]
        ]
        excess = counts - cap
        top = excess == excess.max(axis=1, keepdims=True)
        weights = top / top.sum(axis=1, keepdims=True)
        switches = 1 - (weights[1:] * weights[:-1]).sum(axis=1).mean()
        records.append((seed, report, fraction, *correlations, switches))
        if seed == 1000 and report == "public":
            ax = axes[0 if fraction == 1 else 1]
            for j in range(4):
                ax.plot(g["round"], counts[:, j] - cap[j], label=chr(65 + j))
            ax.axhline(0, color="grey", linewidth=0.7)
            ax.set_title(
                f"{round(fraction * 200)} of 200 teams permitted to move per round",
                fontsize=11,
            )
            ax.set_ylabel("Teams minus places")
    axes[0].legend(ncol=4, frameon=False)
    axes[1].set_xlabel("Round (first validation world; exact public counts)")
    fig.savefig(output / "occupancy-traces.png", dpi=160)
    frame = pd.DataFrame(
        records, columns="seed report fraction lag1 lag2 top_switch".split()
    )
    frame.to_csv(
        output / "dynamics-worlds.csv.gz",
        index=False,
        compression={"method": "gzip", "mtime": 0},
    )
    frame.groupby(["report", "fraction"])[["lag1", "lag2", "top_switch"]].mean().to_csv(
        output / "dynamics-means.csv"
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("trace", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    readout(args.trace, args.output)
