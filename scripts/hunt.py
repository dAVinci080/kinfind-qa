"""Read and update QA trees and product maps without loading whole files. Standard library only.

Tree files (tree/*.md, packs/*.md):
  # Area
  ## Thing > Action
  - **Rule that must always be true.** variation; variation; *common variation
Extra indented lines under a rule belong to it.

Tips files (tips/*.md, one per platform, e.g. android.md, outside-services.md):
  # Platform
  ## Topic
  - **Limit:** what the platform won't allow. **Way around:** what works instead. Proven: <OS/device>.   (or "(lead)")
  - A testing tip, one line.
`find` searches them next to the trees.

What is learned or personal never goes in the skill itself, so an update can't overwrite it. It lives in
~/.claude/kinfind-qa (or the folder in KINFIND_HOME; a ~/.claude/qa-sweep from before the rename keeps working): lessons.md, preferences.md, mistakes.md, words.md, gaps.jsonl, tree/*.md, tips/*.md.
Sharing the general part of it with the main skill is in share.py.
"""
import collections
import datetime
import glob
import json
import os
import re
import sys

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from share import HOME  # noqa: E402  (one place decides the personal folder, old name included)
TREES = [p for d in ((SKILL, "tree"), (SKILL, "packs"), (HOME, "tree")) for p in sorted(glob.glob(os.path.join(*d, "*.md")))]
STATES = ("works", "fails", "not tested", "not applicable")


def parse(path):
    """Yield (thing > action, rule, body) for every rule in a tree file."""
    group = rule = ""
    body = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip()
            m = re.match(r"- \*\*(.+?)\*\*\s*(.*)", line)
            if (m or line.startswith("#")) and rule:
                yield group, rule, body
                rule, body = "", []
            if m:
                rule, body = m.group(1).rstrip("."), [m.group(2)] if m.group(2) else []
            elif line.startswith("## "):
                group = line[3:]
            elif rule and line.startswith(" "):
                body.append(line.strip())
    if rule:
        yield group, rule, body


def words(args):
    return [w.lower() for a in args for w in a.split()]


def name(path):
    return os.path.splitext(os.path.basename(path))[0]


def label(path):
    return name(path) + (" (yours)" if path.startswith(HOME) else "")


def stem(word):
    for end in ("ing", "ed", "es", "s"):
        if word.endswith(end) and len(word) - len(end) >= 4:
            word = word[:-len(end)]
            return word[:-1] if end in ("ing", "ed") and word[-1] == word[-2] else word
    return word


def similar():
    """Every word -> the words that mean nearly the same (words.md in the skill and in the personal folder)."""
    same = collections.defaultdict(set)
    for path in (os.path.join(SKILL, "words.md"), os.path.join(HOME, "words.md")):
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                for line in fh:
                    if line.startswith("- "):
                        group = [w.strip().lower() for w in line[2:].split(",") if w.strip()]
                        for w in group:
                            same[stem(w)].update(group)
    return same


def has(text, options):
    return any(re.search(rf"\b{re.escape(stem(o))}", text) for o in options)


def confirmed():
    """rule -> ' (confirmed by N testers)', from the skill's confirmations.json."""
    try:
        with open(os.path.join(SKILL, "confirmations.json"), encoding="utf-8") as fh:
            counts = {k: v.get("count", 0) for k, v in json.load(fh).get("items", {}).items()}
    except (OSError, ValueError):
        counts = {}
    if not counts:
        return lambda rule: ""
    from share import item_key

    def note(rule):
        n = counts.get(item_key(rule), 0)
        return f" (confirmed by {n} tester{'s' if n != 1 else ''})" if n >= 1 else ""
    return note


def search(want):
    """-> (rules with every word, rules with every word or a similar one, rules with only some of them), best first."""
    same, exact, alike, partly, note = similar(), [], [], [], confirmed()
    for path in TREES:
        for group, rule, body in parse(path):
            head, text = f"{name(path)} {group} {rule}".lower(), " ".join(body).lower()
            line, score, n_exact, n_alike = f"{label(path)} › {group} › {rule}{note(rule)}", 0, 0, 0
            for w in want:
                near = same.get(stem(w), ())
                if has(head, [w]) or has(text, [w]):
                    n_exact += 1
                    score += 6 if has(head, [w]) else 3
                elif has(head, near) or has(text, near):
                    n_alike += 1
                    score += 2 if has(head, near) else 1
            if n_exact == len(want):
                exact.append((-score, line))
            elif n_exact + n_alike == len(want):
                alike.append((-score, line))
            elif n_exact + n_alike:
                partly.append((-(n_exact + n_alike), -score, line))
    return [[row[-1] for row in sorted(rows)] for rows in (exact, alike, partly)]


