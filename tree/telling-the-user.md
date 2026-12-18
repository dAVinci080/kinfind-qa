# Telling the user

## Success > confirming
- **Every action that changes something says it worked, once, and only after it did.** *save, rename, send, delete, invite; *double click -> one message; failed on the server after showing success -> corrected; nothing changed -> says nothing false; a form that sends nothing must not say "sent".

## Failure > explaining
- **A failure says what happened, in plain words, and what to do next.** *no connection; *refused input; *not allowed; *already done or gone; limit reached; server down; no technical names, codes or raw errors.
- **"Try again" only appears when trying again can work.** *temporary failure -> retry button; permanent refusal (file type, permission, banned) -> a different instruction; limit -> when it resets.
- **What the user entered is still there after a failure.** *text; *chosen files; choices; scroll position.

## Waiting > showing
- **Anything slower than about a second shows that it is working.** *first load; *button pressed; upload with progress; long job that can be left and found again; never ends without an answer.
- **The indicator stops when the work stops.** *finished; *failed; cancelled; tab in background; offline.

## Blocking > explaining
- **A disabled or missing control says why.** *greyed-out button; plan or role needed; limit reached; works by keyboard and screen reader, not only on hover.
- **A message matches what is really allowed.** *"only the owner can" when admins can too; wrong limit in the text; promise the product doesn't keep.

## Warning > asking
- **Destructive or irreversible actions ask first and name what will be lost.** *delete, leave, discard, transfer; what stays; Cancel is the safe choice; asked once, not twice.
