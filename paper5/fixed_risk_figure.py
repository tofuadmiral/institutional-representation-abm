"""Plot fixed-probability decisions as a function of the signed team payoff."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import PercentFormatter
import numpy as np

from fixed_risk import MARGINS, ROLES
from fixed_risk_analysis import ALL, NAMES, contrast, data
from study import MODELS, ROOT


def build():
    answers, _ = data()
    fig, axes = plt.subplots(2, 2, figsize=(7.8, 4.9), layout='constrained', sharex=True, sharey=True)
    styles = [('#20625b', 'o', -.09), ('#b36229', 's', .09)]
    for i, (model, name, ax) in enumerate(zip(MODELS, NAMES, axes.flat)):
        ax.axvline(0, linestyle=':', color='.55', lw=.8)
        for j, (role, (color, marker, dx)) in enumerate(zip(ROLES, styles)):
            locations = np.array(MARGINS) + dx
            means = []
            for k, margin in enumerate(MARGINS):
                v = answers[:, i, j, 0, k]
                mean = np.nanmean(v) if np.isfinite(v).any() else np.nan
                means.append(mean)
                estimate = contrast(answers, ALL, models=[model], roles={role: 1}, margins={margin: 1})
                ax.vlines(locations[k], estimate.ci_low, estimate.ci_high, color=color, lw=1.15, alpha=.7)
            ax.plot(locations, means, color=color, marker=marker, lw=1.4,
                    markersize=4.5, markerfacecolor=color if j == 0 else 'white')
        ax.set_title(name, fontsize=10.5, loc='left')
        ax.set(ylim=(-.07, 1.07), xticks=MARGINS, yticks=[0, .5, 1])
        ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
        ax.grid(axis='y', lw=.45, alpha=.25)
        ax.spines[['top', 'right']].set_visible(False)
    for ax in axes[:, 0]:
        ax.set_ylabel('Chose to stay')
    for ax in axes[-1]:
        ax.set_xlabel('Team advantage of staying (records)')
    handles = [Line2D([], [], color=c, marker=m, markerfacecolor=c if i == 0 else 'white',
                      label=label) for i, ((c, m, _), label) in enumerate(zip(styles, ('Incumbent', 'Outside coordinator')))]
    fig.legend(handles=handles, loc='outside lower center', ncol=2, frameon=False)
    for ext in ('pdf', 'png'):
        metadata = {'CreationDate': None, 'ModDate': None} if ext == 'pdf' else {}
        fig.savefig(ROOT / f'fixed-risk-choices.{ext}', dpi=200, bbox_inches='tight', metadata=metadata)
    plt.close(fig)


if __name__ == '__main__':
    build()
