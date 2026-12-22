# Lessons

How to judge and report, true on any product. One line each, newest last.

Personal taste (ticket style, who decides what) belongs in your own `preferences.md`, and new lessons in your own `lessons.md`. `sweep.py mine` shows both.

- Open things the way a user would: from a list, a button, a notification. A direct link or a refresh is a different way in, and a bug seen only there is a smaller bug.
- Judge by what people can see. Two nearly identical blues in different code are a cleanup note, not a bug.
- If every other place does it right, the odd one out is the one to fix, whatever the other side could also do.
- Run a control before blaming something: the same test with one thing changed. If the control fails too, the test is wrong.
- Use real files from real devices. Generated ones can fail for their own reasons.
- Say what was tested and what wasn't. "The code should handle it" is not a test.
- When the user says it looks worse than you measured, they're usually seeing something you didn't test. Ask how they get there, and try a slower computer.
- Prove a cause by removing it. If the problem stays, it wasn't the cause.
- Check the message too: "Please try again" is wrong when trying again can never work.
- A card marked done is no longer read by anyone. A leftover needs an open ticket.
- Priority is what users meet. Code-only or dormant findings go in their own section at the end, never mixed with real ones.
- Before reporting, compare with the design file and look at the error monitor for the time of the run.
- Check that each control does what its icon and label promise, not only that it does something.
- Check the history first: was it tested, reported, parked or declared by design before? Say so, and don't report it again as new.
- Pick test data by the ids this run created, never by name. Other people and sessions use the same names.
- Delete what you create, keep a list of it, and save the login of every test account you make.
- Keep the user's private constraints out of the deliverable. Use them, don't write them down there.
- Save progress where it survives: results and a resume note in the project, never only in a temporary folder.
- Compare the place that broke with its siblings before naming who must fix it.
- List every item of the kind, then subtract the good ones. A search for bad ones alone misses some.
- Test the whole use of a screen: open, scroll, load more, leave, come back. Not only its first seconds.
- Before calling something missing or undecided, look at open pull requests and unmerged branches too.
- Before writing a ticket, search chat, tickets, docs and earlier test runs for the feature, and ask the server whether the missing part exists.
- When a testing step keeps getting skipped, make the script refuse to go on without it, instead of only writing it down.
- Before reporting that nothing was shown, look at the screenshot: a product can answer with a toast, a banner, a note next to the field or a changed button.
- Before saying what the code does, read that part of the current code; a note, a ticket or an earlier answer is not proof.
- Before deleting test data, check the result where the other person sees it: their screen, their inbox, the shared list.
- Anything the user points to as looking wrong, in sketches and mock-ups too, is a bug: run the quick sweep in the same turn as the fix, not at the end.
- In any automated or repeated test, confirm every trigger had its effect through an independent signal (server log, device log, saved result) before the next round, and stop the run early when a round shows no effect.
- Before asking anyone to start a live test, confirm every recorder, log and screen capture is really capturing: read its output a few seconds in.
- Before relying on a check that gates a destructive step or a verdict, dry-run it once: confirm it can pass and fail for the right reason.
- Read a tool's actual output, not only its exit code, before saying why it failed.
- In any scenario runner, make the baseline a hard gate: abort the run unless the baseline proves the product reached the test environment (server saw the request and the app logged success).
- Before testing a follow-up behaviour (snooze, retry, timeout), make the real precondition true (e.g. a genuinely expired sign-in in the sandbox), and assert it in the run before waiting.
- Act on the exact items the user approved, by id; never reselect by kind or name, because another session may have added items in the meantime.
- Never hand-edit an app's saved data in a test: add a debug-only test command that builds the record inside the app. If raw editing is unavoidable, check every value first and re-run the safety gate (still pointing at the test server?) right after.
- End every alert a check started (or confirm none is active) before the next check, and assert it from the notification list, not from memory.
- Before using a date, schedule or per-person setting as evidence, confirm it for that person (ask or read it from the product); never infer it from the country's usual week or a default.
- Design diagnostics for the unknown: for every failure record its neighbours (other signals at the same moment), ancestors (device, OS, OEM, network, account and site state that could cause it) and successors (what the user saw and did next), enough to answer what did the person see and why without the device.
- Make test states with debug-only hooks inside the app (preview an alert, simulate a setting, point at a fake server) instead of hand-editing saved data, and check that the release build has none of them.
- Before a test that changes saved data, back it up, and restore it exactly afterwards.
- Check that turning a scheduled job off cancels the real trigger (the system alarm or job), not just a flag in the app.
