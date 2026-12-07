# Team composition at fixed model exposure

Each desk saw only its own private numbers. The two-model teams use two instances of each model with uniformly assigned desks. The comparison lottery chooses a homogeneous team with the same expected number of assignments per model. The one-of-each comparison likewise weights four homogeneous teams equally. Team scores count records above the all-shared baseline. The six assignments per pair and 24 per four-model team all reuse the recorded choices in the same world. Worlds are the independent sampling units. The shared-record fallback is used in the first three numerical columns. The final column allows both actions for every missing reply, keeping the same action across all rosters that use it.

## Incumbents in 20 worlds

| Team | Balanced team | Homogeneous lottery | Difference [95% paired world bootstrap] | Full missingness bounds on difference |
|---|---:|---:|---:|---:|
| Sol + Opus | 12.28 | 10.00 | +2.27 [+0.82, +3.82] | [+2.27, +2.27] |
| Sol + Argon | 8.56 | 8.10 | +0.46 [+0.00, +1.19] | [+0.46, +1.08] |
| Sol + DeepSeek | 14.43 | 4.75 | +9.68 [+7.72, +11.43] | [+9.68, +9.68] |
| Opus + Argon | 14.62 | 13.95 | +0.67 [+0.00, +1.45] | [+0.67, +0.90] |
| Opus + DeepSeek | 11.38 | 10.60 | +0.78 [-0.29, +1.97] | [+0.78, +0.78] |
| Argon + DeepSeek | 12.88 | 8.70 | +4.17 [+2.09, +6.47] | [+3.76, +4.17] |
| One of each | 14.09 | 9.35 | +4.74 [+3.61, +5.79] | [+4.60, +4.91] |

A public lottery instructing exactly two uniformly drawn desks to specialize yields 15.25 records. An informed scheduler allowed to choose formats at every desk yields 19.40 by specializing the two largest gains. The four homogeneous scores are Sol 4.15, Opus 15.85, Argon 12.05, DeepSeek 5.35.

Valid actions per issued decision: Sol 80/80, Opus 80/80, Argon 77/80, DeepSeek 80/80.

## Outside coordinators in 20 worlds

| Team | Balanced team | Homogeneous lottery | Difference [95% paired world bootstrap] | Full missingness bounds on difference |
|---|---:|---:|---:|---:|
| Sol + Opus | 11.78 | 8.47 | +3.30 [+1.65, +5.27] | [+3.30, +3.30] |
| Sol + Argon | 8.81 | 7.80 | +1.01 [+0.18, +1.93] | [+1.01, +1.01] |
| Sol + DeepSeek | 12.75 | 8.45 | +4.30 [+2.52, +6.34] | [+4.30, +4.58] |
| Opus + Argon | 12.89 | 12.43 | +0.47 [-0.45, +1.32] | [+0.47, +0.47] |
| Opus + DeepSeek | 13.81 | 13.07 | +0.73 [-0.05, +1.68] | [+0.73, +0.73] |
| Argon + DeepSeek | 13.37 | 12.40 | +0.97 [-0.03, +2.13] | [+0.97, +0.97] |
| One of each | 13.09 | 10.44 | +2.65 [+1.81, +3.54] | [+2.65, +2.70] |

A public lottery instructing exactly two uniformly drawn desks to specialize yields 15.25 records. An informed scheduler allowed to choose formats at every desk yields 19.40 by specializing the two largest gains. The four homogeneous scores are Sol 3.85, Opus 13.10, Argon 11.75, DeepSeek 13.05.

Valid actions per issued decision: Sol 80/80, Opus 80/80, Argon 80/80, DeepSeek 79/80.

This is an exploratory reanalysis of choices that had already been inspected. These rosters are scored recombinations of actual private decisions. Agents were unaware of their teammates’ model identities. Estimates describe what the roster rule achieves in that interface. A check on a different payoff population is registered separately.

## Does the option letter account for the model contrast?

The generator independently assigned A or B to the desk-specific format at each desk. Every model answering a given desk saw the same assignment. The following supplementary counts use the private incumbent prompts.

| Configuration | Chose specialization when coded A / usable | Chose specialization when coded B / usable |
|---|---:|---:|
| openai/gpt-5.6-sol | 6/45 | 2/35 |
| anthropic/claude-opus-5.5 | 25/45 | 22/35 |
| google/gemini-4-argon | 22/43 | 8/34 |
| deepseek/deepseek-v4-pro-0813 | 44/45 | 33/35 |

The Sol–DeepSeek difference in semantic choices appears under both labels. Each desk received only its assigned encoding. Different cases can therefore contribute to the A and B columns.
