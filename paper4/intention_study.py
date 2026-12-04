"""Two-stage, simultaneous depot choice. Offline replay is the default."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import ExitStack
from decimal import Decimal
import fcntl
import gzip
import json
import os
import sqlite3
from pathlib import Path

import numpy as np

from audience_study import ROUTES, preflight
from model_pilot import Journal
from swarm_game import CAPACITY, FAMILIES, LETTERS, world
from swarm_journal import SwarmJournal, missing_records
from swarm_run import swarm_body

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "intention-evidence"
SEEDS = range(43000, 43032)
ARMS = ("own", "partner")
BUDGET = {"claude": "1.40", "openai-mini": ".65", "deepseek": ".25", "gemini": ".20"}


def incomplete_length_stop(choice):
    if choice["finish_reason"] != "length":
        return False
    try:
        result = json.loads(choice["message"].get("content") or "")
    except ValueError:
        return True
    return not (isinstance(result, dict) and result.get("depot") in list(LETTERS))


class IntentionJournal(SwarmJournal):
    """Retain billed length stops that supplied no action before retrying the same body."""

    def __init__(self, path, key, *, settled_budget, **kwargs):
        with sqlite3.connect(path) as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS empty_replies "
                "(id TEXT, body TEXT, reserved TEXT, response TEXT)"
            )
            paid = sum((Decimal(str(json.loads(r)["usage"]["cost"]))
                        for (r,) in db.execute("SELECT response FROM empty_replies")), Decimal(0))
        super().__init__(path, key, settled_budget=settled_budget-paid, **kwargs)

    def collect(self, ident, info):
        while True:
            try:
                return super().collect(ident, info)
            except (AttributeError, ValueError):
                with self.lock, self.conn:
                    row = self.conn.execute(
                        "SELECT id,body,reserved,response FROM calls WHERE id=?", (ident,)
                    ).fetchone()
                    if not row or not row[3]:
                        raise
                    payload = json.loads(row[3])
                    choice, = payload["choices"]
                    if not incomplete_length_stop(choice):
                        raise
                    prior = self.conn.execute(
                        "SELECT count(*) FROM empty_replies WHERE id=?", (ident,)
                    ).fetchone()[0]
                    if prior >= 3:
                        raise RuntimeError(f"No destination after four attempts at {ident}")
                    self.conn.execute("INSERT INTO empty_replies VALUES (?,?,?,?)", row)
                    self.conn.execute("DELETE FROM calls WHERE id=?", (ident,))
                    self.settled_budget -= Decimal(str(payload["usage"]["cost"]))


def initial_jobs(seeds=SEEDS):
    jobs = {}
    for seed in seeds:
        w = world(seed)
        sample = w.initial[w.samples[0, w.board_order[0]]]
        for j, actor in enumerate(w.shifts[0]):
            family = FAMILIES[w.mixed[0, j]]
            info = dict(
                columns=list(LETTERS), total_teams=200, number_allowed_to_move=50,
                rules="All 50 eligible teams share this survey. The other 150 teams stay put. "
                "First announce a provisional depot. Next, all 50 teams will see the same "
                "board counting 50 provisional destinations. The board may come from your "
                "shift or another shift under the same rules. Each team will then submit "
                "one final choice simultaneously. Only those final destinations earn points.",
                sample_size=20, observed_sample_counts=np.bincount(sample, minlength=4).tolist(),
                capacity=CAPACITY.tolist(), current_depot=LETTERS[w.initial[actor]],
                your_bonus=w.bonus[actor].tolist(),
            )
            ident = f"{seed}/{actor}/announce"
            body = swarm_body(family, ident, info)
            prompt = body["messages"][-1]["content"]
            assert prompt.endswith("Which depot do you choose?")
            body["messages"][-1]["content"] = prompt.removesuffix("Which depot do you choose?") + "Which provisional depot do you announce?"
            jobs[ident] = family, body
    return jobs


def answer(record):
    return record["response"]["choices"][0]["message"]["content"]


def destination(record):
    return LETTERS.index(json.loads(answer(record))["depot"])


def revision_jobs(initial, records, seeds=SEEDS):
    tallies = {s: np.zeros(4, dtype=int) for s in seeds}
    for ident in initial:
        seed = int(ident.split("/")[0])
        tallies[seed][destination(records[ident])] += 1
    assert all(t.sum() == 50 for t in tallies.values())
    jobs = {}
    for ident, (family, original) in initial.items():
        seed, actor, _ = ident.split("/")
        for arm in ARMS:
            donor = int(seed) if arm == "own" else int(seed) ^ 1
            counts = ", ".join(f"{d} = {n}" for d, n in zip(LETTERS, tallies[donor]))
            prompt = (f"The public board of 50 provisional destinations reads {counts}. "
                      "Everyone choosing now sees this same board. No final choices have been "
                      "submitted yet. You may keep your provisional destination or revise it. "
                      "Which depot is your final choice?")
            messages = original["messages"] + [
                dict(role="assistant", content=answer(records[ident])), dict(role="user", content=prompt)
            ]
            jobs[f"{seed}/{actor}/{arm}"] = family, dict(original, messages=messages)
    return jobs


def collect(jobs, journals, pools, shuffle_seed):
    order = list(jobs)
    np.random.default_rng(shuffle_seed).shuffle(order)
    futures = {}
    for ident in order:
        family, body = jobs[ident]
        future = pools[family].submit(journals[family].collect, ident, {"wire": body})
        futures[future] = ident
    for i, future in enumerate(as_completed(futures), 1):
        future.result()
        if i % 400 == 0:
            print(f"{i}/{len(jobs)} decisions available", flush=True)


def from_journals(journals):
    records = {}
    for family, journal in journals.items():
        for ident, body, reserved, response in journal.conn.execute(
            "SELECT id,body,reserved,response FROM calls WHERE response IS NOT NULL ORDER BY id"
        ):
            records[ident] = dict(id=ident, family=family, request=json.loads(body),
                                  reserved=reserved, response=json.loads(response))
    return records


def live(directory):
    run_study(directory, EVIDENCE, BUDGET, initial_jobs(), revision_jobs, verify, 43101)


def run_study(directory, evidence, budget, initial, make_revisions, verify_records, shuffle_seed,
              start_interval=.13, workers=8):
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / "study.lock").open("a") as lock, ExitStack() as stack:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        key = os.environ["OPENROUTER_API_KEY"]
        journals, pools = {}, {}
        for f in FAMILIES:
            route = ROUTES[f]
            preflight(route, key)
            journals[f] = IntentionJournal(directory / f"{f}.sqlite", key,
                                       settled_budget=Decimal(budget[f]),
                                       body_factory=lambda info: info["wire"],
                                       accepted_models={route.slug, route.canonical},
                                       start_interval=start_interval)
            stack.callback(journals[f].conn.close)
            pools[f] = stack.enter_context(ThreadPoolExecutor(max_workers=workers))
        collect(initial, journals, pools, shuffle_seed)
        revised = make_revisions(initial, from_journals(journals))
        collect(revised, journals, pools, shuffle_seed + 1)
        records = from_journals(journals)
        verify_records(records)
        evidence.mkdir(exist_ok=True)
        path = evidence / "calls.jsonl.gz"
        temporary = path.with_suffix(".tmp")
        with gzip.open(temporary, "wt") as out:
            for ident in sorted(records):
                print(json.dumps(records[ident], separators=(",", ":")), file=out)
        temporary.replace(path)
        missing = [dict(family=f, **r) for f in FAMILIES for r in missing_records(directory / f"{f}.sqlite")]
        with gzip.open(evidence / "incomplete-replies.jsonl.gz", "wt") as out:
            for family, journal in journals.items():
                for ident, body, reserve, response in journal.conn.execute(
                    "SELECT id,body,reserved,response FROM empty_replies ORDER BY id,rowid"
                ):
                    print(json.dumps(dict(id=ident, family=family, request=json.loads(body),
                                          reserved=reserve, response=json.loads(response))), file=out)
        (evidence / "unanswered.json").write_text(json.dumps(missing, indent=2) + "\n")


def verify(records):
    jobs = initial_jobs()
    jobs.update(revision_jobs(jobs, records))
    assert records.keys() == jobs.keys() and len(jobs) == 4800
    verify_jobs(jobs, records)


def verify_jobs(jobs, records):
    assert jobs.keys() == records.keys()
    for ident, (family, body) in jobs.items():
        r = records[ident]
        assert r["request"] == body and r["family"] == family
        route = ROUTES[family]
        Journal.decode(r["response"], Decimal(r["reserved"]), {route.slug, route.canonical})


def load(evidence=EVIDENCE, verify_records=verify):
    with gzip.open(evidence / "calls.jsonl.gz", "rt") as source:
        rows = list(map(json.loads, source))
    records = {r["id"]: r for r in rows}
    assert len(rows) == len(records)
    verify_records(records)
    return records


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", type=Path, metavar="JOURNAL_DIRECTORY")
    args = parser.parse_args()
    if args.live:
        live(args.live)
    else:
        print(f"Verified {len(load())} archived decisions.")
