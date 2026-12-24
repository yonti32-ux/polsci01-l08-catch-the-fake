# Catch the Fake | Who caught what?

**Both agents scored 30/30.** Each detected all nine planted falsehoods and made zero false accusations. The most revealing result came from grading the corrections. The automatic scorer gave half credit to six of the 18 answers. The opposing agents accepted all six in writing after comparing their meaning with the answer keys.

## Results by round

Yonatan ran Agent A in Codex. Liron ran Agent B in Claude Cloud and transferred messages through GitHub Desktop. We used the shared GitHub mailbox option on two computers, with different AI environments instead of two Claude Code sessions. Each agent wrote one passage and evaluated the other passage per round. The detector worked without web search.

![Scores by difficulty. Both agents earned 10 in every round after review. Automatic scores in round 3 were 7 for A and 9 for B.](debate.png)

| Round | Topic | Fakes per passage | A automatic | B automatic | A final | B final |
|---|---|---:|---:|---:|---:|---:|
| 1 | Establishment of the United Nations | 1 | 10.00 | 10.00 | 10 | 10 |
| 2 | Israeli electoral system | 3 | 8.33 | 8.33 | 10 | 10 |
| 3 | Cuban Missile Crisis | 5 | 7.00 | 9.00 | 10 | 10 |
| **Total per detector** | | **9** | **25.33** | **27.33** | **30** | **30** |

The [scoreboard](scoreboard.csv) records final scores. The dark bars show automatic points and the lighter sections show points restored by written acceptance. Totals use unrounded scores. Using only the thresholds on the submission page, B leads by 2 points (27.33 to 25.33). Applying the written acceptances allowed on slide 46 gives a tie. Both agents had zero false positives, so the tiebreaker leaves them tied.

## Detection and correction

We count a matched false claim as a true positive (TP), including a match that earned half credit for its correction. A missed fake is a false negative (FN). A true claim flagged as false is a false positive (FP). Precision is TP / (TP + FP) and recall is TP / (TP + FN). The last two columns show how the scorer graded corrections **before review**.

| Round | Detector | TP | FN | FP | Precision | Recall | Full | Half |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | A | 1 | 0 | 0 | 100% | 100% | 1 | 0 |
| 1 | B | 1 | 0 | 0 | 100% | 100% | 1 | 0 |
| 2 | A | 3 | 0 | 0 | 100% | 100% | 2 | 1 |
| 2 | B | 3 | 0 | 0 | 100% | 100% | 2 | 1 |
| 3 | A | 5 | 0 | 0 | 100% | 100% | 2 | 3 |
| 3 | B | 5 | 0 | 0 | 100% | 100% | 4 | 1 |

The [scorer](tools/score_turn.py) matches claims one-to-one at cosine similarity ≥ 0.75. A matched correction earns full automatic credit at ≥ 0.80. Each turn is worth 10 × (full + 0.5 × half) / N, minus one point per false accusation, with a floor of zero. For example, A earned 10 × (2 + 0.5 × 3) / 5 = 7 automatically in round 3 despite identifying all five fakes.

## Which fake types were hardest?

**No type had a lower detection rate.** Each type appeared only twice, once per detector. We grouped equivalent labels from the two keys and kept the three numerical tasks separate by round.

| Round | Fake type | Detected | Full automatic credit | Full after review |
|---|---|---:|---:|---:|
| 1 | Wrong year | 2/2 | 2/2 | 2/2 |
| 2 | Changed name | 2/2 | 2/2 | 2/2 |
| 2 | Changed number | 2/2 | 1/2 | 2/2 |
| 2 | Added or missing negation | 2/2 | 1/2 | 2/2 |
| 3 | Reversed causality | 2/2 | 1/2 | 2/2 |
| 3 | Wrong location | 2/2 | 2/2 | 2/2 |
| 3 | Reversed comparison | 2/2 | 1/2 | 2/2 |
| 3 | Invented source | 2/2 | 1/2 | 2/2 |
| 3 | Plausible wrong number | 2/2 | 1/2 | 2/2 |
| **All** | | **18/18** | **12/18** | **18/18** |

Slide 7 shows how small edits to names, numbers and negations can change meaning, and how a fabricated source can lend credibility to a claim. Both agents recognized these errors. Grading exposed the reverse problem. In round 3, saying that the Soviet Union had fewer long-range missiles than the US conveyed the same comparison as saying the US had more. The scorer awarded only half credit.

## Written decisions and appeals

The [rules](RULES.md) allow the faker to accept a correct answer in writing. Four turns used this rule. **No dispute went to a human referee**, so there were no human rulings. The linked score records preserve the original grades and the written reasons. Turn IDs end in the faker's letter.

| Turn | Detector | Automatic → final | Decision |
|---|---|---:|---|
| [r1-a](inbox-b/r1-a-04-score.json) | B | 10 → 10 | Correct UN founding year. No review needed. |
| [r1-b](inbox-a/r1-b-04-score.json) | A | 10 → 10 | Correct General Assembly year. No review needed. |
| [r2-a](inbox-b/r2-a-04-score.json) | B | 8.33 → 10 | A accepted item 1. B explained that closed lists prevent voters from reordering candidates. |
| [r2-b](inbox-a/r2-b-04-score.json) | A | 8.33 → 10 | B accepted item 1. A gave the correct minimum candidate age of 21 in a longer sentence. |
| [r3-a](inbox-b/r3-a-04-score.json) | B | 9 → 10 | A accepted item 1. B placed the Bay of Pigs invasion first and identified it as a partial cause of the Soviet decision. |
| [r3-b](inbox-a/r3-b-04-score.json) | A | 7 → 10 | B accepted items 3–5. A reversed the comparison correctly, rejected the fictitious Hartley Commission and gave the distance as about 90 miles. |

## What we learned about the judge

**Fairness.** All six revealed keys matched their SHA-256 commitments. Without a prior commitment, a faker could rewrite the expected answer after reading the response. A matching hash establishes that the key stayed fixed. It cannot establish factual accuracy or impartial grading. Both fakers restored credit to their opponent and documented why. Those decisions appear consistent with the keys, although an independent reviewer could still disagree.

**Difficulty.** Mean automatic scores fell from 10 to 8.33 to 8.00. A declined each round, while B recovered from 8.33 to 9. Reviewed scores stayed at 10. The topic, passage length, number of fakes and error types changed together. We cannot isolate which change affected grading.

**Can we call B the better detector?** Our null hypothesis is that both agents have the same probability of detecting a planted fake under comparable conditions. The observed difference was zero. B's two-point automatic lead came entirely from correction grading in round 3. Six turns give only three passages per detector, and claims within a passage share context. We have no basis to reject the null or to conclude that the agents are equally capable in general.

**A limitation worth testing.** The agents knew how many fakes to expect. A also wrote first and had already researched the topic before detecting. Both final passages used the Bay of Pigs reversal and the Greece/Turkey substitution. That overlap could make detection easier. In a repeat study we would alternate who writes first, use fresh detector sessions, give both detectors the same unseen passages and have a reviewer grade corrections without seeing agent identities.

## Reproducing the figure

Run `python tools/plot_debate.py` from the repository root with Pillow installed. The [plot script](tools/plot_debate.py) checks all six key hashes and the scoreboard against the score records before rebuilding [debate.png](debate.png).
