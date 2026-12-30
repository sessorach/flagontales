# Balance details

The long version of the [balance notes](balance.md): every table, and what each one assumes. Start there if you just want the answers.

The card tables come from `python3 scripts/agency_sim.py`, and it prints the same numbers every time. The first section is from an earlier, simpler version that used points and not cards. That one wasn't kept, so its assumptions are written out.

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

The Agency budget for a party of 4 over a 5-Round Scene looks like this. It comes in from starting hands (12 cards at 3 each, 16 at 4 each) and from Aspects (about 9 or 10). Leading every Round costs 15. That leaves about 6 or 7 cards for everything else at a starting hand of 3, or 10 or 11 at a starting hand of 4, and they're never in exactly the right hands.

**Claude:** I ran the card version with the same pushy and quiet players as before. Skills are 5 or 3, the Difficulty is 12, and people always Burn before they think about replacing. "Careful" players only spend cards beyond the 3 they need to lead.

| Party of 4, careful players | Scenes with a dry Round | Extra cards spent per Scene |
|---|---|---|
| Start with 3, no extra spending | 6% | 0 |
| Start with 3, replacing only | 22% | 2 |
| Start with 3, both | 37% | 3 |
| Start with 4, replacing only | 2% | 4 |
| Start with 4, both | 8% | 6 |
| Start with 4, both, and outbidding | 14% | 6 |

- Starting with 4 is what makes room for extra spending. With 3, the budget is mostly gone after paying for the Spotlight.
- If people spend whenever it would help, without holding 3 back, nearly every Scene runs dry at either hand size. No starting hand fixes that. It's a real choice for the players, but the rules should warn them.
- Longer Scenes break it. At 7 Rounds, careful players starting with 4 run dry in more than 90% of Scenes. Either Scenes stay around 5 Rounds, or long ones need a refill partway through.
- It still leans on Aspects. If they come up in a quarter of the Rounds, starting with 4 and spending both ways runs dry in 54% of Scenes.

Everything above gives each character 3 Levels of Aspects that come up in half of the Rounds, which works out to a bit over 2 cards each per Scene. This is what changes with more or less than that, with Burning, replacing and outbidding all in play:

| Aspects for each character | Cards back per Scene, each | Dry Scenes, starting with 3 | Dry Scenes, starting with 4 |
|---|---|---|---|
| None | 0 | 100% | 100% |
| 2 Levels, half of the Rounds | 1.8 | 100% | 59% |
| 3 Levels, half of the Rounds | 2.3 | 46% | 14% |
| 3 Levels, three quarters of the Rounds | 2.9 | 32% | 1% |
| 4 Levels, three quarters of the Rounds | 3.5 | 2% | 0% |

So starting with 3 cards works if everyone gets 3 or 4 back per Scene, and starting with 4 works if they get 2 or 3. Four Levels of Aspects cost 20 of your 50 starting Experience.

- A party of 5 can start with 3 and never run dry. A party of 3 starting with 5 cards still runs dry in 64% of Scenes. Letting them Spotlight for 2 cards works better, at 18% with a starting hand of 3. With outbidding in play too, that's 26%.

Replacing is a lot stronger than Burning, card for card. With 5 ranks against Difficulty 12 you succeed 54% of the time. Burning one card first makes it 79%. Holding a 7 or better makes it 100%, and you only spend it when you miss. They can still live together, because low cards are only good for Burning.

### When nobody can Spotlight

Everyone Catches Their Breath for 1, and if that doesn't get anybody to 3, one character goes up to 3. The tables above are from before the second part. It doesn't change how many Scenes have a dry Round, only how many Rounds in a row that lasts.

| | Dry Rounds per Scene, without it | With it | Scenes that reach 6 Headway, without it | With it |
|---|---|---|---|---|
| Party of 4, careful | 0.46 | 0.46 | 85% | 85% |
| Party of 3, careful | 0.98 | 0.94 | 55% | 56% |
| Party of 4, not careful | 1.60 | 1.44 | 72% | 79% |

Careful players almost always have somebody at 2 already, so 1 more is enough.

## Helping with someone else's flip

This was tried and cut, so it isn't in the script anymore. With one helping card per Round from the whole party, the Spotlight went from succeeding 88% of the time to nearly always at Difficulty 12, and Scenes with a dry Round went from 46% to 54%.

## Headway

With 1 Headway for a success and 2 for Excelling, a party of 4 gets to 6 within 5 Rounds in 85% of Scenes, and to 7 in 65%.

## Wounds

`python3 scripts/wound_sim.py` prints these. It takes the Rounds from the Agency simulation, with a starting hand of 3 and 3 Levels of Aspects, and plays 4 Scenes to a Chapter. The Spotlight loses 1, 2 or 3, and it's a coin flip whether that's Stamina or Willpower. When nobody can Spotlight, everyone loses 1. There's no healing, and nobody holds back because they're hurt.

