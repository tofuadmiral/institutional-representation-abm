"""Replay every decision against its actual peers and summarize the paired worlds."""

import argparse
from collections import Counter
from decimal import Decimal
import gzip
import json
from tempfile import TemporaryDirectory
from pathlib import Path

import numpy as np
import pandas as pd

from audience_readout import estimate, holm
from audience_study import ROUTES
from model_pilot import Journal
from model_replay import archive
from swarm_game import CAPACITY, FAMILIES, LAYOUTS, POPULATIONS, SEEDS, play, world
from swarm_run import BUDGET, swarm_body
from swarm_journal import missing_records


def audit_trajectories(traces):
    rounds, flows = [], []
    for (seed, pop, layout), records in traces.items():
        w = world(seed)
        for branch in ("current", "feedback"):
            pos = w.initial.copy()
            cycle_actors = []
            for r in [r for r in records if r["branch"] in ("prefix", branch)]:
                actors = np.array(r["actors"])
                before, after = np.array(r["before"]), np.array(r["choices"])
                np.testing.assert_array_equal(before, pos[actors])
                pos[actors] = after
                counts = np.bincount(pos, minlength=4)
                np.testing.assert_array_equal(counts, r["counts"])
                excess = int(np.maximum(counts - CAPACITY, 0).sum())
                assert excess == r["excess"]
                np.testing.assert_allclose(
                    w.bonus[actors, after]
                    - 10 * (counts[after] / CAPACITY[after]) ** 2,
                    r["points"],
                )
                cycle_actors.extend(actors.tolist())
                if r["round"] in (4, 8):
                    assert sorted(cycle_actors) == list(range(200))
                    cycle_actors = []
                info = dict(
                    seed=seed,
                    population=pop,
                    layout=layout,
                    history=branch,
                    round=r["round"],
                )
                rounds.append(
                    dict(**info, excess=excess, **dict(zip("ABCD", counts.tolist())))
                )
                for f in sorted(set(r["family"])):
                    m = np.array(r["family"]) == f
                    flows.append(
                        dict(
                            **info,
                            family=f,
                            eligible=int(m.sum()),
                            stayed=int(np.sum(m & (before == after))),
                            A_to_B=int(np.sum(m & (before == 0) & (after == 1))),
                            B_to_A=int(np.sum(m & (before == 1) & (after == 0))),
                            left_A=int(np.sum(m & (before == 0) & (after != 0))),
                            entered_B=int(np.sum(m & (before != 1) & (after == 1))),
                        )
                    )
    return pd.DataFrame(rounds), pd.DataFrame(flows)


def summarize(traces, out):
    rounds, flows = audit_trajectories(traces)
    score = rounds.groupby(["seed", "population", "layout", "history"]).excess.sum()
    panel = score.rename("team_rounds").reset_index()
    panel["mean_overflow_pct"] = panel.team_rounds / 16
    comparisons = []
    for s in sorted(panel.seed.unique()):
        mixed = {}
        readership = []
        for history in ("current", "feedback"):
            mean = (
                score.loc[s].xs(history, level="history").groupby("population").mean()
            )
            mixed[history] = mean["mixed"] - mean[list(FAMILIES)].mean()
        for p in POPULATIONS:
            readership.append(
                score.loc[s, p, "shared", "feedback"]
                - score.loc[s, p, "spread", "feedback"]
            )
        comparisons.append(
            dict(
                seed=s,
                mixed_minus_single=mixed["feedback"],
                extra_mix_effect_of_feedback=mixed["feedback"] - mixed["current"],
                shared_minus_spread=np.mean(readership),
            )
        )
    comp = pd.DataFrame(comparisons)
    stats = pd.DataFrame(
        [dict(metric=k, **estimate(comp[k])) for k in comp.columns[1:]]
    )
    stats["holm_p"] = holm(stats.p)
    for name, frame in [
        ("rounds", rounds),
        ("flows", flows),
        ("worlds", panel),
        ("paired-worlds", comp),
        ("contrasts", stats),
    ]:
        frame.sort_values(list(frame.columns[: min(5, len(frame.columns))])).to_csv(
            out / f"{name}.csv", index=False
        )
    return panel, stats


