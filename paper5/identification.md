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

## How the size of a loss limits the flag rate

Let S be the specialist set, R its retained subset and W(S) the team’s output. For a specialist i define Dᵢ = W(S)−W(S without i). At a policy that maximizes common team output, replacing any one desk’s private rule with “always share” cannot improve expected output. Summing these feasible single-desk comparisons gives E[Σᵢ∈S Dᵢ] ≥ 0. This necessary condition also holds at a profile of decentralized best responses, under the actual type and roster distribution.

For a retained specialist, Dᵢ ≤ gᵢ, since sharing forgoes its gain and can release a slot for a peer. For an unretained specialist Dᵢ = −ℓᵢ. Suppose gᵢ ≤ G and write Fₜ for the number of retained specialists whose unilateral handover would increase output by at least t > 0. In every world the retained specialists counted by Fₜ contribute at most −t each to the sum, and every other retained specialist contributes at most G. Taking expectations gives

    (G+t) E[Fₜ] + E[Σᵢ∈S without R ℓᵢ] ≤ G E[|R|].

When E[|R|] > 0, the fraction E[Fₜ]/E[|R|] is at most G/(G+t). For example, where even the largest specialization gain is 12 records, at most 12/17 of retained desks can lose at least five records under a team-optimal policy. Counting displaced losses can lower this ceiling. A high incidence of small losses and a high incidence of losses comparable to the largest possible gain carry different information.

There is a related diagnostic an evaluator can actually implement. Pick a desk uniformly before seeing any types or replies and commit it to sharing. The other desks keep their usual choices. If this improves expected output, a feasible policy using no extra information beats the original one. A commitment to specialize gives a second comparison for teams that share too often. A profitable commitment demonstrates avoidable loss under the specified distribution. It does not establish whose preferences caused it. The [held-out roster analysis](composition-holdout-flags.md#assigning-one-desks-format-before-seeing-any-private-information) implements these two comparisons.

Revealing which peer plans are binding gives a separate test. Price both actions under the common objective, then change whose continued operation depends on the focal decision. The first diagnostic and the committed-peer arm operationalize that comparison. The simultaneous-revision arm asks how much uncertainty peers reintroduce when their own plans can change.
