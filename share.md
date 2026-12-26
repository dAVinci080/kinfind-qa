# Sharing what it learned

Read when `improve` prints `SHARE-OFFER`, when `mine` prints `SHARING`, or when the user asks about sharing. `S` and `D` are as in SKILL.md.

| Command | Gives |
|---|---|
| `share on\|off\|later\|asked\|status` · `share credit github\|anonymous` | the user's sharing choice · whether the changelog names them |
| `contribute list\|preview\|send\|private <id>` · `contribute confirm <key>` | offer what was learned to the main skill (below) · maintainer: count a "me too" |

Everyone's copy gets better when general lessons come back to the main skill. Sharing is never required, but suggest it, and say why.

- **Every share question carries the pitch,** short and in plain words. **What goes:** general lessons, kinds of mistake, similar words, test rules, platform tips, coverage gaps; nothing about a product. **Why:** a bug one tester learned to catch then gets caught on everyone's products. **What they get:** once merged it's in every copy (their other machines and their team's too), updates bring back what other testers shared, and the changelog names them if they want. **Their control:** the exact text first, private words removed, nothing sent without their OK, stop any time. The script prints it with the asks, plus a 30-day count when the changelog has one. Never add numbers of your own, never press, never ask more often than the script says.
- **First use:** `mine` says when the user hasn't chosen yet. Ask once, with the pop-up, at a natural stop. Run `share on`, `share off` or `share later` with the answer.
- **At the lesson moment:** `improve` prints `SHARE-OFFER` when it saved a general lesson and the weekly limit allows an ask. Don't stop the test for it. At the next natural stop, ask with the pop-up whether to include it in this week's share (if sharing isn't chosen yet, ask the first-use question, with this lesson as the example), then run `share asked`, so `mine` won't ask again that week.
- **The weekly ask:** when `mine` says things are waiting, ask once at a natural stop, never during a test, and run `share asked`. "Later" is `share later`, "Stop asking" is `share off`. Never ask more than `mine` says.
- **What goes:** general lessons, kinds of mistake, similar words, tree rules and platform tips (limits and ways around them included) from the personal folder become a pull request, each tip under its topic; open gaps become an issue. Nothing about a product, and never `preferences.md`.
- **How:** `contribute preview` replaces product names and private words, and blocks anything that still looks private (addresses, paths, keys) or has no evidence. Every lesson needs one line on what went wrong in a real test; `improve` saves it. Reword with `preview '{"text": {id: ...}, "evidence": {id: ...}, "skip": [id]}'`. **Show the user the exact text,** and run `contribute send` only after their OK. It sends that saved text and nothing else: a pull request through the GitHub CLI when it's signed in (commits use the private no-reply address), otherwise a pre-filled issue in the browser that the user submits. A pre-filled issue holds whole items up to the form's limit; pass on its line about how many stay waiting, and run `contribute send` again after the user submits. **When it prints `Not sent:`,** tell the user the step and GitHub's words it gives: nothing was marked sent and the text is kept, so `contribute send` again after the cause is fixed (within a day) finishes it, on the same branch.
- **"Me too":** what the main skill already has isn't dropped. The preview lists it under **Confirms**: it carries only the skill's own text and its key, nothing new from the user, and counts how many testers met the same thing.
- **Credit:** when the preview prints `CREDIT not chosen yet`, ask once, in the same pop-up as the OK: name them in the changelog (`share credit github`, "Learned from @login") or not (`share credit anonymous`, "a tester"). Until they choose, nobody is named. Say that the pull request shows their GitHub account either way.
- **What came of it:** `mine` prints `MERGED` once when something the user sent is now in the skill for everyone, and `UPDATE` or `UPDATED` with what an update brings from testers, counted from the changelog. Pass each on in one line.
- `contribute private <id>` keeps something on this machine for good.
- **Maintainer, when merging:** a pull request updates `confirmations.json` by itself. For a confirmation that came as an issue, run `contribute confirm <key>` and add the CHANGELOG line. At 2 confirmations an item loses its "(lead)" label. `find` and `show` say "confirmed by N testers".

Record these above all:
- the user corrects a finding, a cause or a priority
- a bug turns up that an earlier hunt should have found (**why** = which step missed it)
- a finding turns out wrong, dormant or not worth reporting

Run `review` at the start of a full hunt. When one reason appears three times, change the method, not just the entry. What one product teaches in general terms reaches this person's other products through the personal folder; private details never leave the product's folder (`private-words.txt` there blocks them).
