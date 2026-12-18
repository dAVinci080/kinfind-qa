# Media


## Any file > Adding
- **Every way in follows the same rules**
  *file button; *drag and drop; *paste a screenshot; paste a copied web image; *phone photo library; *phone camera; phone Files/cloud folder; phone-to-computer handoff (QR or link); share from another app; import by URL; replace an existing file; same file through each way in -> same accept/refuse result and same quality (the file button and drag-drop have used different conversion paths in Safari)
- **The file is judged by what it really is, not by its name or label**
  *correct name and content; *HEIC with an empty type (reported in Chrome and Edge on Windows) -> still recognised; JPEG named .png -> works or clear refusal; *.heic name with JPEG inside; text file renamed .jpg -> refused; no extension -> judged by content; uppercase .JPG/.HEIC/.MOV -> same as lowercase; *.jfif (Windows can save web JPEGs this way) -> treated as JPG; .jpeg/.jpe/.pjpeg; double extension photo.jpg.exe -> refused; picker switched to "All files" -> still checked, because `accept` is only a hint; wrong type sent straight to the server -> refused there too
- **Any file name is safe**
  *spaces and brackets "photo (1).jpg"; *emoji; Arabic/Hebrew; Chinese/Japanese; *accents or Korean from a Mac (letters stored split) -> displays and matches normally; 255-character name -> shortened on screen, no layout break; only an extension ".jpg"; leading dot or trailing space; # % & ? + in name -> link still opens; quotes or HTML tags -> shown as plain text; slashes or ../ -> neutralised; *two different files with the same name -> both kept; name shown back matches what the user had
- **Size and count limits are exact and explained**
  just under limit -> accepted; exactly at limit; just over -> refused before the upload starts, stating the limit; far over (multi-GB) -> no freeze; zero bytes -> "file is empty"; maximum count; maximum + 1 -> clear choice, nothing dropped silently; combined total over limit; small file that grows after conversion -> limit explained against the right size; HEIC under limit but its JPG copy over it -> no surprise refusal
- **A damaged or hostile file never breaks the screen or the server**
  *half-downloaded file -> refused; cut-off JPEG (top half shows) -> one consistent result; damaged header; random bytes; password-protected file; tiny file that unpacks to enormous dimensions -> refused quickly (one common image library warns at about 89 MP and stops at about 179 MP); zip bomb; script hidden in SVG, HTML or metadata -> never runs; virus test file -> blocked where scanning exists; one bad file in a batch -> the good ones still finish
- **One action makes exactly one upload**
  *double-tap on Add or Post; *same file picked twice in a row -> picker responds the second time; same file twice in one batch -> product rule applied consistently; retry after timeout -> no duplicate; two tabs uploading at once; remove then re-add -> works
- **Order and mix are kept**
  *10 files where the first is the largest -> order is as picked, not as finished; reorder by drag; reorder while uploading; remove the middle one; photos + video together; *portrait + landscape + square together; allowed + refused types together; cover is the first item; order unchanged after save, edit and reopen
- **Progress is honest and the user stays in control**
  *progress moves; "processing" shown after 100%; cancel one; cancel all -> nothing left behind or counted; cancel at 99%; *close, Back or refresh mid-upload -> warning; *submit while uploading -> waits or blocks clearly; failure -> retry without re-picking; log out mid-upload -> file does not land in the next account
- **Interrupted uploads recover or fail clearly**
  *Wi-Fi drop for 5 s; offline for 5 min; Wi-Fi to mobile data; *phone locked or app switched (native apps commonly pause here; iPhone browser behaviour unverified); laptop sleep; *background tab on desktop (timers can slow to once a minute, animation frames stop) -> still finishes; sign-in expires mid-upload; server error on the last piece; resume -> file identical to the original; slow connection for 20 min -> no silent timeout; phone call during capture
- **Drafts and local storage fail gently**
  draft with media reopened next day; reopened after 8 days in Safari (site data can be cleared after 7 days without interaction); private window; disk or quota full -> clear message, typed text kept; draft whose file was deleted from the device; draft opened on another device
