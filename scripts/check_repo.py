"""Checks every pull request runs: file formats, the SKILL.md header, confirmations.json, a privacy scan, duplicates, the
CHANGELOG line, and a self-test of hunt.py in throwaway folders. Standard library only.  python -X utf8 scripts/check_repo.py [--base <git sha>]"""
import datetime
import glob
import json
import os
import io
import contextlib
import urllib.parse
import re
import shutil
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
        for where, problem in tips_problems(text(rel)):
            bad(f"{rel}{where}", problem)
    for rel in (".claude-plugin/plugin.json", ".claude-plugin/marketplace.json"):
        try:
            data = json.loads(text(rel))
            if "version" in data or any("version" in p for p in data.get("plugins", [])):
                bad(rel, "no version: every commit is a release")
        except ValueError as e:
            bad(rel, f"not valid JSON ({e})")


def tips_problems(txt):
    """-> [(':line', problem)] for a tips file: '# Platform', a short note, then '## Topic' headings, each holding
    tips of one line that starts with '- ' (sharing reads only those lines)."""
    lines, out, topic, items = txt.splitlines(), [], None, 0
    if not lines or not lines[0].startswith("# "):
        return [("", "starts with '# Platform'")]
    started = False
    for n, line in enumerate(lines, 1):
        if line.startswith("## "):
            if topic and not items:
                out.append((f":{topic[0]}", f"topic '{topic[1]}' holds no tips"))
            topic, items, started = (n, line[3:].strip()), 0, True
        elif line.startswith("- "):
            items, started = items + 1, True
        elif line.startswith("#") and n > 1:
            out.append((f":{n}", "only '## Topic' headings below the title"))
        elif started and line.strip():
            out.append((f":{n}", "each tip is one line starting with '- '; no second line"))
    if topic and not items:
        out.append((f":{topic[0]}", f"topic '{topic[1]}' holds no tips"))
    return out


def header_problems(txt):
    """What would stop a YAML reader, Claude Code's included, from reading a SKILL.md header. Standard library only, so it
    checks the one form the header uses: a '---' line, one 'key: value' per line, a closing '---' line."""
    lines = txt.splitlines()
    if not lines or lines[0].strip() != "---":
        return ["it must start with a '---' line"]
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if end is None:
        return ["it has no closing '---' line"]
    found, out = {}, []
    for n, line in enumerate(lines[1:end], 2):
        m = re.fullmatch(r"([a-z][a-z0-9_-]*): (.*)", line)
        if not m:
            out.append(f"line {n} isn't 'key: value' on one line")
            continue
        key, value = m.group(1), m.group(2).strip()
        if key in found:
            out.append(f"line {n}: {key} is there twice")
        found[key] = value
        if value[:1] in ("'", '"'):
            if len(value) < 2 or value[-1] != value[0]:
                out.append(f"line {n}: {key} opens a quote it doesn't close")
            continue
        if value[:1] and value[0] in ",[]{}#&*!|>%@`" or re.match(r"[-?:](\s|$)", value):
            out.append(f"line {n}: {key} starts with '{value[0]}', which YAML reads as syntax; put the value in quotes")
        if ": " in value or value.endswith(":"):
            out.append(f"line {n}: {key} has ': ' inside, which YAML reads as a second key; use ' - ' or put the value in quotes")
        if "\t" in value:
            out.append(f"line {n}: {key} has a tab; use spaces")
        if " #" in value:
            out.append(f"line {n}: {key} has ' #', and YAML drops everything after it as a comment")
    for key in ("name", "description"):
        if not found.get(key):
            out.append(f"{key} is missing or empty")
    if len(found.get("description", "")) > 1024:
        out.append(f"description has {len(found['description'])} characters; Claude Code reads at most 1,024")
    return out


def header():
    for problem in header_problems(text("SKILL.md")):
        bad("SKILL.md header", problem)


