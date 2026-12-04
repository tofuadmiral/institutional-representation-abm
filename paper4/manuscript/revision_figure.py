"""Draw one cell per matched team decision under each public board."""
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Patch
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from revision_confirmation import load_study
from revision_confirmation_readout import score

COLORS = ["#e4e1d9", "#c35930", "#287da0", "#463d58"]
LABELS = ["Both kept plan", "Only DeepSeek revised", "Only Gemini revised", "Both revised"]


def main():
    decisions, _ = score(load_study())
    teams = decisions.pivot(index=["seed", "announcement", "actor"],
                            columns=["board", "model"], values="revise").sort_index()
    assert len(teams) == 1600 and teams.groupby("seed").size().eq(50).all()
    cmap = ListedColormap(COLORS)
    norm = BoundaryNorm(np.arange(-.5, 4.5), 4)
    fig, axes = plt.subplots(1, 2, figsize=(8.0, 3.65), sharey=True)
    for ax, (arm, title) in zip(axes, [("own", "Shift’s own tally"), ("partner", "Partner shift’s tally")]):
        states = teams[arm, "deepseek"] + 2 * teams[arm, "gemini"]
        ax.imshow(states.to_numpy().reshape(32, 50), cmap=cmap, norm=norm, aspect="auto",
                  interpolation="nearest", extent=(.5, 50.5, 32.5, .5))
        ax.set_title(title, loc="left", fontweight="bold", fontsize=11)
        for y in np.arange(2.5, 32, 2):
            ax.axhline(y, color="white", linewidth=.45)
        ax.set_xticks([1, 10, 20, 30, 40, 50])
        ax.set_xlabel("Team within shift", fontsize=9)
        ax.set_yticks([1, 8, 16, 24, 32])
        ax.tick_params(length=0, labelsize=8)
        for spine in ax.spines.values():
            spine.set_visible(False)
    axes[0].set_ylabel("Shift", fontsize=9)
    fig.legend([Patch(facecolor=c) for c in COLORS], LABELS, loc="lower center",
               ncol=4, frameon=False, fontsize=8, handlelength=1.1, columnspacing=1.4)
    fig.subplots_adjust(top=.90, bottom=.23, left=.075, right=.99, wspace=.09)
    for ext in ("pdf", "png"):
        fig.savefig(HERE / f"revision-map.{ext}", dpi=200, bbox_inches="tight", pad_inches=.06)
    plt.close(fig)


if __name__ == "__main__":
    main()
