"""One Git commit per message. Run from the repository root."""
import argparse
from pathlib import Path
import subprocess
import time

from keyhash import digest


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def messages(turn):
    faker = turn[-1]
    detector = "b" if faker == "a" else "a"
    for i, name in enumerate(("hash.txt", "article.md", "answer.json", "score.json", "key.json"), 1):
        recipient = faker if i == 3 else detector
        yield Path(f"inbox-{recipient}/{turn}-{i:02}-{name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["send", "receive", "wait"])
    parser.add_argument("turn", choices=[f"r{i}-{a}" for i in range(1, 4) for a in "ab"])
    parser.add_argument("kind", choices=["hash", "article", "answer", "score", "key"])
    args = parser.parse_args()
    paths = list(messages(args.turn))
    target = next(p for p in paths if p.stem.endswith("-" + args.kind))
    if git("branch", "--show-current") != "main" or git("rev-parse", "--show-prefix"):
        raise SystemExit("Run from the project root on main.")
    while True:
        git("pull", "--ff-only", "origin", "main")
        if git("rev-parse", "HEAD") != git("rev-parse", "FETCH_HEAD"):
            raise SystemExit("Review unpushed commits before continuing.")
        if git("status", "--porcelain", "--", "inbox-a", "inbox-b"):
            raise SystemExit("Review local inbox changes first.")
        if args.action == "send":
            break
        if target.exists():
            if args.kind == "key" and digest(target) != paths[0].read_text().strip():
                raise SystemExit("Hash mismatch. Invalidate turn and notify referees.")
            print(target)
            return
        if args.action == "receive":
            raise SystemExit("Message has not arrived.")
        time.sleep(15)

    if target != next((p for p in paths if not p.exists()), None):
        raise SystemExit("Out of order or already sent.")
    sender = "a" if target.parent.name == "inbox-b" else "b"
    home = Path("agent-" + sender)
    key = home / "keys" / (args.turn + ".json")
    if args.kind == "hash":
        data = (digest(key) + "\n").encode()
    elif args.kind == "key":
        data = key.read_bytes()
        if digest(key) != paths[0].read_text().strip():
            raise SystemExit("Key changed. Stop for referee review.")
    else:
        data = (home / "turns" / target.name).read_bytes()
    with target.open("xb") as file:
        file.write(data)
    git("add", "--", str(target))
    git("commit", "--only", "-m", f"{args.turn}: {args.kind} from {sender}", "--", str(target))
    git("push", "origin", "main")
    print(target)


if __name__ == "__main__":
    main()
