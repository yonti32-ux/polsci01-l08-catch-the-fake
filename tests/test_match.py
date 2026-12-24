"""Read-only checks for the six archived turns. No model or network required."""
import csv
import hashlib
import json
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class MatchArchive(unittest.TestCase):
    def test_six_turns(self):
        with (ROOT / "scoreboard.csv").open(encoding="utf-8-sig", newline="") as file:
            rows = list(csv.DictReader(file))
        expected = [(r, a) for r in (1, 2, 3) for a in ("a", "b")]
        self.assertEqual([(int(row["round"]), row["faker"][-1]) for row in rows], expected)
        for row, (r, faker) in zip(rows, expected):
            with self.subTest(round=r, faker=faker):
                self.check_turn(row, r, faker)

    def check_turn(self, row, r, faker):
        detector = "b" if faker == "a" else "a"
        self.assertEqual(row["faker"], "agent-" + faker)
        self.assertEqual(row["detector"], "agent-" + detector)
        n = 2 * r - 1
        self.assertEqual(int(row["N"]), n)

        def message(suffix):
            recipient = faker if suffix == "03-answer.json" else detector
            return (ROOT / f"inbox-{recipient}/r{r}-{faker}-{suffix}").read_bytes()

        raw_key = message("05-key.json")
        digest = hashlib.sha256(raw_key).hexdigest()
        self.assertEqual(digest, message("01-hash.txt").decode().strip())
        key = json.loads(raw_key)
        self.assertEqual((key["round"], key["faker"]), (r, row["faker"]))
        article = message("02-article.md").decode("utf-8-sig")
        answers = json.loads(message("03-answer.json"))
        fakes = {f["id"]: f for f in key["fakes"]}
        self.assertEqual(len(key["fakes"]), n)
        self.assertEqual(len(fakes), n)
        for fake in fakes.values():
            self.assertIn(fake["fake"], article)

        final = json.loads(message("04-score.json"))
        automatic = final.get("automatic", final)
        for grade in (automatic, final):
            counts = Counter(item["result"] for item in grade["details"])
            self.assertCountEqual([item["id"] for item in grade["details"]], fakes.keys())
            used = []
            for item in grade["details"]:
                self.assertEqual(item["type"], fakes[item["id"]]["type"])
                self.assertIn(item["result"], ("caught", "half", "missed"))
                if item["result"] != "missed":
                    used.append(item["answer_index"])
            self.assertCountEqual(used + grade["unmatched"], range(len(answers)))
            self.assertEqual(grade["fp"], len(grade["unmatched"]))
            for name in ("caught", "half", "missed"):
                self.assertEqual(counts[name], grade[name])
            points = 10 * (counts["caught"] + 0.5 * counts["half"]) / n
            self.assertAlmostEqual(grade["score"], max(0, points - grade["fp"]))

        if automatic["score"] != final["score"]:
            self.assertTrue(final["written_acceptance"].strip())
            self.assertIn("written acceptance", row["appeal"])
            self.assertEqual(final["caught"] - automatic["caught"],
                             automatic["half"] - final["half"])
        for field in ("caught", "half", "missed", "fp", "score"):
            self.assertAlmostEqual(float(row[field]), final[field])


if __name__ == "__main__":
    unittest.main()
