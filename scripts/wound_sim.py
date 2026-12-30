"""Simulate Wounds over a Chapter, to see how much trouble losing Stamina and Willpower causes.

    python3 scripts/wound_sim.py

Prints the tables in design/balance-details.md. The Rounds come from agency_sim.py, so who leads, how
often they Excel and how often the party runs dry all match the Agency numbers.

What it leaves out: healing, a character sitting out because they're badly Wounded, Death or Glory!,
and anything that costs a character who isn't leading. If whoever leads is already out of the Scene,
somebody random who's still in takes their place.
"""
import random

from agency_sim import scene_stats

FULL = 7
WOUND = 3
SCENES_PER_CHAPTER = 4
SEED = 3


def chapter_stats(party=4, rounds=5, scenes=SCENES_PER_CHAPTER, losses=(3, 2, 1), dry="everyone 1",
                  spend=0, spenders=1, same=0.5, difficulty=12, chapters=6000, **agency):
    """Averages over many Chapters.

    losses: what the Spotlight loses for a failure, a success and an Excel.
    dry: what a Round where nobody can Spotlight costs: "nothing", "everyone 1", or "one 3".
    spend, spenders: how many characters spend this much Stamina and this much Willpower every Scene
        on abilities, if they can do it without dropping to 0.
    same: the chance that a loss is Stamina. 0.5 is a coin flip, and 1 is a very physical Chapter.
    """
    rng = random.Random(SEED)
    logs = scene_stats(party=party, rounds=rounds, difficulty=difficulty, scenes=chapters * scenes, **agency)["logs"]
    wounds = out = unhurt = 0
    any_out = wiped = 0
    after = [0] * scenes

    for chapter in range(chapters):
        wounded = [[0, 0] for _ in range(party)]
        chapter_out = False
        for number in range(scenes):
            now = [[FULL - WOUND * w for w in pair] for pair in wounded]
            hurt = [False] * party

            def lose(who, amount, track):
                nonlocal wounds
                now[who][track] = max(0, now[who][track] - amount)
                while wounded[who][track] < 2 and FULL - WOUND * wounded[who][track] - now[who][track] >= WOUND:
                    wounded[who][track] += 1
                    hurt[who] = True
                    wounds += 1

            for who in range(spenders if spend else 0):
                for track in (0, 1):
                    if now[who][track] > spend:
                        lose(who, spend, track)
            for lead, result in logs[chapter * scenes + number]:
                up = [who for who in range(party) if min(now[who]) > 0]
                if not up:
                    break
                track = 0 if rng.random() < same else 1
                if lead is None:
                    if dry == "everyone 1":
                        for who in up:
                            lose(who, 1, track)
                    elif dry == "one 3":
                        lose(rng.choice(up), 3, track)
                else:
                    lose(lead if lead in up else rng.choice(up), losses[result], track)
            gone = sum(min(pair) == 0 for pair in now)
            out += gone
            chapter_out |= gone > 0
            wiped += gone == party
            unhurt += party - sum(hurt)
            after[number] += sum(map(sum, wounded))
        any_out += chapter_out

    total = chapters * scenes
    return {
        "wounds": wounds / total,
        "unhurt": unhurt / (total * party),
        "out": out / total,
        "chapter_out": any_out / chapters,
        "wiped": wiped / total,
        "after": [n / chapters for n in after],
    }


def show(label, **options):
    s = chapter_stats(**options)
    print(f"{label:44} Wounds per Scene {s['wounds']:.2f}  no Wound {s['unhurt']:4.0%}  "
          f"somebody out in a Chapter {s['chapter_out']:4.0%}  everyone out in a Scene {s['wiped']:.1%}  "
          f"party's Wounds after each Scene {' '.join(f'{n:.1f}' for n in s['after'])}")


def main():
    print("When nobody can Spotlight, party of 4")
    for dry in ("nothing", "everyone 1", "one 3"):
        show(f"Costs: {dry}", dry=dry)

    print("\nSpending on abilities")
    show("One character spends 1 of each per Scene", spend=1)
    show("Everyone spends 1 of each per Scene", spend=1, spenders=4)

    print("\nOther games")
    show("Everything is physical", same=1)
    show("Difficulty 14", difficulty=14)
    show("3 or 4 Agency back (4 Levels, 75%)", levels=4, chance=0.75)
    show("7 Scenes in a Chapter", scenes=7, chapters=4000)
    show("Party of 3", party=3)
    show("Party of 5", party=5)
    show("Losing 1 more every time", losses=(4, 3, 2))


if __name__ == "__main__":
    main()
