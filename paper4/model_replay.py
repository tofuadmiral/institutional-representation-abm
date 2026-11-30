"""Audit the live pilot offline by replaying archived actions on the original roster."""

import argparse
import csv
from decimal import Decimal
import gzip
import io
import json
from pathlib import Path
import sqlite3

import numpy as np
from model_pilot import (
    Journal,
    heldout_qualification,
    qualification,
    request_body,
    swarm,
)


def archive(journal, path):
    with sqlite3.connect(journal.resolve().as_uri() + "?mode=ro", uri=True) as conn:
        rows = conn.execute(
            "SELECT id, body, reserved, response FROM calls ORDER BY id"
        ).fetchall()
    if not rows or any(row[3] is None for row in rows):
        raise ValueError("A complete response is required for every archived action")
    with (
        path.open("xb") as raw,
        gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as zipped,
        io.TextIOWrapper(zipped) as out,
    ):
        for ident, body, limit, reply in rows:
            out.write(
                json.dumps(
                    dict(
                        id=ident,
                        request=json.loads(body),
                        reserved=limit,
                        response=json.loads(reply),
                    ),
                    separators=(",", ":"),
                )
                + "\n"
            )


def audit(path, outcome):
    with gzip.open(path, "rt") as f:
        rows = [json.loads(line) for line in f]
    by_id = {r["id"]: r for r in rows}
    if len(by_id) != len(rows):
        raise ValueError("Duplicate archived call IDs")
    spent = sum(Decimal(str(r["response"]["usage"]["cost"])) for r in rows)
    called = set()

    def choose(ident, info):
        r = by_id[ident]
        assert ident not in called
        called.add(ident)
        if r["request"] != request_body(info):
            raise ValueError("Recorded prompt differs for " + ident)
        return Journal.decode(r["response"], Decimal(r["reserved"]))

    recorded = json.loads(outcome.read_text())
    assert recorded["mode"] == "openrouter"
    assert qualification(choose) == recorded["qualification"]
    assert heldout_qualification(choose) == recorded["heldout"]
    (seed,) = {r["seed"] for r in recorded["rows"]}
    replay = swarm(choose, seed, 1)
    assert replay == recorded["rows"] and set(by_id) == called
    summary = []
    for layout in ["nested", "crossed"]:
        for size in [20, 100]:
            arm = [r for r in replay if r["layout"] == layout and r["draws"] == size]
            for start, end in [(0, 4), (4, 8)]:
                block = [r for r in arm if start <= r["round"] < end]
                assert sorted(i for r in block for i in r["eligible"]) == list(
                    range(200)
                )
                counts = np.array(
                    [np.bincount(r["choices"], minlength=4) for r in block]
                )
                pairs = (counts * (counts - 1)).sum(axis=1) / (50 * 49)
                summary.append(
                    (
                        layout,
                        size,
                        start,
                        end - 1,
                        np.mean([r["excess"] for r in block]),
                        pairs.mean(),
                    )
                )
    return summary, spent, len(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("outcome", type=Path)
    parser.add_argument(
        "--journal",
        type=Path,
        help="Write a new archive from a finished live journal before replay",
    )
    parser.add_argument("--summary", type=Path)
    args = parser.parse_args()
    if args.journal:
        archive(args.journal, args.archive)
    values, cost, calls = audit(args.archive, args.outcome)
    if args.summary:
        with args.summary.open("w", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(
                [
                    "layout",
                    "draws",
                    "first_round",
                    "last_round",
                    "overflow",
                    "same_destination",
                ]
            )
            writer.writerows(values)
    print(
        f"{calls} archived calls, ${cost} recorded cost, {len(values)} descriptive summaries"
    )
