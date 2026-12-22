# Hunts

Read all of this when the user points to, shares or confirms a bug, asks for a hunt, "where else does this happen", "what should we test", a coverage plan, or when a new product starts. `S` and `D` are as in SKILL.md.

## Two trees, always used together

| | Knows | Where |
|---|---|---|
| **General tree** | What can go wrong in any software: Area > Thing > Action > **Rule that must always be true**, with the variations to test | `tree/`, plus `packs/` per product type |
| **Product map** | Every screen, window, text, server call and path of one product, its own rules, and what's dormant | `<project>/…/hunts/<product>/`, private (a `sweeps/` folder from before the rename works as it is) |

**What the general tree knows:** web apps in depth, media files, social platforms, AI creator studios. **Not yet:** phone apps, desktop apps, background services, command-line tools, other kinds of product. A hunt still works there through the product map and the search for the mistake, but say so in the report and record what was missing.

The general tree alone misses places only this product has. The map alone misses problems nobody there has thought of. Cross them: every place × every rule that applies to it. Whatever is empty is "not tested", and it must show.

## Every bug gets a card

```
RULE       Media > Photos > Adding > Every allowed format works
MISTAKE    missing here, present elsewhere: the conversion other pages do   [guessed | proven]
PLACE      upload from phone
STEP       choose · prepare · send · check · store · show · refresh · change · undo · remove
VARIATION  HEIC instead of JPG
CONDITION  any browser; iPhone photos
```

One bug, one card. If it won't fit on one, it's two bugs. If no rule in the tree fits, write the rule yourself and record the hole with `gap`.

## Look things up, don't read files

Never read a whole tree, map or test suite. `S` is `scripts/hunt.py` in this skill's own folder, run with `python -X utf8 $S …`; `D` is the product's hunts folder.

| Command | Gives |
|---|---|
| `find count list` | rules in the tree that match, then ones with similar wording, then platform tips that match. If nothing covers it, it goes on the gap list by itself |
| `show media "photo format"` | one branch with its variations |
| `map D "takes a file"` | every part that can do that; without a kind, lists the kinds |
| `words D rename name` | every place whose own wording uses these words |
| `places D photo` | the product's written rules and places |
| `new D id level` · `ready D id` · `finish D id` | start a hunt plan · is it complete · is every check done |
| `recent D heic` | results already logged, so they aren't repeated |
| `checks suite.json heic` | existing regression checks |
| `log D '<json>'` · `grid D "rule"` | append results · latest result per place |
| `gap "phone asleep" Product` · `gaps` | record something the skill doesn't cover · list what's open (`gaps close "…" "where it's covered now"`) |

The commands for questions to the user (`decide`, `pending`) are in `decide.md`; for learning (`mine`, `improve`, `review`) in `learn.md`; for sharing (`share`, `contribute`) in `share.md`.

## Four levels: choose the cheapest that answers the question

| Level | What it does | Cost | When |
|---|---|---|---|
| **glance** | History, the search for the mistake and word search only. No browser. Gives a list of suspects, not results | Lowest | The user is short on usage, or only wants to know how far it might reach |
| **quick** | 11 to 15 checks in three rings across the whole product, one browser | Medium | Default when the user points to a bug |
| **focused** | Up to 15 checks inside one limit the user names: one area, one ring, one browser, one language | Medium, and deeper where it matters | "Only chat", "only Safari", "only what loses people's work" |
| **full** | Everything under the thing, all browsers and conditions | Highest | Only when asked. Say the size first and offer focused instead |

**Keep it cheap at every level:**
- `recent D <words>` first: what was tested on the same build isn't tested again.
- Reuse the product's ready-made actions (`actions.js` or similar in its hunts folder). Add a missing action there instead of writing it into a one-off script. Writing new scripts is the biggest cost.
- One script per hunt, all checks in it, short output: one line per check. Open a screenshot only for a failure.
- Stop at a useful point when told usage is low: log what's done, put the rest under `suspects`, save the plan. `finish` shows what's left.
- Don't send helpers to research what the trees already hold.

## Quick hunt: runs when the user points to a bug

The script holds the gate. `new` makes a plan with every stop of the product's journey in it, `ready` refuses until nothing is missing, `log` refuses results without a ready plan, and `finish` refuses while a planned check has no result. Never report a hunt that hasn't passed `finish`; say it's unfinished instead.

