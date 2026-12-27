#!/usr/bin/env python3
"""Notes for a style pack. See STYLE-PACK.md, steps 5 and 7.
  python3 tools/pack.py check ../styles/NAME   lists holes in evidence.json, findings.json and, once there are any, the written rules
  python3 tools/pack.py page ../styles/NAME    writes review.html, for the owner's first stop
  python3 tools/pack.py build ../styles/NAME   writes RULES.md and DESIGN.md from source/, with the values facts.json names
All copy the readings and the group's summary into the pack first, so the owner's latest edits are in it. Run from mood-board/.
"""
import difflib, hashlib, json, os, re, shutil, sys
from html import escape

HEADINGS = ["colour", "layout", "line", "type", "texture", "layers", "oddities"]
DOCS = ("RULES.md", "DESIGN.md")
HEX = re.compile(r"#(?:[0-9A-F]{8}|[0-9A-F]{6}|(?=\d*[A-F])[0-9A-F]{3})\b", re.I)   # #123 is more likely a number than a colour


def load(d):
    return [json.load(open(os.path.join(d, f), encoding="utf-8")) for f in ("evidence.json", "findings.json")]


def bring(d, records):
    """Copy readings/ID.json and the group's summary into the pack."""
    os.makedirs(os.path.join(d, "readings"), exist_ok=True)
    for r in records:
        f = f"readings/{r.get('id')}.json"
        if os.path.isfile(f): shutil.copyfile(f, os.path.join(d, f))
    g = f"groups/{os.path.basename(os.path.abspath(d))}.json"
    if os.path.isfile(g):
        g = json.load(open(g, encoding="utf-8"))
        with open(os.path.join(d, "readings/group.json"), "w", encoding="utf-8") as f: json.dump({"name": g.get("name", ""), "summary": g.get("summary", {})}, f, ensure_ascii=False, indent=2)


def reading(d, id):
    f = os.path.join(d, "readings", f"{id}.json")
    return json.load(open(f, encoding="utf-8")) if os.path.isfile(f) else {}


def in_force(s):
    """The owner's summary, or else the AI's, and whose it is."""
    return (s["owner"], "your words") if s.get("owner", "").strip() else (s.get("ai", ""), "written by the AI")


def measured(d, r):
    """A record's measurements, and what is wrong with them. Older packs hold them in the record itself."""
    m = r.get("measured", {})
    if not isinstance(m, str): return m, "" if m.get("size") else "not measured"
    try: m, path = json.load(open(os.path.join(d, m), encoding="utf-8")), m
    except (OSError, ValueError): return {}, f"measured file is missing or unreadable: {m}"
    image = os.path.join(d, r.get("image", ""))
    if m.get("sha256") and os.path.isfile(image) and hashlib.sha256(open(image, "rb").read()).hexdigest() != m["sha256"]: return m, f"{path} was measured on a different image file. Measure again"
    return m, "" if m.get("size") else "not measured"


def look_up(d, records, pointer):
    """The stored value that "ID:measured.accents.0.hex" points to."""
    id, _, path = pointer.partition(":"); r = next((r for r in records if r.get("id") == id), None)
    if not r: raise ValueError(f"no record called {id}")
    at, wrong = r, ""
    if path.split(".")[0] == "measured":
        m, wrong = measured(d, r); at = {"measured": m}
    if wrong: raise ValueError(f"{id}: {wrong}")
    try:
        for k in path.split("."): at = at[int(k)] if isinstance(at, list) and k.isdigit() else at[k]
    except (KeyError, IndexError, TypeError): raise ValueError(f"{pointer} points to nothing")
    if isinstance(at, bool) or not isinstance(at, (str, int, float)): raise ValueError(f"{pointer} is not one single value")
    return at


def once(pairs):
    names = [k for k, _ in pairs]
    if len(set(names)) < len(names): sys.exit(f"facts.json: written twice: {', '.join(sorted({k for k in names if names.count(k) > 1}))}")
    return dict(pairs)


