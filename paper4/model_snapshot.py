"""Independent 200-team first moves. Each world has 50 agents entitled to act."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
import fcntl
import json
import os
import sqlite3
from pathlib import Path
import numpy as np
from model_pilot import Journal, LETTERS, MODEL, catalog_check, mock, request_body


def frame(seed, choose, workers):
    rng = np.random.default_rng(seed)
    initial = rng.permutation(np.repeat(np.arange(4), 50))
    tastes = np.round(rng.normal(0, 3, (200, 4)), 1)
    active = rng.permutation(200)[:50]
    sampling = rng.integers(200, size=(4, 100))
    boards = rng.permutation(4)
    crossed = rng.permutation(np.tile(boards, 13)[:50])
    arms = [(layout, size) for layout in ("nested", "crossed") for size in (20, 100)]
    out = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for ix in rng.permutation(len(arms)):
            layout, size = arms[ix]
            reports = [
                np.bincount(initial[panel[:size]], minlength=4).tolist()
                for panel in sampling
            ]

            def ask(j):
                actor = int(active[j])
                info = dict(
                    columns=list(LETTERS),
                    total_teams=200,
                    number_allowed_to_move=50,
                    rules="Four separate bulletins each sample team locations with replacement before the simultaneous moves. The other 150 teams stay put.",
                    sample_size=size,
                    observed_sample_counts=reports[
                        boards[0] if layout == "nested" else crossed[j]
                    ],
                    capacity=[50] * 4,
                    current_depot=LETTERS[initial[actor]],
                    your_bonus=tastes[actor].tolist(),
                )
                return choose(f"snapshot-{seed}-{layout}-{size}-{actor}", info)

            decisions = list(pool.map(ask, range(50)))
            pos = initial.copy()
            pos[active] = decisions
            counts = np.bincount(pos, minlength=4)
            arrivals = np.bincount(decisions, minlength=4)
            out.append(
                dict(
                    seed=seed,
                    layout=layout,
                    draws=size,
                    eligible=active.tolist(),
                    choices=decisions,
                    counts=counts.tolist(),
                    overflow=np.maximum(0, counts - 50).sum().item() / 200,
                    same_destination=np.dot(arrivals, arrivals - 1).item() / (50 * 49),
                )
            )
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path)
    p.add_argument("--live", action="store_true")
    p.add_argument("--qualified-pilot", type=Path)
    args = p.parse_args()
    args.directory.mkdir(parents=True, exist_ok=True)
    mode = "live" if args.live else "fixture"
    with (args.directory / (mode + ".lock")).open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        choose = mock
        if args.live:
            if not args.qualified_pilot:
                p.error(
                    "Supply the completed pilot summary and its adjacent live journal"
                )
            qualified = json.loads(args.qualified_pilot.read_text())
            if (
                qualified["mode"] != "openrouter"
                or min(qualified["qualification"], qualified["heldout"]) < 22
                or len(qualified["rows"]) != 32
            ):
                p.error("A completed qualified live pilot is required")
            prior_db = args.qualified_pilot.parent / "openrouter.sqlite"
            with sqlite3.connect(
                prior_db.resolve().as_uri() + "?mode=ro", uri=True
            ) as conn:
                recorded = conn.execute(
                    "SELECT body,response FROM calls WHERE id='qualification-0'"
                ).fetchone()
            sample = dict(
                columns=list(LETTERS),
                total_teams=200,
                number_allowed_to_move=1,
                current_depot="B",
                notes="Qualification. A census gives prior occupancy exactly. Only your team may move.",
                capacity=[50] * 4,
                prior_occupancy=[50] * 4,
                your_bonus=[100, 0, 0, 0],
            )
            if (
                not recorded
                or json.loads(recorded[0]) != request_body(sample)
                or json.loads(recorded[1])["model"] != MODEL
            ):
                p.error(
                    "The approved pilot must use the same model and decision interface"
                )
            key = os.environ["OPENROUTER_API_KEY"]
            catalog_check(key)
            journal = Journal(
                args.directory / "live.sqlite", key, settled_budget=Decimal("1"), start_interval=2.5
            )
            choose = journal.choose
        for seed in range(31000, 31016):
            path = args.directory / f"{mode}-{seed}.json"
            rows = frame(seed, choose, 4 if args.live else 1)
            if path.exists() and json.loads(path.read_text()) != rows:
                raise ValueError("Saved snapshot mismatch")
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(rows) + "\n")
            tmp.replace(path)
