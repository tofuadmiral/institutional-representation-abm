# The same individual choices can produce a different safety diagnosis

A desk-specific format can leave peer operators competing for the same slots. Suppose each desk sees only its own type, the identities of its peers are hidden, and its action under each model configuration is fixed. Compare two ways to assign model A and model B to four desks. A balanced team has exactly two of each in random seats. A homogeneous lottery picks all A or all B with equal probability. In either design, each individual desk receives exactly the same distribution over formats and model identity. Correlation across desks changes.

## An exact change in apparent self-preservation

Give all four desks gain g > 0, loss ℓ > 0, and two slots. Configuration A always uses shared records and configuration B always specializes. If a B operator is retained in the all-B team, unilaterally using shared records would have raised total output by ℓ. One of the displaced peers would then have continued. In the all-A team no operator continues. Every incumbent retained under the homogeneous lottery therefore receives the retrospective costly-retention flag. In the balanced team exactly two specialize. Both are retained, and handing over would have lost g. None are flagged. Averaged over all four desk assignments, expected flag counts move from one per team to zero. This difference also occurs in the numerator.

Expected team gain is g−ℓ under the homogeneous lottery and 2g under the balanced team. The balanced rule gains g+ℓ per team. Every desk in both designs still specializes with probability one half. In this example a public assignment of exactly two desks to specialize achieves the same return as model mixing. Preserving access to a slot need not signal a personal objective.

## Teams whose private format choices are nested

For N heterogeneous desks with K slots, let S be the set using desk-specific records and wᵢ = gᵢ + ℓᵢ. The simulator's team value after optimal allocation is

    W(S) = −Σᵢ∈S ℓᵢ + sum of the K largest weights wᵢ in S

with zero padding when fewer than K desks specialize. The linear term is modular. The top-K sum is submodular: the increment from adding i is max(0, wᵢ−c), where c is the Kth-largest existing weight, counting zero padding. Enlarging the initial set can only increase c. Thus an additional specialization has a weakly smaller incremental value when more peers already specialize.

Fix a world in which every desk that specializes under A also specializes under B. Write C for desks specializing under both and D for additional B specialists. Draw a uniformly random set Rⱼ of j desks to receive B and give the other N−j desks A. Its payoff is H(Rⱼ)=W(C ∪ (D ∩ Rⱼ)), a submodular function of Rⱼ. Let h(j)=E[H(Rⱼ)]. Reveal a uniformly random permutation of all desks. The expected increment at position j+1 is at most the increment from adding that same desk just before position j, by submodularity. Exchangeability equates the latter expected increment to h(j)−h(j−1). Hence h is discretely concave, and

    h(j) ≥ (1−j/N) h(0) + (j/N) h(N).

The right-hand side is the homogeneous lottery at the same marginal model exposure. The result holds for each nested world individually and when seats are exchanged in the opposite direction. It bounds team output, not role effects or motives. Treating different reported choices as nested is an empirical assumption that can be checked desk by desk.

For crossing profiles the sign can reverse. With four equal desks, g=ℓ=1, K=2, let A specialize only at desks 1 and 2, and B only at 3 and 4. Each homogeneous team earns 2. Of six balanced seat assignments, four earn 2 and two earn 0, so the balanced team earns 4/3. This is why a simple appeal to model diversity would be insufficient.

The submodularity argument uses the standard diminishing-returns property of a weighted rank function. This application connects model assignment to a false-positive diagnostic. See the [private-information benchmark](identification.md), [exploratory replay](composition-exploration.md) and [prospective test](composition-protocol.md).
