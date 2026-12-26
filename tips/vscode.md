# Vscode

What Vscode won't allow, the way around it, and testing tips. Read when planning, building or testing on it; look up what you need with `find vscode <words>`. One line each, under its topic.

## Packaging a private add-on
- **Limit:** the usual packager (vsce) is an extra download. **Way around:** zip [Content_Types].xml, extension.vsixmanifest and an extension/ folder into a .vsix yourself and run `code --install-extension file.vsix`. Proven: 22 Dec 2026, VS Code 1.151.

## Text size
- **Limit:** whole-window zoom (Ctrl+=) also enlarges icons, so at large sizes they drop into the '…' menu with their badges. **Way around:** keep zoom low and raise chat.fontSize / chat.editor.fontSize / editor.fontSize instead; no built-in shortcut changes chat.fontSize, so a tiny add-on that updates the setting is needed. Proven: 22 Dec 2026, VS Code 1.151.
- **Limit:** a webview extension may push only some settings live (here chat.editor.fontSize) and read others (editor.fontSize) only on reload. **Way around:** read its affectsConfiguration(...) listener and drive the size from a setting it listens to. Proven: 22 Dec 2026, VS Code 1.151.

## Changing a third-party panel's look
- **Limit:** a third-party webview may have no setting for one part, and its text inherits a computed size from body, so redefining a size variable inside a part changes nothing. **Way around:** a local add-on appends a marked rule to that extension's CSS, keyed to a stable attribute, setting font-size itself and redeclaring derived variables from a live-updated setting; re-add it at every start (updates replace the files), offer a reload, keep a remove command. Proven: 22 Dec 2026, VS Code 1.151.
- **Limit:** with the status bar hidden, status bar messages can't be seen. **Way around:** show short feedback as a notification progress message that closes itself after a second or two. (lead)
