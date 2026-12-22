# Contributing

Most contributions arrive by themselves: the skill offers its users' general lessons back here, after they approve the text. This page is for anything you'd like to send by hand, and for how contributions are judged.

## What belongs here

| Kind | File | Shape |
|---|---|---|
| A lesson on how to test or report | `lessons.md` | `- One sentence, an instruction, true on any product.` |
| A kind of original mistake | `mistakes.md` | One table row: name, what it sounds like, how to hunt for its relatives |
| Words that mean the same | `words.md` | `- word, word, word` |
| A rule or variation | `tree/<area>.md` or `packs/<type>.md` | `- **Rule that must always be true.** *common variation; variation` under `## Thing > Action` |
| A platform limit and the way around it, or a tip true only on one platform or tool | `tips/<platform>.md` | One line under its `## Topic`: `- **Limit:** … **Way around:** … Proven: <OS/device>.` (or `(lead)` when it comes from research), or `- One sentence.` |
| Something the skill doesn't cover | an issue | One line: what kind of product or problem, and what was missing |

## The bar

1. **It came from a real test.** Say in one line what went wrong. A lesson nobody needed yet is a guess.
2. **It's general.** No product names, customers, people, addresses, paths or keys. "The upload page" is fine; "Acme's upload page" isn't.
3. **It's new.** Search first: `python scripts/sweep.py find <words>`. If it's already there, it's a confirmation, not a new line (below).
4. **Plain words.** Short sentences, no jargon where an everyday word works, written as an instruction.
5. **A CHANGELOG line** under today's date (the skill adds it for you): `- Learned from @login: 2 lessons and 1 tip.`, or `a tester` instead of `@login` when the contributor chose no name. The update notices count these lines, so keep the shape.

Every pull request runs `scripts/check_repo.py`: file formats, a privacy scan, a duplicate check, and the script's own self-test. Only the maintainer merges.

## Confirmations ("me too")

When a tester finds something the skill already has, the skill sends a confirmation instead of dropping it. It carries only the item's key and the skill's own text. `confirmations.json` counts them:

```json
"items": {"275be85da2": {"count": 2, "file": "tips/windows.md", "text": "…", "last": "2026-12-19"}}
```

The key comes from `item_key()` in `scripts/share.py`. A pull request updates the file by itself. For a confirmation that arrived as an issue, run `python scripts/sweep.py contribute confirm <key>` and add the CHANGELOG line. At 2 confirmations an item loses its "(lead)" label. If you reword a confirmed item, move its count to the new key: `check_repo.py` fails while a key points at nothing.

## Changing the method or the script

Open an issue first and describe the problem. Changes to `SKILL.md` or `scripts/` change how everyone tests, so they need a reason from real use. The script stays standard-library Python.
