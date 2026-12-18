# Windows

Read only when testing on or from Windows. One tip per line, newest last.

- When driving a device from Git Bash, set `MSYS_NO_PATHCONV=1` on every command that passes a device path (`/sdcard`, `/data`, `/system`), including background ones, or Git Bash rewrites it.
