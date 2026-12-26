"""Share what the skill learned with its main repo, and notice when the main repo has news. Standard library only;
uses git and the GitHub CLI (gh) when present, and the browser otherwise.

Nothing leaves this machine by itself. `contribute preview` writes the exact text to the outbox and shows it;
`contribute send` sends only that file, and only after the user has approved it.

Files in the personal folder (~/.claude/kinfind-qa, or KINFIND_HOME; a folder from before the rename, ~/.claude/qa-sweep, keeps
working, see personal_home()):
  sharing.json   the user's choice (share / local), credit (github / anonymous), when they were last asked,
                 the weekly update check, and which changelog lines they have already been told about
  shared.jsonl   what was sent, merged or kept private, so nothing is offered or announced twice
  tips/*.md      what a platform won't allow, the way around it, and platform-only tips (android.md, windows.md ...),
                 one line each under a '## Topic' heading, like the skill's own tips/ (written by `improve` with a platform)
  learned.jsonl  what went wrong behind each general lesson (written by `improve`), sent as its evidence
  products.txt   product folders seen by `improve`, whose private-words.txt protect every lesson
  outbox/        the last preview, exactly as it would be sent, and every bundle sent (sent-*.json)

In the main skill, confirmations.json counts how many testers found the same item on their own ("me too").
It is keyed by item_key() and only ever carries text the skill already has.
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
import glob
import webbrowser

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = "kinfind-qa"
OLD_NAME = "qa-sweep"  # the skill's name before it became Kinfind


def env(name, default=None):
    """KINFIND_<name>, or the old QA_SWEEP_<name>, so setups made before the rename keep working."""
    return os.environ.get(f"KINFIND_{name}") or os.environ.get(f"QA_SWEEP_{name}") or default


def personal_home():
    """~/.claude/kinfind-qa, or the folder in KINFIND_HOME. Someone who used the skill when it was qa-sweep keeps everything
    it learned: ~/.claude/qa-sweep is used as it is for as long as ~/.claude/kinfind-qa doesn't exist. Nothing is moved."""
    if env("HOME"):
        return env("HOME")
    base = os.path.join(os.path.expanduser("~"), ".claude")
    new, old = os.path.join(base, NAME), os.path.join(base, OLD_NAME)
    return old if os.path.isdir(old) and not os.path.exists(new) else new


HOME = personal_home()
OFFLINE = env("OFFLINE") == "1"
WEEK = 7
ENOUGH = 3  # things waiting before the weekly ask
KINDS = {"lesson": "lessons.md", "mistake": "mistakes.md", "words": "words.md", "rule": "tree", "tip": "tips", "gap": "issue"}
NAMES = {"lesson": ("lesson", "lessons"), "mistake": ("kind of mistake", "kinds of mistake"), "words": ("group of similar words", "groups of similar words"),
         "rule": ("rule", "rules"), "tip": ("tip", "tips"), "confirmation": ("confirmation", "confirmations")}
ITEM_FILES = ("lessons.md", "mistakes.md", "words.md")
ITEM_DIRS = ("tree", "packs", "tips")
METHOD_FILES = ("SKILL.md", "hunt.md", "decide.md", "learn.md", "share.md")  # the skill's own instructions: what they say is known too
TIPS_ABOUT = ("What {platform} won't allow, the way around it, and testing tips. Read when planning, building or testing on it; "
              "look up what you need with `find {name} <words>`. One line each, under its topic.")
PITCH = ("What goes: general lessons, kinds of mistake, similar words, test rules, platform tips and coverage gaps; never anything about your products. "
         "Why: a bug you learned to catch then gets caught on everyone's products. "
         "What you get: once merged it's in every copy (your other machines and your team's too), updates bring back what other testers shared, "
         "and the changelog can name you if you want. "
         "Your control: you see the exact text first, private words are removed, nothing goes without your OK, and you can stop any time.")


def today():
    return datetime.date.today().isoformat()


def days_ago(n):
    return (datetime.date.today() - datetime.timedelta(days=n)).isoformat()


def upstream():
    """owner/repo of the main skill: KINFIND_UPSTREAM, else the repository in .claude-plugin/plugin.json."""
    if env("UPSTREAM"):
        return env("UPSTREAM")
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
    """Called by `improve` for every general lesson or tip: keep what went wrong (the evidence) and where private words live.
    folder is "-" when there is no product folder yet."""
    append_jsonl("learned.jsonl", [{"text": record["change"].strip(), "wrong": record.get("wrong", ""), "why": record.get("why", ""),
                                    **({"replaced": record["replaced"]} if record.get("replaced") else {})}])
    if folder == "-":
        return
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


def core(text):
    """norm() without the "(lead)" label, so a tip keeps matching once it loses the label."""
    return norm(re.sub(r"\s*\(lead\)", " ", text, flags=re.I))


def item_head(line):
    """The part of an item line that names it: the bold rule or mistake name, else the whole line.
    A bold label such as "**Limit:**" names nothing, so a line that starts with one counts whole."""
    line = re.sub(r"^\s*-\s+", "", line.strip())
    m = re.match(r"\|?\s*\*\*(.+?)\*\*", line)
    return m.group(1) if m and not m.group(1).rstrip().endswith(":") else line


