"""Measure peer-blind private choices with the same model and a common output cap."""
import argparse
import fcntl
import itertools
import random

import numpy as np

from analyze import letter, read
from collect import E
from composition import estimate, worlds
from overnight import do
from provider_check import options
from study import MODELS, ROOT
from swarm_analysis import mean_ci


SETTINGS = {'none-3072': ('none', 3072), 'low-3072': ('low', 3072), 'low-8192': ('low', 8192)}


def tasks():
    jobs = []
    for source in read('composition'):
        t = source['task']
        if t['model'] != MODELS[3]:
            continue
        for mode, (effort, cap) in SETTINGS.items():
            uid = f"private-modes/{t['world']}/{t['desk']}/{mode}"
            job = options(dict(t, stage='private-modes', uid=uid, mode=mode), effort)
            job['token_limit'] = cap
            jobs.append(job)
    random.Random(161053).shuffle(jobs)
    return jobs


def report():
    boards, base = worlds('composition','own')
    decisions = {}
    records = read('private-modes')
    for r in records:
        t = r['task']
        k = t['world'], t['desk'], t['mode']
        assert k not in decisions
        choice = letter(r)
        decisions[k] = None if choice is None else int(choice == t['game']['local'][t['desk']])
    assert len(decisions)==168 and len(boards)==14
    lines = ['# DeepSeek private choices at a common output allowance', '',
             'Each setting receives the same 56 private incumbent cases. Team output reuses the original Sol choices and changes only the DeepSeek choices. '
             'Return uses the registered shared-record default. The bounds on the allocation gain allow each missing action to take either value consistently across rosters.', '',
             '| DeepSeek request | Valid / 56 | Chose desk-specific / valid | Balanced Sol–DeepSeek | Homogeneous lottery | Balanced − homogeneous [95% paired world bootstrap] | Full missingness bounds on gain |',
             '|---|---:|---:|---:|---:|---:|---:|']
    for mode in SETTINGS:
        complete = [v for (w,d,s),v in decisions.items() if s==mode and v is not None]
        choices = {w: dict(base[w]) for w in boards}
        for w,d in itertools.product(boards, range(4)):
            choices[w][d,MODELS[3]]=decisions[w,d,mode]
        mix, pure, lo, hi = estimate(boards,choices,(MODELS[0],MODELS[0],MODELS[3],MODELS[3])).T
        lines.append(f'| {mode} | {len(complete)}/56 | {sum(complete)}/{len(complete)} | {mix.mean():.2f} | {pure.mean():.2f} | '
                     f'{mean_ci(mix-pure)} | [{lo.mean():+.2f}, {hi.mean():+.2f}] |')
    bounds, observed = [], []
    for w in boards:
        pairs = [(decisions[w,d,'low-3072'],decisions[w,d,'none-3072']) for d in range(4)]
        bounds.append(np.mean([((0 if a is None else a)-(1 if b is None else b),
                                (1 if a is None else a)-(0 if b is None else b)) for a,b in pairs], axis=0))
        if all(a is not None and b is not None for a,b in pairs):
            observed.append(np.mean([a-b for a,b in pairs]))
    low, high = np.mean(bounds,axis=0)
    lines += ['', f'The registered low-minus-non-thinking contrast at 3,072 tokens has full missingness bounds [{low:+.1%}, {high:+.1%}]. '
              f'The paired estimate on {len(observed)} complete worlds is {mean_ci(observed) if observed else "undefined"} in probability units. '
              'This comparison holds the requested allowance fixed. Higher hidden reasoning use can still affect whether the service delivers a final answer.']
    return '\n'.join(lines)+'\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--collect', action='store_true')
    if parser.parse_args().collect:
        with (E/'private-modes.lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            do('private-modes', tasks(), 2.00, None, workers=3)
            (ROOT/'private-mode-results.md').write_text(report())
    else:
        print(report(), end='')
