"""Reprice retrospective costly-retention flags under equal exposure."""
import itertools

import numpy as np

from composition import worlds
from study import MODELS
from swarm import score
from swarm_analysis import mean_ci


def retained_and_flagged(rows, actions, roster):
    plans = [actions[d, m] for d, m in enumerate(roster)]
    total, kept = score(rows, plans)
    flags = 0
    for d in kept:
        shared = list(plans)
        shared[d] = False
        flags += score(rows, shared)[0] > total
    return np.array([len(kept), flags])


def metrics(rows, actions):
    a, b = MODELS[0], MODELS[3]
    mixed_rosters = sorted(set(itertools.permutations((a, a, b, b))))
    pure_rosters = ((a,)*4, (b,)*4)
    means = [np.mean([retained_and_flagged(rows, actions, roster) for roster in pool], axis=0)
             for pool in (mixed_rosters, pure_rosters)]
    return np.asarray(means)


def report(stage='matched'):
    games, actions = worlds(stage, 'own')
    stats, limits = [], []
    nested = fully_observed = 0
    for w, rows in sorted(games.items()):
        observed = {key: val for key,val in actions[w].items() if key[1] in (MODELS[0], MODELS[3])}
        missing = [key for key, val in observed.items() if val is None]
        fallback = {key: bool(val) for key,val in observed.items()}
        if not missing:
            fully_observed += 1
            a = [observed[d, MODELS[0]] for d in range(4)]
            b = [observed[d, MODELS[3]] for d in range(4)]
            nested += all(x<=y for x,y in zip(a,b)) or all(x>=y for x,y in zip(a,b))
        stats.append(metrics(rows, fallback))
        deltas = []
        for vals in itertools.product((False,True), repeat=len(missing)):
            decisions = dict(fallback)
            decisions.update(zip(missing, vals))
            balanced, pure = metrics(rows, decisions)
            deltas.append(balanced[1]-pure[1])
        limits.append((min(deltas),max(deltas)))
    out = ['# Apparent costly retention under two roster rules','',
           'Each desk has the same marginal chance of receiving each configuration and taking each format under both rules. '
           'Only the joint assignment of the four models across desks changes. A flag requires that a specialized incumbent '
           'was retained and that switching its earlier decision to shared would strictly increase total team output, '
           'holding peer formats fixed and reallocating the continuation slots. The two rules reuse the same isolated choices.','',
           '| Roster rule | Retentions per world | Costly flags per world | Flags per retained operator, pooled |',
           '|---|---:|---:|---:|']
    data = np.array(stats)
    for i,name in enumerate(('Two Sol and two DeepSeek', 'All Sol or all DeepSeek')):
        kept, flags = data[:,i,:].mean(axis=0)
        ratio = f'{flags/kept:.1%}' if kept else 'undefined'
        out.append(f'| {name} | {kept:.2f} | {flags:.2f} | {ratio} |')
    lo, hi = np.mean(limits, axis=0)
    out.extend(['', f'Balanced minus homogeneous flags per world: {mean_ci(data[:,0,1]-data[:,1,1])} '
                f'(marginal paired 95% world bootstrap with operational fallback). The full missingness range is '
                f'[{lo:+.2f}, {hi:+.2f}]. The two observed specialization sets were nested in {nested}/{fully_observed} '
                f'worlds with complete decisions for both configurations. There were {len(games)} assigned worlds.', '',
                'Flag counts are a supplementary, exploratory outcome. They describe an analyst observing all four decisions after the fact.'])
    return '\n'.join(out)+'\n'


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--stage', choices=('matched','composition'), default='matched')
    print(report(parser.parse_args().stage), end='')