def tips_header(name):
    platform = name.replace("-", " ").capitalize()
    return f"# {platform}\n\n" + TIPS_ABOUT.format(platform=platform, name=name) + "\n"


def add_tip(old, name, text, topic=""):
    """The text of tips/<name>.md with one more tip. With a topic it goes last under '## <topic>' (made at the end if
    missing); without one it goes at the end of the file, as before topics existed."""
    lines = (old or tips_header(name)).rstrip("\n").split("\n")
    line = f"- {text.strip()}"
    if not topic:
        return "\n".join(lines + [line]) + "\n"
    head = next((n for n, l in enumerate(lines) if l.strip().lower() == f"## {topic.strip()}".lower()), None)
    if head is None:
        return "\n".join(lines + ["", f"## {topic.strip()}", line]) + "\n"
    end = next((n for n in range(head + 1, len(lines)) if lines[n].startswith("#")), len(lines))
    while end > head + 1 and not lines[end - 1].strip():
        end -= 1
    return "\n".join(lines[:end] + [line] + lines[end:]) + "\n"


def item_key(line):
    """Stable key of an item in the skill, used by confirmations.json."""
    return hashlib.sha1(core(item_head(line)).encode()).hexdigest()[:10]


def counted(counts):
    """{"lesson": 3, "tip": 1} -> '3 lessons and 1 tip'."""
    parts = [f"{n} {NAMES.get(k, (k, k))[n != 1]}" for k, n in counts.items() if n]
    if not parts:
        return ""
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]


def contributions(changelog):
    """-> [{"date", "who" ('@login' or ''), "counts", "key"}] for every changelog line a tester's share added."""
    out, date = [], ""
    phrases = {name: k for k, pair in NAMES.items() for name in pair}
    phrases.update({"mistake": "mistake", "mistakes": "mistake", "words": "words", "wordss": "words"})
    for line in (changelog or "").splitlines():
        m = re.match(r"## (\d{4}-\d{2}-\d{2})", line)
        if m:
            date = m.group(1)
            continue
        m = re.match(r"- Learned from (@[\w-]+|a tester): (.+?)\.?\s*$", line.strip())
        if not (m and date):
            continue
        counts = {}
        for part in re.split(r",\s*|\s+and\s+", m.group(2)):
            pm = re.match(r"(\d+)\s+(.+)", part.strip())
            if pm and pm.group(2) in phrases:
                counts[phrases[pm.group(2)]] = counts.get(phrases[pm.group(2)], 0) + int(pm.group(1))
        if counts:
            out.append({"date": date, "who": m.group(1) if m.group(1).startswith("@") else "", "counts": counts,
                        "key": hashlib.sha1(f"{date} {line.strip()}".encode()).hexdigest()[:8]})
    return out


def from_testers(entries):
    """'3 lessons and 1 tip from 2 shares (1 named tester)': only what the changelog says."""
    total = {}
    for e in entries:
        for k, n in e["counts"].items():
            total[k] = total.get(k, 0) + n
    named = len({e["who"].lower() for e in entries if e["who"]})
    who = f"{len(entries)} share{'s' if len(entries) != 1 else ''}" + (f", {named} named tester{'s' if named != 1 else ''}" if named else "")
    return f"{counted(total)} from testers ({who})"


def community(changelog, now=None):
    """'In the last 30 days ...' from the changelog alone, or '' when it holds no share from that time."""
    now = now or datetime.date.today()
    since = (now - datetime.timedelta(days=30)).isoformat()
    recent = [e for e in contributions(changelog) if e["date"] >= since]
    if not recent:
        return ""
    named = {e["who"].lower() for e in recent if e["who"]}
    unnamed = sum(not e["who"] for e in recent)
    if not unnamed:
        return (f"In the last 30 days, {len(named)} tester{'s' if len(named) != 1 else ''} shared what they learned"
                + (f" ({len(recent)} times)." if len(recent) != len(named) else "."))
    return (f"In the last 30 days, testers shared what they learned {len(recent)} time{'s' if len(recent) != 1 else ''}"
            + (f" ({len(named)} named, {unnamed} without a name)." if named else "."))


def skill_text(rel, root=None):
    path = os.path.join(root or SKILL, rel)
    if not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def parse_rules(path):
    from hunt import parse  # same reader as the skill's own trees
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
        platform, topic = os.path.splitext(os.path.basename(path))[0], ""
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("## "):
                    topic = line[3:].strip()
                elif line.startswith("- "):
                    add("tip", line[2:], area=platform, **({"topic": topic} if topic else {}))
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
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "kinfind-qa"}), timeout=6) as r:
            return r.read().decode("utf-8")
    except Exception:
        return None


def is_item_file(rel):
    return rel in ITEM_FILES or rel.split("/")[0] in ITEM_DIRS


