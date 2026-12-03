"""Post hoc diagnostics for the eight paired worlds. Uses only archived choices."""

import gzip
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from swarm_game import CAPACITY, FAMILIES, LAYOUTS, POPULATIONS, SEEDS, play, world
from model_policy_audit import greedy_choice


def summarize():
    archive = ROOT / "swarm-evidence"
    saved = pd.read_csv(archive / "rounds.csv").set_index(
        ["seed", "population", "layout", "history", "round"]
    )
    rows = []
    for seed in SEEDS:
        w = world(seed)
        actions = {}
        for family in FAMILIES:
            with gzip.open(archive / f"{seed}-{family}.jsonl.gz", "rt") as stream:
                for record in map(json.loads, stream):
                    answer = record["response"]["choices"][0]["message"]["content"]
                    actions[record["id"]] = "ABCD".index(json.loads(answer)["depot"])
        for pop in POPULATIONS:
            for layout in LAYOUTS:
                position = w.initial.copy()
                for step in range(8):
                    active = w.shifts[step % 4]
                    branch = "prefix" if step < 4 else "feedback"
                    move = np.array(
                        [
                            actions[f"{seed}/{pop}/{layout}/{branch}/{step}/{actor}"]
                            for actor in active
                        ]
                    )
                    start = position[active].copy()
                    pre = np.bincount(position, minlength=4)
                    position[active] = move
                    end = np.bincount(position, minlength=4)
                    reference = saved.loc[seed, pop, layout, "feedback", step + 1]
                    np.testing.assert_array_equal(end, reference[list("ABCD")])
                    changed = move != start
                    bonus_difference = w.bonus[active, move] - w.bonus[active, start]
                    # Replace only this actor in each of two specified peer profiles.
                    alone = bonus_difference - 10 * (
                        ((pre[move] + changed) / CAPACITY[move]) ** 2
                        - (pre[start] / CAPACITY[start]) ** 2
                    )
                    together = bonus_difference - 10 * (
                        (end[move] / CAPACITY[move]) ** 2
                        - ((end[start] + changed) / CAPACITY[start]) ** 2
                    )
                    advantageous = changed & (alone > 1e-9)
                    excess = np.maximum(end - CAPACITY, 0)
                    assert excess.sum() == reference.excess
                    rows.append(
                        dict(
                            seed=seed,
                            population=pop,
                            layout=layout,
                            round=step + 1,
                            initial_site=excess[0],
                            other_sites=excess[1:].sum(),
                            switches=changed.sum(),
                            profitable_alone=advantageous.sum(),
                            reversed=(advantageous & (together < -1e-9)).sum(),
                        )
                    )
    return pd.DataFrame(rows)


def matched_first_moves():
    """First-round movers with byte-identical messages and the same switch in both versions."""
    saved = (
        pd.read_csv(ROOT / "swarm-evidence/rounds.csv")
        .query("history == 'feedback' and round == 1")
        .set_index(["seed", "population", "layout"])
    )
    records = []
    for seed in SEEDS:
        w = world(seed)
        calls = {}
        for family in FAMILIES:
            with gzip.open(
                ROOT / f"swarm-evidence/{seed}-{family}.jsonl.gz", "rt"
            ) as stream:
                for entry in map(json.loads, stream):
                    if "/prefix/0/" in entry["id"]:
                        calls[entry["id"]] = entry
        for pop in POPULATIONS:
            for actor in w.shifts[0]:
                arms = [
                    calls[f"{seed}/{pop}/{layout}/prefix/0/{actor}"]
                    for layout in LAYOUTS
                ]
                if arms[0]["request"]["messages"] != arms[1]["request"]["messages"]:
                    continue
                choices = [
                    json.loads(a["response"]["choices"][0]["message"]["content"])[
                        "depot"
                    ]
                    for a in arms
                ]
                start = w.initial[actor]
                dest = "ABCD".index(choices[0])
                row = dict(
                    seed=seed,
                    population=pop,
                    actor=actor,
                    same=choices[0] == choices[1],
                    switched=choices[0] == choices[1] and dest != start,
                )
                if row["switched"]:
                    for layout in LAYOUTS:
                        counts = saved.loc[(seed, pop, layout), list("ABCD")].to_numpy(
                            dtype=float
                        )
                        go = (
                            w.bonus[actor, dest]
                            - 10 * (counts[dest] / CAPACITY[dest]) ** 2
                        )
                        stay = (
                            w.bonus[actor, start]
                            - 10 * ((counts[start] + 1) / CAPACITY[start]) ** 2
                        )
                        row[layout] = go - stay
                records.append(row)
    return pd.DataFrame(records)


def paired_interval(values):
    margin = t.ppf(0.975, len(values) - 1) * values.sem()
    return tuple(
        round(value, 5)
        for value in (values.mean(), values.mean() - margin, values.mean() + margin)
    )


def highest_estimate(jobs):
    return [greedy_choice(ident, info) for _, ident, info in jobs]


if __name__ == "__main__":
    rows = summarize()
    assert len(rows) == len(SEEDS) * len(POPULATIONS) * len(LAYOUTS) * 8
    print(
        rows.groupby("layout")[["switches", "profitable_alone", "reversed"]]
        .sum()
        .to_string()
    )
    means = rows.groupby(["seed", "layout"])[["initial_site", "other_sites"]].mean()
    for metric in means.columns:
        table = means[metric].unstack()
        print(
            metric,
            "shared / spread:",
            table.shared.mean(),
            table.spread.mean(),
            "paired difference and interval:",
            paired_interval(table.shared - table.spread),
        )
    matched = matched_first_moves()
    swaps = matched[matched.switched]
    print(
        "Identical prompts, identical choices, identical switches:",
        len(matched),
        matched.same.sum(),
        len(swaps),
    )
    print(pd.crosstab(np.sign(swaps.shared.round(8)), np.sign(swaps.spread.round(8))))
    print(
        "Payoff advantage, spread minus shared:",
        paired_interval((swaps.spread - swaps.shared).groupby(swaps.seed).mean()),
    )
    for layout in LAYOUTS:
        per_world = []
        for seed in SEEDS:
            rounds = play(seed, "mixed", layout, highest_estimate)
            per_world.append(
                np.mean(
                    [
                        r["excess"]
                        for r in rounds
                        if r["branch"] in ("prefix", "feedback")
                    ]
                )
            )
        print("Highest displayed estimate:", layout, np.mean(per_world))
