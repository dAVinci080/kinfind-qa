# Sources

Where the rules came from. Not needed while testing.

## General rules

Opened 2026-12-17 unless marked "search excerpt".

- **S1** https://pages.nist.gov/800-63-4/sp800-63b.html : NIST SP 800-63B-4: password length, no mix rule, no scheduled change, paste, 10-minute codes, 100 tries. It also bars email as an out-of-band log-in factor and restricts SMS. Written for US government services; a benchmark elsewhere.
- **S2** https://www.w3.org/TR/WCAG22/ : WCAG 2.2 (edition dated 12 December 2024): contrast, reflow, spacing, target size, dragging, focus, status messages, log in. Label in Name: https://www.w3.org/WAI/WCAG22/Understanding/label-in-name.html
- **S3** https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/ : dialog keyboard and focus rules.
- **S4** https://api-security.owasp.org/editions/2023/en/0x11-t10 : OWASP API Security Top 10, 2023. Also https://top10.owasp.org/2025 (Top 10:2025; access control is first), https://asvs.owasp.org/ (ASVS 5.0.0, 30 May 2025), https://wstg.owasp.org/v4.2/4-Web_Application_Security_Testing (WSTG 4.2 test list), and https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html (where text can run as code).
- **S5** https://docs.stripe.com/testing : declines, bank checks, disputes, late refunds. Plan states: https://docs.stripe.com/billing/subscriptions/overview . Safe retries: https://docs.stripe.com/api/idempotent_requests . One provider's behaviour; others differ.
- **S6** https://docs.stripe.com/currencies : zero-decimal currencies, minimum charges, rounding.
- **S7** https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html : same message and timing, lockout, proof before changes.
- **S8** https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html : reset rules.
- **S9** https://cheatsheetseries.owasp.org/cheatsheets/Multifactor_Authentication_Cheat_Sheet.html : one-time codes, recovery, changing factors.
- **S10** https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html : server-side log out, new session after changes, cookie flags.
- **S11** https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html : upload bypasses. Formula cells: https://community.owasp.org/attacks/CSV_Injection
- **S12** https://web.dev/articles/vitals : good limits and 75th percentile. "Poor" limits from search excerpts of https://web.dev/articles/inp , https://web.dev/articles/optimize-lcp and https://web.dev/articles/optimize-cwv-business . Layout shift causes: https://web.dev/articles/optimize-cls . Back button after log out: https://web.dev/articles/bfcache
- **S13** https://www.nngroup.com/articles/response-times-3-important-limits/ : 0.1, 1 and 10 seconds.
- **S14** https://baymard.com/lists/cart-abandonment-rate : reasons for leaving checkout (excludes "just browsing"; page gives no sample size or year for them).
- **S15** https://www.nngroup.com/articles/infinite-scrolling-tips/ : lost place, unreachable footer.
- **S16** https://www.ministryoftesting.com/articles/test-heuristics-cheat-sheet : Hendrickson, Lyndsay and Emery cheat sheet. Page refused automated reading; only search excerpts seen. Read by hand before quoting.
- **S17** https://www.kalzumeus.com/2010/06/17/falsehoods-programmers-believe-about-names/ : names.
- **S18** https://gist.github.com/timvisee/fcda9bbdff88d45cc9061606b4b923ca : time (community list, not a standard).
- **S19** https://www.w3.org/International/articles/article-text-size : text growth. Plural forms: https://www.unicode.org/cldr/charts/latest/supplemental/language_plural_rules.html
- **S20** https://gdpr-info.eu/art-7-gdpr/ and https://gdpr-info.eu/art-12-gdpr/ : withdrawing consent, one-month answer. EU law only.
- **S21** https://www.istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf : risk level, limits, groups, clustering, tests wearing out, sessions.
- **S22** https://developsense.com/htsm : Heuristic Test Strategy Model 6.0. Version 6.3 (December 2024) exists (search excerpt; not read): https://www.satisfice.com/download/heuristic-test-strategy-model.
- **S23** https://infinum.com/handbook/qa/testing/heuristics-in-testing : RCRCRC (secondary source).
- **S24** https://quality.arc42.org/standards/iso-25010 : the nine qualities (secondary; the ISO page refused access). Edition (search excerpt): https://www.iso.org/standard/78176.html
- **S25** https://csrc.nist.gov/projects/automated-combinatorial-testing-for-software/combinatorial-methods-in-testing/interactions-involved-in-software-failures : one or two factors. "Six at most" from a search excerpt of NIST slides.
- **S26** https://testing.googleblog.com/2016/05/flaky-tests-at-google-and-how-we.html : 84% figure, seen in a search excerpt; the page text did not load.
- **S27** https://developsense.com/blog/2012/07/few-hiccupps : oracles.
- **S28** https://www.nngroup.com/articles/ten-usability-heuristics/ : ten heuristics.

