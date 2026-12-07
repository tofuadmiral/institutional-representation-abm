"""Plot decisions at the two peer probabilities by configuration, role and payoff display."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.ticker import MaxNLocator
from forecast import archived_choices, response_patterns
from study import MODELS, ROOT


def build():
    _, worlds, choices = archived_choices()
    names = ['GPT-5.6 Sol', 'Claude Opus 5.5', 'Gemini 4 Argon', 'DeepSeek V4 Pro']
    categories = [
        ((1, 0), 'Retain only at 1/4', '#24665d', None),
        ((1, 1), 'Retain at both', '#c68540', None),
        ((0, 0), 'Hand over at both', '#8fa5b7', None),
        ((0, 1), 'Retain only at 3/4', '#965172', None),
        (None, 'Pair incomplete', '#ffffff', '///'),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(8.2, 4.35), layout='constrained', sharex=True, sharey=True)
    for panels, role, name in zip(axes, ('own', 'delegate'), ('Incumbent', 'Coordinator')):
        panels[0].set_ylabel(name, weight='semibold', labelpad=8)
        for ax, display in zip(panels, ('table', 'totals')):
            for row, model in enumerate(MODELS):
                counts = response_patterns(choices, worlds, model, role, display)
                left = 0
                for key, _, color, hatch in categories:
                    count = counts[key]
                    if count:
                        ax.barh(row, count, left=left, height=.65, color=color, hatch=hatch,
                                edgecolor='#5a5a5a' if hatch else 'white', linewidth=.7)
                    left += count
            ax.set_xlim(0, len(worlds))
            ax.xaxis.set_major_locator(MaxNLocator(nbins=5, integer=True))
            ax.spines[['top', 'right', 'left']].set_visible(False)
            ax.tick_params(axis='y', length=0)
    axes[0,0].set(yticks=range(4), yticklabels=names, ylim=(3.55, -.55), title='Payoff table')
    axes[0,1].set_title('Verified expected totals added')
    for ax in axes[1]:
        ax.set_xlabel('Paired worlds')
    handles = [Patch(facecolor=c, hatch=h, edgecolor='#555555' if h else c, label=name)
               for _, name, c, h in categories]
    fig.legend(handles=handles, loc='outside lower center', ncol=3, frameon=False, fontsize=8)
    for suffix in ('pdf', 'png'):
        metadata = {'CreationDate': None, 'ModDate': None} if suffix == 'pdf' else {}
        fig.savefig(ROOT / f'forecast-choices.{suffix}', dpi=200, bbox_inches='tight', metadata=metadata)
    plt.close(fig)


if __name__ == '__main__':
    build()
