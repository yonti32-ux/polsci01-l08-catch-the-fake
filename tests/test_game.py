"""Exercise two clones against a disposable local remote."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from score_turn import score


def run(folder, *args):
    subprocess.run(args, cwd=folder, check=True, capture_output=True)


class Game(unittest.TestCase):
    def test_scoring(self):
        key = json.loads((ROOT / "tests/key.json").read_text())
        answers = json.loads((ROOT / "tests/answer.json").read_text())
        def grade(rows):
            return score(key, rows, lambda a, b: float(a == b))["score"]
        self.assertEqual(grade(answers), 10)
        self.assertEqual(grade([]), 0)
        self.assertEqual(grade([dict(answers[0], correction="")]), 5)
        self.assertEqual(grade(answers + [{"claim": "unrelated"}]), 9)

    def test_exchange(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            run(base, "git", "init", "--bare", "-b", "main", "remote")
            a, b = base / "a", base / "b"
            for folder in (a, b):
                run(base, "git", "clone", "remote", folder.name)
                run(folder, "git", "config", "user.name", "Test")
                run(folder, "git", "config", "user.email", "test@example.org")
                for path in ("inbox-a", "inbox-b", "agent-a/keys", "agent-a/turns", "agent-b/turns"):
                    (folder / path).mkdir(parents=True)
            for name in (".gitignore", ".gitattributes"):
                (a / name).write_bytes((ROOT / name).read_bytes())
            run(a, "git", "add", ".")
            run(a, "git", "commit", "-m", "setup")
            run(a, "git", "push", "origin", "main")
            run(b, "git", "pull", "origin", "main")
            key = a / "agent-a/keys/r1-a.json"
            key.write_bytes(b"{}\r\n")
            run(a, "git", "check-ignore", "agent-a/keys/r1-a.json")
            (a / "agent-a/turns/r1-a-02-article.md").write_text("practice")
            (b / "agent-b/turns/r1-a-03-answer.json").write_text("[]")
            (a / "agent-a/turns/r1-a-04-score.json").write_text("{}")
            def mail(folder, action, kind):
                run(folder, sys.executable, ROOT / "tools/mailbox.py", action, "r1-a", kind)
            for kind in ("hash", "article", "answer", "score", "key"):
                if kind == "key":
                    key.write_bytes(b"changed")
                    with self.assertRaises(subprocess.CalledProcessError):
                        mail(a, "send", kind)
                    key.write_bytes(b"{}\r\n")
                sender, receiver = (b, a) if kind == "answer" else (a, b)
                mail(sender, "send", kind)
                mail(receiver, "receive", kind)
            self.assertEqual(key.read_bytes(), (b / "inbox-b/r1-a-05-key.json").read_bytes())


if __name__ == "__main__":
    unittest.main()