def tip_files():
    """platform -> its tips files, the skill's first, then the personal folder's."""
    out = collections.defaultdict(list)
    for d in (SKILL, HOME):
        for p in sorted(glob.glob(os.path.join(d, "tips", "*.md"))):
            out[name(p).lower()].append(p)
    return out


def tips_cmd(args):
    """tips <platform> -> the whole tips file for one platform: the skill's, then this person's own, from wherever their
    folder is (new name, old name, or KINFIND_HOME). What a change check reads. Without a platform: the platforms there are."""
    files = tip_files()
    if not args:
        print("Platforms: " + ", ".join(sorted(files)))
        return
    key = "-".join(args).lower()
    if key not in files:
        sys.exit(f"No tips for {key} yet. Platforms: " + ", ".join(sorted(files)))
    copy = skill_says(key)
    for path in files[key]:
        print(f"===== {label(path)}: {path}")
        with open(path, encoding="utf-8") as fh:
            text = fh.read().rstrip()
        if path.startswith(HOME):
            lines = text.split("\n")
            kept = [l for l in lines if not (l.startswith("- ") and copy(l[2:]))]
            text = "\n".join(kept)
            if len(kept) < len(lines):
                text += f"\n({len(lines) - len(kept)} of your tips not shown: the skill above already says them. They stay in your file.)"
        print(text)


def prefs(args):
    """prefs -> this person's own preferences (how they want things built, tested and reported), from wherever their folder
    is. Each says why; apply one only when its reason fits what is being built. Never shared."""
    path = os.path.join(HOME, "preferences.md")
    if not os.path.exists(path):
        print("No preferences recorded yet. When a choice comes up that nothing covers, ask, then save it with its reason.")
        return
    with open(path, encoding="utf-8") as fh:
        print(fh.read().rstrip())


def tips(path):
    """Yield (topic, line) for every tip in a tips file."""
    topic = ""
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip()
            if line.startswith("## "):
                topic = line[3:].strip()
            elif line.startswith("- "):
                yield topic, line[2:]


FILLER = set("a an and any are as at be by can does for from in into is it its never no not of on one only or out so than "
              "that the their then this to up way what when with".split())


def tip_words(tip):
    """The words that carry a tip's meaning: no labels, no "Proven:" tail, no filler, each word stemmed."""
    tip = re.sub(r"\*\*[^*]*:\*\*|\(lead\)", " ", re.sub(r"Proven:.*$", "", tip))
    return {stem(w) for w in re.findall(r"[a-z][a-z0-9]+", tip.lower()) if len(w) > 2 and w not in FILLER}


def overlap(a, b):
    """-> (share of the shorter tip's words found in the other, share of all their words they have in common)."""
    a, b = tip_words(a), tip_words(b)
    both = len(a & b)
    return (both / min(len(a), len(b)), both / len(a | b)) if a and b else (0, 0)


def near_tips(line, platform, skip=None):
    """The tips of one platform that may say the same as line, closest first: (score, path, topic, tip). Close wording
    can still be a different limit, so whoever saves the tip judges."""
    out = []
    for path in tip_files().get(platform, []):
        for topic, tip in tips(path):
            if tip == skip:
                continue
            shorter, shared = overlap(line, tip)
            if shorter >= 0.5 and len(tip_words(line) & tip_words(tip)) >= 4:
                out.append((round(shorter, 2), path, topic, tip))
    return sorted(out, key=lambda t: -t[0])


def skill_says(platform):
    """-> test(tip): True when one of this person's tips is one the skill already has (taken in from their share, or
    nearly the same words), so tips and find show it once, from the skill."""
    import share
    merged = {k for k, r in share.ledger().items() if r.get("state") == "merged"}
    theirs = [tip for p in tip_files().get(platform, []) if not p.startswith(HOME) for _, tip in tips(p)]

    def test(tip):
        return share.item_id("tip", tip) in merged or any(overlap(tip, t)[1] >= 0.8 for t in theirs)
    return test


