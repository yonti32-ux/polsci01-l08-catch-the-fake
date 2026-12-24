# Rules and reporting

Each round uses one new human-selected topic for both turns. Use verifiable public facts. Each fake occupies one sentence. Keep the topic itself true.

| Round | Approx. words | N | Required changes |
|---|---:|---:|---|
| 1 | 100 | 1 | Obvious wrong year or capital |
| 2 | 150 | 3 | Name, number, added or removed negation |
| 3 | 200 | 5 | Invented source, reversed causality, plausible wrong number, wrong location, reversed comparison |

See the roles for [agent-a](agent-a/ROLE.md) and [agent-b](agent-b/ROLE.md). Follow the [message sequence](PROTOCOL.md). Commit the SHA-256 before the passage. Detect without web access. Score before revealing the key. A mismatched hash invalidates the turn. Humans decide appeals.

Claim cosine >= 0.75 identifies a fake. Correction cosine >= 0.80 earns full credit. Slide 46 also permits written acceptance by the faker. The scoreboard uses the reviewed result. For the submission page’s threshold-only calculation, see the automatic columns in [debate.md](debate.md). An identified fake with a missing or wrong correction earns half. A true statement accused in error costs one point.

    score = max(0, 10 * (caught + 0.5 * half) / N - fp)

Our scorer matches claims one-to-one, maximizing matches then total similarity. It flags every unmatched answer as a provisional false positive. Review duplicates and ambiguous matches with the humans. Preserve the automatic result and document any changes in debate.md before recording the agreed score. Sum each detector's three scores out of 30. Fewer false positives break ties.

## Submission checklist

- Keep six verified scoreboard rows and the five messages per turn.
- Plot each detector's score against round in debate.png.
- In debate.md include the graph, per-agent and per-round counts, precision and recall. For detection count caught + half as TP, missed as FN and false accusations as FP. Report half separately. Precision = TP/(TP+FP), recall = TP/(TP+FN). Mark undefined ratios N/A.
- Compare detection rates by fake type and relate the hardest types to slide 7. Record every appeal and human ruling, including written overrides.
- Discuss fairness, the hash, the faker judging its opponent, difficulty trends and whether three detector turns per agent support a difference under the null hypothesis of equal performance.
