# Android

What Android (and the phone makers) won't allow, the way around it, and testing tips. Read when planning, building or testing on Android; look up what you need with `find android <words>`. One line each, under its topic. "Proven" says where it was tested; "(lead)" means from research, not yet tested.

## Running on time while the phone sleeps all night
- **Limit:** in Doze, normal timers and background work are delayed or batched; even `setExactAndAllowWhileIdle` arrived 26 s late. **Way around:** use `AlarmManager.setAlarmClock` for anything that must run on time: it fires in Doze, locked, and with battery saver on (33 ms late). Do the work in the receiver with `goAsync()` and a short wake lock, and test with the same alarm type production uses. Proven: Android 15, Moto g64.
- **Limit:** an app that isn't exempt from battery optimisation can drop to a "rare" or "restricted" standby bucket after long idle and lose background work. **Way around:** ask for the exemption (`REQUEST_IGNORE_BATTERY_OPTIMIZATIONS`) from inside the app, and show the user when it's missing. Proven: Android 15.
- **Limit:** Motorola's Battery Care ("Smart background") turns battery saver on about 60 s after the screen goes off, and kills background apps roughly every hour, whatever Android's own settings say. **Way around:** the app must be on Battery Care's "Always allow" list. Guide the user there; the system-wide switch doesn't help and affects every app. Proven: Moto g64.
- **Limit:** every phone maker adds its own killer (Xiaomi, Samsung, Oppo/realme/OnePlus, Vivo, Huawei/Honor, Asus, Tecno/Infinix), named and hidden differently. **Way around:** a per-brand guide with real screenshots, a button that opens that brand's screen, and "I've done this" for what the app can't read. Mark brands you haven't tested. Proven: Motorola, Xiaomi (from a user's log); other brands (lead).
- **Limit:** Android silently turns off unused apps' permissions ("Manage app if unused"), and Data Saver blocks background data. **Way around:** check both in an in-app health list and send the user to the right screen. Proven: Android 15.

