"""Whole-world paired readout for the adaptive-agent sensitivity."""

import argparse
from pathlib import Path
import pandas as pd
from dose_readout import describe

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("trace", type=Path)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    data = pd.read_csv(args.trace)
    keys = ["seed", "learn", "layout", "draws"]
    assert data.seed.nunique() == 128 and len(data) == 128 * 8 * 160
    assert (data.groupby(keys).size() == 160).all() and not data.duplicated(
        keys + ["round"]
    ).any()
    assert data.trust.between(0, 1.5).all() and data.excess.between(0, 1).all()
    report = []
    worlds = []
    for label, subset in [
        ("pre", data[data["round"] < 80]),
        ("post", data[data["round"] >= 80]),
        ("early", data[data["round"].between(80, 119)]),
        ("late", data[data["round"] >= 120]),
    ]:
        summary = subset.groupby(keys)[["excess", "trust"]].mean().reset_index()
        summary["period"] = label
        worlds.append(summary)
        for learn, g in summary.groupby("learn"):
            means = g.pivot(index="seed", columns=["layout", "draws"], values="excess")
            a = means["nested", 100] - means["nested", 20]
            b = means["crossed", 100] - means["crossed", 20]
            for name, delta in [("nested", a), ("crossed", b), ("interaction", b - a)]:
                report.append([label, learn, name, *describe(delta)])
    args.output.mkdir(exist_ok=True, parents=True)
    pd.DataFrame(
        report, columns="period learn contrast n mean low high".split()
    ).to_csv(args.output / "learning-contrasts.csv", index=False)
    pd.concat(worlds).to_csv(
        args.output / "learning-worlds.csv.gz",
        index=False,
        compression={"method": "gzip", "mtime": 0},
    )
