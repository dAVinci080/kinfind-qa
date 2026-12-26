# Outside services

What a site or service you don't own won't let you count on, the way around it, and testing tips. Read when planning, building or testing anything that talks to one; look up what you need with `find outside services <words>`. One line each, under its topic.

## It changes without notice
- **Limit:** it can change what it sends and what it accepts, without notice. **Way around:** check the shape of what you read, and keep the server's refusal text when a send is refused (any non-2xx), so the user sees why. Checking only what you read misses a changed send format.
- **Limit:** a changed address or field name normally needs a new build. **Way around:** keep addresses and field names in settings. If fixes come from outside, sign them, accept only newer ones, check them against a live read before using them, and never let a fix change which site the app talks to.

## Telling failures apart
- **Limit:** one failure can mean many things. **Way around:** tell them apart: 401 = signed out; 200 with a web page instead of data = something else (a page some people see only on some days, maintenance, a security check); 409 = refused as it stands (stale values, already done); 5xx = their problem. Each gets its own message.
- **Limit:** behind Cloudflare, the word "challenge" is in every HTML page (its bot script), so it doesn't mean the request was blocked. **Way around:** judge a block by the page title and the `cf-mitigated` header, not by that word. Proven: 22 Dec 2026 (word found in a normal front page); the header (lead).

## Testing tricks
- Test against a local fake of the service with switchable versions (renamed fields, moved path, new send format, HTML page, 401), and make the first check prove the app really reached the fake.

## Addresses people paste
- **Limit:** an address copied from a browser on a single-page site carries the site's own `#page` part (the site writes it into the address bar itself), and nothing after `#` is ever sent, so every request lands on the front page. **Way around:** keep only scheme + host of any entered address (and repair saved ones on update), tell the user what was dropped, log the full saved address, and test with addresses pasted from a real browser. Proven: 22 Dec 2026, from a user's log (every data read and script download came back at the front page's exact size).
