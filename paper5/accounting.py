"""Summarize charges and unresolved reservations from the public response archives."""
import gzip
import json
from decimal import Decimal

from study import ROOT


def report():
    lines = ['# Cost of archived study calls', '',
             'Each admission appears once. Known charges use returned OpenRouter usage. Accounted cost rounds '
             'settled charges up to a microdollar and includes the full original reservation when a receipt is unavailable. '
             'The live budget journal also counts any work in progress. All amounts are US dollars.', '',
             '| Cohort | Issued | Valid actions | Without cost receipt | Known charges | Accounted cost |',
             '|---|---:|---:|---:|---:|---:|']
    total = [0, 0, 0, Decimal(0), Decimal(0)]
    seen = set()
    for path in sorted((ROOT / 'evidence').glob('*.jsonl.gz')):
        with gzip.open(path, 'rt') as src:
            records = [json.loads(line) for line in src]
        sums = [len(records), 0, 0, Decimal(0), Decimal(0)]
        for r in records:
            uid = r['task']['uid']
            assert uid not in seen
            seen.add(uid)
            sums[1] += int(r['state'] == 'valid')
            cost = r['usage']['cost']
            sums[2] += int(cost is None)
            sums[3] += Decimal(str(cost or 0))
            sums[4] += Decimal(r['accounted_microusd']) / 1_000_000
        total = [a+b for a,b in zip(total, sums)]
        n, valid, unknown, paid, held = sums
        lines.append(f'| {path.name.removesuffix(".jsonl.gz")} | {n} | {valid} | {unknown} | {paid:.6f} | {held:.6f} |')
    n, valid, unknown, paid, held = total
    lines.extend([f'| **Total archived** | **{n}** | **{valid}** | **{unknown}** | **{paid:.6f}** | **{held:.6f}** |',
                  '', 'Technical routing checks and the two preliminary format pilots are included in the cost ceiling. '
                  'The substantive comparisons use one model per family.'])
    return '\n'.join(lines) + '\n'


if __name__ == '__main__':
    print(report(), end='')
