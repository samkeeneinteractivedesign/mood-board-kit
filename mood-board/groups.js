// Picking style groups: a picking mode on the board, a tray, full-screen questions, and a table.
// Saves through tools/board.py into groups/NAME.json. Never changes the board itself.
// Uses entries, removed, canSave, $, esc, find, post and warn from board.html.
const Groups = (() => {
  const QUESTIONS = [["drew_you_in", "What drew you in?"], ["must_survive", "What must survive?"], ["by_accident", "What is there by accident?"]];
  const HEADINGS = ["colour", "layout", "line", "type", "texture", "layers", "oddities"];
  const OPEN = "moodboard.group";   // which group was open last, remembered per browser
  let readings = {}, asked = {};    // what the AI saw in each image, and the questions it answered
  const edited = new Set();         // images whose summary was changed here and is not saved yet
  let all = [], now = null, picking = false, naming = false, folded = false, screen = null, asking = null, shown = 0;
  let editing = false;              // a group that is done being picked changes only after Change pictures
  let gone = null;                  // the images last taken out, and where they were, for Put back

  const el = (tag, cls) => { const x = document.createElement(tag); x.className = cls; document.body.append(x); return x; };
  const tray = el("section", "g-tray"); tray.hidden = true; tray.setAttribute("aria-label", "Style group");
  const full = el("dialog", "g-full"), big = el("dialog", "g-full g-big");

  // ---- finding things
  const owner = image => entries.find(e => e.image === image) || removed.find(e => e.image === image);
  const url = image => (removed.includes(owner(image)) ? "removed/" : "") + image;
  const title = image => owner(image)?.title || image;
  const img = (image, extra = "") => `<img src="${esc(url(image))}" alt="${esc(title(image))}" ${extra}>`;
  const has = image => now?.picked.some(x => x.image === image);
  const canPick = () => !now || now.step < 1 || editing;
  const waiting = () => now.suggested.filter(x => !now.answered[x.image]);
  const video = image => image.match(/^assets\/(.+)-f\d+\.\w+$/)?.[1];   // every frame of one video shares this name
  const videos = () => [...new Map(now.picked.filter(x => video(x.image)).reverse().map(x => [video(x.image), x.image]))].reverse();

  // ---- saving: only the changed parts are sent, one request at a time, and a failed one is tried again
  const dirty = new Map(); let timer, busy = Promise.resolve(), failed = "";
  function save(...keys) {
    const set = dirty.get(now.id) || new Set(); keys.forEach(k => set.add(k)); dirty.set(now.id, set);
    clearTimeout(timer); timer = setTimeout(flush, 400); status();
  }
  const part = (g, k) => k === "picked" ? g.picked.map(x => x.image) : k === "turned_down" ? g.turned_down.map(({ image, reason }) => ({ image, reason }))
    : k === "readings" ? Object.fromEntries([...edited].filter(i => readings[i]).map(i => [i, readings[i].summary.owner])) : g[k];
  function flush() {
    clearTimeout(timer);
    return busy = busy.then(async () => {
      for (const [id, keys] of [...dirty]) {
        const g = all.find(g => g.id === id), set = Object.fromEntries([...keys].map(k => [k, part(g, k)]));
        dirty.delete(id);
        try { await post("/api/group", { id, set }); failed = ""; for (const [i, words] of Object.entries(set.readings || {})) if (readings[i].summary.owner === words) edited.delete(i); }
        catch (x) { dirty.set(id, new Set([...keys, ...(dirty.get(id) || [])])); failed = x.message; clearTimeout(timer); timer = setTimeout(flush, 4000); break; }
      }
      status();
    });
  }
  function status() {
    document.querySelectorAll("[data-status]").forEach(x => { x.textContent = failed ? `Not saved: ${failed}. Trying again.` : dirty.size ? "Saving…" : "Saved"; x.className = failed ? "g-bad" : "g-mute"; });
  }
  addEventListener("beforeunload", ev => { if (dirty.size) { flush(); ev.preventDefault(); } });

  async function load() {
    const r = await fetch("/api/groups"); if (!r.ok) throw new Error("groups");
    const d = await r.json(), id = now?.id || localStorage.getItem(OPEN);
    all = d.groups; readings = d.readings || {}; asked = d.questions || {}; now = all.find(g => g.id === id) || all.at(-1) || null;
    if (d.problems.length) warn("Could not read a style group: " + d.problems.join("; "));
    $("#pickBtn").disabled = !canSave;
  }
  // Claude may have added suggestions to the file since: look again on coming back to this window.
  addEventListener("focus", async () => {
    if (!canSave || dirty.size || full.contains(document.activeElement) && document.activeElement.matches("textarea")) return;
    const before = JSON.stringify([all, readings]);
    try { await busy; if (dirty.size) return; await load(); } catch { return; }
    if (JSON.stringify([all, readings]) !== before) draw();
  });

  // ---- changing the group
  function put(image) {
    if (!has(image)) now.picked.push({ image });
    now.turned_down = now.turned_down.filter(x => x.image !== image);
  }
  function drop(image) { now.picked = now.picked.filter(x => x.image !== image); delete now.table[image]; }
  function takeOut(images) {
    gone = { id: now.id, was: now.picked.map((x, at) => ({ x, at, spot: now.table[x.image] })).filter(w => images.includes(w.x.image)) };
    images.forEach(drop);
  }
  function putBack() {
    for (const { x, at, spot } of gone.was) if (!has(x.image)) { now.picked.splice(at, 0, x); if (spot) now.table[x.image] = spot; }
    gone = null; changed();
  }
  function goneLine() {
    const w = gone?.id === now.id ? gone.was.filter(w => !has(w.x.image)) : []; if (!w.length) return "";
    const one = w.length === 1;
    return `<span class="g-gone" role="status">Took out ${one ? `“${esc(title(w[0].x.image))}”` : `${w.length} images`}. ${one ? "It's" : "They're"} still on the main board. <button class="g-btn" data-do="putback">Put back</button></span>`;
  }
  const changed = () => { save("picked", "turned_down", "table"); draw(); };
  function toggle(images) {
    if (!now) { naming = true; draw(); return; }
    const every = images.every(has); every ? takeOut(images) : images.forEach(put); changed();
  }
  function use(id) { flush(); editing = false; now = all.find(g => g.id === id); localStorage.setItem(OPEN, id); shown = 0; draw(); }
  async function create(name) {
    try {
      const r = await fetch("/api/group/new", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ name }) });
      const g = await r.json(); if (!r.ok) throw new Error(g.error);
      all.push(g); naming = false; use(g.id);
    } catch (x) { warn("Group not made: " + x.message); }
  }

  // ---- the board
  function marks() {
    document.body.classList.toggle("picking", picking);
    $("#pickBtn").textContent = picking ? "Close style group" : all.length ? "View or pick a style group" : "Pick a style group";
    document.querySelectorAll("#grid .card").forEach(c => {
      const can = picking && !c.classList.contains("nopick"), on = can && canPick();
      c.querySelectorAll("[data-pic]").forEach(b => { b.classList.toggle("picked", can && has(b.dataset.pic)); if (b.className.includes("leadbtn")) { b.disabled = !on; b.setAttribute("aria-pressed", !!(can && has(b.dataset.pic))); } });
    });
  }
  $("#pickBtn").onclick = () => { picking = !picking; editing = false; naming = picking && !now; folded = false; draw(); };
  $("#grid").addEventListener("click", ev => {
    const b = ev.target.closest("button"), c = b?.closest(".card"); if (!picking || !c || c.classList.contains("nopick")) return;
    if (b.dataset.pic && canPick()) toggle([b.dataset.pic]);
    if ("closer" in b.dataset) closer(c.querySelector(".leadbtn").dataset.pic);
  });

  // ---- the tray
  function drawTray() {
    tray.hidden = !picking; if (!picking) return;
    if (naming || !now) {
      tray.innerHTML = `<form class="g-row"><input name="name" placeholder="Name this group" aria-label="Group name" required maxlength="80"><button class="g-btn main">Start picking</button>${now ? `<button type="button" class="g-btn" data-do="cancel">Cancel</button>` : ""}<span class="g-mute">A working name is fine. You can change it later.</span></form>`;
      tray.querySelector("input").focus(); return;
    }
    const n = now.picked.length, w = waiting().length, left = tray.querySelector(".g-strip")?.scrollLeft || 0;
    const unread = now.picked.filter(x => !readings[x.image]).length;
    const next = n && now.step >= 1 && (unread || now.step >= 2 && !now.suggested.length) ? `<p class="g-mute">${unread ? `${unread} image${unread === 1 ? " has" : "s have"} no reading yet.` : "Your picks and reasons are saved."} To go on, tell Claude: <code>Follow mood-board/STYLE-PACK.md for the group ${esc(now.id)}</code></p>` : "";
    tray.innerHTML = `<div class="g-row"><input data-name value="${esc(now.name)}" aria-label="Group name" maxlength="80">
      ${all.length > 1 ? `<select aria-label="Open another group">${all.map(g => `<option value="${esc(g.id)}" ${g === now ? "selected" : ""}>${esc(g.name)} (${g.picked.length})</option>`).join("")}</select>` : ""}
      <button class="g-btn" data-do="new">New group</button><span class="g-mute">${n} image${n === 1 ? "" : "s"}</span><span class="g-sp"></span><span data-status></span>
      <button class="g-btn" data-do="table" ${n ? "" : "disabled"}>Table</button>
      ${now.summary.ai || unread < n ? `<button class="g-btn" data-do="readings">Readings</button>` : ""}
      ${now.step >= 2 && now.suggested.length ? `<button class="g-btn ${w ? "main" : ""}" data-do="suggest">Suggestions${w ? ` (${w})` : ""}</button>` : ""}
      ${now.review ? `<a class="g-btn" href="/review/${esc(now.id)}/review.html" target="_blank">Did I see this right?</a>` : ""}
      ${now.designs.length ? `<button class="g-btn" data-do="designs">Designs</button>` : ""}
      ${now.step < 1 ? "" : `<button class="g-btn" data-do="why" ${n ? "" : "disabled"}>Say why</button>`}
      ${canPick() ? `<button class="g-btn main" data-do="${now.step < 1 ? "why" : "stop"}" ${n ? "" : "disabled"}>Done picking</button>` : `<button class="g-btn" data-do="edit">Change pictures</button>`}
      <button class="g-btn" data-do="fold" aria-expanded="${!folded}">${folded ? "Unfold" : "Fold away"}</button></div>
      ${goneLine()}${folded ? "" : (n ? `<div class="g-strip">${now.picked.map(x => `<div><button data-note="${esc(x.image)}" aria-label="Notes on: ${esc(title(x.image))}">${img(x.image)}<span>Notes</span></button>${canPick() ? `<button class="g-x" data-off="${esc(x.image)}" aria-label="Take out: ${esc(title(x.image))}" title="Take out">×</button>` : ""}</div>`).join("")}</div>` : `<p class="g-mute">${canPick() ? "Click any image on the board." : "No images. Press Change pictures to add some."}</p>`) + next}`;
    const s = tray.querySelector(".g-strip"); if (s) s.scrollLeft = n > shown && shown ? 1e6 : left;
    shown = n; status();
  }
  tray.addEventListener("submit", ev => { ev.preventDefault(); const v = ev.target.elements.name.value.trim(); if (v) create(v); });
  tray.addEventListener("input", ev => { if ("name" in ev.target.dataset && ev.target.value.trim()) { now.name = ev.target.value; save("name"); } });
  tray.addEventListener("change", ev => {
    if (ev.target.matches("select")) return use(ev.target.value);
    if ("name" in ev.target.dataset) drawTray();   // an emptied name comes back
  });
  tray.addEventListener("click", ev => {
    const b = ev.target.closest("button"), d = b?.dataset; if (!b) return;
    if (d.off) toggle([d.off]);
    if (d.note) openNotes(d.note);
    if (d.do === "putback") putBack();
    if (d.do === "new") { naming = true; drawTray(); }
    if (d.do === "cancel") { naming = false; drawTray(); }
    if (d.do === "stop") { flush(); picking = editing = false; draw(); }
    if (d.do === "edit") { editing = true; draw(); }
    if (d.do === "fold") { folded = !folded; drawTray(); }
    if (d.do === "why") { if (now.step < 1) { now.step = 1; save("step"); } open("drew_you_in"); }
    if (["table", "readings", "suggest", "designs"].includes(d.do)) open(d.do);
  });

  // ---- full screen
  function open(what) { screen = what; asking = null; drawFull(true); }
  function openNotes(image) {
    open("readings");
    const r = [...full.querySelectorAll(".g-read")].find(x => x.dataset.read === image), more = r.querySelector("details");
    if (more) more.open = true;
    r.scrollIntoView(); (more?.querySelector("summary") || r.querySelector("button")).focus({ preventScroll: true });
  }
  function close() { screen = null; full.close(); }
  full.addEventListener("close", () => { screen = null; document.documentElement.style.overflow = ""; flush(); draw(); });
  function closer(image) { big.innerHTML = `<button aria-label="Close">${img(image)}<span>${esc(title(image))}. Click or press Esc to close.</span></button>`; big.showModal(); }
  function closerFile(src) { big.innerHTML = `<button aria-label="Close"><img src="${esc(src)}" alt=""><span>Click or press Esc to close.</span></button>`; big.showModal(); }
  big.onclick = () => big.close();

  const box = (path, label) => { const [a, b] = path; const v = a === "turned_down" ? now.turned_down.find(x => x.image === b).reason : now[a][b]; return `<textarea data-a="${a}" data-b="${esc(b)}" aria-label="${esc(label)}">${esc(v)}</textarea>`; };
  const montage = () => `<div class="g-mont ${now.picked.length < 4 ? "few" : ""}">${now.picked.map(x => `<button data-see="${esc(x.image)}" aria-label="Look closer: ${esc(title(x.image))}">${img(x.image)}</button>`).join("")}</div>`;
  const back = `<button class="g-btn" data-do="close">Back to the board</button>`;
  function drawFull(fresh) {
    if (!screen) return;
    if (!full.open) { full.showModal(); document.documentElement.style.overflow = "hidden"; }
    if (screen === "table") return drawTable();
    const q = QUESTIONS.findIndex(x => x[0] === screen), pages = videos().length ? 4 : 3;
    full.innerHTML = screen === "describe" ? drawDescribe() : screen === "readings" ? drawReadings() : q >= 0 ? `<div class="g-room">${montage()}<div class="g-ask"><h2>${QUESTIONS[q][1]}</h2>${box(["why", screen], QUESTIONS[q][1])}
        <div class="g-row g-foot">${q ? `<button class="g-btn" data-go="${q - 1}">Back</button>` : ""}<button class="g-btn main" data-go="${q + 1}">${q + 1 === pages ? "Finish" : "Next"}</button><span class="g-mute">${q + 1} of ${pages}</span><span data-status></span><span class="g-sp"></span>${back}</div></div></div>`
      : screen === "suggest" ? drawSuggest() : drawDesigns();
    status(); if (fresh) (screen !== "readings" && full.querySelector("textarea") || full.querySelector(".main"))?.focus();
  }
  function drawDescribe() {
    const say = (v, k, label) => `<label>${label}<textarea data-a="described" data-b="${esc(v)}" data-c="${k}">${esc(now.described[v]?.[k] || "")}</textarea></label>`;
    return `<div class="g-room wide"><div class="g-ask"><h2>Describe the videos, if you like</h2><p class="g-mute">Optional. Claude sees only still frames and can't hear, so a short note helps.</p>
      ${videos().map(([v, image]) => `<div class="g-no"><button class="g-hero" data-see="${esc(image)}" aria-label="Look closer: ${esc(title(image))}">${img(image)}</button><div class="g-say">${say(v, "video", "Video")}${say(v, "audio", "Audio")}</div></div>`).join("")}
      <div class="g-row g-foot"><button class="g-btn" data-go="2">Back</button><button class="g-btn main" data-go="4">Finish</button><span class="g-mute">4 of 4</span><span data-status></span><span class="g-sp"></span>${back}</div></div></div>`;
  }
  // Summaries. The box shows the owner's words, or the AI's when there are none. An image's summary has its name as the key, the group's has none.
  const summary = image => image ? readings[image].summary : now.summary;
  const source = s => s.owner ? `Your version. <button class="g-link" data-undo-edit>Go back to the AI's</button>` : s.ai ? "Written by the AI. Type to change it." : "The AI has not written one yet. You can write your own.";
  const sumBox = (image, label) => { const s = summary(image); return `<div class="g-sum" data-sum="${esc(image)}"><textarea aria-label="${esc(label)}">${esc(s.owner || s.ai)}</textarea><p class="g-mute" data-source>${source(s)}</p></div>`; };
  function rewrite(box, words) {
    const s = summary(box.dataset.sum), was = !!s.owner; s.owner = words.trim() && words !== s.ai ? words : "";
    if (box.dataset.sum) edited.add(box.dataset.sum);
    if (was !== !!s.owner) box.querySelector("[data-source]").innerHTML = source(s);
    save(box.dataset.sum ? "readings" : "summary");
  }
  function details(r) {
    const row = (head, notes, how = "") => `<dt>${esc(head)}${how ? ` <span class="g-mute">${esc(how)}</span>` : ""}</dt>${notes.map(t => `<dd>${esc(t)}</dd>`).join("")}`;
    return `<details><summary>Everything it saw</summary><dl>${row("First look", [r.look || ""])}
      ${HEADINGS.filter(h => r.seen?.[h]).map(h => row(h[0].toUpperCase() + h.slice(1), r.seen[h].map(n => n.note))).join("")}
      ${Object.entries(r.questions || {}).map(([q, a]) => row(asked[q] || q, [a.text], a.basis || a.state)).join("")}</dl></details>`;
  }
  function drawReadings() {
    return `<div class="g-room wide"><div class="g-ask"><h2>${esc(now.name)}</h2><div class="g-sumall"><h3>The group</h3>${sumBox("", "Summary of the group")}</div>
      ${now.picked.map(({ image }) => `<div class="g-read" data-read="${esc(image)}"><button class="g-hero" data-see="${esc(image)}" aria-label="Look closer: ${esc(title(image))}">${img(image)}</button><div>${readings[image] ? sumBox(image, `Summary of ${title(image)}`) + details(readings[image]) : `<p class="g-mute">Not read yet.</p>`}</div></div>`).join("")}
      <div class="g-row g-foot"><span data-status></span><span class="g-sp"></span>${back}</div></div></div>`;
  }
  function drawSuggest() {
    const w = waiting(), x = w[0], out = asking && now.turned_down.some(t => t.image === asking);
    let ask;
    if (out) ask = `<h2>Why isn't it?</h2><button class="g-hero" data-see="${esc(asking)}">${img(asking)}</button>${box(["turned_down", asking], "Why isn't it?")}<div class="g-row"><button class="g-btn main" data-do="asked">${w.length ? "Next image" : "Done"}</button><button class="g-btn" data-undo="${esc(asking)}">Undo</button></div><p class="g-mute">You can leave this empty.</p>`;
    else if (x) ask = `<h2>${x.kind === "remove" ? "Does this one fit?" : "Does this belong?"}</h2><button class="g-hero" data-see="${esc(x.image)}">${img(x.image)}</button><p><b>Claude:</b> ${esc(x.why)}</p>
      <div class="g-row"><button class="g-btn" data-in="${esc(x.image)}">${x.kind === "remove" ? "Yes, keep it" : "Yes, add it"}</button><button class="g-btn" data-out="${esc(x.image)}">${x.kind === "remove" ? "No, take it out" : "No, not it"}</button><span class="g-mute">${w.length} left</span></div>`;
    else ask = `<h2>That's all of them</h2>${now.turned_down.length ? `<p>Not in the group, and why:</p>` : ""}${now.turned_down.map(t => `<div class="g-no"><button class="g-hero" data-see="${esc(t.image)}">${img(t.image)}</button>${box(["turned_down", t.image], "Why isn't it?")}<button class="g-btn" data-undo="${esc(t.image)}">Undo</button></div>`).join("")}`;
    return `<div class="g-room">${montage()}<div class="g-ask">${ask}<div class="g-row g-foot"><span data-status></span><span class="g-sp"></span>${back}</div></div></div>`;
  }
  function drawDesigns() {
    const p = now.preferred_design.pick;
    return `<div class="g-room wide"><div class="g-ask"><h2>Which would you keep?</h2><div class="g-designs">${now.designs.map((d, i) => `<div><button class="see" data-file="${esc(d)}" aria-label="Look closer at design ${i + 1}"><img src="${esc(d)}" alt="Design ${i + 1}"></button><button class="g-btn" data-like="${esc(d)}" aria-pressed="${p === d}">${p === d ? "Picked" : "Pick"} ${i + 1}</button></div>`).join("")}<div><button class="g-btn" data-like="none" aria-pressed="${p === "none"}">None of them</button></div></div>
      <label><b>${p === "none" ? "Why none of them?" : "Why that one?"}</b>${box(["preferred_design", "why"], "Why?")}</label><div class="g-row g-foot"><span data-status></span><span class="g-sp"></span>${back}</div></div></div>`;
  }

  // ---- the table. Positions are only for looking: the style pack ignores them.
  const W = 246, H = 186;
  function drawTable() {
    const scroll = full.querySelector(".g-scroll"), at = scroll ? [scroll.scrollLeft, scroll.scrollTop] : [0, 0];
    const cols = Math.max(1, Math.floor((innerWidth - 24) / W)), spots = Object.values(now.table); let fresh = false;
    for (const { image } of now.picked) if (!now.table[image]) {
      for (let n = 0; ; n++) { const x = 16 + n % cols * W, y = 16 + Math.floor(n / cols) * H; if (!spots.some(p => Math.abs(p[0] - x) < W - 14 && Math.abs(p[1] - y) < H - 14)) { spots.push(now.table[image] = [x, y]); fresh = true; break; } }
    }
    if (fresh) save("table");
    full.innerHTML = `<div class="g-table"><header><b>${esc(now.name)}</b><span class="g-mute">Drag images around to think. Where they sit changes nothing in the style.</span>${goneLine()}<span class="g-sp"></span><span data-status></span>${back}</header>
      <div class="g-scroll"><div class="g-plane">${Object.keys(now.table).filter(has).map(i => `<div class="g-it" tabindex="0" data-it="${esc(i)}" aria-label="${esc(title(i))}. Move with the arrow keys." style="left:${now.table[i][0]}px;top:${now.table[i][1]}px">${img(i, `draggable="false"`)}<div><button data-see="${esc(i)}">Look closer</button><button data-off="${esc(i)}">Take out</button></div></div>`).join("")}</div></div></div>`;
    grow(); [full.querySelector(".g-scroll").scrollLeft, full.querySelector(".g-scroll").scrollTop] = at; status();
  }
  function grow() {
    const p = full.querySelector(".g-plane"), at = Object.entries(now.table).filter(([i]) => has(i)).map(x => x[1]);
    p.style.minWidth = Math.max(0, ...at.map(a => a[0] + W)) + "px"; p.style.minHeight = `max(100%, ${Math.max(0, ...at.map(a => a[1] + H))}px)`;
  }
  function move(it, x, y) { const a = now.table[it.dataset.it]; a[0] = Math.max(0, Math.round(x)); a[1] = Math.max(0, Math.round(y)); it.style.left = a[0] + "px"; it.style.top = a[1] + "px"; }
  full.addEventListener("pointerdown", ev => {
    const it = ev.target.closest(".g-it"); if (!it || ev.button || ev.target.closest("button")) return;
    const i = it.dataset.it, [x, y] = now.table[i], x0 = ev.clientX, y0 = ev.clientY, s = full.querySelector(".g-scroll"), l = s.scrollLeft, t = s.scrollTop;
    it.setPointerCapture(ev.pointerId); it.classList.add("up");
    const go = e => move(it, x + e.clientX - x0 + s.scrollLeft - l, y + e.clientY - y0 + s.scrollTop - t);
    const end = e => {
      it.removeEventListener("pointermove", go); it.removeEventListener("pointerup", end); it.removeEventListener("pointercancel", end); it.classList.remove("up");
      if (e.type === "pointercancel") return move(it, x, y);
      const a = now.table[i]; if (a[0] === x && a[1] === y) return;
      delete now.table[i]; now.table[i] = a;            // last moved is on top, now and next time
      if (it.nextElementSibling) it.parentElement.append(it);
      grow(); save("table");
    };
    it.addEventListener("pointermove", go); it.addEventListener("pointerup", end); it.addEventListener("pointercancel", end);
  });
  full.addEventListener("keydown", ev => {
    const by = { ArrowLeft: [-22, 0], ArrowRight: [22, 0], ArrowUp: [0, -22], ArrowDown: [0, 22] }[ev.key], it = ev.target;
    if (!by || !it.matches?.(".g-it")) return;
    ev.preventDefault(); const a = now.table[it.dataset.it]; move(it, a[0] + by[0], a[1] + by[1]); grow(); save("table");
  });

  full.addEventListener("change", ev => {   // an emptied summary goes back to the AI's
    const b = ev.target.closest("[data-sum]"); if (b && !ev.target.value.trim()) ev.target.value = summary(b.dataset.sum).ai;
  });
  full.addEventListener("input", ev => {
    const sum = ev.target.closest("[data-sum]"); if (sum) return rewrite(sum, ev.target.value);
    const { a, b, c } = ev.target.dataset; if (!a) return;
    if (a === "described") now.described[b] = { video: "", audio: "", ...now.described[b], [c]: ev.target.value };
    else if (a === "turned_down") now.turned_down.find(x => x.image === b).reason = ev.target.value; else now[a][b] = ev.target.value;
    save(a);
  });
  full.addEventListener("click", ev => {
    const b = ev.target.closest("button"), d = b?.dataset; if (!b) return;
    if ("undoEdit" in d) { const x = b.closest("[data-sum]"), t = x.querySelector("textarea"); t.value = summary(x.dataset.sum).ai; rewrite(x, ""); t.focus(); return; }
    if (d.do === "close") close();
    if (d.see) closer(d.see);
    if (d.file) closerFile(d.file);
    if (d.do === "putback") putBack();
    if (d.off) { takeOut([d.off]); save("picked", "table"); now.picked.length ? drawTable() : close(); }
    if (d.go) {
      const q = QUESTIONS[+d.go];
      if (q) { screen = q[0]; drawFull(true); }
      else { if (now.step < 2) { now.step = 2; save("step"); } +d.go === 3 && videos().length ? open("describe") : now.suggested.length ? open("suggest") : close(); }
    }
    if (d.in) { put(d.in); now.answered[d.in] = "in"; save("picked", "turned_down", "answered"); drawFull(true); }
    if (d.out) { drop(d.out); now.turned_down = [...now.turned_down.filter(x => x.image !== d.out), { image: d.out, reason: "" }]; now.answered[d.out] = "out"; asking = d.out; save("picked", "turned_down", "answered", "table"); drawFull(true); }
    if (d.do === "asked") { asking = null; drawFull(true); }
    if (d.undo) {
      const s = now.suggested.find(x => x.image === d.undo); now.turned_down = now.turned_down.filter(x => x.image !== d.undo); delete now.answered[d.undo];
      if (s?.kind === "remove") put(d.undo);
      asking = null; save("picked", "turned_down", "answered"); drawFull(true);
    }
    if (d.like) { now.preferred_design.pick = now.preferred_design.pick === d.like ? "" : d.like; save("preferred_design"); drawFull(); }
  });

  function draw() { marks(); drawTray(); drawFull(); }
  return { load, marks };
})();
