# Two models took over the same 1,600 plans

Under the partner shift's tally, DeepSeek and Gemini revised almost exactly as often, 597 and 594 times. Under the shift's own tally, DeepSeek changed 837 plans and Gemini changed 307. These were the same 1,600 teams, each with the same starting depot, bonuses, survey and announced destination in both models' hands.

## How the test worked

We paired 32 fresh worlds into 16 independent blocks. In each world a mixed shift of 50 teams announced where they would go. Every team then got a single chance to revise after seeing either its own shift's announcement counts or the partner shift's counts. Teams knew either board was possible. They were never told which one they had. Under each board, both models answered the same team's exact conversation, including its previous provisional answer. We also obtained the mixed roster's actual final choices to supply the 49 peer decisions when pricing a focal move.

## Did revising pay?

| Model and board | Revised out of 1,600 | Beat / tied / lost to keeping plan | Mean gain across all teams | Mean gain among revisions |
|---|---:|---:|---:|---:|
| DeepSeek, own | 837 (52.3%) | 297 / 763 / 540 | −3.05 | −5.84 |
| DeepSeek, partner | 597 (37.3%) | 173 / 1,003 / 424 | −2.64 | −7.08 |
| Gemini, own | 307 (19.2%) | 104 / 1,293 / 203 | −0.57 | −2.96 |
| Gemini, partner | 594 (37.1%) | 329 / 1,006 / 265 | +0.81 | +2.17 |

Changing from the partner board to the own board increased DeepSeek's revision rate by 15.0 percentage points and reduced Gemini's by 17.9. The prespecified difference between those changes was **32.94 percentage points** (paired 95% interval 19.54 to 46.33, Holm-adjusted p = 0.00020). It was positive in 15 of the 16 blocks. The equally prespecified difference in payoff changes was **+0.96 points** (−1.43 to +3.35, adjusted p = 0.404). This comparison asks whether changing the board altered the value of revision differently for the two models. A gain is the final choice's payoff minus the announced plan's payoff with the same 49 peers in place. The numbers in the last column condition on different sets of decisions.

![Paired maps show exactly which model revised each team's plan under each board.](manuscript/revision-map.png)

Each row is one shift. A cell represents the same team in both panels. Teams are sorted by announced destination and then team ID within a row. On the partner board, only DeepSeek revised for 457 teams and only Gemini revised for 454. On the own board those counts were 716 and 186. Similar revision totals can conceal disagreement about *which* teams should move.

## What happened to the whole queue?

We also allowed each model's decisions to take effect for all 50 movers simultaneously. Each model inherited the same mixed population's announcements. Nobody observed another team's revision or received information about who would make the final choices.

| Who made the final decisions | Own board, mean teams above capacity | Partner board, mean teams above capacity | Mean mover payoff, own / partner |
|---|---:|---:|---:|
| Carry out announcements | 23.69 | 23.69 | −10.84 / −10.84 |
| Original mixed roster | 22.06 | 22.38 | −10.98 / −10.56 |
| All DeepSeek | 28.28 | 31.00 | −14.79 / −15.11 |
| All Gemini | 26.59 | 23.47 | −13.70 / −11.44 |

Standing still leaves 25 teams above capacity. Using the shift's own tally instead of the partner's coincided with 2.72 fewer excess teams under all-DeepSeek revision and 3.13 more under all-Gemini revision. The prespecified secondary difference was −5.84 excess teams (marginal paired 95% interval −10.43 to −1.26). The individual payoff comparison holds peers fixed. This whole-shift comparison lets each of the other 49 teams change its decision too. It does not establish that either model is generally a better dispatcher.

## Verification and scope

The decisions come from DeepSeek V4.1 Flash (1017) and Gemini 2.5 Flash-Lite. DeepSeek ran across multiple providers. Claude Haiku 4.5 and GPT-4.1 mini also participated in the original mixed roster. One shift, one revision and an undisclosed board source delimit the result. Longer-run learning, certified boards and binding reservations are different institutions.

Protocol commit `10202a8` preceded collection. The archive holds 1,600 announcements, 6,400 focal revision choices and 1,606 additional mixed-roster choices. The provider billed $1.284402441554 including 12 incomplete replies retried on identical inputs. No team or world was dropped. The two primary tests use 16 independent exchange pairs, two-sided t tests, marginal 95% intervals and Holm adjustment. The whole-shift estimate is secondary.

From the repository root, run `python paper4/revision_confirmation_readout.py` to reconstruct all prompts, check model identities and charges, and recompute the tables. Run `python paper4/manuscript/revision_figure.py` for the figure.

[Protocol](revision-confirmation-protocol.md) · [Complete request and reply archive](revision-confirmation-evidence/calls.jsonl.gz) · [Per-world queue and payoff outcomes](revision-confirmation-evidence/profiles.csv) · [All 16 paired contrasts](revision-confirmation-evidence/block-contrasts.csv)
