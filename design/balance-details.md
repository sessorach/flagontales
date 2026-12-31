# Balance details

The long version of the [balance notes](balance.md): every table, and what each one assumes. Start there if you just want the answers.

The card tables come from `python3 scripts/agency_sim.py`, and it prints the same numbers every time. The first section is from an earlier, simpler version that used points and not cards. That one wasn't kept, so its assumptions are written out. It's also from when everyone went back to 3 Agency every Scene, for the 2020 numbers.

## Does the party run dry?

**Claude:** I simulated a few thousand Chapters of 7 Scenes with 5 Rounds each. In every party one player takes the Spotlight whenever they can afford it, and one only takes it when nobody else can. Everyone has 3 Levels of Aspects that come up in about half of the Rounds, and nobody spends Agency on Good Luck. People only Catch Their Breath when nobody can Spotlight.

| Party of 4 | Scenes with a dry Round | Pushy player's share of Spotlights | Quiet player's share |
|---|---|---|---|
| 2020 numbers | 6% | 30% | 12% |
| 2021 and 2022 numbers | 16% | 25% | 23% |
| 2020 numbers, and Supporting also gives 1 Agency | 0% | 40% | 0% |

An even share would be 25%.

- The 2020 numbers land about where they're supposed to. People have around 1 or 2 Agency left over per Scene, and that's the budget for Good Luck.
- The later numbers are tighter. They share the Spotlight more evenly, and they get there by running out more often.
- Paying people for Supporting looks like the obvious way to reward a turn off, and it does the opposite of what the game is for. The party never runs low, so nobody ever needs the quiet player.
- Party size matters a lot. With 3 players on the 2020 numbers, 56% of Scenes have a dry Round. With 5 it's basically never.
- If Aspects only come up in a quarter of the Rounds, a party of 4 on the 2020 numbers has a dry Round in 65% of Scenes. The whole thing leans on Aspects being easy to hit.

## Spending against recovery

**Claude:** this is the card version, with the same pushy and quiet players as before. Skills are 5 or 3, the Difficulty is 12, a Chapter is 4 Scenes, and people always Burn before they think about replacing. Unless it says something else, there's a party of 4 with 3 Levels of Aspects each that come up in half of the Rounds. "Careful" players only spend cards beyond the 3 they need to lead.

### Keeping your Agency

| Start of the Chapter | Each Scene after | Dry Scenes, 3 Levels | Dry Scenes, 5 Levels at 80% | Pushy player's share, 3 Levels | Quiet player's share |
|---|---|---|---|---|---|
| 3 | Back to 3 | 46% | 1% | 28% | 21% |
| 3 | +1 | 53% | 1% | 28% | 20% |
| 5 | +1 | 45% | 1% | 30% | 18% |
| **3** | **+2** | **31%** | **0%** | **30%** | **18%** |
| 5 | +2 | 24% | 0% | 31% | 16% |

- An even share is 25%.
- At 5 Levels the quiet player only leads 4% of the time with 3 and +2, and 6% with the reset. The simulated quiet player waits until nobody else can afford it, so a person would do better than that.
- By Scene, 3 and +2 runs dry in 45%, 21%, 30% and 26%. The first one is the tightest, because nobody has anything saved up yet.

### Ways to spend

| Careful players | Dry Scenes | Extra cards spent per Scene |
|---|---|---|
| No extra spending | 2% | 0 |
| Burning only | 28% | 4 |
| Replacing only | 13% | 2 |
| Both | 30% | 4 |
| Both, and outbidding | 31% | 4 |
| All of it, not careful | 100% | 12 |

- If people spend whenever it would help, without holding 3 back, every Scene runs dry. No starting hand fixes that. It's a real choice for the players, but the rules should warn them.

### Aspects and how much they give back

