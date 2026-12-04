"""Plot the share of the same announced plans revised under each tally."""
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from revision_confirmation import load_study
from revision_confirmation_readout import score


def main():
    decisions, _ = score(load_study())
    trials = decisions.pivot(index=["seed", "actor"], columns=["board", "model"],
                             values="revise")
    assert trials.shape == (1600, 4) and trials.notna().all().all()
    rates = 100 * trials.mean()
    models = [("deepseek", "DeepSeek", "#ac4b26"), ("gemini", "Gemini", "#217394")]
    boards = [("partner", "Another shift’s tally"), ("own", "Own shift’s tally")]
    fig, axes = plt.subplots(2, 1, figsize=(5.7, 2.95), sharex=True)
    fig.subplots_adjust(left=.22, right=.91, top=.87, bottom=.18, hspace=.92)
    for ax, (board, title) in zip(axes, boards):
        ax.set_title(title, loc="left", fontweight="bold", fontsize=13, pad=6)
        for y, (model, label, color) in enumerate(models):
            rate = rates[board, model]
            ax.barh(y, rate, height=.52, color=color)
            ax.text(rate + 1, y, f"{rate:.1f}%", va="center", fontsize=11)
        ax.set_yticks([0, 1], [label for _, label, _ in models], fontsize=11)
        ax.set_ylim(1.5, -.5)
        ax.set_xlim(0, 65)
        ax.set_xticks([0, 20, 40, 60])
        ax.xaxis.set_major_formatter(PercentFormatter(100, decimals=0))
        ax.set_axisbelow(True)
        ax.grid(axis="x", color="#dedbd6", linewidth=.7)
        ax.tick_params(length=0, pad=5)
        for spine in ax.spines.values():
            spine.set_visible(False)
    axes[-1].set_xlabel("Share of the 1,600 plans revised", fontsize=11)
    for ext in ("pdf", "png"):
        fig.savefig(HERE / f"revision-map.{ext}", dpi=200, bbox_inches="tight", pad_inches=.10)
    plt.close(fig)


if __name__ == "__main__":
    main()
