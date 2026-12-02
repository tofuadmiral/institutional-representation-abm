"""Verify the four archived decision policies and score one focal deviation at a time."""

import argparse
from decimal import Decimal
import gzip
from itertools import combinations
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t

from audience_study import ARMS, ROUTES, body_for, build_cases, tasks
from model_pilot import Journal, format_decision
from model_policy_audit import greedy
from model_replay import archive

PRIMARY = ("excess_switch", "shared_points_gain")


def estimate(values):
    v = np.asarray(values, dtype=float)
    mean = v.mean()
    se = v.std(ddof=1) / np.sqrt(len(v))
    margin = t.ppf(0.975, len(v) - 1) * se
    p = 2 * t.sf(abs(mean / se), len(v) - 1) if se > 0 else float(mean == 0)
    return dict(worlds=len(v), mean=mean, low=mean - margin, high=mean + margin, p=p)


def holm(p):
    p = np.asarray(p)
    order = np.argsort(p)
    adj = np.empty(len(p))
    adj[order] = np.minimum(
        1, np.maximum.accumulate(p[order] * (len(p) - np.arange(len(p))))
    )
    return adj


def verify(cases, family, path):
    route = ROUTES[family]
    with gzip.open(path, "rt") as f:
        raw = [json.loads(line) for line in f]
    by_id = {r["id"]: r for r in raw}
    controls, actions = tasks(cases, family)
    assert len(by_id) == len(raw) == len(actions) + len(controls)
    answer = {}
    response_ids = set()
    scores = dict(qualification=0, validation=0)
    cost = Decimal(0)
    for ident, info, expected in controls + actions:
        row = by_id[ident]
        if row["request"] != body_for(family, info):
            raise ValueError(f"Changed {family} prompt for {ident}")
        payload = row["response"]
        assert payload["id"] not in response_ids
        response_ids.add(payload["id"])
        choice = Journal.decode(
            payload, Decimal(row["reserved"]), {route.slug, route.canonical}
        )
        if expected is not None:
            scores[ident.split("-")[0]] += int(choice == expected)
        else:
            answer[ident] = choice
        cost += Decimal(str(payload["usage"]["cost"]))
    return answer, dict(
        family=family, model=route.slug, **scores, calls=len(raw), usd=str(cost)
    )


def focal_outcomes(actions, info, payoffs):
    b1, b2, s, d = actions
    top, _ = greedy(format_decision(info))
    out = dict(
        blind_switch=int(b1 != b2),
        disclosed_switch=int(s != d),
        excess_switch=int(s != d) - int(b1 != b2),
        shared_switch_vs_blind=np.mean([s != b1, s != b2]),
        spread_switch_vs_blind=np.mean([d != b1, d != b2]),
        blind_top=np.mean([b1 in top, b2 in top]),
        shared_top=int(s in top),
        spread_top=int(d in top),
        top_shared_minus_spread=int(s in top) - int(d in top),
    )
    for name, selected, opposite in [("shared", s, d), ("spread", d, s)]:
        out[f"{name}_excess_change_vs_blind"] = (
            out[f"{name}_switch_vs_blind"] - out["blind_switch"]
        )
        u = payoffs[name]
        blind = (u[b1] + u[b2]) / 2
        out[f"{name}_blind_points"] = blind
        out[f"{name}_disclosed_points"] = u[selected]
        out[f"{name}_points_gain"] = u[selected] - blind
        out[f"{name}_gain_ceiling"] = u.max() - blind
        out[f"{name}_matched_minus_swapped"] = u[selected] - u[opposite]
    out["matched_minus_swapped"] = (
        out["shared_matched_minus_swapped"] + out["spread_matched_minus_swapped"]
    ) / 2
    return out


def analyze(archives, out):
    cases = build_cases()
    opportunity = []
    for (seed, actor), (_, scores) in sorted(cases.items()):
        a, b = scores["shared"], scores["spread"]
        common_best = np.any(np.isclose(a, a.max()) & np.isclose(b, b.max()))
        opportunity.append(
            dict(
                seed=seed,
                actor=actor,
                different_best=int(not common_best),
                hindsight_audience_value=(a.max() + b.max() - (a + b).max()) / 2,
            )
        )
    focal = []
    screens = []
    for family in ROUTES:
        answers, screen = verify(cases, family, archives / f"{family}-actions.jsonl.gz")
        screens.append(screen)
        for (seed, actor), (info, payoffs) in sorted(cases.items()):
            actions = [answers[f"{seed}-{actor}-{arm}"] for arm in ARMS]
            values = focal_outcomes(actions, info, payoffs)
            focal.append(
                dict(
                    family=family,
                    seed=seed,
                    actor=actor,
                    **{arm: "ABCD"[choice] for arm, choice in zip(ARMS, actions)},
                    **values,
                )
            )
    focal = pd.DataFrame(focal)
    assert len(focal) == 16 * 13 * len(ROUTES)
    worlds = (
        focal.drop(columns=["actor", *ARMS])
        .groupby(["family", "seed"])
        .mean()
        .reset_index()
    )
    results = []
    for name, g in worlds.groupby("family"):
        for metric in worlds.columns[2:]:
            results.append(dict(family=name, metric=metric, **estimate(g[metric])))
    results = pd.DataFrame(results)
    primary = results.metric.isin(PRIMARY)
    original = primary & (results.family != "openai-mini")
    results.loc[original, "holm_p_original8"] = holm(results.loc[original, "p"])
    results.loc[primary, "holm_p_all10"] = holm(results.loc[primary, "p"])
    pairs = []
    for metric in PRIMARY:
        pivot = worlds.pivot(index="seed", columns="family", values=metric)
        for a, b in combinations(sorted(ROUTES), 2):
            pairs.append(
                dict(metric=metric, first=a, second=b, **estimate(pivot[a] - pivot[b]))
            )
    pairs = pd.DataFrame(pairs)
    pairs["holm_p"] = holm(pairs.p)
    for name, frame in [
        ("controls", pd.DataFrame(screens)),
        ("opportunity", pd.DataFrame(opportunity)),
        ("focal", focal),
        ("worlds", worlds),
        ("estimates", results),
        ("model-differences", pairs),
    ]:
        frame.to_csv(out / f"{name}.csv", index=False)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archives", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument(
        "--journals",
        type=Path,
        help="Export new response archives from completed journals",
    )
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    if args.journals:
        args.archives.mkdir(parents=True, exist_ok=True)
        for family in ROUTES:
            archive(
                args.journals / f"{family}.sqlite",
                args.archives / f"{family}-actions.jsonl.gz",
            )
    analyze(args.archives, args.out)