- **Permission problems are explained**
  *camera/mic denied -> how to allow it; denied once then allowed; "selected photos only" on phone; no camera present; camera used by another app; permission withdrawn mid-recording; cloud-only original that must download first; unplugged USB drive

## Any file > Viewing
- **What one person adds, everyone can see**
  *iPhone upload viewed in Windows Chrome; *same in Firefox; Android upload viewed in Mac Safari; computer upload viewed on phone; list thumbnail; full view; chat bubble; notification; link preview in other apps; email; search; old item from a year ago; logged-out viewer where allowed
- **Removed or restricted media is gone everywhere**
  *deleted item in an already-open list; direct file link after delete; copy in chat or repost; thumbnail cache; private item's file link opened logged out -> refused; account deleted; moderated item

## Photos > Adding
- **Every common photo format works or is refused with a clear reason**
  *JPG; *iPhone HEIC up to 24 MP; iPhone HEIC 48 MP; *iPhone "Most Compatible" JPG; *PNG screenshot (iPhone, Mac, Windows); HDR iPhone screenshot in HEIF; HDR Mac screenshot in HEIF (macOS 26 option); Android HEIC (a Samsung S25 owner reports it on by default; unverified officially); *Android Ultra HDR JPG; *WebP from the web; *WebP sticker from a chat app; AVIF; *GIF; SVG; TIFF (only Safari shows it); BMP; JPEG XL (support is new); ICO; iPhone ProRAW DNG, about 25 MB at 12 MP and 75 MB at 48 MP; camera RAW (CR3, NEF, ARW); camera .HIF 10-bit HEIF -> often fails even where phone HEIC works; PSD; PDF or video dropped into a photo slot -> refused
- **Special phone photos keep a correct still picture**
  *Live Photo (still + short video; pairing unverified) -> still shown, video never posted by surprise; *Android Motion Photo (video glued to the end of the image, name often ends MP.jpg [6b]) -> still shown, hidden video and sound not published unknowingly; *portrait with blur -> blur kept; burst -> chosen frame; panorama -> not refused or crushed; spatial photo (two pictures in one HEIC; secondary source) -> one normal picture; edited photo -> edited version used; long scrolling screenshot -> readable; photo straight from camera vs library -> same result
- **The photo stays the right way up**
  *portrait phone photo; phone upside down; landscape left; landscape right; *front-camera selfie; all 8 stored orientation values, including mirrored; HEIC with orientation; orientation kept after crop, compression and thumbnail; orientation not applied twice; same in list, full view and download (Safari has had orientation bugs when converting in the page)
- **Converting never changes how the photo looks**
  *HEIC to JPG; *transparent PNG to JPG -> chosen background, not black (browsers must fill with black by default); transparent WebP; *animated GIF/WebP/PNG/AVIF -> still moves, or user is told it becomes a still (page-side redraw keeps one frame); wide-colour iPhone photo -> no dull or neon shift; HDR photo -> not grey or blown out; CMYK JPG -> colours not inverted; 16-bit PNG; greyscale; indexed PNG; logo with sharp text -> no smudging; compress twice -> no visible loss; 1×1 pixel; 10,000×100 banner; *asked for WebP but browser returned PNG -> handled, size checked
- **Very large photos work on weak devices**
  12 MP; *24 MP; *48 MP; 50 MP; 200 MP Android; 20 large photos together; 48 MP on an older iPhone -> not blank (page drawing limit was about 16.7 MP, reported raised to about 67 MP in iOS 18); edge longer than 16,383 px saved as WebP -> handled (format limit); low-memory phone -> no page reload
- **Private details are not leaked**
  *GPS in JPG; GPS in HEIC; GPS in video; GPS after download or "original" link; device serial and owner name; embedded thumbnail still showing the uncropped picture; iPhone library photo with location on/off (picker option; live camera shots lose GPS); Android picker photo (location removed by default) vs *computer upload (location intact) -> product strips both; date taken kept only if the product needs it
