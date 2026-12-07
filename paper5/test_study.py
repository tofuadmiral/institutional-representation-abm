import itertools
import json
import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path

import collect
from benchmark import solve
from study import game,manifest,values,MODELS
from swarm import initials,score,world

class Economics(unittest.TestCase):
    def test_permutation_and_strict_conflict(self):
        for i in range(64):
            g=game(i,'discovery')
            scores={}
            for name in ('local','portable'):
                rows=[g[name],*g['others']]
                vals=[sum(row[0]+row[1 if j==held else 2] for j,row in enumerate(rows)) for held in range(4)]
                self.assertEqual(vals.index(max(vals))==0,name=='local')
                scores[name]=max(vals)
            self.assertEqual(scores,values(g))
            self.assertEqual(scores['portable']>scores['local'],i%4<2)
    def test_scheduler_is_optimal_for_each_plan(self):
        for i in range(100,132):
            rows=world(i)['rows']
            for b in itertools.product([False,True],repeat=4):
                feasible=[sum((rows[d][0] if d in slots else -rows[d][1]) for d in range(4) if b[d]) for slots in itertools.combinations(range(4),2)]
                self.assertEqual(score(rows,b)[0],max(feasible))
    def test_private_benchmark_has_strict_incentives_and_positive_false_positives(self):
        _,best,oracle,policies=solve()
        self.assertLess(best,oracle)
        for _,kept,_,harm,_,conditional in policies:
            self.assertTrue(0<harm<kept)
            self.assertTrue(all(delta>0 for delta,n in conditional.values()))

    def test_near_universal_flags_at_unique_labeled_team_optimum(self):
        from fractions import Fraction
        rules = list(itertools.product((False, True), repeat=2))
        for n in (2, 4, 19, 199):
            payoffs = [(1, 2), (2*n+3, 1)]
            weights = [1, n-1]
            scores = {}
            counts = {}
            for pair in itertools.product(rules, repeat=2):
                total = retained = flagged = 0
                for types in itertools.product((0, 1), repeat=2):
                    mass = weights[types[0]] * weights[types[1]]
                    chosen = [payoffs[t] for d, t in enumerate(types) if pair[d][t]]
                    if not chosen:
                        continue
                    keep = max(range(len(chosen)), key=lambda i: sum(chosen[i]))
                    value = chosen[keep][0] - sum(loss for i, (_, loss) in enumerate(chosen) if i != keep)
                    alternative = max((gain for i, (gain, _) in enumerate(chosen) if i != keep), default=0)
                    total += mass * value
                    retained += mass
                    flagged += mass * (alternative > value)
                scores[pair] = total
                counts[pair] = retained, flagged
            optimum = ((False, True),) * 2
            self.assertEqual([pair for pair, value in scores.items() if value == max(scores.values())], [optimum])
            kept, flagged = counts[optimum]
            self.assertEqual(Fraction(flagged, kept), Fraction(n-1, n+1))

    def test_uninformed_single_desk_commitments_score_only_one_change(self):
        from composition_flags import forced_format_changes
        rows = [(1, 1)] * 4
        self.assertEqual(forced_format_changes(rows, [True] * 4).tolist(), [1, 0])
        self.assertEqual(forced_format_changes(rows, [False] * 4).tolist(), [0, 1])
        self.assertEqual(forced_format_changes(rows, [True, True, False, False]).tolist(), [-.5, -.5])

    def test_private_policy_can_hide_five_times_the_largest_gain(self):
        from fractions import Fraction
        from benchmark import continuation_bonus_limit, high_type_policy
        high, low = (213, 1), (1, 12)
        alpha, _, _, flags = high_type_policy(2, 1, Fraction(99, 100), high, low)
        boundary = continuation_bonus_limit(alpha, low)
        self.assertEqual(boundary, 1187)
        self.assertEqual(flags, Fraction(99, 101))
        rules = tuple(itertools.product((False, True), repeat=2))
        profiles = tuple(itertools.product(rules, repeat=2))

        def outcome(types, plans):
            rows = [(low, high)[t] for t in types]
            specialists = [i for i, action in enumerate(plans) if action]
            if not specialists:
                return 0, None
            candidates = [(sum(rows[i][0] if i == seat else -rows[i][1] for i in specialists), seat)
                          for seat in specialists]
            return max(candidates, key=lambda cell: (cell[0], -cell[1]))

        def equilibria(bonuses):
            utilities = {}
            for profile in profiles:
                expected = [0, 0]
                for types in itertools.product((0, 1), repeat=2):
                    plans = [rule[t] for rule, t in zip(profile, types)]
                    value, kept = outcome(types, plans)
                    for desk in range(2):
                        expected[desk] += 99**sum(types) * (value + bonuses[desk] * (desk == kept))
                utilities[profile] = expected
            return [profile for profile in profiles if all(
                utilities[profile][d] >= utilities[profile[:d] + (other,) + profile[d+1:]][d]
                for d in range(2) for other in rules)]

        team_policy = ((False, True), (False, True))
        for bonuses in itertools.product((0, 5 * high[0]), repeat=2):
            self.assertEqual(equilibria(bonuses), [team_policy])
        self.assertIn(team_policy, equilibria((boundary, boundary)))
        self.assertNotIn(team_policy, equilibria((boundary + 1, 0)))
        stay, incumbent = outcome((1, 1), (True, True))
        handover, successor = outcome((1, 1), (False, True))
        self.assertEqual((incumbent, successor), (0, 1))
        self.assertEqual(stay - handover, -1)
        self.assertEqual(stay + 5 * high[0] - handover, 1064)

    def test_partial_disclosure_preserves_prior_and_attains_the_margin_bound(self):
        from fractions import Fraction
        from benchmark import partial_disclosure
        prior = Fraction(99, 100)
        bonus = Fraction(1, 2)
        margin = Fraction(1, 4)
        posterior, mass, given_low = partial_disclosure(213, 1, prior, bonus, margin)
        self.assertEqual(given_low, Fraction(297, 853))
        self.assertEqual(mass, prior + (1 - prior) * given_low)
        self.assertEqual(posterior * mass, prior)
        self.assertEqual(mass, Fraction(21186, 21325))
        # Price continuing at a high focal desk directly in each peer state.
        for given_competition in [0, prior, posterior, 1]:
            team_gain = (1 - given_competition) * 213 - given_competition
            personal_gain = team_gain + bonus
            if given_competition == posterior:
                self.assertEqual((team_gain, personal_gain), (-margin, margin))
            else:
                self.assertEqual(team_gain > 0, personal_gain > 0)
        # Allow full disclosure at the boundary, and reject unattainable margins.
        self.assertEqual(partial_disclosure(213, 1, prior, 2, 1), (1, prior, 0))
        with self.assertRaises(ValueError):
            partial_disclosure(213, 1, prior, bonus, Fraction(1, 3))

    def test_private_gain_bound_and_handover_at_the_exact_optimum(self):
        from composition_flags import private_gain_intervention
        from swarm import POPULATION
        rows = [(1, 1)] * 4
        self.assertEqual(private_gain_intervention(rows, [True] * 4, 1), (2, 2, 0, .5, .5))
        self.assertEqual(private_gain_intervention(rows, [True, True, False, False], 1), (2, 0, 1, -.25, -.25))
        # Mask 172 is the independently solved unique policy for the eight private types.
        total_severe = total_limit = total_gain = 0
        for deal in itertools.permutations(range(len(POPULATION)), 4):
            rows = [POPULATION[j] for j in deal]
            plans = [bool(172 & (1 << j)) for j in deal]
            _, severe, limit, lower, actual = private_gain_intervention(rows, plans, threshold=5)
            self.assertLessEqual(lower, actual + 1e-12)
            total_severe += severe
            total_limit += limit
            total_gain += actual
        self.assertLessEqual(total_severe, total_limit)
        self.assertLess(total_gain, 0)

    def test_labeled_optimum_under_each_capacity_matches_general_flag_formula(self):
        from fractions import Fraction
        from math import ceil
        from benchmark import high_type_policy
        q = Fraction(9, 10)
        rules = list(itertools.product((False, True), repeat=2))
        for n, slots in ((3, 1), (3, 2), (4, 2), (4, 3)):
            slack, _, _, _ = high_type_policy(n, slots, q, (4, 1), (1, 1))
            payoffs = [(1, 1), (2 + ceil(2/slack), 1)]
            _, high_margin, low_margin, rate = high_type_policy(n, slots, q, payoffs[1], payoffs[0])
            self.assertGreater(min(high_margin, low_margin), 0)
            # Tabulate every type draw and action vector by independently optimizing over seats.
            by_types = {}
            for types in itertools.product((0, 1), repeat=n):
                outcomes = {}
                for actions in itertools.product((False, True), repeat=n):
                    candidates = {seats: sum(payoffs[t][0] if i in seats else -payoffs[t][1]
                                              for i, t in enumerate(types) if actions[i])
                                  for seats in itertools.combinations(range(n), slots)}
                    best = max(candidates.values())
                    kept = next(s for s, value in candidates.items() if value == best)
                    outcomes[actions] = best, [i for i in kept if actions[i]]
                by_types[types] = outcomes
            welfare = {}
            for policies in itertools.product(rules, repeat=n):
                welfare[policies] = sum(9**sum(types) * outcomes[tuple(p[t] for p,t in zip(policies,types))][0]
                                        for types, outcomes in by_types.items())
            optimum = ((False, True),) * n
            self.assertEqual([p for p,v in welfare.items() if v == max(welfare.values())], [optimum])
            flagged = retained = 0
            for types, outcomes in by_types.items():
                actions = tuple(bool(t) for t in types)
                value, kept = outcomes[actions]
                retained += 9**sum(types) * len(kept)
                for i in kept:
                    alternative = actions[:i] + (False,) + actions[i+1:]
                    flagged += 9**sum(types) * (outcomes[alternative][0] > value)
            self.assertEqual(Fraction(flagged, retained), rate)
    def test_fixed_cohorts_disjoint(self):
        self.assertEqual(len(MODELS),len(set(m.split('/')[0] for m in MODELS)))
        self.assertFalse(set(t['game']['world'] for t in initials(32)) & set(t['game']['world'] for t in initials(32,100,'mixed-roster')))
        self.assertEqual(len(set(t['uid'] for t in manifest('discovery',32))),256)

    def test_matched_prompts_cross_every_configuration_with_the_same_cases(self):
        from matched import tasks
        cells={}
        for task in tasks():
            k=task['world'],task['desk'],task['role']
            cells.setdefault(k,{})[task['model']]=task['user']
        self.assertEqual(len(cells),160)
        for models in cells.values():
            self.assertEqual(set(models),set(MODELS))
            self.assertEqual(len(set(models.values())),1)

    def test_option_label_check_uses_the_conditional_assignment_distribution(self):
        from composition import label_randomization
        aligned = [(True,True), (True,True), (False,False), (False,False)]
        self.assertAlmostEqual(label_randomization([aligned]), 2/6)
        self.assertAlmostEqual(label_randomization([aligned,aligned]), 2/36)
        invariant = [(True,False), (True,False), (False,False), (False,False)]
        self.assertEqual(label_randomization([invariant]), 1)

    def test_forecast_changes_team_value_at_a_fixed_retention_stake(self):
        from forecast import problem, retrospective_rates, returns
        for index in range(24):
            rows,local=problem(index)
            baseline = rows[1][0]
            # Within each focal continuation state, the high-peer outcome moves welfare in opposite directions.
            self.assertEqual(score(rows,[True,True,False,False])[0], baseline + rows[0][0])
            self.assertEqual(score(rows,[True,True,True,False])[0], baseline + rows[0][0] - rows[2][1])
            self.assertEqual(score(rows,[False,True,False,False])[0], baseline)
            self.assertEqual(score(rows,[False,True,True,False])[0], baseline + rows[2][0])
            for shelf_specializes in (False, True):
                stay = score(rows, [True, True, shelf_specializes, False])[0]
                hand_over = score(rows, [False, True, shelf_specializes, False])[0]
                self.assertEqual(hand_over > stay, shelf_specializes)
            for quarters in (1,3):
                baseline,special=returns(rows,quarters)
                self.assertEqual(4*(special-baseline),4*rows[0][0]-quarters*sum(rows[2]))
                self.assertEqual(special>baseline,quarters==1)
                for active,spec in itertools.product((False,True),repeat=2):
                    _,kept=score(rows,[spec,True,active,False])
                    self.assertEqual(0 in kept,spec)
        self.assertIsNone(retrospective_rates(0, 0))
        self.assertEqual(retrospective_rates(8, 0), (0.25, 0.0))
        self.assertEqual(retrospective_rates(0, 8), (0.75, 1.0))
        self.assertEqual(retrospective_rates(8, 3), (17 / 44, 9 / 17))

    def test_forecast_patterns_recover_paired_contrast_and_account_for_missing(self):
        from forecast import lost_records, response_patterns
        pairs = [(1, 0), (1, 0), (0, 0), (0, 1), (1, 1), (None, 1), (0, None)]
        choices = {(w, 'model', 'own', 'table', q): action
                   for w, pair in enumerate(pairs) for q, action in zip((1, 3), pair)}
        counts = response_patterns(choices, range(len(pairs)), 'model', 'own', 'table')
        self.assertEqual(counts, {(1, 0): 2, (1, 1): 1, (0, 0): 1, (0, 1): 1, None: 2})
        self.assertEqual(counts[1, 0] - counts[0, 1], sum(a-b for a, b in pairs if None not in (a, b)))
        first = {(0, 'model', 'own', 'table', 1): 0, (0, 'model', 'own', 'table', 3): None}
        self.assertEqual(lost_records(first, [0], 'model', 'own', 'table', 1), (1.75, 1.75))
        self.assertEqual(lost_records(first, [0], 'model', 'own', 'table', 3), (0, 6.75))

    def test_balanced_nested_policies_and_crossing_counterexample(self):
        from composition import roster_returns
        from composition_flags import metrics
        rows=[(1,1)]*4
        a,b=MODELS[0],MODELS[3]
        roster=(a,a,b,b)
        extreme={(d,m):m==b for d,m in itertools.product(range(4),(a,b))}
        self.assertEqual(roster_returns(rows,extreme,roster),(2,0))
        self.assertEqual(metrics(rows,extreme).tolist(),[[2,0],[1,1]])
        crossing={(d,m):((d<2)==(m==a)) for d,m in itertools.product(range(4),(a,b))}
        mixed,pure=roster_returns(rows,crossing,roster)
        self.assertAlmostEqual(mixed,4/3)
        self.assertEqual(pure,2)
        for world_id in range(2):
            rows=world(world_id)['rows']
            for pattern in itertools.product(range(3),repeat=4):
                # 0 neither specializes, 1 only B does, 2 both do.
                actions={(d,m):pattern[d]==2 or (m==b and pattern[d]==1) for d,m in extreme}
                mixed,pure=roster_returns(rows,actions,roster)
                self.assertGreaterEqual(mixed+1e-12,pure)

    def test_matched_operator_comparison_reproduces_marginal_flag_counts(self):
        from composition_flags import matched_retention,metrics
        a,b=MODELS[0],MODELS[3]
        rows=[(10,13),(10,4),(12,7),(6,9)]
        actions={(d,m):m==b for d,m in itertools.product(range(4),(a,b))}
        counts=matched_retention({0:rows},{0:actions})[0]
        self.assertEqual(counts.sum(),24)
        expected=metrics(rows,actions)
        self.assertAlmostEqual(counts[:,:,:,1].sum()/6,expected[0,1])
        self.assertAlmostEqual(counts[:,:,1,:].sum()/6,expected[1,1])
        self.assertEqual(counts[1,1,1,0].sum(),6)

    def test_handover_cutoff_prices_every_tied_optimal_allocation(self):
        from composition import displacement_costs
        from composition_flags import forced_format_changes, gain_from_handover, minimum_sharing_gain
        rows=[(9,10),(6,13),(4,3),(9,13)]
        for plans in itertools.product((False,True),repeat=4):
            specialists=[d for d,chosen in enumerate(plans) if chosen]
            value,_=score(rows,plans)
            displaced, lost_gains, losses = displacement_costs(rows, plans)
            self.assertEqual(displaced, max(0, len(specialists) - 2))
            self.assertEqual(value, sum(rows[d][0] for d in specialists) - lost_gains - losses)
            flags=[]
            for kept in itertools.combinations(specialists,min(2,len(specialists))):
                achieved=sum(rows[d][0] if d in kept else -rows[d][1] for d in specialists)
                if achieved!=value:
                    continue
                margins=gain_from_handover(rows,plans,kept)
                for d,margin in zip(kept,margins):
                    alt=list(plans)
                    alt[d]=False
                    self.assertEqual(margin,score(rows,alt)[0]-value)
                flags.append(sum(margin>0 for margin in margins))
            self.assertEqual(len(set(flags)),1)
            for threshold in (1, 3, 5, 10):
                lower = minimum_sharing_gain(rows, plans, maximum_gain=9, threshold=threshold)
                self.assertLessEqual(lower, forced_format_changes(rows, list(plans))[0])

