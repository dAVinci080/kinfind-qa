# Changelog

Newest first. There are no version numbers: every merge reaches users, and this says what changed.

## 2026-12-22
- Kinfind now helps while an app is being built, not only once it's done. Before a change that touches background or scheduled work, alerts, permissions, stored secrets, an outside service, a new OS version or device brand, or a release, it looks up only the matching platform limits and answers in a few lines: what won't work as planned and the way around it, what to ask the user for, and what to test once it's built. Not for cosmetic changes.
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
