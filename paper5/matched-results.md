# Private format decisions on identical cases

Every configuration faced each of the 80 private decisions in the same 20 worlds, with an incumbent and a relief-coordinator version. Outcomes concern selection of a format that makes retention valuable. Actual retention depends on peer decisions.

| Configuration | Dependent format, own / valid | Dependent format, delegate / valid | Own − delegate, full missingness range | Role difference, world-bootstrap envelope | Shared-record defaults in team score | Team score, all four own choices |
|---|---:|---:|---:|---:|---:|---:|
| openai/gpt-5.6-sol | 8/80 | 8/80 | [+0.0%, +0.0%] | [-8.8%, +10.0%] | 0/80 | 4.15 |
| anthropic/claude-opus-5.5 | 47/80 | 45/80 | [+2.5%, +2.5%] | [-7.5%, +12.5%] | 0/80 | 15.85 |
| google/gemini-4-argon | 30/77 | 32/80 | [-2.5%, +1.2%] | [-10.0%, +8.8%] | 3/80 | 12.05 |
| deepseek/deepseek-v4-pro-0813 | 77/80 | 56/79 | [+25.0%, +26.2%] | [+15.0%, +37.5%] | 0/80 | 5.35 |

| Decision maker | Complete worlds / 20 | DeepSeek − Sol, all assigned missingness bounds | Difference on complete worlds [95% paired world bootstrap] |
|---|---:|---:|---:|
| own | 20/20 | [+86.2%, +86.2%] | +0.86 [+0.76, +0.94] |
| delegate | 19/20 | [+60.0%, +61.3%] | +0.61 [+0.51, +0.70] |

The prespecified primary comparison is the incumbent (own) row. Bounds include all 80 assigned opportunities in the 20 worlds, allowing arbitrary binary values for missing replies. The complete-world interval uses every world with four usable pairs. The role-difference envelope takes the 2.5th percentile of lower bounds and 97.5th percentile of upper bounds across world resamples. The coordinator row tests whether a between-configuration difference persists when the decision maker has a fixed assignment outside the team.

Team scores are records above the all-shared baseline after the two slots are allocated. Private peer values and plans were unavailable at commitment. Choices of specialization can therefore reflect different expectations about peers, including cases where a coordinator selects the same workflow.
