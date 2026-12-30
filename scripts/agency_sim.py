"""Simulate Agency over a Scene, to compare options for how it's spent and gained.

    python3 scripts/agency_sim.py

Prints the tables in design/balance-details.md. Import scene_stats() to try something else.

The party has one pushy player (seat 0) who takes the Spotlight whenever they can afford it, and one
quiet player (the last seat) who only takes it when nobody else can. Otherwise it goes to whoever has
the most Agency. Everyone who isn't Spotlighting Supports, and nobody Catches Their Breath unless the
whole party has to.

What it leaves out: jokers, Agency spent for story reasons, and anything the players would say to each
other. It's for comparing options, not predicting a game.
"""
import random

SCENES = 6000
SEED = 2
EXCEL = 3
DECK = [(value, suit) for value in range(1, 14) for suit in range(4)]


def scene_stats(party=4, start=3, cost=3, rounds=5, difficulty=12, levels=3, chance=0.5,
                burn=True, replace=True, outbid=True, careful=True, rally=True, bonus=0, absent=0, scenes=SCENES, seed=SEED):
    """Averages over many Scenes.

    start, cost: Agency at the start of a Scene, and what it costs to Spotlight.
    levels, chance: each character gains 1 Agency with this chance every Round, up to `levels` a Scene.
    burn, replace, outbid: which of the extra ways to spend Agency are in play.
    careful: players hold back enough to Spotlight, and only spend what's left.
    rally: if nobody can Spotlight after everyone Catches Their Breath, one character goes up to `cost`.
    bonus: added to every flip.
    absent: seat 1 is out of the Scene for this many Rounds at the end.
    """
    rng = random.Random(seed)
    dry_scenes = dry_rounds = led = successes = extra = gained = 0
    headway_per_scene = []
    leads_per_character = []
    logs = []

    for _ in range(scenes):
        deck, discard = DECK[:], []
        rng.shuffle(deck)

        def draw():
            nonlocal deck, discard
            if not deck:
                deck, discard = discard, []
                rng.shuffle(deck)
            return deck.pop()

        def flip(who, ranks, good_luck):
            nonlocal extra
            hand = hands[who]
            spare = len(hand) - (cost if careful else 0)
            if burn and spare > 0 and good_luck < 1 and ranks + 7 <= difficulty + 1:
                hand.sort()
                discard.append(hand.pop(0))
                extra += 1
                good_luck += 1
                spare -= 1
            cards = [draw() for _ in range(1 + good_luck)]
            discard.extend(cards)
            ranks += bonus
            total = max(value for value, _ in cards) + ranks
            if replace and total < difficulty and spare > 0:
                saves = [card for card in hand if card[0] + ranks >= difficulty]
                if saves:
                    card = min(saves)
                    hand.remove(card)
                    discard.append(card)
                    extra += 1
                    total = card[0] + ranks
            return total

        hands = [[draw() for _ in range(start)] for _ in range(party)]
        used = [0] * party
        leads = [0] * party
        dry = False
        headway = 0
        log = []
        for number in range(rounds):
            here = [who for who in range(party) if who != 1 or number < rounds - absent]
            for who in here:
                if used[who] < levels and rng.random() < chance:
                    hands[who].append(draw())
                    used[who] += 1
            able = [who for who in here if len(hands[who]) >= cost]
            if not able:
                dry = True
                for who in here:
                    hands[who].append(draw())
                most = max((hands[who] for who in here), key=len)
                while rally and len(most) < cost:
                    most.append(draw())
                dry_rounds += 1
                log.append((None, 0))
                continue

            middle = [who for who in able if who not in (0, party - 1)] or able
            rival = max(middle, key=lambda who: (len(hands[who]), rng.random()))
            lead = 0 if 0 in able else rival
            good_luck = 0
            if outbid and lead == 0 and rival != 0 and rng.random() < 0.5:
                if len(hands[0]) > cost:
                    bid = min(hands[0])
                    hands[0].remove(bid)
                    discard.append(bid)
                    extra += 1
                    good_luck = 1
                else:
                    lead = rival

            # Everyone uses their best Skill most of the time, and something else when it doesn't fit.
            skills = [(5, who % 4) if rng.random() < 0.6 else (3, rng.randrange(4)) for who in range(party)]
            ranks, suit = skills[lead]
            paid = sorted(hands[lead], key=lambda card: (card[1] != suit, card[0]))[:cost]
            for card in paid:
                hands[lead].remove(card)
            matches = sum(card[1] == suit for card in paid)

            for who in here:
                if who != lead:
                    total = flip(who, skills[who][0], 0)
                    good_luck += (total >= difficulty) + (total >= difficulty + EXCEL)
            discard.extend(paid)
            total = flip(lead, ranks + matches, good_luck)
            led += 1
            leads[lead] += 1
            log.append((lead, (total >= difficulty) + (total >= difficulty + EXCEL)))
            successes += total >= difficulty
            headway += (total >= difficulty) + (total >= difficulty + EXCEL)
        dry_scenes += dry
        logs.append(log)
        gained += sum(used) / party
        headway_per_scene.append(headway)
        leads_per_character.extend(leads)

    return {
        "dry": dry_scenes / scenes,
        "dry_rounds": dry_rounds / scenes,
        "success": successes / led,
        "extra": extra / scenes,
        "gained": gained / scenes,
        "leads": {n: leads_per_character.count(n) / len(leads_per_character) for n in range(rounds + 1)},
        "logs": logs,  # per Scene, a (who led, Headway) pair for each Round, or (None, 0) if nobody could
        "mean_headway": sum(headway_per_scene) / scenes,
        "headway": {goal: sum(h >= goal for h in headway_per_scene) / scenes for goal in (5, 6, 7, 8)},
    }


