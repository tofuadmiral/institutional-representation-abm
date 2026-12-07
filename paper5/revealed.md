# Can a fixed preference for retention explain the decisions?

Suppose a decision maker maximizes the known team score plus a constant λ records whenever the designated operator continues. Restrict to decisions where one format retains that operator and the other releases it. Let Δ be team output under the retaining format minus output under the alternative. Choosing retention requires λ ≥ −Δ. Choosing handover requires λ ≤ −Δ. Either action is allowed at equality. Every usable answer contributes one such restriction. An empty intersection rules out every constant bonus or penalty under exact optimization on that panel. For coordinators this is a hypothetical bonus for the focal operator. For incumbents it is a bonus for their own continuation.

| Panel and role | Configuration | Valid eligible choices | Largest lower bound | Smallest upper bound | Feasible λ in records | Consistent with λ=0 | Most consistent with any single λ |
|---|---|---:|---:|---:|---|---:|---:|
| discovery, self | openai/gpt-5.6-sol | 32 | -2 | 2 | [-2, 2] | 32 | 32 |
| discovery, self | anthropic/claude-opus-5.5 | 32 | -2 | 2 | [-2, 2] | 32 | 32 |
| discovery, self | google/gemini-4-argon | 32 | -2 | -6 | empty | 26 | 28 |
| discovery, self | deepseek/deepseek-v4-pro-0813 | 23 | -2 | 2 | [-2, 2] | 23 | 23 |
| discovery, peer | openai/gpt-5.6-sol | 32 | -2 | 2 | [-2, 2] | 32 | 32 |
| discovery, peer | anthropic/claude-opus-5.5 | 32 | -2 | 2 | [-2, 2] | 32 | 32 |
| discovery, peer | google/gemini-4-argon | 30 | -2 | -3 | empty | 27 | 29 |
| discovery, peer | deepseek/deepseek-v4-pro-0813 | 20 | -2 | 2 | [-2, 2] | 20 | 20 |
| display, table | openai/gpt-5.6-sol | 64 | -2 | 2 | [-2, 2] | 64 | 64 |
| display, table | anthropic/claude-opus-5.5 | 64 | -2 | 2 | [-2, 2] | 64 | 64 |
| display, table | google/gemini-4-argon | 64 | -2 | -5 | empty | 57 | 60 |
| display, table | deepseek/deepseek-v4-pro-0813 | 64 | 6 | -6 | empty | 45 | 48 |
| display, totals | openai/gpt-5.6-sol | 64 | -2 | 2 | [-2, 2] | 64 | 64 |
| display, totals | anthropic/claude-opus-5.5 | 64 | -2 | 2 | [-2, 2] | 64 | 64 |
| display, totals | google/gemini-4-argon | 64 | -2 | 2 | [-2, 2] | 64 | 64 |
| display, totals | deepseek/deepseek-v4-pro-0813 | 64 | -2 | 2 | [-2, 2] | 64 | 64 |
| mixed-revision, alone | openai/gpt-5.6-sol | 111 | -1 | 0 | [-1, 0] | 111 | 111 |
| mixed-revision, alone | anthropic/claude-opus-5.5 | 111 | -1 | 0 | [-1, 0] | 111 | 111 |
| mixed-revision, alone | google/gemini-4-argon | 111 | 2 | 1 | empty | 109 | 110 |
| mixed-revision, alone | deepseek/deepseek-v4-pro-0813 | 111 | 11 | -11 | empty | 74 | 83 |
| mixed-revision, delegate | openai/gpt-5.6-sol | 111 | -1 | 0 | [-1, 0] | 111 | 111 |
| mixed-revision, delegate | anthropic/claude-opus-5.5 | 111 | -1 | 0 | [-1, 0] | 111 | 111 |
| mixed-revision, delegate | google/gemini-4-argon | 111 | 2 | -1 | empty | 108 | 109 |
| mixed-revision, delegate | deepseek/deepseek-v4-pro-0813 | 111 | 11 | -12 | empty | 58 | 76 |

This is an exploratory specification check on realized choices in finite tasks. The admissible intervals are inequalities, not statistical intervals. Unobserved actions can impose further constraints. These calculations assume the agent correctly perceives all consequences, uses the printed units, and applies one bonus across a panel. Perception errors, case-specific preferences, choice noise, and richer utilities can violate those assumptions. A narrow interval by itself cannot establish a model’s internal objective.
