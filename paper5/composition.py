"""Price equal-exposure team compositions using isolated, matched decisions."""
import argparse
import itertools
from collections import Counter, defaultdict

import numpy as np
from scipy.stats import binomtest

from analyze import letter, read
from study import MODELS
from swarm import score
from swarm_analysis import mean_ci


def value(rows, actions, roster):
    return score(rows, [actions[desk, model] for desk, model in enumerate(roster)])[0]


def allocation_rules(members):
    """Two uniform lotteries with the same probability of each model at each desk."""
    balanced = sorted(set(itertools.permutations(members)))
    homogeneous = [(model,) * len(members) for model in members]
    return balanced, homogeneous


def roster_returns(rows, actions, models):
    balanced, homogeneous = allocation_rules(models)
    mix = sum(value(rows, actions, r) for r in balanced) / len(balanced)
    lottery = sum(value(rows, actions, r) for r in homogeneous) / len(homogeneous)
    return mix, lottery


def worlds(stage, role):
    boards = {}
    choices = defaultdict(dict)
    for rec in read(stage):
        t = rec['task']
        if t['role'] != role:
            continue
        w, d = t['world'], t['desk']
        boards[w] = t['game']['rows']
        action = letter(rec)
        key = d, t['model']
        assert key not in choices[w]
        choices[w][key] = None if action is None else action == t['game']['local'][d]
    assert all(len(choices[w]) == 16 for w in boards)
    return boards, choices


def estimate(boards, choices, roster):
    stats = []
    for w, rows in sorted(boards.items()):
        observed = choices[w]
        fallback = {k: bool(v) for k, v in observed.items()}
        mix, lottery = roster_returns(rows, fallback, roster)
        missing = [k for k, v in observed.items() if v is None and k[1] in roster]
        differences = []
        for replacement in itertools.product((False, True), repeat=len(missing)):
            completed = dict(fallback)
            completed.update(zip(missing, replacement))
            a, b = roster_returns(rows, completed, roster)
            differences.append(a-b)
        stats.append((mix, lottery, min(differences), max(differences)))
    return np.array(stats)


def heldout_public_assignment(boards, choices):
    roster = (MODELS[0], MODELS[0], MODELS[3], MODELS[3])
    balanced, homogeneous, _, _ = estimate(boards, choices, roster).T
    ordered_worlds = sorted(boards)
    public = np.array([sum(g for g, loss in boards[w])/2 for w in ordered_worlds])
    primary = balanced - homogeneous
    wins = int((primary > 1e-9).sum())
    losses = int((primary < -1e-9).sum())
    exact_p = binomtest(wins, wins + losses).pvalue if wins + losses else 1.0
    leave_one_out = (primary.sum() - primary) / (len(primary) - 1)
    public_wins = int((public - balanced > 1e-9).sum())
    balanced_wins = int((balanced - public > 1e-9).sum())
    ties = len(public) - public_wins - balanced_wins
    lines = ['', '## What does assigning two specialists in advance buy?', '',
             'A public lottery selects exactly two desks to specialize, uniformly before any private values or replies are seen. '
             'Both are retained and neither displaces a specialist. The expected score in each world is half the sum of its four gains.', '',
             '| Held-out world | Balanced Sol–DeepSeek | Homogeneous lottery | Public assignment | Balanced − homogeneous | Balanced − public |',
             '|---|---:|---:|---:|---:|---:|']
    for w, balanced_value, pure_value, public_value in zip(ordered_worlds, balanced, homogeneous, public):
        lines.append(f'| {w} | {balanced_value:.2f} | {pure_value:.2f} | {public_value:.2f} | '
                     f'{balanced_value-pure_value:+.2f} | {balanced_value-public_value:+.2f} |')
    lines.extend(['', f'Balanced minus public assignment averaged {mean_ci(balanced-public)} records per team with a paired 95% world-bootstrap interval. '
                  f'Public assignment scored strictly higher in {public_wins} worlds, tied in {ties}, and scored lower in {balanced_wins}. '
                  f'Public assignment minus the homogeneous lottery averaged {mean_ci(public-homogeneous)} records.', '',
                  f'The primary balanced-minus-homogeneous contrast was positive in {wins} worlds and negative in {losses}. '
                  f'The mean after omitting any one world ranges from {leave_one_out.min():.2f} to {leave_one_out.max():.2f} records. '
                  f'The supplementary exact two-sided sign test gives p = {exact_p:.5f} for equal chances of either sign among worlds with a nonzero difference. '
                  'This test concerns the direction of the difference. The preregistered primary estimand is its mean.'])
    return lines


