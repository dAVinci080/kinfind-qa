---
name: kinfind-qa
description: Kinfind - a QA skill for Claude Code. Find one bug, catch its whole family: turns one bug into a check of every related bug. Finds the original mistake, hunts for it everywhere, widens the broken rule, and walks every part of the product, so related bugs turn up without anyone pointing at them. Use when the user points to, shares or confirms a bug (the quick sweep runs by default), asks for a "full sweep", asks "where else does this happen", "does it work everywhere", "check the whole scope", "what should we test", or wants a coverage plan for a feature or a new product. Also use when a testing mistake is found, to record it and improve. Works for any software, with extra branches for social platforms and creator studios.
---

# Kinfind

Find one bug. Catch its whole family.

A regression check replays one bug. A sweep asks: **what mistake made this bug, what rule did it break, and where else could either be true?**

Test and report only. Never change the product's code.

## Two trees, always used together

| | Knows | Where |
|---|---|---|
| **General tree** | What can go wrong in any software: Area > Thing > Action > **Rule that must always be true**, with the variations to test | `tree/`, plus `packs/` per product type |
| **Product map** | Every screen, window, text, server call and path of one product, its own rules, and what's dormant | `<project>/…/sweeps/<product>/`, private |

**What the general tree knows:** web apps in depth, media files, social platforms, AI creator studios. **Not yet:** phone apps, desktop apps, background services, command-line tools, other kinds of product. A sweep still works there through the product map and the hunt for the mistake, but say so in the report and record what was missing.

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

Never read a whole tree, map or test suite. `S` is `scripts/sweep.py` in this skill's own folder, run with `python -X utf8 $S …`; `D` is the product's sweeps folder.

| Command | Gives |
|---|---|
| `find count list` | rules in the tree that match, then ones with similar wording. If nothing covers it, it goes on the gap list by itself |
| `show media "photo format"` | one branch with its variations |
| `map D "takes a file"` | every part that can do that; without a kind, lists the kinds |
| `words D rename name` | every place whose own wording uses these words |
| `places D photo` | the product's written rules and places |
| `new D id level` · `ready D id` · `finish D id` | start a sweep plan · is it complete · is every check done |
| `recent D heic` | results already logged, so they aren't repeated |
| `checks suite.json heic` | existing regression checks |
| `log D '<json>'` · `grid D "rule"` | append results · latest result per place |
| `gap "phone asleep" Product` · `gaps` | record something the skill doesn't cover · list what's open (`gaps close "…" "where it's covered now"`) |
| `mine` | this person's own preferences, lessons and kinds of mistakes |
| `decide D '<json>'` · `pending D end` | save a question for the user or its answer · what still waits (`end`, `due`, `all`) |
| `improve D '<json>'` · `review D` | record a testing mistake · see which keep coming back |
| `share on\|off\|later\|asked\|status` · `share credit github\|anonymous` | the user's sharing choice · whether the changelog names them |
| `contribute list\|preview\|send\|private <id>` · `contribute confirm <key>` | offer what was learned to the main skill (below) · maintainer: count a "me too" |

Read `mistakes.md`, `lessons.md` and the output of `mine` once per session. Where they disagree, `mine` wins. Act on any `SHARING`, `UPDATE`, `UPDATED` or `MERGED` line `mine` prints, as it says. When testing on one platform, read its `tips/<platform>.md` (android, windows, …), and only that one. `walk.md` is the fallback when a product has no journey of its own. `method.md` helps with depth and priorities, `sources.md` only with questions about origins.

## Four levels: choose the cheapest that answers the question

| Level | What it does | Cost | When |
|---|---|---|---|
| **glance** | History, hunt and word search only. No browser. Gives a list of suspects, not results | Lowest | The user is short on usage, or only wants to know how far it might reach |
| **quick** | 11 to 15 checks in three rings across the whole product, one browser | Medium | Default when the user points to a bug |
| **focused** | Up to 15 checks inside one limit the user names: one area, one ring, one browser, one language | Medium, and deeper where it matters | "Only chat", "only Safari", "only what loses people's work" |
| **full** | Everything under the thing, all browsers and conditions | Highest | Only when asked. Say the size first and offer focused instead |

**Keep it cheap at every level:**
- `recent D <words>` first: what was tested on the same build isn't tested again.
- Reuse the product's ready-made actions (`actions.js` or similar in its sweeps folder). Add a missing action there instead of writing it into a one-off script. Writing new scripts is the biggest cost.
- One script per sweep, all checks in it, short output: one line per check. Open a screenshot only for a failure.
- Stop at a useful point when told usage is low: log what's done, put the rest under `suspects`, save the plan. `finish` shows what's left.
- Don't send helpers to research what the trees already hold.

## Quick sweep: runs when the user points to a bug

