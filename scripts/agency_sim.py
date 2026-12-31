"""Simulate Agency over a Chapter, to compare options for how it's spent and gained.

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


def scene_stats(party=4, start=3, refill=2, keep=True, chapter=4, cost=3, rounds=5, difficulty=12, levels=3, chance=0.5,
                burn=True, replace=True, outbid=True, careful=True, rally=True, bonus=0, absent=0, knack=None, holder=0, scenes=SCENES, seed=SEED):
    """Averages over many Scenes.

    start, refill: Agency gained at the start of a Chapter, and at the start of each Scene after the first.
    keep: Agency carries over between Scenes. If not, everyone goes back to `start` every Scene, which is
        how it worked before 2026-12-30.
    chapter: Scenes in a Chapter.
    cost: what it costs to Spotlight.
    levels, chance: each character gains 1 Agency with this chance every Round, up to `levels` a Scene.
    burn, replace, outbid: which of the extra ways to spend Agency are in play.
    careful: players hold back enough to Spotlight, and only spend what's left.
    rally: if nobody can Spotlight after everyone Catches Their Breath, one character goes up to `cost`.
    bonus: added to every flip.
    absent: seat 1 is out of the Scene for this many Rounds at the end.
    knack, holder: one character has "guiding hand" (once a Scene, replaces the Spotlight's failed flip if
        they have a card that works and don't need it to lead, or "guiding hand, freely" to not worry about that), "moral support" (+1 for the Spotlight when
        their Support fails), or "signature move" (Good Luck the first time they lead in a Scene).
    """
    rng = random.Random(seed)
    dry_scenes = dry_rounds = led = successes = extra = gained = 0
    headway_per_scene = []
    leads_per_character = []
    logs = []
    pushy = quiet = 0

    hands, deck, discard = [], [], []
    dry_by_scene = [0] * chapter

    for scene in range(scenes):
        fresh = not keep or scene % chapter == 0
        if fresh:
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

        if fresh:
            hands = [[draw() for _ in range(start)] for _ in range(party)]
        else:
            for hand in hands:
                hand.extend(draw() for _ in range(refill))
        used = [0] * party
        leads = [0] * party
        dry = False
        headway = 0
        log = []
        knack_ready = True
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
                    if knack == "moral support" and who == holder and total < difficulty:
                        matches += 1
            discard.extend(paid)
            if knack == "signature move" and lead == holder and knack_ready:
                good_luck += 1
                knack_ready = False
            total = flip(lead, ranks + matches, good_luck)
            keep_back = cost if knack == "guiding hand" else 0
            if knack in ("guiding hand", "guiding hand, freely") and lead != holder and knack_ready and total < difficulty and len(hands[holder]) > keep_back:
                saves = [card for card in hands[holder] if card[0] + ranks + matches >= difficulty]
                if saves:
                    card = min(saves)
                    hands[holder].remove(card)
                    discard.append(card)
                    extra += 1
                    total = card[0] + ranks + matches
                    knack_ready = False
            led += 1
            leads[lead] += 1
            log.append((lead, (total >= difficulty) + (total >= difficulty + EXCEL)))
            successes += total >= difficulty
            headway += (total >= difficulty) + (total >= difficulty + EXCEL)
        dry_scenes += dry
        dry_by_scene[scene % chapter] += dry
        logs.append(log)
        gained += sum(used) / party
        headway_per_scene.append(headway)
        leads_per_character.extend(leads)
        pushy += leads[0]
        quiet += leads[-1]

    return {
        "dry": dry_scenes / scenes,
        "dry_by_scene": [n / (scenes / chapter) for n in dry_by_scene],
        "dry_rounds": dry_rounds / scenes,
        "success": successes / led,
        "pushy": pushy / led,  # share of the Spotlights
        "quiet": quiet / led,
        "extra": extra / scenes,
        "gained": gained / scenes,
        "leads": {n: leads_per_character.count(n) / len(leads_per_character) for n in range(rounds + 1)},
        "logs": logs,  # per Scene, a (who led, Headway) pair for each Round, or (None, 0) if nobody could
        "mean_headway": sum(headway_per_scene) / scenes,
        "headway": {goal: sum(h >= goal for h in headway_per_scene) / scenes for goal in range(3, 9)},
    }


def show(label, **options):
    s = scene_stats(**options)
    goals = " ".join(f"{goal}:{share:.0%}" for goal, share in s["headway"].items() if goal >= 5)
    print(f"{label:42} dry {s['dry']:4.0%}  dry Rounds {s['dry_rounds']:.2f}  Spotlight succeeds {s['success']:4.0%}  "
          f"extra spent {s['extra']:4.1f}  gained each {s['gained']:.1f}  Headway {goals}")


def show_highlights():
    """How often a Spotlight-only Aspect comes up, if it fits some share of the times you lead."""
    leads = scene_stats()["leads"]
    print("\nSpotlight-only Aspects")
    print("  Times a character leads per Scene:", " ".join(f"{n}:{share:.0%}" for n, share in leads.items()))
    for fits in (1, 2 / 3, 1 / 2, 1 / 3):
        for succeeds, label in ((1, "declare it"), (0.88, "succeed at it")):
            chance = 1 - sum(share * (1 - fits * succeeds) ** n for n, share in leads.items())
            print(f"  Fits {fits:4.0%} of the time, {label:14} comes up in {chance:.0%} of Scenes")


def main():
    print("How Agency comes back, party of 4. The shares are of all Spotlights, and an even one is 25%")
    for label, aspects in (("3 Levels", {}), ("5 Levels, 80%", dict(levels=5, chance=0.8))):
        for name, options in (("back to 3 every Scene", dict(keep=False)), ("3, then +1", dict(refill=1)),
                              ("5, then +1", dict(start=5, refill=1)), ("3, then +2", {}),
                              ("5, then +2", dict(start=5))):
            s = scene_stats(**aspects, **options)
            by_scene = " ".join(f"{share:.0%}" for share in s["dry_by_scene"])
            print(f"{label + ', ' + name:42} dry {s['dry']:4.0%}  in each Scene {by_scene:16}  "
                  f"pushy player {s['pushy']:.0%}  quiet player {s['quiet']:.0%}")

    print("\nWays to spend, party of 4")
    show("No extra spending", burn=False, replace=False, outbid=False)
    show("Burning only", replace=False, outbid=False)
    show("Replacing only", burn=False, outbid=False)
    show("Both", outbid=False)
    show("Both, and outbidding")
    show("Both, and outbidding, not careful", careful=False)

    print("\nAspects, with everything in play")
    for levels, chance in ((0, 0), (2, 0.5), (3, 0.25), (3, 0.5), (3, 0.75), (4, 0.75), (5, 0.8)):
        show(f"{levels} Levels, {chance:.0%} of Rounds", levels=levels, chance=chance)

    print("\nWhen nobody can Spotlight, with everything in play")
    for rally in (False, True):
        for label, options in (("Party of 4", {}), ("Party of 3", dict(party=3)), ("Not careful", dict(careful=False))):
            show(f"{label}, {'one goes up to 3' if rally else 'only Catching Their Breath'}", rally=rally, **options)

    print("\nParty size and length")
    show("Party of 3", party=3)
    show("Party of 3, Spotlight costs 2", party=3, cost=2)
    show("Party of 3, +3 each Scene", party=3, refill=3)
    show("Party of 5", party=5)
    show("7 Rounds in a Scene", rounds=7)
    show("7 Scenes in a Chapter", chapter=7)
    show_highlights()


    print("\nHeadway for the GM guide: how often a party gets that much in time")
    for label, options in (("Party of 4", {}), ("Party of 3", dict(party=3)), ("Party of 5", dict(party=5)),
                           ("3 Rounds", dict(rounds=3)), ("Difficulty 14", dict(difficulty=14)),
                           ("Difficulty 16", dict(difficulty=16))):
        s = scene_stats(**options)
        goals = " ".join(f"{goal}:{share:.0%}" for goal, share in s["headway"].items())
        print(f"{label:42} Spotlight succeeds {s['success']:4.0%}  Headway {goals}")


if __name__ == "__main__":
    main()
