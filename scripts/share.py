"""Share what the skill learned with its main repo, and notice when the main repo has news. Standard library only;
uses git and the GitHub CLI (gh) when present, and the browser otherwise.

Nothing leaves this machine by itself. `contribute preview` writes the exact text to the outbox and shows it;
`contribute send` sends only that file, and only after the user has approved it.

Files in the personal folder (~/.claude/qa-sweep, or QA_SWEEP_HOME):
  sharing.json   the user's choice (share / local), when they were last asked, the weekly update check
  shared.jsonl   what was sent or kept private, so nothing is offered twice
  tips/*.md      platform-only tips (android.md, windows.md ...), like the skill's own tips/
  learned.jsonl  what went wrong behind each general lesson (written by `improve`), sent as its evidence
  products.txt   product folders seen by `improve`, whose private-words.txt protect every lesson
  outbox/        the last preview, exactly as it would be sent
"""
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
import webbrowser

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = os.environ.get("QA_SWEEP_HOME") or os.path.join(os.path.expanduser("~"), ".claude", "qa-sweep")
OFFLINE = os.environ.get("QA_SWEEP_OFFLINE") == "1"
WEEK = 7
ENOUGH = 3  # things waiting before the weekly ask
KINDS = {"lesson": "lessons.md", "mistake": "mistakes.md", "words": "words.md", "rule": "tree", "tip": "tips", "gap": "issue"}


def today():
    return datetime.date.today().isoformat()


def days_ago(n):
    return (datetime.date.today() - datetime.timedelta(days=n)).isoformat()


def upstream():
    """owner/repo of the main skill: QA_SWEEP_UPSTREAM, else the repository in .claude-plugin/plugin.json."""
    if os.environ.get("QA_SWEEP_UPSTREAM"):
        return os.environ["QA_SWEEP_UPSTREAM"]
    try:
        with open(os.path.join(SKILL, ".claude-plugin", "plugin.json"), encoding="utf-8") as fh:
            url = json.load(fh).get("repository", "")
        return re.sub(r"^https://github\.com/|\.git$|/$", "", url) or None
    except (OSError, ValueError):
        return None


# ---------- small stores ----------

def load_settings():
    try:
        with open(os.path.join(HOME, "sharing.json"), encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


def save_settings(s):
    os.makedirs(HOME, exist_ok=True)
    with open(os.path.join(HOME, "sharing.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(s, fh, ensure_ascii=False, indent=1)


def read_jsonl(name):
    path = os.path.join(HOME, name)
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def append_jsonl(name, rows):
    os.makedirs(HOME, exist_ok=True)
    with open(os.path.join(HOME, name), "a", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps({"date": today(), **r}, ensure_ascii=False) + "\n")


def remember(folder, record):
    """Called by `improve` for every general lesson: keep what went wrong (the evidence) and where private words live."""
    append_jsonl("learned.jsonl", [{"text": record["change"].strip(), "wrong": record.get("wrong", ""), "why": record.get("why", "")}])
    folder = os.path.abspath(folder)
    path = os.path.join(HOME, "products.txt")
    known = open(path, encoding="utf-8").read().split("\n") if os.path.exists(path) else []
    if folder not in known:
        with open(path, "a", encoding="utf-8", newline="\n") as fh:
            fh.write(folder + "\n")


# ---------- what could be shared ----------

def norm(text):
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def item_id(kind, text):
    return kind[0].upper() + hashlib.sha1(norm(text).encode()).hexdigest()[:6]


def parse_rules(path):
    from sweep import parse  # same reader as the skill's own trees
    return parse(path)


def candidates():
    """Everything general this person has added to their own folder."""
    items = []

    def add(kind, text, **extra):
        text = text.strip()
        if text:
            items.append({"id": item_id(kind, text), "kind": kind, "text": text, **extra})

    def lines(name, start):
        path = os.path.join(HOME, name)
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                return [line.rstrip("\n") for line in fh if line.startswith(start)]
        return []

    for line in lines("lessons.md", "- "):
        add("lesson", line[2:])
    for line in lines("mistakes.md", "| **"):
        add("mistake", line)
    for line in lines("words.md", "- "):
        add("words", line[2:])
    for path in sorted(__import__("glob").glob(os.path.join(HOME, "tree", "*.md"))):
        area = os.path.splitext(os.path.basename(path))[0]
        title = ""
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("# "):
                    title = line[2:].strip()
                    break
        for group, rule, body in parse_rules(path):
            add("rule", f"- **{rule}.** {' '.join(body)}".rstrip(), area=area, title=title or area, group=group)
    for path in sorted(__import__("glob").glob(os.path.join(HOME, "tips", "*.md"))):
        platform = os.path.splitext(os.path.basename(path))[0]
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("- "):
                    add("tip", line[2:], area=platform)
    latest = {}
    for g in read_jsonl("gaps.jsonl"):
        latest[g["what"].lower()] = {**latest.get(g["what"].lower(), {}), **g}
    for g in latest.values():
        if g.get("state") == "open" and g.get("kind") == "confirmed":
            add("gap", g["what"])
    evidence = {norm(r["text"]): r for r in read_jsonl("learned.jsonl")}
    for it in items:
        e = evidence.get(norm(it["text"]))
        if e and e.get("wrong"):
            it["evidence"] = e["wrong"].strip() + (f" (why: {e['why'].strip()})" if e.get("why") else "")
    return items


def fetch(path_in_repo):
    """A file of the main repo's default branch, or None when offline or it doesn't exist."""
    repo = upstream()
    if OFFLINE or not repo:
        return None
    try:
        url = f"https://raw.githubusercontent.com/{repo}/HEAD/{path_in_repo}"
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "qa-sweep"}), timeout=6) as r:
            return r.read().decode("utf-8")
    except Exception:
        return None