| Aspects for each character | Cards back per Scene, each | Dry Scenes |
|---|---|---|
| None | 0 | 100% |
| 3 Levels, a quarter of the Rounds | 1.2 | 67% |
| 2 Levels, half of the Rounds | 1.8 | 56% |
| **3 Levels, half of the Rounds** | 2.3 | 31% |
| 3 Levels, three quarters of the Rounds | 2.9 | 17% |
| 4 Levels, three quarters of the Rounds | 3.5 | 1% |
| 5 Levels, four fifths of the Rounds | 4.0 | 0% |

### Party size and length

| | Dry Scenes |
|---|---|
| Party of 3 | 86% |
| Party of 3, gaining 3 each Scene | 69% |
| Party of 3, Spotlight costs 2 | 25% |
| Party of 5 | 1% |
| 7 Rounds in a Scene | 97% |
| 7 Scenes in a Chapter | 30% |

### Card for card

Replacing is a lot stronger than Burning, card for card. With 5 ranks against Difficulty 12 you succeed 54% of the time. Burning one card first makes it 79%. Holding a 7 or better makes it 100%, and you only spend it when you miss. They can still live together, because low cards are only good for Burning.

### When nobody can Spotlight

Everyone Catches Their Breath for 1, and if that doesn't get anybody to 3, one character goes up to 3. It doesn't change how many Scenes have a dry Round, only how many Rounds in a row that lasts.

| | Dry Rounds per Scene, without going up to 3 | With it | Scenes that reach 6 Headway, without it | With it |
|---|---|---|---|---|
| Party of 4, careful | 0.31 | 0.31 | 85% | 84% |
| Party of 3, careful | 0.88 | 0.86 | 57% | 59% |
| Party of 4, not careful | 1.47 | 1.41 | 75% | 78% |

Careful players almost always have somebody at 2 already, so 1 more is enough.

## Helping with someone else's flip

This was tried and cut, so it isn't in the script anymore. The numbers are from when Agency went back to 3 every Scene. With one helping card per Round from the whole party, the Spotlight went from succeeding 88% of the time to nearly always at Difficulty 12, and Scenes with a dry Round went from 46% to 54%.

## Headway

With 1 Headway for a success and 2 for Excelling, a party of 4 gets to 6 within 5 Rounds in 84% of Scenes, and to 7 in 66%.

This is what the [GM guide](gm-guide.md) goes by. It's how often a party gets that much Headway in time:

| | Spotlight succeeds | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|
| Party of 4 | 87% | 99% | 94% | 84% | 66% |
| Party of 3 | 81% | 91% | 79% | 59% | 32% |
| Party of 5 | 90% | 100% | 98% | 94% | 84% |
| 3 Rounds | 89% | 84% | 57% | 27% | 0% |
| Difficulty 14 | 64% | 70% | 46% | 25% | 11% |
| Difficulty 16 | 33% | 10% | 2% | 0% | 0% |

## Wounds

`python3 scripts/wound_sim.py` prints these. It takes the Rounds from the Agency simulation, with 3 Levels of Aspects, and plays 4 Scenes to a Chapter. The Spotlight loses 1, 2 or 3, and it's a coin flip whether that's Stamina or Willpower. When nobody can Spotlight, everyone loses 1. There's no healing, and nobody holds back because they're hurt.

| | Wounds per Scene, whole party | A character ends the Scene without one | Somebody's knocked out in a Chapter |
|---|---|---|---|
| **As written** | 0.89 | 78% | 25% |
| A dry Round costs nothing | 0.76 | 81% | 15% |
| A dry Round costs one person 3 | 1.06 | 75% | 34% |
| One character spends 1 of each per Scene | 1.22 | 70% | 57% |
| Everyone spends 1 of each per Scene | 2.08 | 50% | 88% |
| Everything's physical | 1.13 | 72% | 71% |
| Difficulty 14 | 1.92 | 54% | 78% |
| 7 Scenes in a Chapter | 0.88 | 78% | 72% |
| Party of 3 | 1.32 | 58% | 68% |
| Party of 5 | 0.62 | 88% | 9% |
| Losing 2, 3 or 4 instead | 2.12 | 50% | 92% |