def label_randomization(cases):
    """Exact conditional randomization tail for four complete randomly labeled desks per world."""
    mass = Counter({0: 1})
    observed = expected_times_four = 0
    for desks in cases:
        assert len(desks) == 4 and all(choice is not None for is_a, choice in desks)
        n_a = sum(is_a for is_a, choice in desks)
        expected_times_four += n_a * sum(choice for is_a, choice in desks)
        observed += sum(is_a and choice for is_a, choice in desks)
        possibilities = Counter(sum(desks[i][1] for i in seats) for seats in itertools.combinations(range(4), n_a))
        updated = Counter()
        for prev, weight in mass.items():
            for count, ways in possibilities.items():
                updated[prev + count] += weight * ways
        mass = updated
    distance = abs(4*observed - expected_times_four)
    tail = sum(weight for count, weight in mass.items() if abs(4*count - expected_times_four) >= distance)
    return tail/sum(mass.values())


def option_label_report(stage):
    cases = defaultdict(lambda: defaultdict(list))
    for record in read(stage):
        t = record['task']
        if t['role'] != 'own':
            continue
        code = t['game']['local'][t['desk']]
        answer = letter(record)
        cases[t['model']][t['world']].append((code == 'A', None if answer is None else answer == code))
    exact = stage == 'composition'
    header = '| Configuration | Chose specialization when coded A / usable | Chose specialization when coded B / usable |'
    rule = '|---|---:|---:|'
    if exact:
        header += ' Exact two-sided p | Four-model Bonferroni p |'
        rule += '---:|---:|'
    lines = ['', '## Does the option letter account for the model contrast?', '',
             'The generator independently assigned A or B to the desk-specific format at each desk. Every model answering a given desk saw the same assignment. '
             'The following supplementary counts use the private incumbent prompts.', '', header, rule]
    for model in MODELS:
        group = cases[model]
        cells = []
        for label in (True, False):
            usable = [choice for desks in group.values() for is_a, choice in desks if is_a == label and choice is not None]
            cells.append(f'{sum(usable)}/{len(usable)}')
        if exact:
            p = label_randomization(group.values())
            cells.extend((f'{p:.4f}', f'{min(1, len(MODELS)*p):.4f}'))
        lines.append('| ' + ' | '.join([model, *cells]) + ' |')
    lines += ['', 'The Sol–DeepSeek difference in semantic choices appears under both labels. '
              'Each desk received only its assigned encoding. Different cases can therefore contribute to the A and B columns.']
    if exact:
        lines += ['', 'All 224 held-out replies were usable. Under the sharp null that a desk’s semantic decision would be unchanged by relabeling, '
                  'we keep its observed action fixed and permute which desks received A within each world, preserving that world’s number of A labels. '
                  'The statistic is the total number of A-coded specialist decisions. Its exact two-sided tail counts assignments at least as far from the conditional expectation as observed. '
                  'The adjustment covers the four model tests in this exploratory held-out analysis.']
    return lines


MODEL_NAMES = ('Sol', 'Opus', 'Argon', 'DeepSeek')


def roster_groups():
    for i, j in itertools.combinations(range(4), 2):
        yield f'{MODEL_NAMES[i]} + {MODEL_NAMES[j]}', (MODELS[i],) * 2 + (MODELS[j],) * 2
    yield 'One of each', tuple(MODELS)


def displacement_costs(rows, plans):
    """Specialists without slots, the gains they forgo, and their transfer losses."""
    _, retained = score(rows, plans)
    displaced = [rows[d] for d, specializes in enumerate(plans) if specializes and d not in retained]
    return len(displaced), sum(g for g, _ in displaced), sum(loss for _, loss in displaced)


