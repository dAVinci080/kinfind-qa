"""Checks every pull request runs: file formats, a privacy scan, duplicates, the CHANGELOG line, and a self-test of
sweep.py in a throwaway folder. Standard library only.  python -X utf8 scripts/check_repo.py [--base <git sha>]"""
import glob
import json
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import share  # noqa: E402

problems = []


def bad(where, what):
    problems.append(f"{where}: {what}")


def text(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return fh.read()


def formats():
    for rel in ("lessons.md", "words.md"):
        for n, line in enumerate(text(rel).splitlines(), 1):
            if line.strip() and not line.startswith(("#", "- ")) and not line[0].isalpha():
                bad(f"{rel}:{n}", "a line here starts with '- '")
    for n, line in enumerate(text("words.md").splitlines(), 1):
        if line.startswith("- ") and "," not in line:
            bad(f"words.md:{n}", "a group needs at least two words, separated by commas")
    for n, line in enumerate(text("mistakes.md").splitlines(), 1):
        if line.startswith("| **") and line.count("|") != 4:
            bad(f"mistakes.md:{n}", "a mistake row has three cells: name, sounds like, how to hunt")
    for path in glob.glob(os.path.join(ROOT, "tree", "*.md")) + glob.glob(os.path.join(ROOT, "packs", "*.md")):
        rel = os.path.relpath(path, ROOT).replace("\\", "/")
        lines = text(rel).splitlines()
        if not lines or not lines[0].startswith("# "):
            bad(rel, "starts with '# Area'")
        group = None
        for n, line in enumerate(lines, 1):
            if line.startswith("## "):
                group = line
            elif line.startswith("- ") and not re.match(r"- \*\*.+?\*\*", line):
                bad(f"{rel}:{n}", "a rule is '- **Rule that must always be true.** variations'")
            elif line.startswith("- ") and group is None:
                bad(f"{rel}:{n}", "a rule sits under '## Thing > Action'")
    for path in glob.glob(os.path.join(ROOT, "tips", "*.md")):
        rel = os.path.relpath(path, ROOT).replace("\\", "/")
        lines = text(rel).splitlines()
        if not lines or not lines[0].startswith("# "):
            bad(rel, "starts with '# Platform'")
    for rel in (".claude-plugin/plugin.json", ".claude-plugin/marketplace.json"):
        try:
            data = json.loads(text(rel))
            if "version" in data or any("version" in p for p in data.get("plugins", [])):
                bad(rel, "no version: every commit is a release")
        except ValueError as e:
            bad(rel, f"not valid JSON ({e})")


# In the repo, public links are fine (sources.md cites many). What must never land here: addresses, local paths, keys.
REPO_LEAKS = [
    ("an email address", r"[\w.+-]+@[\w-]+\.[\w.-]+"),
    ("a file path", r"\b[A-Za-z]:\\[^\s`]*|(?:^|\s)(?:/home|/Users|/mnt)/\S+"),
    ("a key or token", r"\b(?:gh[pousr]_|github_pat_|sk-|sk_live_|xox[abp]-|AKIA)[\w-]{6,}"),
    ("an IP address", r"\b(?!127\.0\.0\.1)\d{1,3}(?:\.\d{1,3}){3}\b"),
]


def privacy():
    skip = ("LICENSE", "scripts/share.py", "scripts/check_repo.py")
    for path in glob.glob(os.path.join(ROOT, "**", "*"), recursive=True):
        rel = os.path.relpath(path, ROOT).replace("\\", "/")
        if os.path.isdir(path) or rel.startswith(".git/") or rel in skip or not rel.endswith((".md", ".py", ".json", ".yml", ".txt", ".js")):
            continue
        body = re.sub(r"https?://\S+", " ", text(rel))
        for what, pattern in REPO_LEAKS:
            for m in re.finditer(pattern, body):
                hit = m.group(0)
                if what == "an email address" and hit.endswith(("users.noreply.github.com", "example.com")):
                    continue
                bad(rel, f"looks private ({what}): {hit[:50]}")
    secret = os.environ.get("QA_SWEEP_PRIVATE_WORDS", "")  # maintainer's own private words, never committed
    for w in [x for x in secret.split(",") if len(x.strip()) >= 3]:
        for path in glob.glob(os.path.join(ROOT, "**", "*.md"), recursive=True) + glob.glob(os.path.join(ROOT, "scripts", "*.py")):
            rel = os.path.relpath(path, ROOT).replace("\\", "/")
            if re.search(rf"(?i)(?<!\w){re.escape(w.strip())}(?!\w)", text(rel)):
                bad(rel, f"names a private word ({w.strip()})")


def duplicates():
    seen = {}
    rows = []
    for line in text("lessons.md").splitlines():
        if line.startswith("- "):
            rows.append(("lessons.md", line[2:]))
    for path in glob.glob(os.path.join(ROOT, "tips", "*.md")):
        rel = os.path.relpath(path, ROOT).replace("\\", "/")
        rows += [(rel, line[2:]) for line in text(rel).splitlines() if line.startswith("- ")]
    for path in glob.glob(os.path.join(ROOT, "tree", "*.md")) + glob.glob(os.path.join(ROOT, "packs", "*.md")):
        rel = os.path.relpath(path, ROOT).replace("\\", "/")
        rows += [(rel, m.group(1)) for m in re.finditer(r"^- \*\*(.+?)\*\*", text(rel), re.M)]
    for rel, line in rows:
        key = share.norm(line)
        if key in seen:
            bad(rel, f"the same as in {seen[key]}: {line[:60]}")
        seen[key] = rel


def changelog(base):
    if not base:
        return
    r = subprocess.run(["git", "-C", ROOT, "diff", "--name-only", base, "HEAD"], capture_output=True, text=True)
    changed = set(r.stdout.split())
    content = {f for f in changed if f in ("lessons.md", "mistakes.md", "words.md", "SKILL.md") or f.startswith(("tree/", "packs/", "tips/", "scripts/"))}
    if content and "CHANGELOG.md" not in changed:
        bad("CHANGELOG.md", "add a line under today's date saying what changed")


def self_test():
    home, prod = tempfile.mkdtemp(), tempfile.mkdtemp()
    env = {**os.environ, "QA_SWEEP_HOME": home, "QA_SWEEP_OFFLINE": "1", "QA_SWEEP_UPSTREAM": "owner/repo", "PYTHONIOENCODING": "utf-8"}
    with open(os.path.join(prod, "private-words.txt"), "w", encoding="utf-8") as fh:
        fh.write("Acme\n")

    def sweep(*args, ok=True, want=None):
        r = subprocess.run([sys.executable, "-X", "utf8", os.path.join(ROOT, "scripts", "sweep.py"), *args], env=env,
                           capture_output=True, text=True, encoding="utf-8")
        if (r.returncode == 0) != ok or (want and want not in r.stdout + r.stderr):
            bad("self-test", f"sweep.py {' '.join(args)[:60]} -> exit {r.returncode}: {(r.stdout + r.stderr).strip()[:200]}")
        return r.stdout

    sweep("find", "photo", "format")
    sweep("show", "forms")
    sweep("mine", want="SHARING, first use")
    sweep("improve", prod, '{"wrong":"w","found_by":"user","why":"y","change":"Check Acme twice","scope":"general"}', ok=False, want="private")
    sweep("improve", prod, '{"wrong":"Acme retry said try again forever","found_by":"user","why":"y","change":"Read every message after a retry.","scope":"general"}')
    sweep("share", "on")
    sweep("contribute", "list", want="Read every message after a retry")
    sweep("contribute", "preview", want="the product retry")  # evidence scrubbed: 'Acme' replaced
    sweep("contribute", "send", ok=False, want="offline")


if __name__ == "__main__":
    base = sys.argv[sys.argv.index("--base") + 1] if "--base" in sys.argv and len(sys.argv) > sys.argv.index("--base") + 1 else ""
    for step in (formats, privacy, duplicates, lambda: changelog(base), self_test):
        step()
    if problems:
        print("FAILED\n- " + "\n- ".join(problems))
        sys.exit(1)
    print("OK")
