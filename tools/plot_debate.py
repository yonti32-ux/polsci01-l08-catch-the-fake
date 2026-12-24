"""Generate debate.png from the verified scoreboard and original score messages.
Run python tools/plot_debate.py with Pillow installed.
"""
import csv
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[1]
with (root / "scoreboard.csv").open(encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))
scores = {}
for row in rows:
    r = int(row["round"])
    agent = row["detector"][-1]
    faker = row["faker"][-1]
    assert {agent, faker} == {"a", "b"}
    prefix = root / ("inbox-" + agent) / f"r{r}-{faker}"
    def read(suffix):
        return Path(str(prefix) + suffix).read_bytes()
    assert hashlib.sha256(read("-05-key.json")).hexdigest() == read("-01-hash.txt").decode().strip()
    result = json.loads(read("-04-score.json"))
    assert all(float(row[k]) == result[k] for k in ("caught", "half", "missed", "fp", "score"))
    assert sum(result[k] for k in ("caught", "half", "missed")) == int(row["N"]) == 2*r-1
    scores[r, agent] = result.get("automatic", result)["score"], result["score"]
assert len(rows) == len(scores) == 6

im = Image.new("RGB", (1800, 1120), "#FAFAF7")
d = ImageDraw.Draw(im)
ink, muted = "#152B3C", "#475F70"
colors = {"a": "#006E71", "b": "#414DA4"}
light = {"a": "#B9E5DE", "b": "#D5D9FA"}


def label(x, y, txt, size, color=ink, bold=False, anchor="lm"):
    names = ("segoeuib.ttf", "DejaVuSans-Bold.ttf") if bold else ("segoeui.ttf", "DejaVuSans.ttf")
    for name in names:
        try:
            font = ImageFont.truetype(name, size)
            break
        except OSError:
            font = ImageFont.load_default(size=size)
    d.text((x, y), txt, font=font, fill=color, anchor=anchor)


label(90, 60, "CATCH THE FAKE    /    L08    +    PART 2", 24, colors["a"], True)
label(90, 133, "Detector scores by round", 60, bold=True)
label(90, 212, "Dark bars show automatic scores. Lighter sections show points added after written acceptance.", 30, muted)
for i, (agent, name) in enumerate([("a", "A   Yonatan"), ("b", "B   Liron")]):
    x = 1190 + i*270
    total = sum(scores[r, agent][1] for r in range(1, 4))
    label(x, 77, name, 29, colors[agent], True)
    label(x, 137, f"{total:g} / 30", 46, colors[agent], True)

for n in range(0, 11, 2):
    y = 870 - n*53
    d.line((150, y, 1700, y), "#CBD5DB" if n else muted, 2)
    label(125, y, str(n), 26, muted, anchor="rm")
for r, topic in enumerate(["United Nations", "Israeli electoral system", "Cuban Missile Crisis"], 1):
    x = 410 + (r-1)*515
    for a, shift in [("a", -90), ("b", 90)]:
        cx = x + shift
        raw, final = scores[r, a]
        top, split = 870 - final*53, 870 - raw*53
        d.rectangle((cx-78, top, cx+78, 869), light[a])
        d.rectangle((cx-78, split, cx+78, 869), colors[a])
        label(cx, top-34, f"{final:g}", 35, colors[a], True, "mm")
        if raw != final:
            label(cx, split+38, f"{raw:.2f}".rstrip("0").rstrip("."), 32, "white", True, "mm")
        label(cx, 830, a.upper(), 28, "white", True, "mm")
    label(x, 922, f"Round {r}", 34, bold=True, anchor="mm")
    label(x, 972, topic, 28, muted, anchor="mm")
    label(x, 1021, "1 fake" if r == 1 else f"{2*r-1} fakes", 26, muted, anchor="mm")
im.save(root / "debate.png")
