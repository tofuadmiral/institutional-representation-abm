# Who moves when 25 seats change depots?

## Design locked before live decisions

Run eight fresh, paired worlds (seeds 42000 through 42007). Each has 200 teams, initially 50 each at A, B, C and D. Before round one, capacity changes from 50 each to 25, 75, 50 and 50. Keep these capacities for eight rounds. The starting excess is 25 teams. If everyone stays, the eight-round cumulative excess is 200 team-rounds.

Randomize four shifts of 50 once per world. Each shift moves once in rounds 1–4 and once in rounds 5–8. At each turn a team chooses A, B, C or D in its own model call, with no access to other replies or model identities. Use the four previously qualified routes (Claude Haiku 4.5, GPT-4.1 mini, DeepSeek V4.1 Flash 1017, and Gemini 2.5 Flash-Lite) separately and in an equal mix with 50 teams per model, balanced to 12 or 13 per shift. Keep the same private bonuses, shifts, survey index draws and starting positions across all arms. In each round four reports each sample 20 current team locations with replacement. In one layout each shift gets its own common report; in the other each shift has 12 or 13 readers of each bulletin. Every bulletin has 50 assigned readers. Teams see the ordinary payoff calculator and their own report. As paths diverge, the same sampled team IDs can occupy different depots.

Teams maximize their own bonus minus ten times the squared final occupancy/capacity ratio. Nobody is told to coordinate. In the feedback arm, a returning mover sees the destination it chose on its previous turn and the payoff that choice actually earned at the end of that round. In the control, it receives only its current information, including its present location. Rounds 1–4 are shared exactly because nobody has a previous move yet. At round 5 fork identical populations into two separate trajectories. Every team receives one opportunity to use its own past payoff. All eight worlds together require 48,000 distinct model replies for 64,000 simulated decision slots. No independent evidence is attributed to reused choices.

## Primary comparisons

Count teams above capacity after each simultaneous move, then sum across eight rounds. Report team-rounds and mean percent of the 200-team population above capacity. For each world compute three paired contrasts in team-rounds.

1. With feedback, compare the mixed swarm to the equal-weight average of the four single-model swarms, averaged over the two readership layouts. Negative values favor the mix.
2. Subtract that same mixed-minus-single comparison without feedback from the comparison with feedback. Negative values indicate that adding personal payoff history benefits the mixed population more than the single-model populations.
3. With feedback, compare shared to spread readership, equally weighting the five populations. Positive values indicate greater congestion with shared readership.

Use paired two-sided t intervals across the eight world-level differences and Holm adjustment for the three primary tests. Show all worlds, population means, both feedback conditions, per-round excess and the families' move/stay and A-to-B flows. A mixed population outperforming the average pure population does not by itself establish that it beats the best single population. Family comparisons are descriptive for these model versions. First-cycle behavior can reflect immediate model differences and evolving queues, before any team has received personal feedback. An eight-round experiment measures short-run adjustment; stable roles or long-run learning require longer observation.

## Collection and audit

Use the prior structured one-letter response at temperature 0.6, 64-token limit, DeepSeek non-thinking. Verify the four routes and their price ceilings before dispatch. Cap this extension at $12 overall. Do not exclude a seed or replace a model based on the outcome. Retain incomplete paths if a funding or provider limit prevents completion, and report their status separately. Archive all request bodies and responses, regenerate each round offline, and verify the budget, paired prefixes, assignment balances and final occupancy.

### DeepSeek routing during collection

The first 82 DeepSeek decisions used the prior single-provider routing setting. Following repeated HTTP 429 responses, the runner was paused with zero unsettled requests. Subsequent DeepSeek decisions permit OpenRouter's standard throughput-sorted provider fallback under the same model identifier, supported-parameter requirement, non-thinking setting, and price limit. The change followed transport diagnostics before inspecting comparative outcomes. Preserve the [initial call IDs](swarm-evidence/initial-deepseek-ids.txt), provider names and all completed answers. A provider can influence behavior even within a model version.

### Missing transport replies

If a connection times out or the service returns a transient failure without an observable decision, retain the exact request and its entire maximum possible charge. Request a replacement on the identical input at most twice, within the original cap. Record each missing reply separately from valid responses and explicit rate-limit rejections. A recorded model answer is final. The first application of this rule follows an outstanding OpenAI request in the second world, before the comparative analysis.
