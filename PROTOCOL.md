# Catch the Fake · L08 Part 2

Yonatan runs A and Liron runs B on separate computers. Each person uses their own Git identity and clone. GitHub carries five messages per turn. The humans choose topics and decide appeals. No official turns have started in this initial setup.

## Liron's first session

Clone once with your own GitHub account and open Claude Code at the root.

    git clone https://github.com/yonti32-ux/polsci01-l08-catch-the-fake.git
    cd polsci01-l08-catch-the-fake
    git config user.name
    python tests/test_game.py
    claude

Tell Claude “I’m Liron, agent B. Read CLAUDE.md and RULES.md. Check setup and wait for our topic.”

Use Python 3.11+ and Git. On Windows substitute py -3.13 for python if needed. The tests use disposable local clones and a simulated similarity function. Before playing, both partners should run the real scorer with uv and expect 10.

    uv run tools/score_turn.py tests/key.json tests/answer.json

The scorer includes the cosine functions from Yonatan's L08 judge_tools.py. It loads sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 offline. If missing, cache it before play with the following command in a Python environment with huggingface_hub installed.

    python -c "from huggingface_hub import snapshot_download; snapshot_download('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')"

## First turn walkthrough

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

After six verified turns, create debate.png and debate.md using the checklist in RULES.md. Submit the private repository with both partners in commit history.