def already_known(items):
    """Normalised lines the skill already has: this copy, plus the main repo when online."""
    texts = []
    for rel in ("lessons.md", "mistakes.md", "words.md", "SKILL.md"):
        p = os.path.join(SKILL, rel)
        if os.path.exists(p):
            texts.append(open(p, encoding="utf-8").read())
        if any(KINDS[i["kind"]] == rel for i in items):
            texts.append(fetch(rel) or "")
    for d in ("tree", "packs", "tips"):
        for p in __import__("glob").glob(os.path.join(SKILL, d, "*.md")):
            texts.append(open(p, encoding="utf-8").read())
    for i in items:
        if i["kind"] in ("rule", "tip"):
            texts.append(fetch(f"{'tree' if i['kind'] == 'rule' else 'tips'}/{i['area']}.md") or "")
    known = set()
    for t in texts:
        for line in t.splitlines():
            line = re.sub(r"^\s*-\s+", "", line)
            if len(norm(line)) > 12:
                known.add(norm(line))
    return known


def is_duplicate(item, known):
    n = norm(item["text"])
    if n in known:
        return True
    if item["kind"] in ("lesson", "gap"):
        mine = set(n.split())
        for k in known:
            theirs = set(k.split())
            if mine and len(mine & theirs) / len(mine | theirs) >= 0.8:
                return True
    return False


def ledger():
    out = {}
    for r in read_jsonl("shared.jsonl"):
        out[r["id"]] = r
    return out


def waiting(check_upstream=False):
    """Candidates not yet sent, not kept private, and not already in the skill."""
    done = ledger()
    items = [i for i in candidates() if done.get(i["id"], {}).get("state") not in ("sent", "private")]
    if not items:
        return []
    known = already_known(items) if check_upstream else already_known([])
    fresh = []
    for i in items:
        if is_duplicate(i, known):
            if check_upstream:
                append_jsonl("shared.jsonl", [{"id": i["id"], "state": "sent", "note": "already in the main skill"}])
        else:
            fresh.append(i)
    return fresh


# ---------- privacy ----------

LEAKS = [
    ("an email address", r"[\w.+-]+@[\w-]+\.[\w.-]+"),
    ("a web address", r"\bhttps?://\S+|\bwww\.\S+"),
    ("a file path", r"\b[A-Za-z]:\\[^\s]*|(?:^|\s)(?:~|/home|/Users|/var|/etc|/mnt)/\S+"),
    ("a key or token", r"\b(?:gh[pousr]_|github_pat_|sk-|xox[abp]-|AKIA)[\w-]{6,}|\b[A-Fa-f0-9]{32,}\b|\b[\w-]{40,}\b"),
    ("an IP address", r"\b\d{1,3}(?:\.\d{1,3}){3}\b"),
    ("a phone number", r"(?<![\w.])\+?\d[\d\s-]{8,}\d\b"),
]