S29 to S38 opened 2026-12-22. developer.android.com figures (48 dp, 200%, one sound per second) stay "(lead)" until a device test confirms them.

- **S29** https://www.w3.org/WAI/standards-guidelines/wcag/new-in-22/ : the nine new 2.2 criteria; 4.1.1 removed. Criteria text from S2 (WCAG 2.2): 1.3.4, 1.4.1, 1.4.12, 1.4.13, 2.2.1, 2.5.1, 2.5.2, 2.5.4, 3.2.1 to 3.2.4, 3.2.6, 3.3.2, 3.3.4.
- **S30** https://developer.android.com/guide/topics/ui/accessibility/apps : 48×48 dp, contrast, describing elements, decorative icons.
- **S31** https://developer.apple.com/design/human-interface-guidelines/accessibility : 44×44 pt default, 28×28 pt minimum, ~12 pt padding, 200% text, Reduce Motion, colour, time-boxed elements, gesture alternatives. Also `/dark-mode`, `/buttons`, `/gestures` on the same site. The pages load by script; the text was read from Apple's own data files for them (`developer.apple.com/tutorials/data/design/human-interface-guidelines/<page>.json`).
- **S32** https://developer.android.com/develop/ui/views/layout/edge-to-edge : system bar, cutout and gesture insets; status-bar icon colour.
- **S33** https://developer.android.com/about/versions/14/features#non-linear-font-scaling : 200% font, sp units.
- **S34** https://developer.android.com/reference/android/text/format/DateFormat : 12/24-hour preference.
- **S35** https://developer.android.com/develop/ui/compose/components/button : button emphasis; filled "ideally for only one action on a page".
- **S36** https://developer.android.com/develop/ui/views/components/dialogs : positive, negative, neutral buttons.
- **S37** https://developer.android.com/develop/ui/views/notifications/build-notification : tap action, full-screen only when urgent, user controls channels, one sound per second.
- **S38** https://developer.android.com/reference/android/animation/ValueAnimator#areAnimatorsEnabled() : animations off.

## Media

Read = page opened. Search = seen only as a search summary, so confirm before quoting.

