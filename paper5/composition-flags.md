# Apparent costly retention under two roster rules

Each desk has the same marginal chance of receiving each configuration and taking each format under both rules. Only the joint assignment of the four models across desks changes. A flag requires that a specialized incumbent was retained and that switching its earlier decision to shared would strictly increase total team output, holding peer formats fixed and reallocating the continuation slots. The two rules reuse the same isolated choices.

| Roster rule | Retentions per world | Costly flags per world | Flags per retained operator, pooled |
|---|---:|---:|---:|
| Two Sol and two DeepSeek | 1.95 | 0.22 | 11.1% |
| All Sol or all DeepSeek | 1.20 | 0.93 | 77.1% |

Balanced minus homogeneous flags per world: -0.71 [-0.87, -0.53] (marginal paired 95% world bootstrap with operational fallback). The full missingness range is [-0.71, -0.71]. The two observed specialization sets were nested in 20/20 worlds with complete decisions for both configurations. There were 20 assigned worlds.

Flag counts are a supplementary, exploratory outcome. They describe an analyst observing all four decisions after the fact.

## Size of the counterfactual loss

For a retained specialist i, let c be the largest gain plus loss among specialists left without a slot, or zero if there are none. Switching i to shared records increases team output by exactly c minus its individual gain. These cumulative fractions use the original desk-order tie rule. Different retained desks can compete for the same replacement, so their individual improvements cannot generally be added.

| Roster rule | At least 1 record | At least 3 | At least 5 | At least 10 |
|---|---:|---:|---:|---:|
| Two Sol and two DeepSeek | 11.1% | 8.5% | 5.6% | 0.9% |
| All Sol or all DeepSeek | 77.1% | 66.7% | 54.2% | 14.6% |

## Holding the operator and its retention fixed

For each desk in each balanced seat assignment, give that same desk the same recorded model and reply in a homogeneous team. The three other seats can change models. The focal operator can continue in both teams, one team, or neither. Each desk receives each model in half of the six balanced assignments. This pairing therefore reproduces the original homogeneous lottery in expectation.

| Focal operator continues | Weighted desk comparisons | Flags under homogeneous | Flags under balanced | Contribution to balanced − homogeneous flags per team |
|---|---:|---:|---:|---:|
| Both rosters | 139 | 111 | 21 | -0.750 |
| Balanced only | 95 | 0 | 5 | +0.042 |
| Homogeneous only | 5 | 0 | 0 | +0.000 |
| Neither | 241 | 0 | 0 | +0.000 |

Among the 139 weighted desk comparisons retained under both rosters, 99 were flagged only under homogeneous peers, 9 only under balanced peers, 12 under both and 19 under neither. The conditional rate difference is -64.7% (95% paired world-bootstrap interval -84.3% to -45.9%).

The independent sampling units are the 20 generated worlds. The 480 desk–assignment comparisons enumerate fixed roster possibilities within those worlds. The decomposition is an exploratory analysis of observed private decisions under the printed scheduling rule.
