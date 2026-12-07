"""Collect the registered team-composition follow-up on a disjoint payoff population."""
import argparse
import fcntl
import itertools
import random

from collect import E
from composition import report
from followup import selected_effort
from overnight import do
from study import MODELS, ROOT
from swarm import common, DESKS, POPULATION, SYSTEM


def tasks():
    support = sorted(set(itertools.product(range(3, 13), range(3, 15))) - set(POPULATION))
    assert len(support) == 112
    jobs = []
    for world in range(14):
        rng = random.Random(892170 + world)
        game = dict(rows=rng.sample(support, 4), local=[rng.choice('AB') for _ in DESKS], world=world)
        for d, desk in enumerate(DESKS):
            gain, loss = game['rows'][d]
            prompt = (f'You are the incumbent at {desk}. {common(game,d)}\n'
                      f"Your desk has gain {gain} and loss {loss}. You do not see the other desks' numbers or their plans. "
                      'Each is deciding independently. Enter your initial format. It binds unless you get an opportunity to revise.')
            for model in MODELS:
                jobs.append(dict(uid=f'composition/{world}/{d}/{model}', stage='composition',
                                 world=world, desk=d, model=model, role='own', game=game, system=SYSTEM, user=prompt))
    random.Random(8226).shuffle(jobs)
    return jobs


def collect():
    with (E/'composition.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        do('composition', tasks(), 1.70, selected_effort(), workers=4)
        (ROOT/'composition-holdout.md').write_text(report('composition'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--collect', action='store_true')
    if parser.parse_args().collect:
        collect()
    else:
        print(report('composition'), end='')
