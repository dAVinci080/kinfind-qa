# Changelog

Newest first. There are no version numbers: every merge reaches users, and this says what changed.

## 2026-12-22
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