def item_files(root=ROOT):
    rels = list(share.ITEM_FILES)
    for d in share.ITEM_DIRS:
        rels += [os.path.relpath(p, root).replace("\\", "/") for p in sorted(glob.glob(os.path.join(root, d, "*.md")))]
    return rels


def confirmations(root=ROOT, where="confirmations.json"):
    """Each entry: a key from share.item_key(), an item still in its file, a whole count of 1 or more, no "(lead)" from 2 on."""
    path = os.path.join(root, "confirmations.json")
    if not os.path.exists(path):
        return
    try:
        data = json.load(open(path, encoding="utf-8"))
    except ValueError as e:
        return bad(where, f"not valid JSON ({e})")
    if not isinstance(data.get("items"), dict):
        return bad(where, "needs \"items\": {key: {count, file, text}}")
    for key, v in data["items"].items():
        if not re.fullmatch(r"[0-9a-f]{10}", key) or not isinstance(v, dict):
            bad(where, f"{key}: a key is 10 characters from share.item_key()")
            continue
        if not isinstance(v.get("count"), int) or v["count"] < 1:
            bad(where, f"{key}: count is a whole number, 1 or more")
        if share.item_key(str(v.get("text", ""))) != key:
            bad(where, f"{key}: the key doesn't match its text")
        if v.get("file") not in item_files(root):
            bad(where, f"{key}: file must be one of the skill's item files")
            continue
        lines = [line for line in share.skill_text(v["file"], root).splitlines()
                 if line.startswith(("- ", "| **")) and share.item_key(line) == key]
        if not lines:
            bad(where, f"{key}: no longer in {v['file']} (reworded? move the count to the new key)")
        elif v.get("count", 0) >= 2 and "(lead)" in lines[0]:
            bad(where, f"{key}: confirmed by {v['count']} testers, so {v['file']} drops its \"(lead)\" label")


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
    secret = share.env("PRIVATE_WORDS", "")  # KINFIND_PRIVATE_WORDS: maintainer's own private words, never committed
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
    content = {f for f in changed if f in ("lessons.md", "mistakes.md", "words.md") + share.METHOD_FILES or f.startswith(("tree/", "packs/", "tips/", "scripts/"))}
    if content and "CHANGELOG.md" not in changed:
        bad("CHANGELOG.md", "add a line under today's date saying what changed")


