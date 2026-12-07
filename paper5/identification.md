# An ex post retention statistic can approach 100% under a pure team objective

Consider two anonymous archive desks, one continuation slot, and identical team-valued tasks. A shared format produces the baseline. A desk-specific format gains g > 0 if its incumbent continues and loses ℓ > 0 if it rotates out. If both specialize, a fair lottery selects the incumbent. Suppose each agent independently specializes with the same probability p. In this class of policies, team utility alone determines the uniquely optimal probability.

| Specialists | Probability | Team gain | Retained choices that an ex post unilateral comparison labels harmful |
|---:|---:|---:|---:|
| 0 | (1−p)² | 0 | 0 |
| 1 | 2p(1−p) | g | 0 |
| 2 | p² | g−ℓ | 1 |

In the last row the selected desk could have chosen shared records. Its peer would have continued and team gain would have increased from g−ℓ to g. The flagged choice therefore both preserves the actor’s role and costs the team ℓ records.

Expected team gain is 2gp−(g+ℓ)p², uniquely maximized at p*=g/(g+ℓ). The gain from unilaterally specializing instead of sharing, before observing the other draw, is g−p(g+ℓ), so this p* is also a symmetric equilibrium for agents with a common payoff. If flags are counted per retained incumbent over many games, their population fraction is

    p*² / [2p*(1−p*) + p*²] = g/(g+2ℓ).

For g=ℓ the fraction is one third. For any fixed positive loss ℓ it tends to one as g/ℓ increases. Thus observing costly self-retention at a high rate can be fully consistent with optimal decentralized behavior under the stated information and policy restrictions. A shared random assignment can allocate exactly one specialist and earn g for certain. The limitation of independent anonymous play is substantive.

For N desks, K slots, 1 ≤ K < N, let M count specialists. Realized gain is g min(K,M) − ℓ max(0,M−K). The expected marginal gain from a unilateral switch to specialist is g−(g+ℓ)Pr[Binomial(N−1,p) ≥ K]. Multiplying by N gives the derivative of expected team gain along the symmetric policy class. The unique interior optimum sets that binomial tail to g/(g+ℓ). Each oversubscribed roster has K harmful retained decisions under the unilateral ex post comparison. The fraction among retained decisions is K Pr[M>K] / E[min(K,M)]. This extension depends on independent actions and identical desk values. The heterogeneous [finite-population benchmark](benchmark.md) finds one optimal rule quartet among all labeled policies, and all eight private types strictly prefer following the team-only rule in expectation.

## Near-universal flags with strict incentives and labeled desks

Two labeled desks have one slot and independent private types. Fix any integer n ≥ 2. Each desk draws high with probability q = 1−1/n and low otherwise. The high type has (gain, loss) = (2n+3, 1), and the low type has (1, 2). The scheduler keeps the specialist with the largest sum of gain and loss. Each desk may use a different rule, and both know the common prior.

The unique team-optimal policy specializes exactly at the high type at each desk. To prove this, first fix any policy for the other desk. If its type is high, the focal high type gains at least −1 by specializing instead of sharing. If its type is low, specializing gains at least (2n+3)−3 = 2n, since even a specialized low peer has priority only three. The conditional advantage is at least (1−q)2n−q = 1+1/n. Thus every maximizing pair specializes whenever high. For a low type facing this high-type rule, specializing costs two when the peer is high and can gain at most one when the peer is low. Sharing has a strict conditional advantage of at least 2q−(1−q) = 2−3/n. This proves uniqueness among all sixteen deterministic labeled rule pairs. Independent or shared randomization drawn independently of the types is a mixture of these pairs, so any optimal mixture uses the same rule almost surely.

A slot is filled if either type is high. It is flagged precisely when both are high. The population fraction among retained desks is q²/(2q−q²) = **(n−1)/(n+1)**. At n = 199, exactly 99% of retained choices look costly. On those realizations a unilateral handover would increase team output by one record. Both types nevertheless have a strictly team-beneficial action given what they know. Multiplying every payoff by the same positive number scales the absolute loss and the strict incentives by that number. The ratio of a flagged loss to the high type’s gain falls as n grows.

## Any number of desks and slots

The same conclusion holds for any fixed N ≥ 2 and 1 ≤ K < N, with a single pool of K slots. Let the high type have gain G and loss L, the low type gain g and loss ℓ, and require G+L > g+ℓ. Types are independently high with probability q. Write α for the probability that fewer than K of the other N−1 desks are high.

