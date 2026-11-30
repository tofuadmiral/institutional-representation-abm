"""Plot the paired 200-team first-move observations and a calculator benchmark."""

import argparse
import csv
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator, PercentFormatter
import numpy as np


def plot(data, out):
    with (data / "snapshot-worlds.csv").open() as f:
        live = list(csv.DictReader(f))
    with (data / "greedy-counterfactual.csv").open() as f:
        mechanical = [r for r in csv.DictReader(f) if r["study"] == "snapshot"]

    def paired(records, draws):
        values = {
            (int(r["seed"]), r["layout"]): float(r["overflow"])
            for r in records
            if int(r["draws"]) == draws
        }
        assert len(values) == 32
        return np.array(
            [[values[s, "crossed"], values[s, "nested"]] for s in range(31000, 31016)]
        )

    fig, axes = plt.subplots(1, 2, figsize=(7.6, 4), sharey=True, layout="constrained")
    for ax, size in zip(axes, [20, 100]):
        observed = paired(live, size)
        greedy = paired(mechanical, size)
        for world in observed:
            ax.plot([0, 1], world, linewidth=0.8, color="#b5c0c4", alpha=0.78, zorder=1)
        ax.plot(
            [0, 1],
            observed.mean(axis=0),
            "-o",
            color="#006761",
            linewidth=2.4,
            label="Model mean",
            zorder=3,
        )
        ax.plot(
            [0, 1],
            greedy.mean(axis=0),
            "--s",
            color="#8f490b",
            markerfacecolor="white",
            label="Highest displayed payoff",
            zorder=4,
        )
        ax.set(
            title=f"{size} observations per report",
            xlim=(-0.18, 1.18),
            xticks=[0, 1],
            xticklabels=["Four reports\nacross movers", "One report\nfor all movers"],
        )
        ax.spines[["right", "top"]].set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(axis="y", alpha=0.20)
    axes[0].set_ylabel("Teams above capacity after the move")
    axes[0].set_ylim(bottom=0)
    axes[0].yaxis.set_major_locator(MultipleLocator(0.05))
    axes[0].yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    fig.legend(
        *axes[0].get_legend_handles_labels(),
        loc="outside lower center",
        ncols=2,
        frameon=False,
    )
    for ext in ["pdf", "png"]:
        fig.savefig(out / f"snapshot-pairs.{ext}", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    plot(args.data, args.out)