- The 2022 design notes aim for about 1 Wound per Scene for a party of 5. This is a bit gentler.
- Better Aspects don't change much (4 Levels at 75%: 0.89, 78%, 28%). Dry Rounds go away, and more leading makes up for it.

If everyone who'd be knocked out takes Death or Glory! the first time, without counting the 3 Agency:

| | Somebody takes it | Somebody dies |
|---|---|---|
| As written | 24% of Chapters | 0.1% |
| Difficulty 14 | 78% | 1.6% |
| Everyone spends 1 of each per Scene | 88% | 4.2% |

## What things are worth

`python3 scripts/value_sim.py` prints these. It takes about 2 minutes. 1 value is +1 to one flip. The script gives the party something extra, sees how much more Headway they make in a Scene, and divides that by what +1 to one flip is worth, averaged over Supports and Spotlights.

**Good Luck** is 2.2 on paper: the best of 2 cards averages 9.2, and one card averages 7. It's worth less on a Spotlight that already has some from Supports.

**Agency.** Everyone gets 1 more every Scene. This is the value of each one:

| It can be spent on | Difficulty 10 | Difficulty 12 | Difficulty 14 |
|---|---|---|---|
| Only the Spotlight | -0.7 | -0.6 | -0.4 |
| The Spotlight and Burning | 0.6 | 1.5 | 0.6 |
| The Spotlight and replacing | 4.1 | 3.7 | 2.9 |
| Everything | 4.7 | 2.0 | 1.3 |

- We're going with 3. (2026-12-30) That was the answer at Difficulty 12 with everything in play, back when Agency went back to 3 every Scene. Now it's 2.0, or 3.7 if you only replace.
- "Everything" comes out lower than replacing by itself because the simulated players always Burn first, even when they'd be better off waiting. People will do better than that, so 3 still looks about right.
- Extra Agency that only pays for the Spotlight isn't worth anything on average, since the party hardly runs dry if nobody spends on flips. It dips below 0 because the pushy player leads more, whether or not they're the best one for it.
- FlagonQuest prices a card at about 2.7.

**Stamina and Willpower.** Losing one doesn't do anything until it adds up to a Wound, and a Wound doesn't do anything until it knocks you out. So this counts the turns the party misses because somebody's out. A missed turn is worth 3 to 6, and 4.7 if you miss 2 of them.

| Every Scene | Wounds for each point spent | Turns missed for each point | Value |
|---|---|---|---|
| One character spends 1 of each | 0.17 | 0.18 | 0.8 |
| Everyone does | 0.15 | 0.11 | 0.5 |

That's only what it does to flips. It leaves out dying in Death or Glory!, and that people don't like being Wounded, so spending it will feel more expensive than this.

**Skills and Aspects.** A main Skill gets about 3 flips per Scene and a side Skill gets 1. Those are guesses. An Aspect Level is 0.8 Agency per Scene, times 3.

## Knacks

These three are hard to price, so `wound_sim.py` gives one character the Knack and counts the turns the party doesn't miss. A missed turn is worth about 4.7. This is value per Scene:

| | Level | Nobody spends on abilities | One character spends 1 of each | Everyone does |
|---|---|---|---|---|
| Tough It Out | 1 | 0.1 | 0.3 | 0.6 |
| Mind and Body | 2 | 0.2 | 0.5 | 1.1 |
| Medical Training | 2 | 0.3 | 1.0 | 1.7 |

- The targets are 0.7 for Level 1 and 1.4 for Level 2, so they're only worth it if the party spends Stamina and Willpower. If nobody does, nobody's in enough trouble to need them.
- Compared to each other they line up. Mind and Body is about twice as good as Tough It Out, and Medical Training is close to three times.
- Hardened Resolve is the same as Tough It Out.
- The medic heals somebody who's 1 away from a Wound, and removes the first Stamina Wound they can.

