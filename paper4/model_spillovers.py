"""Within-shift destination matching and payoffs of teams required to stay put."""

import argparse
import gzip
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t

from model_pilot import LETTERS

SAMPLE = re.compile(r"^Depot ([ABCD]): teams counted in the sample = (\d+),", re.M)
ORIGIN = re.compile(r"^You are at depot ([ABCD])\.")
SHUFFLES = 9999


def read_arms(archive):
    arms = {}
    with gzip.open(archive, "rt") as f:
        for line in f:
            row = json.loads(line)
            prefix, seed, layout, size, actor = row["id"].split("-")
            assert prefix == "snapshot"
            prompt = row["request"]["messages"][-1]["content"]
            entries = SAMPLE.findall(prompt)
            assert "".join(k for k, _ in entries) == LETTERS
            counts = tuple(int(n) for _, n in entries)
            assert sum(counts) == int(size)
            origin = LETTERS.index(ORIGIN.match(prompt)[1])
            choice = json.loads(row["response"]["choices"][0]["message"]["content"])[
                "depot"
            ]
            arm = arms.setdefault((int(seed), layout, int(size)), {})
            assert int(actor) not in arm
            arm[int(actor)] = origin, LETTERS.index(choice), counts
    return arms


def matching_rates(labels, choices):
    # One row is the observed assignment or one random reassignment of labels.
    group_sizes = np.bincount(labels[0], minlength=4)
    within = (group_sizes * (group_sizes - 1)).sum() // 2
    total = len(choices) * (len(choices) - 1) // 2
    choice_counts = np.bincount(choices, minlength=4)
    matches = (choice_counts * (choice_counts - 1)).sum() // 2
    # Count all report-by-destination cells in each row without expanding pairs.
    offsets = np.arange(len(labels))[:, None] * 16
    cell_ids = offsets + labels * 4 + choices
    cells = np.bincount(cell_ids.ravel(), minlength=len(labels) * 16).reshape(-1, 16)
    same = (cells * (cells - 1)).sum(axis=1) // 2
    return same / within, (matches - same) / (total - within)


def analyze(data, out):
    arms = read_arms(data / "snapshot-actions.jsonl.gz")
    original = pd.read_csv(data / "snapshot-worlds.csv").set_index(
        ["seed", "layout", "draws"]
    )
    assert set(arms) == set(original.index) and len(arms) == 64
    records = []
    null = {20: [], 100: []}
    for seed in range(31000, 31016):
        small, large = (arms[seed, "crossed", s] for s in (20, 100))
        actors = sorted(small)
        origins = [small[i][0] for i in actors]
        waiting = 50 - np.bincount(origins, minlength=4)
        assert len(actors) == 50 and waiting.sum() == 150
        signatures = [small[i][2] + large[i][2] for i in actors]
        _, labels, sizes = np.unique(
            signatures, axis=0, return_inverse=True, return_counts=True
        )
        assert sorted(sizes) == [12, 12, 13, 13]
        rng = np.random.default_rng([20261201, seed])
        permutations = rng.permuted(
            np.broadcast_to(labels, (SHUFFLES, len(labels))), axis=1
        )
        assignments = np.vstack([labels, permutations])
        for draws in (20, 100):
            occupancies = {}
            for layout in ("nested", "crossed"):
                arm = arms[seed, layout, draws]
                assert sorted(arm) == actors and [arm[i][0] for i in actors] == origins
                choices = np.array([arm[i][1] for i in actors])
                counts = waiting + np.bincount(choices, minlength=4)
                assert np.isclose(
                    np.maximum(0, counts - 50).sum() / 200,
                    original.at[(seed, layout, draws), "overflow"],
                )
                occupancies[layout] = counts
            choices = np.array([arms[seed, "crossed", draws][i][1] for i in actors])
            same, different = matching_rates(assignments, choices)
            diff = same - different
            null[draws].append(diff[1:])
            # The unchanged depot bonus cancels for each waiting team.
            point_changes = (
                -10 * (occupancies["nested"] ** 2 - occupancies["crossed"] ** 2) / 50**2
            )
            changes = np.repeat(point_changes, waiting)
            records.append(
                dict(
                    seed=seed,
                    draws=draws,
                    same_report=same[0],
                    different_reports=different[0],
                    matching_gap=diff[0],
                    waiting_points=changes.mean(),
                    waiting_lost=(changes < 0).sum(),
                    waiting_tied=(changes == 0).sum(),
                    waiting_gained=(changes > 0).sum(),
                    points_lost=-changes[changes < 0].sum(),
                    points_gained=changes[changes > 0].sum(),
                )
            )
    worlds = pd.DataFrame(records)
    worlds.to_csv(out / "spillover-worlds.csv", index=False)
    results = []
    for size, group in worlds.groupby("draws"):
        shuffled_mean = np.mean(null[size], axis=0)
        for metric in ["matching_gap", "waiting_points"]:
            v = group[metric]
            margin = t.ppf(0.975, len(v) - 1) * v.sem()
            p = (
                (1 + np.count_nonzero(abs(shuffled_mean) >= abs(v.mean()) - 1e-12))
                / (SHUFFLES + 1)
                if metric == "matching_gap"
                else None
            )
            results.append(
                (
                    size,
                    metric,
                    len(v),
                    v.mean(),
                    v.mean() - margin,
                    v.mean() + margin,
                    (v > 0).sum(),
                    (v < 0).sum(),
                    p,
                )
            )
    pd.DataFrame(
        results,
        columns="draws metric worlds mean low high positive negative shuffle_p".split(),
    ).to_csv(out / "spillover-contrasts.csv", index=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    analyze(args.data, args.out)
