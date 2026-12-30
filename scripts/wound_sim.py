"""Simulate Wounds over a Chapter, to see how much trouble losing Stamina and Willpower causes.

    python3 scripts/wound_sim.py

Prints the tables in design/balance-details.md. The Rounds come from agency_sim.py, so who leads, how
often they Excel and how often the party runs dry all match the Agency numbers.

What it leaves out: healing, a character sitting out because they're badly Wounded, and
anything that costs a character who isn't leading. If whoever leads is already out of the Scene,
somebody random who's still in takes their place.
"""
import random
from functools import lru_cache

from agency_sim import scene_stats

FULL = 7
WOUND = 3
SCENES_PER_CHAPTER = 4
SEED = 3


@lru_cache(maxsize=8)
def get_logs(**options):
    return scene_stats(**options)["logs"]


def chapter_stats(party=4, rounds=5, scenes=SCENES_PER_CHAPTER, losses=(3, 2, 1), dry="everyone 1",
                  spend=0, spenders=1, same=0.5, glory=False, difficulty=12, chapters=6000,
                  knack=None, holder=0, **agency):
    """Averages over many Chapters.

    losses: what the Spotlight loses for a failure, a success and an Excel.
    dry: what a Round where nobody can Spotlight costs: "nothing", "everyone 1", or "one 3".
    spend, spenders: how many characters spend this much Stamina and this much Willpower every Scene
        on abilities, if they can do it without dropping to 0.
    same: the chance that a loss is Stamina. 0.5 is a coin flip, and 1 is a very physical Chapter.
    glory: everyone who'd be knocked out takes Death or Glory! instead, the first time each Chapter. The 3
        Agency isn't counted.
    knack, holder: one character has this Knack. "tough" ignores 1 lost Stamina a Scene, "mind and body"
        picks which one every loss comes from, "medic" gives back 1 Stamina a Scene, before it turns into a
        Wound if possible, and removes one Stamina Wound a Chapter.
    """
    rng = random.Random(SEED)
    logs = get_logs(party=party, rounds=rounds, difficulty=difficulty, scenes=chapters * scenes, chapter=scenes, **agency)
    wounds = out = unhurt = missed = 0
    any_out = wiped = 0
    risked = died = 0
    after = [0] * scenes

    for chapter in range(chapters):
        wounded = [[0, 0] for _ in range(party)]
        chapter_out = False
        at_risk = [False] * party
        dead = [False] * party
        cured = False
        for number in range(scenes):
            now = [[0, 0] if dead[who] else [FULL - WOUND * w for w in pair] for who, pair in enumerate(wounded)]
            hurt = [False] * party
            knack_ready = True

            def missing(who, track):
                return FULL - WOUND * wounded[who][track] - now[who][track]

            def after_losing(who, amount, track):  # sorts by: knocked out, then Wounded, then closest to it
                left = now[who][track] - amount
                return (left <= 0, missing(who, track) + amount >= WOUND, -left)

            def lose(who, amount, track, chosen=False):
                nonlocal wounds, knack_ready
                if knack and who == holder and not chosen:
                    if knack == "mind and body":
                        track = min((track, 1 - track), key=lambda t: after_losing(who, amount, t))
                    elif knack == "tough" and track == 0 and knack_ready:
                        amount -= 1
                        knack_ready = False
                now[who][track] = max(0, now[who][track] - amount)
                while wounded[who][track] < 2 and FULL - WOUND * wounded[who][track] - now[who][track] >= WOUND:
                    wounded[who][track] += 1
                    hurt[who] = True
                    wounds += 1
                if now[who][track] == 0 and at_risk[who]:
                    dead[who] = True
                elif now[who][track] == 0 and glory:
                    at_risk[who] = True
                    for _ in range(2):
                        worst = max((0, 1), key=lambda t: wounded[who][t])
                        wounded[who][worst] = max(0, wounded[who][worst] - 1)
                    now[who] = [max(n, FULL - WOUND * w) for n, w in zip(now[who], wounded[who])]

            for who in range(spenders if spend else 0):
                for track in (0, 1):
                    if now[who][track] > spend:
                        lose(who, spend, track, chosen=True)
            for lead, result in logs[chapter * scenes + number]:
                up = [who for who in range(party) if min(now[who]) > 0]
                missed += party - len(up)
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
                if knack == "medic" and knack_ready and min(now[holder]) > 0:
                    patient = max(range(party), key=lambda who: missing(who, 0) if min(now[who]) > 0 else 0)
                    if missing(patient, 0) == WOUND - 1:
                        now[patient][0] += 1
                        knack_ready = False
            gone = sum(min(pair) == 0 for pair in now)
            out += gone
            chapter_out |= gone > 0
            wiped += gone == party
            unhurt += party - sum(hurt)
            after[number] += sum(map(sum, wounded))
            if knack == "medic" and not cured and number < scenes - 1:
                patient = max(range(party), key=lambda who: wounded[who][0])
                if wounded[patient][0]:
                    wounded[patient][0] -= 1
                    cured = True
        any_out += chapter_out
        risked += any(at_risk)
        died += any(dead)

    total = chapters * scenes
    return {
        "wounds": wounds / total,
        "unhurt": unhurt / (total * party),
        "out": out / total,
        "chapter_out": any_out / chapters,
        "wiped": wiped / total,
        "missed": missed / total,  # turns, for the whole party
        "risked": risked / chapters,
        "died": died / chapters,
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

    print("\nDeath or Glory!, if everybody who can takes it")
    for label, options in (("As written", {}), ("Everyone spends 1 of each per Scene", dict(spend=1, spenders=4)),
                           ("Difficulty 14", dict(difficulty=14))):
        s = chapter_stats(glory=True, **options)
        print(f"{label:44} somebody takes it in {s['risked']:.0%} of Chapters, somebody dies in {s['died']:.1%}")

    print("\nOther games")
    show("Everything is physical", same=1)
    show("Difficulty 14", difficulty=14)
    show("3 or 4 Agency back (4 Levels, 75%)", levels=4, chance=0.75)
    show("7 Scenes in a Chapter", scenes=7, chapters=4000)
    show("Party of 3", party=3)
    show("Party of 5", party=5)
    show("Losing 1 more every time", losses=(4, 3, 2))


    print("\nKnacks, per Scene, averaged over who has it. A missed turn is worth about 4.7")
    for label, options in (("As written", {}), ("One character spends 1 of each", dict(spend=1)),
                           ("Everyone spends 1 of each", dict(spend=1, spenders=4))):
        base = chapter_stats(**options)
        for knack in ("tough", "mind and body", "medic"):
            runs = [chapter_stats(knack=knack, holder=holder, **options) for holder in range(4)]
            wounds, missed = (base[key] - sum(run[key] for run in runs) / 4 for key in ("wounds", "missed"))
            print(f"{label:32} {knack:14} Wounds avoided {wounds:.2f}  turns saved {missed:.2f}  value {missed * 4.7:.1f}")


if __name__ == "__main__":
    main()