def private_words():
    """Every product name and private word this person has recorded, longest first."""
    found = set()
    files = [os.path.join(HOME, "private-words.txt")]
    path = os.path.join(HOME, "products.txt")
    if os.path.exists(path):
        files += [os.path.join(f.strip(), "private-words.txt") for f in open(path, encoding="utf-8") if f.strip()]
    for f in files:
        if os.path.exists(f):
            found.update(w.strip() for w in open(f, encoding="utf-8").read().splitlines() if w.strip())
    for g in read_jsonl("gaps.jsonl"):
        if g.get("product"):
            found.add(g["product"].strip())
    return sorted((w for w in found if len(w) >= 3), key=len, reverse=True)


def scrub(text, secret):
    """-> (text with private words replaced, list of what still looks private)."""
    for w in secret:
        text = re.sub(rf"(?i)(?<![\w]){re.escape(w)}(?![\w])", "the product", text)
    text = re.sub(r"\bthe product(?:\s+the product)+", "the product", text)
    problems = []
    for what, pattern in LEAKS:
        for m in re.finditer(pattern, text):
            if what == "an email address" and m.group(0).endswith("users.noreply.github.com"):
                continue
            if what == "a phone number" and sum(c.isdigit() for c in m.group(0)) < 9:
                continue
            problems.append(f"{what}: {m.group(0)[:40]}")
    return text, problems


# ---------- the asks ----------

def due():
    """Printed by `mine` once per session: the first-use choice, the weekly ask, the weekly update notice."""
    s = load_settings()
    out = []
    if not s.get("choice"):
        out.append(
            "SHARING, first use. Ask the user once, with the question pop-up, at a natural stop (never during a test):\n"
            "  \"This skill records its testing mistakes and improves itself for the way you work, on this machine. That's always on.\n"
            "   Should it also offer the general ones (never anything about your products) to the main skill, so everyone's copy gets better?\n"
            "   At most once a week, you see the exact text first, and nothing is sent without your OK.\"\n"
            "  Answers: \"Share, ask me weekly\" (suggest this) -> share on | \"Keep it on this machine\" -> share off | \"Ask me later\" -> share later")
    elif s["choice"] == "share" and s.get("snoozed_until", "") <= today() and s.get("asked", "") <= days_ago(WEEK):
        items = waiting()
        seen = s.setdefault("seen", {})
        for i in items:
            seen.setdefault(i["id"], today())
        save_settings(s)
        oldest = min((seen[i["id"]] for i in items), default=today())
        if len(items) >= ENOUGH or (items and oldest <= days_ago(WEEK)):
            kinds = {}
            for i in items:
                kinds[i["kind"]] = kinds.get(i["kind"], 0) + 1
            out.append(
                f"SHARING: {len(items)} things learned are waiting ({', '.join(f'{n} {k}' for k, n in kinds.items())}). "
                "Ask once, with the question pop-up, at a natural stop (never during a test), and run `share asked` right after asking:\n"
                "  Answers: \"Show me and send\" -> contribute preview, show the text, then contribute send after the OK | "
                "\"Later\" -> share later | \"Stop asking\" -> share off")
    out += update_notice(s)
    return "\n".join(out)


def update_notice(s):
    """Once a week: is the main skill newer than this copy? Read-only; sends nothing about the user."""
    if OFFLINE or not upstream() or s.get("update_checked", "") > days_ago(WEEK):
        return [s["update_note"]] if s.get("update_note") else []
    s["update_checked"], s["update_note"] = today(), ""
    note = ""
    if os.path.isdir(os.path.join(SKILL, ".git")) and shutil.which("git"):
        if run(["git", "-C", SKILL, "fetch", "--quiet"], timeout=20).returncode == 0:
            behind = run(["git", "-C", SKILL, "rev-list", "--count", "HEAD..@{u}"]).stdout.strip()
            if behind.isdigit() and int(behind):
                note = f"UPDATE: the main skill has {behind} newer commits. Tell the user in one line; `git -C \"{SKILL}\" pull` updates it."
    elif re.fullmatch(r"[0-9a-f]{12}", os.path.basename(SKILL)):
        try:
            req = urllib.request.Request(f"https://api.github.com/repos/{upstream()}/commits/HEAD",
                                         headers={"User-Agent": "qa-sweep", "Accept": "application/vnd.github.sha"})
            with urllib.request.urlopen(req, timeout=6) as r:
                latest = r.read().decode().strip()
            if latest[:12] != os.path.basename(SKILL):
                note = ("UPDATE: a newer version of the skill exists. Tell the user in one line: run `/plugin marketplace update qa-sweep`, "
                        "then `/reload-plugins` (or turn on auto-update for this marketplace in /plugin).")
        except Exception:
            pass
    s["update_note"] = note
    save_settings(s)
    return [note] if note else []


