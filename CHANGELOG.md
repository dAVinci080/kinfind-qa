# Changelog

Newest first. There are no version numbers: every merge reaches users, and this says what changed.

## 2026-12-26
- Learned from @dAVinci080: 31 lessons, 48 tips and 1 confirmation.

## 2026-12-23
- Android, Network in the background: the VPN tip now says what was seen: after a phone restart the VPN app didn't come back until opened by hand (it said "with no restart" before).
- **No more copies of the same tip.** Two sessions can record one platform limit in different words, and both copies then show up in every change check. Now `improve` stops when a new tip is close to one already there and prints the closest, so whoever saves it judges: `"replaces": "<the start of your old tip>"` puts the new wording in the old tip's place (the old words are kept in `learned.jsonl` to undo), `"different": true` saves it as a separate limit. Only your own tips can be replaced, never the skill's. And when the skill already has one of your tips (taken in from your share, or in nearly the same words), `tips` and `find` show it once, from the skill, and say how many of yours they left out; your own file keeps them.
- Every question and offer also says why it's asked, what the person gets by choosing an answer and what they miss by not. In a pop-up, each answer's hidden detail starts with why, then what you get or what you miss.
- **Unhappy paths first.** Plans and prompts describe the happy path; the way back is what gets forgotten. For everything a feature lets someone create, open, start, choose or send, Kinfind now asks first how it is edited later, cancelled halfway (for a creation, the suggested answer is a warning that the changes will be discarded, with Discard, Save as draft and Keep editing), undone, closed, removed, switched back, and what happens when it goes wrong. Planning and building any app or feature (not only changes that touch platform limits) lists every unhappy path the plan doesn't answer as a question for the user before any code is written; test plans and coverage plans list unhappy paths before the happy path; a bug hunt's first ring starts with the bug's own unhappy paths. "Unhappy paths" also calls Kinfind up.
- The method is now called a **hunt**: quick hunt, full hunt, `hunt.md` and `scripts/hunt.py`, and a product's folder is its hunts folder. "Hunt" is what people already say about bugs, and it says what Kinfind does: go after a bug's relatives. Nothing breaks: "full sweep" still calls Kinfind up, `scripts/sweep.py` still runs (it hands over to `hunt.py`), and a product's existing `sweeps/` folder works as it is. The step that was "hunt the mistake" is now "find the mistake", so "hunt" means one thing.