def write_up(d, records):
    """The finished documents, what is wrong with their sources, and the facts nobody uses. Nothing before step 7."""
    at = lambda *f: os.path.join(d, *f)
    if not any(map(os.path.exists, [at("facts.json"), *map(at, DOCS), *(at("source", x) for x in DOCS)])): return {}, [], []
    facts = json.load(open(at("facts.json"), encoding="utf-8"), object_pairs_hook=once) if os.path.isfile(at("facts.json")) else {}
    values, docs, out, used = {}, {}, [], set()
    for name, f in facts.items():
        say = lambda t: out.append(f"fact {name}: {t}")
        if ("from" in f) == ("value" in f): say("needs either from or value"); continue
        if "from" in f:
            try: values[name] = look_up(d, records, f["from"])
            except ValueError as x: say(x)
            continue
        values[name] = f["value"]; named = [r for r in records if r.get("id") in f.get("images", [])]
        if f.get("by") not in ("seen", "guessed", "owner"): say("by should be seen, guessed or owner")
        if not f.get("images") and f.get("by") != "owner": say("names no image it came from")
        for x in f.get("images", []):
            if not any(r.get("id") == x for r in records): say(f"no record called {x}")
        if any(c.upper() in json.dumps(measured(d, r)[0]).upper() for c in HEX.findall(str(f["value"])) for r in named): say(f"{f['value']} was measured, so point to it with from")
    for doc in DOCS:
        if not os.path.isfile(at("source", doc)): out.append(f"source/{doc} is missing"); continue
        text = open(at("source", doc), encoding="utf-8").read(); say = lambda t: out.append(f"source/{doc}: {t}")
        asked = set(re.findall(r"\{\{([\w-]+)\}\}", text)); used |= asked
        for x in sorted(asked - set(facts)): say(f"no fact called {x}")
        for n, line in enumerate(text.split("\n"), 1):
            for c in HEX.findall(line): say(f"line {n}: {c} is typed. Use a placeholder")
            if "{{" in re.sub(r"\{\{[\w-]+\}\}", "", line): say(f"line {n}: broken placeholder")
        docs[doc] = f"*Built by pack.py. Don't edit this file: edit source/{doc} or facts.json, then build again.*\n\n" + re.sub(r"\{\{([\w-]+)\}\}", lambda m: str(values.get(m[1], m[0])), text)
    return docs, out, sorted(set(facts) - used)


def finished(d, doc):
    f = os.path.join(d, doc)
    return open(f, encoding="utf-8").read() if os.path.isfile(f) else ""


def build(d, records):
    docs, wrong, _ = write_up(d, records)
    wrong += [f"{x} was written by hand. Move it to source/ first" for x in DOCS if finished(d, x) and not finished(d, x).startswith("*Built by pack.py.")]
    if wrong or not docs: sys.exit("nothing built\n" + "\n".join(wrong or ["source/ and facts.json are missing"]))
    for doc, text in docs.items():
        old = finished(d, doc)
        if old: print(*[x for x in difflib.unified_diff(old.split("\n"), text.split("\n"), n=0, lineterm="") if not x.startswith(("---", "+++", "@@"))], sep="\n")
        with open(os.path.join(d, doc), "w", encoding="utf-8") as f: f.write(text)
        print("built", doc)


