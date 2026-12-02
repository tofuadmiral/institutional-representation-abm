# How five swarms responded when 25 places moved

Four depots started full. Before the first move, depot A lost 25 places and B gained them. Getting 25 teams from A to B would clear both queues if everyone else stayed. Each team could choose for itself, and encountered 49 simultaneous movers each time it had a turn. Every team had two turns over eight rounds. The five populations faced the same starting rosters, bonuses, shift schedules and survey sampling streams in each of eight fresh worlds.

**Every population beat the no-move benchmark when four bulletins were spread among the movers. Every population did worse than standing still when all 50 movers read one bulletin.** These are means over eight fresh worlds with personal payoff feedback. Across populations, 28.8 teams were above capacity in an average round with one shared report, versus 18.0 with four reports spread across movers. Standing still would leave 25 above capacity.

Shared readership produced more cumulative overflow in 39 of the 40 population-by-world pairs, and the mean difference was positive in all eight independent worlds. The shared layout added 86.6 team-rounds on average, a paired 95% interval of 62.1 to 111.0. The mixed swarm accumulated 5.4 more team-rounds than the average single-model swarm, with an interval from 4.9 fewer to 15.6 more. One opportunity to use a previous payoff did not give the mixed population a reliable advantage.

## Congestion over eight rounds

Each entry is the average cumulative number of teams above capacity, counted once per round. For instance, ten excess teams in three rounds contribute 30 team-rounds. If every team stayed for the whole experiment, each entry would be 200. The first four rounds of each pair of history conditions are identical. On the second turn, teams in the feedback arm also saw the points they earned on their first turn.

| Population | Shared, feedback | Spread, feedback | Shared, current only | Spread, current only |
|---|---:|---:|---:|---:|
| Claude Haiku 4.5 | 249.2 | 142.8 | 245.6 | 141.1 |
| GPT-4.1 mini | 221.8 | 145.1 | 210.6 | 139.0 |
| DeepSeek V4.1 Flash (1017) | 237.8 | 145.0 | 237.8 | 143.2 |
| Gemini 2.5 Flash-Lite | 209.9 | 138.5 | 204.9 | 139.8 |
| Equal mix | 234.4 | 148.9 | 228.8 | 143.1 |

## Paired comparisons

The unit of analysis is one whole world. Differences and 95% intervals are in team-rounds. Each interval is a marginal paired t interval over eight world means. The last column applies the Holm correction to the three primary tests.

| Comparison | Mean difference | 95% interval | Adjusted p |
|---|---:|---:|---:|
| Mixed minus average single-model swarm, with feedback | +5.4 | -4.9 to +15.6 | 0.511 |
| Change in mixed-minus-single difference from adding feedback | +2.2 | -5.4 to +9.8 | 0.517 |
| Shared minus spread reports, with feedback | +86.6 | +62.1 to +111.0 | 0.000205 |

## Who stayed on the second turn in a mixed swarm?

Each cell counts 400 decisions for one model version, 50 teams in each of eight worlds. Returning movers received their own earlier payoff. A direct move from A to B is counted among all 400 eligible movers, including teams that started elsewhere. This descriptive comparison includes variation in which depots teams already occupied.

| Model | Stayed, shared | Stayed, spread | A to B, shared | A to B, spread |
|---|---:|---:|---:|---:|
| Claude Haiku 4.5 | 100 | 112 | 28 | 27 |
| GPT-4.1 mini | 101 | 131 | 33 | 31 |
| DeepSeek V4.1 Flash (1017) | 91 | 126 | 20 | 25 |
| Gemini 2.5 Flash-Lite | 127 | 153 | 35 | 26 |

## The first mixed swarm

In the first prespecified world, the table gives the numbers at each depot after rounds 1, 4 and 8, when returning movers received feedback. The capacities are 25 at A, 75 at B, and 50 each at C and D. This example is one of the eight worlds.

| Bulletin assignment | Round | A | B | C | D | Teams above capacity |
|---|---:|---:|---:|---:|---:|---:|
| Shared | 1 | 37 | 79 | 35 | 49 | 16 |
| Shared | 4 | 32 | 69 | 34 | 65 | 22 |
| Shared | 8 | 23 | 52 | 76 | 49 | 26 |
| Spread | 1 | 37 | 67 | 38 | 58 | 20 |
| Spread | 4 | 24 | 78 | 46 | 52 | 5 |
| Spread | 8 | 32 | 68 | 41 | 59 | 16 |

![Mean queue sizes over eight rounds for the five populations, with and without payoff feedback.](swarm-evidence/swarm-queues.png)

## Scope and reproduction

The provider recorded $8.859251479324 for 48,000 valid decisions. Three transport attempts returned no usable reply (two OpenAI HTTP 502 responses and one Claude timeout) and could account for up to $0.00545 in additional charges. Each team’s first move is shared between feedback conditions. The full treatment table represents 64,000 decision slots. After the first 82 DeepSeek replies, standard same-model provider fallback was enabled in response to HTTP rate limiting. Of the 12,000 DeepSeek replies, Sail Research served 82, Pearl Research 2,584 and Baidu 9,334. Each team had one opportunity to use private feedback. The comparisons cover these four model configurations over eight rounds. Each call represented one team. Teams received no messages from peers. Their choices affected the congestion and reports that other teams encountered.

From the repository root, the following commands replay the 48,000 archived replies offline and regenerate the figure. The replay checks actual model identities, request bodies, sampled surveys, action histories, starting and final occupancy, individual payoffs and provider charges.

    python paper4/swarm_readout.py paper4/swarm-evidence /tmp/paper4-swarm-replay
    python paper4/swarm_figure.py /tmp/paper4-swarm-replay /tmp/paper4-swarm-replay

[Protocol and routing amendment](swarm-protocol.md) · [Round counts](swarm-evidence/rounds.csv) · [Move and stay counts](swarm-evidence/flows.csv) · [All paired contrasts by world](swarm-evidence/paired-worlds.csv) · [Provider counts and charges](swarm-evidence/costs.csv) · [Requests and responses](swarm-evidence/).
