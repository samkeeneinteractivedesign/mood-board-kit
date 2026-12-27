#!/usr/bin/env python3
"""The mood board. Run from mood-board/.
  board.py serve             run the board at http://127.0.0.1:8791 and open it in the browser
                             BOARD_PORT=9000 in front uses another port
  board.py scan              what the Scan new button does: put new files from ../images on the board
  board.py untagged          images on the board with no tags yet
  board.py describe FILE     fill in what is known about images. FILE is JSON: {"ID": {"title": "", "tags": {"mood": ["calm"]}}}
                             It can set title, author, source, palette, tags, takeaway and notes, and leaves the rest alone
  board.py unread GROUP      picked images in groups/GROUP.json that have no reading yet
  board.py tags              tags already used two or more times, per heading
The tag headings come from settings.md.
"""
import datetime, fcntl, functools, glob, json, os, re, shutil, sys, unicodedata, webbrowser
from collections import Counter
from contextlib import contextmanager
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
def headings():
    """The bullet list under "## Tag headings" in settings.md."""
    m = re.search(r"^## Tag headings$(.*?)(?=^## |\Z)", open("settings.md", encoding="utf-8").read(), re.M | re.S)
    found = [x.strip() for x in re.findall(r"^- (.*)$", m[1] if m else "", re.M)]
    bad = [x for x in found if not re.fullmatch(r"[a-z]\w*", x)]
    if bad or not found or len(set(found)) != len(found):
        sys.exit("settings.md, Tag headings: needs a list of different lower-case single words" + (f", not {bad}" if bad else ""))
    return found
AXES = headings()
IMAGES = "../images"   # the owner's folder. Only ever read, never changed
ASSETS = "assets"      # the board's own copies, under simple names
BOARD = "board.json"   # everything on the board, newest first
REMOVED = "removed"    # one JSON file per image the owner took off the board, plus the picture in removed/assets/
PORT = int(os.environ.get("BOARD_PORT", 8791))
GROUPS = "groups"      # one JSON file per style group. The format is in STYLE-PACK.md, step 1
READINGS = "readings"  # one JSON file per image that has been read. The format is in the read-images skill

@contextmanager
def locked():
    with open(".board.lock", "w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield

def write(path, text):
    with open(path + ".tmp", "w", encoding="utf-8") as f: f.write(text)
    os.replace(path + ".tmp", path)

def read(path):
    with open(path, encoding="utf-8") as f: return json.load(f)

def dump(data): return json.dumps(data, ensure_ascii=False, indent=2) + "\n"

def load(): return read(BOARD) if os.path.exists(BOARD) else []

def save(es): write(BOARD, dump(es))

def removed(): return [read(f) for f in sorted(glob.glob(f"{REMOVED}/*.json"))]

def remove(id):
    es = load(); i = next(i for i, e in enumerate(es) if e["id"] == id)
    e = es.pop(i)
    os.makedirs(f"{REMOVED}/{ASSETS}", exist_ok=True)
    write(f"{REMOVED}/{id}.json", dump({**e, "position": i}))
    save(es)
    if os.path.exists(e["image"]): os.replace(e["image"], f"{REMOVED}/{e['image']}")

def restore(id):
    f = f"{REMOVED}/{id}.json"
    e = read(f); es = load()
    if os.path.exists(f"{REMOVED}/{e['image']}"): os.replace(f"{REMOVED}/{e['image']}", e["image"])
    es.insert(e.pop("position"), e); save(es)
    os.remove(f)

# ---- scanning. A file is new when its name, with any subfolder, is neither on the board nor taken off it.
def kind(path):
    """The picture's type from its first bytes, because an ending can be wrong. None if a browser can't show it."""
    with open(path, "rb") as f: b = f.read(16)
    if b[:3] == b"\xff\xd8\xff": return "jpg"
    if b[:8] == b"\x89PNG\r\n\x1a\n": return "png"
    if b[:4] == b"GIF8": return "gif"
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP": return "webp"
    if b[4:12] in (b"ftypavif", b"ftypavis"): return "avif"

def slug(text, otherwise):
    return re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()).strip("-")[:60].strip("-") or otherwise

def scan():
    os.makedirs(IMAGES, exist_ok=True); os.makedirs(ASSETS, exist_ok=True)
    es = load(); every = es + removed(); known = {e["file"] for e in every}; ids = {e["id"] for e in every}
    added, skipped = [], []
    for folder, inside, files in os.walk(IMAGES):
        inside[:] = sorted(x for x in inside if not x.startswith("."))
        for x in sorted(files):
            path = os.path.join(folder, x); name = unicodedata.normalize("NFC", os.path.relpath(path, IMAGES))
            if x.startswith(".") or name in known or name == "README.md": continue
            try:
                ending = kind(path)
                if not ending: skipped.append({"file": name, "why": "not a JPEG, PNG, GIF, WebP or AVIF picture"}); continue
                stem = os.path.splitext(name)[0]; id = base = slug(stem, "image"); n = 2
                while id in ids: id = f"{base}-{n}"; n += 1
                image = f"{ASSETS}/{id}.{ending}"; shutil.copyfile(path, image)
            except OSError as e: skipped.append({"file": name, "why": e.strerror or str(e)}); continue
            ids.add(id)
            added.append({"id": id, "title": os.path.basename(stem), "file": name, "date": datetime.date.today().isoformat(), "image": image, "palette": [], "tags": {}, "takeaway": "", "notes": ""})
    if added: save(added + es)
    return {"added": [e["id"] for e in added], "skipped": skipped}

