# Original mistakes

Two bugs in far-apart places are relatives if the same mistake made them. Find the mistake, then hunt for it everywhere. **The hunt comes before guessing places:** searching finds what guessing can't, above all for looks, texts and settings.

Write the mistake as one of these plus a plain phrase. Mark it *guessed* until removing it makes the bug go away.

| Mistake | Sounds like | How to hunt for its relatives |
|---|---|---|
| **Missing here, present elsewhere** (most common) | "Every other page converts the photo first" | Find what the good places share: a helper, a check, a text entry, a style. List every place of that kind from the map. Subtract. What's left are suspects. |
| **Left over from before** | "The old blue is still here", "the last account's number shows" | Search the old value: colour, word, address, icon. For data: what is kept per browser that should be per account, and what isn't cleared on log out, close or retry. |
| **Two sources for one fact** | "The badge says 12, the list shows 9" | List every place that shows this fact. Compare them for the same item, side by side, with deleted and hidden items in it. |
| **Wrong promise between two parts** | "The page accepts it, the server refuses it" | Follow the thing from hand to hand. At each handover send every allowed kind, and check what the documentation promises. |
| **Checked on one side only** | "The button is hidden but the server allows it" | Ask the server directly: logged out, as another user, as a lower role, with a removed member's login. |
| **Stops too soon** | "Only the first 100 load" | Look for fixed numbers and first-page requests. Test each list with more items than that number. |
| **Cut short** | "I left and it was never saved" | Find everything delayed: undo countdowns, background sends, uploads, drafts. Leave, refresh, close and log out in the middle of each. |
| **Out of step** | "It flashes, then jumps back" | Find things drawn first and corrected after. Watch frame by frame on a slowed-down computer. |
| **Forgot who else must know** | "Others still see the old name" | For each change ask: the other tab, the other member, the person affected, the list, the badge, the email. |
| **Counted or listed differently** | "Deleted posts are still in the count" | Put a deleted, a hidden, a blocked and an expired item in, then look at every list, count and search. |
| **Built for one case** | "Fine in English on a fast laptop" | Change one habit at a time: language, long text, empty, many, slow, second account, other browser. |
| **Promised but not done** | "It says sent, but nothing was sent" | For each success message, check the result really exists: on the server, in the inbox, for the other person. |
| **Recorded only the expected failure** | "The log says HTTP 200 text/html and nothing else", "we need the phone to know" | For every failure path, ask what one report would need to explain an outcome nobody expected there. List every catch block, error message and unknown reply: does each record its causes, its same-moment signals and what the person saw next? |

When a bug fits none of these, describe it plainly and add a row once two unrelated bugs share it.
