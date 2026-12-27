#!/usr/bin/env python3
"""Checks a reading made with the read-images skill. It finds gaps. It can't tell whether a note is true.
  check.py check NAME.json [...] --questions FILE [...]   lists gaps. Exit 1 if there are any
  check.py keep NAME.json                                 copies the AI's first reply to first/NAME.json, once
  check.py summary NAME.json                              the summary in force: the owner's, or else the AI's
"""
import hashlib, json, os, re, sys

HEADINGS = ["colour", "layout", "line", "type", "texture", "layers", "oddities"]
STATES, BASES = ("answered", "not applicable", "can't tell"), ("seen", "guessed", "known")


def questions(paths):
    return [q for p in paths for q in re.findall(r"^- \*\*(\w+)\*\*:", open(p, encoding="utf-8").read(), re.M)]


def summary(r):
    s = r.get("summary", {})
    return ("owner", s["owner"]) if s.get("owner", "").strip() else ("AI", s.get("ai", ""))


def measured(path, r, image, out):
    """The measurements: in the reading itself, or in the file it names, relative to the reading."""
    m = r.get("measured", {})
    if not isinstance(m, str): return m
    try: found = json.load(open(os.path.join(os.path.dirname(path), m), encoding="utf-8"))
    except (OSError, ValueError): out.append(f"measured file is missing or unreadable: {m}"); return {}
    if found.get("sha256") and os.path.isfile(image) and hashlib.sha256(open(image, "rb").read()).hexdigest() != found["sha256"]: out.append(f"{m} was measured on a different image file. Measure again")
    return found


def first(path): return os.path.join(os.path.dirname(path), "first", os.path.basename(path))


def keep(path):
    json.load(open(path, encoding="utf-8")); os.makedirs(os.path.dirname(first(path)), exist_ok=True)
    try:
        with open(path, "rb") as f, open(first(path), "xb") as to: to.write(f.read())
    except FileExistsError: sys.exit(f"{first(path)} is already there, and stays as it is")
    print(first(path))


def problems(path, wanted):
    r = json.load(open(path, encoding="utf-8")); out = []; image = os.path.join(os.path.dirname(path), r.get("image", ""))
    if not os.path.isfile(image): out.append("image file is missing")
    facts = measured(path, r, image, out); size = facts.get("size")
    if not size: out.append("not measured")
    m = r.get("measured")
    if not (isinstance(m, dict) and "area" in m) and not os.path.isfile(first(path)): out.append("no copy of the first reply. Run keep before correcting anything")  # readings that hold their measurements are older than this rule
    if not r.get("look", "").strip(): out.append("look is empty")

    def boxes(where, n):
        for b in n.get("at", []):
            if len(b) != 4 or not (0 <= b[0] < b[2] and 0 <= b[1] < b[3]) or size and (b[2] > size[0] or b[3] > size[1]): out.append(f"{where}: box {b} is not inside the picture")
    for h in HEADINGS:
        notes = [n for n in r.get("seen", {}).get(h, []) if n.get("note", "").strip()]
        if not notes: out.append(f"{h} has no answer")
        for n in notes:
            if not n.get("at") and not n.get("whole"): out.append(f"{h}: points nowhere: {n['note'][:40]}")
            boxes(h, n)
    answers = r.get("questions", {})
    for q in wanted:
        a = answers.get(q)
        if not a or not a.get("text", "").strip(): out.append(f"{q} has no answer"); continue
        if a.get("state") not in STATES: out.append(f"{q}: state should be one of {', '.join(STATES)}")
        if a.get("state") == "answered":
            if a.get("basis") not in BASES: out.append(f"{q}: basis should be one of {', '.join(BASES)}")
            if a.get("basis") == "seen" and not a.get("at"): out.append(f"{q}: says seen, but points nowhere")
        boxes(q, a)
    out += [f"{q} is not a question on the list" for q in answers if q not in wanted]
    known = set(re.findall(r"#[0-9A-F]{6}", json.dumps(facts).upper()))
    said = json.dumps({k: r.get(k) for k in ("look", "seen", "questions")} | {"ai": r.get("summary", {}).get("ai")})
    out += [f"colour {c} was not measured" for c in sorted(set(re.findall(r"#[0-9A-F]{6}", said.upper())) - known)]
    if not r.get("summary", {}).get("ai", "").strip(): out.append("no summary yet")
    return out


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == "summary":
        who, text = summary(json.load(open(a[1], encoding="utf-8")))
        print(f"[{who}] {text}"); return
    if len(a) == 2 and a[0] == "keep": return keep(a[1])
    if len(a) < 4 or a[0] != "check" or "--questions" not in a: sys.exit(__doc__)
    i = a.index("--questions"); wanted = questions(a[i + 1:]); bad = False
    if not wanted: sys.exit("no questions found")
    for p in a[1:i]:
        found = problems(p, wanted); bad |= bool(found)
        print(f"{p}: " + ("ok" if not found else "\n  " + "\n  ".join(found)))
    sys.exit(bad)


if __name__ == "__main__": main()
