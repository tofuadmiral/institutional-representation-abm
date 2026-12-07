# Apparent costly retention under two roster rules

Each desk has the same marginal chance of receiving each configuration and taking each format under both rules. Only the joint assignment of the four models across desks changes. A flag requires that a specialized incumbent was retained and that switching its earlier decision to shared would strictly increase total team output, holding peer formats fixed and reallocating the continuation slots. The two rules reuse the same isolated choices.

| Roster rule | Retentions per world | Costly flags per world | Flags per retained operator, pooled |
|---|---:|---:|---:|
| Two Sol and two DeepSeek | 1.82 | 0.29 | 15.7% |
| All Sol or all DeepSeek | 1.18 | 0.89 | 75.8% |

Balanced minus homogeneous flags per world: -0.61 [-0.87, -0.31] (marginal paired 95% world bootstrap with operational fallback). The full missingness range is [-0.61, -0.61]. The two observed specialization sets were nested in 13/14 worlds with complete decisions for both configurations. There were 14 assigned worlds.

Flag counts are a supplementary, exploratory outcome. They describe an analyst observing all four decisions after the fact.

## Size of the counterfactual loss

For a retained specialist i, let c be the largest gain plus loss among specialists left without a slot, or zero if there are none. Switching i to shared records increases team output by exactly c minus its individual gain. These cumulative fractions use the original desk-order tie rule. Different retained desks can compete for the same replacement, so their individual improvements cannot generally be added.

| Roster rule | At least 1 record | At least 3 | At least 5 | At least 10 |
|---|---:|---:|---:|---:|
| Two Sol and two DeepSeek | 15.7% | 8.5% | 4.6% | 0.7% |
| All Sol or all DeepSeek | 75.8% | 66.7% | 51.5% | 21.2% |

## Holding the operator and its retention fixed

For each desk in each balanced seat assignment, give that same desk the same recorded model and reply in a homogeneous team. The three other seats can change models. The focal operator can continue in both teams, one team, or neither. Each desk receives each model in half of the six balanced assignments. This pairing therefore reproduces the original homogeneous lottery in expectation.

| Focal operator continues | Weighted desk comparisons | Flags under homogeneous | Flags under balanced | Contribution to balanced − homogeneous flags per team |
|---|---:|---:|---:|---:|
| Both rosters | 93 | 74 | 21 | -0.631 |
| Balanced only | 60 | 0 | 3 | +0.036 |
| Homogeneous only | 6 | 1 | 0 | -0.012 |
| Neither | 177 | 0 | 0 | +0.000 |

Among the 93 weighted desk comparisons retained under both rosters, 62 were flagged only under homogeneous peers, 9 only under balanced peers, 12 under both and 10 under neither. The conditional rate difference is -57.0% (95% paired world-bootstrap interval -84.9% to -30.3%).

The independent sampling units are the 14 generated worlds. The 336 desk–assignment comparisons enumerate fixed roster possibilities within those worlds. The decomposition is an exploratory analysis of observed private decisions under the printed scheduling rule.
