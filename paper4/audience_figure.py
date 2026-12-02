"""Show paired estimates for the two primary audience-disclosure comparisons."""

import argparse
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ORDER = [
    ("claude", "Claude Haiku 4.5"),
    ("deepseek", "DeepSeek V4.1 Flash"),
    ("gemini", "Gemini 2.5 Flash-Lite"),
    ("openai", "GPT-4.1 nano *"),
    ("openai-mini", "GPT-4.1 mini †"),
]


def plot(data, out):
    estimates = pd.read_csv(data / "estimates.csv").set_index(["family", "metric"])
    fig, axes = plt.subplots(
        1, 2, sharey=True, figsize=(8.2, 3.7), layout="constrained"
    )
    for ax, metric, scale, title, unit in zip(
        axes,
        ["excess_switch", "shared_points_gain"],
        [100, 1],
        ["Do choices change?", "When all 49 peers share the report"],
        ["Extra switches (percentage points)", "Change in team payoff (points)"],
    ):
        ax.axvline(0, color="#555", ls="--", lw=1)
        for i, (family, label) in enumerate(ORDER):
            r = estimates.loc[(family, metric)] * scale
            ax.plot([r.low, r.high], [i, i], lw=2, color="#166864")
            ax.plot(
                r["mean"],
                i,
                "o",
                color="#166864",
                markerfacecolor="white" if family == "openai" else "#166864",
            )
        ax.set(title=title, xlabel=unit)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(axis="y", length=0)
    axes[0].set_yticks(range(len(ORDER)), [label for _, label in ORDER])
    axes[0].invert_yaxis()
    fig.supxlabel(
        "* Below the control threshold.   † Added after nano’s control scores.   Lines show world-level 95% intervals.",
        fontsize=9,
    )
    for ext in ("png", "pdf"):
        fig.savefig(out / f"audience-effects.{ext}", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    plot(args.data, args.out)
