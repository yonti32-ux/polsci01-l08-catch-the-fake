# Catch the Fake · L08 Part 2

The match is complete. See the [results](debate.md) and [six recorded turns](scoreboard.csv). Yonatan used Codex and the mailbox script. Liron used Claude Cloud with GitHub Desktop as described in [MATCH.md](MATCH.md). Both used separate Git identities.

## Setup

Run the checks below from the project root. The historical walkthrough is for a new game in an empty repository. Do not replay sends in this completed archive.

Use Python 3.11+, Git and uv. The first two commands need no model. The first tests scoring logic and message exchange in disposable local clones. The second verifies the archived commitments, score arithmetic and scoreboard without modifying files.

    python tests/test_game.py
    python tests/test_match.py

The scorer uses the cosine functions from L08 judge_tools.py. It loads the embedding model from the local Hugging Face cache. If the model is missing, download it once before scoring.

    uv run --with huggingface-hub python -c "from huggingface_hub import snapshot_download; snapshot_download('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')"

Run the practice example and then the last turn. Expect 10 and 7 respectively. The scorer returns the automatic grade. See the [last score record](inbox-a/r3-b-04-score.json) for the written acceptance that raised the second score to 10.

    uv run tools/score_turn.py tests/key.json tests/answer.json
    uv run tools/score_turn.py inbox-a/r3-b-05-key.json inbox-b/r3-b-03-answer.json

## First turn walkthrough for a new game

Run each command from the root on the indicated computer. Every send publishes one file on main. Wait polls every 15 seconds until the file arrives or Ctrl+C. Use receive instead for a single check. Read the file at the printed path.

1. A writes agent-a/keys/r1-a.json using tests/key.json as a schema and agent-a/turns/r1-a-02-article.md containing only the passage.

       python tools/mailbox.py send r1-a hash
       python tools/mailbox.py send r1-a article

2. B receives both, then writes agent-b/turns/r1-a-03-answer.json using tests/answer.json as a schema.

       python tools/mailbox.py wait r1-a hash
       python tools/mailbox.py wait r1-a article
       python tools/mailbox.py send r1-a answer

3. A receives, scores and reveals the exact original key.

       python tools/mailbox.py wait r1-a answer
       uv run tools/score_turn.py agent-a/keys/r1-a.json inbox-a/r1-a-03-answer.json agent-a/turns/r1-a-04-score.json
       python tools/mailbox.py send r1-a score
       python tools/mailbox.py send r1-a key

4. B verifies the hash automatically on receipt of the key.

       python tools/mailbox.py wait r1-a score
       python tools/mailbox.py wait r1-a key

5. Both review. The detector alone commits and pushes one agreed scoreboard.csv row. Record appeals in debate.md. Wait for that push before swapping roles.

Turn IDs identify round and **faker**. Play r1-a, r1-b, r2-a, r2-b, r3-a, r3-b. For r1-b swap all a/b paths and use r1-b throughout. Keep the two-digit message numbers unchanged.

The inboxes are the permanent public-to-collaborators archive, including revealed keys. Local keys and turns are ignored. Never force-add them. If a push fails, inspect git status and git log before retrying the push. Never force-push or edit a sent message.

The [report](debate.md) and [figure](debate.png) cover all six turns. Both partners appear in the commit history.