| | Wounds per Scene, whole party | A character ends the Scene without one | Somebody's knocked out in a Chapter |
|---|---|---|---|
| **As written** | 0.81 | 80% | 22% |
| A dry Round costs nothing | 0.63 | 84% | 12% |
| A dry Round costs one person 3 | 1.07 | 74% | 40% |
| One character spends 1 of each per Scene | 1.16 | 72% | 54% |
| Everyone spends 1 of each per Scene | 2.09 | 49% | 88% |
| Everything's physical | 1.05 | 74% | 67% |
| Difficulty 14 | 1.87 | 55% | 79% |
| 7 Scenes in a Chapter | 0.79 | 80% | 66% |
| Party of 3 | 1.30 | 58% | 72% |
| Party of 5 | 0.54 | 89% | 7% |
| Losing 2, 3 or 4 instead | 2.11 | 49% | 92% |

- The 2022 design notes aim for about 1 Wound per Scene for a party of 5. This is a bit gentler.
- Better Aspects don't change much (4 Levels at 75%: 0.82, 80%, 26%). Dry Rounds go away, and more leading makes up for it.

If everyone who'd be knocked out takes Death or Glory! the first time, without counting the 3 Agency:

| | Somebody takes it | Somebody dies |
|---|---|---|
| As written | 23% of Chapters | 0.0% |
| Difficulty 14 | 79% | 1.8% |
| Everyone spends 1 of each per Scene | 88% | 3.8% |

## What things are worth

`python3 scripts/value_sim.py` prints these. It takes about 2 minutes. 1 value is +1 to one flip. The script gives the party something extra, sees how much more Headway they make in a Scene, and divides that by what +1 to one flip is worth, averaged over Supports and Spotlights.

**Good Luck** is 2.2 on paper: the best of 2 cards averages 9.2, and one card averages 7. It's worth less on a Spotlight that already has some from Supports.

**Agency.** Everyone starts with 1 more. This is the value of each one:

| It can be spent on | Difficulty 10 | Difficulty 12 | Difficulty 14 |
|---|---|---|---|
| Only the Spotlight | 1.5 | 0.7 | 0.5 |
| The Spotlight and Burning | 4.2 | 2.7 | 1.3 |
| The Spotlight and replacing | 6.0 | 3.9 | 2.4 |
| Everything | 7.5 | 3.0 | 1.7 |

- 3 is what it comes to at Difficulty 12 with everything in play, and it's what we're going with. (2026-12-30)
- "Everything" can come out lower than replacing by itself, because the simulated players always Burn first and don't pick the better one.
- The numbers at Difficulty 10 look high because +1 to a flip isn't worth much when you hardly ever fail.
- FlagonQuest prices a card at about 2.7.

**Stamina and Willpower.** Losing one doesn't do anything until it adds up to a Wound, and a Wound doesn't do anything until it knocks you out. So this counts the turns the party misses because somebody's out. A missed turn is worth 3 to 6, and 4.2 if you miss 2 of them.

| Every Scene | Wounds for each point spent | Turns missed for each point | Value |
|---|---|---|---|
| One character spends 1 of each | 0.17 | 0.17 | 0.7 |
| Everyone does | 0.16 | 0.11 | 0.5 |

That's only what it does to flips. It leaves out dying in Death or Glory!, and that people don't like being Wounded, so spending it will feel more expensive than this.

**Skills and Aspects.** A main Skill gets about 3 flips per Scene and a side Skill gets 1. Those are guesses. An Aspect Level is 0.8 Agency per Scene, times 3.

## Growing

The [growth table](balance.md#growing) spends Experience like this:

| Total | Main Skill | Two others | Aspects | Left for Knacks, at 6 each |
|---|---|---|---|---|
| 50 | 15 | 12 | 15 | 8 |
| 100 | 28 | 20 | 25 | 27 |
| 150 | 36 | 30 | 30 | 54 |
| 250 | 55 | 56 | 40 | 99 |

The Difficulty goes up by about as much as the main Skill does, so the main Skill keeps succeeding about as often. The Agency part is from the table under [Spending against recovery](#spending-against-recovery): 4 Levels that come up in three quarters of the Rounds already gets it down to 2% of Scenes.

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

With a starting hand of 3, a character leads once in 84% of Scenes, twice in 15%, and hardly ever not at all. So what matters is how often the Aspect fits what you're leading for:

| It fits | Pays when you declare it | Pays when you succeed |
|---|---|---|
| Every time | 99% of Scenes | 88% |
| 2 times out of 3 | 69% | 61% |
| Half the time | 53% | 47% |
| 1 time out of 3 | 36% | 32% |

Bravado and Heroism use the 2 out of 3 row. That's a guess. They're both open enough to look for, and you can pick when to lead. Heroism pays when you declare it and Bravado has to succeed, which is why Bravado comes out lower.
