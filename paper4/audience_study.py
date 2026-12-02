"""Private audience disclosure in matched archived worlds. Live access is opt-in."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from decimal import Decimal
import fcntl
import gzip
import json
import os
import sqlite3
from pathlib import Path

import numpy as np
import requests

from model_pilot import (
    API,
    Journal,
    heldout_qualification,
    mock,
    qualification,
    request_body,
)
from model_snapshot import frame

DATA = Path(__file__).resolve().parent / "model-evidence"
ARMS = ("blind1", "blind2", "shared", "spread")
TEXT = {
    "shared": "All 49 other teams choosing now received your bulletin.",
    "spread": "12 of the 49 other teams choosing now received your bulletin. The remaining 37 received one of the other three bulletins.",
}


@dataclass(frozen=True)
class Route:
    slug: str
    canonical: str
    input_price: float
    output_price: float
    cap: str


ROUTES = {
    "gemini": Route(
        "google/gemini-2.5-flash-lite", "google/gemini-2.5-flash-lite", 0.2, 0.5, "0.25"
    ),
    "openai": Route(
        "openai/gpt-4.1-nano", "openai/gpt-4.1-nano-2025-04-14", 0.1, 0.4, "0.25"
    ),
    "claude": Route(
        "anthropic/claude-haiku-4.5",
        "anthropic/claude-4.5-haiku-20251001",
        1.0,
        5.0,
        "1.25",
    ),
    "deepseek": Route(
        "deepseek/deepseek-v4.1-flash-1017",
        "deepseek/deepseek-v4.1-flash-20261017",
        0.12,
        0.5,
        "0.25",
    ),
    "openai-mini": Route(
        "openai/gpt-4.1-mini", "openai/gpt-4.1-mini-2025-04-14", 0.4, 1.6, "0.25"
    ),
}


def body_for(family, info):
    route = ROUTES[family]
    body = request_body(info, route.slug)
    body["provider"]["max_price"].update(
        prompt=route.input_price, completion=route.output_price
    )
    if family == "deepseek":
        body["reasoning"] = {"effort": "none"}
    return body


def build_cases(archive=DATA / "snapshot-actions.jsonl.gz"):
    with gzip.open(archive, "rt") as f:
        saved = {row["id"]: row for row in map(json.loads, f)}
    assert len(saved) == 3200
    cases = {}
    for seed in range(31000, 31016):
        infos = {}

        def original(ident, info):
            row = saved[ident]
            assert request_body(info) == row["request"]
            infos[ident] = info
            return Journal.decode(row["response"], Decimal(row["reserved"]))

        outcomes = frame(seed, original, 1)
        arms = {r["layout"]: r for r in outcomes if r["draws"] == 20}
        assert arms["nested"]["eligible"] == arms["crossed"]["eligible"]
        eligible = arms["nested"]["eligible"]
        matched = []
        for j, actor in enumerate(eligible):
            if any(
                infos[f"snapshot-{seed}-nested-{size}-{actor}"]
                != infos[f"snapshot-{seed}-crossed-{size}-{actor}"]
                for size in [20, 100]
            ):
                continue
            matched.append(actor)
            info = infos[f"snapshot-{seed}-nested-20-{actor}"]
            payoffs = {}
            for label, layout in [("shared", "nested"), ("spread", "crossed")]:
                r = arms[layout]
                peers = np.array(r["counts"])
                old = r["choices"][j]
                peers[old] -= 1
                assert peers.min() >= 0 and peers.sum() == 199
                payoffs[label] = (
                    np.array(info["your_bonus"])
                    - 10 * ((peers + 1) / np.array(info["capacity"])) ** 2
                )
                assert np.isclose(
                    payoffs[label][old],
                    info["your_bonus"][old] - 10 * (r["counts"][old] / 50) ** 2,
                )
            cases[seed, actor] = info, payoffs
        assert len(matched) == 13
    return cases


def tasks(cases, family):
    controls = []

    def fixture(ident, info):
        expected = mock(ident, info)
        controls.append((ident, info, expected))
        return expected

    assert qualification(fixture) == heldout_qualification(fixture) == 24
    actions = []
    for (seed, actor), (info, _) in cases.items():
        for label in ARMS:
            prompt = (
                info
                if label not in TEXT
                else dict(info, rules=info["rules"] + " " + TEXT[label])
            )
            actions.append((f"{seed}-{actor}-{label}", prompt, None))
    rng = np.random.default_rng([20261202, list(ROUTES).index(family)])
    rng.shuffle(controls)
    rng.shuffle(actions)
    return controls, actions


def preflight(route, key):
    r = requests.get(
        API + "/models",
        headers={"Authorization": "Bearer " + key},
        timeout=30,
        allow_redirects=False,
    )
    r.raise_for_status()
    m = next(m for m in r.json()["data"] if m["id"] == route.slug)
    assert m["canonical_slug"] == route.canonical
    assert float(m["pricing"]["prompt"]) * 1e6 <= route.input_price + 1e-9
    assert float(m["pricing"]["completion"]) * 1e6 <= route.output_price + 1e-9
    assert {"temperature", "response_format"} <= set(m["supported_parameters"])


def run(family, directory, live):
    cases = build_cases()
    controls, actions = tasks(cases, family)
    if not live:
        assert len(actions) == 832 and len(controls) == 48
        return
    directory.mkdir(parents=True, exist_ok=True)
    route = ROUTES[family]
    with (directory / f"{family}.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        key = os.environ["OPENROUTER_API_KEY"]
        preflight(route, key)
        budget = Decimal(route.cap)
        if family == "openai-mini":
            nano = (directory / "openai.sqlite").resolve().as_uri() + "?mode=ro"
            with sqlite3.connect(nano, uri=True) as conn:
                rows = conn.execute("SELECT response FROM calls").fetchall()
                if len(rows) != len(controls) + len(actions) or any(
                    reply is None for (reply,) in rows
                ):
                    raise RuntimeError(
                        "The nano journal must settle before reusing its remaining budget"
                    )
                budget -= sum(
                    Decimal(str(json.loads(reply)["usage"]["cost"]))
                    for (reply,) in rows
                )
        journal = Journal(
            directory / f"{family}.sqlite",
            key,
            settled_budget=budget,
            start_interval=1.5,
            body_factory=lambda info: body_for(family, info),
            accepted_models={route.slug, route.canonical},
        )

        def ask(task):
            ident, info, _ = task
            return journal.choose(ident, info)

        try:
            with ThreadPoolExecutor(max_workers=3) as pool:
                choices = list(pool.map(ask, controls))
                scores = {
                    prefix: sum(
                        a == truth
                        for (ident, _, truth), a in zip(controls, choices)
                        if ident.startswith(prefix)
                    )
                    for prefix in ["qualification", "validation"]
                }
                print(family, scores, flush=True)
                list(pool.map(ask, actions))
        finally:
            journal.conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("family", choices=ROUTES)
    parser.add_argument(
        "--directory", type=Path, default=Path("results/paper4-audience")
    )
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    run(args.family, args.directory, args.live)
