"""Bound retries for missing transport replies and retain their full possible charges."""

from decimal import Decimal
from contextlib import closing
import json
import re
import sqlite3
import time

import requests

from model_pilot import Journal, RateLimited


class SwarmJournal(Journal):
    """The runner must hold its exclusive process lock throughout this journal's life."""

    def __init__(self, path, key, *, settled_budget, **kwargs):
        with closing(sqlite3.connect(path)) as conn, conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS unanswered "
                "(id TEXT, body TEXT, reserved TEXT, reason TEXT, recorded_at REAL)"
            )
            has_calls = conn.execute(
                "SELECT count(*) FROM sqlite_master WHERE type='table' AND name='calls'"
            ).fetchone()[0]
            if has_calls:
                # The exclusive runner has established that the earlier process exited.
                # Keep the entire amount available to the provider for each missing reply.
                conn.execute(
                    "INSERT INTO unanswered SELECT id,body,reserved,?,? FROM calls WHERE response IS NULL",
                    ("previous process ended without a saved reply", time.time()),
                )
                conn.execute("DELETE FROM calls WHERE response IS NULL")
            reserved = sum(
                (
                    Decimal(v)
                    for (v,) in conn.execute("SELECT reserved FROM unanswered")
                ),
                Decimal(0),
            )
        super().__init__(path, key, settled_budget=settled_budget - reserved, **kwargs)

    def collect(self, ident, info):
        with self.lock:
            failures = self.conn.execute(
                "SELECT count(*) FROM unanswered WHERE id=?", (ident,)
            ).fetchone()[0]
        if failures > 2:
            raise RuntimeError(f"Missing-response retry limit at {ident}")
        for attempt in range(20):
            try:
                return self._choose(ident, dict(info, request_id=ident))
            except RateLimited as error:
                if attempt == 19:
                    raise
                time.sleep(max(error.delay, min(60, 2**attempt)))
            except (requests.RequestException, RuntimeError) as error:
                status = re.match(r"OpenRouter returned HTTP (\d+) at ", str(error))
                if isinstance(error, requests.RequestException):
                    reason = type(error).__name__
                elif status and int(status[1]) in (408, 500, 502, 503, 504):
                    reason = "HTTP " + status[1]
                else:
                    raise
                with self.lock, self.conn:
                    row = self.conn.execute(
                        "SELECT body,reserved FROM calls WHERE id=? AND response IS NULL",
                        (ident,),
                    ).fetchone()
                    if row is None:
                        raise
                    self.conn.execute(
                        "INSERT INTO unanswered VALUES(?,?,?,?,?)",
                        (ident, *row, reason, time.time()),
                    )
                    self.conn.execute(
                        "DELETE FROM calls WHERE id=? AND response IS NULL", (ident,)
                    )
                    self.settled_budget -= Decimal(row[1])
                failures += 1
                if failures > 2:
                    raise
                time.sleep(min(60, 5 * 2**failures))
        raise AssertionError("Exhausted attempts")


def missing_records(path):
    with closing(
        sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    ) as conn:
        if not conn.execute(
            "SELECT count(*) FROM sqlite_master WHERE type='table' AND name='unanswered'"
        ).fetchone()[0]:
            return []
        return [
            dict(
                id=i,
                request=json.loads(body),
                reserved=limit,
                reason=reason,
                recorded_at=t,
            )
            for i, body, limit, reason, t in conn.execute(
                "SELECT id,body,reserved,reason,recorded_at FROM unanswered ORDER BY id,recorded_at"
            )
        ]
