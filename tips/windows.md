# Windows

What Windows won't allow, the way around it, and testing tips. Read when planning, building or testing on or from Windows; look up what you need with `find windows <words>`. One line each, under its topic.

## Tools: Git Bash and the command line
- When driving a device from Git Bash, set `MSYS_NO_PATHCONV=1` on every command that passes a device path (`/sdcard`, `/data`, `/system`), including background ones, or Git Bash rewrites it.