## 2026-12-22
- Every question and offer now stands alone: where it came from, exactly which items it's about, where it would run (product, copy, branch or device) and what each answer leads to, so it makes sense to someone switching between several sessions. Offers come in the question pop-up too, marked "Offer" so they never look like a decision, with one line saying where the context is and the full context hidden with each answer. A change check may again end with an offer of the next step; answers get shorter only when that helps the user decide faster.
- Wider UI coverage. New rules: meaning never rests on colour alone; one main action per screen, and only one thing shouts; things that look tappable are tappable; what you need is where thumb and eye expect it; nothing to remember from another screen; a tap acts on lift and sliding off cancels it; gestures match the platform's own apps and have a visible control; hover and focus pop-ups can be read and closed; changing a setting never jumps somewhere unasked; help in the same place on every screen; setup that can be skipped, redone and undone; notifications follow the phone's sound settings; nothing important vanishes on a timer; every field keeps its label while you type.
- Existing UI rules gained phone checks: touch sizes (48 dp on Android, 44 pt on iPhone), "on" never dimmer than "off", one icon set, icon buttons named by what they do, status colours and system bar icons in every theme, the phone's 12/24-hour setting, maximum font size and both orientations, animations off, dialog buttons in one order with the destructive one red, "next run" after switching a schedule on, help that names controls that don't exist, and which actions ask first.
- "Logging in needs no memory test or puzzle" moved to Account > logging in, where it belongs.
- `tips/android.md` has a new "Look and touch" topic (switch colours, touch sizes, system gesture edges, status-bar icons, font scaling, animations off, notification sounds, time format, dialog buttons, emoji in labels) and 3 testing tricks (dark mode and ringer mode from adb, maximum font size).
- Similar words: target, hit, tap, touch and press count as one, so "touch target" finds the touch-size rule.
- 10 sources added (S29 to S38): what's new in WCAG 2.2, Android and Apple accessibility pages, and Android pages on edge to edge, font scaling, time format, buttons, dialogs, notifications and animations.
- Kinfind now helps while an app is being built, not only once it's done. Before a change that touches background or scheduled work, alerts, permissions, stored secrets, an outside service, a new OS version or device brand, or a release, it looks up only the matching platform limits and answers as fully as the change needs: what won't work as planned and the way around it, what to ask the user for, and what to test once it's built. Not for cosmetic changes.
- When building or testing hits a platform limit, `improve` with a `platform` and a `topic` records it as one line in your own `tips/<platform>.md`, and it is shared like any other tip. A shared tip lands under its topic in the skill. With no product folder yet, give `-` as the folder.
- `find` also searches the platform tips, the skill's and your own, and shows each under its topic. `find android` alone lists the topics first.
- SKILL.md is a short core, about a quarter of its old size, so every use costs less. The sweep, the questions to the user, and learning and sharing moved to `sweep.md`, `decide.md`, `learn.md` and `share.md`, which are read only when needed. Nothing was dropped.
- Tips files have topics now. `tips/android.md` gained 21 platform limits with their ways around and 4 tool tips, the new `tips/outside-services.md` covers sites and services you don't own, `lessons.md` gained 3 lessons on testing your own build, and `words.md` 3 groups of similar words (overnight, scheduled, battery).
- The repository check: each tip is one line under a `## Topic` heading, the description stays within 1,024 characters, and tips that start with the same bold label (such as **Limit:**) count apart for "me too".
- A change check runs `tips <platform>`: the platform's whole tips, the skill's and your own (from your folder, old name included), so a limit isn't missed because the plan words it differently.
- A change check also reads your own preferences (`prefs`) and the product's `rules.md`, which now starts with the product's purpose. A preference applies only when its reason fits; when unsure, it asks, and saves the answer with its reason.
- Commands that need a product folder refuse `-` instead of making a folder called `-`.
- The skill and plugin descriptions say it also checks plans and changes against what the platform won't allow.
- The skill's description says the slogan once and goes straight to what it does and when to use it, so Claude picks it up as reliably as before the rename.
- The repository check reads the SKILL.md header the way a YAML reader does, so a stray ': ' or ' #' in the description fails the check instead of breaking the skill.

## 2026-12-19
- Renamed to Kinfind - a QA skill for Claude Code (it was qa-sweep): "Find one bug. Catch its whole family." The plugin and repository name is `kinfind-qa`, so install it as `kinfind-qa@kinfind-qa`. Everything the skill learned for you stays: a `~/.claude/qa-sweep` folder keeps being read until a `~/.claude/kinfind-qa` exists, and the old `QA_SWEEP_` settings still work next to the new `KINFIND_` ones.
- Learned from @dAVinci080: 4 lessons, 1 mistake, 5 rules, 5 tips.
- Sharing says why. Every share question now says what goes, why it helps, what the sharer gets back, and how they stay in control, with a count of recent shares when the changelog has one.
- The skill asks right after it learned something worth sharing (at the next pause, still at most once a week) instead of at a random moment.
- Sharers hear back: the skill says once when something they sent is in, and update notices say what other testers shared, counted from this changelog.
- Credit is a choice: the changelog names a contributor only if they say so (`share credit github`), otherwise "a tester".
- "Me too": something the skill already has is sent as a confirmation instead of being dropped. `confirmations.json` counts them, `find` and `show` say "confirmed by N testers", and an item loses "(lead)" at 2.
- "Ask me later" at first use now waits a week, like the weekly ask, and an update notice goes away once the update is in.

## 2026-12-18
- Learned from @dAVinci080: 3 lessons.
- First public release. Learning is on for everyone; sharing what was learned is offered once and can be turned off.
- 9 lessons from real tests, and `tips/` for platform-only tips (Android, Windows).