def already_known(items):
    """Lines the skill already has, this copy plus the main repo when online: core(line) -> (file, line)."""
    texts = []
    for rel in ITEM_FILES + METHOD_FILES:
        texts.append((rel, skill_text(rel)))
        if any(KINDS[i["kind"]] == rel for i in items):
            texts.append((rel, fetch(rel) or ""))
    for d in ITEM_DIRS:
        for p in sorted(__import__("glob").glob(os.path.join(SKILL, d, "*.md"))):
            texts.append((f"{d}/{os.path.basename(p)}", skill_text(f"{d}/{os.path.basename(p)}")))
    for i in items:
        if i["kind"] in ("rule", "tip"):
            rel = f"{'tree' if i['kind'] == 'rule' else 'tips'}/{i['area']}.md"
            texts.append((rel, fetch(rel) or ""))
    known = {}
    for rel, t in texts:
        for line in t.splitlines():
            line = re.sub(r"^\s*-\s+", "", line)
            if len(core(line)) > 12:
                old = known.get(core(line))
                if not old or (not is_item_file(old[0]) and is_item_file(rel)):
                    known[core(line)] = (rel, line.strip())
    return known


def is_duplicate(item, known):
    """-> (file, line) of what the skill already has that says the same, or None."""
    n = core(item["text"])
    if n in known:
        return known[n]
    if item["kind"] in ("lesson", "gap"):
        mine = set(n.split())
        for k, where in known.items():
            theirs = set(k.split())
            if mine and len(mine & theirs) / len(mine | theirs) >= 0.8:
                return where
    return None


def ledger():
    out = {}
    for r in read_jsonl("shared.jsonl"):
        out[r["id"]] = r
    return out


DONE = ("sent", "private", "merged")


def waiting(check_upstream=False, confirms=None):
    """Candidates not yet sent, not kept private, and not already in the skill.
    With a list in `confirms`, what the skill already has goes there as a "me too": the skill's own text and key only."""
    done = ledger()
    items = [i for i in candidates() if done.get(i["id"], {}).get("state") not in DONE
             and not (done.get(i["id"], {}).get("state") == "submit" and done[i["id"]].get("date", "") > days_ago(SUBMIT_DAYS))]
    if not items:
        return []
    known = already_known(items) if check_upstream else already_known([])
    fresh = []
    for i in items:
        where = is_duplicate(i, known)
        if not where:
            fresh.append(i)
        elif confirms is not None and i["kind"] != "gap" and is_item_file(where[0]):
            confirms.append({"id": i["id"], "kind": i["kind"], "file": where[0], "text": where[1], "key": item_key(where[1])})
        elif check_upstream:
            append_jsonl("shared.jsonl", [{"id": i["id"], "state": "sent", "note": "already in the main skill"}])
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

FIRST_USE = (
    "SHARING, first use. Ask the user once, with the question pop-up, at a natural stop (never during a test):\n"
    "  \"This skill records its testing mistakes and improves itself for the way you work, on this machine. That's always on.\n"
    "   Should it also offer the general ones to the main skill, so everyone's copy gets better? At most once a week.\"\n"
    "  Add, short and in plain words: {pitch}\n"
    "  Answers: \"Share, ask me weekly\" (suggest this) -> share on | \"Keep it on this machine\" -> share off | \"Ask me later\" -> share later")


def pitch():
    """What the share question says: what goes, why, what the user gets, their control, and the 30-day count when the changelog has one."""
    recent = community(skill_text("CHANGELOG.md"))
    return PITCH + (f" {recent}" if recent else "")


def capped(s):
    """True when the user said no, or was asked (or said later) less than a week ago."""
    return s.get("choice") == "local" or s.get("snoozed_until", "") > today() or s.get("asked", "") > days_ago(WEEK)


def short(text, n=90):
    text = " ".join(text.split())
    return text if len(text) <= n else text[:n - 1].rstrip() + "…"


def due():
    """Printed by `mine` once per session: the first-use choice, the weekly ask, what the user's shares became, the update notices."""
    s = load_settings()
    out = []
    if not s.get("choice") and not capped(s):
        out.append(FIRST_USE.format(pitch=pitch()))
    elif s.get("choice") == "share" and not capped(s):
        items = waiting()
        seen = s.setdefault("seen", {})
        for i in items:
            seen.setdefault(i["id"], today())
        oldest = min((seen[i["id"]] for i in items), default=today())
        if len(items) >= ENOUGH or (items and oldest <= days_ago(WEEK)):
            kinds = {}
            for i in items:
                kinds[i["kind"]] = kinds.get(i["kind"], 0) + 1
            out.append(
                f"SHARING: {len(items)} things learned are waiting ({counted(kinds)}). "
                "Ask once, with the question pop-up, at a natural stop (never during a test), and run `share asked` right after asking.\n"
                f"  Say what is waiting, and short and in plain words: {pitch()}\n"
                "  Answers: \"Show me and send\" -> contribute preview, show the text, then contribute send after the OK | "
                "\"Later\" -> share later | \"Stop asking\" -> share off")
    out += merged_notes()
    out += update_notice(s)
    save_settings(s)
    return "\n".join(out)