The new Knacks from `value_sim.py`, for a party of 4, averaged over who has it:

| | Level | Value per Scene at Difficulty 12 |
|---|---|---|
| Signature Move | 2 | 2.9 |
| Moral Support | 2 | 4.8 |
| Guiding Hand, holding back 3 to lead | 3 | 0.2 |
| Guiding Hand, whenever it helps | 3 | 8 |

- The targets are 1.4 for Level 2, 2.1 for Level 3 and 3.5 for Level 5.
- They all come out high because they're for the Spotlight's flip, and that matters more than an average one. Signature Move is Good Luck once per Scene, which is 2.2 on paper. So compare them to each other more than to the targets.
- Signature Move is counted as working every time you first lead in a Scene. If your move only fits some of the time, it's worth less.
- Moral Support helps whenever your Support fails, and that's about half the time.
- Guiding Hand depends on whether you hold back enough to lead. If you don't care about leading, the Spotlight goes from succeeding 87% of the time to 93%.

## Growing

The [growth table](balance.md#growing) spends Experience like this:

| Total | Main Skill | Two others | Aspects | Left for Knacks, at 6 each |
|---|---|---|---|---|
| 50 | 15 | 12 | 15 | 8 |
| 100 | 28 | 20 | 25 | 27 |
| 150 | 36 | 30 | 30 | 54 |
| 250 | 55 | 56 | 40 | 99 |

The Difficulty goes up by about as much as the main Skill does, so the main Skill keeps succeeding about as often. The Agency part is from the table under [Spending against recovery](#spending-against-recovery): 4 Levels that come up in three quarters of the Rounds already gets it down to 1% of Scenes.

## Aspects

The [Aspects table](../rulebook/aspects.csv) has a guess for how often each one triggers in a 5-Round Scene, what it costs, and how much Agency you get out of it at each Level. The wording is copied from chapter 5. Change a guess, run `python3 scripts/aspect_balance.py`, and the rest updates.

The target is 0.8 Agency per Level per Scene. The 2020 balance notes say a Level is worth about one Good Luck per Scene at 80%, and it lands close to the 2.3 cards at 3 Levels that the card version was tested with.

**Claude:** what I see at Level 3, where the target is 2.4:

- Catchphrase, Jokester, Dedication, Flourish, Gambler, Distaste, Perfectionist and Higher Purpose are about right.
- Bad Luck costs about 1 Agency when you Spotlight, because burning 1 is what cancels it. On a throwaway Support it costs very little: you spike your own action, embarrass everybody, and get the Agency anyway. I count it as about a quarter of an Agency, which puts Rage on target and Vice a bit under.
- Inquisitive and Kind Heart come up once or twice a Scene. Paying 1 at a time, anything past Level 2 was mostly wasted. As Windfalls they're right on target at every Level.
- Survivor is counted at 2 bad things per Scene, which is a guess, and an 80% chance of ending without a Wound, which is from the [Wounds](#wounds) simulation. The bonus is 1 Agency, and only if you haven't hit the limit.
- Dedication is counted at 2.5 times per Scene. You Support in about 4 Rounds out of 5, so that's somebody giving you something to do in 3 out of 5 of those.
- Cynicism is counted at 2 times per Scene. You Support in about 4 Rounds out of 5, so that's finding something new to complain about in half of them.

### Spotlight-only Aspects

A character leads once in 74% of Scenes, twice in 22%, and not at all in 4%. So what matters is how often the Aspect fits what you're leading for:

| It fits | Pays when you declare it | Pays when you succeed |
|---|---|---|
| Every time | 96% of Scenes | 86% |
| 2 times out of 3 | 69% | 61% |
| Half the time | 53% | 47% |
| 1 time out of 3 | 37% | 33% |

Bravado and Heroism use the 2 out of 3 row. That's a guess. They're both open enough to look for, and you can pick when to lead. Heroism pays when you declare it and Bravado has to succeed, which is why Bravado comes out lower.
