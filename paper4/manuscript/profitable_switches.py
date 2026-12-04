"""Score recorded switches after suppressing every switch that loses or ties in isolation."""
import gzip
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

root = Path(sys.argv[1]).resolve() / 'paper4'
sys.path.insert(0, str(root))
from swarm_game import CAPACITY, FAMILIES, LAYOUTS, POPULATIONS, SEEDS, world

archive = root / 'swarm-evidence'
rounds = pd.read_csv(archive / 'rounds.csv').set_index(['seed','population','layout','history','round'])
records = []
for seed in SEEDS:
    w = world(seed)
    choices = {}
    for family in FAMILIES:
        with gzip.open(archive / f'{seed}-{family}.jsonl.gz', 'rt') as stream:
            for entry in map(json.loads, stream):
                message = entry['response']['choices'][0]['message']['content']
                choices[entry['id']] = 'ABCD'.index(json.loads(message)['depot'])
    for pop in POPULATIONS:
        for layout in LAYOUTS:
            actual = w.initial.copy()
            for step in range(8):
                actors = w.shifts[step % 4]
                branch = 'prefix' if step < 4 else 'feedback'
                start = actual[actors].copy()
                move = np.array([choices[f'{seed}/{pop}/{layout}/{branch}/{step}/{a}'] for a in actors])
                pre = np.bincount(actual, minlength=4)
                bonus = w.bonus[actors, move] - w.bonus[actors, start]
                alone = bonus - 10 * (((pre[move] + 1) / CAPACITY[move]) ** 2 - (pre[start] / CAPACITY[start]) ** 2)
                eligible = (move != start) & (alone > 1e-9)
                filtered = actual.copy()
                filtered[actors[eligible]] = move[eligible]
                end = np.bincount(filtered, minlength=4)
                together = bonus - 10 * ((end[move] / CAPACITY[move])**2 - ((end[start] + 1) / CAPACITY[start])**2)
                # Cross-check the vector expression by explicitly returning each eligible team to its origin.
                for j in np.flatnonzero(eligible):
                    counter = filtered.copy()
                    counter[actors[j]] = start[j]
                    st = (counter == start[j]).sum()
                    go = (filtered == move[j]).sum()
                    diff = bonus[j] - 10 * ((go / CAPACITY[move[j]])**2 - (st / CAPACITY[start[j]])**2)
                    assert abs(diff - together[j]) < 1e-8
                records.append((seed, pop, layout, step, eligible.sum(), (eligible & (together < -1e-9)).sum()))
                actual[actors] = move
                saved = rounds.loc[(seed, pop, layout, 'feedback', step+1)]
                np.testing.assert_array_equal(np.bincount(actual,minlength=4), saved[list('ABCD')].values)
df = pd.DataFrame(records,columns=['world','population','layout','round','eligible','reversed'])
print(df.groupby('layout')[['eligible','reversed']].sum())
worlds = df.groupby(['world','layout'])[['eligible','reversed']].sum()
print((worlds.reversed/worlds.eligible).unstack().round(3))