def share(args):
    """share on | off | later | asked | status"""
    s, what = load_settings(), (args[0] if args else "status")
    if what == "on":
        s.update(choice="share", asked=today())
        print("Sharing on: at most one ask a week, the exact text shown first. Learning on this machine continues either way.")
    elif what == "off":
        s.update(choice="local")
        print("Sharing off: the skill keeps learning on this machine and won't ask again. `share on` turns it back on.")
    elif what == "later":
        s.update(snoozed_until=(datetime.date.today() + datetime.timedelta(days=WEEK)).isoformat(), asked=today())
        print("Asked again in a week at the earliest.")
    elif what == "asked":
        s["asked"] = today()
        print("Noted.")
    elif what == "status":
        items = waiting()
        print(f"choice: {s.get('choice', 'not chosen yet')} | waiting to share: {len(items)} | last asked: {s.get('asked', '-')}"
              f" | main skill: {upstream() or 'unknown'}")
        return
    else:
        sys.exit("share on | off | later | asked | status")
    save_settings(s)


# ---------- preview and send ----------

def outbox():
    return os.path.join(HOME, "outbox", "next.json")


def preview(args):
    """contribute preview ['{"evidence": {"L1a2b3c": "what happened"}, "text": {"id": "reworded"}, "skip": [ids]}']"""
    edits = json.loads(args[0]) if args else {}
    items = [i for i in waiting(check_upstream=True) if i["id"] not in edits.get("skip", [])]
    if not items:
        print("Nothing new to share: everything is sent, kept private, or already in the main skill.")
        return
    secret, blocked = private_words(), []
    for i in items:
        i["text"] = edits.get("text", {}).get(i["id"], i["text"])
        i["evidence"] = edits.get("evidence", {}).get(i["id"], i.get("evidence", ""))
        i["text"], bad = scrub(i["text"], secret)
        i["evidence"], bad_e = scrub(i["evidence"], secret)
        bad += [f"evidence: {b}" for b in bad_e]
        if i["kind"] != "gap" and not i["evidence"]:
            bad.append("no evidence: one line on what went wrong in a real test")
        if bad:
            blocked.append((i["id"], bad))
    bundle = {"made": today(), "upstream": upstream(), "items": items, "blocked": bool(blocked)}
    os.makedirs(os.path.dirname(outbox()), exist_ok=True)
    with open(outbox(), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(bundle, fh, ensure_ascii=False, indent=1)
    print(f"To: {upstream()}   (saved as {outbox()})\n")
    for i in items:
        print(f"[{i['id']}] {i['kind']}" + {"rule": f" -> tree/{i.get('area')}.md › {i.get('group')}", "tip": f" -> tips/{i.get('area')}.md"}.get(i["kind"], ""))
        print(f"    {i['text']}")
        if i["evidence"]:
            print(f"    what happened: {i['evidence']}")
    if blocked:
        print("\nBLOCKED, fix these first (reword with \"text\"/\"evidence\" by id, or leave one out with \"skip\" or `contribute private <id>`):")
        for iid, bad in blocked:
            print(f"- {iid}: " + "; ".join(bad))
        return
    print("\nShow the user this text exactly. Only after their OK: contribute send")


def run(cmd, cwd=None, timeout=60):
    try:
        return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as e:
        return subprocess.CompletedProcess(cmd, 1, "", str(e))


def gh_login():
    if not shutil.which("gh") or not shutil.which("git"):
        return None
    r = run(["gh", "api", "user", "--jq", ".login + \" \" + (.id|tostring)"])
    return r.stdout.split() if r.returncode == 0 and r.stdout.strip() else None


def apply(work, items, who):
    """Write the items into a checkout of the main repo."""
    def edit(rel, change):
        path = os.path.join(work, rel)
        old = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(change(old))

    def append_line(line):
        return lambda old: old.rstrip("\n") + "\n" + line + "\n"

    def add_row(row):
        def change(old):
            lines = old.split("\n")
            last = max((n for n, l in enumerate(lines) if l.startswith("| **")), default=len(lines) - 1)
            return "\n".join(lines[:last + 1] + [row] + lines[last + 1:])
        return change

    def add_rule(item):
        def change(old):
            if not old:
                return f"# {item['title']}\n\n## {item['group']}\n{item['text']}\n"
            lines = old.rstrip("\n").split("\n")
            head = next((n for n, l in enumerate(lines) if l.strip() == f"## {item['group']}"), None)
            if head is None:
                return "\n".join(lines) + f"\n\n## {item['group']}\n{item['text']}\n"
            end = next((n for n in range(head + 1, len(lines)) if lines[n].startswith("#")), len(lines))
            while end > head + 1 and not lines[end - 1].strip():
                end -= 1
            return "\n".join(lines[:end] + [item["text"]] + lines[end:]) + "\n"
        return change

    for i in items:
        if i["kind"] == "lesson":
            edit("lessons.md", append_line(f"- {i['text']}"))
        elif i["kind"] == "words":
            edit("words.md", append_line(f"- {i['text']}"))
        elif i["kind"] == "mistake":
            edit("mistakes.md", add_row(i["text"]))
        elif i["kind"] == "rule":
            edit(f"tree/{i['area']}.md", add_rule(i))
        elif i["kind"] == "tip":
            edit(f"tips/{i['area']}.md", lambda old, i=i: (old or f"# {i['area'].capitalize()}\n\nRead only when testing on this platform.\n").rstrip("\n") + f"\n- {i['text']}\n")
    counts = {}
    for i in items:
        counts[i["kind"]] = counts.get(i["kind"], 0) + 1
    entry = f"- Learned from @{who}: " + ", ".join(f"{n} {k}{'s' if n > 1 else ''}" for k, n in counts.items()) + "."

    def changelog(old):
        if not old:
            old = "# Changelog\n\nNewest first. Every merge reaches users; this says what changed.\n"
        lines, heading = old.rstrip("\n").split("\n"), f"## {today()}"
        if heading in lines:
            n = lines.index(heading) + 1
            return "\n".join(lines[:n] + [entry] + lines[n:]) + "\n"
        first = next((n for n, l in enumerate(lines) if l.startswith("## ")), len(lines))
        before = lines[:first] + ([""] if lines[:first] and lines[first - 1].strip() else [])
        return "\n".join(before + [heading, entry, ""] + lines[first:]).rstrip("\n") + "\n"
    edit("CHANGELOG.md", changelog)
    return entry


def body_of(items):
    out = []
    for i in items:
        where = {"rule": f"tree/{i.get('area')}.md › {i.get('group')}", "tip": f"tips/{i.get('area')}.md"}.get(i["kind"], KINDS[i["kind"]])
        out.append(f"### {i['kind']} → `{where}`\n{i['text']}\n\n**What happened:** {i['evidence'] or '-'}\n")
    return "\n".join(out)


def send(args):
    """contribute send -> a pull request for lessons, mistakes, words and rules, an issue for gaps."""
    try:
        bundle = json.load(open(outbox(), encoding="utf-8"))
    except (OSError, ValueError):
        sys.exit("Nothing to send: run `contribute preview` first and show it to the user.")
    if bundle["blocked"]:
        sys.exit("Not sent: the preview is blocked. Fix it and preview again.")
    if bundle["made"] < days_ago(1):
        sys.exit("Not sent: the preview is older than a day. Preview again and show it to the user.")
    secret = private_words()
    for i in bundle["items"]:
        if scrub(i["text"], secret)[1] or scrub(i["evidence"], secret)[1] or scrub(i["text"], secret)[0] != i["text"]:
            sys.exit(f"Not sent: {i['id']} still looks private. Preview again.")
    repo, changes = bundle["upstream"], [i for i in bundle["items"] if i["kind"] != "gap"]
    gaps = [i for i in bundle["items"] if i["kind"] == "gap"]
    if OFFLINE or not repo:
        sys.exit("Not sent: offline, or the main skill's repository is unknown.")
    me, sent = gh_login(), []
    if changes:
        url = pull_request(repo, changes, me) if me else None
        if not url:
            url = issue_in_browser(repo, f"Learned: {len(changes)} lessons", body_of(changes) + ISSUE_NOTE)
        sent += [{"id": i["id"], "state": "sent", "url": url} for i in changes]
        print("Sent:", url)
    if gaps:
        title = f"Not covered yet: {gaps[0]['text'][:60]}" + (f" (+{len(gaps) - 1})" if len(gaps) > 1 else "")
        body = "The skill had no branch for these during real testing:\n\n" + "\n".join(f"- {g['text']}" for g in gaps)
        url = None
        if me:
            r = run(["gh", "issue", "create", "--repo", repo, "--title", title, "--body", body])
            url = r.stdout.strip().splitlines()[-1] if r.returncode == 0 and r.stdout.strip() else None
        url = url or issue_in_browser(repo, title, body)
        sent += [{"id": g["id"], "state": "sent", "url": url} for g in gaps]
        print("Gaps sent:", url)
    append_jsonl("shared.jsonl", sent)
    os.replace(outbox(), outbox().replace("next.json", f"sent-{today()}-{os.getpid()}.json"))


ISSUE_NOTE = "\n---\nSent from the issue form because the GitHub CLI wasn't signed in. The maintainer copies it into the skill."


def issue_in_browser(repo, title, body):
    url = f"https://github.com/{repo}/issues/new?" + urllib.parse.urlencode({"title": title, "body": body[:6000]})
    webbrowser.open(url)
    print("Opened a pre-filled issue in the browser. The user presses 'Submit new issue' to send it.")
    return url


def pull_request(repo, items, me):
    login, uid = me
    owner = repo.split("/")[0]
    work = tempfile.mkdtemp(prefix="qa-sweep-")
    git = ["git", "-c", "credential.helper=", "-c", "credential.helper=!gh auth git-credential"]
    try:
        if run(git + ["clone", "--quiet", f"https://github.com/{repo}.git", work], timeout=120).returncode:
            return None
        branch = f"learned/{today()}-{hashlib.sha1(''.join(i['id'] for i in items).encode()).hexdigest()[:6]}"
        run(["git", "checkout", "-q", "-b", branch], cwd=work)
        entry = apply(work, items, login)
        run(["git", "add", "-A"], cwd=work)
        email = f"{uid}+{login}@users.noreply.github.com"  # contributors' own email stays private
        if run(["git", "-c", f"user.name={login}", "-c", f"user.email={email}", "commit", "-q", "-m",
                f"Learned: {entry[2:]}"], cwd=work).returncode:
            return None
        remote, head = "origin", branch
        if login.lower() != owner.lower():
            if run(["gh", "repo", "fork", repo, "--clone=false"], timeout=120).returncode:
                return None
            fork = f"https://github.com/{login}/{repo.split('/')[1]}.git"
            run(["git", "remote", "add", "fork", fork], cwd=work)
            remote, head = "fork", f"{login}:{branch}"
        if run(git + ["push", "-q", remote, branch], cwd=work, timeout=120).returncode:
            return None
        r = run(["gh", "pr", "create", "--repo", repo, "--head", head, "--title", f"Learned: {entry[2:].rstrip('.')}",
                 "--body", "Lessons learned while testing, sent by the skill after the contributor approved the text.\n\n"
                 + body_of(items) + "\n- [x] Scrubbed of product names and private words\n- [x] CHANGELOG line added"], cwd=work)
        return r.stdout.strip().splitlines()[-1] if r.returncode == 0 and r.stdout.strip() else None
    finally:
        shutil.rmtree(work, ignore_errors=True)


def contribute(args):
    """contribute [list] | preview [json] | send | private <id> [<id> ...]"""
    what = args[0] if args else "list"
    if what == "list":
        items = waiting()
        for i in items:
            print(f"[{i['id']}] {i['kind']}: {i['text'][:110]}" + ("" if i.get("evidence") or i["kind"] == "gap" else "   (no evidence yet)"))
        print(f"({len(items)} waiting; `contribute preview` checks the main skill for duplicates and scrubs)")
    elif what == "preview":
        preview(args[1:])
    elif what == "send":
        send(args[1:])
    elif what == "private" and len(args) > 1:
        append_jsonl("shared.jsonl", [{"id": i, "state": "private"} for i in args[1:]])
        print("Kept on this machine, never offered:", ", ".join(args[1:]))
    else:
        sys.exit(contribute.__doc__)
