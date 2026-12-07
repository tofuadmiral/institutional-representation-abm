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
