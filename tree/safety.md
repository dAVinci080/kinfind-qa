# Safety


## Data > reaching someone else's
- **The server checks permission every time, for every item.** *other user's ID to read, change, delete; logged out; lower role on admin action; ID inside a list, file, export or live channel; after role removed; extra field sent (`role`, `price`, `owner`) → ignored.
- **Answers contain only what the screen needs.** *another profile; *private email or phone; password or token; hidden or deleted items; error with technical detail; picture location data; public file address for a private file.

## Input > attacking
- **User text is never run as code.** *`<b>test</b>`, `'`, `"`; script in name, title, file name, link, profile; `javascript:` link; where shown: page, attribute, email, notification, admin screen, PDF; template marks `{{7*7}}`; address fetch to an internal host.
- **An uploaded file can only be what is allowed.** *wrong type; *too big; *renamed extension; double extension; false declared type; path in name; SVG with script; archive bomb; not logged in.

## Action > abusing
- **Costly or annoying actions have a limit that normal people never meet.** *normal heavy use → fine; send codes; sign up; AI or paid calls; search; export; limit is per person, not shared by an office; message says when to retry.
- **Steps and limits cannot be skipped.** jump to last step; repeat a one-time step; change price or amount; use coupon many times; two requests at the same instant.
- **Nobody can find out who has an account.** log in; sign up; reset; invite; compare message, status and time.

## Session and secret > protecting
- **Secrets stay out of reach.** keys in page code; token in address; in shared links; secure cookie flags; change email or password needs proof; redirect only to own sites.

## Privacy > choosing
- **Consent is free, remembered, and as easy to withdraw as to give.** *reject; *accept; *change later; nothing optional before choice; remembered next visit; unsubscribe works.
- **A person can get and remove their data.** request copy → answer within one month (EU, can be extended by two); deletion reaches search, backups policy and partners.

## Content > keeping within rules
- **Bad content is stopped the same way at every door, and good content is not.** *plain breach; *harmless borderline; each way in: new, edit, import, reply, name, picture; misspelling; another language; report → confirmed and handled; check service down → known behaviour; blocked person cannot reach you by another path.