1. https://support.apple.com/116944 - HEIF/HEVC vs Most Compatible, sharing and USB conversion, macOS 26 HDR capture (read)
2. https://support.apple.com/119916 - 24 MP HEIF, 48 MP HEIF/RAW, ProRAW sizes (search)
3. https://bugs.webkit.org/show_bug.cgi?id=267277 - iOS stopped always converting HEIC; fix March 2024, release version not stated (read)
4. https://bugs.webkit.org/show_bug.cgi?id=292350 - conversion to first listed type; click vs drag paths (read)
5. https://tangled.org/zzstoatzz.io/plyr.fm/commit/9eb4a0cd867bc2a1c5b71579a8d636994c9b46c6 - .heic name with JPEG content, one project (search). 5b. https://bugs.webkit.org/show_bug.cgi?id=303803 - PNG/JPG turned into HEIC; fixed January 2026 (read)
6. https://developer.android.com/media/platform/hdr-image-format - Ultra HDR JPG (search). 6b. https://developer.android.com/media/platform/motion-photo-format - Motion Photo structure, naming (read)
7. https://developer.mozilla.org/en-US/docs/Web/Media/Guides/Formats/Image_types - format support, size limits, JPG extensions (read)
8. https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Attributes/accept - hint only, validate on server (read)
9. https://developer.mozilla.org/en-US/docs/Web/API/File/type - type guessed from extension, may be empty (read); https://core.trac.wordpress.org/ticket/62268 - HEIC in Chrome/Edge on Windows; fix reported upstream (search)
10. https://html.spec.whatwg.org/multipage/canvas.html - black fill, default/first frame, PNG fallback (read in part)
11. https://developer.mozilla.org/en-US/docs/Web/API/Storage_API/Storage_quotas_and_eviction_criteria - quotas, 7-day clearing (read)
12. https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html - upload attacks and rules (read)
13. https://docs.aws.amazon.com/social-messaging/latest/userguide/supported-media-types.html - chat business-API file types: WebP stickers, OGG (read). Consumer app may differ.
14. https://www.macrumors.com/how-to/ios-vibrant-screenshots-iphone-hdr/ - PNG default, HDR option; HEIF from a reader comment (read)
15. https://developer.chrome.com/blog/timer-throttling-in-chrome-88 - background slowing (search)
16. https://pureinfotech.com/screen-record-snipping-tool-windows-11/ and https://www.thurrott.com/books/windows-11-field-guide/productivity-apps/338768/screenshots-and-screen-recordings-2 - Windows PNG, MP4 (search)
17. https://pillow.readthedocs.io/en/stable/handbook/security.html - decompression limits (search)
18. https://bugzilla.mozilla.org/show_bug.cgi?id=1620616 - .jfif from a Windows setting (search)
19. https://bugs.webkit.org/show_bug.cgi?id=9482 and https://core.trac.wordpress.org/ticket/47763 - split accents in names (search)
20. https://github.com/tus/TUSKit/issues/193 - uploads pausing in background, native app (search)
21. https://support.d-imaging.sony.co.jp/support/ilc/heif/01/en/index.html and https://support.captureone.com/hc/en-us/articles/360016552258 - 10-bit camera HEIF and poor support (search)
22. https://developer.apple.com/av-foundation/Incorporating-HDR-video-with-Dolby-Vision-into-your-apps.pdf - Dolby Vision MOV; https://medium.com/antaeus-ar/what-is-spatial-video-on-iphone-15-pro-and-vision-pro-e20ac2b957f - spatial formats, secondary (search)
23. https://bugs.webkit.org/show_bug.cgi?id=237895 and https://bugs.webkit.org/show_bug.cgi?id=231063 - Safari orientation bugs (search)
24. https://lionpuro-com.pages.dev/posts/canvas-is-finally-usable-on-safari - drawing limit, one developer's test (search)
25. https://bugs.webkit.org/show_bug.cgi?id=263192 - camera shots lose GPS; library option (read)
26. https://www.androidauthority.com/android-photo-picker-location-3683074/ - picker removes location; opt-in coming; browser uploads not covered (search)
27. https://caniuse.com/mdn-api_canvasrenderingcontext2d_filter - filter disabled by default in Safari 18 onward, absent before (read)
28. https://bugs.webkit.org/show_bug.cgi?id=293886 - HEIC shows, then save fails (read)
29. https://caniuse.com/heif - Safari 17+ only (read)
30. https://blog.addpipe.com/duration-in-webm-videos-produced-by-chrome/ - missing length, changed in Chrome 140; https://bugs.webkit.org/show_bug.cgi?id=290223 - rotated recordings; https://developer.mozilla.org/en-US/docs/Web/API/MediaRecorder/isTypeSupported_static - formats vary (search)
31. https://emby.media/learn/articles/video/geometry/Video-Rotation-Metadata.html - stored rotation (search)
32. https://trac.ffmpeg.org/ticket/309 - odd dimensions refused by libx264 (search)
33. https://jellyfin.org/docs/general/clients/codec-support/ - 10-bit H.264 gaps (search)
34. https://ffmpeg.org/pipermail/ffmpeg-trac/2023-August/066867.html - sync drift after conversion (search)
35. https://ffmpeg.org/ffmpeg.html - seek accuracy, copy vs re-encode, auto-rotate (read in part)
36. https://caniuse.com/hevc (read); https://bugzilla.mozilla.org/show_bug.cgi?id=1894818 - Firefox per system (search)
37. https://caniuse.com/av1 - partial in Safari (read); https://bitmovin.com/av1-playback-support/ - hardware needed (search; one forum post disagrees)
38. https://bugzilla.mozilla.org/show_bug.cgi?id=924555 - MOV declined; old, current state unverified (search)
39. https://developer.mozilla.org/en-US/docs/Web/Media/Guides/Autoplay and https://webkit.org/blog/6784/new-video-policies-for-ios/ (read)
40. https://developer.apple.com/videos/play/wwdc2025/251/ - .qta audio; which recordings use it unverified (search)
41. https://developer.mozilla.org/en-US/docs/Web/Media/Guides/Formats/Audio_codecs - audio support (read)
42. https://developer.apple.com/library/ios/technotes/tn2258/_index.html - AAC padding (search)
43. https://bugs.webkit.org/show_bug.cgi?id=293310 and https://caniuse.com/opus - Opus in Safari (search)

## Social and community platforms