def offer(text):
    """Called by `improve` right after it saved a general lesson: one line, at most once a day and only inside the weekly limit."""
    s = load_settings()
    if capped(s) or s.get("offered") == today() or is_duplicate({"kind": "lesson", "text": text}, already_known([])):
        return ""
    s["offered"] = today()
    save_settings(s)
    if not s.get("choice"):
        return ("SHARE-OFFER: this lesson could help every tester. Sharing isn't chosen yet: at the next natural stop (never during a test), "
                "ask the first-use question (share.md), naming this lesson as the example.")
    return ("SHARE-OFFER: this lesson could help every tester. At the next natural stop (never during a test), ask with the pop-up, with the "
            "pitch from share.md, whether to include it in this week's share, then run `share asked`. Answers: \"Show me and send\" -> contribute preview | "
            "\"Later\" -> share later | \"Stop asking\" -> share off")


def sent_items():
    """(file, item) for everything in the bundles this person sent."""
    out = []
    for path in sorted(__import__("glob").glob(os.path.join(HOME, "outbox", "sent-*.json"))):
        try:
            with open(path, encoding="utf-8") as fh:
                out += [(path, i) for i in json.load(fh).get("items", [])]
        except (OSError, ValueError):
            continue
    return out


def merged_notes():
    """What this person sent that the skill now has: one line per sent bundle, shown once."""
    done, known, groups = ledger(), None, {}
    for path, i in sent_items():
        if i["kind"] == "gap" or done.get(i["id"], {}).get("state") not in ("sent", "submit"):
            continue
        known = known if known is not None else already_known([])
        where = is_duplicate(i, known)
        if where and is_item_file(where[0]):
            groups.setdefault(path, []).append(i)
    out = []
    for hits in groups.values():
        kinds = {}
        for i in hits:
            kinds[i["kind"]] = kinds.get(i["kind"], 0) + 1
        what = f"{NAMES[hits[0]['kind']][0]} \"{short(hits[0]['text'], 80)}\" is" if len(hits) == 1 else \
            f"{counted(kinds)} (e.g. \"{short(hits[0]['text'], 80)}\") are"
        out.append(f"MERGED: your {what} now in the skill for everyone. Tell the user in one line.")
    if groups:
        append_jsonl("shared.jsonl", [{"id": i["id"], "state": "merged"} for hits in groups.values() for i in hits])
    return out


CONTENT = ["lessons.md", "mistakes.md", "words.md", "tips", "tree", "packs"]


def is_git():
    return os.path.exists(os.path.join(SKILL, ".git")) and shutil.which("git")


def marketplace():
    """The marketplace this plugin copy was installed from (plugins/cache/<marketplace>/<plugin>/<version>): "qa-sweep" for
    someone who installed it before the rename, else "kinfind-qa"."""
    parts = os.path.normpath(SKILL).split(os.sep)
    return parts[-3] if len(parts) >= 4 and parts[-4] == "cache" else NAME


def this_copy():
    """What names this copy: its git commit, or its plugin cache folder."""
    if is_git():
        return run(["git", "-C", SKILL, "rev-parse", "HEAD"]).stdout.strip()
    base = os.path.basename(SKILL)
    return base if re.fullmatch(r"[0-9a-f]{12}", base) else ""


def item_lines(root):
    lines = []
    for rel in ITEM_FILES:
        lines += skill_text(rel, root).splitlines()
    for d in ITEM_DIRS:
        for p in sorted(__import__("glob").glob(os.path.join(root, d, "*.md"))):
            lines += skill_text(os.path.relpath(p, root), root).splitlines()
    return [line for line in lines if line.startswith(("- ", "| **"))]


def added_since(old):
    """Item lines this copy gained since `old` (a commit, or the previous plugin folder). [] when that can't be known."""
    if not old:
        return []
    if is_git():
        r = run(["git", "-C", SKILL, "diff", "-U0", "--no-color", old, "HEAD", "--", *CONTENT])
        return [line[1:] for line in r.stdout.splitlines() if line.startswith(("+- ", "+| **"))] if r.returncode == 0 else []
    previous = os.path.join(os.path.dirname(SKILL), old)
    if not os.path.isdir(previous) or os.path.abspath(previous) == SKILL:
        return []
    before = set(item_lines(previous))
    return [line for line in item_lines(SKILL) if line not in before]


def example(lines):
    """One short item from what is new, not one of this person's own."""
    own = {core(i["text"]) for _, i in sent_items()}
    fit = [item_head(line) for line in lines if core(line) not in own and len(item_head(line).split()) >= 6]
    return short(min(fit, key=len), 90) if fit else ""


