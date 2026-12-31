"""Work out what Agency, Stamina and Willpower are worth, in value. 1 value is +1 to one flip.

    python3 scripts/value_sim.py

Prints the tables under "What things are worth" in design/balance-details.md. Everything's measured by
how much Headway it gets the party in a Scene, then divided by what +1 to one flip gets them.
"""
from itertools import combinations

from agency_sim import scene_stats
from wound_sim import chapter_stats

SCENES = 40000
PARTY = 4
ROUNDS = 5


def headway(**options):
    return scene_stats(scenes=SCENES, **options)["mean_headway"]


def one_flip(**options):
    """Headway from +1 to one flip, averaged over Supports and Spotlights."""
    dry = scene_stats(scenes=SCENES, **options)["dry_rounds"]
    return (headway(bonus=1, **options) - headway(**options)) / (PARTY * (ROUNDS - dry))


def luck_on_paper():
    deck = [value for value in range(1, 14) for _ in range(4)]
    pairs = [max(pair) for pair in combinations(deck, 2)]
    return sum(pairs) / len(pairs) - sum(deck) / len(deck)


def show_agency():
    print(f"Good Luck on paper: {luck_on_paper():.2f}")
    print("\n1 more Agency each at the start of every Scene, value per Agency")
    only_lead = dict(burn=False, replace=False, outbid=False)
    ways = (("Only for Spotlighting", only_lead), ("Spotlighting and Burning", dict(replace=False, outbid=False)),
            ("Spotlighting and replacing", dict(burn=False, outbid=False)), ("Everything", {}))
    for difficulty in (10, 12, 14):
        for label, ways_to_spend in ways:
            options = dict(difficulty=difficulty, **ways_to_spend)
            gain = headway(start=4, refill=3, **options) - headway(**options)
            print(f"  Difficulty {difficulty}, {label:28} {gain / PARTY / one_flip(**options):.1f}")


def show_stamina():
    unit = one_flip()
    base = headway()
    print("\nMissing a turn because you're out of the Scene, value per turn")
    for turns in (1, 2, 3):
        print(f"  Out for the last {turns}: {(base - headway(absent=turns)) / turns / unit:.1f}")
    turn = (base - headway(absent=2)) / 2 / unit

    print("\n1 Stamina or Willpower, by the turns the party misses later in the Chapter")
    before = chapter_stats(chapters=10000)
    for label, options, points in (("One character spends 1 of each every Scene", dict(spend=1), 2),
                                   ("Everyone does", dict(spend=1, spenders=PARTY), 2 * PARTY)):
        after = chapter_stats(chapters=10000, **options)
        missed = (after["missed"] - before["missed"]) / points
        wounds = (after["wounds"] - before["wounds"]) / points
        print(f"  {label:44} {wounds:.2f} Wounds and {missed:.2f} turns each, value {missed * turn:.2f}")


def show_knacks():
    unit = one_flip()
    base = headway()
    print("\nNew Knacks, value per Scene, averaged over who has it")
    for knack in ("moral support", "signature move", "guiding hand", "guiding hand, freely"):
        gain = sum(headway(knack=knack, holder=who) for who in range(PARTY)) / PARTY - base
        print(f"  {knack:22} {gain / unit:.1f}")


if __name__ == "__main__":
    show_agency()
    show_stamina()
    show_knacks()