- **The picker offers exactly what the product accepts**
  *HEIC selectable on iPhone when allowed; *site lists only JPG/PNG -> Safari converts HEIC to the first listed type; *site accepts any image -> newer iPhones hand over raw HEIC; site lists any image plus HEIC -> Safari 17 to early 2026 turned PNG/JPG into HEIC [5b]; HEIC greyed out on Windows; picker "Options" format setting changed (labels unverified); multi-select on/off; camera-only vs library choice

## Photos > Editing
- **What you see while editing is what gets saved**
  *each filter; *brightness, contrast, saturation; blur; *same edits in Safari (page filters are off by default there, so a filter can show in preview and vanish on save); crop + rotate + filter together; text; sticker; drawing; frame; 48 MP original; zoomed-in editing; dark theme -> no dark edge saved; compare saved pixels, not just the preview
- **Every control does what its icon and label say**
  *rotate left goes left; *rotate right goes right; rotate 4 times -> back to start, no quality loss; flip horizontal vs vertical; flip after rotate; straighten -> no empty corners; zoom slider; reset -> only what it says; slider at 0 -> no change; slider ends
- **Crop gives exactly the chosen area**
  *free crop; *1:1; *4:5; *9:16; *16:9; 3:4; original ratio; round avatar; ratio changed after rotate; drag past the edge; smallest crop; crop a tiny image; crop then undo -> full picture back; chosen ratio is the output ratio to the pixel; different crop per photo in a set
- **Text and overlays survive exactly**
  *font; *emoji; line breaks; right-to-left text; Chinese/Japanese; accents; very long text -> wraps or stops; empty text box -> not saved; text near edges -> not cut; layer order; resized, rotated; white on white; same position and size after export
- **Nothing is lost without asking**
  *undo; redo; undo past the start; undo after reset; *cancel with changes -> asks; cancel without changes -> no question; *Escape, outside click, browser Back; switch to next photo -> edits kept; close tab; *reopen and edit again -> starts from the last state or clearly from the original; original recoverable where promised; save twice -> no repeated quality loss
- **Browser-side editing accepts every photo that uploading accepts**
  *HEIC in Safari (seen to display, then fail on save in one large editor); *HEIC in Chrome/Firefox (cannot display it) -> converted first; AVIF; animated GIF -> warning before flattening; transparent PNG; photo already on the server; AI-edited result edited again

## Photos > Viewing
- **Photos display correctly at every size and shape**
  *portrait; *landscape; *square; panorama; tall screenshot; tiny image -> not blown up blurry; transparent image on light and dark; high-density screen -> sharp; pinch and scroll zoom; next/previous; loading placeholder -> stops when loaded; failed image -> placeholder, not endless pulse; animated image -> plays and loops; reduced-motion setting; alt text

## Photos > Exporting and downloading
- **A downloaded photo opens anywhere and matches the screen**
  *right format and extension; opens on Windows, Mac, iPhone, Android; full resolution unless told otherwise; edits included; transparency kept for PNG; sensible name; *iPhone saves to Photos or Files; print size; watermark rule; several at once -> all arrive, unique names

## Videos > Adding
- **Every common video format plays for everyone afterwards**
  *iPhone MOV, HEVC; *iPhone MOV, HDR Dolby Vision (iPhone 12 and later); iPhone "Most Compatible" H.264; *Android MP4 H.264; Android MP4 HEVC; HDR10+ Android; AV1 MP4; iPhone ProRes MOV -> accepted and converted, or size refusal; spatial video (MV-HEVC) -> plays flat; *iPhone screen recording; iPhone HDR screen recording; *Windows screen recording MP4; Mac screen recording MOV; *chat-app MP4; WebM; MKV; AVI; 3GP; camera MTS; *browser recording, WebM or MP4 depending on browser; animated GIF as video; audio-only MP4 -> not a black video by surprise
