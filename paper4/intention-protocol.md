# Can teams use a public tally to divide up the open places?

## Design fixed before calling models

Use the original four-depot opening, capacity (25, 75, 50, 50), bonuses, movement rules, shared 20-location survey, and balanced mixed-model shift from swarm_game.world. Use 32 fresh world seeds 43000 through 43031, paired consecutively into 16 independent blocks. Each has 200 teams, with 50 teams eligible. Use Claude Haiku 4.5, GPT-4.1 mini, DeepSeek V4.1 Flash 1017, and Gemini 2.5 Flash-Lite in the previously specified mixed roster. The two worlds in a block have the same rules and independent bonuses, rosters, and surveys.

All 50 movers independently announce a provisional destination knowing that everyone will see a board of 50 announcements before submitting one simultaneous, binding decision. Each is told the board may be theirs or a different shift's under the same rules. Branch the same 50 announcements twice. In the live branch publish their own tally to everyone. In the comparison branch publish the partner world's tally to everyone. Use both directions of exchange. Both boards appear exactly once per branch in each block. Preserve the original prompt, the team's own announcement as prior assistant reply, and the same revision wording. Do not reveal which board was used. No team observes another revision. The 150 inactive teams stay put. Enacting the original announcements is a third, offline benchmark. The experiment lasts one shift. The board gives destinations only, without a table of origin counts or a coordinator assigning individual slots.

## Measures

Primary endpoint is final teams above capacity, summed across depots. Compute partner minus own within each world, then average the two world differences within each independent block. Positive means the own board relieved congestion. Report mean and paired two-sided 95% t interval across 16 blocks, also the numbers favoring each board and tying. One primary contrast. Descriptively report overflow and payoff for the committed original announcements and both boards. For each arm calculate mean realized payoff of the 50 movers, number revising, and the number of shifts where some depot's excess above capacity fell while another's rose, relative to committing the announcements. Report all 32 world outcomes. Model-specific revision rates are descriptive. No outcome-based exclusion, no replacement of worlds or models, no inference from teams as independent replicates. Shared boards, a fixed model mix and a single revision limit generalization. Chance near-identical tallies stay in the comparison.

## Collection

4,800 fresh calls across the three stages. Journal exact requests, answers, identities and provider charges. Reuse the existing swarm journal and model settings, including DeepSeek's same-model provider fallback. Use a hard combined ceiling of $2.50. Interleave arms at dispatch and settle every first-stage response before building revisions. Archive the protocol before collection. The offline scorer must independently reconstruct request bodies, both board tallies, and ending occupancies from the saved replies.

### Collection note before revisions

One DeepSeek provider returned HTTP 200 with a length stop but no depot answer on 17 announcement calls. Retain and account for each paid empty reply, then retry the identical request up to three times, applying this rule to every family and arm. An observed depot decision is final. The response schema, token limit, and routing are unchanged. This decision followed a completeness check before opening either revision branch or examining comparative outcomes.

During revision collection, one Gemini length stop contained truncated prose without a structured depot choice. Apply the same missing-action procedure to truncated, non-JSON length stops, retaining all raw replies and charges. No completed choice was replaced. This refinement followed validation of the single rejected reply, before analyzing outcomes.
