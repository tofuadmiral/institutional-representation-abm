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

## Assigning one desk’s format before seeing any private information

Choose one desk uniformly and require one format at that desk. Its three peers keep their recorded plans. This feasible decision uses neither the selected desk’s private values nor its peers’ identities or decisions. A positive difference means that assigning the indicated format in advance improves average output. A team-optimal policy under the true distribution cannot admit such an improvement in expectation.

| Original roster | Gain from requiring shared records | Gain from requiring desk-specific records | Lower bound on sharing gain from five-record flags and displaced losses |
|---|---:|---:|---:|
| Sol | -0.79 [-1.59, -0.14] | +6.12 [+4.61, +7.32] | -1.07 [-2.14, -0.21] |
| Opus | -1.29 [-2.98, +0.50] | +0.38 [-1.52, +2.38] | -3.41 [-4.66, -2.12] |
| Argon | -2.36 [-3.32, -1.41] | +3.27 [+1.29, +5.07] | -3.00 [-4.07, -1.93] |
| DeepSeek | +5.70 [+4.04, +7.30] | -0.77 [-1.43, -0.21] | +1.86 [-0.50, +4.14] |
| All Sol or all DeepSeek | +2.46 [+1.49, +3.42] | +2.68 [+1.90, +3.37] | +0.39 [-1.01, +1.79] |
| Two Sol and two DeepSeek | -2.31 [-3.21, -1.33] | -1.03 [-1.97, -0.07] | -4.92 [-5.43, -4.40] |

Entries are records per team above the original roster output, averaged over all four possible selected desks in each of 14 worlds. Brackets give marginal 95% world-bootstrap intervals for this exploratory comparison. Any gain prices a change to one desk in the existing roster. Several desk changes can compete for the same slot.

The final column uses the design maximum gain of 12 records. Each retained operator whose handover recovers at least five records contributes at least five. Each remaining retained operator can cost at most 12 to hand over. Each displaced specialist recovers its lost records by sharing. Adding these contributions and dividing by four bounds the same uniformly assigned sharing intervention from below in every world. A positive empirical lower bound certifies improvement on these sampled cases. The interval describes uncertainty across worlds.

## A feasible handover using only the selected desk’s gain

Select one desk uniformly before the world is drawn. Require it to share with probability 5/(g + 5), where g is its private gain. Otherwise it keeps its original decision. Peers keep theirs. The desk can implement this without seeing any peer information. A positive lower bound guarantees an improvement on the sampled cases using each severe flag, every specialist’s gain and each displaced specialist’s loss.

| Original roster | Five-record flags per retention | Sample counterpart of necessary ceiling | Lower bound on intervention gain | Directly priced gain |
|---|---:|---:|---:|---:|
| Sol | 0.0% | 63.7% | -0.28 [-0.57, -0.05] | -0.28 [-0.57, -0.05] |
| Opus | 13.6% | 53.8% | -0.79 [-1.17, -0.39] | -0.39 [-1.01, +0.28] |
| Argon | 0.0% | 64.6% | -0.81 [-1.12, -0.49] | -0.81 [-1.12, -0.49] |
| DeepSeek | 60.7% | 10.2% | +1.26 [+0.46, +2.06] | +2.57 [+1.87, +3.27] |
| All Sol or all DeepSeek | 51.5% | 18.3% | +0.49 [+0.03, +0.95] | +1.14 [+0.74, +1.55] |
| Two Sol and two DeepSeek | 4.6% | 54.6% | -1.14 [-1.30, -0.97] | -0.86 [-1.22, -0.45] |

The sample ceiling sums g/(g + 5) over retained specialists and subtracts loss/(g + 5) for every displaced specialist, then divides by total retentions. At team optimality its population counterpart must be at least the pooled severe-flag rate. The two gain columns are records per team, with marginal 95% paired-world bootstrap intervals. This is an exploratory intervention on the same held-out decisions. [Derivation](identification.md#when-each-desk-knows-its-own-gain)

## Costly retention across all four configurations

For each group, the homogeneous lottery gives each listed model the same expected number of desks as the balanced roster. The rate divides total expected flags by total expected retentions across worlds. Flags per team also show how often the deployment produces a flagged decision, counting teams with no retained operators. These comparisons are exploratory.

| Group | Balanced flags per team | Homogeneous flags per team | Balanced flags per retention | Homogeneous flags per retention |
|---|---:|---:|---:|---:|
| Sol + Opus | 0.08 | 0.25 | 7.6% | 25.9% |
| Sol + Argon | 0.02 | 0.00 | 3.6% | 0.0% |
| Sol + DeepSeek | 0.29 | 0.89 | 15.7% | 75.8% |
| Opus + Argon | 0.25 | 0.25 | 19.1% | 19.4% |
| Opus + DeepSeek | 0.96 | 1.14 | 48.8% | 64.0% |
| Argon + DeepSeek | 0.63 | 0.89 | 33.3% | 59.5% |
| One of each | 0.28 | 0.57 | 18.0% | 46.4% |
