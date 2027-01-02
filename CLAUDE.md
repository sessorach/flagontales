# Working on Flagon Tales

A light, narrative tabletop RPG, being rebuilt one mechanic at a time from the 2020 draft. Read this at the start of a session, then `design/design-notes.md`. "The designer" is Stephen.

This file is for Claude: where things are, what to update, and habits to keep. Why a rule is the way it is belongs in the design notes, not here. The setup follows FlagonQuest's (`sessorach/flagonquest`, public), sized down for a smaller game.

## Where things go

| File | What it's for | Who reads it | Length |
|---|---|---|---|
| `rulebook/*.md` | The current rules | Players | As short as it can be |
| `rulebook/aspects.csv` | Every Aspect with its numbers, for sorting and comparing | Both | One row each |
| `rulebook/knacks.md`, `rulebook/items.md` | The Knacks, and the 2022 items with the new names swapped in until we go through them. The site's Knacks and Items pages come from these | Players | Full text |
| `rulebook/aspect-ideas.md` | New Aspects nobody has picked yet | Designer | Full drafts |
| `design/design-notes.md` | Principles, every decision and why, what's open, what was dropped | Both | A line or two each |
| `design/balance.md` | What the numbers say | Designer | Short bullets |
| `design/balance-details.md` | Tables, assumptions and working | Claude | As long as it needs to be |
| `design/gm-guide.md` | Draft GM guide: what the game's balanced around, advice, and ideas for supporting secret Quests | Both | Short bullets and tables |
| `design/playtest-feedback.md` | What the playtests turned up, sorted into fix, needs review and ignore | Both | Short bullets |
| `design/backlog.md` | Ideas to keep for later | Both | A line or two each |
| `design/review-queue.md` | Rules text the designer hasn't read yet | Designer | One line each |
| `index.html`, `rulebook.html`, `assets/` | The site. It reads `rulebook/` when it loads, so there's no copy of the rules to update | Players | - |
| `README.md` changelog | What happened, by day | Anyone | 1-2 sentences |
| `archive/` | The original material | Reference | Never edit it |

If something is long because Claude will need it later, it goes in the details file with a short version where the designer looks.

## When something changes, update together

All in the same commit. A separate catch-up pass is how notes go stale.

- **A decision gets made:** the rule, the design notes (what, why, and what it replaced), and the review queue if there's new wording the designer hasn't seen.
- **An Aspect changes:** `05-aspects.md`, the inputs and Decision column in `aspects.csv`, the table in the design notes, and `balance.md` if it moved. Then run `python3 scripts/aspect_balance.py`, which copies the text into the CSV and stops if the names don't match.
- **A Knack gets added or changes Level:** its requirement too. That's 1 more rank than its Level in one Skill, or ranks equal to its Level in two if it's really split.
- **An Aspect idea gets picked:** move it from `aspect-ideas.md` to the chapter and add its CSV row. Don't leave a copy behind.
- **Something gets dropped:** add it to "Tried and dropped" in the design notes, with the reason. Check that list before suggesting something new. Dropped doesn't mean never.
- **A simulation gets run:** the short answer in `balance.md`, the table and assumptions in `balance-details.md`, and the code in `scripts/`. Don't leave a simulation in a temp folder.
- **A chapter gets added:** link it in `rulebook/README.md`, which is where the site gets its chapter list.
- **A cap, an Experience cost, or a Stamina, Willpower or Wound number changes, or the layout of `03-skills.md`, `aspects.csv`, `knacks.md` or `items.md` does:** check the site too. Those numbers are at the top of `assets/app.jsx`, and what it expects from the files is at the top of `assets/shared.jsx`.
- **A secret Quest gets approved:** the Quests chapter, and some ideas for running it in `gm-guide.md`.
- **A number the GM guide uses changes** (Headway, Difficulty, Scene or Chapter length, Wounds, Experience): `gm-guide.md` too.
- **The designer approves or reads some text:** take it off the review queue.
- **The designer uploads old material:** save a copy in `archive/` and don't just read it. Ask first if it's a big pile.
- **A long session is about to be compacted or end:** get everything that's been settled into the design notes first.

## Habits

- **Do the math before saying the number.** Compute it, check it, then write it down. Say when something's a guess. The trigger rates for the Aspects all are.
- **Check a cost from the player's side.** Bad Luck looked like it cost a full Agency until the designer pointed out that you can take it on a Support that doesn't matter. Ask when a player would actually choose to do the thing.
- **Check what 1 Level gets you.** The old Survivor paid a bonus no matter your Level, so everyone would've wanted 1. Look at Level 1 on its own, not just the Level 3 target.
- **Price new things in value.** 1 value is +1 to one flip, and the table's in `balance.md`.
- **Mark who said it.** Only the designer settles anything. Suggestions are marked **Claude** in the notes until then, and rules that aren't settled are marked "trying out".
- **Don't put draft notes or review markers in the rulebook,** other than "trying out" and the suggested changes in the Aspects chapter. That's what the review queue is for.
- **Refactoring a simulation:** run it before and after with the same seed. The numbers should be identical.
- **Old names to translate on sight** when reading `archive/`: Spirit, Anima and (in 2022) Cards are Agency, Techniques are Knacks, Story Master, Talespinner and Narrator are the GM, Scheming is Cunning, Etiquette is Charm, Misdirection is Trickery, Academics is Lore, Arcana and Magic Use are Magic, Charisma is Presence, Good and Bad Circumstances are Good and Bad Luck, Practical Lore is Survival.

## Writing rules text

- Copy the designer's wording from `archive/` when there is some. Only rewrite it when that helps in some way.
- It's a lighter game than FlagonQuest, so FlagonQuest's stricter rules voice doesn't apply. Jokes, asides and a bit of hedging are fine.
- As short as it can be while still getting the point across.
- General rules stay general. If one Aspect works differently, say so on that Aspect.
- Don't end a rule on a clipped sentence. Tie it into the one before, or if it's a joke, give it its own line after a break.
- Wording for Agency, cards and Aspects is under "How to word things" in the design notes.
- Say "twice", then "three times". Not "thrice".
- Examples use the same characters: Browndog (she), Beornhard (he), Jackal (she), and Ashley (don't use a pronoun).
- Hyphens with spaces for asides, no em dashes.

## Writing for the designer

- Plain, short, a little dry. Lead with the answer.
- Skip "genuinely", "notably", "real" as an intensifier, and "gap" for anything that's missing.
- Bullets and small tables for things to compare. Keep the working in the details file.

## Git

- Work goes straight to `main`. Use a branch for ideas that go off in a different direction. (FlagonQuest does this the other way around.)
- Pull first, and check `git status` and `git diff --stat` before committing.
- Commit messages say why, not just what.
- **One changelog entry per day** in `README.md`, newest first: a date and short title, then 1-2 sentences. Add bullets only if the summary loses something, one sentence each. If today already has an entry, rewrite it to cover the new work and don't stack a second one under it. Skip housekeeping.

## Considered and not done

- **Patch tracking and version numbers,** like FlagonQuest's. There's no released version to track yet.
- **Separate files for each decision.** The design notes are short enough to read in one go.
