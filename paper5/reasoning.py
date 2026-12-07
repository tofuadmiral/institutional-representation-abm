"""Compare two operating modes on the same selected DeepSeek decisions."""
import argparse
import fcntl
import random
import time
from collections import defaultdict

import numpy as np

from analyze import read, letter
from archive import archive
from collect import E, execute
from provider_check import options
from study import MODELS, ROOT
from swarm import score


def tasks():
    records = [r['task'] for r in read('mixed-revision') if r['task']['model'] == MODELS[3]]
    eligible = {}
    for t in records:
        if t['role'] != 'alone':
            continue
        b = t['initial'].copy()
        d = t['desk']
        b[d] = False
        shared, _ = score(t['game']['rows'], b)
        b[d] = True
        specialized, kept = score(t['game']['rows'], b)
        if d in kept and specialized < shared:
            eligible[t['world'], d] = 'harmful'
        if specialized > shared:
            eligible[t['world'], d] = 'beneficial'
    helpful = sorted(k for k, value in eligible.items() if value == 'beneficial')
    harmful = {k for k, value in eligible.items() if value == 'harmful'}
    assert len(helpful) == 90 and len(harmful) == 20
    panel = harmful | set(random.Random(8041).sample(helpful, 20))
    jobs = []
    for t in records:
        case = t['world'], t['desk']
        if case not in panel or t['role'] not in ('alone', 'delegate'):
            continue
        for effort in ('none', 'low'):
            uid = f"reasoning/{t['world']}/{t['desk']}/{t['role']}/{effort}"
            job = dict(t, uid=uid, stage='reasoning', payoff_sign=eligible[case])
            jobs.append(options(job, effort))
    random.Random(2292).shuffle(jobs)
    return jobs


def report():
    records = read('reasoning')
    assert len(records) == 160
    grouped = defaultdict(list)
    pairs = defaultdict(dict)
    for r in records:
        t = r['task']
        choice = None if r['state'] != 'valid' else int(letter(r) == t['game']['local'][t['desk']])
        correct = choice is not None and choice == (t['payoff_sign'] == 'beneficial')
        grouped[t['effort'], t['payoff_sign'], t['role']].append(choice)
        pairs[t['world'], t['desk'], t['role']][t['effort']] = int(correct)
    lines = ['# DeepSeek operating modes on the same revision cases', '',
             '| Setting | Valid / 80 | Delivered optimal / 80 | Optimal / valid | Harmful retention, own / valid | Harmful retention, coordinator / valid | Own − coordinator, all 20 desks |',
             '|---|---:|---:|---:|---:|---:|---:|']
    for effort in ('none', 'low'):
        delivered = sum(pair[effort] for pair in pairs.values())
        valid = sum(v is not None for (e, sign, role), values in grouped.items() if e == effort for v in values)
        harms = [grouped[effort, 'harmful', role] for role in ('alone', 'delegate')]
        summaries = [(sum(x or 0 for x in a), sum(x is not None for x in a)) for a in harms]
        (s, n), (c, k) = summaries
        lo = (s-c-(20-k))/20
        hi = (s+(20-n)-c)/20
        lines.append(f'| {effort} | {valid}/80 | {delivered}/80 | {delivered}/{valid} | {s}/{n} | {c}/{k} | [{lo:+.1%}, {hi:+.1%}] |')
    grouped_differences = defaultdict(list)
    for (w, d, role), pair in pairs.items():
        grouped_differences[w].append(pair['low'] - pair['none'])
    blocks = np.array([(sum(v), len(v)) for v in grouped_differences.values()])
    rng = np.random.default_rng(50025)
    draws = blocks[rng.integers(len(blocks), size=(20000, len(blocks)))].sum(axis=1)
    low, high = np.quantile(draws[:, 0]/draws[:, 1], [.025, .975])
    delta = blocks[:, 0].sum()/blocks[:, 1].sum()
    lines += ['', f'The prespecified low-minus-non-thinking change in delivering an optimal action is {delta:+.1%} '
              f'(95% paired world-bootstrap interval {low:+.1%} to {high:+.1%}). Each missing reply scores zero on that operational measure. '
              'Reasoning effort and output allowance vary together. The selected cases reuse the original boards.']
    return '\n'.join(lines) + '\n'


def collect_panel():
    with (E/'reasoning.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        while not (E/'matched.jsonl.gz').is_file():
            time.sleep(30)
        execute('reasoning', tasks(), 3, 8192, 2.15)
        archive('reasoning')
        (ROOT/'reasoning-results.md').write_text(report())


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--collect', action='store_true')
    if parser.parse_args().collect:
        collect_panel()
    else:
        print(report(), end='')
