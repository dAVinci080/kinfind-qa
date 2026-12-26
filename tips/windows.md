# Windows

What Windows won't allow, the way around it, and testing tips. Read when planning, building or testing on or from Windows; look up what you need with `find windows <words>`. One line each, under its topic.

## Tools: Git Bash and the command line
- When driving a device from Git Bash, set `MSYS_NO_PATHCONV=1` on every command that passes a device path (`/sdcard`, `/data`, `/system`), including background ones, or Git Bash rewrites it.
- **Limit:** in `cd dir && (a) & (b)` the cd belongs to the backgrounded group, so (b) runs elsewhere. **Way around:** use absolute paths in parallel commands. Proven: 22 Dec 2026, Windows 11.

## Starting a window from a hook or script
- **Limit:** a process started from a hook is shut down with the hook's process tree. **Way around:** start it with CREATE_BREAKAWAY_FROM_JOB (plus NEW_PROCESS_GROUP and NO_WINDOW) and fall back without it if refused. Proven: 22 Dec 2026, Windows 11.
- **Limit:** searching process command lines for a script also finds the searching command itself. **Way around:** let the window hold a named mutex and exit if taken; start it every time. Proven: 22 Dec 2026, Windows 11.
- **Limit:** a heartbeat file says 'alive' for a while after a window dies, an old 'closed' mark can linger, and a busy moment can pause the beat. **Way around:** treat 'closed' as the person's choice only if the window was alive during this wait; otherwise start one, and allow about 30 s without a beat and 45 s to start before giving up. Proven: 22 Dec 2026, Windows 11.
- **Limit:** UI Automation SetFocus and plain SetForegroundWindow are refused for a window of another app when the caller is not in front. **Way around:** tap Alt with keybd_event right before SetForegroundWindow (restore it first if minimized), then confirm GetForegroundWindow before acting. Proven: 22 Dec 2026, Windows 11.

## PowerShell scripts
- **Limit:** Windows PowerShell 5.1 reads a .ps1 saved as UTF-8 without BOM as ANSI. **Way around:** keep scripts ASCII and build characters with [char]0x00B7, or save with a BOM. Proven: 22 Dec 2026, Windows 11.

## Notifications
- **Limit:** a toast sent with PowerShell's app ID carries PowerShell's name. **Way around:** register an app ID under HKCU\Software\Classes\AppUserModelId\<id> with DisplayName (and optionally IconUri) and pass it to CreateToastNotifier; no shortcut needed. The same ID set with SetCurrentProcessExplicitAppUserModelID gives a script's window its own taskbar button and icon. Proven: 22 Dec 2026, Windows 11.

## WPF windows from PowerShell
- **Limit:** a trigger Setter can't target a named transform by TargetName; the whole style dictionary then fails to parse, and PowerShell skips the failed line and carries on, so the window opens unstyled and later try/catch work fails. **Way around:** set the whole RenderTransform on the named element; parse styles in a try/catch that logs loudly and test the parse on its own. Proven: 22 Dec 2026, Windows 11.
- **Limit:** an Effect (drop shadow) draws the element and all its text as a bitmap, so text looks soft. **Way around:** put the shadow on its own layer behind the content, keep effects off buttons, and set TextOptions Display + ClearType and layout rounding on the window. Proven: 22 Dec 2026, Windows 11.
- **Limit:** a helper window that activates itself on new items steals typing focus. **Way around:** ShowActivated = false, never Activate() on arrival, restore with ShowWindow(hwnd, SW_SHOWNOACTIVATE); verify by comparing the foreground window title before and after. Proven: 22 Dec 2026, Windows 11.
- **Limit:** any failing step before 'restore' (an animation, a log file the hooks also write) keeps a minimized window hidden. **Way around:** restore first, then do extras in their own try; retry shared log writes briefly. Proven: 22 Dec 2026, Windows 11.
- **Limit:** inserting at the top of a list moves what the person is reading. **Way around:** after inserting, UpdateLayout() and scroll by the new item's height plus margin, and show a 'New: …' bar with a Show button instead. Proven: 22 Dec 2026, Windows 11.
- **Limit:** Start-Process with a protocol link (such as vscode://) can hold the UI thread while the shell and the target app handle it. **Way around:** hand it to cmd.exe /c start "" <link> so the window never waits. (lead: one stall seen 22 Dec 2026, cause inferred, fix not yet seen under the same load)

## Testing a window without clicking
- **Limit:** asking the person to click every case is slow and misses combinations. **Way around:** drive the window with UI Automation from PowerShell (Select radio buttons, Toggle check boxes, Invoke buttons) and read the states back. Proven: 22 Dec 2026, Windows 11.
- **Limit:** collapsed WPF elements stay in the automation tree, and list positions include hidden controls. **Way around:** check IsOffscreen for visibility and pick controls per section, not by position across the window. Proven: 22 Dec 2026, Windows 11.

## Look and touch
- **Limit:** none here: WPF IsMouseOver clears correctly in a window shown without activation (ShowActivated false), even when the pointer jumps out fast or the layout moves under it. **Way around:** a hover look that seems stuck is more likely a wrong-way colour; compare rest and hover colours first. Proven: Windows 11, WPF, 23 Dec 2026.
