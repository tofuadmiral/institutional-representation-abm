"""Paired world-level comparisons and an exportable precision curve."""

from pathlib import Path
import argparse
import pandas as pd
from scipy.stats import t
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def describe(pairs):
    n = len(pairs)
    margin = t.ppf(0.975, n - 1) * pairs.sem()
    return [n, pairs.mean(), pairs.mean() - margin, pairs.mean() + margin]


def world_means(path, groups, nseeds, expected_cells):
    data = pd.read_csv(path)
    assert not data.isna().any().any()
    assert data.seed.nunique() == nseeds
    assert set(data["round"]) == set(range(80))
    assert len(data) == nseeds * expected_cells * 80
    assert not data.duplicated(groups + ["round"]).any()
    counts = data.groupby(groups).size()
    assert counts.eq(80).all()
    return (
        data[data["round"] >= 40]
        .groupby(groups)[["excess", "agreement", "utility", "worst_shift"]]
        .mean()
        .reset_index()
    )


def main(traces, precision, output):
    output.mkdir(parents=True, exist_ok=True)
    all_doses, contrasts = [], []
    for name in ["balanced", "stale", "crowded", "accurate"]:
        frame = world_means(
            traces / (name + ".csv"),
            ["seed", "largest"],
            256 if name == "balanced" else 64,
            4,
        )
        frame["study"] = name
        all_doses.append(frame)
        for metric in ["excess", "agreement", "utility", "worst_shift"]:
            values = frame.pivot(index="seed", columns="largest", values=metric)
            for a, b in [(50, 13), (50, 35), (35, 23), (23, 13)]:
                contrasts.append(
                    [name, metric, f"{a}-{b}", *describe(values[a] - values[b])]
                )
    pd.concat(all_doses).to_csv(
        output / "dose-worlds.csv.gz",
        index=False,
        compression={"method": "gzip", "mtime": 0},
    )
    frame = world_means(precision, ["seed", "largest", "draws"], 128, 10)
    frame.to_csv(
        output / "precision-worlds.csv.gz",
        index=False,
        compression={"method": "gzip", "mtime": 0},
    )
    for metric in ["excess", "agreement", "utility", "worst_shift"]:
        values = frame.pivot(index="seed", columns=["largest", "draws"], values=metric)
        shared = values[50, 100] - values[50, 20]
        crossed = values[13, 100] - values[13, 20]
        for label, contrast in [
            ("nested 100-20", shared),
            ("crossed 100-20", crossed),
            ("interaction", crossed - shared),
        ]:
            contrasts.append(["precision", metric, label, *describe(contrast)])
    pd.DataFrame(
        contrasts, columns="study metric contrast n mean low high".split()
    ).to_csv(output / "overlap-contrasts.csv", index=False)
    fig, ax = plt.subplots(figsize=(7, 4.6), layout="constrained")
    order = [5, 20, 100, 400, 0]
    for group, label, color in [
        (50, "Shift reads one bulletin", "#ba593e"),
        (13, "Shift reads all four bulletins", "#207467"),
    ]:
        g = frame[frame.largest == group].groupby("draws").excess
        ax.errorbar(
            range(5),
            100 * g.mean().loc[order],
            yerr=100 * g.sem().loc[order] * t.ppf(0.975, 127),
            fmt="o-",
            capsize=3,
            color=color,
            label=label,
        )
    ax.legend(frameon=False)
    ax.set_xticks(range(5), ["5", "20", "100", "400", "Census"])
    ax.set(
        xlabel="Teams sampled per bulletin, with replacement",
        ylabel="Teams above capacity (%)",
        title="Improving an estimate can worsen congestion",
    )
    fig.savefig(output / "precision-curve.png", dpi=180)
    fig.savefig(output / "precision-curve.pdf")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ["traces", "precision", "output"]:
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    main(args.traces, args.precision, args.output)
