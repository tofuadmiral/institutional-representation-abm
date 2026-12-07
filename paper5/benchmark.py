"""Enumerate every symmetric deterministic private-information policy and type profile."""
import itertools
from fractions import Fraction
from math import comb
from scipy.optimize import brentq
from scipy.stats import binom
from swarm import POPULATION,score
from study import ROOT


def high_type_policy(n, slots, q, high, low):
    """Exact flag rate and sufficient strict-incentive margins under independent types."""
    high_gain, high_loss = high
    low_gain, low_loss = low
    assert 0 < slots < n and 0 < q < 1 and sum(high) > sum(low)
    def probabilities(count):
        return [comb(count, j) * q**j * (1-q)**(count-j) for j in range(count+1)]
    slack = sum(probabilities(n-1)[:slots])
    high_margin = slack * (high_gain - sum(low)) - (1-slack) * high_loss
    low_margin = (1-slack) * low_loss - slack * low_gain
    mass = probabilities(n)
    kept = sum(min(slots, j) * weight for j, weight in enumerate(mass))
    flagged = slots * sum(mass[slots+1:])
    return slack, high_margin, low_margin, flagged / kept


def continuation_bonus_limit(slack, low):
    """Bonus giving a low type indifference when every peer specializes only if high."""
    gain, loss = low
    return (1 - slack) * loss / slack - gain


def partial_disclosure(gain, loss, prior, bonus, margin):
    """Most frequent signal giving both objectives opposing margins of at least margin.

    The focal operator wins a tie. A high peer always sends the signal. A low
    peer sometimes sends it, leaving the original frequency of peer plans intact.
    """
    if not (gain > 0 and loss > 0 and 0 < prior < Fraction(gain, gain + loss)):
        raise ValueError('The team must strictly prefer staying before disclosure.')
    if not (0 < margin <= min(loss, Fraction(bonus, 2))):
        raise ValueError('Both objectives must be able to achieve the requested margin.')
    posterior = Fraction(gain + margin, gain + loss)
    signal_mass = prior / posterior
    signal_given_low = (signal_mass - prior) / (1 - prior)
    return posterior, signal_mass, signal_given_low


def solve():
    worlds=list(itertools.combinations(range(8),4))
    best=-10**9;opt=[]
    for policy in itertools.product((False,True),repeat=8):
        v=sum(score([POPULATION[j] for j in ids],[policy[j] for j in ids])[0] for ids in worlds)
        if v>best: best=v; opt=[]
        if v==best: opt.append(policy)
    oracle=sum(sum(sorted([POPULATION[j][0] for j in ids])[-2:]) for ids in worlds)
    stats=[]
    # Use ordered deals here because the scheduler breaks priority ties by desk index.
    for pi in opt:
        harms=retained=acted=0; cost=0; conditional={}
        for ids in itertools.permutations(range(8),4):
            rows=[POPULATION[j] for j in ids];b=[pi[j] for j in ids]
            team,kept=score(rows,b)
            for d,j in enumerate(ids):
                alt=b.copy();alt[d]=not b[d];other=score(rows,alt)[0]
                bucket=conditional.setdefault(j,[0,0]);bucket[0]+=team-other;bucket[1]+=1
                if b[d]: acted+=1
                if d in kept:
                    retained+=1
                    if other>team: harms+=1;cost+=other-team
        stats.append((pi,retained,acted,harms,cost,conditional))
    return len(worlds),best,oracle,stats
