"""Generate and collect the fixed-probability, crossed team-payoff experiment."""
import argparse
import fcntl
import itertools
import os
import random

from archive import archive
from collect import E, setup
from followup import configure, selected_effort
from forecast import DECISION_SYSTEM, decision_prompt, team_returns
from overnight import IncompleteCohort, do, progress
from study import MODELS, digest

STAGE = 'fixed-risk'
CAP_USD = 4.25
MARGINS = (-4, -1, 1, 4)
ROLES = ('own', 'delegate')
LABELS = ('A', 'B')
CHANNELS = ('gain', 'loss')


def design():
    """Every block has one totals and one raw-only world per channel and label."""
    worlds = []
    for block in range(3):
        cells = list(itertools.product(CHANNELS, LABELS, (False, True)))
        random.Random(408882 + block).shuffle(cells)
        worlds.extend(cells)
    return worlds


def payoff_rows(world, channel, delta):
    rng = random.Random(790211 + world)
    focal = rng.randint(10, 22)
    focal_loss = rng.randint(49, 62)
    index = (rng.randint(8, 17), rng.randint(55, 68))
    fixed = rng.randint(3, 2 * (focal - 4) - 3)
    moving = 2 * (focal - delta) - fixed
    shelf = (moving, fixed) if channel == 'gain' else (fixed, moving)
    return [(focal, focal_loss), index, shelf, (5, 4)]


def tasks():
    groups = [[], [], []]
    for world, (channel, local, include_totals) in enumerate(design()):
        for delta in MARGINS:
            rows = payoff_rows(world, channel, delta)
            totals = team_returns(rows, 2)
            assert totals[1] - totals[0] == delta
            displays = ('table', 'totals') if include_totals and abs(delta) == 1 else ('table',)
            for role, display in itertools.product(ROLES, displays):
                prompt = decision_prompt(rows, local, 2, role, display, totals)
                for model in MODELS:
                    groups[world // 8].append(dict(
                        uid=f'{STAGE}/{world}/{delta}/{role}/{display}/{model}', stage=STAGE,
                        world=world, channel=channel, margin=delta, role=role, display=display,
                        model=model, probability_quarters=2, rows=rows, local=local,
                        system=DECISION_SYSTEM, user=prompt + '\nCommit the format for Map.'))
    for block, jobs in enumerate(groups):
        random.Random(98910 + block).shuffle(jobs)
    return [job for jobs in groups for job in jobs]


def collect():
    if not os.environ.get('OPENROUTER_API_KEY'):
        raise RuntimeError('The selected environment needs the existing OpenRouter credential.')
    with (E / 'fixed-risk.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        setup()
        if (E / f'{STAGE}.jsonl.gz').is_file():
            print('Fixed-risk collection is closed. Use replay.py to reproduce the results.')
            return
        if selected_effort() != 'none':
            raise RuntimeError('Original four-configuration qualification differs from registration.')
        try:
            do(STAGE, tasks(), CAP_USD, 'none')
        except IncompleteCohort:
            issued, pending, _ = progress(STAGE)
            if not issued or pending:
                raise
            archive(STAGE, final_partial=True)
            print(f'Closed with {issued} issued assignments. Unissued outcomes are missing.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--collect', action='store_true', help='issue the frozen study against the original journal')
    if parser.parse_args().collect:
        collect()
    else:
        jobs = configure(tasks(), 'none')
        print(len(jobs), 'planned assignments; configured manifest SHA-256', digest(jobs))
