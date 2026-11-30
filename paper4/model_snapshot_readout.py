"""Offline verification and paired world-level contrasts for the first-move experiment."""

import argparse
import csv
from decimal import Decimal
import gzip
import json
from math import comb
from pathlib import Path

import numpy as np
from scipy.stats import t

from model_pilot import Journal, request_body
from model_replay import archive
from model_snapshot import frame


def evaluate(path, out):
    with gzip.open(path, "rt") as f:
        rows = [json.loads(line) for line in f]
    calls = {r["id"]: r for r in rows}
    assert len(calls) == len(rows) == 16 * 4 * 50
    consumed = set()
    cost = sum(Decimal(str(r["response"]["usage"]["cost"])) for r in rows)

    def choose(ident, info):
        assert ident not in consumed
        consumed.add(ident)
        r = calls[ident]
        if r["request"] != request_body(info):
            raise ValueError("Prompt mismatch: " + ident)
        return Journal.decode(r["response"], Decimal(r["reserved"]))

    worlds = []
    records = []
    for seed in range(31000, 31016):
        arms = frame(seed, choose, 1)
        rng = np.random.default_rng(seed)
        initial = rng.permutation(np.repeat(np.arange(4), 50))
        eligible = arms[0]["eligible"]
        departing = np.bincount(initial[eligible], minlength=4)
        assert len(set(eligible)) == 50
        # Under independent uniform choices, arrivals at each site are binomial.
        probs = np.array([comb(50, k) * 0.25**k * 0.75 ** (50 - k) for k in range(51)])
        uniform = (
            sum(np.dot(probs, np.maximum(0, np.arange(51) - n)) for n in departing)
            / 200
        )
        by_arm = {(r["layout"], r["draws"]): r for r in arms}
        assert len(by_arm) == 4 and all(
            r["eligible"] == eligible and sum(r["counts"]) == 200 for r in arms
        )
        for r in arms:
            records.append(
                (
                    seed,
                    r["layout"],
                    r["draws"],
                    r["overflow"],
                    r["same_destination"],
                    uniform,
                )
            )
        values = {}
        for measure in ["overflow", "same_destination"]:
            shared20, shared100, cross20, cross100 = [
                by_arm[k][measure]
                for k in [
                    ("nested", 20),
                    ("nested", 100),
                    ("crossed", 20),
                    ("crossed", 100),
                ]
            ]
            for label, v in [
                ("nested minus crossed at 20", shared20 - cross20),
                ("nested minus crossed at 100", shared100 - cross100),
                ("precision within nested", shared100 - shared20),
                ("precision within crossed", cross100 - cross20),
                (
                    "precision interaction crossed minus nested",
                    (cross100 - cross20) - (shared100 - shared20),
                ),
            ]:
                values[measure, label] = v
        worlds.append(values)
    assert consumed == set(calls)

    def write(name, header, items):
        with (out / name).open("w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(header)
            w.writerows(items)

    write(
        "snapshot-worlds.csv",
        [
            "seed",
            "layout",
            "draws",
            "overflow",
            "same_destination",
            "expected_uniform_overflow",
        ],
        records,
    )
    contrasts = []
    for measure, contrast in worlds[0]:
        d = np.array([w[measure, contrast] for w in worlds])
        margin = t.ppf(0.975, len(d) - 1) * d.std(ddof=1) / np.sqrt(len(d))
        contrasts.append(
            (
                measure,
                contrast,
                len(d),
                d.mean(),
                d.mean() - margin,
                d.mean() + margin,
                (d > 1e-12).sum(),
                (d < -1e-12).sum(),
            )
        )
    write(
        "snapshot-contrasts.csv",
        [
            "measure",
            "contrast",
            "worlds",
            "mean",
            "low",
            "high",
            "positive",
            "negative",
        ],
        contrasts,
    )
    print(
        f"Verified {len(calls)} independent API responses across {len(worlds)} paired worlds, provider cost ${cost}."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--journal", type=Path)
    args = parser.parse_args()
    if args.journal:
        archive(args.journal, args.archive)
    args.out.mkdir(parents=True, exist_ok=True)
    evaluate(args.archive, args.out)
