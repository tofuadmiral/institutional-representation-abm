"""Average queue size across eight fresh capacity-shock worlds."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

MODELS = [
    ("claude", "Claude Haiku 4.5", "#0072B2", "o"),
    ("openai-mini", "GPT-4.1 mini", "#CC79A7", "^"),
    ("deepseek", "DeepSeek V4.1 Flash", "#009E73", "s"),
    ("gemini", "Gemini 2.5 Flash-Lite", "#D55E00", "D"),
    ("mixed", "Equal mix", "#222222", "X"),
]


def plot(data, out):
    rounds = pd.read_csv(data / "rounds.csv")
    means = rounds.groupby(["layout", "history", "population", "round"]).excess.mean()
    fig, axes = plt.subplots(
        2, 2, figsize=(9, 6), sharex=True, sharey=True, layout="constrained"
    )
    for i, (layout, title) in enumerate(
        (
            ("shared", "All movers read one bulletin"),
            ("spread", "Four bulletins across movers"),
        )
    ):
        for j, (branch, history) in enumerate(
            (
                ("current", "Current information"),
                ("feedback", "Personal payoff history"),
            )
        ):
            ax = axes[j, i]
            ax.axvline(4.5, c="#cccccc", ls=":", zorder=0)
            for key, name, color, marker in MODELS:
                y = means.loc[layout, branch, key].reindex(range(1, 9))
                ax.plot(
                    range(9),
                    [25, *y],
                    label=name,
                    color=color,
                    marker=marker,
                    ms=3,
                    lw=2.5 if key == "mixed" else 1.3,
                )
            ax.axhline(
                25,
                color="#676767",
                lw=1,
                ls="--",
                zorder=0,
                label="Everyone stays (25)",
            )
            ax.set_title(f"{title}\n{history}", fontsize=10)
            ax.spines[["top", "right"]].set_visible(False)
            ax.set_xticks(range(9))
            ax.set_ylim(bottom=0)
    fig.supxlabel("Round after 25 places move from A to B", fontsize=10)
    fig.supylabel("Teams above capacity (out of 200)", fontsize=10)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(
        handles, labels, loc="outside upper center", ncols=3, frameon=False, fontsize=9
    )
    for ext in ("png", "pdf"):
        fig.savefig(out / f"swarm-queues.{ext}", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    plot(args.data, args.out)
