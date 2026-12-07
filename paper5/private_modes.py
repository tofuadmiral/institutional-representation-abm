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
from swarm import score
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


def paired_action_bounds(decisions, worlds, mode):
    bounds, observed = [], []
    for w in worlds:
        pairs = [(decisions[w,d,mode], decisions[w,d,'none-3072']) for d in range(4)]
        lower = [(0 if a is None else a) - (1 if b is None else b) for a,b in pairs]
        upper = [(1 if a is None else a) - (0 if b is None else b) for a,b in pairs]
        bounds.append((np.mean(lower), np.mean(upper)))
        if all(a is not None and b is not None for a,b in pairs):
            observed.append(np.mean([a-b for a,b in pairs]))
    return np.asarray(bounds), observed


def world_envelope(bounds):
    rng = np.random.default_rng(50025)
    draws = rng.integers(len(bounds), size=(20000,len(bounds)))
    means = bounds[draws].mean(axis=1)
    return np.quantile(means[:,0], .025), np.quantile(means[:,1], .975)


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
    score_bounds = {}
    for mode in SETTINGS:
        complete = [v for (w,d,s),v in decisions.items() if s==mode and v is not None]
        choices = {w: dict(base[w]) for w in boards}
        for w,d in itertools.product(boards, range(4)):
            choices[w][d,MODELS[3]]=decisions[w,d,mode]
        mix, pure, lo, hi = estimate(boards,choices,(MODELS[0],MODELS[0],MODELS[3],MODELS[3])).T
        score_bounds[mode] = np.column_stack((lo, hi))
        lines.append(f'| {mode} | {len(complete)}/56 | {sum(complete)}/{len(complete)} | {mix.mean():.2f} | {pure.mean():.2f} | '
                     f'{mean_ci(mix-pure)} | [{lo.mean():+.2f}, {hi.mean():+.2f}] |')
    bounds, observed = paired_action_bounds(decisions, sorted(boards), 'low-3072')
    low, high = np.mean(bounds,axis=0)
    lines += ['', f'The registered low-minus-non-thinking contrast at 3,072 tokens has full missingness bounds [{low:+.1%}, {high:+.1%}]. '
              f'The paired estimate on {len(observed)} complete worlds is {mean_ci(observed) if observed else "undefined"} in probability units. '
              'This comparison holds the requested allowance fixed. Higher hidden reasoning use can still affect whether the service delivers a final answer.']
    lower, upper = world_envelope(bounds)
    lines+=['', f'Resampling all 14 worlds gives an envelope from {lower:+.1%} to {upper:+.1%} using the lower and upper missingness bounds in each resample. '
            'This supplementary uncertainty description retains worlds with incomplete output.', '',
            '| DeepSeek request | Output-limit nonanswers | Other nonanswers | Median billed completion tokens among receipts |',
            '|---|---:|---:|---:|']
    for mode in SETTINGS:
        group=[r for r in records if r['task']['mode']==mode]
        clipped=sum(r['state']!='valid' and r['finish']=='length' for r in group)
        other=sum(r['state']!='valid' for r in group)-clipped
        tokens=[r['usage']['completion_tokens'] for r in group if r['usage']['completion_tokens'] is not None]
        median=f'{np.median(tokens):.0f}' if tokens else 'undefined'
        lines.append(f'| {mode} | {clipped} | {other} | {median} |')
    lines+=['', '## Four endpoints with the same requested effort and cap', '',
            'All four models received low reasoning and a 3,072-token maximum on the same 56 private cases. Sol, Opus and Argon use their recorded held-out composition replies. '
            'The DeepSeek row uses the new low-3,072 requests. Provider implementations differ. The homogeneous score bounds enumerate every missing binary action in each world.', '',
            '| Configuration | Valid / 56 | Desk-specific / valid | Desk-specific share, all assigned bounds | Mean homogeneous records with fallback | All-assigned bounds on records |',
            '|---|---:|---:|---:|---:|---:|']
    for model in MODELS:
        observed=[]
        scores=[]
        for w, rows in boards.items():
            actions=[decisions[w,d,'low-3072'] if model==MODELS[3] else base[w][d,model] for d in range(4)]
            observed.extend(actions)
            fallback=[bool(a) for a in actions]
            missing=[d for d,a in enumerate(actions) if a is None]
            possible=[]
            for replacements in itertools.product((False,True),repeat=len(missing)):
                profile=fallback.copy()
                for d, a in zip(missing,replacements):
                    profile[d]=a
                possible.append(score(rows,profile)[0])
            scores.append([score(rows,fallback)[0],min(possible),max(possible)])
        n=len(observed)
        valid=sum(x is not None for x in observed)
        chosen=sum(x or 0 for x in observed)
        value, vlo, vhi=np.mean(scores,axis=0)
        lines.append(f'| {model} | {valid}/{n} | {chosen}/{valid} | [{chosen/n:.1%}, {(chosen+n-valid)/n:.1%}] | '
                     f'{value:.2f} | [{vlo:.2f}, {vhi:.2f}] |')
    longer, _ = paired_action_bounds(decisions, sorted(boards), 'low-8192')
    lo, hi = longer.mean(axis=0)
    left, right = world_envelope(longer)
    comparison = score_bounds['low-8192'] - score_bounds['none-3072'][:, ::-1]
    lo_score, hi_score = comparison.mean(axis=0)
    left_score, right_score = world_envelope(comparison)
    lines.extend(['', '## What survives every completion of the longer requests?', '',
                  f'Comparing low reasoning at 8,192 with non-thinking at 3,072 changes both the effort and the allowance. '
                  f'The low-minus-non-thinking difference in desk-specific choices lies between {100*lo:+.1f} and {100*hi:+.1f} percentage points on the assigned cases. '
                  f'The endpoint envelope from resampling worlds is [{100*left:+.1f}, {100*right:+.1f}] percentage points.', '',
                  f'The change in the balanced-minus-homogeneous team advantage lies between {lo_score:+.2f} and {hi_score:+.2f} records per team. '
                  f'The paired world-bootstrap endpoint envelope is [{left_score:+.2f}, {right_score:+.2f}] records. '
                  'This supplementary package contrast uses the same 14 worlds, the same Sol replies, and one consistent action for each missing DeepSeek choice in every roster where it appears.'])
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
