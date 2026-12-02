from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import requests

from swarm_journal import SwarmJournal, missing_records
from test_model_pilot import FakeReply


class JournalTests(unittest.TestCase):
    def test_missing_response_keeps_full_reservation_and_same_request(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "journal.sqlite"
            j = SwarmJournal(path, "fixture", settled_budget=Decimal("1"))
            with (
                patch(
                    "model_pilot.requests.post",
                    side_effect=[requests.Timeout("timeout"), FakeReply()],
                ) as send,
                patch("swarm_journal.time.sleep"),
            ):
                self.assertEqual(j.collect("a", {}), 1)
                self.assertEqual(send.call_count, 2)
                self.assertEqual(send.call_args_list[0], send.call_args_list[1])
            failures = missing_records(path)
            self.assertEqual(len(failures), 1)
            bound = Decimal(failures[0]["reserved"])
            self.assertEqual(j.settled_budget, Decimal("1") - bound)
            j.conn.close()
            j = SwarmJournal(path, "fixture", settled_budget=Decimal("1"))
            with patch("model_pilot.requests.post") as send:
                self.assertEqual(j.collect("a", {}), 1)
                send.assert_not_called()
            self.assertEqual(j.settled_budget, Decimal("1") - bound)
            j.conn.close()


if __name__ == "__main__":
    unittest.main()