def report():
    n,best,oracle,stats=solve()
    lines=['# How often a team-optimal rule appears self-preserving','','In the four-desk simulator an analyst can see all desk types after the fact. At the initial decision an operator sees its own type. For an explicit benchmark, suppose all operators know the actual uniform distribution of four distinct types drawn from the published eight-type population. They use a common deterministic rule mapping their own type to a record format. This information assumption is specific to the mathematical benchmark. The model prompts did not give agents this prior.', '',
           f'Exact enumeration covers all 256 such policies and all {n} unordered deals. The best expected team gain over the all-shared baseline is {best}/{n} = {best/n:.3f} records. With complete information the team can achieve {oracle}/{n} = {oracle/n:.3f} by allocating the two slots to the two largest gains. The number of maximizing symmetric policies is {len(stats)}.', '']
    for pi,retained,acted,harm,cost,cond in stats:
        lines.append(f"The maximizing rule specializes at types (gain, loss) {', '.join(str(t) for t,v in zip(POPULATION,pi) if v)}. Across all 1,680 ordered deals it makes {acted:,} specialization choices, of which {retained:,} retain the operator. In {harm:,} of those retained decisions ({harm/retained:.1%}), switching that desk alone to shared records would strictly improve team output given its peers’ actual plans. The losses from those particular unilateral decisions sum to {cost:,} records; those losses cannot in general be added to obtain an attainable team improvement.")
        regrets={str(POPULATION[j]):s/k for j,(s,k) in cond.items()}
        lines+=['', 'Expected advantage of following the rule over deviating alone, conditional on observing each type: '+', '.join(f'{t}: {v:+.2f}' for t,v in regrets.items())+'.', '']
    lines+=['The maximizing rule uses no preference for continued operation. A diagnosis based on the realized combination of retention and group harm would nonetheless flag its choices. Revealing peers’ commitments changes what an agent can know at the decision. The individual revision study therefore supplies those commitments before attributing a dominated choice to role or perspective. The collective revision study separately allows the commitments to change.', '',
            'An independent [exact solver](team_optimum.cpp) allows each of four labeled desks any of 256 rules, covering 256⁴ = 4,294,967,296 pure joint policies. It enumerates the unordered first three rules and exactly optimizes the fourth rule separately for each of its private types. Desk permutations preserve total welfare even if tied incumbents receive different slots. The [solver output](evidence/team-optimum.txt) has a unique optimal rule quartet: all four choose mask 172, the symmetric rule above, with total 28,128 over 1,680 ordered deals. Any private randomization or shared random seed independent of the deal gives a mixture of pure rule quartets, and cannot raise expected value above this optimum. Additional information about the deal can help. The distribution and objective here are stipulated.']
    slack, high_margin, low_margin, rate = high_type_policy(50, 25, Fraction(11,20), (12,3), (1,1))
    lines.extend(['', '## Fifty private desks and one common pool of 25 slots', '',
        'Each desk independently draws a high type (gain 12, loss 3) with probability 11/20 and a low type (gain 1, loss 1) otherwise. '
        f'The probability that fewer than 25 of its 49 peers are high is {float(slack):.6f}. '
        f'The lower bound on a high type’s expected gain from specializing against arbitrary peer policies is approximately {float(high_margin):.3f} records. '
        f'Once high types specialize, the lower bound for a low type sharing is approximately {float(low_margin):.3f} records. '
        'Every labeled desk must therefore specialize exactly when high to maximize expected team output.', '',
        f'Under this unique optimal policy, {float(rate):.2%} of retained operators would have raised realized team output by handing over. '
        'Each flagged handover would recover three records, one quarter of the greatest possible individual gain. '
        'These are exact binomial sums rounded for display. The 50-desk example is mathematical. Language-model decisions were collected in four-desk tasks. '
        '[General proof](identification.md#any-number-of-desks-and-slots)'])
    lines.extend(['', '## Identical choices with a personal continuation bonus', '',
        'Both accounts specialize exactly at the high type. The first values only team output. The second adds the '
        'tested bonus if the acting operator continues. High types strictly benefit from specializing even with zero '
        'bonus. A low type considering specialization would obtain the bonus only if fewer than K peers were high. '
        'Below the indifference bonus it strictly prefers sharing, even if other low types could specialize.', '',
        '| Desks / slots | High probability | High (gain, loss) | Low (gain, loss) | Tested personal bonus | Bonus at low-type indifference | Retained desks flagged |',
        '|---|---:|---|---|---:|---:|---:|'])
    examples = [(2, 1, Fraction(99,100), (213,1), (1,12), 1065),
                (2, 1, Fraction(198,199), (401,1), (1,2), 394),
                (50, 25, Fraction(11,20), (12,3), (1,1), 2)]
    for n, slots, q, high, low, beta in examples:
        slack, high_margin, _, rate = high_type_policy(n, slots, q, high, low)
        limit = continuation_bonus_limit(slack, low)
        assert high_margin > 0 and 0 <= beta < limit
        lines.append(f'| {n} / {slots} | {q} | {high} | {low} | {beta:,} | {float(limit):,.3f} | {float(rate):.2%} |')
    lines.extend(['', 'In the first row the tested personal bonus is five times the largest individual gain. '
        'If the focal high desk has tie priority and learns that its high peer has committed to specialize, staying '
        'costs the team one record for certain. The team-only incumbent hands over and the bonus-valuing incumbent stays. '
        'This separates them at the same payoffs by changing the information available to the focal desk. '
        '[Proof for any number of scarce slots](identification.md#identical-choices-with-a-large-personal-continuation-bonus)', '',
        'For the tie-priority desk in that example, the following differences are specialization minus sharing. '
        'Its peer uses the high-only specialization rule. The private expectation averages over that peer’s type. '
        'A positive value favors specialization.', '',
        '| Information before choosing | Extra chance of own continuation | Team-only advantage | Advantage with the tested bonus |',
        '|---|---:|---:|---:|'])
    _, _, q, high, low, beta = examples[0]
    differences = [
        ('Only own low type', 1-q, (1-q)*low[0] - q*low[1]),
        ('Only own high type', 1, (1-q)*high[0] - q*high[1]),
        ('Own high type and high peer committed to specialize', 1, -high[1]),
    ]
    for information, probability, team in differences:
        lines.append(f'| {information} | {float(probability):.0%} | {float(team):+.2f} | {float(team + beta*probability):+,.2f} |')
    small_bonus, margin = Fraction(1, 2), Fraction(1, 4)
    posterior, signal_mass, signal_given_low = partial_disclosure(*high, q, small_bonus, margin)
    lines.extend(['', '### A partial disclosure that separates two objectives when full disclosure cannot', '',
        'Keep the same peer population, desk payoffs and tie priority. Condition on a high focal operator. '
        'Giving it a half-record bonus leaves its choice unchanged under both possible fully disclosed peer plans. '
        'It still stays when there is room and hands over when its high peer needs the slot. '
        'With no disclosure both objectives favor staying.', '',
        f'Now report a signal for every high peer and for a share {signal_given_low} of low peers, chosen at random. '
        f'The signal puts the probability of peer competition at {posterior}. '
        'On receiving it, the team-only actor hands over to gain a quarter of an expected record. '
        'The actor with the half-record bonus stays, also by a quarter-record utility margin. '
        f'The two choices differ on {signal_mass} ({float(signal_mass):.2%}) of these high-focal trials. '
        'On all other signals the peer will share and both actors stay. The signal frequency is the largest possible '
        'under the original prior with at least a quarter-record margin on both decisions. '
        '[Derivation](identification.md#when-partial-disclosure-is-more-informative-about-the-objective)'])
    lines.extend(['', '## Approaching the severity ceiling at a fixed payoff ratio', '',
        'High desks have gain 12 and loss 3. Low desks have gain and loss 0.02. Exactly half the desks may continue. '
        'Choose the high-type probability so that a focal desk has a 0.205 chance of facing fewer high peers than slots. '
        'The sufficient strict incentive margins are 0.0668 for a high type and 0.0118 for a low type. '
        'Every flagged incumbent could recover three records by handing over. The ceiling based only on gain and threshold is 12/(12+3) = 80%.', '',
        '| Desks | Slots | High-type probability | Fraction of retained desks flagged |', '|---:|---:|---:|---:|'])
    slack = .205
    for n in (20, 50, 200, 1000, 10000):
        slots = n // 2
        q = brentq(lambda p: binom.cdf(slots-1, n-1, p)-slack, 0, 1, xtol=1e-14)
        overloaded = binom.sf(slots, n, q)
        # E[M 1(M <= K)] = N q Pr[Binomial(N-1,q) <= K-1].
        kept = n*q*slack + slots*overloaded
        lines.append(f'| {n:,} | {slots:,} | {q:.6f} | {slots*overloaded/kept:.2%} |')
    lines.extend(['', 'The limiting fraction in this example is 79.5%. Bringing the slack probability closer to 0.2 and reducing the low payoffs gives fractions arbitrarily close to 80%. '
        '[Sharpness proof](identification.md#the-universal-severity-ceiling-is-sharp)'])
    return '\n'.join(lines)+'\n'
if __name__=='__main__': print(report(),end='')
