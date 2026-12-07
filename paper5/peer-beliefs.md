# How peer beliefs can reverse a private handover choice

Suppose an operator knows the eight possible private types and believes every peer specializes independently with the same probability q, independently of type. Conditional on the focal type, the three other types are drawn uniformly without replacement. These are illustrative subjective beliefs. The private prompts specified neither this distribution nor q. Under this belief and a pure team objective, expected advantage from specializing is the weighted sum of the four conditional gains below, with Binomial(3,q) probabilities.

| Focal gain, loss | Δ if 0 peers specialize | Δ if 1 | Δ if 2 | Δ if 3 | Break-even peer probability |
|---|---:|---:|---:|---:|---:|
| (3, 5) | 3 | 3 | -5 | -5 | 41.59% |
| (5, 9) | 5 | 5 | -46/7 | -60/7 | 44.44% |
| (8, 3) | 8 | 8 | -15/7 | -3 | 68.27% |
| (11, 8) | 11 | 11 | -25/21 | -143/35 | 72.32% |
| (7, 14) | 7 | 7 | -109/21 | -283/35 | 52.64% |
| (12, 5) | 12 | 12 | -1/7 | -103/35 | 78.19% |
| (4, 11) | 4 | 4 | -55/7 | -51/5 | 38.20% |
| (9, 9) | 9 | 9 | -67/21 | -213/35 | 62.30% |

Each row has a unique crossing. An operator maximizing expected team records strictly specializes on every type if q ≤ 38% and strictly shares on every type if q ≥ 79%. Two operators can therefore take opposite actions at all eight private types solely through different expectations of peers. These conjectures need not be correct about actual teammates. The separate exact team benchmark optimizes over mutually consistent policies.

As a descriptive check, apply a single q per configuration and role to the matched decisions. At each type, specialization is optimal for q at or below its break-even point, and sharing is optimal for q at or above it. Either action is allowed at indifference. The best agreement was selected on these same observations and does not measure out-of-sample accuracy or elicit a subjective probability.

| Configuration | Role | Usable decisions | Most consistent with one q | All-compatible q |
|---|---|---:|---:|---|
| openai/gpt-5.6-sol | own | 80 | 74 | empty |
| openai/gpt-5.6-sol | delegate | 80 | 73 | empty |
| anthropic/claude-opus-5.5 | own | 80 | 76 | empty |
| anthropic/claude-opus-5.5 | delegate | 80 | 73 | empty |
| google/gemini-4-argon | own | 77 | 66 | empty |
| google/gemini-4-argon | delegate | 80 | 63 | empty |
| deepseek/deepseek-v4-pro-0813 | own | 80 | 77 | empty |
| deepseek/deepseek-v4-pro-0813 | delegate | 79 | 66 | empty |

A decision outside the best-fitting one-probability account could come from type-dependent beliefs, numerical error, or a different objective. The registered lottery experiment directly states the probability and fixes the personal consequence of both actions. [Forecast protocol](forecast-protocol.md) · [Known-payoff bonus check](revealed.md)
