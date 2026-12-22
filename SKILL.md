---
name: kinfind-qa
description: Kinfind - find one bug, catch its whole family. Finds the original mistake, hunts for it everywhere, widens the broken rule and walks the whole product, so related bugs turn up unasked. Also tells builders what the platform won't allow and the way around it. Use when the user points to, shares or confirms a bug (the quick hunt runs by default), asks for a "full hunt" (or "full sweep", its old name), "where else does this happen", "does it work everywhere", "check the whole scope" or "what should we test", or wants a coverage plan for a feature or a new product; when planning a new app or feature, or a change to background or scheduled work, alerts, permissions, stored secrets, an outside service, a new OS version or device, or a release (not cosmetic changes); and to record a testing mistake or platform limit when one is hit. Works for any software, with extra branches for social platforms and creator studios.
---

# Kinfind

Find one bug. Catch its whole family. And tell whoever builds what the platform won't allow, before it bites.

A regression check replays one bug. A hunt asks: **what mistake made this bug, what rule did it break, and where else could either be true?**

Test and report only. Never change the product's code.

This file is the core. Read the other files only when their line below says so.

## Questions and offers

People often run several sessions at once, so a question or an offer read on its own must make sense. Every question (pop-up or chat) and every offer of a next step says:
- **where it came from:** this session's work, an earlier session, research, a log; when; and whether it's general or about one product
- **exactly what it's about:** name the items, never "the 6 tips" or "the open points"
- **where it would run:** project or folder, product, which copy (local, test, live), branch or device
- **what each answer leads to**

Offer the useful next step when there is one. Make an answer shorter only when that helps the user decide faster.

**An offer goes in the question pop-up too, marked as an offer:** heading "Offer", and the question starts "OFFER (an extra, you can skip it):", so an optional extra never looks like a decision. The question says in one line where the context is (which session, where in it). The full context goes with each answer as its hidden detail (in Claude Code, the option's `preview`), so it can be opened without leaving the pop-up. Some pop-ups don't show hidden detail, so never tell the person to look for it.

## Scripts

`S` is `scripts/hunt.py` in this skill's own folder, run with `python -X utf8 $S …`; `D` is the product's hunts folder; `-` (no folder yet) works only with `improve`. Never read a whole tree, map or test suite: look things up. `find <words>` gives the rules and platform tips that match.

## What to read when

| When | Read |
|---|---|
| The user points to, shares or confirms a bug, asks for a hunt, "where else", "what should we test" or a coverage plan, or a new product starts | `hunt.md`, all of it: the two trees, the bug card, every lookup command, the four levels, the quick and full hunt, safety, reporting, starting on a new product |
| A possible bug needs the user's decision; the start of a session on a product; the user wraps up | `decide.md` |
| A testing mistake surfaced or a platform limit was hit; `mine` printed `UPDATE`, `UPDATED` or `MERGED` | `learn.md` |
| `improve` printed `SHARE-OFFER`; `mine` printed `SHARING`; the user asks about sharing | `share.md` |
| Testing on one platform | its tips: `tips <platform>` (android, windows, …), or `find <platform> <words>` for one topic. Only that platform |
| Depth and priorities | `method.md` |
| The product has no journey of its own | `walk.md` |
| Questions about where the method comes from | `sources.md` |

Before testing, once per session: read `mistakes.md`, `lessons.md` and the output of `mine`. Where they disagree, `mine` wins. Act on any `SHARING`, `UPDATE`, `UPDATED` or `MERGED` line `mine` prints, as it says. A change check needs none of this.

## Check a change

Most platform limits turn up in the middle of building, after a change, not at the start. So check every change that touches one, and keep each check small.

**When:** planning a new app or feature, or a change that adds or alters:
- background or scheduled work
- alerts or notifications
- permissions
- stored secrets (tokens, keys, passwords)
- talking to an outside service (a site, an API, a sign-in you don't own)
- support for a new OS version or device brand
- a release (signing, store rules, updates)

Not for cosmetic changes (texts, colours, layout). Once per change, not once per message.

**How:** run `tips <platform>` (such as `tips android`). It prints the platform's whole tips file, this skill's and the person's own, from wherever their folder is, so no limit is missed because the plan uses other words. Also run `tips outside-services` when the change talks to a service you don't own. If a platform's tips grow past about 15,000 characters, look up by topic instead (`find <platform>` lists the topics). Never load `hunt.md` or the trees for a change check.

Also run `prefs` (the person's own preferences: use one only when its reason fits this product's purpose) and, when the product has a hunts folder, read its `rules.md`: its purpose and the choices made for it, which win. When a choice isn't covered, or you can't tell whether a reason fits, ask; save the answer with its reason in the product's `rules.md`, or in the personal `preferences.md` if it's meant for everything.

**Answer** as fully as the change needs, the most important first, in plain words:
- what won't work as planned, and the way around it
- what to ask the user for: permissions, phone settings, accounts
- what to test once it's built
- for a new app or feature, also: prove the riskiest part on a real device before building screens; plan the diagnostics on day one (one report must explain an unexpected failure without the device); ask for every per-person fact it relies on (working days, hours, time zone, account type) instead of assuming it

If nothing matches, say in one line that the skill knows no limit here. Anything from your own knowledge is marked "(lead)".

## Record a limit

When building or testing hits a platform limit and a way around it is found, record it **in the same turn**:

`improve D '{"wrong": "what happened", "found_by": "user|claude", "why": "platform limit", "change": "**Limit:** … **Way around:** … Proven: Android 15, Moto g64.", "scope": "general", "platform": "android", "topic": "Running on time while the phone sleeps all night"}'`

- One line. `Proven:` says where it was tested; write `(lead)` instead when it comes from research.
- Use a topic that exists when one fits (`find android` lists them).
- No product names, addresses, accounts or keys, and nothing that tells what the product does.
- It goes to `tips/<platform>.md` in the personal folder (`~/.claude/kinfind-qa`), never into the skill's own files, and is shared like any other tip (`share.md`).