## When the app gets killed
- **Limit:** swiping the app away keeps its alarms, but a force stop (Settings, or a maker's cleaner such as Xiaomi "SwipeUpClean") deletes all of them until the app is opened again. **Way around:** re-arm missing alarms on app start, on `BOOT_COMPLETED` (Android 15+ also sends it when a stopped app is started again), on update and on time-zone change; tell the user if the phone stopped the app. Test: `am force-stop`, reopen, check `dumpsys alarm`. Proven: Android 15; Xiaomi from a log.
- Keep raw exit descriptions word for word: Xiaomi writes "SwipeUpClean", "OneKeyClean", "from process:com.miui.securitycenter"; `adb shell am force-stop` gives "from pid N". Other makers use their own strings: collect them from real reports.

## After a restart
- **Limit:** after a reboot, nothing of your app runs until the first unlock; other apps started about 3 minutes after unlocking. **Way around:** make the parts that must run direct-boot aware: keep settings and logs in device-protected storage, mark receivers and the alert screen `directBootAware`, listen for `LOCKED_BOOT_COMPLETED`. A Keystore key could still decrypt before unlock. Proven: Android 15 emulator.
- **Limit:** before the first unlock there is no network. **Way around:** tell the user to unlock, remember the pending job, and run it after unlock if it's still in time; otherwise say it was missed. Proven: Android 15 emulator.

## Network in the background
- **Limit:** background requests fail now and then (DNS lookups, especially through a VPN), and one failure doesn't tell you whether the server got the request. **Way around:** retry scheduled jobs a few times quickly, then with `setAlarmClock` over a short window. Re-send blindly only if the request never left the phone (DNS, connect or TLS failure); if it broke after sending, re-read the server's state first. Proven: Android 15.
- **Limit:** after a phone restart, a separate VPN app (e.g. Tailscale) may not come back, even when set as the always-on VPN, and stays off until it is opened by hand, for days; every app that reaches its server through it goes silent, and nothing tells the user. **Way around:** put the private network inside your own app (Tailscale's `tsnet` as a library), so its connection lives and dies with your app. Proven: Moto g64, Dec 2026: after a restart the VPN app was down 46 h, and an app with `tsnet` built in reconnected by itself and answered 150 of 150 pings.

## Alerts the user must not miss
- **Limit:** a sideloaded app is denied full-screen alerts by default (it gets the installer's default), and a refused full-screen alert becomes a ~60 s heads-up. **Way around:** a setting that opens the system page (`ACTION_MANAGE_APP_USE_FULL_SCREEN_INTENT`) so the user turns it on; don't grant it behind their back. Test a fresh install on Android 16+. Proven: Android 15.
- **Limit:** a lock-screen alert can't (and mustn't) skip the lock. **Way around:** an activity with `showWhenLocked` and `turnScreenOn` that unlocks through `requestDismissKeyguard`. Proven: Android 15.
- **Limit:** updating a ringing notification in place keeps its vibration and doesn't reopen the full-screen alert. **Way around:** cancel it and post a new one (quiet to silence it, loud to re-alert). Proven: Android 15.
- **Limit:** a notification channel's sound can't be changed once created. **Way around:** make a new channel per sound (version it) and delete the old one. Proven: Android 15.
- **Limit:** three or more notifications at once get grouped and lose their colours. **Way around:** keep one updating notification per kind. Proven: Android 15.
- **Limit:** Android 17 silences sound from apps with no visible screen or foreground service. **Way around:** play alert sounds through notification channels, which the system plays. (lead)

## Opening other apps' settings
- **Limit:** since Android 11 an app can't see other apps unless its manifest names them, so a button to a maker's settings screen silently falls back to App info. **Way around:** list those packages in `<queries>`. Proven: Android 15.

## Screens
- **Limit:** Android 15 draws apps edge to edge, under the status bar. **Way around:** apply window insets so content clears the bars. Proven: Android 15.
- **Limit:** with targetSdk 36 on Android 16+, `onBackPressed` is never called. **Way around:** use `OnBackInvokedCallback`. Proven: Android 16 emulator.

## Look and touch
- **Limit:** the built-in Switch with a custom colour draws the "on" track at about 30% strength, so "on" can look dimmer than "off". **Way around:** use a custom switch, or compare both states side by side in every theme. Proven: Android 15; fix checked on the emulator.
- **Limit:** Material buttons get the 48 dp touch minimum, but custom views (a "←" text, chips, list rows) don't. **Way around:** measure every custom tappable and give it 48×48 dp. Proven: Android 15 emulator.
- **Limit:** the bottom home strip and the left and right back-swipe edges belong to the system. **Way around:** keep sliders, carousels and swipe-to-act controls out of them with `WindowInsetsCompat.Type.systemGestures()`. Proven: Android 15 (slider tested both ways on a locked phone).
- **Limit:** status-bar icons follow the phone's theme, so an app-chosen light theme on a dark phone can have white icons on a white bar. **Way around:** set `isAppearanceLightStatusBars` from the app's own theme. Proven: Android 15.
- **Limit:** since Android 14, font size goes up to 200%, and large text grows less than small text. **Way around:** text and line height in sp, never padding in sp; test at the maximum font size. (lead)
- **Limit:** `ValueAnimator.areAnimatorsEnabled()` is false when the animator scale is 0 or battery saver is on, and animations jump straight to the end. **Way around:** design every animated screen so its end state is complete; test with animations off. (lead)
- **Limit:** from Android 8.1, only the first notification in any one second makes a sound. **Way around:** don't rely on two quick notifications both being heard; post one. (lead)
- Times: use `DateFormat.getTimeFormat(context)` so the phone's 12/24-hour setting wins. (lead)
- An `AlertDialog` takes one positive, one negative and one neutral button at most. (lead)
- Emoji in labels are drawn by the phone maker's font and change from device to device: use vector icons for UI symbols. (lead)

## Secrets on the phone
- **Limit:** app settings are plain files anyone with debug access can read. **Way around:** encrypt tokens with an Android Keystore AES-GCM key; no library needed. Proven: Android 15.

## Releases
- **Limit:** an update must be signed with the same key, and a phone can't switch between debug and release builds without uninstalling and losing data. **Way around:** keep the release key safe from day one, and decide early which build each test phone runs.

## Tools: adb, emulator, build
- Wireless adb's port changes on reconnect: address the phone by its mDNS serial.
- `sdkmanager` and `avdmanager` package ids contain `;`: quote them or use a package file.
- The emulator reports "charging", which blocks battery saver: run `cmd battery unplug`. Installing over a build with another signature fails: uninstall first.
- Go libraries on Android (gomobile, e.g. Tailscale's `tsnet`) need `feature/androidbin` and `TS_LOGS_DIR`, or they panic looking for a log folder.

## Testing tricks
- Relaunching an activity that's already open drops its extras: force-stop first (`am start -S`) or use a flag that delivers the intent, and confirm the effect.
- Before trusting a "signed out" message, compare with an unauthenticated request: a web page (200 html) while signed in is a different case.
- Switch the phone's dark mode from adb with `cmd uimode night yes|no` to test "follow system" themes; set it back after.
- Test sound settings with `cmd audio set-ringer-mode NORMAL|VIBRATE|SILENT`, and read `dumpsys notification` to see which sound and vibration a notification really got.
- Maximum font size: Settings > Accessibility > Display size and text > Font size, tap + until the end.
