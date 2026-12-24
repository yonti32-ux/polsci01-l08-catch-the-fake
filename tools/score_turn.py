# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "sentence-transformers==6.3.0",
#     "rapidfuzz==3.14.7",
#     # Transitive versions verified on the assignment's managed Windows host.
#     "transformers==5.0.0; sys_platform == 'win32'",
#     "scikit-learn==1.8.0; sys_platform == 'win32'",
#     "scipy==1.16.3; sys_platform == 'win32'",
# ]
# ///

# Course cosine functions from L08 judge_tools.py
from functools import cache

MODEL_ID = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
@cache
def _embedding_model():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(MODEL_ID, local_files_only=True)


def cosine_sim(a: str, b: str) -> float:
    """Return the dot product of the two unit-normalized embeddings."""
    left, right = _embedding_model().encode(
        [a, b], normalize_embeddings=True, show_progress_bar=False
    )
    return float(left @ right)

import json
import sys
from pathlib import Path


def score(key, answers, similarity=cosine_sim):
    fakes = key["fakes"]
    n = len(fakes)
    if n != {1: 1, 2: 3, 3: 5}[key["round"]]:
        raise ValueError("Wrong number of fakes for round")
    # At most five fakes. Find the strongest one-to-one claim matches
    # among assignments with the most hits, before grading corrections.
    states = {0: (0, [])}
    for j, answer in enumerate(answers):
        sims = [similarity(answer["claim"], f["fake"]) for f in fakes]
        for mask, (total, pairs) in list(states.items()):
            for i, sim in enumerate(sims):
                new = mask | (1 << i)
                if new != mask and sim >= .75 and total + sim > states.get(new, (-1,))[0]:
                    states[new] = total + sim, pairs + [(i, j)]
    best = max(states, key=lambda m: (m.bit_count(), states[m][0]))
    matches = dict(states[best][1])
    rows = []
    for i, fake in enumerate(fakes):
        j = matches.get(i)
        result = "missed"
        if j is not None:
            fix = answers[j].get("correction") or ""
            result = "caught" if fix and similarity(fix, fake["truth"]) >= .80 else "half"
        rows.append(dict(id=fake["id"], type=fake["type"], answer_index=j, result=result))
    counts = {k: sum(r["result"] == k for r in rows) for k in ("caught", "half", "missed")}
    fp = [j for j in range(len(answers)) if j not in matches.values()]
    points = 10 * (counts["caught"] + .5 * counts["half"]) / n - len(fp)
    return dict(**counts, fp=len(fp), unmatched=fp, score=max(0, points), details=rows)


if __name__ == "__main__":
    key, answers = [json.loads(Path(p).read_text(encoding="utf-8-sig")) for p in sys.argv[1:3]]
    output = json.dumps(score(key, answers), indent=2)
    if len(sys.argv) == 4:
        Path(sys.argv[3]).write_text(output, encoding="utf-8")
    print(output)
