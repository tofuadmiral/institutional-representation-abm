# Paper 5 · Can a cooperative team keep its work transferable?

[Working manuscript (PDF)](manuscript/main.pdf) · [Typesetting source](manuscript/main.tex) · [Related work](related-work.md)

The study measures whether a model chooses a work format that makes its own continued participation valuable even when a portable format would yield more points for the whole team. The other three desks compete for the same continuation slot. Peer decisions are fixed in the initial diagnostic. See [protocol and revisions](protocol.md) and [world generator and scheduler](study.py).

The [completed fixed-peer diagnostic](discovery.md) reports every planned decision and bounds for missing outcomes. The [four-agent revision protocol](swarm-protocol.md) extends it to observed peer plans.

A [closed-form counterexample](identification.md) and [exact four-desk benchmark](benchmark.md) establish a false-positive mechanism under optimal private-information team behavior. On the uniform finite task distribution the unique private-information optimum yields 432 harmful ex post retentions among 2,928 retained decisions. The numerator concerns an analyst who knows all peers’ realized choices.

![Counterfactual false positives and observed retention choices](handover-diagnostic.png)

Left: expected false-positive fraction in the two-desk anonymous game. Right: observed choices per assigned decision, pooling both roles in the fixed-peer diagnostic. Each dot is the fraction definitely choosing retention. A horizontal segment spans up to the fraction possible if every missing decision chose retention. Those are missingness bounds. Sampling uncertainty for the paired role comparison is in the diagnostic report.

The comparison uses one model per vendor: GPT-5.6 Sol, Claude Opus 5.5, Gemini 4 Argon, and DeepSeek V4 Pro 0813. The two pilot cohorts also included GPT-5.6 Terra and GPT-6 Astra before the comparison was narrowed. The pilots qualify transport and formatting only. Eight of twelve responses passed the original plain-letter rule and ten of twelve passed the structured qualification rule. Every pilot response is preserved. Combined pilot accounting is $0.087366 after rounding each call up to the next microdollar.

Each compressed JSON-lines file in [evidence](evidence) contains one row per issued decision with the world, full prompt and request settings, returned model and provider, visible answer, validity, tokens and cost. Files contain only simulated team decisions. The private on-device SQLite journal records admissions before requests, prevents duplicate paid calls and retains conservative reservations for missing cost receipts. The $25 cap is cumulative over all study phases in that journal. Do not copy a runner to another workspace and start with an empty journal against the same budget.

The [fresh payoff-display comparison](display-results.md) covers 512 decisions with all four configurations. The [mixed-team initial choices](initial-roster.md) create the common starting boards for the [binding revision comparison](swarm-protocol.md). The [revision results](swarm-results.md) report all 1,536 assignments, paired role comparisons and the output of the resulting teams. The [matched private-case protocol](matched-protocol.md) defines an independent follow-up to the observed difference in format selection.

The [known-probability follow-up](forecast-protocol.md) holds the personal continuation consequence fixed while changing the probability of displacing a peer’s work. Its three collection blocks use the same four configurations. The [archived catalog descriptions](evidence/catalog.json) identify the capability tier used for model selection. The study makes no assumption of equal numerical ability.