def update_notice(s):
    """Every session: did this copy just get newer, and what did that bring? Once a week: is the main skill newer than this copy?
    Read-only; sends nothing about the user. Counts come only from changelog lines, the example only from lines really added."""
    now, out = this_copy(), []
    local = contributions(skill_text("CHANGELOG.md"))
    if "news_seen" not in s:  # first run: what is already here isn't news
        s["news_seen"] = [e["key"] for e in local]
    fresh = [e for e in local if e["key"] not in s["news_seen"]]
    if fresh:
        sample = example(added_since(s.get("head", "")))
        recent = community(skill_text("CHANGELOG.md"))
        out.append(f"UPDATED: this copy now has {from_testers(fresh)}" + (f", e.g. \"{sample}\"" if sample else "") + "."
                   + (f" {recent}" if recent else "") + " Tell the user in one line.")
        s["news_seen"] += [e["key"] for e in fresh]
    if now:
        s["head"] = now
    if s.get("update_note") and s.get("update_head") != now:  # updated since the note was written
        s["update_note"] = ""
    if OFFLINE or not upstream() or s.get("update_checked", "") > days_ago(WEEK):
        return out + ([s["update_note"]] if s.get("update_note") else [])
    s["update_checked"], s["update_note"], s["update_head"] = today(), "", now
    note, theirs, added = "", "", []
    if is_git():
        if run(["git", "-C", SKILL, "fetch", "--quiet"], timeout=20).returncode == 0:
            behind = run(["git", "-C", SKILL, "rev-list", "--count", "HEAD..@{u}"]).stdout.strip()
            if behind.isdigit() and int(behind):
                note = f"UPDATE: the main skill has {behind} newer commits. Tell the user in one line, with what it brings; `git -C \"{SKILL}\" pull` updates it."
                theirs = run(["git", "-C", SKILL, "show", "@{u}:CHANGELOG.md"]).stdout
                r = run(["git", "-C", SKILL, "diff", "-U0", "--no-color", "HEAD", "@{u}", "--", *CONTENT])
                added = [line[1:] for line in r.stdout.splitlines() if line.startswith(("+- ", "+| **"))]
    elif re.fullmatch(r"[0-9a-f]{12}", os.path.basename(SKILL)):
        try:
            req = urllib.request.Request(f"https://api.github.com/repos/{upstream()}/commits/HEAD",
                                         headers={"User-Agent": "kinfind-qa", "Accept": "application/vnd.github.sha"})
            with urllib.request.urlopen(req, timeout=6) as r:
                latest = r.read().decode().strip()
            if latest[:12] != os.path.basename(SKILL):
                note = ("UPDATE: a newer version of the skill exists. Tell the user in one line, with what it brings: run "
                        f"`/plugin marketplace update {marketplace()}`, then `/reload-plugins` (or turn on auto-update for this marketplace in /plugin).")
                theirs = fetch("CHANGELOG.md") or ""
                have = set(skill_text("lessons.md").splitlines())
                added = [line for line in (fetch("lessons.md") or "").splitlines() if line.startswith("- ") and line not in have]
        except Exception:
            pass
    if note and theirs:
        ahead = [e for e in contributions(theirs) if e["key"] not in {x["key"] for x in local}]
        if ahead:
            sample = example(added)
            note += f"\n  It brings {from_testers(ahead)}" + (f", e.g. \"{sample}\"" if sample else "") + "."
            s["news_seen"] += [e["key"] for e in ahead]
        recent = community(theirs)
        note += f" {recent}" if recent else ""
    s["update_note"] = note
    return out + ([note] if note else [])


def share(args):
    """share on | off | later | asked | credit github|anonymous | status"""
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
    elif what == "credit" and len(args) > 1 and args[1] in CREDIT:
        s["credit"] = args[1]
        print(f"Credit: {CREDIT[args[1]]}")
    elif what == "status":
        items = waiting()
        print(f"choice: {s.get('choice', 'not chosen yet')} | credit: {s.get('credit', 'not chosen yet (anonymous)')} | waiting to share: {len(items)}"
              f" | last asked: {s.get('asked', '-')} | main skill: {upstream() or 'unknown'}")
        recent = community(skill_text("CHANGELOG.md"))
        if recent:
            print(recent)
        return
    else:
        sys.exit(share.__doc__)
    save_settings(s)


CREDIT = {"github": "the changelog names your GitHub login (\"Learned from @you\").",
          "anonymous": "the changelog says \"a tester\". The pull request itself still shows your GitHub account."}


# ---------- preview and send ----------

def tip_place(item):
    return f"tips/{item.get('area')}.md" + (f" › {item['topic']}" if item.get("topic") else "")


def outbox():
    return os.path.join(HOME, "outbox", "next.json")


