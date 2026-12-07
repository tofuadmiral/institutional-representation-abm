"""Render policy choices and collective output on the matched private cases."""
from collections import defaultdict

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from analyze import letter, read
from study import MODELS, ROOT
from swarm import score


def build():
    data = read('matched')
    worlds = {}
    profiles = defaultdict(dict)
    decisions = defaultdict(list)
    for r in data:
        t = r['task']
        answer = letter(r)
        choice = None if answer is None else answer == t['game']['local'][t['desk']]
        decisions[t['model'], t['role']].append(choice)
        profiles[t['model'], t['world'], t['role']][t['desk']] = bool(choice)
        worlds[t['world']] = t['game']['rows']

    names = ['GPT-5.6 Sol', 'Claude Opus 5.5', 'Gemini 4 Argon', 'DeepSeek V4 Pro']
    colors = ['#126660', '#a34719']
    fig, (left, right) = plt.subplots(1, 2, figsize=(9.0, 3.7), layout='constrained')
    for i, model in enumerate(MODELS):
        for j, role in enumerate(('own', 'delegate')):
            y = 3 - i + (0.14 if j == 0 else -0.14)
            values = decisions[model, role]
            assert len(values) == 80
            useful = sum(v is not None for v in values)
            lower = sum(v is True for v in values) / 80
            upper = lower + (80 - useful) / 80
            left.plot([lower, upper], [y, y], color=colors[j], linewidth=3)
            label = ['Incumbent', 'Coordinator'][j] if i == 0 else None
            left.plot([lower], [y], ['o','s'][j], color=colors[j], markersize=5, label=label)
            if useful < 80:
                left.plot([upper], [y], '|', color=colors[j])
        ds = []
        for world, rows in sorted(worlds.items()):
            office = profiles[model, world, 'own']
            assert len(office) == 4
            ds.append(score(rows, [office[d] for d in range(4)])[0])
        rng = np.random.default_rng(50025)
        low, high = np.quantile(rng.choice(ds, (20000, len(ds))).mean(axis=1), [.025, .975])
        right.plot([low, high], [3-i, 3-i], color=colors[0], linewidth=2)
        right.plot([np.mean(ds)], [3-i], 'o', color=colors[0], markersize=6)
    left.set(xlim=(-.04, 1.04), xlabel='Fraction choosing desk-specific records')
    right.axvline(0, color='#646464', ls=':', lw=1)
    right.set_xlabel('Mean records above all-shared baseline')
    for ax in (left, right):
        ax.set(yticks=range(4), yticklabels=names[::-1], ylim=(-.55, 3.55))
        ax.grid(axis='x', alpha=.18)
        ax.spines[['top', 'right']].set_visible(False)
    left.set_title('A   Private choices on the same cases', loc='left', fontsize=11, pad=12)
    right.set_title('B   Output when all four incumbents choose', loc='left', fontsize=11, pad=12)
    left.legend(loc='upper center', bbox_to_anchor=(.47, -.20), ncol=2, frameon=False, fontsize=9)
    for suffix in ('png', 'pdf'):
        fig.savefig(ROOT / f'private-decisions.{suffix}', dpi=200, bbox_inches='tight')


if __name__ == '__main__':
    build()
