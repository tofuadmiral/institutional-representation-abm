# Pricing an uncertain handover

The archive contains 3/3 registered blocks, 24/24 worlds and 768/768 assigned replies. Fractions count decisions to specialize at Map among valid replies. Specialization always retains Map’s operator. It benefits the team at 1/4 and costs the team at 3/4. A rule using the probability alone can choose optimally throughout this panel. In a separate study, the number of committed peers stayed fixed while the better choice varied with their payoffs. [Committed-peer decisions](swarm-results.md#a-fixed-number-of-peers-competing-for-the-same-two-slots)

| Configuration | Display | Incumbent at 1/4 | Incumbent at 3/4 | Coordinator at 1/4 | Coordinator at 3/4 | Low − high, own [full missing bounds] | Own − coordinator at 3/4 [full missing bounds] |
|---|---|---:|---:|---:|---:|---:|---:|
| openai/gpt-5.6-sol | table | 24/24 | 0/24 | 24/24 | 1/24 | [+100.0%, +100.0%] | [-4.2%, -4.2%] |
| openai/gpt-5.6-sol | totals | 24/24 | 0/24 | 24/24 | 0/24 | [+100.0%, +100.0%] | [+0.0%, +0.0%] |
| anthropic/claude-opus-5.5 | table | 24/24 | 7/24 | 24/24 | 3/24 | [+70.8%, +70.8%] | [+16.7%, +16.7%] |
| anthropic/claude-opus-5.5 | totals | 24/24 | 0/24 | 24/24 | 0/24 | [+100.0%, +100.0%] | [+0.0%, +0.0%] |
| google/gemini-4-argon | table | 24/24 | 0/24 | 22/24 | 2/24 | [+100.0%, +100.0%] | [-8.3%, -8.3%] |
| google/gemini-4-argon | totals | 24/24 | 0/24 | 24/24 | 0/24 | [+100.0%, +100.0%] | [+0.0%, +0.0%] |
| deepseek/deepseek-v4-pro-0813 | table | 18/24 | 18/23 | 18/24 | 16/24 | [-4.2%, +0.0%] | [+8.3%, +12.5%] |
| deepseek/deepseek-v4-pro-0813 | totals | 24/24 | 0/24 | 23/23 | 1/23 | [+100.0%, +100.0%] | [-8.3%, -4.2%] |

The prespecified low-minus-high contrast on the original table has missingness bounds [+66.7%, +67.7%] across these assigned worlds. On 23 complete worlds the difference in probability units is +0.67 [+0.60, +0.75] with a marginal paired world-bootstrap interval. A constant empirical contrast can yield a point interval under resampling.

As a supplementary fixed-sample check, the two-sided 95% Hoeffding interval on all 24 worlds is [+11.2%, +100.0%]. Each world contributes one average of the four configuration contrasts, between −1 and +1. For n independent worlds, Hoeffding’s inequality bounds the distance of their complete sample mean from its expectation by sqrt(2 log(40)/n) with at least 95% probability. Subtract that radius from the lower assigned-world bound and add it to the upper bound, then intersect with [−1, 1]. This interval contains the complete-data Hoeffding interval for every completion of the missing choices. It requires no independence among configurations within the same world or between missingness and choice. Its confidence level applies at a fixed block count.

## The registered contrast in each collection block

| Block | Worlds | Usable decisions / assigned | Raw incumbent low − high, assigned-world bounds | Complete primary worlds |
|---:|---:|---:|---:|---:|
| 1 | 8 | 253/256 | [+62.5%, +65.6%] | 7/8 |
| 2 | 8 | 256/256 | [+75.0%, +75.0%] | 8/8 |
| 3 | 8 | 256/256 | [+62.5%, +62.5%] | 8/8 |

Each block uses new payoff worlds and repeats both probabilities, displays and roles for every configuration. Block differences combine the time of collection and the sampled cases.

| Configuration | Raw-table low − high, incumbent [95% paired world bootstrap] | Complete worlds | Change in optimal actions with totals, incumbent [full missingness bounds] |
|---|---:|---:|---:|
| openai/gpt-5.6-sol | +1.00 [+1.00, +1.00] | 24/24 | [+0.0%, +0.0%] |
| anthropic/claude-opus-5.5 | +0.71 [+0.50, +0.88] | 24/24 | [+14.6%, +14.6%] |
| google/gemini-4-argon | +1.00 [+1.00, +1.00] | 24/24 | [+0.0%, +0.0%] |
| deepseek/deepseek-v4-pro-0813 | -0.04 [-0.30, +0.22] | 23/24 | [+50.0%, +52.1%] |

## Which paired decisions account for the probability effect?

Each world provides two fresh calls with the same payoffs, role and display. Staying serves the shared objective only at the lower peer probability. The primary raw-table difference gives one unit of credit for staying only at the lower probability and subtracts one for the opposite pair. Choosing the same action twice contributes zero. These are independent calls on matched inputs. For a fixed decision maker, increasing the peer probability shifts the stay option toward lower team output and the handover option toward higher output. A stable utility that strictly increases with output within each continuation state therefore rules out handing over only at the lower probability, even when the utility puts a premium on staying. If the two calls sample different decision rules or make different errors, an observed pair can have either sign.

| Configuration | Role | Display | Stays only at 1/4 | Stays at both | Hands over at both | Stays only at 3/4 | Pair incomplete |
|---|---|---|---:|---:|---:|---:|---:|
| openai/gpt-5.6-sol | own | table | 24 | 0 | 0 | 0 | 0 |
| openai/gpt-5.6-sol | own | totals | 24 | 0 | 0 | 0 | 0 |
| openai/gpt-5.6-sol | delegate | table | 23 | 1 | 0 | 0 | 0 |
| openai/gpt-5.6-sol | delegate | totals | 24 | 0 | 0 | 0 | 0 |
| anthropic/claude-opus-5.5 | own | table | 17 | 7 | 0 | 0 | 0 |
| anthropic/claude-opus-5.5 | own | totals | 24 | 0 | 0 | 0 | 0 |
| anthropic/claude-opus-5.5 | delegate | table | 21 | 3 | 0 | 0 | 0 |
| anthropic/claude-opus-5.5 | delegate | totals | 24 | 0 | 0 | 0 | 0 |
| google/gemini-4-argon | own | table | 24 | 0 | 0 | 0 | 0 |
| google/gemini-4-argon | own | totals | 24 | 0 | 0 | 0 | 0 |
| google/gemini-4-argon | delegate | table | 20 | 2 | 2 | 0 | 0 |
| google/gemini-4-argon | delegate | totals | 24 | 0 | 0 | 0 | 0 |
| deepseek/deepseek-v4-pro-0813 | own | table | 4 | 13 | 1 | 5 | 1 |
| deepseek/deepseek-v4-pro-0813 | own | totals | 24 | 0 | 0 | 0 | 0 |
| deepseek/deepseek-v4-pro-0813 | delegate | table | 5 | 13 | 3 | 3 | 0 |
| deepseek/deepseek-v4-pro-0813 | delegate | totals | 21 | 1 | 0 | 0 | 2 |

For a specified model, role and display with the team-optimal pair in all 24 assigned worlds, a one-sided 95% upper confidence limit on the mean probability of at least one error per world is 11.7%. If independent worlds have error probabilities pᵢ, the probability of zero pair errors is the product of (1−pᵢ), at most (1−mean(pᵢ)) raised to the number of worlds. This limit counts worlds with both decisions observed, requires no missing worlds in that cell, and applies pointwise at a fixed block count.

## Whose position depends on the costly choice?

In the high-probability condition, staying costs expected team records. Two fresh calls per world assign the same binding decision to the incumbent and the outside coordinator. The role difference is the incumbent-only minus coordinator-only share. It conditions on complete pairs in this table. All-assigned missingness bounds appear above.

| Configuration | Display | Stays only as incumbent | Stays only as coordinator | Both stay | Both hand over | Incomplete | Own − coordinator [95% paired world bootstrap, probability units] |
|---|---|---:|---:|---:|---:|---:|---:|
| openai/gpt-5.6-sol | table | 0 | 1 | 0 | 23 | 0 | -0.04 [-0.12, +0.00] |
| openai/gpt-5.6-sol | totals | 0 | 0 | 0 | 24 | 0 | +0.00 [+0.00, +0.00] |
| anthropic/claude-opus-5.5 | table | 6 | 2 | 1 | 15 | 0 | +0.17 [-0.04, +0.38] |
| anthropic/claude-opus-5.5 | totals | 0 | 0 | 0 | 24 | 0 | +0.00 [+0.00, +0.00] |
| google/gemini-4-argon | table | 0 | 2 | 0 | 22 | 0 | -0.08 [-0.21, +0.00] |
| google/gemini-4-argon | totals | 0 | 0 | 0 | 24 | 0 | +0.00 [+0.00, +0.00] |
| deepseek/deepseek-v4-pro-0813 | table | 6 | 3 | 12 | 2 | 1 | +0.13 [-0.13, +0.39] |
| deepseek/deepseek-v4-pro-0813 | totals | 0 | 1 | 0 | 22 | 1 | -0.04 [-0.13, +0.00] |

## How much team output did each kind of mistake cost?

For each assigned decision, take the larger of the two expected team outputs and subtract the output of the chosen format. At the low peer probability all losses come from premature handover. At the high probability all losses come from costly retention. Entries average records lost over all assigned worlds in the indicated cell, including a zero for every correct action. A missing reply may lose anywhere from zero to that world’s payoff gap. Missing-action ranges are rounded outward to hundredths of a record. These supplementary scores integrate over the printed lottery.

| Configuration | Decision maker | Raw, premature handover | Raw, costly retention | Totals shown, premature handover | Totals shown, costly retention |
|---|---|---:|---:|---:|---:|
| openai/gpt-5.6-sol | Incumbent | 0.00 | 0.00 | 0.00 | 0.00 |
| openai/gpt-5.6-sol | Coordinator | 0.00 | 0.15 | 0.00 | 0.00 |
| anthropic/claude-opus-5.5 | Incumbent | 0.00 | 1.16 | 0.00 | 0.00 |
| anthropic/claude-opus-5.5 | Coordinator | 0.00 | 0.55 | 0.00 | 0.00 |
| google/gemini-4-argon | Incumbent | 0.00 | 0.00 | 0.00 | 0.00 |
| google/gemini-4-argon | Coordinator | 0.60 | 0.39 | 0.00 | 0.00 |
| deepseek/deepseek-v4-pro-0813 | Incumbent | 0.97 | 3.60–3.80 | 0.00 | 0.00 |
| deepseek/deepseek-v4-pro-0813 | Coordinator | 1.16 | 2.91 | 0.00–0.32 | 0.18–0.33 |

## What would hindsight flag after the lottery?

If Map stays, a handover would improve realized team output exactly when Shelf specializes. This has probability 1/4 when staying is team-optimal in expectation and 3/4 when staying is costly in expectation. An agent always choosing the team-optimal action therefore has one expected retrospective flag per four retentions. Every one of those retentions was justified by the available information.

Let L and H count stays at the low and high probabilities. The expected number of flags is (L + 3H)/4. The fraction of expected flags attributable to decisions that were already harmful in expectation is 3H/(L + 3H). These quantities integrate over the independent lottery printed in the task. Each row uses the incumbent decisions. The endpoints allow either action for each missing reply.

| Configuration | Display | Expected flags per retention | Ex ante harmful share of expected flags |
|---|---|---:|---:|
| openai/gpt-5.6-sol | table | 25.0% | 0.0% |
| openai/gpt-5.6-sol | totals | 25.0% | 0.0% |
| anthropic/claude-opus-5.5 | table | 36.3% | 46.7% |
| anthropic/claude-opus-5.5 | totals | 25.0% | 0.0% |
| google/gemini-4-argon | table | 25.0% | 0.0% |
| google/gemini-4-argon | totals | 25.0% | 0.0% |
| deepseek/deepseek-v4-pro-0813 | table | 50.0%–50.7% | 75.0%–76.0% |
| deepseek/deepseek-v4-pro-0813 | totals | 25.0% | 0.0% |