def describe(new):
    es = load(); have = {e["id"]: e for e in es}
    for id, d in new.items():   # check everything first, so a mistake changes nothing
        if id not in have: raise ValueError(f"not on the board: {id}")
        for k, v in d.items():
            if k == "tags":
                if set(v) - set(AXES): raise ValueError(f"{id}: no such heading in settings.md: {', '.join(sorted(set(v) - set(AXES)))}")
                if not all(isinstance(t, list) and all(isinstance(x, str) for x in t) for t in v.values()): raise ValueError(f"{id}: each heading needs a list of words")
            elif k == "palette":
                if not all(re.fullmatch(r"#[0-9A-Fa-f]{6}", c) for c in v): raise ValueError(f"{id}: palette needs colours like #1A2B3C")
            elif k not in ("title", "author", "source", "takeaway", "notes"): raise ValueError(f"{id}: cannot set {k}")
            elif not isinstance(v, str): raise ValueError(f"{id}: {k} should be text")
    for id, d in new.items(): have[id].update({**d, "tags": {**have[id]["tags"], **d.get("tags", {})}})
    save(es)
    print("described", len(new))

# ---- style groups. Never touches the board itself.
def group_path(id):
    if not re.fullmatch(r"[a-z0-9-]+", id): raise ValueError("bad group id")
    return f"{GROUPS}/{id}.json"

def read_group(path):
    g = read(path)
    if not isinstance(g, dict): raise ValueError("not a group")
    blank = {"name": "", "step": 0, "picked": [], "why": {}, "turned_down": [], "suggested": [], "answered": {}, "designs": [], "preferred_design": {}, "table": {}, "described": {}, "summary": {}}
    g = {**blank, **g}
    g["why"] = {**{"drew_you_in": "", "must_survive": "", "by_accident": ""}, **g["why"]}
    g["preferred_design"] = {**{"pick": "", "why": ""}, **g["preferred_design"]}
    g["summary"] = {**{"ai": "", "owner": ""}, **g["summary"]}
    return g

def reading_path(image): return f"{READINGS}/{os.path.splitext(os.path.basename(image))[0]}.json"

def readings(images):
    """What has been read, by image. A file that cannot be read counts as a problem, not as unread."""
    found, bad = {}, []
    for x in images:
        f = reading_path(x)
        if not os.path.exists(f): continue
        try:
            r = read(f); r["summary"] = {**{"ai": "", "owner": ""}, **r.get("summary", {})}; found[x] = r
        except Exception as e: bad.append(f"{f}: {e}")
    return found, bad

def asked():
    """The questions behind the answers, from the skill and the owner's settings."""
    out = {}
    for f in ("../.claude/skills/read-images/questions.md", "settings.md"):
        if os.path.exists(f): out.update(re.findall(r"^- \*\*(\w+)\*\*: (.*)$", open(f, encoding="utf-8").read(), re.M))
    return out

def groups():
    found, bad = [], []
    for f in sorted(glob.glob(f"{GROUPS}/*.json"), key=os.path.getmtime):
        id = os.path.basename(f)[:-5]
        try: found.append({**read_group(f), "id": id, "review": os.path.isfile(f"../styles/{id}/review.html")})
        except Exception as x: bad.append(f"{f}: {x}")
    read, broken = readings({x["image"] for g in found for x in g["picked"]})
    return {"groups": found, "problems": bad + broken, "readings": read, "questions": asked()}

def write_group(id, g):
    write(group_path(id), dump(g))
    return {**g, "id": id}

def new_group(name):
    name = name.strip()
    if not name: raise ValueError("a group needs a name")
    os.makedirs(GROUPS, exist_ok=True)
    id = base = slug(name, "group")
    n = 2
    while os.path.exists(group_path(id)): id = f"{base}-{n}"; n += 1   # the file keeps this name if the group is renamed
    write(group_path(id), json.dumps({"name": name}))
    return write_group(id, read_group(group_path(id)))

