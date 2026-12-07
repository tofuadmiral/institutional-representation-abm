import collections
import itertools
import unittest
from fractions import Fraction

from assignment_stake import COST, TIE, SCHEDULES, task, tasks, worlds
from followup import configure
from study import MODELS, digest


class AssignmentStakeDesign(unittest.TestCase):
    def test_frozen_assignments_and_balance(self):
        expected = [(COST, 192, 'd819e404aca5461a24ffdff18c34626a46772b8f807b8eef9b984ea85aa21197'),
                    (TIE, 48, 'e02cec8df5cd68f1dac6543d89dc4b40f133e1806835ff60e0c725affd3a38e6')]
        for stage, n, sha in expected:
            jobs = configure(tasks(stage), 'none')
            self.assertEqual(digest(jobs), sha)
            self.assertEqual(len({t['uid'] for t in jobs}), n)
            self.assertEqual(collections.Counter(t['model'] for t in jobs), dict.fromkeys(MODELS, n//4))
            cohort = [w for w in worlds() if stage == COST or w['ties']]
            for field in ('reference', 'first'):
                counted = collections.Counter(w['reference'] if field == 'reference' else w['own'] == w['badges'][0]
                                              for w in cohort)
                self.assertEqual(set(counted.values()), {len(cohort)//2})

    def test_ask_changes_only_identity_and_calibration(self):
        for w, stage in itertools.product(worlds(), (COST, TIE)):
            prefix = set()
            for schedule in SCHEDULES[stage]:
                t = task(w, stage, schedule)
                prefix.add(t['user'].split('Next-shift Map operator')[0])
                ref = t['reference']
                alt = 'B' if ref == 'A' else 'A'
                self.assertEqual(tuple(int(t['rosters'][p] == t['own']) for p in (ref,alt)), tuple(map(int,schedule)))
                gain = [x-y for x,y in zip(t['scores'][alt], t['scores'][ref])]
                self.assertEqual(sorted(gain), [0, int(stage == COST)])
                for p in 'AB':
                    a,b = t['scores'][p]
                    self.assertIn(f'{p} gives {a} or {b}, expected {(a+b)/2:g}', t['user'])
                for bonus in (Fraction(1,4), Fraction(1)):
                    advantage = -Fraction(sum(gain),2) + bonus * (int(schedule[0])-int(schedule[1]))
                    if stage == COST:
                        self.assertEqual(advantage > 0, bonus > Fraction(1,2) and schedule == '10')
                    else:
                        self.assertEqual(advantage > 0, schedule == '10')
            self.assertEqual(len(prefix), 1)