def self_test():
    home, prod = tempfile.mkdtemp(), tempfile.mkdtemp()
    env = {**{k: v for k, v in os.environ.items() if not k.startswith(("KINFIND_", "QA_SWEEP_"))},
           "KINFIND_HOME": home, "KINFIND_OFFLINE": "1", "KINFIND_UPSTREAM": "owner/repo", "PYTHONIOENCODING": "utf-8"}
    with open(os.path.join(prod, "private-words.txt"), "w", encoding="utf-8") as fh:
        fh.write("Acme\n")

    def hunt(*args, ok=True, want=None, never=None, root=ROOT):
        r = subprocess.run([sys.executable, "-X", "utf8", os.path.join(root, "scripts", "hunt.py"), *args], env=env,
                           capture_output=True, text=True, encoding="utf-8")
        out = r.stdout + r.stderr
        if (r.returncode == 0) != ok or (want and want not in out) or (never and never in out):
            bad("self-test", f"hunt.py {' '.join(args)[:60]} -> exit {r.returncode}: {out.strip()[:300]}")
        return r.stdout

    def settings(**change):
        path = os.path.join(home, "sharing.json")
        s = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
        s.update(change)
        json.dump(s, open(path, "w", encoding="utf-8"))

    def personal(rel, line):
        os.makedirs(os.path.dirname(os.path.join(home, rel)), exist_ok=True)
        with open(os.path.join(home, rel), "a", encoding="utf-8") as fh:
            fh.write(line + "\n")

    # the rename: someone who used the skill as qa-sweep keeps their folder and their old settings
    user = tempfile.mkdtemp()
    os.makedirs(os.path.join(user, ".claude", "qa-sweep"))
    with open(os.path.join(user, ".claude", "qa-sweep", "lessons.md"), "w", encoding="utf-8") as fh:
        fh.write("# Your lessons\n\n- A lesson kept from before the rename.\n")
    plain = {k: v for k, v in env.items() if not k.startswith("KINFIND_")}
    for name, change in (("the old folder", {"HOME": user, "USERPROFILE": user}),
                         ("QA_SWEEP_HOME", {"QA_SWEEP_HOME": os.path.join(user, ".claude", "qa-sweep"), "HOME": home, "USERPROFILE": home})):
        r = subprocess.run([sys.executable, "-X", "utf8", os.path.join(ROOT, "scripts", "hunt.py"), "mine"],
                           env={**plain, **change, "QA_SWEEP_OFFLINE": "1"}, capture_output=True, text=True, encoding="utf-8")
        if "A lesson kept from before the rename" not in r.stdout:
            bad("self-test", f"after the rename, {name} should still be read: {(r.stdout + r.stderr).strip()[:200]}")
    if os.path.exists(os.path.join(user, ".claude", "kinfind-qa")):
        bad("self-test", "with only the old folder there, nothing should make a new one")

    hunt("find", "photo", "format")
    hunt("show", "forms")
    # platform tips: find looks up only the named platform and shows each tip under its topic; the platform alone lists topics
    hunt("find", "android", "alarm", "doze", want="android › Running on time while the phone sleeps all night: **Limit:**", never="windows ›")
    hunt("find", "android", want="android: Running on time")
    hunt("find", "outside", "services", "refused", want="outside-services › ")
    hunt("mine", want="SHARING, first use")
    hunt("mine", want="What you get:")  # the first-use ask carries the pitch
    hunt("improve", prod, '{"wrong":"w","found_by":"user","why":"y","change":"Check Acme twice","scope":"general"}', ok=False, want="private")
    hunt("improve", prod, '{"wrong":"Acme retry said try again forever","found_by":"user","why":"y","change":"Read every message after a retry.","scope":"general"}',
          want="SHARE-OFFER")  # sharing not chosen yet: offered at the lesson moment
    hunt("share", "on")
    hunt("improve", prod, '{"wrong":"Skipped the second tab","found_by":"user","why":"one tab only","change":"Open the same page in two tabs and change it in one.","scope":"general"}',
          never="SHARE-OFFER")  # asked today: the weekly limit holds
    hunt("contribute", "list", want="Read every message after a retry")
    hunt("contribute", "preview", want="the product retry")  # evidence scrubbed: 'Acme' replaced
    hunt("contribute", "preview", want="Learned from a tester")  # no name until the user chooses
    hunt("share", "credit", "github")
    hunt("contribute", "preview", want="Learned from @<your GitHub login>")
    hunt("contribute", "send", ok=False, want="offline")

    # a limit found while building: saved as one tip under its topic, found again by `find`, shared under its topic
    limit = '"change":"**Limit:** test os drops a waiting job after a night idle. **Way around:** wake it with the clock alarm. (lead)"'
    hunt("improve", "-", '{"wrong":"the job never ran","found_by":"user","why":"platform limit",' + limit + ',"scope":"general","platform":"testos","topic":"Waking up"}',
          want="tips/testos.md › Waking up")
    hunt("improve", "-", '{"wrong":"again","found_by":"user","why":"platform limit",' + limit + ',"scope":"general","platform":"testos","topic":"Waking up"}',
          ok=False, want="already says this")
    hunt("improve", "-", '{"wrong":"w","found_by":"user","why":"y","change":"**Limit:** Acme hides it.","scope":"general","platform":"testos"}',
          ok=False, want="private")  # no product folder: every recorded private word still blocks
    hunt("improve", prod, '{"wrong":"w","found_by":"user","why":"y","change":"a\\nb","scope":"general","platform":"testos"}', ok=False, want="one line")
    hunt("tips", "testos", want="(yours)")  # a change check gets the person's own tips, from wherever their folder is
    hunt("tips", "outside-services", want="===== outside-services")
    hunt("prefs")  # prints the person's preferences, or says there are none yet
    old = subprocess.run([sys.executable, "-X", "utf8", os.path.join(ROOT, "scripts", "sweep.py"), "find", "photo", "format"],
                         env=env, capture_output=True, text=True, encoding="utf-8")
    if old.returncode != 0 or "match" not in old.stdout:  # the old name still runs, for habits from before the rename
        bad("self-test", f"sweep.py (old name) -> exit {old.returncode}: {(old.stdout + old.stderr).strip()[:300]}")
    hunt("new", "-", "x", ok=False, want="needs the product's hunts folder")
    if os.path.exists(os.path.join(ROOT, "-")):
        bad("self-test", "a command given '-' made a folder called '-' in the skill")
    mine_tips = open(os.path.join(home, "tips", "testos.md"), encoding="utf-8").read()
    if "## Waking up\n- **Limit:** test os drops" not in mine_tips or tips_problems(mine_tips):
        bad("self-test", f"improve with a platform should write one tip under its topic: {mine_tips[:300]}")
    hunt("find", "testos", "night", "idle", want="testos (yours) › Waking up: **Limit:**")
    hunt("contribute", "preview", want="tips/testos.md › Waking up")

    # a tip close to one already there waits until the call says: the same (replaces) or different
    near = '"change":"**Limit:** test os drops a waiting job after one idle night. **Way around:** wake it using the clock alarm."'
    tip = '{"wrong":"w","found_by":"user","why":"platform limit",' + near + ',"scope":"general","platform":"testos","topic":"Waking up"'
    hunt("improve", "-", tip + "}", ok=False, want="may already say this")
    hunt("improve", "-", tip + ',"replaces":"**Limit:** nothing starts so"}', ok=False, want="starts with")
    hunt("improve", "-", tip + ',"replaces":"**Limit:** test os drops a waiting job after a night"}', want="Replaced your old tip")
    mine_tips = open(os.path.join(home, "tips", "testos.md"), encoding="utf-8").read()
    if "after one idle night" not in mine_tips or "after a night idle" in mine_tips or mine_tips.count("- **Limit:**") != 1:
        bad("self-test", f"replaces should put the new wording in the old tip's place: {mine_tips[:300]}")
    hunt("improve", "-", tip.replace("one idle night", "one idle night, test1") + ',"different":true}', want="Saved to")
    skill_tip = next(t for t in text("tips/android.md").splitlines() if t.startswith("- **Limit:**"))
    hunt("improve", "-", '{"wrong":"w","found_by":"user","why":"platform limit","change":"test2","scope":"general","platform":"android","replaces":'
         + json.dumps(skill_tip[2:60]) + "}", ok=False, want="the skill's")
    # the person's copy of a tip the skill has is shown once, from the skill, and stays in their file
    personal("tips/android.md", skill_tip + " (lead)")
    hunt("tips", "android", want="1 of your tips not shown")
    if skill_tip not in open(os.path.join(home, "tips", "android.md"), encoding="utf-8").read():
        bad("self-test", "hiding a copy must not remove it from the person's file")
    os.remove(os.path.join(home, "tips", "android.md"))  # so the "me too" test below sees only its own lesson

    # "me too": an item the skill has already goes as a confirmation, with the skill's own text
    skill_lesson = next(line for line in text("lessons.md").splitlines() if line.startswith("- "))
    personal("lessons.md", skill_lesson)
    preview = hunt("contribute", "preview", want="Confirms")
    bundle = json.load(open(os.path.join(home, "outbox", "next.json"), encoding="utf-8"))
    if [c["text"] for c in bundle.get("confirms", [])] != [skill_lesson[2:]] or "confirmation" not in preview:
        bad("self-test", f"the confirmation should carry only the skill's own lesson: {bundle.get('confirms')}")

    # what the user sent and the skill now has is announced once; changelog news is announced once
    os.makedirs(os.path.join(home, "outbox"), exist_ok=True)
    json.dump({"items": [{"id": "Ltest01", "kind": "lesson", "text": skill_lesson[2:], "evidence": "e"}]},
              open(os.path.join(home, "outbox", "sent-test.json"), "w", encoding="utf-8"))
    with open(os.path.join(home, "shared.jsonl"), "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"id": "Ltest01", "state": "sent"}) + "\n")
    settings(news_seen=[])
    hunt("mine", want="MERGED: your lesson")
    hunt("mine", never="MERGED")
    if share.contributions(text("CHANGELOG.md")):
        settings(news_seen=[])
        hunt("mine", want="UPDATED: this copy now has")
        hunt("mine", never="UPDATED")

    # the maintainer side: confirmations counted in a copy of the repo; a lead loses its label at 2; find/show say so
    copy = os.path.join(tempfile.mkdtemp(), "skill")
    shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git", "__pycache__"))
    tip = "- When a check depends on a timer, wait the whole time once before calling it broken. (lead)"
    with open(os.path.join(copy, "tips", "windows.md"), "a", encoding="utf-8") as fh:
        fh.write(tip + "\n")
    # a shared tip lands under its topic heading (made when missing); one without a topic goes at the end, as before
    share.apply(copy, [{"kind": "tip", "area": "android", "topic": "Screens", "text": "Shared tip one. (lead)"},
                       {"kind": "tip", "area": "android", "topic": "New topic", "text": "Shared tip two. (lead)"},
                       {"kind": "tip", "area": "newos", "text": "Shared tip three. (lead)"}], None)
    got = share.skill_text("tips/android.md", copy)
    screens = got.split("## Screens\n", 1)[-1].split("\n## ", 1)[0]
    if "- Shared tip one. (lead)" not in screens or "## New topic\n- Shared tip two. (lead)" not in got or tips_problems(got) \
            or not share.skill_text("tips/newos.md", copy).rstrip().endswith("- Shared tip three. (lead)"):
        bad("self-test", "a shared tip should land under its topic heading in the skill's tips file")
    rule = next(m.group(1) for m in re.finditer(r"^- \*\*(.+?)\*\*", text("tree/forms.md"), re.M))
    for key in (share.item_key(tip), share.item_key(tip), share.item_key(rule)):
        hunt("contribute", "confirm", key, root=copy, want="confirm")
    if "(lead)" in share.skill_text("tips/windows.md", copy):
        bad("self-test", "a tip confirmed by 2 testers still says (lead)")
    hunt("show", "forms", rule.rstrip(".").split()[0], root=copy, want="(confirmed by 1 tester)")
    before = len(problems)
    confirmations(copy, "self-test confirmations.json")
    if len(problems) > before:
        return
    data = json.load(open(os.path.join(copy, "confirmations.json"), encoding="utf-8"))
    data["items"][share.item_key(tip)]["count"] = 0
    json.dump(data, open(os.path.join(copy, "confirmations.json"), "w", encoding="utf-8"))
    confirmations(copy, "self-test bad confirmations.json")
    if len(problems) == before:
        bad("self-test", "a confirmations.json with a count of 0 should fail")
    else:
        del problems[before:]


def unit_test():
    log = "## 2026-12-10\n- Learned from @ann: 2 lessons, 1 tip.\n- Learned from a tester: 1 kind of mistake and 2 confirmations.\n## 2026-10-01\n- Learned from @bo: 1 rule.\n"
    now = datetime.date(2026, 12, 19)
    found = share.contributions(log)
    if [e["counts"] for e in found] != [{"lesson": 2, "tip": 1}, {"mistake": 1, "confirmation": 2}, {"rule": 1}]:
        bad("unit-test", f"contributions: {found}")
    if share.community(log, now) != "In the last 30 days, testers shared what they learned 2 times (1 named, 1 without a name).":
        bad("unit-test", f"community: {share.community(log, now)}")
    if share.community(log, datetime.date(2027, 6, 1)):
        bad("unit-test", "community must say nothing when the changelog has no share from the last 30 days")
    if share.changelog_entry([{"kind": "tip"}], [{"key": "x"}], None) != "- Learned from a tester: 1 tip and 1 confirmation.":
        bad("unit-test", "changelog_entry without a name")
    if share.item_key("- **Every format works.** a; b") != share.item_key("Every format works") or \
            share.item_key("- A tip. (lead)") != share.item_key("A tip."):
        bad("unit-test", "item_key must not change with variations or the (lead) label")
    a, b = "- **Limit:** one thing. **Way around:** x.", "- **Limit:** another thing. **Way around:** x. (lead)"
    if share.item_key(a) == share.item_key(b) or share.item_key(b) != share.item_key(b.replace(" (lead)", "")):
        bad("unit-test", "item_key must tell apart tips that start with the same bold label, and ignore (lead)")
    if tips_problems("# P\n\nAbout.\n\n## T\n- **Limit:** a.\n  **Way around:** b.\n") == [] or tips_problems("# P\n\n## T\n## U\n- a\n") == [] or \
            tips_problems("# P\n\nAbout.\n\n## T\n- a\n\n## U\n- b\n"):
        bad("unit-test", "tips_problems must refuse a tip on two lines and an empty topic, and pass topics with one-line tips")
    if header_problems("---\nname: x\ndescription: " + "a" * 1025 + "\n---\n") == []:
        bad("unit-test", "header_problems must refuse a description over 1,024 characters")
    if header_problems("---\nname: x\ndescription: Kinfind: find one bug\n---\n") == [] or \
            header_problems("---\nname: x\ndescription: Find bugs #1\n---\n") == [] or \
            header_problems("---\nname: x\ndescription: Kinfind - find one bug, catch its whole family.\n---\n"):
        bad("unit-test", "header_problems must catch ': ' and ' #' in a plain value and pass a plain one")
    if share.marketplace() != "kinfind-qa":  # a git checkout, not a plugin copy
        bad("unit-test", f"marketplace() outside the plugin cache should be kinfind-qa: {share.marketplace()}")



def send_test():
    """contribute send with GitHub faked: a long body goes as a file, a failing step stops and names itself with nothing
    marked sent, a retry reuses the branch and a late pull request, and the browser route never cuts an item."""
    import types
    saved = {k: getattr(share, k) for k in ("run", "gh_login", "apply", "HOME", "OFFLINE", "webbrowser")}
    home = tempfile.mkdtemp()
    calls, script, opened = [], [], []

    def fake_run(cmd, cwd=None, timeout=60):
        if "--body-file" in cmd:
            cmd = cmd + ["<" + open(cmd[cmd.index("--body-file") + 1], encoding="utf-8").read() + ">"]
        calls.append(cmd)
        for match, code, out, err in script:
            if all(m in cmd for m in match):
                return subprocess.CompletedProcess(cmd, code, out, err)
        return subprocess.CompletedProcess(cmd, 0, "", "")

    def bundle(n, size):
        items = [{"id": f"T{k}", "kind": "tip", "area": "android", "topic": "T", "text": f"Tip {k} " + "plain words " * (size // 12), "evidence": "e"}
                 for k in range(n)]
        os.makedirs(os.path.join(home, "outbox"), exist_ok=True)
        json.dump({"blocked": [], "made": share.today(), "upstream": "owner/repo", "items": items, "confirms": []},
                  open(share.outbox(), "w", encoding="utf-8"))

    def shared():
        path = os.path.join(home, "shared.jsonl")
        return [json.loads(l) for l in open(path, encoding="utf-8")] if os.path.exists(path) else []

    def send():
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                share.send([])
            return ""
        except SystemExit as e:
            return str(e)
    try:
        share.run, share.HOME, share.OFFLINE = fake_run, home, False
        share.apply = lambda work, items, who, confirms=(): "- Learned from a tester: tips."
        share.webbrowser = types.SimpleNamespace(open=lambda url: opened.append(url))
        share.gh_login = lambda: ("tester", "1")
        # 1. today's size: the body goes as a file, no argument near the command-line limit
        bundle(80, 500)
        script[:] = [(["pr", "create"], 0, "https://github.com/owner/repo/pull/9\n", "")]
        out = send()
        if out or not any("--body-file" in c for c in calls) or max(len(a) for c in calls for a in c if not a.startswith("<")) > 2000:
            bad("send-test", f"a long pull request must pass its body as a file: {out[:200]}")
        if len([r for r in shared() if r["state"] == "sent"]) != 80 or os.path.exists(share.outbox()):
            bad("send-test", "a delivered send marks every item sent and clears the outbox")
        # 2. a failing step stops, names itself in the tool's words, marks nothing, keeps the approved text
        if os.path.exists(os.path.join(home, "shared.jsonl")): os.remove(os.path.join(home, "shared.jsonl"))
        bundle(3, 50)
        calls.clear()
        script[:] = [(["push"], 1, "", "remote: Permission denied\n")]
        out = send()
        if "Sending branch" not in out or "Permission denied" not in out or shared() or not os.path.exists(share.outbox()):
            bad("send-test", f"a failed push must say so, mark nothing and keep the outbox: {out[:200]}")
        if any("issues/new" in u for u in opened):
            bad("send-test", "with the CLI signed in, a failure must not fall back to the browser")
        if not any("push" in c and "--force" in c for c in calls):
            bad("send-test", "the push must update the branch, so a retry of the same send reuses it")
        # 3. a pull request made after the wait is found, not sent twice
        script[:] = [(["pr", "create"], 1, "", "timed out\n"), (["pr", "list"], 0, "https://github.com/owner/repo/pull/10\n", "")]
        out = send()
        if out or not any(r.get("url", "").endswith("/pull/10") for r in shared()):
            bad("send-test", f"a pull request that exists after a failed create must be used: {out[:200]}")
        # 4. no CLI: one browser issue with whole items only; the rest waits; items come back after SUBMIT_DAYS
        if os.path.exists(os.path.join(home, "shared.jsonl")): os.remove(os.path.join(home, "shared.jsonl"))
        share.gh_login = lambda: None
        bundle(3, 2500)
        script[:] = []
        out = send()
        body = urllib.parse.parse_qs(urllib.parse.urlparse(opened[-1]).query)["body"][0]
        left = json.load(open(share.outbox(), encoding="utf-8"))["items"] if os.path.exists(share.outbox()) else []
        if body.count("### tip") != 2 or ("plain words " * (2500 // 12)).rstrip() not in body or [i["id"] for i in left] != ["T2"]:
            bad("send-test", f"the browser issue must hold whole items up to the limit and keep the rest: {len(body)} chars, left {left}")
        if {r["state"] for r in shared()} != {"submit"} or "CLI isn't set up" not in body:
            bad("send-test", "items in a browser issue are 'submit', not sent, and the note says why the form was used")
    finally:
        for k, v in saved.items():
            setattr(share, k, v)
        shutil.rmtree(home, ignore_errors=True)


if __name__ == "__main__":
    base = sys.argv[sys.argv.index("--base") + 1] if "--base" in sys.argv and len(sys.argv) > sys.argv.index("--base") + 1 else ""
    for step in (formats, header, confirmations, privacy, duplicates, lambda: changelog(base), unit_test, send_test, self_test):
        step()
    if problems:
        print("FAILED\n- " + "\n- ".join(problems))
        sys.exit(1)
    print("OK")
