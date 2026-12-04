# Would you head for depot B if 49 other teams got the same tip?

There were 50 teams at depot B. The survey found zero.

I gave that survey to Claude, playing a team at depot C. It picked B. I ran the decision twice with the same survey, the same payoffs and the same 200 starting positions. Claude picked B both times. In one run it earned 0.40 points more than it would have earned by staying put. In the other it would have been 3.61 points better off at C.

Who else got the survey? In the run where the move cost Claude points, all 49 other teams taking a turn had read it too.

## How 41 teams picked the same depot

The game starts with four depots, each holding 50 teams in 50 places. I take 25 places away from A and add them to B. A dispatcher could move 25 teams from A to B and call it a day. Unfortunately, I hadn’t hired a dispatcher.

Instead, each team picks for itself. A language model makes one choice on its behalf. Each team has its own preferences, and a crowded depot costs it points. Fifty teams at a time can move. The other 150 have to wait.

People have faced the same choice with roads. Reinhard Selten and his colleagues gave laboratory commuters two routes to choose from, over and over. The more people who picked a road, the longer the trip took. Traffic on the two roads kept fluctuating. In my version I could give Claude the very same tip twice and change which of its fellow commuters also heard it. [The human route-choice experiment](https://doi.org/10.1016/j.geb.2006.03.012)

I drew four surveys of 20 team locations each. In one version of the game, everyone taking a turn read the same survey. In the other, 12 or 13 movers read each survey. Either way, Claude got 20 observations and a calculator that estimated its payoff if everyone else stayed put.

![Two grids show the 50 first-shift choices. The B column contains 41 teams on the left and 29 on the right. The ring marks Claude choosing B from C in both.](first-shift.png)

Look down the B column. On the left, 41 of the 50 movers picked B, including teams that were already there. B finished with 79 teams for 75 places. On the right, 29 picked B. It had eight places to spare. The circled dot is Claude in both panels. [Follow team 110 through the game](swarm.html)

I tried this with teams played by Claude, GPT, DeepSeek and Gemini, both in single-model populations and in an equal mix. If everybody had stayed home, 25 teams would have been over capacity. Across eight worlds, the swarms averaged **28.8 teams over capacity** per round with one survey for the movers and **18.0** with four, when returning teams could see their last payoff.

I thought the difference might be that too few teams left A. I counted. A averaged about ten teams over capacity either way. Almost the whole gap came from queues at B, C and D. Even a rule that always picked the highest number on the calculator reproduced the traffic jam.

## Everyone gets to announce a plan

A reasonable fix for Claude would be to find out how many other teams were headed to B. So I gave the shift a bulletin board. All 50 teams announced a depot. Then they saw a tally and got one chance to change their minds.

Matthew Salganik, Peter Dodds and Duncan Watts gave listeners the same 48 unfamiliar songs in separate online music markets. When people could see how often a song had been downloaded, bigger hits emerged, and which song would become a hit got harder to predict. At least a download counter tells you somebody already took the song. My team at C needed to know whether the people who *said* B would still go there. [The music market experiment](https://doi.org/10.1126/science.1121066)

To test that, I paired each shift with another playing the same game. Both boards contained 50 real plans. One tally came from the teams about to move, the other from their partners. Everyone knew the board could come from either shift.

In the first 32 shifts, teams changed 655 of 1,600 plans on their own board and 651 on the borrowed board. Their own tally gave them no clear advantage in the size of the queue. But DeepSeek and Gemini had reacted differently. Since they were playing different teams, I couldn’t tell whether that came from the models or the plans they started with.

I ran 32 fresh shifts. This time I handed each of the 1,600 plans to **both** DeepSeek and Gemini. Same team, same survey, same bonuses, down to the exact message announcing its choice. On the borrowed board, DeepSeek changed 597 plans and Gemini changed 594. Give them their own shift’s tally and DeepSeek changed **837**. Gemini changed **307**.

![Each row shows one shift of 50 teams. Orange marks a plan only DeepSeek changed, blue one only Gemini changed. Each team occupies the same spot in both panels.](revision-map.png)

Even those nearly identical totals on the borrowed board hide something. Only 140 teams had their plan changed by both models.

## Where did everybody end up?

Take the first fresh shift. B had 75 places. If everyone had kept their announced plan, 73 teams would have ended up there. I showed everyone the shift’s own tally. When DeepSeek made all 50 final decisions, B finished with **49 teams**. Meanwhile 63 teams had picked or stayed at C, which had room for 50. When Gemini made those decisions, B finished with 74 and C with exactly 50.

![All 200 teams in the first fresh shift under each model. DeepSeek leaves 26 empty places at B and 13 teams too many at C. Gemini leaves one empty place at B and fills C.](depot-queues.png)

Across all 32 shifts, swapping the borrowed tally for the shift’s own reduced average overflow from 31.0 teams to 28.3 when DeepSeek made every final choice. With Gemini, the same swap increased it from 23.5 to 26.6. For the team making the switch, I can also ask whether following its original plan would have paid more.

I put each team back at its announced depot, keeping the other 49 movers at their final choices from the mixed roster. On the shift’s own board, 540 of DeepSeek’s 837 changes cost the team points. So did 203 of Gemini’s 307. The difference in how the board affected the models’ average payoff gains was too uncertain to call.

[Watch the two swarms move](swarm-promo.gif). The depot replay opens on that first shift. Switch from the final choices back to the original plans and watch depot B. You can do the same for all 32 shifts. [Explore the depots](depot-queues.html)

[Read the paper](main.pdf) · [Swarm records](../swarm-results.md) · [Public tally experiment](../revision-confirmation-results.md)