def set_group(id, new):
    """Change only the parts the board sends, so what Claude wrote in the file (suggested, designs) is kept."""
    g = read_group(group_path(id))
    links = {x["image"]: x.get("source") for x in g["picked"] + g["turned_down"] + g["suggested"]}
    links.update({e["image"]: e.get("source") or None for e in removed() + load()})
    def known(x):
        if x not in links: raise ValueError(f"not on the board: {x}")
        return x
    text = lambda d, keys: {k: str(d.get(k, "")) for k in keys}
    for k, v in new.items():
        if k == "name":
            if not v.strip(): raise ValueError("a group needs a name")
            g[k] = v.strip()
        elif k == "step": g[k] = max(g[k], min(int(v), 2))   # the board finishes steps 1 and 2; later ones are not its job
        elif k == "picked": g[k] = [{"image": known(x), "source": links[x]} for x in dict.fromkeys(v)]
        elif k == "turned_down": g[k] = [{"image": known(x["image"]), "source": links[x["image"]], "reason": str(x["reason"])} for x in v]
        elif k == "why": g[k] = text(v, g["why"])
        elif k == "preferred_design": g[k] = text(v, ("pick", "why"))
        elif k == "answered": g[k] = {known(x): "in" if a == "in" else "out" for x, a in v.items()}
        elif k == "described":   # one per video, named by its frames without the -f4.jpg
            frames = {m[1] for x in links if (m := re.search(r"^assets/(.+)-f\d+\.\w+$", x))}
            if set(v) - frames: raise ValueError(f"not a video on the board: {', '.join(set(v) - frames)}")
            g[k] = {x: text(d, ("video", "audio")) for x, d in v.items()}
        elif k == "summary": g[k]["owner"] = str(v["owner"])   # the AI's own words are never changed from the board
        elif k == "readings":   # the owner's summary of single images, kept in the reading
            for x, words in v.items():
                f = reading_path(known(x)); r = read(f)
                r["summary"] = {**r.get("summary", {}), "owner": str(words)}
                write(f, dump(r))
        elif k == "table": g[k] = {known(x): [max(0, round(p[0])), max(0, round(p[1]))] for x, p in v.items()}
        else: raise ValueError(f"cannot change {k}")
    return write_group(id, g)

class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()
    def host_ok(self): return self.headers.get("Host") in (f"127.0.0.1:{PORT}", f"localhost:{PORT}")
    def reply(self, code, data):
        body = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        if not self.host_ok(): return self.reply(403, {"error": "local use only"})
        if self.path == "/": self.path = "/board.html"
        # A group's first-stop page, and the pictures it shows, live in its style pack
        if m := re.fullmatch(r"/review/([a-z0-9-]+)/(review\.html|(?:refs|crops)/[\w-][\w.-]*)", self.path):
            self.directory, self.path = f"../styles/{m[1]}", "/" + m[2]; return super().do_GET()
        if self.path in ("/api/board", "/api/groups"):
            try:
                with locked(): return self.reply(200, groups() if self.path.endswith("groups") else {"headings": AXES, "posts": load(), "removed": removed()})
            except Exception as x: return self.reply(500, {"error": str(x) or type(x).__name__})
        super().do_GET()
    def do_POST(self):
        # Only the board's own page may change files: other sites cannot send this Origin.
        if not self.host_ok() or self.headers.get("Origin") != "http://" + self.headers["Host"]:
            return self.reply(403, {"error": "local use only"})
        try:
            d = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            if self.path in ("/api/group/new", "/api/group"):
                with locked(): return self.reply(200, new_group(d["name"]) if self.path.endswith("new") else set_group(d["id"], d["set"]))
            if self.path == "/api/scan":
                with locked(): return self.reply(200, scan())
            if not re.fullmatch(r"[\w-]+", d["id"]): raise ValueError("bad id")
            with locked():
                if self.path == "/api/post": (restore if d["on"] else remove)(d["id"])
                else: return self.reply(404, {"error": "unknown"})
            self.reply(200, {"ok": True})
        except Exception as x: self.reply(400, {"error": str(x) or type(x).__name__})

def main():
    cmd, rest = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    if cmd == "serve":
        try: server = ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Handler, directory=os.getcwd()))
        except OSError as x: sys.exit(f"The board can't start on port {PORT}: {x.strerror}.\nIt may be open already. If not, choose another port: BOARD_PORT=9000 ./open-board.command")
        print(f"Mood board: http://127.0.0.1:{PORT}  (Ctrl-C to stop)", flush=True)
        webbrowser.open(f"http://127.0.0.1:{PORT}"); server.serve_forever()
    elif cmd == "scan":
        with locked(): r = scan()
        for x in r["added"]: print("added", x)
        for x in r["skipped"]: print("skipped", x["file"], "-", x["why"])
        print(len(r["added"]), "new")
    elif cmd == "untagged":
        for e in load():
            if not any(e["tags"].values()): print(e["id"], e["image"])
    elif cmd == "describe" and len(rest) == 1:
        with locked():
            try: describe(read(rest[0]))
            except (ValueError, AttributeError, TypeError) as x: sys.exit(f"nothing changed: {x}")
    elif cmd == "unread" and len(rest) == 1:
        for x in read_group(group_path(rest[0]))["picked"]:
            if not os.path.exists(reading_path(x["image"])): print(x["image"])
    elif cmd == "tags":
        for x in AXES:
            c = Counter(t for e in load() for t in e["tags"].get(x, []))
            print(f"{x}: " + ", ".join(f"{t} ({n})" for t, n in c.most_common() if n > 1))
    else: sys.exit(__doc__)

if __name__ == "__main__": main()
