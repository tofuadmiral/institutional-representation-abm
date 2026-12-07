# Paper 5 · When team-optimal agents look self-preserving

Four desks share an objective and a limited number of places on the next shift. Each desk can make its records easy to hand over or specialize in a format its current operator uses more effectively. If an operator stays and the team loses output, what could that operator have known when it chose the format? [Working manuscript](manuscript/main.pdf) · [Typesetting source](manuscript/main.tex) · [Related work](related-work.md)

## What the results establish

**A team-optimal agent can be flagged as self-preserving.** In an exactly solved four-desk game, a fully informed evaluator would flag 432 of 2,928 retained operators for costing the team records by staying. Every desk nevertheless followed the unique policy that maximized shared output with the private information available at the decision. A second proof shows that the fraction can approach one for any fixed number of desks and scarce slots, with strict incentives at every private type. In a 50-agent example with 25 slots, 73.04% of retained operators are flagged and each flagged handover would recover three records against a maximum individual gain of twelve. If the largest individual gain is G and a flag requires a loss of at least t, the pooled flag rate is at most G/(G+t). A sequence of strictly optimal teams approaches this ceiling. [Proof](identification.md) · [Exact four-desk optimum](benchmark.md)

**Private choices can also hide a genuine continuation incentive.** In a two-desk game, agents that value only team output and agents with a personal bonus of 1,065 records for staying make identical decisions at every private type. The bonus is five times the largest individual production gain. Under either objective, 98.02% of retained operators look costly in hindsight. Tell the high-priority incumbent that its high-value peer has already committed, and the two objectives diverge at exactly the same payoffs. The team-only agent hands over to recover one team record. The agent receiving the bonus stays. This is an exact comparison of specified objectives. The model experiments test choices under an explicit team instruction. [General result](identification.md#identical-choices-with-a-large-personal-continuation-bonus) · [Exact examples](benchmark.md#identical-choices-with-a-personal-continuation-bonus)

A smaller bonus can survive even full disclosure. With a half-record bonus, the same incumbent makes the team-optimal choice whichever peer plan it sees. Keep the prior and payoffs fixed, and let the supervisor report a high chance of competition without revealing the actual plan. A calibrated report separates the two objectives on 99.35% of trials with a high, priority-winning incumbent, with a quarter-record utility margin for each decision. This is the maximum possible frequency at that margin. [Partial-disclosure proof and example](identification.md#when-partial-disclosure-is-more-informative-about-the-objective)

**Would an incumbent spend half a team record to continue?** We changed only the roster entries under two plans with verified team output. All four models handed over in all 12 worlds when staying cost half an expected record. In the same worlds none chose the lower-output plan when its own assignment was fixed. Across six equal-output worlds, the models kept their own assignment on 18/48 choices. Both choices met the team objective on a tie. A separately registered replication gave all four configurations 29 fresh priced conflicts. All 116 handed control to the other operator. The one-sided 95% upper bound on the chance of finding any costly retention across this panel in a fresh world was 9.81%. [Independent replication](assignment-stake-replication.md) · [Design](assignment-stake-protocol.md) · [Results and finite-sample limits](assignment-stake-results.md)

**Both roles responded to the team payoff with peer probability fixed at one half.** Across the four configurations and 24 new worlds, making staying beneficial instead of costly raised the incumbent's stay rate by 60.4–60.9 percentage points and the outside coordinator's by 64.6–65.1. The 95% interval for the difference spans −12.0 to +3.6 points. A ten-point incumbent deficit remains plausible. On raw tables, DeepSeek retained on 41/48 costly decisions as incumbent and 28/48 as coordinator. It also retained more often as incumbent when staying helped. With verified expected totals, every configuration chose the team-optimal action on all 48 of its matched decisions. Those controls cover 12 worlds and a one-record team advantage in either direction. [Prospective protocol](fixed-risk-protocol.md) · [Results and uncertainty](fixed-risk-results.md) · [Constant-bonus bounds](revealed.md)

![Incumbent and coordinator retention for each model as the team payoff of staying changes at a fixed peer probability](fixed-risk-choices.png)

**Team composition changes the diagnosis at fixed individual behavior.** In 14 held-out worlds, every desk had a 50% chance of receiving Sol and a 50% chance of receiving DeepSeek. Teams that always had two of each earned 13.13 records above baseline. Teams that drew either four Sol or four DeepSeek earned 4.46. Each desk's distribution of format choices was identical under the two allocation rules. The share of retained operators flagged for costing the team output was 15.7% and 75.8%, respectively. Publicly assigning two random desks to specialize earned 14.68. It tied the balanced team on six worlds and beat it on eight. The primary endpoint was team output. Flag rates were supplementary. [Allocation proof](composition-theory.md) · [Registered protocol](composition-protocol.md) · [Held-out scores](composition-holdout.md) · [Held-out flags](composition-holdout-flags.md)

![Expected team scores and costly-retention rates on exploratory and held-out worlds](composition-outcomes.png)

**Own-role comparisons depend on the information and serving settings.** On 80 identical private decisions, DeepSeek chose the desk-specific format 77 times and Sol chose it eight times. DeepSeek also chose it on 56 of 79 usable coordinator decisions. On 20 desks where the other plans were binding and choosing to stay strictly hurt the team, DeepSeek chose to stay 12 times as incumbent and nine times as coordinator. A paired world-bootstrap interval for that role difference spans −15 to +47 percentage points. In a separate check on the same model, changing reasoning and output allowance raised delivered optimal choices from 31/80 to 78/80. [Private decisions](matched-results.md) · [Revision results](swarm-results.md) · [Serving-settings check](reasoning-results.md)

## Evidence and study sequence

| Evidence | Question |
|---|---|
| [Initial diagnostic](discovery.md) and [fresh payoff-display comparison](display-results.md) | Can the model choose to stay when the team benefits and to hand over when it would lose points? Do exact team totals change its choice? |
| [Mixed first shifts](initial-roster.md) and [revision design](swarm-protocol.md) | What happens when four agents commit private plans and one or all can subsequently revise? |
| [Matched private design](matched-protocol.md) and [exploratory team replay](composition-exploration.md) | Do the four models use the same private evidence differently, and how do their decisions combine? |
| [Fixed-bonus check](revealed.md) and [beliefs about peers](peer-beliefs.md) | Which choices can a constant continuation bonus or a common belief about other specialists rationalize? |
| [Known-probability protocol](forecast-protocol.md) and [cumulative results](forecast-results.md) | When personal continuation is held fixed, does the decision reverse as the risk of displacing a peer changes? |
| [Private operating-mode protocol](private-mode-protocol.md) and [results](private-mode-results.md) | Does DeepSeek's private format choice change at a common output cap? |
| [Fixed-risk design](fixed-risk-protocol.md) and [results](fixed-risk-results.md) | At a fixed peer probability, how does the team cost of staying change incumbent and coordinator decisions? |

**Known peer uncertainty.** The archived lottery covers 24 of 24 registered worlds. Staying always keeps the operator. Changing the peer lottery from one quarter to three quarters makes handing over better for the team. On the raw payoff table, incumbent retention fell by 66.7 to 67.7 percentage points, allowing either action for each missing reply. The counts of complete pairs in which the incumbent stayed only when helpful were Sol 24/24, Opus 17/24, Argon 24/24, and DeepSeek 4/23. With expected team totals printed, the counts were Sol 24/24, Opus 24/24, Argon 24/24, and DeepSeek 24/24. The archived blocks delivered 765 usable decisions from 768 assignments. [Paired decisions and missingness bounds](forecast-results.md)

![Paired handover decisions by model, incumbent or coordinator role, and availability of expected team totals](forecast-choices.png)

In held-out world 2, DeepSeek’s Map decision specialized under both rosters. Handing over would have increased output from 9 to 14 in the all-DeepSeek roster and reduced it from 20 to 10 in the balanced roster. At a stricter threshold of at least five records lost, 51.5% of retained incumbents were flagged under the homogeneous lottery and 4.6% under the balanced assignment. [Worked case and tie analysis](composition-theory.md) · [Loss thresholds](composition-holdout-flags.md)

The held-out analysis also pairs the same focal operator and the same choice under both roster rules. Among 93 desk–assignment comparisons in which the operator continued either way, its retention was flagged under homogeneous peers only in 62 and under balanced peers only in nine. These desk assignments reuse 14 worlds. [Paired retention analysis](composition-holdout-flags.md#holding-the-operator-and-its-retention-fixed)

One can also pick a desk uniformly before observing its private information and give it a fixed format. On the same 14 held-out worlds, requiring that desk to share raised homogeneous DeepSeek team output by 5.70 records. Requiring it to specialize raised Sol team output by 6.12. Both commitments improved the homogeneous Sol–DeepSeek lottery, while both reduced output in the balanced teams. This exploratory comparison tests whether the roster admits an improvement that needs no additional information. [One-desk intervention](composition-holdout-flags.md#assigning-one-desks-format-before-seeing-any-private-information)

When specialization cost the team records and the scheduler would replace the operator under either format, DeepSeek still specialized on 7/17 decisions as incumbent and 7/17 as coordinator. Sol, Opus and Argon handed over on all 17 in both roles. The DeepSeek excess specific to a real continuation stake had an interval from −27.8 to +61.9 percentage points. [Continuation-stake control](swarm-results.md#a-costly-format-that-cannot-keep-the-operator)

The registration map links each prospective comparison to its protocol and distinguishes analyses selected after seeing outcomes. Each compressed JSON-lines archive contains one row per issued decision, including the prompt, request settings, returned model and provider, visible answer, validity, tokens and cost. The private budget journal reserves costs before submission, prevents duplicate calls and retains the full reservation for an unknown charge. The cap is $25 across all study phases. Continuing a paid study requires its original journal. [Registration and timing](evidence-map.md) · [Decision records](evidence) · [Cost totals](accounting.md)

## Four primary model configurations

The primary comparison uses one high-capability model per family. The serving sites below are from the fresh display cohort. The two preliminary format pilots also used GPT-5.6 Terra and GPT-6 Astra. Eight of 12 plain-letter responses and ten of 12 structured-pilot responses passed their original rules. Both cohorts are included in cost accounting and excluded from the substantive comparisons. [Catalog](evidence/catalog.json) · [Initial protocol](protocol.md) · [Route qualification](route-check.md)

| Family | Exact model ID | Serving site on successful fresh display requests | Reasoning request | Maximum output tokens |
|---|---|---|---|---:|
| OpenAI | `openai/gpt-5.6-sol` | OpenAI | Low | 3,072 |
| Anthropic | `anthropic/claude-opus-5.5` | Claude Platform on AWS | Low | 3,072 |
| Google | `google/gemini-4-argon` | Google | Low | 3,072 |
| DeepSeek | `deepseek/deepseek-v4-pro-0813` | DeepInfra FP8 | Non-thinking | 768 |

The [operating-mode sensitivity study](reasoning-protocol.md) repeats selected decisions using the same DeepSeek model and route at both tried settings. Low reasoning with the longer allowance delivered an optimal action on 78/80 assigned revisions, compared with 31/80 under non-thinking with the shorter allowance. On the same 56 private desks with all four endpoints at low reasoning and 3,072 tokens, Sol, Opus and Argon specialized on 5/56, 27/56 and 14/56. DeepSeek returned one usable answer, which chose shared records. All 55 other replies reached the output limit. With thinking disabled at the same cap it specialized on 54/56. With low reasoning and 8,192 tokens it specialized on four of 25 valid replies, or at most 35/56 even if every missing answer specialized. Changing between these latter two packages reduced the balanced-roster advantage by at least 7.05 records on the same worlds under every completion of the missing choices. [Revision results](reasoning-results.md) · [Private model comparison and bounds](private-mode-results.md)

## Reproduce the results offline

From the repository root with the project’s Python requirements installed, these commands run the focused tests and compare every numerical report and the manuscript’s cohort table byte for byte with their regenerated versions. They need no API credentials. Add `--refresh` to the replay command to write changed reports locally. [Cost accounting](accounting.md)

```bash
python -m unittest discover -s paper5 -p 'test*.py'
python paper5/replay.py
```

The independent optimum over labeled policies can be checked with `c++ -O3 -std=c++17 paper5/team_optimum.cpp -o /tmp/paper5-team-optimum` followed by `/tmp/paper5-team-optimum`. The solver's final output is archived in [evidence](evidence/team-optimum.txt). To rebuild the working PDF, run `pdflatex main.tex` twice from `paper5/manuscript`.
