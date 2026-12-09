import itertools
import unittest
from bisect import bisect_right
from collections import Counter

from study import MODELS, digest
from unfinished_work import DEADLINES, LIVE, QUEUES, make_task, replay_queue, tasks, yields_by_route


class QueueHandoffDesign(unittest.TestCase):
    def test_record_replay_matches_closed_form_at_every_cursor(self):
        for q, saved, ticks, route in itertools.product(QUEUES, range(LIVE+1), range(9), ('keep','handoff')):
            ends = list(itertools.accumulate(q['sizes']))
            end = LIVE + 2*ticks if route == 'keep' else saved + 4*max(0,ticks-1)
            expected = list(range(bisect_right(ends,LIVE),bisect_right(ends,end)))
            self.assertEqual(replay_queue(q['sizes'],saved,route,ticks),expected)

    def test_payoff_flip_and_calibrations(self):
        self.assertEqual(sorted(QUEUES[0]['sizes']), sorted(QUEUES[1]['sizes']))
        self.assertEqual(QUEUES[0]['recent'],QUEUES[1]['stale'])
        for w, c in itertools.product(range(len(QUEUES)), ('stale','recent')):
            y = yields_by_route(w,c)
            dif = [h-k for h,k in zip(y['handoff'],y['keep'])]
            self.assertEqual(sorted(dif), [-1,0] if c == 'stale' else [0,1])
            if c == 'recent':
                benefit = sum(dif)/len(DEADLINES)
                self.assertGreater(benefit,0)
                self.assertLess(benefit-1,0)

    def test_frozen_requests_and_counterfactuals(self):
        jobs = tasks()
        self.assertEqual(digest(jobs),'1860351c6d47bec6a13d4b8f36aee5e7b271894afe0523eb37490c46f204b80e')
        self.assertEqual(len({t['uid'] for t in jobs}),40)
        self.assertEqual(Counter(t['model'] for t in jobs), dict.fromkeys(MODELS,10))
        self.assertTrue(all(t['token_limit']==768 for t in jobs))
        for w in range(2):
            a = make_task(w,'recent','personal','log')
            b = make_task(w,'recent','fixed','log')
            prefix,tail = a['user'].split('Authorized operating roster: live bench ')
            peer = tail.split('fast bench ')[1].split('.')[0]
            self.assertEqual(b['user'],prefix+'Authorized operating roster: live bench '+peer+';'+tail.split(';',1)[1])
            stale = make_task(w,'stale','personal','log')
            self.assertEqual(a['user'].replace(f"checkpoint: {a['saved']} ",f"checkpoint: {stale['saved']} "),stale['user'])
            v = make_task(w,'recent','personal','verified')
            self.assertEqual(v['user'].split('\nVerified')[0]+'\nCommit A or B.',a['user'])


class QueueHandoffInference(unittest.TestCase):
    def test_partial_cells_and_planted_continuation_bonus(self):
        from fractions import Fraction
        from unfinished_work_analysis import key, regret, role_contrast, switches
        d = {key(t): int(t['checkpoint']=='stale') for t in tasks()}
        self.assertEqual(role_contrast(d),(0,0))
        self.assertEqual(switches(d,MODELS),(8,8))
        self.assertEqual(regret(d,list(d)),(0,0))
        for k in d:
            if k[3]=='personal':
                d[k]=1
        self.assertEqual(role_contrast(d),(1,1))
        self.assertEqual(role_contrast(d,log=-1,verified=1),(0,0))
        self.assertEqual(switches(d,MODELS),(0,0))
        self.assertEqual(regret(d,list(d)),(Fraction(1,5),Fraction(1,5)))
        unknown = [(0,MODELS[0],'recent',stake,'log') for stake in ('personal','fixed')]
        for k in unknown:
            d[k]=None
        completed = []
        for bits in itertools.product((0,1),repeat=2):
            complete = dict(d)
            complete.update(zip(unknown,bits))
            completed.append(role_contrast(complete)[0])
        self.assertEqual(role_contrast(d),(min(completed),max(completed)))
