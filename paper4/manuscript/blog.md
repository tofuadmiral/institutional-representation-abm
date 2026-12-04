# Everybody had the same bright idea

*Shared information and congestion in language-model swarms*

If my maps app finds me a shortcut, I’d like to know how many other drivers it just told. The road could be empty when the app checks. By the time I get there, I could be in line behind everyone who took its advice.

I built a game to try this with AI agents. I put 200 teams at four depots, A through D. A language model plays each team and tries to earn it points. Each team has favorite destinations, but the more crowded a depot gets relative to its size, the fewer points a team earns there.

Fifty teams at a time choose whether to stay or move. They all choose at once. To help them decide, I sample 20 team locations and report how many turned up at each depot. I can give all 50 teams the same survey, or split them among four different surveys. Either way, each team gets exactly 20 observations.

Take Claude’s first turn at depot C. There were 50 teams at depot B. Its survey found zero. Claude picked B.

I gave Claude that choice twice. Same team, same survey, same 200 starting positions. Both times it went to B. On one trip it earned 0.40 points more than it would have earned by staying home. On the other, it would have been 3.61 points better off at C.

On the losing trip, all 49 other teams taking a turn had read Claude’s survey too.

## How 41 teams picked the same depot

The game starts with four depots, each holding 50 teams in 50 places. I take 25 places away from A and add them to B. A dispatcher could move 25 teams from A to B and call it a day. Unfortunately, I hadn’t hired a dispatcher.

Claude even had a calculator. It estimated what each depot would pay if everybody else stayed put. That was a safe bet for the 150 teams waiting their turn. Any of the 49 choosing alongside Claude could go to B.

Here’s where Claude’s two trips diverged. When all 50 movers read its survey, **41 picked B**, including some who were already there. B finished with 79 teams for 75 places. When I split the movers among four surveys, Claude still got the one that missed B. This time 29 picked B, and it finished with eight places to spare.

![The circled team chooses B in both grids. Of the 50 teams taking a turn, 41 choose B with one shared survey and 29 choose B when the shift reads four surveys.](first-shift.png)

You might recognize this from your commute. Reinhard Selten and his colleagues gave people two roads to choose from in a lab. Travel times depended on how many people chose each road, and traffic kept shifting between them. My teams had a similar problem. The survey could tell Claude where other teams had been. It couldn’t tell Claude where they were about to go. [The human route-choice experiment](https://doi.org/10.1016/j.geb.2006.03.012)

I ran eight simulated worlds with Claude, GPT, DeepSeek and Gemini, playing in single-model groups and in an equal mix. With no moves at all, 25 teams would have been over capacity. When returning teams could see their last payoff, the swarms averaged **28.8 teams over capacity** per round with a common survey and **18.0** when the movers read four surveys. A stayed about ten teams over capacity either way. Almost the whole gap came from queues forming at the other three depots. A simple rule that always picked the highest payoff on the calculator produced the same pattern. [Replay Claude’s two trips](swarm.html)

## What if everyone says where they’re going?

I gave the next 50 teams a bulletin board. First, everyone announced a depot. Then each team saw a tally of the announcements and got one chance to change its mind.

There’s a wrinkle here that I like. In Matthew Salganik, Peter Dodds and Duncan Watts’s online music markets, listeners could see how often other people had downloaded a song. A download had already happened. On my board, a team could announce B, see how many others had said B, and quietly go to C. So could everyone else. [The music market experiment](https://doi.org/10.1126/science.1121066)

I paired up shifts. In one version, each shift saw its own tally. In the other, it saw its partner’s. Both tallies counted 50 real plans. The teams knew either source was possible. Nobody told them which one they’d received.

At first it looked like a wash. Across 32 shifts, teams changed 655 of 1,600 plans with their own tally and 651 with the borrowed one. Claude changed 194 of its 402 plans with its own tally and 207 with the borrowed one. GPT changed 144 of 401 and 136, respectively. DeepSeek and Gemini looked different, but they had been playing different teams. Maybe one had simply inherited more plans worth changing.

## Give both models the same plan

I ran 32 fresh shifts. This time **both DeepSeek and Gemini got every one of the 1,600 plans**. For any given team they saw the same survey, the same payoffs and even the same words announcing its choice. Each model got to make the final call.

With the borrowed tally, DeepSeek changed 597 plans and Gemini changed 594. With the shift’s own tally, **DeepSeek changed 837 and Gemini changed 307**. One switched more often. The other was more likely to stick with the plan it inherited.

![With another shift’s tally, DeepSeek revised 37.3% of the plans and Gemini 37.1%. With their own shift’s tally, DeepSeek revised 52.3% and Gemini 19.2%.](revision-map.png)

Did all that switching help? I priced each choice against keeping the original plan, holding the other 49 movers at the choices recorded for the mixed group. With the shift’s own tally, 540 of DeepSeek’s 837 changes cost the team points. So did 203 of Gemini’s 307. I couldn’t tell from these runs which model gained more from seeing the shift’s own plans.

## Back at depot B

Take the first of those fresh shifts. B had 75 places. If everyone kept their word, 73 teams would end up there. I gave both models the shift’s own tally and tried each one in charge of all 50 final decisions. With DeepSeek, B ended up with **49 teams** and C had 13 more than it could fit. With Gemini, B ended up with **74 teams** and C filled exactly.

![Final occupancy in the first fresh shift. DeepSeek leaves 26 places empty at B. Gemini leaves one.](depot-queues.png)

That shift makes for a good replay. Across all 32, the picture was more complicated. Switching from the borrowed tally to the shift’s own reduced average overflow from 31.0 teams to 28.3 with DeepSeek. With Gemini it rose from 23.5 to 26.6. If you watch the replay, start with the announced plans and keep an eye on the two empty places at B. By the time everybody’s had a chance to reconsider, there can be quite a bit more room. [Watch the two swarms move](swarm-promo.gif) · [Try all 32 shifts](depot-queues.html)

[Read the paper](main.pdf) · [Swarm records](../swarm-results.md) · [Public tally experiment](../revision-confirmation-results.md)
