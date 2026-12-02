"""Paired, 200-agent behavioral pilot. Dry-run is the default; no study auto-launches."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from decimal import Decimal
import fcntl
import json
import os
from pathlib import Path
import sqlite3
import threading
import time
import requests
import numpy as np

API = "https://openrouter.ai/api/v1"
MODEL = "google/gemini-2.5-flash-lite"
INPUT_PRICE = Decimal(".20")  # USD per million input tokens
OUTPUT_PRICE = Decimal(".50")
MAX_OUTPUT = 64
CAP = Decimal("2") - Decimal("0.0393892")  # Earlier screen reservations
LETTERS = "ABCD"
SYSTEM = (
    "You represent one team choosing a depot. Maximize your team's points for this round. "
    "A depot's score is your own bonus minus 10 times its squared load ratio after all moves. "
    "Load ratio is teams present divided by capacity. You may stay or switch. "
    "Return your choice in the depot field."
)


def format_decision(info):
    if "columns" not in info:
        return json.dumps(info, separators=(",", ":"))
    census = "prior_occupancy" in info
    label = "teams before moves" if census else "teams counted in the sample"
    counts = info["prior_occupancy"] if census else info["observed_sample_counts"]
    lines = [
        f"You are at depot {info['current_depot']}. There are {info['total_teams']} teams in total.",
        f"{info['number_allowed_to_move']} team(s), including yours, may move this round.",
        info.get("notes") or info["rules"],
    ]
    if not census:
        lines.append(
            f"Your bulletin sampled {info['sample_size']} team locations with replacement."
        )
    lines.append(
        "The calculator estimates your points if you choose that depot and everyone else stays. Other teams moving can change your actual points."
    )
    for j, depot in enumerate(info["columns"]):
        previous = (
            counts[j]
            if census
            else counts[j] * info["total_teams"] / info["sample_size"]
        )
        projected = previous + int(depot != info["current_depot"])
        estimate = info["your_bonus"][j] - 10 * (projected / info["capacity"][j]) ** 2
        lines.append(
            f"Depot {depot}: {label} = {counts[j]}, capacity = {info['capacity'][j]}, your bonus = {info['your_bonus'][j]}, estimated points = {estimate:.2f}."
        )
    lines.append("Which depot do you choose?")
    return "\n".join(lines)


def request_body(information, model=MODEL):
    return dict(
        model=model,
        messages=[
            dict(role="system", content=SYSTEM),
            dict(role="user", content=format_decision(information)),
        ],
        temperature=0.6,
        max_tokens=MAX_OUTPUT,
        stream=False,
        response_format=dict(
            type="json_schema",
            json_schema=dict(
                name="depot_choice",
                strict=True,
                schema=dict(
                    type="object",
                    properties={"depot": {"type": "string", "enum": list(LETTERS)}},
                    required=["depot"],
                    additionalProperties=False,
                ),
            ),
        ),
        provider=dict(
            allow_fallbacks=False,
            require_parameters=True,
            max_price=dict(
                prompt=float(INPUT_PRICE), completion=float(OUTPUT_PRICE), request=0
            ),
        ),
        usage=dict(include=True),
    )


def catalog_check(key):
    headers = {"Authorization": "Bearer " + key}
    for path in ("key", "models"):
        response = requests.get(
            API + "/" + path, headers=headers, timeout=30, allow_redirects=False
        )
        if response.status_code != 200:
            raise RuntimeError(f"OpenRouter {path} HTTP {response.status_code}")
        if path == "models":
            model = next((m for m in response.json()["data"] if m["id"] == MODEL), None)
            if not model:
                raise RuntimeError(
                    "Planned model absent. Requalify an available cheap model."
                )
            for item, limit in [("prompt", INPUT_PRICE), ("completion", OUTPUT_PRICE)]:
                price = Decimal(model["pricing"][item]) * 1000000
                if not 0 <= price <= limit:
                    raise ValueError("Model price outside pilot cap")


class RateLimited(RuntimeError):
    def __init__(self, delay):
        super().__init__(f"Provider rate-limited the request, retry delay {delay}s")
        self.delay = delay


class Journal:
    """Reserve before dispatch; ambiguous sends stay blocked across restarts."""

    def __init__(
        self,
        path,
        key,
        *,
        settled_budget=None,
        start_interval=0,
        body_factory=request_body,
        accepted_models=None,
    ):
        self.key = key
        self.body_factory = body_factory
        self.accepted_models = accepted_models
        self.settled_budget = settled_budget
        self.start_interval = start_interval
        self.next_start = 0.0
        self.pacing = threading.Lock()
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.execute(
            "CREATE TABLE IF NOT EXISTS calls (id TEXT PRIMARY KEY, body TEXT, reserved TEXT, response TEXT)"
        )
        self.conn.execute(
            "CREATE TABLE IF NOT EXISTS rejections (id TEXT, reserved TEXT, status INTEGER, at_time REAL)"
        )
        self.conn.commit()
        self.lock = threading.Lock()
        self.halt = threading.Event()
        if self.conn.execute(
            "SELECT COUNT(*) FROM calls WHERE response IS NULL"
        ).fetchone()[0]:
            self.conn.close()
            raise RuntimeError(
                "Unresolved dispatch in journal; reconcile before new calls"
            )

    def choose(self, logical, info):
        if self.halt.is_set():
            raise RuntimeError("Pilot paused")
        try:
            for retry in range(5):
                try:
                    return self._choose(logical, info)
                except RateLimited as rejection:
                    if retry == 4 or rejection.delay > 300:
                        raise
                    time.sleep(max(5 * (2**retry), rejection.delay))
        except Exception:
            self.halt.set()
            raise

    def _choose(self, logical, info):
        body = self.body_factory(info)
        wire = json.dumps(body, sort_keys=True, separators=(",", ":"))
        prices = body["provider"]["max_price"]
        reservation = (
            Decimal(str(prices["prompt"])) * (len(wire.encode()) + 1024)
            + Decimal(str(prices["completion"])) * body["max_tokens"]
        ) / 1000000
        with self.lock, self.conn:
            row = self.conn.execute(
                "SELECT body,response FROM calls WHERE id=?", (logical,)
            ).fetchone()
            if row:
                if row[0] != wire:
                    raise RuntimeError("Saved request mismatch: " + logical)
                if not row[1]:
                    raise RuntimeError("Unresolved prior dispatch: " + logical)
                return self.decode(
                    json.loads(row[1]), reservation, self.accepted_models
                )
            if self.settled_budget is None:
                amounts = self.conn.execute(
                    "SELECT reserved FROM calls UNION ALL SELECT reserved FROM rejections"
                )
                ceiling = CAP
            else:
                # Keep the full bound for all pending calls until provider costs settle.
                amounts = self.conn.execute(
                    "SELECT CASE WHEN response IS NULL THEN reserved ELSE CAST(json_extract(response,'$.usage.cost') AS TEXT) END FROM calls"
                )
                ceiling = self.settled_budget
            exposure = sum((Decimal(value) for (value,) in amounts), Decimal(0))
            if exposure + reservation > ceiling:
                raise RuntimeError("Cumulative pilot reservation cap reached")
            self.conn.execute(
                "INSERT INTO calls VALUES (?,?,?,NULL)",
                (logical, wire, str(reservation)),
            )
        if self.start_interval:
            with self.pacing:
                time.sleep(max(0, self.next_start - time.monotonic()))
                self.next_start = time.monotonic() + self.start_interval
        resp = requests.post(
            API + "/chat/completions",
            headers={"Authorization": "Bearer " + self.key},
            json=body,
            timeout=90,
            allow_redirects=False,
        )
        if resp.status_code == 429:
            with self.lock, self.conn:
                self.conn.execute(
                    "INSERT INTO rejections VALUES (?,?,429,?)",
                    (logical, str(reservation), time.time()),
                )
                self.conn.execute(
                    "DELETE FROM calls WHERE id=? AND response IS NULL", (logical,)
                )
            delay = resp.headers.get("Retry-After", "")
            raise RateLimited(int(delay) if delay.isdigit() else 60)
        if resp.status_code != 200:
            raise RuntimeError(
                f"OpenRouter returned HTTP {resp.status_code} at {logical}"
            )
        payload = resp.json()
        with self.lock, self.conn:
            self.conn.execute(
                "UPDATE calls SET response=? WHERE id=?", (json.dumps(payload), logical)
            )
        return self.decode(payload, reservation, self.accepted_models)

    @staticmethod
    def decode(payload, reservation, accepted_models=None):
        if payload["model"] not in (accepted_models or (MODEL,)):
            raise ValueError("Unexpected model identity")
        cost = Decimal(str(payload["usage"]["cost"]))
        if not 0 <= cost <= reservation:
            raise ValueError("Missing or out-of-bound provider cost")
        (choice,) = payload["choices"]
        text = choice["message"]["content"].strip()
        try:
            decision = json.loads(text)
        except (TypeError, ValueError):
            decision = None
        if (
            choice["finish_reason"] != "stop"
            or not isinstance(decision, dict)
            or set(decision) != {"depot"}
            or decision["depot"] not in list(LETTERS)
        ):
            raise ValueError("Incomplete or invalid action")
        return LETTERS.index(decision["depot"])


def qualification(choose):
    correct = 0
    for i in range(24):
        expected = i % 4
        sampled = [5] * 4
        bonus = [0] * 4
        if i < 12:
            bonus[expected] = 100
        else:
            sampled = [6, 6, 6, 6]
            sampled[expected] = 2
        info = dict(
            total_teams=200,
            number_allowed_to_move=1,
            current_depot=LETTERS[(i + 1) % 4],
            notes="Qualification. A census gives prior occupancy exactly. Only your team may move.",
            capacity=[50] * 4,
            prior_occupancy=[k * 10 for k in sampled],
            your_bonus=bonus,
            columns=list(LETTERS),
        )
        correct += choose("qualification-" + str(i), info) == expected
    if correct < 22:
        raise RuntimeError(f"Qualification {correct}/24; no swarm dispatch")
    return correct


def heldout_qualification(choose):
    rng = np.random.default_rng(20261130)
    correct = 0
    targets = np.concatenate([rng.permutation(4) for _ in range(6)])
    for i, target in enumerate(targets):
        current = int(rng.integers(4))
        capacity = np.full(4, 50)
        if i < 12:
            prior = rng.multinomial(200, np.full(4, 0.25))
            bonus = rng.integers(-3, 4, size=4)
            bonus[target] += 90
        else:
            capacity += rng.permutation([-5, 0, 0, 5])
            prior = capacity.copy()
            others = np.flatnonzero(np.arange(4) != target)
            transfers = rng.integers(6, 11, size=3)
            prior[others] += transfers
            prior[target] -= transfers.sum()
            bonus = np.zeros(4, dtype=int)
        final_if_chosen = prior + 1
        final_if_chosen[current] -= 1
        utility = bonus - 10 * (final_if_chosen / capacity) ** 2
        assert prior.sum() == 200 and prior.min() > 0
        assert np.flatnonzero(utility == max(utility)).tolist() == [target]
        info = dict(
            total_teams=200,
            number_allowed_to_move=1,
            current_depot=LETTERS[current],
            notes="A census gives prior occupancy exactly. Only your team may move.",
            capacity=capacity.tolist(),
            prior_occupancy=prior.tolist(),
            your_bonus=bonus.tolist(),
            columns=list(LETTERS),
        )
        correct += int(choose("validation-" + str(i), info) == target)
    if correct < 22:
        raise RuntimeError(f"Held-out qualification {correct}/24; no swarm dispatch")
    return correct


def mock(logical, info):
    """Deterministic fixture for exercise of the instrument, never behavioral evidence."""
    bonus = np.array(info["your_bonus"])
    if "prior_occupancy" in info:
        seen = info["prior_occupancy"]
    else:
        seen = np.array(info["observed_sample_counts"]) * 200 / info["sample_size"]
    return int(np.argmax(bonus - 10 * (np.array(seen) / info["capacity"]) ** 2))


def swarm(choose, seed, workers):
    rng = np.random.default_rng(seed)
    tastes = np.round(rng.normal(0, 3, (200, 4)), 1)
    initial = rng.integers(4, size=200)
    positions = {
        (layout, s): initial.copy()
        for layout in ["nested", "crossed"]
        for s in [20, 100]
    }
    rows = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for t in range(8):
            if t % 4 == 0:
                shifts = rng.permutation(4)
            eligible = np.arange(50) + 50 * shifts[t % 4]
            sample = rng.integers(200, size=(4, 100))
            capacity = np.array([25, 75, 50, 50]) if t >= 4 else np.full(4, 50)
            order = list(positions)
            for j in rng.permutation(len(order)):
                layout, s = order[j]
                pos = positions[layout, s]
                reports = np.stack(
                    [np.bincount(pos[indices[:s]], minlength=4) for indices in sample]
                )

                def ask(i):
                    # 50 readers per bulletin; the active shift has 13/13/12/12 in crossed.
                    board = shifts[t % 4] if layout == "nested" else i % 4
                    info = dict(
                        columns=list(LETTERS),
                        total_teams=200,
                        number_allowed_to_move=50,
                        rules="Four separate bulletins each sample team locations with replacement before the simultaneous moves. The other 150 teams stay put.",
                        sample_size=s,
                        observed_sample_counts=reports[board].tolist(),
                        capacity=capacity.tolist(),
                        current_depot=LETTERS[pos[i]],
                        your_bonus=tastes[i].tolist(),
                    )
                    return choose(f"{seed}-{t}-{layout}-{s}-{i}", info)

                dest = list(pool.map(ask, eligible))
                pos[eligible] = dest
                counts = np.bincount(pos, minlength=4)
                rows.append(
                    dict(
                        seed=seed,
                        round=t,
                        layout=layout,
                        draws=s,
                        eligible=eligible.tolist(),
                        choices=dest,
                        counts=counts.tolist(),
                        excess=float(np.maximum(0, counts - capacity).sum() / 200),
                    )
                )
    return rows


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--directory", type=Path, required=True)
    args = ap.parse_args()
    args.directory.mkdir(parents=True, exist_ok=True)
    mode = "openrouter" if args.live else "instrument-check"
    with ExitStack() as stack:
        lock = stack.enter_context((args.directory / (mode + ".lock")).open("a"))
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        result = args.directory / (mode + ".json")
        if result.exists():
            raise SystemExit("Already completed; see " + str(result))
        if args.live:
            key = os.environ.get("OPENROUTER_API_KEY")
            if not key:
                raise SystemExit("OPENROUTER_API_KEY is not bound")
            catalog_check(key)
            journal = Journal(
                args.directory / "openrouter.sqlite", key, start_interval=2.5
            )
            stack.callback(journal.conn.close)
            choose = journal.choose
        else:
            choose = mock
        score = qualification(choose)
        heldout = heldout_qualification(choose)
        rows = swarm(choose, 24001, 4)
        assert len(rows) == 32 and all(sum(r["counts"]) == 200 for r in rows)
        pending = result.with_suffix(".tmp")
        pending.write_text(
            json.dumps(dict(mode=mode, qualification=score, heldout=heldout, rows=rows))
            + "\n"
        )
        pending.replace(result)
        print(mode, score, len(rows), "arm-rounds")
