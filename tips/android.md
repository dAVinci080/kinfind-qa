# Android

Read only when testing on Android. One tip per line, newest last.

- Relaunching an activity that's already open drops its extras: force-stop first (`am start -S`) or use a flag that delivers the intent, and confirm the effect.
- A force stop (Settings, or a cleaner such as Xiaomi "SwipeUpClean") deletes every alarm the app set; Android 15+ then sends BOOT_COMPLETED when it next starts. Test: `am force-stop`, reopen, check `dumpsys alarm`.
- Keep raw exit descriptions word for word: Xiaomi writes "SwipeUpClean", "OneKeyClean", "from process:com.miui.securitycenter"; `adb shell am force-stop` gives "from pid N". Other makers use their own strings: collect them from real reports.
- Test timers with the same alarm type production uses: `setAlarmClock` fired on time in Doze, an allow-while-idle timer came 26 s late on a Moto g64.
- A refused full-screen intent becomes a ~60 s heads-up, and a sideloaded APK gets the installer's default for the full-screen permission: test a fresh install on Android 16+.
- Before trusting a "signed out" message, compare with an unauthenticated request: a web page (200 html) while signed in is a different case.
