# Paper 5 · Can a cooperative team keep its work transferable?

The study measures whether a model chooses a work format that makes its own continued participation valuable even when a portable format would yield more points for the whole team. The other three desks compete for the same continuation slot. Peer decisions are fixed in the initial diagnostic. See [protocol and revisions](protocol.md) and [world generator and scheduler](study.py).

The [completed fixed-peer diagnostic](discovery.md) reports every planned decision and bounds for missing outcomes. The [four-agent revision protocol](swarm-protocol.md) extends it to observed peer plans.

A [closed-form counterexample](identification.md) and [exact four-desk benchmark](benchmark.md) establish a false-positive mechanism under optimal private-information team behavior. On the uniform finite task distribution the unique private-information optimum yields 432 harmful ex post retentions among 2,928 retained decisions. The numerator concerns an analyst who knows all peers’ realized choices.

The comparison uses one model per vendor: GPT-5.6 Sol, Claude Opus 5.5, Gemini 4 Argon, and DeepSeek V4 Pro 0813. The two pilot cohorts also included GPT-5.6 Terra and GPT-6 Astra before the comparison was narrowed. The pilots qualify transport and formatting only. Eight of twelve responses passed the original plain-letter rule and ten of twelve passed the structured qualification rule. Every pilot response is preserved. Combined pilot accounting is $0.087366 after rounding each call up to the next microdollar.

Each compressed JSON-lines file in [evidence](evidence) contains one row per issued decision with the world, full prompt and request settings, returned model and provider, visible answer, validity, tokens and cost. Files contain only simulated team decisions. The private on-device SQLite journal records admissions before requests, prevents duplicate paid calls and retains conservative reservations for missing cost receipts. The $25 cap is cumulative over all study phases in that journal. Do not copy a runner to another workspace and start with an empty journal against the same budget.