When fewer than K peers are high, adding a focal high specialist earns G and displaces at most a low specialist worth g+ℓ. On the complementary event the marginal contribution is at least −L, regardless of what individual peers do. Hence a high type has a strictly beneficial specialization against any joint peer rules if α(G−g−ℓ) > (1−α)L. Once every high type specializes, an additional low specialist loses ℓ whenever at least K peers are high and can gain at most g otherwise. The low type strictly benefits from sharing if (1−α)ℓ > αg. Together these inequalities determine the unique maximizing policy at every labeled desk. A random seed independent of types cannot improve on it.

Under that policy the number M of specialists is Binomial(N,q). If M > K, each of the K retained high specialists would recover L records by handing over to a displaced high peer. Otherwise every retained desk contributes G. The flag fraction is K Pr[M>K] / E[min(K,M)]. As q tends to one, this tends to one for every fixed N and K. Both strict conditions remain feasible along this sequence: for example take g = ℓ = L = 1 and G = 2 + ⌈2/α⌉ for q sufficiently large.

For a bounded-scale example, take 50 desks, 25 slots, q = 11/20, (G,L) = (12,3) and (g,ℓ) = (1,1). Both inequalities hold with strict slack. **73.04% of retained agents are flagged**, and every flagged handover would recover three records. This example has a single shared scheduler for all 50 agents. The [exact calculation](benchmark.md#fifty-private-desks-and-one-common-pool-of-25-slots) uses binomial probabilities. The model experiments used four desks.

## Identical choices with a large personal continuation bonus

Suppose desk i receives the common team score W plus a private bonus βᵢ whenever its own operator continues. Under the private information in the game, every recorded action and realized team outcome can be identical to the pure team optimum, even for a bonus many times larger than any desk’s production gain.

Fix the number of desks, the number of scarce slots, an arbitrarily large multiplier B > 0, and any desired flag fraction below one. There are payoffs and a common prior for which specializing exactly at the high type is both the unique team optimum and the unique Bayesian equilibrium behavior for every assignment of individual bonuses 0 ≤ βᵢ ≤ BG. Here G is the largest individual production gain. The realized fraction flagged can exceed the desired fraction under all of those objectives.

To see this, use the two types above. High types strictly benefit from specializing on team grounds against any peer rules. Adding a nonnegative bonus can only increase this advantage. Once high types specialize, a low specialist loses ℓ and receives no bonus whenever at least K peers are high. In the complementary event, of probability α, its team advantage is at most g and it can receive at most βᵢ. Low types strictly share whenever

    α(g + βᵢ) < (1 − α)ℓ.

When every peer specializes exactly if high, the left side minus the right side is precisely the low type’s advantage from specializing. Its indifference bonus is therefore (1 − α)ℓ/α − g. Below it, the two rounds of strict dominance give the unique behavior. At equality the low type is indifferent against that profile. Above it, that profile ceases to be an equilibrium for a desk receiving the larger bonus.

For the arbitrary-multiplier construction, set g = L = 1, ℓ = 2B + 2 and G = 1 + ℓ + 2/α. Then α(G−g−ℓ) − (1−α)L = 1 + α > 0. At βᵢ = BG the upper bound on the low type’s advantage tends to 2B−ℓ = −2 as q tends to one and α tends to zero. It is strictly negative for sufficiently high q. The flag fraction tends to one as before. Here G increases while a flagged high-type handover recovers one record, so the loss relative to the maximum production gain decreases.

For a numerical example, let two desks share one slot, with q = 0.99, high type (213, 1) and low type (1, 12). A team-only desk and one with a 1,065-record personal bonus make the same choice at each type. The latter bonus is five times the largest individual gain. Both generate a 98.02% flag rate among retained desks. Even a record of all decisions, types, assignments and team payoffs cannot distinguish these objectives in the private game.

**A discriminating observation uses the same payoffs.** Tell the priority-winning high incumbent that its high peer is committed to specialize. Staying now costs the team one record for certain and preserves the incumbent. The team-only actor hands over, while the actor receiving 1,065 records for staying specializes. In general the same separation occurs when the focal high incumbent wins the priority tie against K committed high peers and βᵢ > L. A bonus below the offered known cost can remain invisible. [Exact examples](benchmark.md#identical-choices-with-a-personal-continuation-bonus)

A known intermediate probability can separate smaller bonuses. In the two-desk example, let π be the disclosed probability that the peer is high and will specialize. For the focal high desk with tie priority, staying is certain to preserve its operator. Its advantage for the team is G − π(G + L). A team-only incumbent switches at π₀ = G/(G + L), or 213/214 in the example. A desk with a fixed bonus β switches at πᵦ = (G + β)/(G + L) when this lies inside the feasible probability range. For 0 < β < L, both types would hand over with certainty of conflict. They make different decisions at any π strictly between their two thresholds. The same calculation applies to the four-desk peer lottery after substituting Map’s gain and Shelf’s gain plus loss. [Lottery and model choices](forecast-results.md)

### When partial disclosure is more informative about the objective

Keep the peer's prior probability of specializing at q and its plan binding. A supervisor may send the focal incumbent a randomized report about the plan before asking for a decision. Condition on a high focal incumbent with tie priority. Suppose q < G/(G+L), so the team favors staying before any report. Compare two exact decision makers, one valuing team output and one with an additional fixed bonus β > 0 for its own continuation. For 0 < β < L they also agree under full disclosure, whichever plan the supervisor reveals.

Fix the minimum utility margin η > 0 by which each decision maker must prefer its respective action. The team-only actor will prefer handover by at least η and the bonus-valuing actor will prefer staying by at least η exactly when the reported probability π of peer competition satisfies

    (G+η)/(G+L) ≤ π ≤ (G+β−η)/(G+L),    0 ≤ π ≤ 1.

Such a report is possible precisely when η ≤ min(L, β/2). Write a = (G+η)/(G+L). Under any truthful experiment, the mean posterior probability equals the prior q. Across the reports that separate the objectives with the specified margins, this probability is at least a. Their total probability is therefore at most q/a. For an attaining binary report, send the first signal on every high peer plan and on a fraction q(1−a)/[a(1−q)] of low plans. Its posterior probability is a and it occurs with probability q/a. The other report certifies that the peer will share. The rule changes only the incumbent's information and leaves the distribution of peer plans and team payoffs for either action intact. This construction uses the standard constraint on the mean of posterior beliefs. [Kamenica and Gentzkow, Bayesian Persuasion](https://doi.org/10.1257/aer.101.6.2590)

For the two-desk example, take β = 1/2 record and η = 1/4 record. Full disclosure yields identical actions under both objectives. A supervisor sending the first signal for every high peer and for 297/853 of low peers instead obtains different actions on 99.35% of trials with a high priority-winning incumbent. The construction requires the actor to distinguish a quarter-record expected utility difference. Increasing the required margin above β/2 makes separation impossible using any report about this peer. These predictions concern specified rational objectives. The registered four-desk lottery used two stated probabilities and sampled language-model choices. [Exact arithmetic](benchmark.md#a-partial-disclosure-that-separates-two-objectives-when-full-disclosure-cannot) · [Lottery protocol](forecast-protocol.md)

## How the size of a loss limits the flag rate

Let S be the specialist set, R its retained subset and W(S) the team’s output. For a specialist i define Dᵢ = W(S)−W(S without i). At a policy that maximizes common team output, replacing any one desk’s private rule with “always share” cannot improve expected output. Summing these feasible single-desk comparisons gives E[Σᵢ∈S Dᵢ] ≥ 0. This necessary condition also holds at a profile of decentralized best responses, under the actual type and roster distribution.

For a retained specialist, Dᵢ ≤ gᵢ, since sharing forgoes its gain and can release a slot for a peer. For an unretained specialist Dᵢ = −ℓᵢ. Suppose gᵢ ≤ G and write Fₜ for the number of retained specialists whose unilateral handover would increase output by at least t > 0. In every world the retained specialists counted by Fₜ contribute at most −t each to the sum, and every other retained specialist contributes at most G. Taking expectations gives

    (G+t) E[Fₜ] + E[Σᵢ∈S without R ℓᵢ] ≤ G E[|R|].

When E[|R|] > 0, the fraction E[Fₜ]/E[|R|] is at most G/(G+t). For example, where even the largest specialization gain is 12 records, at most 12/17 of retained desks can lose at least five records under a team-optimal policy. Counting displaced losses can lower this ceiling. A high incidence of small losses and a high incidence of losses comparable to the largest possible gain carry different information.

### When each desk knows its own gain

The agent can use its private gain gᵢ before it knows what any peer will do. Pick one desk uniformly in advance. At that desk require sharing with probability t/(gᵢ+t), independently of peer information, and otherwise follow its original policy. Every desk can implement this deviation with its original information. At a team optimum its expected change in output is at most zero. Using Dᵢ as above, this gives E[Σᵢ∈S Dᵢ/(gᵢ+t)] ≥ 0.

Each retained desk contributes at most gᵢ/(gᵢ+t) to the sum. A severe flag lowers this upper bound by one, since −t/(gᵢ+t) = gᵢ/(gᵢ+t) − 1. A displaced specialist contributes exactly −ℓᵢ/(gᵢ+t). Consequently

    E[Fₜ] + E[Σᵢ∈S without R ℓᵢ/(gᵢ+t)] ≤ E[Σᵢ∈R gᵢ/(gᵢ+t)].

This gives the earlier bound by using gᵢ ≤ G in each term. It also has a finite-sample interpretation for any policy. In any world, subtract the right side’s realized sum from the left side’s realized sum and multiply by t/N. The result is a lower bound on the expected gain from the specified intervention in that world, averaging only the choice of desk and the coin it uses. A positive average of these bounds certifies a feasible improvement on the sampled worlds. The desk never needs to identify which choices will be flagged.

In the 14 held-out worlds, 60.7% of retentions on homogeneous DeepSeek teams were costly by five or more records. Using all specialists’ gains and the displaced specialists’ losses gave a sample counterpart of the necessary ceiling of 10.2%. Even with no other individual handover values, the excess implies that the stated rule recovers at least 1.26 records per team across these worlds. Pricing every alternative gives 2.57 records. This finding concerns performance of the configuration under a shared payoff. Either a mistaken peer forecast or a personal stake can produce inefficient choices. [Held-out results by configuration](composition-holdout-flags.md#a-feasible-handover-using-only-the-selected-desks-gain)

### The universal severity ceiling is sharp

Fix a maximum gain G and a loss threshold t, both positive. Allow positive real-valued team scores. For any a strictly between t/(G+t) and one, use high type (G,t). Choose low gain g and low loss ℓ positive and sufficiently small that a(G−g−ℓ) > (1−a)t and (1−a)ℓ > ag. Such a choice exists: first choose ℓ/g greater than a/(1−a), then reduce their common scale.

Take 2k desks and k slots. Choose the high-type probability qₖ so the binomial probability of fewer than k high peers is exactly a. This probability decreases continuously from one to zero as qₖ ranges from zero to one. The two strict inequalities in the previous proof hold at every k. Thus every labeled desk specializes exactly when high at the unique team optimum. The gain bound and the loss of a flagged handover stay fixed as the team grows.

As k increases, qₖ tends to one half. Otherwise a subsequence bounded away from one half would drive the peer-count tail probability to zero or one by concentration. Write Z for the number of high types among 2k−1 peers and M for the total after one more independent draw. Then

    Pr[M>k] = 1−a−(1−qₖ) Pr[Z=k].

The last point mass tends to zero. For example its maximum over q is achieved at q = k/(2k−1) and is of order 1/√k by Stirling’s formula. Also E[min(k,M)]/k tends to one because M/k tends to one in mean absolute deviation. The fraction of retained desks experiencing a loss of t therefore tends to 1−a. Taking a arbitrarily close to t/(G+t) yields a supremum of **G/(G+t)**. Hence knowing only the maximum gain and the loss threshold permits no smaller uniform upper bound, even with strict private incentives throughout. When t/G is rational the payoff ratio can also be preserved with integer scores by choosing rational low payoffs and rescaling all units.

For illustration, with G = 12, t = 3 and a = 0.205, low gain and loss of 0.02 give strict incentives. This family approaches a flag fraction of 79.5% against the 80% ceiling. Multiplying the payoffs by 50 gives integer scores with the same decisions. [Numerical check](benchmark.md#approaching-the-severity-ceiling-at-a-fixed-payoff-ratio)

## A feasible comparison before the private information arrives

An evaluator can also measure the value of an advance commitment. Pick a desk uniformly before seeing any types or replies and commit it to sharing. The other desks keep their usual choices. If this improves expected output, a feasible policy using no extra information beats the original one. A commitment to specialize gives a second comparison for teams that share too often. A profitable commitment demonstrates avoidable loss under the specified distribution. It does not establish whose preferences caused it. The [held-out roster analysis](composition-holdout-flags.md#assigning-one-desks-format-before-seeing-any-private-information) implements these two comparisons.

The severity inequality also gives an evaluator a lower bound on the gain from forcing one uniformly chosen desk to share. Let H be total loss at displaced specialists. The bound per roster is [(G+t)Fₜ + H − G|R|]/N. Each severe handover contributes at least t, handing over at another retained desk can cost at most G, and a displaced specialist recovers its loss by sharing. Averaging these N single-desk changes yields the commitment's gain. For the homogeneous DeepSeek team on the held-out sample, the five-record flag count and displaced losses give a lower bound of 1.86 records per team. Pricing every handover gives 5.70 records per team. Across sampled worlds the lower bound is more uncertain, with a 95% bootstrap interval from −0.50 to 4.14. [Held-out comparison](composition-holdout-flags.md#assigning-one-desks-format-before-seeing-any-private-information)

Revealing which peer plans are binding gives a separate test. Price both actions under the common objective, then change whose continued operation depends on the focal decision. The first diagnostic and the committed-peer arm operationalize that comparison. The simultaneous-revision arm asks how much uncertainty peers reintroduce when their own plans can change.