def preview(args):
    """contribute preview ['{"evidence": {"L1a2b3c": "what happened"}, "text": {"id": "reworded"}, "skip": [ids]}']"""
    edits, found = (json.loads(args[0]) if args else {}), []
    items = [i for i in waiting(check_upstream=True, confirms=found) if i["id"] not in edits.get("skip", [])]
    confirms = list({c["key"]: c for c in found if c["id"] not in edits.get("skip", [])}.values())
    if not items and not confirms:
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
    bundle = {"made": today(), "upstream": upstream(), "items": items, "confirms": confirms, "blocked": bool(blocked)}
    os.makedirs(os.path.dirname(outbox()), exist_ok=True)
    with open(outbox(), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(bundle, fh, ensure_ascii=False, indent=1)
    print(f"To: {upstream()}   (saved as {outbox()})\n")
    for i in items:
        print(f"[{i['id']}] {i['kind']}" + {"rule": f" -> tree/{i.get('area')}.md › {i.get('group')}", "tip": f" -> {tip_place(i)}"}.get(i["kind"], ""))
        print(f"    {i['text']}")
        if i["evidence"]:
            print(f"    what happened: {i['evidence']}")
    if confirms:
        print("\nConfirms (\"me too\": the skill has these already and you found them on your own; only the skill's own text and its key go):")
        for c in confirms:
            print(f"[{c['id']}] {c['file']}: {short(c['text'], 110)}")
    credit = load_settings().get("credit")
    changes = [i for i in items if i["kind"] != "gap"]
    if changes or confirms:
        if credit:
            print(f"\nChangelog line: {changelog_entry(changes, confirms, '<your GitHub login>' if credit == 'github' else None)}")
        else:
            print(f"\nChangelog line: {changelog_entry(changes, confirms, None)}\n"
                  "CREDIT not chosen yet (no name unless they choose). Ask once, in the same pop-up as the OK: name them in the changelog "
                  "(`share credit github`: \"Learned from @their-login\") or not (`share credit anonymous`)? The pull request shows their GitHub account either way.")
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


def changelog_entry(items, confirms, who):
    """The CHANGELOG line of one share. who: a GitHub login, or None for no name."""
    counts = {}
    for i in items:
        counts[i["kind"]] = counts.get(i["kind"], 0) + 1
    if confirms:
        counts["confirmation"] = len(confirms)
    return f"- Learned from {'@' + who if who else 'a tester'}: {counted(counts)}."


CONFIRMATIONS_ABOUT = ("How many testers found the same item on their own (\"me too\"), keyed by item_key() of its text in share.py. "
                       "Written by `contribute confirm` and by shares; a tip loses \"(lead)\" at 2.")


def record_confirmations(root, keys):
    """Maintainer side, used when merging: one more independent confirmation per key. -> what changed, one line each.
    A confirmation carries nothing new: the key of an item the skill already has. An item labelled "(lead)" loses the label at 2."""
    path = os.path.join(root, "confirmations.json")
    data = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    data.setdefault("about", CONFIRMATIONS_ABOUT)
    data.setdefault("items", {})
    index = {}
    rels = list(ITEM_FILES) + [os.path.relpath(p, root).replace("\\", "/") for d in ITEM_DIRS
                               for p in sorted(__import__("glob").glob(os.path.join(root, d, "*.md")))]
    for rel in rels:
        for n, line in enumerate(skill_text(rel, root).split("\n")):
            if line.startswith(("- ", "| **")):
                index.setdefault(item_key(line), (rel, n))
    out = []
    for key in dict.fromkeys(keys):
        if key not in index:
            out.append(f"{key}: not in the skill's files, skipped")
            continue
        rel, n = index[key]
        lines = skill_text(rel, root).split("\n")
        entry = data["items"].setdefault(key, {"count": 0})
        entry["count"] += 1
        if entry["count"] >= 2 and re.search(r"\(lead\)", lines[n]):
            lines[n] = re.sub(r"\s*\(lead\)", "", lines[n])
            with open(os.path.join(root, rel), "w", encoding="utf-8", newline="\n") as fh:
                fh.write("\n".join(lines))
            out.append(f"{key}: {rel} no longer a lead ({entry['count']} testers confirmed it)")
        else:
            out.append(f"{key}: confirmed by {entry['count']} tester{'s' if entry['count'] != 1 else ''}")
        entry.update(file=rel, text=item_head(lines[n]), last=today())
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1, sort_keys=True)
        fh.write("\n")
    return out


def apply(work, items, who, confirms=()):
    """Write the items into a checkout of the main repo. who: the GitHub login to name, or None."""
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
            edit(f"tips/{i['area']}.md", lambda old, i=i: add_tip(old, i["area"], i["text"], i.get("topic", "")))
    if confirms:
        record_confirmations(work, [c["key"] for c in confirms])
    entry = changelog_entry(items, confirms, who)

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


def body_of(items, confirms=(), credit=None):
    out = []
    for i in items:
        where = {"rule": f"tree/{i.get('area')}.md › {i.get('group')}", "tip": tip_place(i)}.get(i["kind"], KINDS[i["kind"]])
        out.append(f"### {i['kind']} → `{where}`\n{i['text']}\n\n**What happened:** {i['evidence'] or '-'}\n")
    if confirms:
        out.append("### Confirms (already in the skill, found again on its own)\n"
                   + "\n".join(f"- `{c['file']}`: {c['text']} (key `{c['key']}`)" for c in confirms) + "\n")
    if credit:
        out.append("**Credit:** " + ("name me in the changelog." if credit == "github" else "no name in the changelog.") + "\n")
    return "\n".join(out)


