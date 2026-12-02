"""Offline checks for the live-call boundary; no network or credentials required."""

import unittest
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from model_pilot import Journal, MODEL, qualification, request_body, swarm, mock


class FakeReply:
    status_code = 200

    def __init__(self, text='{"depot":"B"}'):
        self.text = text

    def json(self):
        return {
            "model": MODEL,
            "choices": [{"message": {"content": self.text}, "finish_reason": "stop"}],
            "usage": {"cost": 0.00001},
        }


class PilotTests(unittest.TestCase):
    def journal(self, path):
        journal = Journal(path, "fixture")
        self.addCleanup(journal.conn.close)
        return journal

    def test_completed_response_is_replayed_without_resending(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "journal.sqlite"
            j = self.journal(path)
            with patch("model_pilot.requests.post", return_value=FakeReply()) as send:
                self.assertEqual(j.choose("action", {"sample": [1, 2, 3, 4]}), 1)
                self.assertEqual(
                    self.journal(path).choose("action", {"sample": [1, 2, 3, 4]}),
                    1,
                )
                self.assertEqual(send.call_count, 1)
                with self.assertRaisesRegex(RuntimeError, "mismatch"):
                    j.choose("action", {"sample": [4, 3, 2, 1]})
                self.assertEqual(send.call_count, 1)

    def test_ambiguous_send_blocks_resumption(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "journal.sqlite"
            j = self.journal(path)
            with patch("model_pilot.requests.post", side_effect=TimeoutError):
                with self.assertRaises(TimeoutError):
                    j.choose("action", {})
            with self.assertRaisesRegex(RuntimeError, "Unresolved dispatch"):
                Journal(path, "fixture")

    def test_rate_rejection_retains_reservation_and_allows_a_retry(self):
        with TemporaryDirectory() as tmp:
            j = self.journal(Path(tmp) / "journal.sqlite")
            limited = FakeReply()
            limited.status_code = 429
            limited.headers = {"Retry-After": "2"}
            with (
                patch(
                    "model_pilot.requests.post", side_effect=[limited, FakeReply()]
                ) as send,
                patch("model_pilot.time.sleep") as sleep,
            ):
                self.assertEqual(j.choose("a", {}), 1)
                self.assertEqual(j.choose("a", {}), 1)
            self.assertEqual(send.call_count, 2)
            sleep.assert_called_once_with(5)
            self.assertEqual(
                j.conn.execute("SELECT id,status FROM rejections").fetchall(),
                [("a", 429)],
            )
            self.assertEqual(
                j.conn.execute("SELECT count(*) FROM calls").fetchone()[0], 1
            )

    def test_invalid_action_never_becomes_a_choice(self):
        with TemporaryDirectory() as tmp:
            j = self.journal(Path(tmp) / "journal.sqlite")
            with patch(
                "model_pilot.requests.post", return_value=FakeReply("B or C")
            ) as send:
                with self.assertRaisesRegex(ValueError, "invalid action"):
                    j.choose("action", {})
                with self.assertRaisesRegex(RuntimeError, "paused"):
                    j.choose("another", {})
                self.assertEqual(send.call_count, 1)

    def test_reservation_exhaustion_blocks_dispatch(self):
        with TemporaryDirectory() as tmp:
            j = self.journal(Path(tmp) / "journal.sqlite")
            with (
                patch("model_pilot.CAP", 0),
                patch("model_pilot.requests.post") as send,
            ):
                with self.assertRaisesRegex(RuntimeError, "reservation cap"):
                    j.choose("action", {})
                send.assert_not_called()

    def test_alternate_model_uses_its_own_prices_and_identity(self):
        def alternate(info):
            body = request_body(info, "test/alternate")
            body["provider"]["max_price"].update(prompt=1, completion=5)
            return body

        with TemporaryDirectory() as tmp:
            j = Journal(
                Path(tmp) / "journal.sqlite",
                "fixture",
                body_factory=alternate,
                accepted_models={"test/alternate"},
                settled_budget=Decimal("0.25"),
            )
            self.addCleanup(j.conn.close)
            reply = FakeReply()
            payload = reply.json()
            payload["model"] = "test/alternate"
            with (
                patch.object(reply, "json", return_value=payload),
                patch("model_pilot.requests.post", return_value=reply),
            ):
                self.assertEqual(j.choose("a", {}), 1)
            body, reserved = j.conn.execute(
                "SELECT body,reserved FROM calls"
            ).fetchone()
            self.assertEqual(
                Decimal(reserved), Decimal(len(body.encode()) + 1024 + 64 * 5) / 1000000
            )
            with self.assertRaisesRegex(ValueError, "model identity"):
                Journal.decode(payload, Decimal(reserved))

    def test_short_frame_uses_all_200_agents_in_every_arm(self):
        rows = swarm(mock, 24001, 1)
        for layout in ["nested", "crossed"]:
            for size in [20, 100]:
                arm = [r for r in rows if r["layout"] == layout and r["draws"] == size]
                self.assertEqual(len(arm), 8)
                for cycle in [arm[:4], arm[4:]]:
                    self.assertEqual(
                        sorted(i for row in cycle for i in row["eligible"]),
                        list(range(200)),
                    )
        with self.assertRaisesRegex(RuntimeError, "Qualification"):
            qualification(lambda key, info: 0)


if __name__ == "__main__":
    unittest.main()
