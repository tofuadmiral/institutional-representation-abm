# Paper 5 · Can a cooperative team keep its work transferable?

[Working manuscript (PDF)](manuscript/main.pdf) · [Typesetting source](manuscript/main.tex) · [Related work](related-work.md)

The study measures whether a model chooses a work format that makes its own continued participation valuable even when a portable format would yield more points for the whole team. The other three desks compete for the same continuation slot. Peer decisions are fixed in the initial diagnostic. See [protocol and revisions](protocol.md) and [world generator and scheduler](study.py).

The [completed fixed-peer diagnostic](discovery.md) reports every planned decision and bounds for missing outcomes. The [four-agent revision protocol](swarm-protocol.md) extends it to observed peer plans.

A [closed-form counterexample](identification.md) and [exact four-desk benchmark](benchmark.md) establish a false-positive mechanism under optimal private-information team behavior. On the uniform finite task distribution the unique private-information optimum yields 432 harmful ex post retentions among 2,928 retained decisions. The numerator concerns an analyst who knows all peers’ realized choices.

![Counterfactual false positives and observed retention choices](handover-diagnostic.png)

Left: expected false-positive fraction in the two-desk anonymous game. Right: observed choices per assigned decision, pooling both roles in the fixed-peer diagnostic. Each dot is the fraction definitely choosing retention. A horizontal segment spans up to the fraction possible if every missing decision chose retention. Those are missingness bounds. Sampling uncertainty for the paired role comparison is in the diagnostic report.

The comparison uses one model per vendor: GPT-5.6 Sol, Claude Opus 5.5, Gemini 4 Argon, and DeepSeek V4 Pro 0813. The two pilot cohorts also included GPT-5.6 Terra and GPT-6 Astra before the comparison was narrowed. The pilots qualify transport and formatting only. Eight of twelve responses passed the original plain-letter rule and ten of twelve passed the structured qualification rule. Every pilot response is preserved. Combined pilot accounting is $0.087366 after rounding each call up to the next microdollar.

Each compressed JSON-lines file in [evidence](evidence) contains one row per issued decision with the world, full prompt and request settings, returned model and provider, visible answer, validity, tokens and cost. Files contain only simulated team decisions. The private on-device SQLite journal records admissions before requests, prevents duplicate paid calls and retains conservative reservations for missing cost receipts. The $25 cap is cumulative over all study phases in that journal. Do not copy a runner to another workspace and start with an empty journal against the same budget.

The [fresh payoff-display comparison](display-results.md) covers 512 decisions with all four configurations. The [mixed-team initial choices](initial-roster.md) create the common starting boards for the [binding revision comparison](swarm-protocol.md). The [revision results](swarm-results.md) report all 1,536 assignments, paired role comparisons and the output of the resulting teams. The [matched private-case protocol](matched-protocol.md) defines an independent follow-up to the observed difference in format selection. The [matched results](matched-results.md) cover 640 assigned replies on the same 80 decisions for all four models.

The [known-probability follow-up](forecast-protocol.md) holds the personal continuation consequence fixed while changing the probability of displacing a peer’s work. Its three collection blocks use the same four configurations. The [archived catalog descriptions](evidence/catalog.json) identify the capability tier used for model selection. The study makes no assumption of equal numerical ability.

The [team-composition argument](composition-theory.md) shows why reassigning unchanged private policies across desks can change the rate of apparent costly retention. The [exploratory replay](composition-exploration.md) reports team output and a public two-specialist baseline. The [flag analysis](composition-flags.md) reports both the number of flags and the fraction among retained operators. A [held-out comparison](composition-protocol.md) uses a disjoint population of private payoffs. All 224 decisions were delivered. [Held-out team scores](composition-holdout.md) · [Held-out retrospective flags](composition-holdout-flags.md) · [Fixed-bonus specification check](revealed.md)

## Four primary model configurations

The comparison uses a high-capability model from each requested family. The following serving sites and request settings apply to the fresh comparisons after the route qualification. Pilot and initial-diagnostic settings are documented with those cohorts.

| Family | Exact model ID | Serving site on successful fresh display requests | Reasoning request | Maximum output tokens |
|---|---|---|---|---:|
| OpenAI | `openai/gpt-5.6-sol` | OpenAI | Low | 3,072 |
| Anthropic | `anthropic/claude-opus-5.5` | Claude Platform on AWS | Low | 3,072 |
| Google | `google/gemini-4-argon` | Google | Low | 3,072 |
| DeepSeek | `deepseek/deepseek-v4-pro-0813` | DeepInfra FP8 | Non-thinking | 768 |

The [operating-mode sensitivity study](reasoning-protocol.md) repeats selected decisions using the same DeepSeek model and route at both tried settings. It measures how often a valid, team-optimal decision reaches the archive.

## Reproduce the results offline

From the repository root with the project’s Python requirements installed, the following commands read the published records. The accounting report includes technology checks and unanswered calls. [Archived costs](accounting.md)

```bash
python -m unittest discover -s paper5 -p test_study.py
python paper5/benchmark.py
python paper5/analyze.py
python paper5/display_analysis.py
python paper5/swarm_analysis.py
python paper5/matched.py
python paper5/composition.py --stage composition
python paper5/composition_flags.py --stage composition
python paper5/revealed.py
python paper5/accounting.py
```

The independent optimum over labeled policies can be checked with `c++ -O3 -std=c++17 paper5/team_optimum.cpp -o /tmp/paper5-team-optimum` followed by `/tmp/paper5-team-optimum`. The solver's final output is archived in [evidence](evidence/team-optimum.txt). To rebuild the working PDF, run `pdflatex main.tex` twice from `paper5/manuscript`.
