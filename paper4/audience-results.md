# Would you still choose depot A if everyone saw your numbers?

In the original Gemini experiment, teams crowded the same depot more often when everyone who could move read the same report. Here we gave one team an extra piece of information before it chose. Would it pick a different depot if it knew that all 49 other movers had seen its numbers? Would that choice earn it more points?

## One decision in the first world

Team 107 started at depot D. Its survey found just two teams at A in 20 draws. Its calculator put A first at +0.74 points if everyone else stayed. B looked dreadful at −36.42. Both estimates appeared in every version of the prompt.

When the other 49 movers all saw that same report, enough of them went to A that choosing it paid team 107 **−12.38**. B would have paid **−9.70**, its best option. When only 12 other movers saw the report, A paid **−8.32**, the team's best option in that lineup. In both versions, Claude, DeepSeek and Gemini picked A even when told exactly how many other movers had seen its numbers. The experiment scored all 208 team situations, including ones where the best depot stayed the same.

## What we held fixed

We reused the 16 original 200-team worlds with 20 observations per bulletin. In each world, 13 of the 50 eligible teams received the same bulletin under both assignments. We included all 13. For each of those teams, each model made four fresh choices in separate calls. Two calls repeated the identical prompt without an audience count. A third said all 49 other movers received its bulletin. A fourth said 12 others received it and the remaining 37 read other bulletins. Each team saw the same bonuses, depot capacities and payoff estimates in all four calls. The models answered with a depot letter at temperature 0.6. DeepSeek ran with thinking disabled.

We replaced one choice at a time. Each choice was scored with the 49 other movers taking their recorded Gemini actions for that assignment and the 150 waiting teams staying put. The two blind choices measured how often an unchanged prompt produced different answers. We compared their average payoff with the payoff from the corresponding informed choice. We estimated uncertainty across 16 paired worlds. The 13 teams within each world share a crowd.

## Results

Every row covers the same 208 situations. The first two choice columns count how often the model gave different answers. Excess switching subtracts the blind-repeat rate from the rate with different audience counts. The last column gives the average change in the team’s payoff when all 49 peers saw its bulletin. Parentheses give marginal 95% paired intervals across worlds.

| Model | Two control scores (each /24) | Different on blind repeat (/208) | Different with 49 vs. 12 (/208) | Excess switching, percentage points | Shared disclosure payoff, points |
|---|---:|---:|---:|---:|---:|
| Claude Haiku 4.5 | 24, 24 | 1 | 4 | +1.4 (-0.2 to +3.1) | -0.07 (-0.56 to +0.42) |
| DeepSeek V4.1 Flash (1017) | 24, 24 | 13 | 17 | +1.9 (-5.8 to +9.6) | -0.21 (-1.23 to +0.81) |
| Gemini 2.5 Flash-Lite | 24, 24 | 14 | 25 | +5.3 (-0.5 to +11.0) | +0.16 (-0.43 to +0.75) |
| GPT-4.1 nano | 17, 19 | 13 | 15 | +1.0 (-4.6 to +6.5) | -0.23 (-0.75 to +0.29) |
| GPT-4.1 mini | 24, 24 | 6 | 8 | +1.0 (-1.6 to +3.5) | -0.39 (-0.67 to -0.10) |

The qualifying threshold was 22/24 on each of two sets of decisions with one eligible mover and a known best choice. GPT-4.1 nano fell below the threshold on both. We kept its results as exploratory and added GPT-4.1 mini after seeing nano’s control scores, before inspecting focal outcomes.

## What the counts tell us

Gemini changed depots in 25 of 208 comparisons between the two audience messages. Simply asking the identical question twice produced 14 changes. The difference was 5.3 percentage points, with a 95% interval from −0.5 to +11.0. Its estimated payoff gain when all peers shared the report was +0.16 points. Across these models, we found no reliable improvement from telling one team it faced a crowd. With just 16 worlds, modest effects are still plausible.

GPT-4.1 mini earned 0.39 fewer points on average after the shared-report disclosure. Its unadjusted interval excluded zero, and its p-value rose from 0.011 to 0.106 after Holm adjustment across the ten primary tests. The smallest adjusted p-value among the original eight tests was 0.548. The direct paired comparisons between models gave no reliable ranking. A secondary result favored DeepSeek when **12** peers shared the report (+0.33 points, marginal interval +0.05 to +0.60). DeepSeek's choices also scored slightly worse on average when matched to their true audiences than when swapped between them (−0.32, interval −0.74 to +0.10). These secondary results leave open whether the model used the audience information to anticipate congestion.

How much could the count tell a mover? In 76 of 208 cases, knowing exactly where the other 199 teams ended up would give a different best depot under the two layouts. Imagine a team that knew both possible lineups in advance, considered each equally likely, and already picked the best single depot for those odds. Telling that team which lineup would occur would be worth another 0.27 points on average. A real team saw neither lineup. The much larger losses from picking an overcrowded depot include uncertainty about where other teams actually went.

For Paper 4, the stronger finding is still the original one. Changing who received the same report raised overflow from 5.81% to 12.16% in the Gemini worlds. Privately telling one mover about that rule rarely changed its choice beyond ordinary repeat variation. A public announcement to all 50 movers could change the crowd itself. That question remains open, as does congestion in populations made entirely of Claude, OpenAI or DeepSeek agents.

The provider recorded 4,400 replies and $0.665240232 in charges for this comparison. DeepSeek returned rate-limit responses during collection. The journal resumed the outstanding requests and retained completed answers. Each archived decision has a distinct provider response ID.

[Full estimates and adjusted tests](audience-evidence/estimates.csv) · [Paired differences between models](audience-evidence/model-differences.csv) · [One row per team and model](audience-evidence/focal.csv) · [Payoff opportunity by team](audience-evidence/opportunity.csv) · [Controls and costs](audience-evidence/controls.csv) · [Requests, replies and world summaries](audience-evidence/).

![Difference in switching and change in shared-report payoff for each model, with 95% paired intervals across the 16 worlds.](audience-evidence/audience-effects.png)

To replay just this comparison from the repository root, run the following with the project dependencies installed. The program checks the original prompts and provider replies and rebuilds the scores offline.

```sh
python paper4/audience_readout.py paper4/audience-evidence /tmp/paper4-audience-replay
python paper4/audience_figure.py /tmp/paper4-audience-replay /tmp/paper4-audience-replay
```