def problems(d, records, found):
    out = []
    if not in_force(reading(d, "group").get("summary", {}))[0]: out.append("the group has no summary")
    ids, families = [r.get("id") for r in records], [l["id"] for l in found.get("families", [])]
    if len(set(ids)) != len(ids): out.append("two records share an id")
    if not 3 <= len(found["findings"]) <= 7: out.append(f"{len(found['findings'])} findings, should be 3 to 7")
    if not families: out.append("findings.json: no families")
    for i, f in enumerate(found["findings"], 1):
        if f.get("verdict", "") not in ("", "right", "wrong", "missing"): out.append(f"finding {i}: verdict should be right, wrong or missing")
        if not f.get("images"): out.append(f"finding {i}: names no image")
        out += [f"finding {i}: no record called {x}" for x in f.get("images", []) if x not in ids]
    for fam in families:
        if not any(r.get("family") == fam and r.get("role") == "main" for r in records): out.append(f"family {fam}: no main image")
    for r in records:
        say = lambda t: out.append(f"{r.get('id')}: {t}")
        if not os.path.isfile(os.path.join(d, r.get("image", ""))): say("image file is missing")
        if r.get("role") not in ("main", "support", "not-it"): say("role should be main, support or not-it")
        for k in ("owner", "guessed"):
            if not isinstance(r.get(k, []), list): say(f"{k} should be a list")
        if r.get("role") == "not-it":
            if not r.get("owner"): say("needs the owner's reason")
            continue
        if not reading(d, r.get("id")): say("has no reading")
        if r.get("family") not in families: say("family is not in findings.json")
        m, wrong = measured(d, r); size = m.get("size")
        if wrong: say(wrong)
        for h in HEADINGS:
            notes = [n for n in r.get("seen", {}).get(h, []) if n.get("note", "").strip()]
            if not notes: say(f"{h} has no answer")
            for n in notes:
                for b in n.get("at", []):
                    if len(b) != 4 or not (0 <= b[0] < b[2] and 0 <= b[1] < b[3]) or size and (b[2] > size[0] or b[3] > size[1]): say(f"{h}: box {b} is not inside the picture")
                if n.get("crop") and not os.path.isfile(os.path.join(d, n["crop"])): say(f"{h}: {n['crop']} is missing")
        if r.get("role") == "main" and not any(n.get("at") for n in r.get("seen", {}).get("layout", [])): say("main image with no positions under layout")
    return out


CSS = """body{margin:0 auto;max-width:1240px;padding:32px 24px 80px;background:#f6f6f4;color:#1c1c1c;font:17px/1.5 -apple-system,"Helvetica Neue",Arial,sans-serif}
h1{font-size:30px;margin:0 0 8px}h2{font-size:23px;margin:56px 0 12px}h3{font-size:19px;margin:32px 0 8px}p,li,dd{max-width:76ch}
img{display:block;max-width:100%;height:auto}figure{margin:0 0 28px}figcaption{margin-top:6px;color:#555;font-size:15px}
.two{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,460px),1fr));gap:24px;align-items:start}.find li{margin-bottom:14px}
dl{margin:0}dt{font-weight:600;margin-top:12px}dd{margin:0 0 4px}.k{font-size:13px;color:#555}.crop{margin:8px 0;max-width:420px}
article{border-top:1px solid #cfcfca;padding-top:20px;margin-top:36px}blockquote{margin:6px 0;padding-left:14px;border-left:3px solid #1c1c1c}"""