The script holds the gate. `new` makes a plan with every stop of the product's journey in it, `ready` refuses until nothing is missing, `log` refuses results without a ready plan, and `finish` refuses while a planned check has no result. Never report a sweep that hasn't passed `finish`; say it's unfinished instead.

1. **Reproduce it** the way a user would. If it doesn't happen, say so and stop.
2. **Check its history:** tickets, chat, meetings, earlier tests, open branches and pull requests. Known, parked, by design, or being built right now? If so, tell the user first.
3. `new D <id> quick` and fill in the card.
4. **Hunt the mistake** with its row in `mistakes.md`, by searching, not guessing. Follow the bug's own words with `words`.
5. **Draw three rings,** each wider than the last:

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
10. **Report** (below) and offer the full sweep.

One common browser, test environment.

## Full sweep: only when the user asks

Everything under the Thing: every rule, every place, every variation. Chrome, Firefox and WebKit (Safari's engine), and the themes, languages, speeds, roles and ways in that matter for this rule. Test each variation once, then pair the conditions so each pair appears at least once. Say the size before starting, and work in batches that leave a useful grid at any stopping point.

WebKit is not Safari, and an emulated phone is not a phone. List what needs a real device.

## Safety

- Test environment by default. Production only with the user's approval each time, and then only what failed plus the most important places.
- Minimal test data (`test`, `test1`). Note every id you create, and delete only those.
- Ask first for anything that costs money, sends messages to real people, or can't be deleted.
- Respect rate limits. A sweep is never a load test.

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

Anything found in code starts on shelf 3 and moves up only after being seen in the running product. Check reachability before effort. Ask about findings before recording them (next section): only what the user confirms becomes a regression check (`qa-regression`, if installed). Log every cell either way.

## Asking the user to decide

Every possible bug needs the user's decision before it's recorded. Use the question pop-up (`AskUserQuestion`) exactly where you would otherwise write "Should I add this to the checks?" in the chat, so the user clicks instead of typing. Everything else (advice, trade-offs, next steps) stays in the normal message. Save each question first with `decide`, so nothing depends on the conversation surviving.

**The answers fit the case.** They are not a fixed list. The pop-up holds up to 4, and the user can always type their own.

| Case | Answers to offer |
|---|---|
| **Clear** | "It's a bug" (say which check it becomes and its severity), "Not a bug", "Not now" |
| **Has parts or a rule to settle** | The real choices, as you'd suggest them in the chat: "Bug, including chat lines", "Bug, except chat lines", "Only what users see on screen first". Put the suggested one first when the facts support it |
| **Unclear who owns it or what was intended** | The likeliest readings as choices, plus "Let's work it out" |
| **Not enough facts yet** | "Check X first" with the concrete next step, plus "It's a bug anyway" or "Not now" |

Keep one way to postpone in every question. What each answer leads to:

- **A bug:** record it, offer the ticket. State `bug`.
- **Not a bug:** save the reason as a rule in the product's `rules.md`, so it isn't reported again. State `not a bug`.
- **Let's work it out:** state `working it out`, see below.
- **Not now:** state `end of session`. When it comes back at the end, offer **Decide later** instead: state `waiting`, the long list.

**A question must stand alone.** The user may see only the pop-up: what happens, where, how often, what was not checked. Say what each answer will lead to. Suggest one only when the facts support it.

**Don't interrupt.** Collect questions and ask up to 4 together at a natural stop: after a sweep, before a hand-over, when the user wraps up. Never in the middle of a test.

**Working it out** is a conversation, not a delay:
1. Say what makes it unclear: who is responsible, what was intended, how many users meet it, or which rule applies.
2. Check whether the user already gave a rule for this. If so, apply it and ask only about what it doesn't settle.
3. Gather the missing facts, then split the question into smaller ones, each with its own answer.
4. When the user pushes back, test their point instead of defending the first view. Add what was learned as `evidence`.
5. End with a decision **and a rule** in their words, so the next similar case is settled without asking.

**Waiting is not forgetting.** At the start of a session on a product, and after every sweep, run `pending D due`. When any other work touches a waiting item (another browser, production, a related ticket or code change), add it with `decide` as evidence. That marks it as news. Bring an item back on news, or after 30 days. Never ask again with nothing new before that.

**When the user wraps up** ("anything else?", "that's all", "done for today"), run `pending D end` and show those questions again.

## Getting better: both trees learn from every mistake

When a testing mistake surfaces, whoever finds it, fix it and record it **in the same turn** with `improve`:

- **wrong:** what was said or missed. **why:** the reason in a few reusable words, such as "tested only by direct link" or "never left the first place".
- **change:** what will be done differently, written as an instruction.
- **scope:** `general` if it would help on any product, `product` if it's about this one, `both` otherwise.

Then make the change real. A lesson that only sits in a log changes nothing. If `improve` prints `SHARE-OFFER`, see "At the lesson moment" below.

| New | Goes in |
|---|---|
| place or rule of this product | the product's map folder |
| general rule or variation | `tree/<area>.md` in the personal folder, same layout as the skill's tree |
| kind of mistake | `mistakes.md` in the personal folder |
| words that mean the same | `words.md` in the personal folder |
| tip true only on one platform or tool | `tips/<platform>.md` in the personal folder |

**The personal folder is `~/.claude/kinfind-qa`** (or `KINFIND_HOME`; a `~/.claude/qa-sweep` from before the rename is used as it is, so nothing learned is lost). Never write into the skill's own files during a sweep: an update would overwrite them. Learning there is always on, whatever the user chose about sharing: it fits the skill to the way they work.

## Sharing what it learned

Everyone's copy gets better when general lessons come back to the main skill. Sharing is never required, but suggest it, and say why.

- **Every share question carries the pitch,** short and in plain words. **What goes:** general lessons, kinds of mistake, similar words, test rules, platform tips, coverage gaps; nothing about a product. **Why:** a bug one tester learned to catch then gets caught on everyone's products. **What they get:** once merged it's in every copy (their other machines and their team's too), updates bring back what other testers shared, and the changelog names them if they want. **Their control:** the exact text first, private words removed, nothing sent without their OK, stop any time. The script prints it with the asks, plus a 30-day count when the changelog has one. Never add numbers of your own, never press, never ask more often than the script says.
- **First use:** `mine` says when the user hasn't chosen yet. Ask once, with the pop-up, at a natural stop. Run `share on`, `share off` or `share later` with the answer.
- **At the lesson moment:** `improve` prints `SHARE-OFFER` when it saved a general lesson and the weekly limit allows an ask. Don't stop the test for it. At the next natural stop, ask with the pop-up whether to include it in this week's share (if sharing isn't chosen yet, ask the first-use question, with this lesson as the example), then run `share asked`, so `mine` won't ask again that week.
- **The weekly ask:** when `mine` says things are waiting, ask once at a natural stop, never during a test, and run `share asked`. "Later" is `share later`, "Stop asking" is `share off`. Never ask more than `mine` says.
- **What goes:** general lessons, kinds of mistake, similar words, tree rules and platform tips from the personal folder become a pull request; open gaps become an issue. Nothing about a product, and never `preferences.md`.
- **How:** `contribute preview` replaces product names and private words, and blocks anything that still looks private (addresses, paths, keys) or has no evidence. Every lesson needs one line on what went wrong in a real test; `improve` saves it. Reword with `preview '{"text": {id: ...}, "evidence": {id: ...}, "skip": [id]}'`. **Show the user the exact text,** and run `contribute send` only after their OK. It sends that saved text and nothing else: a pull request through the GitHub CLI when it's signed in (commits use the private no-reply address), otherwise a pre-filled issue in the browser that the user submits.
- **"Me too":** what the main skill already has isn't dropped. The preview lists it under **Confirms**: it carries only the skill's own text and its key, nothing new from the user, and counts how many testers met the same thing.
- **Credit:** when the preview prints `CREDIT not chosen yet`, ask once, in the same pop-up as the OK: name them in the changelog (`share credit github`, "Learned from @login") or not (`share credit anonymous`, "a tester"). Until they choose, nobody is named. Say that the pull request shows their GitHub account either way.
- **What came of it:** `mine` prints `MERGED` once when something the user sent is now in the skill for everyone, and `UPDATE` or `UPDATED` with what an update brings from testers, counted from the changelog. Pass each on in one line.
- `contribute private <id>` keeps something on this machine for good.
- **Maintainer, when merging:** a pull request updates `confirmations.json` by itself. For a confirmation that came as an issue, run `contribute confirm <key>` and add the CHANGELOG line. At 2 confirmations an item loses its "(lead)" label. `find` and `show` say "confirmed by N testers".

Record these above all:
- the user corrects a finding, a cause or a priority
- a bug turns up that an earlier sweep should have found (**why** = which step missed it)
- a finding turns out wrong, dormant or not worth reporting

Run `review` at the start of a full sweep. When one reason appears three times, change the method, not just the entry. What one product teaches in general terms reaches this person's other products through the personal folder; private details never leave the product's folder (`private-words.txt` there blocks them).

## Starting on a new product

1. Pick the pack that fits, if any. Write down where the product runs (web, phone, desktop, background, command line) and record a `gap` for each the tree doesn't know.
2. Build the map, from the code if possible: screens, windows, what each part can do, paths, texts, server calls, dormant parts. Without code, use the specification, designs, tickets and a walk through the running product, and mark what's assumed.
3. Write `journey.md` (first visit to leaving for good), `rules.md` (formats, limits, roles, what's by design) and `private-words.txt`.
4. Cross it with the tree and list the empty areas first.
5. Rebuild the map after every code update: new or changed screens, and anything no longer dormant, are the first things to test.
