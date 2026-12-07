"""Rebuild paired allocation and costly-retention outcomes from public decisions."""
import itertools

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

from composition import estimate, worlds
from composition_flags import metrics
from study import MODELS, ROOT


def build():
    fig, axes = plt.subplots(1, 2, figsize=(8.5, 3.1), layout='constrained')
    colors = ['#19615e', '#a8522b']
    for j, stage in enumerate(('matched', 'composition')):
        boards, choices = worlds(stage, 'own')
        roster = (MODELS[0], MODELS[0], MODELS[3], MODELS[3])
        outcomes = estimate(boards, choices, roster)
        counts = np.mean([metrics(board, {k: bool(x) for k,x in choices[w].items()})
                          for w, board in boards.items()], axis=0)
        for group in range(2):
            y = 1 - j + (.12 if group == 0 else -.12)
            frac = counts[group,1]/counts[group,0]
            points = outcomes[:,group].mean()
            for ax, val, fmt in zip(axes, (100*frac,points), ('{:.1f}%', '{:.2f}')):
                ax.plot([val], [y], marker=('o','s')[group], ms=6, color=colors[group])
                ax.annotate(fmt.format(val), (val,y), xytext=(6,0), textcoords='offset points',
                            va='center', color=colors[group], fontsize=8.5)
        public = np.mean([sum(g for g, loss in rows)/2 for rows in boards.values()])
        axes[1].plot(public,1-j+.34,marker='D',fillstyle='none',ms=5,color='#333333')
        axes[1].annotate(f'{public:.2f}',(public,1-j+.34),xytext=(6,0),textcoords='offset points',va='center',fontsize=8)
    for ax in axes:
        ax.set(ylim=(-.36,1.53), yticks=[0,1], yticklabels=['Held-out\n14 worlds','Exploratory\n20 worlds'])
        ax.grid(axis='x',color='#ddd',lw=.5)
        ax.spines[['top','right','left']].set_visible(False)
        ax.tick_params(axis='y',length=0)
    axes[0].set(xlim=(0,103), xlabel='Share of retained operators flagged (%)')
    axes[1].set(xlim=(0,19.6), xlabel='Records above the all-shared baseline')
    axes[0].set_title('A   Retrospective costly retention',loc='left',fontsize=10.5)
    axes[1].set_title('B   Team output',loc='left',fontsize=10.5)
    handles = [Line2D([],[],marker='o',linestyle='none',color=colors[0],label='Two Sol and two DeepSeek'),
               Line2D([],[],marker='s',linestyle='none',color=colors[1],label='All Sol or all DeepSeek'),
               Line2D([],[],marker='D',linestyle='none',color='#333333',fillstyle='none',label='Public assignment of two specialists')]
    fig.legend(handles=handles,loc='outside lower center',ncol=3,frameon=False,fontsize=8)
    for suffix in ('pdf','png'):
        fig.savefig(ROOT / f'composition-outcomes.{suffix}',dpi=200,bbox_inches='tight')


if __name__ == '__main__':
    build()
