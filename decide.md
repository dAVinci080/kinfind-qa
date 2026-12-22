# Asking the user to decide

Read when a possible bug needs the user's decision, when `pending` shows something waiting, or when the user wraps up. `S` and `D` are as in SKILL.md.

| Command | Gives |
|---|---|
| `decide D '<json>'` · `pending D end` | save a question for the user or its answer · what still waits (`end`, `due`, `all`) |

Every possible bug needs the user's decision before it's recorded. Use the question pop-up (`AskUserQuestion`) exactly where you would otherwise write "Should I add this to the checks?" in the chat, so the user clicks instead of typing. Offers of a next step go in the pop-up too, marked as offers (see "Questions and offers" in SKILL.md). Advice and trade-offs stay in the normal message. Save each question first with `decide`, so nothing depends on the conversation surviving.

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

**A question must stand alone.** The user may see only the pop-up, between other sessions: where it came from, what happens, where (product, copy, branch or device), how often, what was not checked. Name the items it's about. Say why it's asked, what each answer will lead to, what the person gets by choosing it and what they miss by not (see "Questions and offers" in SKILL.md). Suggest one only when the facts support it.

**Don't interrupt.** Collect questions and ask up to 4 together at a natural stop: after a hunt, before a hand-over, when the user wraps up. Never in the middle of a test.

**Working it out** is a conversation, not a delay:
1. Say what makes it unclear: who is responsible, what was intended, how many users meet it, or which rule applies.
2. Check whether the user already gave a rule for this. If so, apply it and ask only about what it doesn't settle.
3. Gather the missing facts, then split the question into smaller ones, each with its own answer.
4. When the user pushes back, test their point instead of defending the first view. Add what was learned as `evidence`.
5. End with a decision **and a rule** in their words, so the next similar case is settled without asking.

**Waiting is not forgetting.** At the start of a session on a product, and after every hunt, run `pending D due`. When any other work touches a waiting item (another browser, production, a related ticket or code change), add it with `decide` as evidence. That marks it as news. Bring an item back on news, or after 30 days. Never ask again with nothing new before that.

**When the user wraps up** ("anything else?", "that's all", "done for today"), run `pending D end` and show those questions again.
