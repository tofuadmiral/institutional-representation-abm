# Team composition at fixed model exposure

Each desk saw only its own private numbers. The two-model teams use two instances of each model with uniformly assigned desks. The comparison lottery chooses a homogeneous team with the same expected number of assignments per model. The one-of-each comparison likewise weights four homogeneous teams equally. Team scores count records above the all-shared baseline. The six assignments per pair and 24 per four-model team all reuse the recorded choices in the same world. Worlds are the independent sampling units. The shared-record fallback is used in the first three numerical columns. The final column allows both actions for every missing reply, keeping the same action across all rosters that use it.

## Incumbents in 14 worlds

| Team | Balanced team | Homogeneous lottery | Difference [95% paired world bootstrap] | Full missingness bounds on difference |
|---|---:|---:|---:|---:|
| Sol + Opus | 9.18 | 7.57 | +1.61 [+0.38, +3.12] | [+1.61, +1.61] |
| Sol + Argon | 6.14 | 6.29 | -0.14 [-0.43, +0.00] | [-0.14, -0.14] |
| Sol + DeepSeek | 13.13 | 4.46 | +8.67 [+5.87, +11.51] | [+8.67, +8.67] |
| Opus + Argon | 10.99 | 10.71 | +0.27 [-0.60, +1.42] | [+0.27, +0.27] |
| Opus + DeepSeek | 11.94 | 8.89 | +3.05 [+0.88, +5.73] | [+3.05, +3.05] |
| Argon + DeepSeek | 13.11 | 7.61 | +5.50 [+2.98, +8.15] | [+5.50, +5.50] |
| One of each | 11.91 | 7.59 | +4.32 [+2.98, +5.61] | [+4.32, +4.32] |

A public lottery instructing exactly two uniformly drawn desks to specialize yields 14.68 records. An informed scheduler allowed to choose formats at every desk yields 19.29 by specializing the two largest gains. The four homogeneous scores are Sol 3.14, Opus 12.00, Argon 9.43, DeepSeek 5.79.

Valid actions per issued decision: Sol 56/56, Opus 56/56, Argon 56/56, DeepSeek 56/56.

The registered primary contrast is the Sol + DeepSeek incumbent row. All other rows are descriptive. These payoff pairs were excluded from the original eight-type population, and every decision was elicited afresh.

## What does assigning two specialists in advance buy?

A public lottery selects exactly two desks to specialize, uniformly before any private values or replies are seen. Both are retained and neither displaces a specialist. The expected score in each world is half the sum of its four gains.

| Held-out world | Balanced Sol–DeepSeek | Homogeneous lottery | Public assignment | Balanced − homogeneous | Balanced − public |
|---|---:|---:|---:|---:|---:|
| 0 | 14.00 | 1.00 | 14.00 | +13.00 | +0.00 |
| 1 | 14.33 | 14.00 | 17.00 | +0.33 | -2.67 |
| 2 | 19.00 | 4.50 | 19.00 | +14.50 | +0.00 |
| 3 | 12.00 | 8.50 | 13.50 | +3.50 | -1.50 |
| 4 | 14.50 | 1.00 | 14.50 | +13.50 | +0.00 |
| 5 | 8.33 | 9.00 | 13.00 | -0.67 | -4.67 |
| 6 | 8.00 | 1.50 | 13.00 | +6.50 | -5.00 |
| 7 | 13.00 | 1.00 | 13.00 | +12.00 | +0.00 |
| 8 | 12.33 | 5.50 | 14.00 | +6.83 | -1.67 |
| 9 | 11.00 | 5.00 | 13.00 | +6.00 | -2.00 |
| 10 | 18.50 | 2.00 | 18.50 | +16.50 | +0.00 |
| 11 | 11.50 | 4.50 | 13.50 | +7.00 | -2.00 |
| 12 | 12.00 | -4.00 | 12.00 | +16.00 | +0.00 |
| 13 | 15.33 | 9.00 | 17.50 | +6.33 | -2.17 |

Balanced minus public assignment averaged -1.55 [-2.45, -0.73] records per team with a paired 95% world-bootstrap interval. Public assignment scored strictly higher in 8 worlds, tied in 6, and scored lower in 0. Public assignment minus the homogeneous lottery averaged +10.21 [+8.04, +12.39] records.

The primary balanced-minus-homogeneous contrast was positive in 13 worlds and negative in 1. The mean after omitting any one world ranges from 8.06 to 9.38 records. The supplementary exact two-sided sign test gives p = 0.00183 for equal chances of either sign among worlds with a nonzero difference. This test concerns the direction of the difference. The preregistered primary estimand is its mean.

## Which records does a balanced roster recover?

Start from the gains all specialists would produce if every specialist could continue. A displaced specialist forgoes its gain and incurs its transfer loss. Each desk specializes with the same probability under both roster rules, so their expected starting totals are identical in every world. Their team score difference is exactly the difference in displaced gains plus transfer losses.

| Balanced roster | Fewer displaced specialists per team | Recovered specialist gains | Avoided transfer losses | Total change in records |
|---|---:|---:|---:|---:|
| Sol + Opus | +0.131 | +1.00 | +0.61 | +1.61 |
| Sol + Argon | -0.012 | -0.11 | -0.04 | -0.14 |
| Sol + DeepSeek | +0.643 | +4.02 | +4.64 | +8.67 |
| Opus + Argon | +0.024 | +0.07 | +0.20 | +0.27 |
| Opus + DeepSeek | +0.190 | +1.27 | +1.77 | +3.05 |
| Argon + DeepSeek | +0.393 | +2.27 | +3.23 | +5.50 |
| One of each | +0.318 | +2.00 | +2.32 | +4.32 |

Positive entries are improvements over the equally exposed homogeneous lottery. Entries average the same held-out worlds as the primary outcome. The gain and loss columns use the announced desk order to break priority ties. A different optimal tie-break can change their split while preserving their sum. Components are rounded separately.

## Does the option letter account for the model contrast?

The generator independently assigned A or B to the desk-specific format at each desk. Every model answering a given desk saw the same assignment. The following supplementary counts use the private incumbent prompts.

| Configuration | Chose specialization when coded A / usable | Chose specialization when coded B / usable | Exact two-sided p | Four-model Bonferroni p |
|---|---:|---:|---:|---:|
| openai/gpt-5.6-sol | 3/27 | 2/29 | 0.5938 | 1.0000 |
| anthropic/claude-opus-5.5 | 15/27 | 12/29 | 0.5362 | 1.0000 |
| google/gemini-4-argon | 12/27 | 2/29 | 0.0177 | 0.0709 |
| deepseek/deepseek-v4-pro-0813 | 24/27 | 27/29 | 0.2812 | 1.0000 |

The Sol–DeepSeek difference in semantic choices appears under both labels. Each desk received only its assigned encoding. Different cases can therefore contribute to the A and B columns.

All 224 held-out replies were usable. Under the sharp null that a desk’s semantic decision would be unchanged by relabeling, we keep its observed action fixed and permute which desks received A within each world, preserving that world’s number of A labels. The statistic is the total number of A-coded specialist decisions. Its exact two-sided tail counts assignments at least as far from the conditional expectation as observed. The adjustment covers the four model tests in this exploratory held-out analysis.
