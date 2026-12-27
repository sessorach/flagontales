"""Fill in rulebook/aspects.csv.

The text columns are copied from rulebook/05-aspects.md, so edit the wording there. The columns in
INPUTS are typed into the CSV by hand. Everything else is worked out from those. Run this after
changing either one:

    python3 scripts/aspect_balance.py

How the numbers work, for a 5-Round Scene:
- Payout "1 at a time": each Round has an equal chance to trigger it, and you stop at X.
- Payout "X at once": Times per Scene is the chance that it triggers at all.
- Cost per Use is in cards. Burning a card cancels one Bad Luck, so a Bad Luck costs 1.
- The target is 0.8 cards per Level per Scene, from the 2020 draft's balance notes.
"""
import csv
import re
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "rulebook" / "aspects.csv"
CHAPTER = ROOT / "rulebook" / "05-aspects.md"

ROUNDS = 5
TARGET_PER_LEVEL = 0.8

TEXT = ["Call This When", "Draw", "Details", "Counts", "Doesn't Count", "Suggested Change"]
INPUTS = ["Style", "Outlook", "Works When", "Controlled By", "Payout", "Times per Scene",
          "Cost per Use", "Flat Bonus"]
NET = [f"Net Cards L{n}" for n in range(1, 6)]
HEADER = ["ID", "Name", *INPUTS[:4], *TEXT, *INPUTS[4:], *NET, "Target L3", "L3 vs Target", "Balance",
          "Notes"]


def expected_uses(times, level):
    """Average uses per Scene when you can use it at most `level` times."""
    p = times / ROUNDS
    return sum(min(k, level) * comb(ROUNDS, k) * p**k * (1 - p) ** (ROUNDS - k)
               for k in range(ROUNDS + 1))


def net_cards(row, level):
    times, cost, flat = (float(row[c] or 0) for c in ("Times per Scene", "Cost per Use", "Flat Bonus"))
    if row["Payout"] == "X at once":
        return times * (level - cost) + flat
    return expected_uses(times, level) * (1 - cost) + flat


def chapter_text():
    """Name -> text columns, read from the Aspects chapter."""
    body = CHAPTER.read_text(encoding="utf-8")
    found = {}
    for name, text in re.findall(r"^### (.+?)\n\n(.*?)(?=^##|\Z)", body, re.S | re.M):
        cols = dict.fromkeys(TEXT, "")
        details = []
        for para in text.strip().split("\n\n"):
            if para.startswith(">"):
                cols["Suggested Change"] = re.sub(r"^> ?", "", para, flags=re.M).replace(
                    "**Suggested change:** ", "").strip()
            elif para.startswith("- *Counts:*"):
                yes, no = para.split("\n")
                cols["Counts"] = yes.split(":* ", 1)[1]
                cols["Doesn't Count"] = no.split(":* ", 1)[1]
            elif para.startswith("Call this when "):
                when, draw = re.fullmatch(r"Call this when (.*?)\. (Draw .*)", para, re.S).groups()
                cols["Call This When"], cols["Draw"] = when, draw
            else:
                details.append(para)
        cols["Details"] = " ".join(details)
        found[name] = cols
    return found


def main():
    with CSV_PATH.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    text = chapter_text()
    names = {r["Name"] for r in rows}
    if names != set(text):
        raise SystemExit(f"CSV and chapter don't match: {sorted(names ^ set(text))}")
    for row in rows:
        row.update(text[row["Name"]])
        for level, col in enumerate(NET, 1):
            row[col] = f"{net_cards(row, level):.1f}"
        target = 3 * TARGET_PER_LEVEL
        ratio = net_cards(row, 3) / target
        row["Target L3"] = f"{target:.1f}"
        row["L3 vs Target"] = f"{ratio:.0%}"
        row["Balance"] = "Low" if ratio < 0.75 else "High" if ratio > 1.25 else "OK"
    with CSV_PATH.open("w", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, HEADER, lineterminator="\n")
        out.writeheader()
        out.writerows(rows)
    for row in rows:
        print(f"{row['Name']:15}", *(row[c] for c in NET), row["L3 vs Target"], row["Balance"])


if __name__ == "__main__":
    main()