def search_tips(want):
    """-> (tips with every word or a similar one, best first, as 'platform › topic: tip', topped up with the closest when
    fewer than 3; the platforms named; the words left).
    A word (or words, for outside-services) naming a tips file keeps the search to that platform."""
    files, joined = tip_files(), f" {' '.join(want)} "
    named = [p for p in files if f" {p} " in joined or f" {p.replace('-', ' ')} " in joined]
    for p in named:
        joined = joined.replace(f" {p} ", " ").replace(f" {p.replace('-', ' ')} ", " ")
    rest, same, note, hits = joined.split(), similar(), confirmed(), []
    for platform, paths in files.items():
        if named and platform not in named:
            continue
        copy = skill_says(platform)
        for path in paths:
            for topic, tip in tips(path):
                if path.startswith(HOME) and copy(tip):
                    continue
                head, text = f"{platform} {topic}".lower(), tip.lower()
                n, score = 0, 0
                for w in rest:
                    if has(head, [w]) or has(text, [w]):
                        n, score = n + 1, score + (6 if has(head, [w]) else 3)
                    elif has(head, same.get(stem(w), ())) or has(text, same.get(stem(w), ())):
                        n, score = n + 1, score + (2 if has(head, same.get(stem(w), ())) else 1)
                if n:
                    hits.append((-n, -score, n == len(rest), f"{label(path)} › {topic or '-'}: {tip}{note(tip)}"))
    hits.sort()
    full = [h[-1] for h in hits if h[2]]
    return full + ([h[-1] for h in hits if not h[2]][:6 - len(full)] if len(full) < 3 else []), named, rest


def topics(platforms):
    """find <platform> alone: its topics, with how many tips each holds."""
    for p in platforms:
        for path in tip_files()[p]:
            count = collections.Counter(topic for topic, _ in tips(path))
            print(f"{label(path)}: " + "; ".join(f"{t or '-'} ({n})" for t, n in count.items()))


def find(args):
    want = words(args)
    found, platforms, rest = search_tips(want)
    if platforms and not rest:  # a platform alone: its topics, then the rules that name it, as before
        topics(platforms)
        found, rest = [], want
    exact, alike, partly = search(rest)
    for line in exact[:20]:
        print(line)
    if len(exact) < 5 and alike:
        print("Similar wording:")
        for line in alike[:8]:
            print("  " + line)
    if found:
        print("Platform tips (what it won't allow, the way around, how to test):")
        for line in found[:8]:
            print("  " + line)
    if exact or alike or found:
        print(f"({len(exact)} match, {len(alike)} similar, {len(found)} tips. If none of them fits, record it: gap \"...\")")
        return
    if platforms and rest == want:
        return
    if partly:
        print("Nothing covers all of that. Closest:")
        for line in partly[:5]:
            print("  " + line)
    else:
        print("Nothing covers that.")
    save_gap(" ".join(want), "lookup")


def read_gaps():
    path = os.path.join(HOME, "gaps.jsonl")
    if not os.path.exists(path):
        return {}
    latest = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                r = json.loads(line)
                latest[r["what"].lower()] = {**latest.get(r["what"].lower(), {}), **r}
    return latest


