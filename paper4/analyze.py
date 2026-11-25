"""Analyze complete paired worlds; archive world means, paired intervals and figure."""

import argparse
from pathlib import Path
import hashlib
import json
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import t


def summarize(paths, output):
    output.mkdir(exist_ok=True, parents=True)
    worlds, hashes = [], {}
    for path in paths:
        data = pd.read_csv(path)
        name = path.stem
        hashes[name] = hashlib.sha256(path.read_bytes()).hexdigest()
        district = name.startswith("districts-")
        groups = (
            ["seed", "source", "layout"] if district else ["seed", "report", "fraction"]
        )
        n = 200 if district else int(data.n.iloc[0])
        sites = data[["site0", "site1", "site2", "site3"]].to_numpy()
        assert (sites.sum(axis=1) == n).all() and (sites >= 0).all()
        cap = np.full(sites.shape, n / 4, dtype=float)
        if name != "no-shock":
            cap[data["round"] >= 40, :2] += [-n / 8, n / 8]
        assert np.allclose(np.maximum(0, sites - cap).sum(axis=1) / n, data.excess)
        assert not data.duplicated(groups + ["round"]).any()
        assert (
            set(data["round"]) == set(range(80))
            and (data.groupby(groups).size() == 80).all()
        )
        if district:
            metrics = ["excess", "turnover", "agreement"]
        else:
            metrics = ["excess", "turnover", "departures", "crossed"]
        for period, subset in data.groupby(data["round"] >= 40):
            means = subset.groupby(groups)[metrics].mean().reset_index()
            means["study"] = name
            means["period"] = "post" if period else "pre"
            worlds.append(means)
    worlds = pd.concat(worlds, ignore_index=True)
    worlds.to_csv(
        output / "worlds.csv.gz",
        index=False,
        compression={"method": "gzip", "mtime": 0},
    )
    (output / "trace-sha256.json").write_text(json.dumps(hashes, indent=2) + "\n")
    district = worlds[
        worlds.study.str.startswith("districts-") & (worlds.period == "post")
    ]
    contrasts = []
    for (study, source), sub in district.groupby(["study", "source"]):
        for metric in ["excess", "turnover", "agreement"]:
            paired = sub.pivot(index="seed", columns="layout", values=metric)
            assert not paired.isna().any().any()
            delta = paired.nested - paired.crossed
            margin = delta.sem() * t.ppf(0.975, len(delta) - 1)
            contrasts.append(
                dict(
                    study=study,
                    source=source,
                    metric=metric,
                    n=len(delta),
                    nested=paired.nested.mean(),
                    crossed=paired.crossed.mean(),
                    difference=delta.mean(),
                    low=delta.mean() - margin,
                    high=delta.mean() + margin,
                )
            )
    contrasts = pd.DataFrame(contrasts)
    contrasts.to_csv(output / "district-contrasts.csv", index=False)
    sweep = worlds[worlds.study.str.startswith("shared-") & (worlds.period == "post")]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5), layout="constrained")
    for report, g in sweep[sweep.study == "shared-4"].groupby("report"):
        y = g.groupby("fraction").excess.mean() * 100
        axes[0].plot(100 * y.index, y, marker="o", label=report)
    axes[0].set(
        xlabel="Teams permitted to move (%)",
        ylabel="Teams above depot capacity (%)",
        title="200 teams, 64 paired worlds",
    )
    axes[0].legend(frameon=False)
    for i, (_, row) in enumerate(
        contrasts.query("source=='four' and metric=='excess'").iterrows()
    ):
        axes[1].errorbar(
            100 * row.difference,
            i,
            xerr=[
                [100 * (row.difference - row.low)],
                [100 * (row.high - row.difference)],
            ],
            fmt="o",
            color="#23645b",
            capsize=4,
        )
    axes[1].axvline(0, color="grey", linewidth=1)
    axes[1].set(
        yticks=range(4),
        yticklabels=["Baseline", "Forecast", "Switching cost", "Linear cost"],
        xlabel="Nested minus crossed queue share (pp)",
        title="Equal report accuracy and move rights",
    )
    fig.savefig(output / "swarm-results.png", dpi=160)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("traces", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    summarize(sorted(args.traces.glob("*.csv")), args.output)
