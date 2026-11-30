"""Compare live actions with selecting the largest displayed point estimate."""

import argparse
import csv
import gzip
import json
import re
from pathlib import Path
import numpy as np
from model_pilot import LETTERS, format_decision, swarm
from model_snapshot import frame

POINTS = re.compile(r"^Depot ([ABCD]): .*estimated points = (-?\d+\.\d+)\.$", re.M)


def greedy(prompt):
    entries = POINTS.findall(prompt)
    if "".join(key for key, value in entries) != LETTERS:
        raise ValueError("Missing displayed estimate")
    # Compare the exact two-decimal values each agent could read.
    scores = np.array([round(100 * float(value)) for key, value in entries])
    return np.flatnonzero(scores == scores.max()), scores


def greedy_choice(ident, info):
    best, _ = greedy(format_decision(info))
    return int(best[0])


def audit(folder, out):
    choices = []
    contrasts = []
    for study in ["pilot", "snapshot"]:
        with gzip.open(folder / f"{study}-actions.jsonl.gz", "rt") as f:
            rows = [json.loads(line) for line in f]
        by_id = {row["id"]: row for row in rows}
        grouped = {}
        for seed in [24001] if study == "pilot" else range(31000, 31016):
            contexts = {}

            def recorded(ident, info):
                row = by_id[ident]
                selected = LETTERS.index(
                    json.loads(row["response"]["choices"][0]["message"]["content"])[
                        "depot"
                    ]
                )
                prompt = row["request"]["messages"][-1]["content"]
                assert prompt == format_decision(info)
                top, scores = greedy(prompt)
                contexts[ident] = (selected, top, scores, info)
                return selected

            rounds = (
                swarm(recorded, seed, 1)
                if study == "pilot"
                else frame(seed, recorded, 1)
            )
            for r in rounds:
                layout, size = r["layout"], r["draws"]
                if study == "pilot":
                    label = "rounds 0-3" if r["round"] < 4 else "rounds 4-7"
                    prefix = f"{seed}-{r['round']}-{layout}-{size}"
                else:
                    label = "first move"
                    prefix = f"snapshot-{seed}-{layout}-{size}"
                for actor in r["eligible"]:
                    selected, top, scores, info = contexts[f"{prefix}-{actor}"]
                    # For a unilateral change the other 199 positions remain fixed.
                    hypothetical = np.array(r["counts"]) + 1
                    hypothetical[selected] -= 1
                    payoff = (
                        np.array(info["your_bonus"])
                        - 10 * (hypothetical / info["capacity"]) ** 2
                    )
                    regret = float(payoff.max() - payoff[selected])
                    grouped.setdefault((seed, layout, size, label), []).append(
                        (
                            selected in top,
                            len(top) > 1,
                            (scores.max() - scores[selected]) / 100,
                            regret > 1e-9,
                            regret,
                        )
                    )
        for (seed, layout, size, label), data in sorted(grouped.items()):
            x = np.array(data)
            choices.append(
                (
                    study,
                    seed,
                    layout,
                    size,
                    label,
                    len(x),
                    int(x[:, 0].sum()),
                    int(x[:, 1].sum()),
                    x[:, 2].mean(),
                    int(x[:, 3].sum()),
                    x[:, 4].mean(),
                )
            )
        if study == "pilot":
            r = swarm(greedy_choice, 24001, 1)
            for a in r:
                contrasts.append(
                    (study, 24001, a["layout"], a["draws"], a["round"], a["excess"])
                )
        else:
            for seed in range(31000, 31016):
                for a in frame(seed, greedy_choice, 1):
                    contrasts.append(
                        (study, seed, a["layout"], a["draws"], 0, a["overflow"])
                    )

    def save(name, header, rows):
        with (out / name).open("w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(header.split())
            w.writerows(rows)

    save(
        "calculator-choices.csv",
        "study seed layout draws period actions chose_top tied_top mean_displayed_points_forgone could_gain_by_deviating mean_realized_points_forgone",
        choices,
    )
    save(
        "greedy-counterfactual.csv", "study seed layout draws round overflow", contrasts
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    audit(args.folder, args.output)
