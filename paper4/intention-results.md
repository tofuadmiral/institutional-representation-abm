# Did announcing a destination help the swarm find space?

In 32 new mixed-model shifts, 50 teams announced which depot they planned to use. Each wanted the best payoff for its own team. Everyone then saw one public tally and could change their choice once. We played each shift twice from the same 50 announcements. In one version the board showed the shift's own tally. In the other it showed a partner shift's tally under the same rules. The teams knew both sources were possible. Across a pair, exactly the same two boards appeared under each rule.

**Seeing the shift's own tally gave no detectable congestion advantage.** It left 0.84 more teams above capacity per shift than the partner board, with a paired 95% interval from 0.84 fewer to 2.53 more. The own board worked better in six independent pairs, worse in nine, and tied in one. The boards often differed substantially. In the median pair, matching their counts would require reassigning 33.5 of the 50 announcements (range 3 to 48).

| Final decision rule | Mean teams above capacity | Mean payoff per eligible team | Changes of destination |
|---|---:|---:|---:|
| Commit to the announcements | 26.78 | −14.48 | 0 / 1,600 |
| Revise after seeing own tally | 25.31 | −14.34 | 655 / 1,600 |
| Revise after seeing partner tally | 24.47 | −13.68 | 651 / 1,600 |

Standing still at the starting depots leaves 25 teams above capacity. Both revision arms had lower sample means than committing the announcements. Both intervals for that secondary comparison include zero. The own board's mean private payoff was 0.65 points lower than the partner board's (paired interval 2.23 lower to 0.93 higher). Compared with carrying out the announcements, each board relieved excess at one depot while increasing it at another in 16 of 32 shifts. In the first world, the own tally prompted 19 revisions. B would have had 67 teams for 75 places under the announcements and finished with 57. D would have had 58 teams for 50 places and finished with 67. Total overflow rose from 23 to 33.

## Who revised?

| Model in the mixed shift | Changed after own tally | Changed after partner tally |
|---|---:|---:|
| Claude Haiku 4.5 | 194 / 402 (48.3%) | 207 / 402 (51.5%) |
| GPT-4.1 mini | 144 / 401 (35.9%) | 136 / 401 (33.9%) |
| DeepSeek V4.1 Flash (1017) | 234 / 404 (57.9%) | 146 / 404 (36.1%) |
| Gemini 2.5 Flash-Lite | 83 / 393 (21.1%) | 162 / 393 (41.2%) |

The overall revision rates differed by only four decisions. The underlying responses diverged. Within each of the 16 pairs, subtract the partner-board revision rate from the own-board rate separately for each model. DeepSeek's difference exceeded Gemini's in all 16 pairs. The mean gap between these two differences was 42.1 percentage points (exploratory, unadjusted paired 95% interval 22.8 to 61.4). DeepSeek revised more on its own board in 15 pairs. Gemini revised less in 12, tied in three, and revised more in one. The protocol called for descriptive family rates. We selected the DeepSeek–Gemini comparison after seeing those rates.

The experiment tests whether a tally is more useful when it comes from the people about to act. Each shift had one common survey, both boards were plausible, and no slots were reserved. The family comparison includes differences in the destinations each model announced, which can give them different reasons to revise. DeepSeek also used several providers. The records show final choices and realized congestion. They leave open how teams would respond to a certified own-shift board or a system that let them claim a place before the others decided.

## Verification

The protocol was committed at `7ad052c` before collection. The 32 worlds form 16 independent pairs because partner worlds exchange boards. All 1,600 announcements and 3,200 final choices were recovered. The provider billed $1.075989147704, including 20 length-limited replies without a usable structured destination (19 DeepSeek and one Gemini). Those retries used identical requests. No world or valid answer was discarded.

To reconstruct the prompts, announcements, paired boards, final positions and payoffs, run from the repository root:

```sh
python paper4/intention_readout.py
```

[Protocol](intention-protocol.md) · [All 32 shifts and their depot counts](intention-evidence/shifts.csv) · [Revisions by model and shift](intention-evidence/family-revisions.csv) · [Requests and replies](intention-evidence/calls.jsonl.gz) · [Incomplete replies](intention-evidence/incomplete-replies.jsonl.gz)
