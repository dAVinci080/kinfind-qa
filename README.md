# Kinfind

**Find one bug. Catch its whole family.**

Kinfind - a QA skill for [Claude Code](https://claude.com/claude-code). It turns one bug into a check of its whole family.

A regression check replays one bug. A sweep asks: **what mistake made this bug, what rule did it break, and where else could either be true?** It finds the original mistake, hunts for it everywhere, widens the broken rule in three rings (same rule elsewhere, same kind of thing, same harm to the user), and walks every part of the product, so related bugs turn up without anyone pointing at them.

It tests and reports. It never changes your product's code.

## What it knows

- **In depth:** web apps, media files, social platforms, AI creator studios.
- **Platform limits:** what Android and outside services won't allow, the way around it, and what to test. Grows with every limit someone hits.
- **Not yet:** phone apps, desktop apps, background services, command-line tools. A sweep still works there through your product map and the hunt for the mistake, and it records what was missing as a gap. See the [open gaps](https://github.com/dAVinci080/kinfind-qa/issues?q=is%3Aissue+is%3Aopen+%22Not+covered+yet%22).

## Install

Pick **one** of the two. With both, one copy silently doesn't load.

**As a plugin** (easiest to keep up to date):

```
/plugin marketplace add dAVinci080/kinfind-qa
/plugin install kinfind-qa@kinfind-qa
```

Third-party plugins don't update by themselves. Turn on auto-update for this marketplace in `/plugin` → Marketplaces, or run `/plugin marketplace update kinfind-qa` now and then. The skill also tells you once a week when there's something new.

**As a plain folder:**

```
git clone https://github.com/dAVinci080/kinfind-qa ~/.claude/skills/kinfind-qa
```

Update with `git pull` in that folder.

Needs Python 3.9 or newer (standard library only). The GitHub CLI (`gh`) is optional and only used for sharing.

## Use

Point to a bug, and Claude runs the **quick sweep**: 11 to 15 checks across the whole product. Ask for a **glance** (no browser, only suspects), a **focused** sweep ("only chat", "only Safari"), or a **full** sweep. [sweep.md](sweep.md) has the whole method.

While building, ask it to **check a change** (or it does so by itself) when the change touches background or scheduled work, alerts, permissions, stored secrets, an outside service, a new OS version or device brand, or a release. It looks up only the matching platform limits and answers in a few lines: what won't work as planned and the way around it, what to ask the user for, and what to test once it's built. [SKILL.md](SKILL.md) is the short core; the rest is read only when needed.

## It learns from its mistakes

When a test goes wrong (a missed bug, a wrong cause, a finding that wasn't real), the skill records what went wrong and what to do differently, and uses it from then on. When building or testing hits a platform limit, it records the limit and the way around it, so your next app knows it before it starts. That always happens on your machine, in `~/.claude/kinfind-qa`, so the skill fits itself to the way you work, and updates never overwrite it.

**And it can teach everyone else.** The first time you use it, it asks whether you'd like to share the general lessons with this repo, and says why: a bug one tester learned to catch then gets caught on everyone's products. If you say yes:

- It asks at most **once a week**, and never during a test. Usually that's right after it learned something worth sharing, at the next pause.
- It only offers general lessons, kinds of mistake, similar words, new test rules, platform tips (Android, Windows, …) and coverage gaps. Nothing about your products, and never your personal preferences.
- If the skill already has something you found, it sends a "me too" instead: only the skill's own text, counting how many testers met the same thing.
- It removes your product names and private words. It refuses to send anything that still looks private (email addresses, file paths, keys).
- **You see the exact text first.** Nothing is sent without your OK.
- It sends a pull request if the GitHub CLI is signed in (commits use your private GitHub no-reply address), or opens a pre-filled issue for you to submit.
- **What you get back:** once merged, your lesson is in every copy, your other machines and your team's too. The skill tells you when it's in, updates say what other testers shared, and the changelog names you only if you choose to be named.

Change your mind any time: ask Claude to "turn Kinfind sharing on" or "off" (`sweep.py share on|off`).

Sharing is a favour, not a condition. Even if you never share, let it keep learning: that's what makes it better for you.

## Contributing by hand

Pull requests and issues are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE)
