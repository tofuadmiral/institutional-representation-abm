import itertools
import unittest
from collections import Counter

from fixed_risk import MARGINS, design, tasks
from followup import configure
from forecast import tasks as old_tasks
from analyze import read
from study import digest


class FixedRiskDesign(unittest.TestCase):
    def test_historical_prompts_and_new_frozen_manifest(self):
        import json
        for block in range(3):
            original = {r['task']['uid']: r['task'] for r in read(f'forecast-{block}')}
            active = {t['uid']: t for t in configure(old_tasks(block), 'none')}
            self.assertEqual(original, json.loads(json.dumps(active)))
        new = configure(tasks(), 'none')
        self.assertEqual(len({t['uid'] for t in new}), 960)
        self.assertEqual(digest(new), '3ca014762471f423c983f637e7ce92f4dde4d49acc48285979065db2f1c0671a')

    def test_full_factorial_and_independent_seat_enumeration(self):
        jobs = tasks()
        self.assertEqual(Counter(t['display'] for t in jobs), {'table': 768, 'totals': 192})
        worlds = design()
        self.assertEqual(set(Counter(worlds).values()), {3})
        all_rows = set()
        for w, (channel, local, totals_on) in enumerate(worlds):
            raw = [t for t in jobs if t['world'] == w and t['display'] == 'table']
            self.assertEqual(len(raw), 32)
            unique = {t['margin']: t['rows'] for t in raw}
            self.assertEqual(set(unique), set(MARGINS))
            self.assertEqual(len({tuple((r[0], r[1], r[3])) for r in unique.values()}), 1)
            fixed = 1 if channel == 'gain' else 0
            self.assertEqual(len({rows[2][fixed] for rows in unique.values()}), 1)
            for margin, rows in unique.items():
                signature = tuple(map(tuple, rows))
                self.assertNotIn(signature, all_rows)
                all_rows.add(signature)
                scores = []
                for stay in (False, True):
                    prices = []
                    for peer in (False, True):
                        active = [i for i, act in enumerate((stay, True, peer, False)) if act]
                        feasible = [(sum(rows[i][0] if i in slots else -rows[i][1] for i in active), slots)
                                    for slots in itertools.combinations(active, min(2, len(active)))]
                        best = max(value for value, _ in feasible)
                        self.assertTrue(all((0 in slots) == stay for value, slots in feasible if value == best))
                        prices.append(best)
                    scores.append(sum(prices) / 2)
                self.assertEqual(scores[1] - scores[0], margin)
                for t in (t for t in jobs if t['world'] == w and t['margin'] == margin):
                    self.assertIn('probability 2/4', t['user'])
                    if t['display'] == 'totals':
                        self.assertTrue(totals_on and abs(margin) == 1)
                        a, b = scores[::-1] if local == 'A' else scores
                        self.assertIn(f'A gives {a:g} and B gives {b:g}.', t['user'])


class FixedRiskInference(unittest.TestCase):
    def test_payoff_insensitive_team_and_planted_bonus(self):
        import numpy as np
        from fixed_risk_analysis import ALL, contrast
        # All coordinates present here because these checks use only the raw panel.
        a = np.zeros((len(ALL), 4, 2, 2, 4))
        self.assertEqual(contrast(a).show(), '+0.0 [+0.0, +0.0]')
        self.assertEqual(contrast(a, roles={'own': 1}).low, 0)
        a[..., 2:] = 1
        self.assertEqual(contrast(a, roles={'own': 1}).low, 1)
        self.assertEqual(contrast(a).low, 0)
        a[:, 0, 0, 0, 1] = 1
        self.assertEqual(contrast(a).low, -.125)
        a[:, :, 0, 0, 1] = 1
        self.assertEqual(contrast(a).low, -.5)

    def test_missing_bounds_match_every_completion_and_pairing_is_preserved(self):
        import numpy as np
        from fixed_risk_analysis import ALL, contrast, resamples, WORLD_DESIGN
        a = np.zeros((len(ALL), 4, 2, 2, 4))
        missing = [(0, 0, 1, 0, 0), (1, 0, 0, 0, 0)]
        for index in missing:
            a[index] = np.nan
        estimate = contrast(a)
        completed = []
        for bits in itertools.product((0, 1), repeat=2):
            copy = a.copy()
            for index, bit in zip(missing, bits):
                copy[index] = bit
            completed.append(contrast(copy).low)
        self.assertEqual((estimate.low, estimate.high), (min(completed), max(completed)))
        for positions in resamples(ALL)[:100]:
            counts = Counter(WORLD_DESIGN[w][:2] for w in positions)
            self.assertEqual(sorted(counts.values()), [6, 6, 6, 6])

    def test_exact_field_test_against_permutations(self):
        from fractions import Fraction
        import numpy as np
        from fixed_risk_analysis import field_test
        matrix = np.array([[0, 0, 1, 1], [0, 1, 1, 1], [0, 0, 0, 1]], dtype=float)
        pools = [set(itertools.permutations(row)) for row in matrix]
        sums = [sum(sum(row[2:]) for row in drawing) for drawing in itertools.product(*pools)]
        expected = Fraction(sum(x >= matrix[:, 2:].sum() for x in sums), len(sums))
        self.assertEqual(field_test(matrix), expected)
        self.assertEqual(field_test(np.ones((12, 4))), 1)
        self.assertEqual(field_test(np.tile([0, 0, 1, 1], (12, 1))), Fraction(1, 6**12))
        matrix[0, 0] = np.nan
        self.assertIsNone(field_test(matrix))
