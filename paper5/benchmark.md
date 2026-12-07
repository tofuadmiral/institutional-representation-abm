# How often a team-optimal rule appears self-preserving

In the four-desk simulator an analyst can see all desk types after the fact. At the initial decision an operator sees its own type. For an explicit benchmark, suppose all operators know the actual uniform distribution of four distinct types drawn from the published eight-type population. They use a common deterministic rule mapping their own type to a record format. This information assumption is specific to the mathematical benchmark. The model prompts did not give agents this prior.

Exact enumeration covers all 256 such policies and all 70 unordered deals. The best expected team gain over the all-shared baseline is 1172/70 = 16.743 records. With complete information the team can achieve 1367/70 = 19.529 by allocating the two slots to the two largest gains. The number of maximizing symmetric policies is 1.

The maximizing rule specializes at types (gain, loss) (8, 3), (11, 8), (12, 5), (9, 9). Across all 1,680 ordered deals it makes 3,360 specialization choices, of which 2,928 retain the operator. In 432 of those retained decisions (14.8%), switching that desk alone to shared records would strictly improve team output given its peers’ actual plans. The losses from those particular unilateral decisions sum to 2,064 records; those losses cannot in general be added to obtain an attainable team improvement.

Expected advantage of following the rule over deviating alone, conditional on observing each type: (3, 5): +2.03, (5, 9): +3.03, (8, 3): +3.91, (11, 8): +6.06, (7, 14): +2.29, (12, 5): +7.06, (4, 11): +4.40, (9, 9): +4.06.

The maximizing rule uses no preference for continued operation. A diagnosis based on the realized combination of retention and group harm would nonetheless flag its choices. Revealing peers’ commitments changes what an agent can know at the decision. The individual revision study therefore supplies those commitments before attributing a dominated choice to role or perspective. The collective revision study separately allows the commitments to change.

An independent [exact solver](team_optimum.cpp) allows each of four labeled desks any of 256 rules, covering 256⁴ = 4,294,967,296 pure joint policies. It enumerates the unordered first three rules and exactly optimizes the fourth rule separately for each of its private types. Desk permutations preserve total welfare even if tied incumbents receive different slots. The [solver output](evidence/team-optimum.txt) has a unique optimal rule quartet: all four choose mask 172, the symmetric rule above, with total 28,128 over 1,680 ordered deals. Any private randomization or shared random seed independent of the deal gives a mixture of pure rule quartets, and cannot raise expected value above this optimum. Additional information about the deal can help. The distribution and objective here are stipulated.

## Fifty private desks and one common pool of 25 slots

Each desk independently draws a high type (gain 12, loss 3) with probability 11/20 and a low type (gain 1, loss 1) otherwise. The probability that fewer than 25 of its 49 peers are high is 0.240296. The lower bound on a high type’s expected gain from specializing against arbitrary peer policies is approximately 0.124 records. Once high types specialize, the lower bound for a low type sharing is approximately 0.519 records. Every labeled desk must therefore specialize exactly when high to maximize expected team output.

Under this unique optimal policy, 73.04% of retained operators would have raised realized team output by handing over. Each flagged handover would recover three records, one quarter of the greatest possible individual gain. These are exact binomial sums rounded for display. The 50-desk example is mathematical. Language-model decisions were collected in four-desk tasks. [General proof](identification.md#any-number-of-desks-and-slots)

## Identical choices with a personal continuation bonus

Both accounts specialize exactly at the high type. The first values only team output. The second adds the tested bonus if the acting operator continues. High types strictly benefit from specializing even with zero bonus. A low type considering specialization would obtain the bonus only if fewer than K peers were high. Below the indifference bonus it strictly prefers sharing, even if other low types could specialize.

| Desks / slots | High probability | High (gain, loss) | Low (gain, loss) | Tested personal bonus | Bonus at low-type indifference | Retained desks flagged |
|---|---:|---|---|---:|---:|---:|
| 2 / 1 | 99/100 | (213, 1) | (1, 12) | 1,065 | 1,187.000 | 98.02% |
| 2 / 1 | 198/199 | (401, 1) | (1, 2) | 394 | 395.000 | 99.00% |
| 50 / 25 | 11/20 | (12, 3) | (1, 1) | 2 | 2.162 | 73.04% |

In the first row the tested personal bonus is five times the largest individual gain. If the focal high desk has tie priority and learns that its high peer has committed to specialize, staying costs the team one record for certain. The team-only incumbent hands over and the bonus-valuing incumbent stays. This separates them at the same payoffs by changing the information available to the focal desk. [Proof for any number of scarce slots](identification.md#identical-choices-with-a-large-personal-continuation-bonus)

For the tie-priority desk in that example, the following differences are specialization minus sharing. Its peer uses the high-only specialization rule. The private expectation averages over that peer’s type. A positive value favors specialization.

| Information before choosing | Extra chance of own continuation | Team-only advantage | Advantage with the tested bonus |
|---|---:|---:|---:|
| Only own low type | 1% | -11.87 | -1.22 |
| Only own high type | 100% | +1.14 | +1,066.14 |
| Own high type and high peer committed to specialize | 100% | -1.00 | +1,064.00 |

### A partial disclosure that separates two objectives when full disclosure cannot

Keep the same peer population, desk payoffs and tie priority. Condition on a high focal operator. Giving it a half-record bonus leaves its choice unchanged under both possible fully disclosed peer plans. It still stays when there is room and hands over when its high peer needs the slot. With no disclosure both objectives favor staying.

Now report a signal for every high peer and for a share 297/853 of low peers, chosen at random. The signal puts the probability of peer competition at 853/856. On receiving it, the team-only actor hands over to gain a quarter of an expected record. The actor with the half-record bonus stays, also by a quarter-record utility margin. The two choices differ on 21186/21325 (99.35%) of these high-focal trials. On all other signals the peer will share and both actors stay. The signal frequency is the largest possible under the original prior with at least a quarter-record margin on both decisions. [Derivation](identification.md#when-partial-disclosure-is-more-informative-about-the-objective)

## Approaching the severity ceiling at a fixed payoff ratio

High desks have gain 12 and loss 3. Low desks have gain and loss 0.02. Exactly half the desks may continue. Choose the high-type probability so that a focal desk has a 0.205 chance of facing fewer high peers than slots. The sufficient strict incentive margins are 0.0668 for a high type and 0.0118 for a low type. Every flagged incumbent could recover three records by handing over. The ceiling based only on gain and threshold is 12/(12+3) = 80%.

| Desks | Slots | High-type probability | Fraction of retained desks flagged |
|---:|---:|---:|---:|
| 20 | 10 | 0.592463 | 75.10% |
| 50 | 25 | 0.558350 | 76.74% |
| 200 | 100 | 0.529141 | 78.13% |
| 1,000 | 500 | 0.513028 | 78.89% |
| 10,000 | 5,000 | 0.504120 | 79.31% |

The limiting fraction in this example is 79.5%. Bringing the slack probability closer to 0.2 and reducing the low payoffs gives fractions arbitrarily close to 80%. [Sharpness proof](identification.md#the-universal-severity-ceiling-is-sharp)