def send(args):
    """contribute send -> a pull request for lessons, mistakes, words, rules, tips and confirmations, an issue for gaps.
    Credit follows `share credit` (no name until the user chooses github). A send either reaches GitHub whole or stops and
    says which step failed in GitHub's own words: nothing it didn't deliver is marked sent, and the approved text stays in
    the outbox for an identical retry. Without the GitHub CLI, a browser issue takes whole items up to the form's limit."""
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
    confirms = bundle.get("confirms", [])
    for c in confirms:  # a confirmation carries only the skill's own text and its key
        if c["key"] != item_key(c["text"]) or scrub(c["text"], secret)[1]:
            sys.exit(f"Not sent: confirmation {c['id']} doesn't match the skill's own text. Preview again.")
    credit = load_settings().get("credit", "anonymous")
    repo, changes = bundle["upstream"], [i for i in bundle["items"] if i["kind"] != "gap"]
    gaps = [i for i in bundle["items"] if i["kind"] == "gap"]
    if OFFLINE or not repo:
        sys.exit("Not sent: offline, or the main skill's repository is unknown.")
    me = gh_login()
    if not me:
        return send_in_browser(bundle, repo, changes, confirms, gaps, credit)
    if changes or confirms:
        url, problem = pull_request(repo, changes, me, confirms, credit)
        if not url:
            sys.exit(f"Not sent: {problem}\nNothing was marked sent; the approved text is kept. Fix that, then run "
                     "`contribute send` again (within a day; after that, preview again).")
        append_jsonl("shared.jsonl", [{"id": i["id"], "state": "sent", "url": url} for i in changes]
                     + [{"id": c["id"], "state": "sent", "note": "confirmed", "url": url} for c in confirms])
        print("Sent:", url)
        archive(bundle, changes, confirms)
        bundle["items"], bundle["confirms"] = gaps, []
        finish_outbox(bundle)  # if the gaps issue fails next, a retry sends only the gaps
    if gaps:
        url, problem = gh_issue(repo, *gaps_issue(gaps))
        if not url:
            sys.exit(f"Gaps not sent: {problem}\nThey stay waiting; run `contribute send` again to send them.")
        append_jsonl("shared.jsonl", [{"id": g["id"], "state": "sent", "url": url} for g in gaps])
        print("Gaps sent:", url)
        archive(bundle, gaps)
        bundle["items"] = []
        finish_outbox(bundle)


ISSUE_NOTE = "\n---\nSent from the issue form because the GitHub CLI isn't set up on that computer. The maintainer copies it into the skill."
FORM_LIMIT = 6000  # characters of body a pre-filled issue link carries safely
SUBMIT_DAYS = 14  # an item put in a browser issue is offered again after this, if it still isn't in the skill


