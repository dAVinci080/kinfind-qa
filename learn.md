# Learning

Read when a testing mistake surfaces or a platform limit is hit, and when `mine` prints `UPDATE`, `UPDATED` or `MERGED`. `S` and `D` are as in SKILL.md. Sharing is in `share.md`, read only when sharing comes up.

| Command | Gives |
|---|---|
| `mine` | this person's own preferences, lessons and kinds of mistakes |
| `improve D '<json>'` · `review D` | record a testing mistake, or a platform limit with `platform` and `topic` (SKILL.md, Record a limit) · see which keep coming back |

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
| platform limit and the way around it, or a tip true only on one platform or tool | `tips/<platform>.md` in the personal folder, one line under its `## Topic`: `improve` with `platform` and `topic` writes it there; a tip close to one already there waits for `"replaces"` or `"different": true` (SKILL.md, Record a limit) |

**The personal folder is `~/.claude/kinfind-qa`** (or `KINFIND_HOME`; a `~/.claude/qa-sweep` from before the rename is used as it is, so nothing learned is lost). Never write into the skill's own files during a hunt: an update would overwrite them. Learning there is always on, whatever the user chose about sharing: it fits the skill to the way they work.