Opened and read unless marked (extract = read through a search result because the page refused automated reading).
1. https://developer.apple.com/app-store/review/guidelines/ : 1.2 filtering, reporting, blocking, contact; push may not be required (5.1.2).
2. https://support.google.com/googleplay/android-developer/answer/9876937 : terms first, reporting and blocking of content and users.
3. https://developer.apple.com/support/offering-account-deletion-in-your-app/ : deletion scope, timing, subscriptions.
4. https://support.google.com/googleplay/android-developer/answer/13327111 : in-app and web deletion.
5. https://www.eu-digital-services-act.com/Digital_Services_Act_Article_16.html (also `_17`, `_20`, `_28`) : notices, reasons, appeals, minors. Ranking and small-firm exemption read from the recitals at https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32022R2065
6. https://www.ftc.gov/business-guidance/resources/complying-take-it-down-act : 48 hours, copies, no account needed. Start date: https://www.ftc.gov/news-events/news/press-releases/2026/05/ftc-begins-enforcing-take-it-down-act (extract)
7. https://about.instagram.com/blog/tips-and-tricks/restrict-mute-block-report-guide/ : mute, restrict, block, report.
8. https://support.reddithelp.com/hc/en-us/articles/4413520308372-How-does-blocking-work : blocked view, 1,000 limit (extract); moderators: https://support.reddithelp.com/hc/en-us/articles/15484381728020-How-does-blocking-work-for-moderators (extract)
9. https://help.x.com/en/using-x/blocking-and-unblocking-accounts and https://help.x.com/en/using-x/edit-post (extracts)
10. https://ogp.me/ : link preview fields.
11. https://support.discord.com/hc/en-us/articles/28084948873623 (ignore), https://support.discord.com/hc/en-us/articles/208866998-Invites-101, https://support.discord.com/hc/en-us/articles/360004851252-Instant-Invite-102-Group-Invites, https://support.discord.com/hc/en-us/articles/26286635870359 (ownership) (extracts)
12. https://telegram.org/faq : ticks, last seen.
13. https://faq.whatsapp.com/1370476507114859/ (admin delete), https://about.fb.com/news/2023/05/edit-whatsapp-messages/ (edit) (extracts)
14. https://www.tiktok.com/transparency/en/protecting-teens/ (extract)
15. https://about.fb.com/news/2024/09/instagram-teen-accounts/ (extract)
16. https://artificialintelligenceact.eu/article/50/ ; dates: https://www.europarl.europa.eu/news/en/press-room/20260611IPR45207/ai-act-ep-approves-simplification-measures-and-nudifier-app-ban
17. https://support.tiktok.com/en/using-tiktok/creating-videos/ai-generated-content (extract)
18. https://about.fb.com/news/2024/02/labeling-ai-generated-images-on-facebook-instagram-and-threads/ (extract)

## AI creator studios

Opened and read unless marked (extract = read through a search result). Reviews are self-selected and unchecked by the review site.
1. https://community.adobe.com/questions-404/credits-are-being-deducted-even-when-video-generation-fails-1622782 : lost credits and Adobe's reply.
2. https://www.trustpilot.com/review/runwayml.com : 1.1/5; credits, blocked prompts, cancelling.
3. https://www.trustpilot.com/review/krea.ai : 3.5/5; credits, model switch.
4. https://ca.trustpilot.com/review/www.capcut.com?page=4 and https://www.sikayetvar.com/en/capcut-us/capcut-deleted-my-work-after-logging-in-hours-of-editing-lost (extracts)
5. https://www.photoroom.com/blog/how-to-fix-inaccurate-ai-product-images : fidelity rates (vendor's own test).
6. https://community.adobe.com/t5/adobe-express-bugs/scheduled-social-media-posts-failing/idi-p/15145582 (extract)
7. https://developer.apple.com/app-store/review/guidelines/ : 5.1.1(v), 5.1.2(i).
8. https://intercom.help/veniceai/en/articles/16115808-my-video-generation-failed : refunds, stay on page.
9. https://helpx.adobe.com/firefly/using/generative-credits-faq.html (no carry-over), https://helpx.adobe.com/legal/product-descriptions/adobe-firefly.html (Content Credentials) (extracts)
10. https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32022R2065 : recital 67 (applies to online platforms; small firms exempt).
11. https://www.canva.com/help/version-history/ (extract)
12. https://artificialintelligenceact.eu/article/50/ ; https://www.europarl.europa.eu/news/en/press-room/20260611IPR45207/ai-act-ep-approves-simplification-measures-and-nudifier-app-ban
13. https://support.buffer.com/articles/youtube-error-library-jyNcFhrJQf.md (extract)
14. https://developers.facebook.com/docs/instagram-platform/content-publishing/ : format, crop, expiry, conflicting limits.
15. https://support.buffer.com/articles/setting-up-your-timezones-and-posting-schedules-P4iSag90Fl.md : channel and browser time.
16. https://help.zoho.com/portal/en/kb/social/faqs/publishing-and-scheduling/publishing-and-scheduling-posts/articles/what-happens-to-all-my-scheduled-posts-when-i-have-to-reconnect-reauthenticate-my-social-channels
17. https://support.google.com/googleplay/android-developer/answer/14094294 (extract)
18. https://support.tiktok.com/en/using-tiktok/creating-videos/ai-generated-content (extract)

No usable user reviews were found for Flair, Later or (beyond two) Pebblely.