- **The picture keeps its shape, direction and colour**
  *portrait 9:16 -> not squeezed or sideways (phones may store it sideways plus a turn instruction); landscape; upside down; square; 4:3; 21:9; odd sizes such as 1081×607 (a common encoder refuses odd numbers) -> still converts; 10-bit HDR -> not washed out; 10-bit H.264 -> converted to 8-bit (some browsers fail); dark scene -> no blocks; browser recording in older Safari -> not turned 90°
- **Sound and picture stay together from start to end**
  *variable frame rate phone clip, check at the end too (reports of drift, even after conversion); no audio track -> accepted; silent track; mono; 5.1; two audio tracks; 44.1 and 48 kHz; spatial audio from a newer iPhone -> audible everywhere; audio longer than video; 24, 25, 30, 60 fps; 120/240 fps slow motion -> intended speed; time-lapse
- **Length, resolution and size limits are clear**
  under 1 s; 1 frame; *15 s; *60 s; exactly at limit; 1 s over -> trim offered or clear refusal; 2 h; *1080p; *4K; 8K; 144p; very high bitrate; limit shown before upload
- **Processing always ends in a clear state**
  *several converted at once; conversion fails -> user told, not stuck; publish while processing; delete while processing; leave and return; cover frame available; cover is not black; own cover chosen; empty output file -> treated as failure

## Videos > Recording in the app
- **A recording made in the app is a normal file afterwards**
  *record and play back; *recording in Chrome (older or chunked files lack a length and cannot be skipped through) -> length shown, seeking works; Firefox; Safari; rotate phone mid-recording; switch camera; incoming call; pause/resume; stop at once; maximum length; unplug microphone; share screen without sound; selfie mirrored or not -> consistent

## Videos > Editing
- **Cuts land where the user put them**
  *trim start; *trim end; both; split in the middle; delete the middle; trim to minimum; cut between keyframes -> frame-accurate (quick copy-style cutting starts at an earlier point); play across a cut -> no flash or click; variable frame rate source; trim then undo; stated length equals exported length
- **The export matches the preview**
  *captions; *music and original volume; mute; filters; transitions; overlays with timing; speed change and pitch; *9:16, 1:1, 16:9 preset -> black bars or crop as shown; photo + video mix; 30 clips; chosen resolution and fps are real; HDR + SDR clips mixed; fonts same as preview; export in every browser engine
- **Long edits are never lost**
  *autosave; undo/redo across many steps; crash and reopen; *cancel export; export in a background tab; export twice; source file missing; project on two devices; discard prompt; low disk or memory -> clear message

## Videos > Playing
- **Video plays, or says why it cannot**
  *HEVC in Chrome, Edge, Firefox (partial: depends on device) -> fallback copy; HEVC in Firefox on Windows (hardware only unless an extension is installed); AV1 in Safari (needs newer Apple hardware); MOV in Firefox (not guaranteed); picture black while sound plays -> failure; server copy fails -> message and retry; slow network -> buffers, then continues
- **Autoplay respects the rules of every browser**
  *muted autoplay -> plays; *sound before any tap -> usually blocked, play button shown; iPhone without inline setting -> opens full screen; Low Power Mode (unverified) -> play button shown; scrolled away -> pauses; *two videos -> only one has sound; unmute choice remembered; background tab; data saver; call or other audio starts
- **Player controls do what they say**
  *play/pause; *seek; seek to the end; mute; volume; *full screen and back -> same position; rotate in full screen; speed; captions; picture-in-picture; keyboard; loop; time shown is right; lock-screen controls

## Videos > Exporting and downloading
- **An exported video works in other apps**
  *opens in phone gallery; *uploads to other social apps; plays in Windows and Mac default players; plays before fully downloaded; right length, shape and sound; cancel export; file name; quality choice changes the result; watermark rule; no location data

## Audio > Adding and recording
- **Every common audio format works or is refused clearly**
  *MP3; *M4A (AAC); *WAV; *chat voice note OGG Opus; *iPhone voice memo M4A; newer iPhone .qta memo -> accepted, or refusal suggests exporting; AAC; AMR; FLAC; Apple Lossless (Safari only); AIFF; WMA; OGG Vorbis; WebM audio; MIDI -> refused; video given as audio; MP3 with cover art; variable bitrate MP3 -> right length; 24-bit/96 kHz WAV; protected file -> refused; browser-recorded voice in one browser -> plays in all others