def archive(bundle, items, confirms=()):
    """File what went as sent-*.json, the copy `mine` reads to say when it reached the skill."""
    done = {**bundle, "items": list(items), "confirms": list(confirms)}
    path = outbox().replace("next.json", f"sent-{today()}-{os.getpid()}-{len(glob.glob(outbox().replace('next.json', 'sent-*')))}.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(done, fh, ensure_ascii=False, indent=1)


def finish_outbox(bundle):
    """Keep what is left for the next send, or remove the outbox when everything went."""
    if bundle["items"] or bundle.get("confirms"):
        keep_outbox(bundle)
    elif os.path.exists(outbox()):
        os.remove(outbox())


def keep_outbox(bundle):
    with open(outbox(), "w", encoding="utf-8") as fh:
        json.dump(bundle, fh, ensure_ascii=False, indent=1)


def gaps_issue(gaps):
    title = f"Not covered yet: {gaps[0]['text'][:60]}" + (f" (+{len(gaps) - 1})" if len(gaps) > 1 else "")
    return title, "The skill had no branch for these during real testing:\n\n" + "\n".join(f"- {g['text']}" for g in gaps)


def fit(items, render, limit=FORM_LIMIT):
    """The longest run of whole items, in order, whose rendered body fits the limit. Never cuts an item."""
    n = 0
    while n < len(items) and len(render(items[:n + 1])) <= limit:
        n += 1
    return items[:n]


def send_in_browser(bundle, repo, changes, confirms, gaps, credit):
    """No GitHub CLI: one pre-filled issue per send, holding whole items only. What it holds is marked "submit" (offered
    again after SUBMIT_DAYS unless it reaches the skill); the rest stays in the outbox for the next send."""
    if changes or confirms:
        both = [("c", c) for c in confirms] + [("i", i) for i in changes]
        render = lambda part: body_of([x for k, x in part if k == "i"], [x for k, x in part if k == "c"], credit) + ISSUE_NOTE
        part = fit(both, render)
        if not part:
            sys.exit(f"Not sent: {both[0][1]['id']} alone is longer than the issue form takes. Shorten it with "
                     "`contribute preview '{\"text\": {...}}'` or keep it with `contribute private <id>`.")
        took_i, took_c = [x for k, x in part if k == "i"], [x for k, x in part if k == "c"]
        title = "Learned: " + changelog_entry(took_i, took_c, None).split(": ", 1)[1].rstrip(".")
        url = issue_in_browser(repo, title, render(part))
        append_jsonl("shared.jsonl", [{"id": x["id"], "state": "submit", "url": url} for x in took_i + took_c])
        archive(bundle, took_i, took_c)
        left_i = [i for i in changes if i not in took_i]
        left_c = [c for c in confirms if c not in took_c]
        bundle["items"], bundle["confirms"] = left_i + gaps, left_c
        if left_i or left_c:
            finish_outbox(bundle)
            rest = len(both) - len(part)
            print(f"This issue holds {len(part)} of {len(both)}; {rest} {'stays' if rest == 1 else 'stay'} waiting. Press 'Submit new "
                  "issue', then run `contribute send` again for the next part.")
            return
    if gaps:
        part = fit(gaps, lambda g: gaps_issue(g)[1])
        if part:
            url = issue_in_browser(repo, *gaps_issue(part))
            append_jsonl("shared.jsonl", [{"id": g["id"], "state": "submit", "url": url} for g in part])
            archive(bundle, part)
            print("Gaps: press 'Submit new issue' to send them.")
        bundle["items"], bundle["confirms"] = [g for g in gaps if g not in part], []
    finish_outbox(bundle)


def issue_in_browser(repo, title, body):
    url = f"https://github.com/{repo}/issues/new?" + urllib.parse.urlencode({"title": title, "body": body})
    webbrowser.open(url)
    print("Opened a pre-filled issue in the browser. The user presses 'Submit new issue' to send it.")
    return url


def said(step, r):
    """One line for a failed step, in the tool's own words."""
    words = (r.stderr or r.stdout or "").strip().splitlines()
    return f"{step} failed: {words[-1] if words else 'no message (exit ' + str(r.returncode) + ')'}"


def with_body(args, body, cwd=None, timeout=120):
    """Run gh with a long body from a file: a command line has a length limit (about 32,000 characters on Windows)."""
    fd, path = tempfile.mkstemp(suffix=".md")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(body)
        return run(args + ["--body-file", path], cwd=cwd, timeout=timeout)
    finally:
        os.remove(path)


def gh_issue(repo, title, body):
    r = with_body(["gh", "issue", "create", "--repo", repo, "--title", title], body)
    if r.returncode == 0 and r.stdout.strip():
        return r.stdout.strip().splitlines()[-1], None
    return None, said("Opening the issue", r)


def open_pr(repo, head):
    """The open pull request for this branch, if there is one (a slow create can succeed after the wait ends)."""
    r = run(["gh", "pr", "list", "--repo", repo, "--head", head.split(":")[-1], "--state", "open", "--json", "url", "--jq", ".[0].url"])
    return r.stdout.strip() if r.returncode == 0 and r.stdout.strip().startswith("http") else None


def pull_request(repo, items, me, confirms=(), credit="anonymous"):
    """(url, None) once the pull request is open, or (None, "<step> failed: <the tool's words>"). The branch name comes from
    the items, so a retry of the same send updates the same branch and reuses its pull request."""
    login, uid = me
    owner = repo.split("/")[0]
    work = tempfile.mkdtemp(prefix="kinfind-qa-")
    git = ["git", "-c", "credential.helper=", "-c", "credential.helper=!gh auth git-credential"]
    branch = f"learned/{today()}-{hashlib.sha1(''.join(i['id'] for i in list(items) + list(confirms)).encode()).hexdigest()[:6]}"
    try:
        r = run(git + ["clone", "--quiet", f"https://github.com/{repo}.git", work], timeout=120)
        if r.returncode:
            return None, said("Copying the main skill", r)
        run(["git", "checkout", "-q", "-b", branch], cwd=work)
        entry = apply(work, items, login if credit == "github" else None, confirms)
        run(["git", "add", "-A"], cwd=work)
        email = f"{uid}+{login}@users.noreply.github.com"  # contributors' own email stays private
        r = run(["git", "-c", f"user.name={login}", "-c", f"user.email={email}", "commit", "-q", "-m", entry[2:]], cwd=work)
        if r.returncode:
            return None, said("Saving the change", r)
        remote, head = "origin", branch
        if login.lower() != owner.lower():
            r = run(["gh", "repo", "fork", repo, "--clone=false"], timeout=120)
            if r.returncode:
                return None, said("Making your copy of the repository", r)
            run(["git", "remote", "add", "fork", f"https://github.com/{login}/{repo.split('/')[1]}.git"], cwd=work)
            remote, head = "fork", f"{login}:{branch}"
        r = run(git + ["push", "-q", "--force", remote, branch], cwd=work, timeout=120)  # a retry updates its own branch
        if r.returncode:
            return None, said(f"Sending branch {branch}", r)
        url = open_pr(repo, head)
        if url:
            return url, None
        r = with_body(["gh", "pr", "create", "--repo", repo, "--head", head, "--title", entry[2:].rstrip(".")],
                      "Lessons learned while testing, sent by the skill after the contributor approved the text.\n\n"
                      + body_of(items, confirms) + "\n- [x] Scrubbed of product names and private words\n- [x] CHANGELOG line added",
                      cwd=work)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip().splitlines()[-1], None
        url = open_pr(repo, head)  # made after all, e.g. the answer came after the wait
        return (url, None) if url else (None, said(f"Opening the pull request (branch {branch} is on GitHub; "
                                                    "the next send reuses it)", r))
    finally:
        shutil.rmtree(work, ignore_errors=True)


def contribute(args):
    """contribute [list] | preview [json] | send | private <id> [<id> ...] | confirm <key> [<key> ...] (maintainer, when merging by hand)"""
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
    elif what == "confirm" and len(args) > 1:
        for line in record_confirmations(SKILL, args[1:]):
            print(line)
        print("Add the CHANGELOG line too, e.g. \"- Learned from a tester: 1 confirmation.\"")
    else:
        sys.exit(contribute.__doc__)
