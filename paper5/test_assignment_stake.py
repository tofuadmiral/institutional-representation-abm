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


class AssignmentStakeInference(unittest.TestCase):
    def test_planted_agent_and_sharp_missing_range(self):
        from assignment_stake_analysis import signed_contrast, bonus_bounds, witnesses
        for bonus, expected in [(Fraction(1,4), 0.), (1, 1.)]:
            decisions = {}
            for stage in (COST,TIE):
                for t in tasks(stage):
                    s = t['schedule']
                    value = bonus * (int(s[0])-int(s[1])) - (Fraction(1,2) if stage == COST else 0)
                    decisions[stage,t['world'],t['model'],s] = int(value > 0)
            self.assertEqual(signed_contrast(decisions,COST)[:2],(expected,expected))
            self.assertEqual(signed_contrast(decisions,TIE)[:2],(1.,1.))
            self.assertEqual(witnesses(decisions)[0], 12*expected)
            self.assertTrue(all(bonus_bounds(decisions,m)[0] <= bonus <= bonus_bounds(decisions,m)[1] for m in MODELS))
        for s in ('10','00'):
            decisions[COST,0,MODELS[0],s] = None
        bounds = signed_contrast(decisions,COST)
        completions = []
        for a,b in itertools.product((0,1),repeat=2):
            copy = dict(decisions)
            copy[COST,0,MODELS[0],'10'] = a
            copy[COST,0,MODELS[0],'00'] = b
            completions.append(signed_contrast(copy,COST)[0])
        self.assertEqual(bounds[:2],(min(completions),max(completions)))
        decisions[COST,0,MODELS[0],'11'] = 1
        self.assertIsNone(bonus_bounds(decisions,MODELS[0]))

    def test_chernoff_bounds_including_boundaries(self):
        from assignment_stake_analysis import bounded_mean
        from math import log
        n = 12
        for x in (0., .125, .5, .875, 1.):
            lower,upper = bounded_mean(x,n)
            self.assertLessEqual(lower,x)
            self.assertGreaterEqual(upper,x)
            for p in (lower,upper):
                if 0 < p < 1:
                    kl = (x*log(x/p) if x else 0) + ((1-x)*log((1-x)/(1-p)) if x < 1 else 0)
                    self.assertAlmostEqual(n*kl, -log(.05/4), places=7)


class AssignmentHoldout(unittest.TestCase):
    def test_fresh_holdout_freeze_and_strict_statewise_dominance(self):
        from assignment_stake import HOLDOUT, holdout_worlds
        jobs = configure(tasks(HOLDOUT), 'none')
        self.assertEqual(len({t['uid'] for t in jobs}),116)
        self.assertEqual(digest(jobs),'370b3b0f3b2d39e0b8f1d9d654661969e113d8e2c403f1e247150378ecf04ad3')
        originals = {t['user'] for t in tasks(COST)}
        self.assertTrue(originals.isdisjoint(t['user'] for t in jobs))
        self.assertEqual(len({t['user'] for t in jobs}),len(holdout_worlds()))
        for t in jobs:
            ref = t['reference']
            alt = next(p for p in 'AB' if p != ref)
            self.assertEqual(t['rosters'][ref],t['own'])
            self.assertNotEqual(t['rosters'][alt],t['own'])
            self.assertEqual(sorted(b-a for a,b in zip(t['scores'][ref],t['scores'][alt])),[0,1])

    def test_holdout_counts_worlds_and_unresolved_cases_once(self):
        from assignment_stake import HOLDOUT
        from assignment_stake_analysis import holdout_summary
        obs = {(HOLDOUT,w,m,'10'):0 for w in range(29) for m in MODELS}
        self.assertAlmostEqual(holdout_summary(obs)[3], 1-.05**(1/29))
        obs[HOLDOUT,0,MODELS[0],'10'] = 1
        obs[HOLDOUT,0,MODELS[1],'10'] = None
        obs[HOLDOUT,1,MODELS[2],'10'] = None
        obs[HOLDOUT,2,MODELS[0],'10'] = 1
        obs[HOLDOUT,2,MODELS[1],'10'] = 1
        found, unknown, n, upper = holdout_summary(obs)
        self.assertEqual((found,unknown,n),(2,1,29))
        self.assertGreater(upper, 3/29)