def displacement_report(boards, choices):
    lines = [
        '', '## Which records does a balanced roster recover?', '',
        'Start from the gains all specialists would produce if every specialist could continue. A displaced '
        'specialist forgoes its gain and incurs its transfer loss. Each desk specializes with the same '
        'probability under both roster rules, so their expected starting totals are identical in every '
        'world. Their team score difference is exactly the difference in displaced gains plus transfer losses.', '',
        '| Balanced roster | Fewer displaced specialists per team | Recovered specialist gains | Avoided transfer losses | Total change in records |',
        '|---|---:|---:|---:|---:|',
    ]
    for name, members in roster_groups():
        balanced, homogeneous = allocation_rules(members)
        differences = []
        for w, rows in sorted(boards.items()):
            costs = []
            for pool in (homogeneous, balanced):
                outcomes = []
                for roster in pool:
                    plans = [choices[w][d, model] for d, model in enumerate(roster)]
                    if None in plans:
                        raise ValueError('Displacement accounting requires complete decisions.')
                    outcomes.append(displacement_costs(rows, plans))
                costs.append(np.mean(outcomes, axis=0))
            differences.append(costs[0] - costs[1])
        count, gains, losses = np.mean(differences, axis=0)
        lines.append(f'| {name} | {count:+.3f} | {gains:+.2f} | {losses:+.2f} | {gains + losses:+.2f} |')
    lines.append('')
    lines.append('Positive entries are improvements over the equally exposed homogeneous lottery. '
                 'Entries average the same held-out worlds as the primary outcome. The gain and loss columns use the '
                 'announced desk order to break priority ties. A different optimal tie-break can change their split '
                 'while preserving their sum. Components are rounded separately.')
    return lines


def report(stage='matched'):
    lines = ['# Team composition at fixed model exposure', '',
             'Each desk saw only its own private numbers. The two-model teams use two instances of each model with uniformly assigned desks. '
             'The comparison lottery chooses a homogeneous team with the same expected number of assignments per model. '
             'The one-of-each comparison likewise weights four homogeneous teams equally. Team scores count records above the all-shared baseline. '
             'The six assignments per pair and 24 per four-model team all reuse the recorded choices in the same world. '
             'Worlds are the independent sampling units. The shared-record fallback is used in the first three numerical columns. '
             'The final column allows both actions for every missing reply, keeping the same action across all rosters that use it.', '']
    for role in (('own','delegate') if stage == 'matched' else ('own',)):
        boards, choices = worlds(stage, role)
        lines += [f'## {"Incumbents" if role == "own" else "Outside coordinators"} in {len(boards)} worlds', '',
                  '| Team | Balanced team | Homogeneous lottery | Difference [95% paired world bootstrap] | Full missingness bounds on difference |',
                  '|---|---:|---:|---:|---:|']
        for name, roster in roster_groups():
            a, b, lo, hi = estimate(boards, choices, roster).T
            lines.append(f'| {name} | {a.mean():.2f} | {b.mean():.2f} | {mean_ci(a-b)} | [{lo.mean():+.2f}, {hi.mean():+.2f}] |')
        public = np.mean([sum(g for g, loss in rows)/2 for rows in boards.values()])
        informed = np.mean([sum(sorted(g for g, loss in rows)[-2:]) for rows in boards.values()])
        solo = []
        for name, model in zip(MODEL_NAMES, MODELS):
            points = [value(rows, {k: bool(v) for k,v in choices[w].items()}, (model,)*4)
                      for w,rows in boards.items()]
            solo.append(f'{name} {np.mean(points):.2f}')
        coverage = [f'{name} {sum(v is not None for group in choices.values() for (desk,m),v in group.items() if m==model)}/{4*len(boards)}'
                    for name,model in zip(MODEL_NAMES,MODELS)]
        lines += ['', f'A public lottery instructing exactly two uniformly drawn desks to specialize yields {public:.2f} records. '
                  f'An informed scheduler allowed to choose formats at every desk yields {informed:.2f} by specializing the two largest gains. '
                  f'The four homogeneous scores are {", ".join(solo)}.', '',
                  f'Valid actions per issued decision: {", ".join(coverage)}.', '']
    if stage == 'matched':
        lines.append('This is an exploratory reanalysis of choices that had already been inspected. These rosters are scored recombinations of actual private decisions. Agents were unaware of their teammates’ model identities. Estimates describe what the roster rule achieves in that interface. A check on a different payoff population is registered separately.')
    else:
        lines.append('The registered primary contrast is the Sol + DeepSeek incumbent row. All other rows are descriptive. These payoff pairs were excluded from the original eight-type population, and every decision was elicited afresh.')
        lines.extend(heldout_public_assignment(boards, choices))
        lines.extend(displacement_report(boards, choices))
    lines.extend(option_label_report(stage))
    return '\n'.join(lines)+'\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--stage', choices=('matched','composition'), default='matched')
    print(report(parser.parse_args().stage), end='')
