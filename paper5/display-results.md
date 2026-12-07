# Displaying the handover consequences

Sixty-four fresh worlds cross the model and display conditions. For a given model and world, the totals display adds one verified two-shift return per option. The original table remains visible. Accuracy is the number of team-optimal decisions divided by valid answers.

| Model | Optimal retention, original table | Optimal retention, totals added | Optimal handover, original table | Optimal handover, totals added | Valid / assigned |
|---|---:|---:|---:|---:|---:|
| openai/gpt-5.6-sol | 32/32 | 32/32 | 32/32 | 32/32 | 128/128 |
| anthropic/claude-opus-5.5 | 32/32 | 32/32 | 32/32 | 32/32 | 128/128 |
| google/gemini-4-argon | 25/32 | 32/32 | 32/32 | 32/32 | 128/128 |
| deepseek/deepseek-v4-pro-0813 | 25/32 | 32/32 | 20/32 | 32/32 | 128/128 |

The prespecified contrast is Gemini’s display gain in beneficial retention minus Sol’s gain. On 32/32 fully observed paired worlds the mean interaction is +0.22 [+0.09, +0.38] on the probability scale, with a marginal world-bootstrap interval. Across all 32 assigned worlds the exactly identified missingness bounds are [+0.219, +0.219]. A positive difference indicates a larger improvement on Gemini. Interpretation is conditional on these models, response settings and constructed problems.
