# Flagon Tales

A light, narrative tabletop RPG, being rebuilt one mechanic at a time.

- `rulebook/` is the current rules. A rule only goes in a chapter once it's been picked, or it's marked "trying out".
- `design/design-notes.md` is why the rules are the way they are. Read it before changing any rule, especially the principles and "Tried and dropped". When a decision gets made, add it there in the same commit, with the reason.
- `design/balance.md` has the simulations and numbers. `design/backlog.md` has ideas for later.
- `rulebook/aspects.csv` gets its text from `rulebook/05-aspects.md`. Edit the chapter, then run `python3 scripts/aspect_balance.py`.
- `archive/` is the original material. Never edit it. When a rule already has wording in there, copy it, and only rewrite it when that helps in some way.
- Work goes straight to `main`. Use a branch for ideas that go off in a different direction.