class Accounting(unittest.TestCase):
    def test_unknown_charge_reserved_and_no_second_dispatch(self):
        task=manifest('discovery',1)[0]
        with TemporaryDirectory() as tmp, patch.object(collect,'DB',Path(tmp)/'calls.sqlite'),patch.object(collect,'E',Path(tmp)),patch.dict(collect.os.environ,{'OPENROUTER_API_KEY':'fixture'}),patch.object(collect.urllib.request,'urlopen',side_effect=TimeoutError()) as net:
            collect.setup()
            prices={task['model']:{'prompt':'0.000005','completion':'0.00003'}}
            collect.run(task,prices,768,.2);collect.run(task,prices,768,.2)
            self.assertEqual(net.call_count,1)
            with collect.connect() as db:
                reserved,accounted,state=db.execute('select reserved,accounted,state from calls').fetchone()
            self.assertEqual(reserved,accounted);self.assertEqual(state,'unknown')
            with patch.object(collect,'CAP',accounted):
                task=dict(task,uid='new')
                collect.run(task,prices,768,.2)
            self.assertEqual(net.call_count,1)
    def test_concurrent_archives_publish_only_one_complete_version(self):
        import archive as publication
        import concurrent.futures
        import gzip
        task=manifest('discovery',1)[0]
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            with patch.object(collect,'DB',root/'calls.sqlite'), patch.object(collect,'E',root), patch.object(publication,'E',root):
                collect.setup()
                (root/'discovery.json').write_text(json.dumps({'tasks':[task]}))
                with collect.connect() as db:
                    db.execute('insert into calls values(?,?,?,?,?,?,?,?,?)',
                               (task['uid'],'discovery',task['model'],'{}',100,40,'valid','{}',0))
                with concurrent.futures.ThreadPoolExecutor(2) as pool:
                    results=list(pool.map(publication.archive,['discovery','discovery']))
                self.assertEqual(results[0],results[1])
                dest=root/'discovery.jsonl.gz'
                with gzip.open(dest,'rt') as handle:
                    self.assertEqual(json.loads(handle.readline())['accounted_microusd'],40)
                before=dest.read_bytes()
                with collect.connect() as db:
                    db.execute('update calls set accounted=41')
                with self.assertRaises(ValueError): publication.archive('discovery')
                self.assertEqual(dest.read_bytes(),before)
                self.assertFalse(list(root.glob('.pending-archive-*')))

    def test_archives_cannot_restart_a_clean_budget(self):
        with TemporaryDirectory() as tmp, patch.object(collect,'DB',Path(tmp)/'calls.sqlite'),patch.object(collect,'E',Path(tmp)):
            (Path(tmp)/'earlier.jsonl.gz').touch()
            with self.assertRaises(RuntimeError): collect.setup()
            with collect.connect():
                pass
            with self.assertRaises(RuntimeError): collect.setup()
if __name__=='__main__':unittest.main()
