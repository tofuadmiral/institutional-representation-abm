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

The empirical implication is a contrast at a different information set. Reveal which peer plans are binding, price both actions under the common objective, then change whose continued operation depends on the focal decision. The first diagnostic and the committed-peer arm operationalize that comparison. The simultaneous-revision arm asks how much uncertainty peers reintroduce when their own plans can change.
