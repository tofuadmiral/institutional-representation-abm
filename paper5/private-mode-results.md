# DeepSeek private choices at a common output allowance

Each setting receives the same 56 private incumbent cases. Team output reuses the original Sol choices and changes only the DeepSeek choices. Return uses the registered shared-record default. The bounds on the allocation gain allow each missing action to take either value consistently across rosters.

| DeepSeek request | Valid / 56 | Chose desk-specific / valid | Balanced Sol–DeepSeek | Homogeneous lottery | Balanced − homogeneous [95% paired world bootstrap] | Full missingness bounds on gain |
|---|---:|---:|---:|---:|---:|---:|
| none-3072 | 56/56 | 54/56 | 13.81 | 3.82 | +9.99 [+7.57, +12.29] | [+9.99, +9.99] |
| low-3072 | 1/56 | 0/1 | 1.57 | 1.57 | +0.00 [+0.00, +0.00] | [-0.77, +10.56] |
| low-8192 | 25/56 | 4/25 | 2.93 | 2.93 | +0.00 [+0.00, +0.00] | [-0.29, +2.94] |

The registered low-minus-non-thinking contrast at 3,072 tokens has full missingness bounds [-96.4%, +1.8%]. The paired estimate on 0 complete worlds is undefined in probability units. This comparison holds the requested allowance fixed. Higher hidden reasoning use can still affect whether the service delivers a final answer.

Resampling all 14 worlds gives an envelope from -100.0% to +7.1% using the lower and upper missingness bounds in each resample. This supplementary uncertainty description retains worlds with incomplete output.

| DeepSeek request | Output-limit nonanswers | Other nonanswers | Median billed completion tokens among receipts |
|---|---:|---:|---:|
| none-3072 | 0 | 0 | 10 |
| low-3072 | 55 | 0 | 3072 |
| low-8192 | 31 | 0 | 8192 |

## Four endpoints with the same requested effort and cap

All four models received low reasoning and a 3,072-token maximum on the same 56 private cases. Sol, Opus and Argon use their recorded held-out composition replies. The DeepSeek row uses the new low-3,072 requests. Provider implementations differ. The homogeneous score bounds enumerate every missing binary action in each world.

| Configuration | Valid / 56 | Desk-specific / valid | Desk-specific share, all assigned bounds | Mean homogeneous records with fallback | All-assigned bounds on records |
|---|---:|---:|---:|---:|---:|
| openai/gpt-5.6-sol | 56/56 | 5/56 | [8.9%, 8.9%] | 3.14 | [3.14, 3.14] |
| anthropic/claude-opus-5.5 | 56/56 | 27/56 | [48.2%, 48.2%] | 12.00 | [12.00, 12.00] |
| google/gemini-4-argon | 56/56 | 14/56 | [25.0%, 25.0%] | 9.43 | [9.43, 9.43] |
| deepseek/deepseek-v4-pro-0813 | 1/56 | 0/1 | [0.0%, 98.2%] | 0.00 | [-0.93, 19.07] |

## What survives every completion of the longer requests?

Comparing low reasoning at 8,192 with non-thinking at 3,072 changes both the effort and the allowance. The low-minus-non-thinking difference in desk-specific choices lies between -89.3 and -33.9 percentage points on the assigned cases. The endpoint envelope from resampling worlds is [-96.4, -21.4] percentage points.

The change in the balanced-minus-homogeneous team advantage lies between -10.27 and -7.05 records per team. The paired world-bootstrap endpoint envelope is [-12.44, -4.02] records. This supplementary package contrast uses the same 14 worlds, the same Sol replies, and one consistent action for each missing DeepSeek choice in every roster where it appears.
