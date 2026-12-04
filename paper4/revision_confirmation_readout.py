"""Offline, block-paired scoring of identical decisions against mixed and common revisers."""
from collections import Counter
from decimal import Decimal
import gzip
import json

import numpy as np
import pandas as pd

from audience_readout import estimate, holm
from intention_study import ARMS, destination, incomplete_length_stop
from revision_confirmation import BUDGET, EVIDENCE, MODELS, SEEDS, load_study
from swarm_game import CAPACITY, FAMILIES, LETTERS, world


def score(records):
    decisions = []
    profiles = []
    for seed in SEEDS:
        w = world(seed)
        actors = w.shifts[0]
        block = (seed - SEEDS.start) // 2
        origin = w.initial[actors]
        stationary = np.bincount(w.initial, minlength=4) - np.bincount(origin, minlength=4)
        assert stationary.sum() == 150
        announcements = np.array([destination(records[f"{seed}/{a}/announce"]) for a in actors])
        for arm in ARMS:
            picks = {
                model: np.array([destination(records[f"{seed}/{a}/{arm}/{model}"]) for a in actors])
                for model in MODELS
            }
            mixed = np.array([
                destination(records[f"{seed}/{a}/{arm}/{FAMILIES[m]}"])
                for a, m in zip(actors, w.mixed[0])
            ])
            for model, selected in {"mixed": mixed, **picks, "announced": announcements}.items():
                counts = stationary + np.bincount(selected, minlength=4)
                positions = w.initial.copy()
                positions[actors] = selected
                np.testing.assert_array_equal(counts, np.bincount(positions, minlength=4))
                payoff = w.bonus[actors, selected] - 10 * (counts[selected] / CAPACITY[selected])**2
                profiles.append(dict(seed=seed, block=block, board=arm, model=model,
                                     **dict(zip(LETTERS, counts)), excess=np.maximum(counts-CAPACITY, 0).sum(),
                                     mean_payoff=payoff.mean()))
            for j, actor in enumerate(actors):
                # Build the 199 others directly, excluding the focal mixed-roster response.
                others = stationary + np.bincount(np.delete(mixed, j), minlength=4)
                assert others.sum() == 199
                pay_if_chosen = w.bonus[actor] - 10 * ((others+1) / CAPACITY)**2
                prior = announcements[j]
                for model in MODELS:
                    final = picks[model][j]
                    gain = pay_if_chosen[final] - pay_if_chosen[prior]
                    decisions.append(dict(
                        seed=seed, block=block, actor=actor, board=arm, model=model,
                        announcement=LETTERS[prior], choice=LETTERS[final],
                        revise=int(final != prior), gain=gain, better=int(gain > 1e-9),
                        worse=int(gain < -1e-9), tie=int(abs(gain) <= 1e-9),
                    ))
    return pd.DataFrame(decisions), pd.DataFrame(profiles)


def contrast(frame, outcome):
    avg = frame.groupby(["block", "board", "model"])[outcome].mean().unstack(["board", "model"])
    diff = ((avg["own", "deepseek"] - avg["partner", "deepseek"])
            - (avg["own", "gemini"] - avg["partner", "gemini"]))
    assert len(diff) == 16
    return diff


def accounting(records):
    cost = Counter()
    for row in records.values():
        cost[row["family"]] += Decimal(str(row["response"]["usage"]["cost"]))
    with gzip.open(EVIDENCE / "incomplete-replies.jsonl.gz", "rt") as source:
        incomplete = list(map(json.loads, source))
    for r in incomplete:
        assert r["request"] == records[r["id"]]["request"]
        choice, = r["response"]["choices"]
        assert incomplete_length_stop(choice)
        cost[r["family"]] += Decimal(str(r["response"]["usage"]["cost"]))
    missing = json.loads((EVIDENCE / "unanswered.json").read_text())
    reserved = Counter()
    for r in missing:
        assert r["request"] == records[r["id"]]["request"]
        reserved[r["family"]] += Decimal(r["reserved"])
    assert all(cost[f]+reserved[f] <= Decimal(BUDGET[f]) for f in FAMILIES)
    print("Usable decisions:", len(records), "incomplete:", len(incomplete),
          "cost:", sum(cost.values()), "missing attempts:", len(missing),
          "additional bound:", sum(reserved.values()))


def main():
    records = load_study()
    accounting(records)
    decisions, profiles = score(records)
    assert len(decisions) == 6400 and len(profiles) == 256
    assert (decisions.better + decisions.worse + decisions.tie).eq(1).all()
    stats = []
    block_results = {}
    for metric in ("revise", "gain", "excess"):
        values = contrast(profiles if metric == "excess" else decisions, metric)
        if metric == "revise":
            values *= 100
        block_results[metric] = values
        stats.append(dict(metric=metric, positive=(values>1e-9).sum(), **estimate(values)))
    results = pd.DataFrame(stats)
    results.loc[:1, "holm_p"] = holm(results.loc[:1, "p"])
    print(results.to_string(index=False))
    print(decisions.groupby(["model","board"]).agg(
        teams=("actor","size"), changes=("revise","sum"), wins=("better","sum"),
        ties=("tie","sum"), losses=("worse","sum"), mean_gain=("gain","mean")
    ).to_string())
    print("Gain among switches:")
    print(decisions[decisions.revise == 1].groupby(["model","board"]).gain.mean().to_string())
    print(profiles.groupby(["model","board"])[["excess","mean_payoff"]].mean().to_string())
    profiles.to_csv(EVIDENCE / "profiles.csv", index=False)
    pd.DataFrame(block_results).to_csv(EVIDENCE / "block-contrasts.csv")
    results.to_csv(EVIDENCE / "contrasts.csv", index=False)


if __name__ == "__main__":
    main()
