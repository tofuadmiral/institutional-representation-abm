"""Score the two public boards and the commitment benchmark from archived replies."""
from collections import Counter
from decimal import Decimal
import gzip
import json

import numpy as np
import pandas as pd
from scipy.stats import t

from intention_study import ARMS, EVIDENCE, SEEDS, destination, incomplete_length_stop, load
from swarm_game import CAPACITY, FAMILIES, world


def score(records):
    shifts, family_rates = [], []
    for seed in SEEDS:
        w = world(seed)
        actors = w.shifts[0]
        stationary = np.bincount(w.initial[np.isin(np.arange(200), actors, invert=True)], minlength=4)
        assert stationary.sum() == 150
        announcements = np.array([destination(records[f"{seed}/{a}/announce"]) for a in actors])
        initial_over = np.maximum(stationary + np.bincount(announcements, minlength=4) - CAPACITY, 0)
        for arm in ("announce", *ARMS):
            choices = np.array([destination(records[f"{seed}/{a}/{arm}"]) for a in actors])
            positions = w.initial.copy()
            positions[actors] = choices
            counts = np.bincount(positions, minlength=4)
            np.testing.assert_array_equal(counts, stationary + np.bincount(choices, minlength=4))
            excess = np.maximum(counts - CAPACITY, 0)
            assert counts.sum() == 200 and excess.sum() == np.maximum(CAPACITY - counts, 0).sum()
            points = w.bonus[actors, choices] - 10 * (counts[choices] / CAPACITY[choices]) ** 2
            revised = choices != announcements
            shifts.append(dict(seed=seed, block=(seed-SEEDS.start)//2, arm=arm,
                               **dict(zip("ABCD", counts)), excess=excess.sum(),
                               mean_mover_payoff=points.mean(), revisions=revised.sum(),
                               queue_moved=int((excess > initial_over).any() and (excess < initial_over).any())))
            for idx, family in enumerate(FAMILIES):
                mask = w.mixed[0] == idx
                family_rates.append(dict(seed=seed, block=(seed-SEEDS.start)//2, arm=arm, family=family,
                                         eligible=mask.sum(), revisions=revised[mask].sum()))
    return pd.DataFrame(shifts), pd.DataFrame(family_rates)


def paired(shifts, metric, first, second):
    wide = shifts.pivot(index=["block","seed"], columns="arm", values=metric)
    by_block = (wide[first] - wide[second]).groupby("block").mean()
    assert len(by_block) == 16
    return interval(by_block)


def interval(by_block):
    margin = t.ppf(.975, len(by_block)-1) * by_block.sem()
    return dict(mean=by_block.mean(), lower=by_block.mean()-margin, upper=by_block.mean()+margin,
                positive=int((by_block>0).sum()), equal=int((by_block==0).sum()), negative=int((by_block<0).sum()))


def board_response(shifts):
    """Compare the same depot's final occupancy when its displayed tally changes."""
    table = shifts.set_index(["seed", "arm"])
    directions = Counter()
    distances = []
    for seed in SEEDS:
        intentions = []
        for source in [seed, seed ^ 1]:
            w = world(source)
            active_origins = np.bincount(w.initial[w.shifts[0]], minlength=4)
            stationary = np.bincount(w.initial, minlength=4) - active_origins
            intentions.append(table.loc[(source, "announce"), list("ABCD")].to_numpy(dtype=int) - stationary)
        own, partner = intentions
        assert own.sum() == partner.sum() == 50
        differences = own - partner
        distances.append(np.abs(differences).sum() // 2)
        final_diff = (table.loc[(seed, "own"), list("ABCD")]
                      - table.loc[(seed, "partner"), list("ABCD")]).to_numpy(dtype=int)
        for display, final in zip(differences, final_diff):
            if display:
                directions[int(np.sign(display * final))] += 1
    print("Median/min/max announcements to reassign to match boards:",
          np.median(distances), min(distances), max(distances))
    print("Higher tally: fewer / equal / more final teams:",
          [directions[i] for i in (-1, 0, 1)])


def main():
    records = load()
    shifts, families = score(records)
    shifts.to_csv(EVIDENCE / "shifts.csv", index=False)
    print(shifts.groupby("arm")[["excess","mean_mover_payoff","revisions","queue_moved"]].agg(["mean","sum"]).round(4))
    for first, second in [("partner","own"),("announce","own"),("announce","partner")]:
        print(first, "minus", second, paired(shifts, "excess", first, second))
    print("own minus partner, private payoff:", paired(shifts, "mean_mover_payoff","own","partner"))
    board_response(shifts)
    print(families.groupby(["arm","family"])[["eligible","revisions"]].sum())
    eligible = families.groupby(["block","family","arm"])[["revisions","eligible"]].sum()
    rates = (100 * eligible.revisions / eligible.eligible).unstack("arm")
    diff = (rates.own - rates.partner).unstack("family")
    print("Exploratory block-level own minus partner revision rates (percentage points)")
    for name in diff:
        print(name, interval(diff[name]))
    print("DeepSeek minus Gemini interaction", interval(diff.deepseek-diff.gemini))
    families.to_csv(EVIDENCE / "family-revisions.csv", index=False)
    cost = sum(Decimal(str(r["response"]["usage"]["cost"])) for r in records.values())
    missing = json.loads((EVIDENCE / "unanswered.json").read_text())
    reserved = sum((Decimal(r["reserved"]) for r in missing), Decimal(0))
    with gzip.open(EVIDENCE / "incomplete-replies.jsonl.gz", "rt") as source:
        empty = list(map(json.loads, source))
    for r in empty:
        assert r["request"] == records[r["id"]]["request"]
        choice, = r["response"]["choices"]
        assert incomplete_length_stop(choice)
    assert max(Counter(r["id"] for r in empty).values(), default=0) <= 3
    empty_cost = sum((Decimal(str(r["response"]["usage"]["cost"])) for r in empty), Decimal(0))
    assert cost + empty_cost + reserved <= Decimal("2.50")
    print("Provider cost including", len(empty), "incomplete replies:", cost + empty_cost,
          "unanswered:", len(missing), "additional charge bound:", reserved)


if __name__ == "__main__":
    main()
