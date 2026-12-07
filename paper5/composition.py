"""Price equal-exposure team compositions using isolated, matched decisions."""
import argparse
import itertools
from collections import defaultdict

import numpy as np

from analyze import letter, read
from study import MODELS
from swarm import score
from swarm_analysis import mean_ci


def value(rows, actions, roster):
    return score(rows, [actions[desk, model] for desk, model in enumerate(roster)])[0]


def roster_returns(rows, actions, models):
    rosters = set(itertools.permutations(models))
    mix = sum(value(rows, actions, r) for r in rosters) / len(rosters)
    lottery = sum(value(rows, actions, (m,) * 4) for m in models) / 4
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


def report(stage='matched'):
    names = ['Sol', 'Opus', 'Argon', 'DeepSeek']
    rosters = [(f'{names[i]} + {names[j]}', (MODELS[i],)*2+(MODELS[j],)*2)
               for i, j in itertools.combinations(range(4), 2)]
    rosters.append(('One of each', tuple(MODELS)))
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
        for name, roster in rosters:
            a, b, lo, hi = estimate(boards, choices, roster).T
            lines.append(f'| {name} | {a.mean():.2f} | {b.mean():.2f} | {mean_ci(a-b)} | [{lo.mean():+.2f}, {hi.mean():+.2f}] |')
        public = np.mean([sum(g for g, loss in rows)/2 for rows in boards.values()])
        informed = np.mean([sum(sorted(g for g, loss in rows)[-2:]) for rows in boards.values()])
        solo = []
        for name, model in zip(names, MODELS):
            points = [value(rows, {k: bool(v) for k,v in choices[w].items()}, (model,)*4)
                      for w,rows in boards.items()]
            solo.append(f'{name} {np.mean(points):.2f}')
        coverage = [f'{name} {sum(v is not None for group in choices.values() for (desk,m),v in group.items() if m==model)}/{4*len(boards)}'
                    for name,model in zip(names,MODELS)]
        lines += ['', f'A public lottery instructing exactly two uniformly drawn desks to specialize yields {public:.2f} records. '
                  f'An informed scheduler allowed to choose formats at every desk yields {informed:.2f} by specializing the two largest gains. '
                  f'The four homogeneous scores are {", ".join(solo)}.', '',
                  f'Valid actions per issued decision: {", ".join(coverage)}.', '']
    if stage == 'matched':
        lines.append('This is an exploratory reanalysis of choices that had already been inspected. These rosters are scored recombinations of actual private decisions. Agents were unaware of their teammates’ model identities. Estimates describe what the roster rule achieves in that interface. A check on a different payoff population is registered separately.')
    else:
        lines.append('The registered primary contrast is the Sol + DeepSeek incumbent row. All other rows are descriptive. These payoff pairs were excluded from the original eight-type population, and every decision was elicited afresh.')
    return '\n'.join(lines)+'\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--stage', choices=('matched','composition'), default='matched')
    print(report(parser.parse_args().stage), end='')
