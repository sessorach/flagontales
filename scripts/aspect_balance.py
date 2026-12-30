"""Fill in rulebook/aspects.csv.

The text columns are copied from rulebook/05-aspects.md, so edit the wording there. The columns in
INPUTS are typed into the CSV by hand. Everything else is worked out from those. Run this after
changing either one:

    python3 scripts/aspect_balance.py

How the numbers work, for a 5-Round Scene:
- Every Aspect gives up to its Level (X) in Agency per Scene.
- Steady pays 1 Agency per trigger. Each Round has an equal chance to trigger it.
- Windfall pays X Agency all at once, which is the limit. Times per Scene is the chance that it triggers at all.
- Cost per Use is in Agency. Bad Luck costs up to 1 when you Spotlight, since burning 1 cancels it.
  You'll mostly take it while Supporting, where it costs about 0.25: it takes a Support from succeeding
  about 55% of the time to 30%, and a successful Support is worth one Good Luck to the Spotlight.
- Role is "Flavor" for a steady trickle that colors the character, or "Highlight" for a big moment. Works
  When says which actions it can go off on. Spotlight-only ones should have a more open condition.
- Takes a Turn? says what it does to your turn: "Takes your action" means the action has to be about it,
  "Overlaps" goes along with any action, and "Passive" happens without you doing anything.
- Bonus Under Limit is a bonus you only get if you haven't hit the limit, times the chance of earning it.
  Only Survivor has one. It counts toward the limit.
- The Suggested columns try out a different type or trigger rate. They leave out any cost, and they're
  blank for Aspects that would stay as they are.
- Aspects cap at Level 3 for now. Levels 4 and 5 are there to compare.
- The target is 0.8 Agency per Level per Scene, from the 2020 draft's balance notes.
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

TEXT = ["Call This When", "Payoff", "Details", "Counts", "Doesn't Count", "Suggested Change"]
INPUTS = ["Role", "Style", "Outlook", "Works When", "Controlled By", "Takes a Turn?", "Payout Type", "Times per Scene",
          "Cost per Use", "Bonus Under Limit", "Suggested Type", "Suggested Times per Scene"]
NET = [f"Net Agency L{n}" for n in range(1, 6)]
HEADER = ["ID", "Name", *INPUTS[:6], *TEXT, *INPUTS[6:10], *NET, "Target L3", "L3 vs Target", "Balance",
          *INPUTS[10:], "Suggested Net Agency L3", "Decision", "Notes"]


def expected_uses(times, level):
    """Average uses per Scene when you can use it at most `level` times."""
    p = times / ROUNDS
    return sum(min(k, level) * comb(ROUNDS, k) * p**k * (1 - p) ** (ROUNDS - k)
               for k in range(ROUNDS + 1))


def chance_under_limit(times, level):
    """Chance of ending a Scene with fewer than `level` uses."""
    p = times / ROUNDS
    return sum(comb(ROUNDS, k) * p**k * (1 - p) ** (ROUNDS - k) for k in range(min(level, ROUNDS + 1)))


def net_agency(payout, times, level, cost=0.0, bonus=0.0):
    if payout == "Windfall":
        return times * (level - cost)
    if payout != "Steady":
        raise SystemExit(f"Payout Type has to be Steady or Windfall, not {payout!r}")
    return expected_uses(times, level) * (1 - cost) + bonus * chance_under_limit(times, level)


def current(row, level):
    return net_agency(row["Payout Type"], float(row["Times per Scene"]), level,
                     float(row["Cost per Use"] or 0), float(row["Bonus Under Limit"] or 0))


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
                when, payoff = re.fullmatch(r"Call this when (.*?)\. (Gain .*)", para, re.S).groups()
                cols["Call This When"], cols["Payoff"] = when, payoff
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
            row[col] = f"{current(row, level):.1f}"
        target = 3 * TARGET_PER_LEVEL
        ratio = current(row, 3) / target
        row["Target L3"] = f"{target:.1f}"
        row["L3 vs Target"] = f"{ratio:.0%}"
        row["Suggested Net Agency L3"] = (
            f"{net_agency(row['Suggested Type'], float(row['Suggested Times per Scene']), 3):.1f}"
            if row["Suggested Type"] else "")
        row["Balance"] = "Low" if ratio < 0.75 else "High" if ratio > 1.25 else "OK"
    with CSV_PATH.open("w", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, HEADER, lineterminator="\n")
        out.writeheader()
        out.writerows(rows)
    for row in rows:
        print(f"{row['Name']:15} {row['Payout Type']:8}", *(row[c] for c in NET), row["L3 vs Target"], row["Balance"],
              row["Suggested Type"], row["Suggested Net Agency L3"])


if __name__ == "__main__":
    main()