- **Voice notes are captured whole**
  *short; under 1 s -> discarded or kept clearly; at maximum; cancel gesture; lock recording; phone locked; Bluetooth headset; headset disconnect; mic denied; silence; background music playing; first and last word not cut

## Audio > Editing
- **Trim, volume and mix come out as heard**
  *trim; fade; loop without gap (AAC adds hidden padding); *music under voice; volume at 0 and max -> no distortion; track longer or shorter than video; start offset; mono to both ears; undo; replace track

## Audio > Playing
- **Sound plays everywhere with the right length**
  *OGG Opus in Safari (patchy; wrong length reported) -> M4A/MP3 copy served; Vorbis in Safari; *one sound at a time; seek; speed; waveform matches; continues with screen locked if promised; silent switch on iPhone (unverified); output switched to headphones; played state saved

## Audio > Exporting and downloading
- **Downloaded audio is complete and labelled**
  *MP3/M4A opens on phone and computer; title and artist; full length; no clipping; licence or no-download rule enforced at the link too

## Documents and other files > Adding
- **Every allowed document type works; the rest are refused clearly**
  *PDF; *DOCX; *XLSX; *PPTX; DOC/XLS/PPT; *TXT; *CSV; RTF; ODT; Pages/Numbers/Keynote; *phone-scanned PDF; *ZIP; HTML; SVG; EXE/APK -> refused; DOCM with macros -> refused or warned; design files (AI, PSD, STL); calendar/contact; EPUB; JSON; subtitle SRT/VTT; font file; folder dropped -> explained; cloud shortcut file (not the real document) -> explained
- **The content arrives unchanged**
  password-protected PDF; password-protected Office file; 1,000-page PDF; PDF with form or signature -> still valid; scanned PDF without text; right-to-left text; missing fonts; *CSV with accents; CSV with commas, quotes, line breaks; semicolon CSV; leading zeros and long numbers kept; formula in a CSV cell -> not run on export; empty document; mixed page sizes; checksum same after download

## Documents and other files > Viewing
- **Preview is safe and has a fallback**
  *PDF on desktop; *PDF on phone; rotated page; no preview -> icon, name, size, download; links inside; scripts in SVG/HTML/PDF never run; search inside; zoom; page count

## Documents and other files > Exporting and downloading
- **A downloaded or generated document opens correctly**
  *right name and extension; non-English name; opens on phone; generated PDF -> fonts and page breaks; generated CSV -> accents right in spreadsheet apps; expired link -> explained; no permission -> refused; many files -> ZIP complete

## Conditions that matter

- **Engines:** Chrome/Edge; Firefox; Safari on Mac; Safari on iPhone; Android Chrome; Samsung Internet; browsers inside social apps. Test Safari on a real Apple device where codecs matter: a test-tool WebKit build may not match it (unverified).
- **Codec support:** device with and without HEVC hardware; with and without AV1 hardware.
- **Systems:** Windows with and without HEVC extension; macOS; Linux; current and two-years-old iOS and Android.
- **Devices:** newest phone; 4-year-old low-memory phone; tablet; laptop; HDR and wide-colour screen; ordinary screen.
- **Connection:** fast; slow mobile; high delay; drops; offline; VPN; metered.
- **Way in:** see first family; also signed in, guest, shared link, second account.
- **State:** light/dark; 200% zoom; right-to-left; long-word language; reduced motion; low battery; nearly full disk; private window; background tab.
- **Viewer is not uploader:** always check the result on a different engine and system from the one that uploaded.

### Minimum quick set (12 files)
iPhone HEIC portrait with GPS; 48 MP HEIC; transparent PNG; animated GIF; WebP; Android Motion Photo JPG; .jfif; iPhone HDR HEVC MOV portrait; MP4 without sound; OGG voice note; zero-byte JPG; text file renamed .jpg.