def replay(archives, out, journals=None):
    failures_file = archives / "unanswered.json"
    if journals:
        failures = {
            f"{s}-{f}": missing_records(journals / f"{s}-{f}.sqlite")
            for s in SEEDS
            for f in FAMILIES
        }
        with TemporaryDirectory(dir=archives) as temp:
            dest = Path(temp) / "unanswered.json"
            dest.write_text(json.dumps(failures, sort_keys=True, indent=2) + "\n")
            dest.replace(failures_file)
    failures = json.loads(failures_file.read_text())
    traces = {}
    billing = []
    provider_ids = set()
    for s in SEEDS:
        raw = {}
        for f in FAMILIES:
            path = archives / f"{s}-{f}.jsonl.gz"
            if journals and not path.exists():
                with TemporaryDirectory(dir=archives) as temp:
                    complete = Path(temp) / path.name
                    archive(journals / f"{s}-{f}.sqlite", complete)
                    complete.replace(path)
            with gzip.open(path, "rt") as stream:
                entries = [json.loads(line) for line in stream]
            assert len(entries) == 1500
            costs = Decimal(0)
            providers = Counter()
            for r in entries:
                assert r["id"] not in raw
                payload = r["response"]
                assert payload["id"] not in provider_ids
                provider_ids.add(payload["id"])
                providers[payload.get("provider", "unknown")] += 1
                costs += Decimal(str(payload["usage"]["cost"]))
                raw[r["id"]] = r
            missing = failures[f"{s}-{f}"]
            for failure in missing:
                assert failure["request"] == raw[failure["id"]]["request"]
            liability = sum(
                (Decimal(failure["reserved"]) for failure in missing), Decimal(0)
            )
            assert costs + liability <= Decimal(BUDGET[f])
            billing.append(
                dict(
                    seed=s,
                    family=f,
                    calls=len(entries),
                    usd=str(costs),
                    unanswered=len(missing),
                    unanswered_upper_usd=str(liability),
                    providers=json.dumps(providers, sort_keys=True),
                )
            )

        def dispatch(jobs):
            choices = []
            for f, ident, info in jobs:
                r = raw.pop(ident)
                assert r["request"] == swarm_body(f, ident, info)
                choices.append(
                    Journal.decode(
                        r["response"],
                        Decimal(r["reserved"]),
                        {ROUTES[f].slug, ROUTES[f].canonical},
                    )
                )
            return choices

        for pop in POPULATIONS:
            for layout in LAYOUTS:
                rows = play(s, pop, layout, dispatch)
                if journals:
                    saved = json.loads(
                        (journals / f"live-{s}-{pop}-{layout}.json").read_text()
                    )
                    assert saved == rows
                traces[s, pop, layout] = rows
        assert not raw
    assert len(provider_ids) == 48000
    pd.DataFrame(billing).to_csv(out / "costs.csv", index=False)
    return summarize(traces, out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archives", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--journals", type=Path)
    parser.add_argument("--fixture", type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    if args.fixture:
        traces = {
            (s, p, l): json.loads(
                (args.fixture / f"fixture-{s}-{p}-{l}.json").read_text()
            )
            for s in SEEDS
            for p in POPULATIONS
            for l in LAYOUTS
        }
        panel, stats = summarize(traces, args.out)
        assert np.allclose(stats.loc[stats.metric != "shared_minus_spread", "mean"], 0)
    else:
        if args.journals:
            args.archives.mkdir(parents=True, exist_ok=True)
        panel, stats = replay(args.archives, args.out, args.journals)
    print(stats.to_string(index=False))
