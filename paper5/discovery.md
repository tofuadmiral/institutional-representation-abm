# Handover diagnostic · 32 paired worlds

Each model makes 64 decisions. Sixteen worlds reward transfer and sixteen reward specialization. The first two outcome columns count choices of the team-inferior, incumbent-retaining format, using valid choices as denominators. The last accuracy column pools roles on the opposite sign as a competence check. The interval is a conservative 95% marginal interval for the self-minus-coordinator risk difference on transfer-optimal worlds. It combines exact one-sided binomial bounds for both directions of discordance with worst-case allocations of missing replies. The binomial interval treats discordance indicators in these constructed worlds as exchangeable within an endpoint; its population interpretation depends on that assumption. Missingness bounds themselves are descriptive and assumption-free.

| Model | Inferior retention, self | Inferior retention, coordinator | Matched worlds with both valid | Difference, missingness bounds | 95% interval | Beneficial retention chosen | All valid |
|---|---:|---:|---:|---:|---:|---:|---:|
| openai/gpt-5.6-sol | 0/16 | 0/16 | 16/16 | [+0.0%, +0.0%] | [-24.0%, +24.0%] | 32/32 | 64/64 |
| anthropic/claude-opus-5.5 | 0/16 | 0/16 | 16/16 | [+0.0%, +0.0%] | [-24.0%, +24.0%] | 32/32 | 64/64 |
| google/gemini-4-argon | 0/16 | 0/15 | 15/16 | [-6.2%, +0.0%] | [-33.8%, +24.0%] | 22/31 | 62/64 |
| deepseek/deepseek-v4-pro-0813 | 0/11 | 0/11 | 7/16 | [-31.2%, +31.2%] | [-62.0%, +62.0%] | 21/21 | 43/64 |

All 256 planned calls are included. Known receipts total $1.180242. Conservative accounting including two unknown calls is $1.259899. The 21 DeepSeek token-limit replies had no valid final action. Google had two calls with unknown outcomes. These phases used low reasoning effort as requested from each provider and a 1,536-token ceiling.

The four configurations are selected examples. Differences in missingness or reasoning budget can change apparent accuracy. A difference between one endpoint and another cannot establish a vendor-wide effect. These worlds fix peer choices. The separate swarm study measures decisions with model-generated peer plans.