1. **Reproduce it** the way a user would. If it doesn't happen, say so and stop.
2. **Check its history:** tickets, chat, meetings, earlier tests, open branches and pull requests. Known, parked, by design, or being built right now? If so, tell the user first.
3. `new D <id> quick` and fill in the card.
4. **Find the mistake** with its row in `mistakes.md`, by searching, not guessing. Follow the bug's own words with `words`.
5. **Draw three rings,** each wider than the last. Ring 1 starts with the bug's own unhappy paths (SKILL.md): editing it later, cancelling, undoing, closing, removing, changing the decision.

| Ring | Question | From "HEIC is refused on the phone page" | At least |
|---|---|---|---|
| 1 | Same rule, other places | every other photo upload | 3 checks |
| 2 | Same kind of thing | anything a page accepts and the server then refuses: text lengths, names, videos | 4 checks |
| 3 | Same harm to the user | "I did it, and it was lost": messages, forms, drafts, edits, saves | 4 checks |

   Ring 3 has nothing to do with the bug's feature. That's the point: it's where unrelated-looking relatives live.
6. **Walk every stop** and decide: `check`, or `no: why it can't happen here`. "Not related" is not a reason. Checks must reach at least 8 stops besides the bug's own.
7. `ready D <id>`. Fix what it lists.
8. **Test in the running product,** each check to its real end: saved, seen by someone else, still there after a refresh. The place that broke gets every variation.
9. `log` with plan and check number, then `finish D <id>`.
10. **Report** (below) and offer the full hunt.

One common browser, test environment.

## "What should we test" and coverage plans

List the unhappy paths of everything in scope first (SKILL.md: edit later, cancel halfway, including, for a creation, a warning that the changes will be discarded with Discard / Save as draft / Keep editing, undo, close or dismiss, remove, change the decision, when it goes wrong), then the happy path, then the rest of the journey (`walk.md` when the product has none of its own). Mark each unhappy path the product has no answer for as a gap for the user, not only as a test.

## Full hunt: only when the user asks

Everything under the Thing: every rule, every place, every variation. Chrome, Firefox and WebKit (Safari's engine), and the themes, languages, speeds, roles and ways in that matter for this rule. Test each variation once, then pair the conditions so each pair appears at least once. Say the size before starting, and work in batches that leave a useful grid at any stopping point. Run `review D` first (`learn.md`).

WebKit is not Safari, and an emulated phone is not a phone. List what needs a real device.

## Safety

- Test environment by default. Production only with the user's approval each time, and then only what failed plus the most important places.
- Minimal test data (`test`, `test1`). Note every id you create, and delete only those.
- Ask first for anything that costs money, sends messages to real people, or can't be deleted.
- Respect rate limits. A hunt is never a load test.

## Reporting

1. One sentence: how far does this bug reach?
2. The grid: places down, variations across. Each cell is **works**, **fails**, **not tested** or **not applicable**.
3. Findings on three shelves:

| Shelf | Test | Report |
|---|---|---|
| **1. Users are affected** | Reached in normal use, and noticed | First, by how much it hurts and how many people meet it |
| **2. Barely noticeable** | Reachable, but few would see or mind | Short list below |
| **3. Dormant** | No user can reach it today | Own section at the end, one line each, with what would wake it |

4. What wasn't tested.
5. **What the skill doesn't cover here:** the open gaps that touch this product (`gaps Product`), one line each. If there are none, say which kinds of product it knows well and whether this is one.

Anything found in code starts on shelf 3 and moves up only after being seen in the running product. Check reachability before effort. Ask about findings before recording them (`decide.md`): only what the user confirms becomes a regression check (`qa-regression`, if installed). Log every cell either way.

## Starting on a new product

1. Pick the pack that fits, if any. Write down where the product runs (web, phone, desktop, background, command line) and record a `gap` for each the tree doesn't know.
2. Build the map, from the code if possible: screens, windows, what each part can do, paths, texts, server calls, dormant parts. Without code, use the specification, designs, tickets and a walk through the running product, and mark what's assumed.
3. Write `journey.md` (first visit to leaving for good), `rules.md` (first its purpose: who uses it, when and where, for how long at a time; then formats, limits, roles, what's by design, and the choices made for it with their reasons) and `private-words.txt`.
4. Cross it with the tree and list the empty areas first.
5. Rebuild the map after every code update: new or changed screens, and anything no longer dormant, are the first things to test.
