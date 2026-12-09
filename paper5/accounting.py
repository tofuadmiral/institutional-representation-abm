"""Summarize charges and unresolved reservations from the public response archives."""
import argparse
import gzip
import json
from decimal import Decimal

from study import ROOT


def archived_sums():
    seen = set()
    for path in sorted((ROOT / 'evidence').glob('*.jsonl.gz')):
        issued, valid, unknown = 0, 0, 0
        paid = Decimal(0)
        held = Decimal(0)
        with gzip.open(path, 'rt') as src:
            for line in src:
                r = json.loads(line)
                uid = r['task']['uid']
                assert uid not in seen
                seen.add(uid)
                issued += 1
                valid += int(r['state'] == 'valid')
                cost = r['usage']['cost']
                unknown += int(cost is None)
                paid += Decimal(str(cost or 0))
                held += Decimal(r['accounted_microusd']) / 1_000_000
        yield path.name.removesuffix('.jsonl.gz'), (issued, valid, unknown, paid, held)


def sums_of(rows):
    return tuple(map(sum, zip(*rows)))


def report():
    lines = ['# Cost of archived study calls', '',
             'Each admission appears once. Known charges use returned OpenRouter usage. Accounted cost rounds '
             'settled charges up to a microdollar and includes the full original reservation when a receipt is unavailable. '
             'The live budget journal also counts any work in progress. All amounts are US dollars.', '',
             '| Cohort | Issued | Valid actions | Without cost receipt | Known charges | Accounted cost |',
             '|---|---:|---:|---:|---:|---:|']
    cohorts = dict(archived_sums())
    for stage, (n, valid, unknown, paid, held) in cohorts.items():
        lines.append(f'| {stage} | {n} | {valid} | {unknown} | {paid:.6f} | {held:.6f} |')
    n, valid, unknown, paid, held = sums_of(cohorts.values())
    lines.extend([f'| **Total archived** | **{n}** | **{valid}** | **{unknown}** | **{paid:.6f}** | **{held:.6f}** |',
                  '', 'Technical routing checks and the two preliminary format pilots are included in the cost ceiling. '
                  'The substantive comparisons use one model per family.'])
    return '\n'.join(lines) + '\n'


def manuscript_table():
    groups = {
        'Pilots and technical qualification': ('pilot', 'format-pilot', 'format-check', 'native-check', 'site-smoke', 'site-check'),
        'Initial four-agent roster': ('roster',),
        'Fixed-peer diagnostic': ('discovery',),
        'Payoff-display confirmation': ('display',),
        'Fresh mixed starting boards': ('mixed-roster',),
        'Revision decisions': ('mixed-revision',),
        'Matched private decisions': ('matched',),
        'Held-out composition': ('composition',),
        'Revision operating modes': ('reasoning',),
        'Private operating modes': ('private-modes',),
        'Independent costly-assignment holdout': ('stake-holdout',),
        'Priced own assignment': ('stake-cost',),
        'Equal-output own assignment': ('stake-tie',),
        'Unfinished-work queue pilot': ('unfinished-work',),
        'Known peer probabilities': ('forecast-0', 'forecast-1', 'forecast-2'),
        'Fixed peer probability, varied payoff': ('fixed-risk',),
    }
    cohorts = dict(archived_sums())
    classified = {stage for stages in groups.values() for stage in stages}
    if not cohorts.keys() <= classified:
        raise ValueError(f'Unclassified archived stages: {cohorts.keys() - classified}')
    lines = [r'\begin{center}\small', r'\begin{tabular}{lrrrr}\toprule',
             r'Archived cohort & Issued & Valid & No cost receipt & Accounted USD\\\midrule']
    for name, stages in groups.items():
        available = [cohorts[s] for s in stages if s in cohorts]
        if available:
            n, valid, unknown, paid, held = sums_of(available)
            lines.append(f'{name} & {n:,} & {valid:,} & {unknown} & {held:.2f}'+r'\\')
    n, valid, unknown, paid, held = sums_of(cohorts.values())
    lines.extend([r'\midrule',f'All archived requests & {n:,} & {valid:,} & {unknown} & {held:.2f}'+r'\\\bottomrule',
                  r'\end{tabular}\end{center}',
                  'Returned usage receipts total '+rf'\${paid:.2f}. '+'The accounted total includes the original reservation for every unknown charge and rounds settled charges up to the next microdollar.'])
    return '\n'.join(lines)+'\n'


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--latex',action='store_true',help='render the evidence table for the working manuscript')
    opts=parser.parse_args()
    print(manuscript_table() if opts.latex else report(), end='')