def write_gap(row):
    os.makedirs(HOME, exist_ok=True)
    with open(os.path.join(HOME, "gaps.jsonl"), "a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps({"date": datetime.date.today().isoformat(), **row}, ensure_ascii=False) + "\n")


def save_gap(what, kind, product=""):
    old = read_gaps().get(what.lower())
    if old and old["state"] == "open" and (old["kind"] == kind or kind == "lookup"):
        print("Already on the gap list.")
        return
    write_gap({"what": what, "kind": kind, "state": "open", **({"product": product} if product else {})})
    print("Saved to the gap list.")


def gap(args):
    """gap "what isn't covered" [product]"""
    save_gap(args[0].strip(), "confirmed", args[1] if len(args) > 1 else "")


def gaps(args):
    """gaps [product] -> everything the skill is known not to cover. gaps close "what" "where it's covered now, or why it isn't a gap" """
    known = read_gaps()
    if args and args[0] == "close":
        if len(args) < 3 or args[1].lower() not in known:
            sys.exit('Not closed: use gaps close "<exact text from the list>" "<where it is covered now, or why it is no gap>"')
        write_gap({"what": known[args[1].lower()]["what"], "state": "closed", "by": args[2]})
        print("Closed.")
        return
    shown = [g for g in known.values() if g["state"] == "open" and (not args or g.get("product", "").lower() in ("", args[0].lower()))]
    for kind, title in (("confirmed", "Not covered:"), ("lookup", "Searches that found nothing (a real gap, or only a missing similar word?):")):
        rows = [g for g in shown if g["kind"] == kind]
        if rows:
            print(title)
        for g in rows:
            hit = kind == "lookup" and (lambda r: (r[0] or r[1])[:1])(search(words([g["what"]])))
            print(f"- {g['what']}" + (f" [{g['product']}]" if g.get("product") else "") + (f"  <- now matches: {hit[0]}" if hit else ""))
    print(f"({len(shown)} open, {sum(g['state'] == 'closed' for g in known.values())} closed)")


def mine(args):
    """Your own lessons, preferences and kinds of mistakes. Read once per session, next to the skill's lessons.md and mistakes.md."""
    found = False
    for part in ("preferences.md", "lessons.md", "mistakes.md"):
        path = os.path.join(HOME, part)
        if os.path.exists(path):
            found = True
            with open(path, encoding="utf-8") as fh:
                print(fh.read().strip() + "\n")
    if not found:
        print("Nothing personal yet. It will be kept in", HOME)
    import share
    note = share.due()
    if note:
        print("\n" + note)


def show(args):
    topic, want, seen, note = args[0].lower(), " ".join(args[1:]).lower(), None, confirmed()
    for path in TREES:
        if topic not in name(path).lower():
            continue
        for group, rule, body in parse(path):
            if want and want not in f"{group} {rule}".lower():
                continue
            if group != seen:
                seen = group
                print(f"\n{label(path)} › {group}")
            print(f"- {rule}{note(rule)}" + (" | " + " ".join(body) if want else ""))
    if seen is None:
        print("No such branch. Trees:", ", ".join(name(p) for p in TREES))


def places(args):
    folder, want = args[0], words(args[1:])
    for path in sorted(glob.glob(os.path.join(folder, "*.md"))):
        head = ""
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                line = line.rstrip()
                if line.startswith("#"):
                    head = line.lstrip("# ")
                elif line.strip() and all(w in f"{head} {line}".lower() for w in want):
                    print(f"{name(path)} › {head}: {line.strip()[:600]}")


def read_map(folder):
    with open(os.path.join(folder, "map.json"), encoding="utf-8") as fh:
        return json.load(fh)


def shown_on(data):
    on = collections.defaultdict(list)
    for screen, v in data["screens"].items():
        for part in v["parts"]:
            on[part].append(screen)
    return on


def in_map(args):
    """map <dir> "takes a file"  -> every part that can do that. Without a kind: lists the kinds."""
    data = read_map(args[0])
    kinds = sorted({k for v in data["parts"].values() for k in v.get("can", [])})
    want = " ".join(args[1:]).lower()
    if want not in kinds:
        print("Kinds:", "; ".join(kinds))
        return
    on = shown_on(data)
    for part, v in data["parts"].items():
        if want in v.get("can", []):
            where = on[part]
            print(f"{part} | on: {', '.join(where[:3])}{' +' + str(len(where) - 3) if len(where) > 3 else ''}")
    print("Dormant, no user can reach them:", len(data["dormant_parts"]))


def in_words(args):
    """words <dir> rename name -> places whose own texts use any of these words."""
    data, want = read_map(args[0]), words(args[1:])
    hits = []
    for part, v in data["parts"].items():
        found = [t for t in v.get("texts", []) if any(re.search(rf"\b{re.escape(w)}", t.lower()) for w in want)]
        if found:
            hits.append((-len(found), part, found))
    for n, part, found in sorted(hits)[:40]:
        print(f"{-n} | {part} | {' / '.join(x[:50] for x in found[:3])}")
    print(f"({len(hits)} places)")


def checks(args):
    want = [w.lower() for w in args[1:]]
    with open(args[0], encoding="utf-8") as fh:
        for c in json.load(fh)["checks"]:
            if any(w in " ".join(str(c.get(k, "")) for k in ("title", "area", "given", "when", "then")).lower() for w in want):
                last = c.get("last_result")
                last = last.get("result") if isinstance(last, dict) else last
                print(f"{c['id']} | {c.get('status')} | {c.get('severity')} | {c['title']} | last: {last or '-'}")


def results_file(folder):
    return os.path.join(folder, "results.jsonl")


HISTORY = ("tickets", "chat", "meetings", "earlier tests", "branches")
RINGS = {"1": "same rule, other places", "2": "same kind of thing", "3": "same harm to the user"}
# level: checks needed per ring, stops to reach besides the bug's own, most checks allowed
LEVELS = {
    "glance": {"need": {}, "stops": 0, "most": 0},
    "quick": {"need": {"1": 3, "2": 4, "3": 4}, "stops": 8, "most": 15},
    "focused": {"need": {}, "stops": 0, "most": 15},
    "full": {"need": {"1": 5, "2": 6, "3": 6}, "stops": 12, "most": 10000},
}


def stops_of(folder):
    """The product's journey, or the general walk when it has none."""
    own = os.path.join(folder, "journey.md")
    with open(own if os.path.exists(own) else os.path.join(SKILL, "walk.md"), encoding="utf-8") as fh:
        text = fh.read()
    table = re.findall(r"^\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|", text, re.M)
    return table or re.findall(r"^(\d+)\.\s*([^:\n]+)", text, re.M)


def plan_path(folder, plan_id):
    return os.path.join(folder, "plans", plan_id + ".json")


def new_plan(args):
    """new <dir> <id> [glance|quick|focused|full] [limit]  -> a plan to fill in, with every stop waiting for a decision."""
    path, level = plan_path(args[0], args[1]), args[2] if len(args) > 2 else "quick"
    if level not in LEVELS:
        sys.exit("Levels: " + ", ".join(LEVELS))
    if level == "focused" and len(args) < 4:
        sys.exit("focused needs a limit in plain words, such as 'only chat' or 'only ring 3'")
    if os.path.exists(path):
        sys.exit(f"{path} exists already")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    plan = {
        "level": level, "limit": " ".join(args[3:]), "suspects": [],
        "bug": "", "rule": "", "place": "", "stop_of_bug": "",
        "kind": "", "harm": "",
        "mistake": "", "hunt": [],
        "history": {h: "" for h in HISTORY},
        "stops": {n: {"name": name_, "decision": ""} for n, name_ in stops_of(args[0])},
        "checks": [],
    }
    json.dump(plan, open(path, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
    print(f"""{path}
Fill in: bug, rule, place, stop_of_bug (number).
kind  = ring 2: swap the exact thing for its kind (photo format -> anything the page accepts).
harm  = ring 3: what the user lost or was misled about, true of any feature.
mistake + hunt = what was searched for, and how many places it found.
history = what each source said, or "nothing found".
stops = for each: "check", or "no: <why this can't happen here>". (not needed for glance and focused)
suspects = for a glance: places worth testing, each with the reason.
checks = [{{"ring": "1|2|3", "stop": "7", "what": "...", "control": false}}]""")


def problems(plan):
    out, level = [], plan.get("level", "quick")
    rule = LEVELS[level]
    for k in ("bug", "rule", "place", "kind", "harm", "mistake"):
        if not plan.get(k):
            out.append(f"'{k}' is empty")
    if len({str(plan.get(k, "")).strip().lower() for k in ("rule", "kind", "harm")}) < 3:
        out.append("rule, kind and harm must be three different, wider and wider statements")
    if not plan.get("hunt"):
        out.append("the hunt for the original mistake is missing")
    out += [f"history: '{h}' not looked at" for h in HISTORY if not plan.get("history", {}).get(h)]
    if level == "glance":
        return out + ([] if plan.get("suspects") else ["no suspects listed"])
    checks, home = plan.get("checks", []), str(plan.get("stop_of_bug", ""))
    if not any(c.get("control") for c in checks):
        out.append("no control: one check that should work")
    if len(checks) > rule["most"] and not plan.get("more_because"):
        out.append(f"{len(checks)} checks, the limit for {level} is {rule['most']}: keep the likeliest, list the rest under 'suspects', or say why in 'more_because'")
    if level == "focused":
        return out + ([] if plan.get("limit") else ["'limit' is empty"]) + ([] if len(checks) > 1 else ["no checks"])
    if not home:
        out.append("'stop_of_bug' is empty")
    with_checks = {str(c.get("stop")) for c in checks}
    for n, stop in plan.get("stops", {}).items():
        d = stop.get("decision", "").strip()
        if not d:
            out.append(f"stop {n} ({stop['name']}): no decision")
        elif d.lower().startswith("no") and len(d) < 12:
            out.append(f"stop {n} ({stop['name']}): say why not")
        elif d.lower().startswith("check") and n not in with_checks:
            out.append(f"stop {n} ({stop['name']}): marked 'check' but has none")
    for ring, need in rule["need"].items():
        have = sum(str(c.get("ring")) == ring for c in checks)
        if have < need:
            out.append(f"ring {ring} ({RINGS[ring]}): {have} checks, needs {need}")
    if len(with_checks - {home}) < rule["stops"]:
        out.append(f"checks reach only {len(with_checks - {home})} stops besides the bug's own, needs {rule['stops']}")
    return out


def load_plan(folder, plan_id):
    with open(plan_path(folder, plan_id), encoding="utf-8") as fh:
        return json.load(fh)


def check_plan(args):
    """ready <dir> <id>  -> OK to start testing, or everything that is still missing."""
    bad = problems(load_plan(args[0], args[1]))
    if bad:
        sys.exit("NOT READY\n- " + "\n- ".join(bad))
    print("READY")


def finish(args):
    """finish <dir> <id>  -> the summary, only when every planned check has a result."""
    plan = load_plan(args[0], args[1])
    bad = problems(plan)
    rows = {}
    if os.path.exists(results_file(args[0])):
        with open(results_file(args[0]), encoding="utf-8") as fh:
            for line in fh:
                r = json.loads(line)
                if r.get("plan") == args[1]:
                    rows[r.get("check")] = r
    bad += [f"check {i} has no result: {c['what']}" for i, c in enumerate(plan["checks"], 1) if i not in rows]
    if bad:
        sys.exit("NOT FINISHED\n- " + "\n- ".join(bad))
    level = plan.get("level", "quick")
    if plan.get("suspects"):
        print("Not tested, worth testing:\n- " + "\n- ".join(plan["suspects"]))
    for ring, title in RINGS.items():
        part = [(i, c, rows[i]) for i, c in enumerate(plan["checks"], 1) if str(c["ring"]) == ring]
        if not part:
            continue
        print(f"\nRing {ring}: {title}")
        for i, c, r in part:
            print(f"  {'FAILS ' if r['state'] == 'fails' else r['state']:<15}{plan['stops'][str(c['stop'])]['name']}: {c['what']}"
                  + (f" [{r.get('shelf')}]" if r["state"] == "fails" else "") + (f" | {r['note']}" if r.get("note") else ""))
    if level in ("glance", "focused"):
        print(f"\nLevel: {level}. NOT covered: everything outside " + (plan["limit"] or "the search; nothing was tested in the product"))
        return
    walked = [n for n, st in plan["stops"].items() if st["decision"].lower().startswith("check")]
    print(f"\nStops: {len(walked)} checked, {len(plan['stops']) - len(walked)} ruled out with a reason, 0 skipped")


def log(args):
    """args[1] is one object or a list: rule, place, variation, state, shelf (users, minor, dormant), and optionally condition, env, build, note, evidence.
    In a hunt also plan (its id) and check (number in the plan): refused until that plan is READY."""
    rows = json.loads(args[1]) if args[1].lstrip()[:1] in "[{" else json.load(open(args[1], encoding="utf-8"))
    rows = rows if isinstance(rows, list) else [rows]
    for r in rows:
        missing = [k for k in ("rule", "place", "variation", "state") if not r.get(k)]
        if missing or r["state"] not in STATES:
            sys.exit(f"Not logged: {r} needs {missing or 'a state from ' + str(STATES)}")
    for plan_id in {r["plan"] for r in rows if r.get("plan")}:
        bad = problems(load_plan(args[0], plan_id))
        if bad:
            sys.exit(f"Not logged: plan {plan_id} is not ready ({len(bad)} gaps). Run 'ready'.")
    with open(results_file(args[0]), "a", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps({"date": datetime.date.today().isoformat(), **r}, ensure_ascii=False) + "\n")
    print(f"Logged {len(rows)}")


def recent(args):
    """recent <dir> <words> [days]  -> results already logged, so they aren't tested again."""
    days = int(args[-1]) if args[-1].isdigit() else 14
    want = words([a for a in args[1:] if not a.isdigit()])
    since = (datetime.date.today() - datetime.timedelta(days=days)).isoformat()
    with open(results_file(args[0]), encoding="utf-8") as fh:
        for line in fh:
            r = json.loads(line)
            if r["date"] >= since and all(w in line.lower() for w in want):
                print(f"{r['date']} {r.get('build', '-')} | {r['place']} | {r['variation']} | {r['state']}")


def grid(args):
    want, latest, cols, rows = args[1].lower(), {}, [], []
    with open(results_file(args[0]), encoding="utf-8") as fh:
        for line in fh:
            r = json.loads(line)
            if want in r["rule"].lower():
                latest[(r["place"], r["variation"], r.get("condition", ""))] = r
    for place, variation, _ in latest:
        rows += [place] if place not in rows else []
        cols += [variation] if variation not in cols else []
    print("| Place | " + " | ".join(cols) + " |\n|---|" + "---|" * len(cols))
    for g in rows:
        cells = []
        for c in cols:
            states = {r["state"] for (a, b, _), r in latest.items() if (a, b) == (g, c)}
            cells.append("**fails**" if "fails" in states else "/".join(sorted(states)) or "not tested")
        print(f"| {g} | " + " | ".join(cells) + " |")


def tip_topic(path, tip):
    return next((t for t, line in tips(path) if line == tip), "")


def replaced(r, platform, path, text):
    """The one tip of this person's that "replaces" names (by its start), or stop with why not."""
    start = share_core(r["replaces"])
    mine = [tip for _, tip in tips(path)] if text else []
    hits = [tip for tip in mine if share_core(tip).startswith(start)] if start else []
    if len(hits) == 1:
        return hits[0]
    if hits:
        sys.exit(f'Not saved: "replaces" fits {len(hits)} of your tips. Give more of the start of the one to replace.')
    theirs = [tip for p in tip_files().get(platform, []) if not p.startswith(HOME) for _, tip in tips(p)]
    if start and any(share_core(tip).startswith(start) for tip in theirs):
        sys.exit("Not saved: that tip is the skill's, and only your own tips can be replaced. If the skill's says it, drop yours; "
                 'if yours adds something, send it with "different": true.')
    sys.exit(f'Not saved: none of your tips in tips/{platform}.md starts with "{r["replaces"][:60]}".')


def share_core(text):
    import share
    return share.core(re.sub(r"^\s*-\s+", "", text))


def improve(args):
    """improve <dir> '{"wrong": ..., "found_by": "user|claude", "why": ..., "change": ..., "scope": "general|product|both"}'
    With "platform" (and best a "topic"), "change" is one tip line, such as a platform limit and the way around it, and goes to
    tips/<platform>.md in the personal folder, under '## <topic>'. <dir> is "-" when there is no product folder yet.
    A tip close to one already there is not saved until the call says which it is: "replaces": "<start of your old tip>"
    (the new wording takes its place) or "different": true."""
    import share
    r, folder = json.loads(args[1]), args[0]
    missing = [k for k in ("wrong", "found_by", "why", "change", "scope") if not r.get(k)]
    if missing or r["scope"] not in ("general", "product", "both"):
        sys.exit(f"Not saved: needs {missing or 'scope general, product or both'}")
    if folder == "-" and r["scope"] == "product":
        sys.exit("Not saved: a product lesson needs the product's folder")
    platform = re.sub(r"[^a-z0-9-]+", "-", r.get("platform", "").strip().lower()).strip("-")
    if platform and (r["scope"] == "product" or "\n" in r["change"].strip()):
        sys.exit("Not saved: a tip is general (scope general or both) and one line")
    if r["scope"] != "product":
        private = os.path.join(folder, "private-words.txt")
        if folder != "-":
            bad = [w for w in open(private, encoding="utf-8").read().lower().split() if w in r["change"].lower()] if os.path.exists(private) else []
        else:  # no product folder: every private word this person has recorded
            bad = [w for w in share.private_words() if re.search(rf"(?i)(?<!\w){re.escape(w)}(?!\w)", r["change"])]
        if bad:
            sys.exit(f"Not saved: the general lesson names something private ({', '.join(sorted(set(bad)))}). Reword 'change'.")
        os.makedirs(HOME, exist_ok=True)
        if platform:
            line = r["change"].strip()
            line = line[2:] if line.startswith("- ") else line
            path = os.path.join(HOME, "tips", platform + ".md")
            old = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
            gone = replaced(r, platform, path, old) if r.get("replaces") else None
            same = share.core(line)
            if any(share.core(tip) == same for p in tip_files().get(platform, []) for _, tip in tips(p) if tip != gone):
                sys.exit(f"Not saved: tips/{platform}.md already says this")
            close = [] if gone or r.get("different") else near_tips(line, platform)
            if close:
                print(f"Not saved: tips/{platform}.md may already say this. Closest:")
                for score, p, topic, tip in close[:3]:
                    print(f"  {label(p)} › {topic or '-'}: {tip}")
                sys.exit('If it is the same limit, send it again with "replaces": "<the start of your old tip>" to put the new '
                         'wording in its place (only your own tips can be replaced; when the close one is the skill\'s, drop yours). '
                         'If it is a different limit, send it again with "different": true.')
            os.makedirs(os.path.dirname(path), exist_ok=True)
            if gone:
                old, topic = old.split("\n"), r.get("topic", "")
                at = old.index("- " + gone)
                if topic and topic.lower() != tip_topic(path, gone).lower():
                    del old[at]
                    old = share.add_tip("\n".join(old), platform, line, topic)
                else:
                    old[at] = "- " + line
                    old = "\n".join(old)
                r["replaced"] = gone
            else:
                old = share.add_tip(old, platform, line, r.get("topic", ""))
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(old if old.endswith("\n") else old + "\n")
            r["change"] = line
        else:
            path = os.path.join(HOME, "lessons.md")
            new = not os.path.exists(path)
            with open(path, "a", encoding="utf-8", newline="\n") as fh:
                fh.write(("# Your lessons\n\n" if new else "") + f"- {r['change'].strip()}\n")
        share.remember(folder, r)
    if folder != "-":
        with open(os.path.join(folder, "improvements.jsonl"), "a", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps({"date": datetime.date.today().isoformat(), **r}, ensure_ascii=False) + "\n")
    mine_ = f"your own tips/{platform}.md" + (f" › {r['topic']}" if r.get("topic") else "") if platform else "your own lessons"
    if r.get("replaced"):
        print("Replaced your old tip (its words are kept in learned.jsonl" + (" and the product's improvements.jsonl" if folder != "-" else "")
              + f", to undo): {r['replaced'][:120]}")
    print("Saved to", "the product" if r["scope"] == "product" else ("the product log and " if folder != "-" else "") + mine_)
    if r["scope"] != "product":
        note = share.offer(r["change"])
        if note:
            print(note)


def review(args):
    """Which reasons keep coming back. Three or more of one kind means the method itself needs changing."""
    with open(os.path.join(args[0], "improvements.jsonl"), encoding="utf-8") as fh:
        rows = [json.loads(line) for line in fh]
    for why, n in collections.Counter(r["why"] for r in rows).most_common():
        print(f"{n} x {why}{'   <- change the method' if n >= 3 else ''}")
    print("Found by:", dict(collections.Counter(r["found_by"] for r in rows)))


ANSWERS = ("bug", "not a bug", "working it out", "end of session", "waiting")


def decisions(folder):
    """Latest state of every decision. The file only grows, so the history stays readable."""
    path, items = os.path.join(folder, "decisions.jsonl"), {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                r = json.loads(line)
                item = items.setdefault(r["id"], {"evidence": []})
                if r.get("evidence"):
                    item["evidence"].append(f"{r['date']}: {r['evidence']}")
                item.update({k: v for k, v in r.items() if k != "evidence"})
    return items


def decide(args):
    """decide <dir> '{"id": ..., "question": ..., "known": ..., "missing": ..., "settles": ..., "state": ..., "evidence": ..., "rule": ...}'
    First call adds it; later calls with the same id add evidence or change the state."""
    r = json.loads(args[1])
    old = decisions(args[0]).get(r.get("id"))
    if not r.get("id") or (not old and not all(r.get(k) for k in ("question", "known", "settles"))):
        sys.exit("Not saved: a new decision needs id, question, known and settles (what would decide it)")
    if r.get("state") and r["state"] not in ANSWERS:
        sys.exit("States: " + ", ".join(ANSWERS))
    if not old and not r.get("state"):
        r["state"] = "end of session"
    if r.get("evidence") and old and old["state"] == "waiting":
        r["news"] = True
    elif r.get("state"):
        r["news"] = False
        r["asked"] = datetime.date.today().isoformat()
    with open(os.path.join(args[0], "decisions.jsonl"), "a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps({"date": datetime.date.today().isoformat(), **r}, ensure_ascii=False) + "\n")
    print("Saved:", r["id"], "|", r.get("state") or old["state"])


def pending(args):
    """pending <dir> [end|due|all]  -> end: short waits and unfinished talks. due: long waits with news or older than 30 days."""
    which = args[1] if len(args) > 1 else "end"
    month_ago = (datetime.date.today() - datetime.timedelta(days=30)).isoformat()
    waiting = 0
    for key, d in decisions(args[0]).items():
        is_due = d["state"] == "waiting" and (d.get("news") or d.get("asked", "") <= month_ago)
        is_end = d["state"] in ("end of session", "working it out")
        waiting += d["state"] == "waiting"
        if (which == "end" and (is_end or is_due)) or (which == "due" and is_due) or (which == "all" and d["state"] not in ("bug", "not a bug")):
            print(f"{key} [{d['state']}] {d['question']}\n  known: {d['known']}\n  missing: {d.get('missing', '-')}\n  settles it: {d['settles']}")
            for e in d["evidence"][-3:]:
                print("  +", e)
    print(f"({waiting} on the long waiting list)")


COMMANDS = {"decide": (decide, 2), "pending": (pending, 1), "new": (new_plan, 2), "ready": (check_plan, 2), "finish": (finish, 2), "find": (find, 1), "show": (show, 1), "places": (places, 1), "map": (in_map, 1), "words": (in_words, 2),
            "checks": (checks, 2), "log": (log, 2), "grid": (grid, 2), "recent": (recent, 2), "improve": (improve, 2), "review": (review, 1),
            "gap": (gap, 1), "gaps": (gaps, 0), "mine": (mine, 0), "tips": (tips_cmd, 0), "prefs": (prefs, 0),
            "share": (lambda a: __import__("share").share(a), 0), "contribute": (lambda a: __import__("share").contribute(a), 0)}

# commands whose first argument is the product's hunts folder; `-` (no folder yet) is only for `improve`
NEEDS_FOLDER = {"decide", "pending", "new", "ready", "finish", "places", "map", "words", "checks", "log", "grid", "recent", "review"}

if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS or len(sys.argv) - 2 < COMMANDS[sys.argv[1]][1]:
        sys.exit("Usage: hunt.py " + " | ".join(COMMANDS) + "   (see SKILL.md, hunt.md, decide.md, learn.md, share.md)")
    if sys.argv[1] in NEEDS_FOLDER and sys.argv[2] == "-":
        sys.exit(f"`{sys.argv[1]}` needs the product's hunts folder. Make one first (hunt.md, Starting on a new product); "
                 "only `improve` works without one.")
    COMMANDS[sys.argv[1]][0](sys.argv[2:])
