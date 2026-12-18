# Loading and lists


## Page > opening
- **Something useful appears quickly and does not jump.** *first visit; *repeat visit; *image space reserved; late banner; skeleton same size as the real content; skeleton never stays for ever; below 10 seconds or show progress.
- **Each state looks different from the others.** *loading; *empty → says so and what to do next; *error → says so with retry; *no search match; not allowed; offline. "Empty" must never appear while loading or after an error.

## List > scrolling
- **Every item shows once, in the stated order, to the very end.** *0, 1, one page, one page plus one, many; *item added while scrolling; *item deleted while scrolling; same timestamp; end is marked; total equals what can be reached; hidden or blocked items leave no short page or false end.
- **You never lose your place.** *open an item, go back; *new items arrive above; *older items load above; *delete an item; image loads above; refresh; footer still reachable with endless scroll.

## Content > staying fresh
- **What you see is true now, or says it is old.** *after your own edit; *after returning to a tab left open; *back button; after deploy with old page open; cached item since deleted.
- **A failed load can be recovered without reloading everything.** *retry works; *page two fails, page one stays; one broken item does not blank the list; connection returns → recovers.

## List > finding
- **Search finds what is there and only that.** *exact; *part of a word; *no match; *capitals; accents; special characters; very long; slow answer to an old query never replaces the new one; new, renamed and deleted items; private items never listed.
- **Filters and sorting do what they say and stay put.** *one filter; *two together; *clear; *open an item and go back; sort numbers, dates, accents; filter then load more; count matches; shared link keeps the filter.
