# Forms and text input


## Text field > typing
- **The limit is clear, the same everywhere, and nothing is cut silently.** *empty; *one character; *exactly the limit; *limit plus one; far over (names over 255, text areas over 5,000); paste over the limit; emoji at the limit; edit an old text that is over a new limit; counter agrees with server.
- **What you type is what everyone sees.** *emoji; *line breaks; *links; *quotes, `&`, `<b>` → shown as text; joined emoji (family, flags, skin tone); right-to-left, and mixed with English; spaces at start and end; only spaces → counts as empty; the words `null` or `0`.
- **Long content never breaks the layout.** *long word with no spaces; *long link; many lines; long text in buttons, tabs, cards, titles and notifications.
- **Paste and autofill count as typing.** *paste plain; *paste formatted → clean; *browser autofill; cut, undo, redo; paste an image into a text box.
- **Every field says what goes in it, and keeps saying it while you type.** *label still visible after typing (placeholder is not a label); *format shown for dates, phones, codes; required fields marked in words.

## Field > getting it checked
- **A mistake is shown next to the field, in words, and nothing is lost.** *required field empty; *several mistakes at once; *fix one → its message goes; *other fields keep their values; error named in text, not by colour alone; error below the fold → brought into view; server refuses what the page allowed.
- **Numbers are read as the person meant.** *0; *negative; *decimal; comma as decimal mark; thousands separators; leading zeros; very large; letters; scroll wheel over the field does not change it; rounding shown equals rounding saved.
- **A date means the same moment for everyone.** *today; *past and future; *viewer in another time zone; *around midnight; clock-change day (23 or 25 hours); 29 February; 31st plus one month; year end; half-hour zones; day/month order; wrong device clock; birthday does not shift a day.
- **Contact details are accepted in any valid form.** *new domain endings; *plus-address; *phone with +, spaces, brackets; long address.

## Form > sending
- **One intent makes one result.** *double click; *Enter plus click; *slow connection, click again; refresh after sending; back, then send again; two tabs; retry after a timeout that had in fact worked; button shows it is busy.
- **Enter does what people expect there.** *single-line → sends; *multi-line → as labelled; Shift+Enter; Enter to accept a Japanese or Chinese suggestion → must not send.
- **Half-written work survives.** *close by mistake; *refresh; *go back; *Cancel or close on a half-made creation warns that the changes will be discarded and offers Discard / Save as draft / Keep editing (never thrown away silently; a saved draft says where it is); session expired; crash; switch account → draft not shown to the next person; draft cleared after sending.
- **Nobody is asked twice for the same thing.** *returning to an earlier step; *same address for billing and delivery; details kept after an error. WCAG 3.3.7, level A.

## Choice control > picking
- **The choice shown is the choice saved.** *default; *change and reopen; *none; all; dependent lists (country, then city); cancel keeps the old value.
