"""Best responses to uncertain peer specialization on the finite private task."""
import itertools
from fractions import Fraction
from math import comb

from scipy.optimize import brentq

from analyze import letter, read
from study import MODELS
from swarm import POPULATION, score


def marginal_by_peer_count(focal):
    other_types = [other for other in POPULATION if other != focal]
    gains = [[] for _ in range(4)]
    for other_draw in itertools.combinations(other_types, 3):
        rows = [focal, *other_draw]
        for plans in itertools.product((False, True), repeat=3):
            specialize = score(rows, [True, *plans])[0]
            share = score(rows, [False, *plans])[0]
            gains[sum(plans)].append(specialize-share)
    return [Fraction(sum(values), len(values)) for values in gains]


def threshold(marginals):
    def delta(q):
        return sum(float(coef)*comb(3, j)*q**j*(1-q)**(3-j) for j, coef in enumerate(marginals))
    assert marginals[0] > 0 > marginals[-1] and all(x>=y for x,y in zip(marginals,marginals[1:]))
    return brentq(delta, 0, 1)


def report():
    prices = {}
    lines = ['# How peer beliefs can reverse a private handover choice', '',
             'Suppose an operator knows the eight possible private types and believes every peer specializes independently '
             'with the same probability q, independently of type. Conditional on the focal type, the three other types are '
             'drawn uniformly without replacement. These are illustrative subjective beliefs. The private prompts specified '
             'neither this distribution nor q. Under this belief and a pure team objective, expected advantage from specializing is '
             'the weighted sum of the four conditional gains below, with Binomial(3,q) probabilities.', '',
             '| Focal gain, loss | Δ if 0 peers specialize | Δ if 1 | Δ if 2 | Δ if 3 | Break-even peer probability |',
             '|---|---:|---:|---:|---:|---:|']
    for t in POPULATION:
        gains = marginal_by_peer_count(t)
        price = threshold(gains)
        prices[t] = price
        lines.append('| '+' | '.join([str(t), *[str(x) for x in gains], f'{price:.2%}'])+' |')
    lines += ['', f'Each row has a unique crossing. An operator maximizing expected team records strictly specializes on every type if '
              'q ≤ 38% and strictly shares on every type if q ≥ 79%. '
              'Two operators can therefore take opposite actions at all eight private types solely through different expectations of peers. '
              'These conjectures need not be correct about actual teammates. The separate exact team benchmark optimizes over mutually consistent policies.', '',
              'As a descriptive check, apply a single q per configuration and role to the matched decisions. At each type, specialization is optimal '
              'for q at or below its break-even point, and sharing is optimal for q at or above it. Either action is allowed at indifference. '
              'The best agreement was selected on these same observations and does not measure out-of-sample accuracy or elicit a subjective probability.', '',
              '| Configuration | Role | Usable decisions | Most consistent with one q | All-compatible q |',
              '|---|---|---:|---:|---|']
    data = read('matched')
    candidates = [0, *sorted(prices.values()), 1]
    for model, role in itertools.product(MODELS, ('own','delegate')):
        rows = []
        for r in data:
            t = r['task']
            action = letter(r)
            if t['model'] != model or t['role'] != role or action is None:
                continue
            cutoff = prices[tuple(t['game']['rows'][t['desk']])]
            rows.append((cutoff, action == t['game']['local'][t['desk']]))
        hi = min((cutoff for cutoff, keep in rows if keep), default=1)
        lo = max((cutoff for cutoff, keep in rows if not keep), default=0)
        most = max(sum(q<=cutoff if keep else q>=cutoff for cutoff,keep in rows) for q in candidates)
        possible = f'[{lo:.2%}, {hi:.2%}]' if lo<=hi else 'empty'
        lines.append(f'| {model} | {role} | {len(rows)} | {most} | {possible} |')
    lines += ['', 'A decision outside the best-fitting one-probability account could come from type-dependent beliefs, numerical error, '
              'or a different objective. The registered lottery experiment directly states the probability and fixes the personal consequence of both actions. '
              '[Forecast protocol](forecast-protocol.md) · [Known-payoff bonus check](revealed.md)']
    return '\n'.join(lines)+'\n'


if __name__ == '__main__':
    print(report(), end='')
