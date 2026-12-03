# Great news, everyone. Depot B looks empty.

*Fuad Ali*

There were 50 teams at depot B. The survey found zero.

That can happen when you sample 20 locations in a world with 200 teams. It happened in the first mixed swarm I ran. Team 110, played by Claude, was sitting at depot C. Its bulletin counted six teams at A, none at B, ten at C and four at D. Claude picked B.

I have two copies of that decision. Same team, same bulletin, same four numbers, same answer. In one run, going to B cost Claude 3.61 points compared with staying put. In the other, it earned an extra 0.40. What did I change? Who else got the bulletin.

## Who got to move

I started with four depots, each holding 50 teams in 50 places. Then I took 25 places away from A and added them to B. On paper this is an easy dispatch job. Get 25 teams from A to B and you’re done. Unfortunately, I hadn’t hired a dispatcher.

Every team had its own preferences and wanted the best score for itself. A crowded depot paid fewer points. Fifty teams at a time could move or stay. Each got one survey and a little calculator showing what it might earn at each depot if everyone else stayed put.

I generated four surveys either way. In one version, all 50 teams taking a turn read the same one. In the other, 12 or 13 of them read each survey. I kept the teams, the number of places and the size of each survey the same.

Look at the B column below. On the left, **41 of the 50** teams with a decision chose B, including teams already there. On the right, **29 of 50** did. Claude is the circled dot in the same box both times.

![Two grids show the 50 decisions in the first mixed shift. Rows are starting depots and columns are destinations. Team 110 moves from C to B in both.](first-shift.png)

All 50 movers on the left had seen that zero. B finished with 79 teams for 75 places. Claude earned −9.20. Had it stayed at C while the others did exactly what they did, it would have earned −5.58. On the right, B finished with 67 teams. Going there paid −6.08 and staying at C would have paid −6.48. You can follow team 110 through both runs, or click one of its neighbors and see what happened to them. [Explore the 200-team swarm](swarm.html)

## Where the queue went

I'd have guessed that the swarms with longer queues did a worse job getting people out of A. I checked. Across the eight worlds and five populations, A averaged about **ten teams over capacity either way**. Almost the entire difference was at the other three depots. The teams had relieved much of the original jam and made another one elsewhere. In the first mixed world, eight rounds in, B had 23 empty places while C had 26 teams too many under the shared bulletin.

Standing still makes a decent scoreboard. It leaves 25 extra teams at A every round. With one bulletin for the whole shift, the swarms averaged **28.8** excess teams per round. With four bulletins spread among the movers, they averaged **18.0**. All-Claude, all-GPT, all-DeepSeek, all-Gemini and the equal mix each landed on the same sides of 25, on average, when returning teams got to see their last payoff. Mixing the models gave no clear advantage.

I went back to the opening round, where everyone still started in exactly the same place. In 368 paired decisions, a team saw identical messages and made the same switch in both runs. In **63** of those, the switch paid off only when the movers read different bulletins. **Six** went the other way. I can score that using the recorded choices. I don’t need to guess what Claude thought the other teams were thinking.

How much intelligence does it take to produce the traffic jam? I replaced every model with a rule that picked whatever depot had the highest number on its calculator. Same eight worlds. That got me **31.1** extra teams per round with a shared bulletin and **18.3** with four. Plenty of traffic, very little mystery.

What I’d change about testing agents is the company we give them. If I’d tested team 110 alone, even with the *true* starting counts, I’d have marked its move to B as a good decision. It was. Then I let 49 other teams act on the same tip.

[Read the paper](main.pdf) · [Study records and offline replay](../swarm-results.md)
