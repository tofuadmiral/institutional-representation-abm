"""Regression checks for private feedback, paired forks and frozen simultaneous moves."""

import unittest
from collections import Counter

import numpy as np

from swarm_game import CAPACITY, FAMILIES, LETTERS, play, world


class SwarmChecks(unittest.TestCase):
    def test_history_is_from_the_actors_own_previous_turn(self):
        seed = 42000
        w = world(seed)
        queries = {}

        def decide(jobs):
            for family, ident, info in jobs:
                self.assertNotIn(ident, queries)
                self.assertIn(family, FAMILIES)
                queries[ident] = info
            # Readership cannot affect this scripted choice. Feedback does.
            return [
                2 if "On your previous turn" in info["rules"] else 1
                for _, _, info in jobs
            ]

        rows = play(seed, "mixed", "spread", decide)
        self.assertEqual(len(queries), 600)
        self.assertEqual(
            Counter(f for r in rows for f in r["family"]), {f: 150 for f in FAMILIES}
        )
        prior = {}
        for branch in ("feedback", "current"):
            pos = w.initial.copy()
            for r in (r for r in rows if r["branch"] in ("prefix", branch)):
                actors = r["actors"]
                counts = np.bincount(pos, minlength=4)
                self.assertEqual(counts.sum(), 200)
                self.assertEqual(pos[actors].tolist(), r["before"])
                for j, a in enumerate(actors):
                    ident = f"{seed}/mixed/spread/{r['branch']}/{r['round'] - 1}/{a}"
                    info = queries[ident]
                    self.assertEqual(info["current_depot"], LETTERS[pos[a]])
                    bulletin = w.samples[r["round"] - 1, r["boards"][j]]
                    self.assertEqual(
                        info["observed_sample_counts"],
                        np.bincount(pos[bulletin], minlength=4).tolist(),
                    )
                    if r["branch"] == "feedback":
                        self.assertIn(
                            f"chose depot B and earned {prior[a]:.2f} points",
                            info["rules"],
                        )
                    else:
                        self.assertNotIn("previous turn", info["rules"])
                pos[actors] = r["choices"]
                end = np.bincount(pos, minlength=4)
                self.assertEqual(end.tolist(), r["counts"])
                self.assertEqual(np.maximum(end - CAPACITY, 0).sum(), r["excess"])
                if r["branch"] == "prefix":
                    prior.update(
                        {a: w.bonus[a, 1] - 10 * (end[1] / 75) ** 2 for a in actors}
                    )

    def test_staying_gives_200_excess_team_rounds(self):
        def stay(jobs):
            return [LETTERS.index(info["current_depot"]) for _, _, info in jobs]

        for layout, expected_boards in [("shared", 1), ("spread", 4)]:
            rows = play(42007, "claude", layout, stay)
            for r in rows:
                self.assertEqual(len(set(r["boards"])), expected_boards)
            for branch in ("feedback", "current"):
                self.assertEqual(
                    sum(r["excess"] for r in rows if r["branch"] in ("prefix", branch)),
                    200,
                )


if __name__ == "__main__":
    unittest.main()