def page(d, records, found):
    e, name = lambda x: escape(str(x)), {l["id"]: l["name"] for l in found["families"]}
    pic = lambda r: f'<a href="{e(r["image"])}"><img src="{e(r["image"])}" alt="{e(r.get("subject") or r["id"])}"></a>'
    verdict = lambda f: f"<div class=k>You said: {e(f['verdict'])}. {e(f.get('owner', ''))}</div>" if f.get('verdict') else ''
    link = lambda i: f'<a href="#{e(i)}">{e(i)}</a>'
    text, who = in_force(reading(d, "group").get("summary", {}))
    whole = f"<h2>The group in short</h2><p class=k>{who}</p>" + "".join(f"<p>{e(t)}</p>" for t in text.split("\n") if t.strip()) if text else ""
    o = ["<!DOCTYPE html><html lang=en><meta charset=utf-8><meta name=viewport content='width=device-width'><title>First stop</title><style>", CSS, "</style><h1>Did I see this right?</h1><p>For each numbered finding: right, wrong, or missing something? The full notes are underneath.</p>", whole, "<h2>What seems to make the style</h2><ol class=find>"]
    o += [f"<li>{e(f['text'])}<div class=k>Seen in {', '.join(map(link, f['images']))}</div>{verdict(f)}</li>" for f in found["findings"]]
    o.append("</ol><h2>Main images</h2>")
    for l in found["families"]:
        o.append(f"<h3>{e(l['name'])}</h3><p>{e(l['what'])}</p><div class=two>")
        o += [f"<figure>{pic(r)}<figcaption>{e(r.get('subject', ''))} · {link(r['id'])}</figcaption></figure>" for r in records if r.get("family") == l["id"] and r["role"] == "main"]
        o.append("</div>")
    near = [r for r in records if r["role"] == "not-it"]
    if near:
        o.append("<h2>Close, but not it</h2><div class=two>")
        o += [f"<figure>{pic(r)}<figcaption>You said: {e(' / '.join(r.get('owner', [])))}</figcaption></figure>" for r in near]
        o.append("</div>")
    o.append("<h2>Full notes</h2><p>Seen: read from the picture. Measured: by a tool. Guessed: may be wrong. Your words: exactly as you wrote them.</p>")
    for r in records:
        if r["role"] == "not-it": continue
        o.append(f"<article id=\"{e(r['id'])}\"><h3>{e(r.get('subject') or r['id'])}</h3><p class=k>{e(r['id'])} · {e(name.get(r.get('family'), ''))} · {e(r['role'])} image</p><div class=two><div>{pic(r)}</div><div><dl>")
        for h in HEADINGS:
            o.append(f"<dt>{h.capitalize()} <span class=k>seen</span></dt>")
            for n in r.get("seen", {}).get(h, []):
                at = "".join(f" <span class=k>[{', '.join(map(str, b))}]</span>" for b in n.get("at", []))
                crop = f'<img class=crop src="{e(n["crop"])}" alt="close-up">' if n.get("crop") else ""
                o.append(f"<dd>{e(n['note'])}{at}{crop}</dd>")
        m = measured(d, r)[0]
        if m: o.append("<dt>Colours <span class=k>measured</span></dt><dd>" + ", ".join(f"<span style='display:inline-block;width:.9em;height:.9em;border:1px solid #999;background:{e(c['hex'])}'></span> {e(c['hex'])} {e(c['percent'])}%" for c in m.get("area", []) + m.get("accents", [])) + "</dd>")
        f, s = r.get("frames"), r.get("sound")
        if f: o.append(f"<dt>Between frames <span class=k>seen</span></dt><dd>Changes: {e(f.get('changes', ''))}</dd><dd>Stays still: {e(f.get('stays', ''))}</dd><dd>Timing: not measured</dd>" + (f"<dd>You said: {e(f['said'])}</dd>" if f.get('said') else ""))
        if s: o.append(f"<dt>Sound <span class=k>not heard, from {e(s.get('by', ''))}</span></dt><dd>{e(s.get('said', ''))}</dd>")
        x = reading(d, r["id"])
        if x:
            text, who = in_force(x.get("summary", {}))
            o.append(f"<dt>Summary <span class=k>{who}</span></dt><dd>{e(text)}</dd><dt>First look <span class=k>the AI, before any headings</span></dt><dd>{e(x.get('look', ''))}</dd>")
            o += [f"<dt>{e(q.replace('_', ' ').capitalize())} <span class=k>{e(a.get('basis') or a.get('state'))}</span></dt><dd>{e(a.get('text', ''))}</dd>" for q, a in x.get("questions", {}).items()]
        if r.get("guessed"): o.append("<dt>Guessed</dt>" + "".join(f"<dd>{e(g)}</dd>" for g in r["guessed"]))
        if r.get("owner"): o.append("<dt>Your words</dt>" + "".join(f"<dd><blockquote>{e(w)}</blockquote></dd>" for w in r["owner"]))
        o.append("</dl></div></div></article>")
    return "".join(o)


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("check", "page", "build"): sys.exit(__doc__)
    d = sys.argv[2]; records, found = load(d); bring(d, records)
    if sys.argv[1] == "build": return build(d, records)
    if sys.argv[1] == "check":
        docs, wrong, unused = write_up(d, records)
        p = problems(d, records, found) + wrong + [f"{x} is out of date with source/. Build it" for x, text in docs.items() if finished(d, x) != text]
        if unused: print("only so you know, facts nobody uses: " + ", ".join(unused))
        print("\n".join(p) or f"ok, {len(records)} images"); sys.exit(bool(p))
    out = os.path.join(d, "review.html")
    open(out, "w", encoding="utf-8").write(page(d, records, found)); print(out)


if __name__ == "__main__": main()