def show(label, **options):
    s = scene_stats(**options)
    goals = " ".join(f"{goal}:{share:.0%}" for goal, share in s["headway"].items())
    print(f"{label:42} dry {s['dry']:4.0%}  dry Rounds {s['dry_rounds']:.2f}  Spotlight succeeds {s['success']:4.0%}  "
          f"extra spent {s['extra']:4.1f}  gained each {s['gained']:.1f}  Headway {goals}")


def show_highlights():
    """How often a Spotlight-only Aspect comes up, if it fits some share of the times you lead."""
    leads = scene_stats()["leads"]
    print("\nSpotlight-only Aspects, starting with 3")
    print("  Times a character leads per Scene:", " ".join(f"{n}:{share:.0%}" for n, share in leads.items()))
    for fits in (1, 2 / 3, 1 / 2, 1 / 3):
        for succeeds, label in ((1, "declare it"), (0.88, "succeed at it")):
            chance = 1 - sum(share * (1 - fits * succeeds) ** n for n, share in leads.items())
            print(f"  Fits {fits:4.0%} of the time, {label:14} comes up in {chance:.0%} of Scenes")


def main():
    print("Ways to spend, party of 4")
    none = dict(burn=False, replace=False, outbid=False)
    show("Start with 3, no extra spending", **none)
    show("Start with 3, replacing only", burn=False, outbid=False)
    show("Start with 3, both", outbid=False)
    show("Start with 3, both, and outbidding")
    show("Start with 4, replacing only", start=4, burn=False, outbid=False)
    show("Start with 4, both", start=4, outbid=False)
    show("Start with 4, both, and outbidding", start=4)
    show("Start with 3, not careful", careful=False)

    print("\nAspects, with everything in play")
    for levels, chance in ((0, 0), (2, 0.5), (3, 0.5), (3, 0.75), (4, 0.75)):
        for start in (3, 4):
            show(f"{levels} Levels, {chance:.0%} of Rounds, start with {start}", levels=levels, chance=chance, start=start)

    print("\nWhen nobody can Spotlight, with everything in play")
    for rally in (False, True):
        for party in (3, 4):
            show(f"Party of {party}, {'one goes up to 3' if rally else 'only Catching Their Breath'}", party=party, rally=rally)

    print("\nParty size and Scene length")
    show("Party of 3", party=3)
    show("Party of 3, Spotlight costs 2", party=3, cost=2)
    show("Party of 5", party=5)
    show("7 Rounds, start with 4", start=4, rounds=7)
    show_highlights()


if __name__ == "__main__":
    main()
