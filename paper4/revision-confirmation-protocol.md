# Does changing the model change what the same team does with a public tally?

## Locked before collection

Use 32 fresh worlds (44000–44031), paired consecutively into 16 independent blocks. Use the four-depot capacity shock, a common 20-location survey, 200 teams, 50 simultaneous movers and the mixed first-shift roster from the intention experiment. Every eligible team makes a fresh provisional announcement knowing it will see its own or a partner shift's board before choosing once more. Each pair exchanges tallies in both directions. Keep all worlds and decisions, including identical boards and teams that stay.

For every team, get a final choice from both DeepSeek V4.1 Flash (1017) and Gemini 2.5 Flash-Lite under each board. Supply identical conversation messages, including the exact provisional reply, origin, bonuses and survey, to both models. Use the same wording and decoding settings as the preceding experiment. Models receive neither the identity of the announcer nor the board's source. When the original roster calls for Claude Haiku 4.5 or GPT-4.1 mini, also collect that model's decision to complete the mixed peer group. Use the original-model decision once when it already exists. The only differences in model requests for a given case and board are model-specific routing, price ceilings and reasoning settings carried forward from the preceding study.

## Two predeclared comparisons

1. **Decision.** For each actor and model, record whether its final choice differs from the team's announcement. Estimate (own-board minus partner-board revision rate for DeepSeek) minus (the same difference for Gemini). The directional prediction is positive, based on the earlier exploratory finding.
2. **Payoff.** For each actor and board, keep the other 49 movers at their final choices from the mixed roster, and the 150 ineligible teams in place. Insert the focal team's choice and calculate its private payoff. Separately insert its announcement and calculate the payoff for keeping it. Subtract the latter from the former. Staying with the announcement contributes zero. Estimate the same model-by-board difference in mean payoff advantage across all actors. There is no directional payoff prediction. Report mean gains, counts beating, tying and losing to the announcement, and gains on switches within each board and model.

Weight each world equally and average the two worlds within a block. Use two-sided paired t inference across the 16 blocks, 95% marginal intervals and Holm correction for the two primary contrasts. The two board arms in a world share announcements. Models share teams and within-arm peer decisions. Choices and reused calls do not count as independent replications.

## Collective consequences specified before collection

Within each board, enact three profiles: the mixed roster's choices, the DeepSeek final choice for every mover, and the Gemini final choice for every mover. The original 50 announcements and published tally stay fixed across all three. Compute total excess occupancy above capacity and mean payoff of the movers. Report the announcements-only benchmark. Report the paired model-by-board difference in excess as secondary with a marginal interval. Nobody can see a revision until after the shift closes, so these profiles can be reconstructed directly from the calls. They test changing the model that makes the final choice after a mixed population has announced. Teams have no information about a change of model composition. One shift cannot establish durable conventions or a general ranking of model families.

## Audit and stopping

Collect all 1,600 announcements and 6,400 focal revision choices plus the additional Claude and OpenAI peer choices. Interleave revision requests in a seeded shuffle. Save API request bodies, actual model and provider, replies, billed incomplete replies and missing-attempt reservations. Use the prior retry rules for missing or unusable replies, never replacing a valid choice. Set an experiment-wide ceiling of $3.25. No exclusions or extra runs based on outcomes. Verify each board and route, identical focal messages, conservation of occupancy, the one-actor payoff replacements, and the cost offline.
