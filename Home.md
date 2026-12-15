---
cssclasses:
  - home
---

```dataviewjs
// ───────── Homepage ─────────
// Needs: Dataview plugin with "Enable JavaScript queries" on, and the "home" CSS snippet.
// Folders it reads: School/Canvas (Canvas sync), Projects, TIL, Inbox, Templates.

const { DateTime } = dv.luxon;
const today = dv.date("today");
const endToday = today.endOf("day");
const now = DateTime.now();
const root = dv.container;
root.addClass("home-root");

const el = (parent, tag, cls, text) => parent.createEl(tag, { cls, text });
const open = (path) => app.workspace.openLinkText(path, "", false);
const isOwned = (p) => p["canvas-sync"] === true;
const skip = (p) => isOwned(p) || p.file.path.startsWith("Templates/") || p.file.path === dv.current().file.path;
const ago = (dt) => {
  const m = Math.max(0, Math.round(now.diff(dt, "minutes").minutes));
  return m < 60 ? `${m}m` : m < 1440 ? `${Math.round(m / 60)}h` : `${Math.round(m / 1440)}d`;
};
const ICON = {
  cal: '<svg viewBox="0 0 24 24"><rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg>',
  plus: '<svg viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></svg>',
  code: '<svg viewBox="0 0 24 24"><path d="m16 18 6-6-6-6M8 6l-6 6 6 6"/></svg>',
  inbox: '<svg viewBox="0 0 24 24"><path d="M22 12h-6l-2 3h-4l-2-3H2"/><path d="M5.5 5h13L22 12v6a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2v-6z"/></svg>',
  search: '<svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/></svg>',
  folder: '<svg viewBox="0 0 24 24"><path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/></svg>',
  ext: '<svg viewBox="0 0 24 24"><path d="M15 3h6v6M10 14 21 3M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/></svg>',
};
const icon = (parent, name) => { const s = parent.createSpan({ cls: "home-icon" }); s.innerHTML = ICON[name]; return s; };

// ── Notes from templates ──
async function ensureFolder(path) {
  if (path && !app.vault.getAbstractFileByPath(path)) await app.vault.createFolder(path);
}
async function fromTemplate(name, vars) {
  const f = app.vault.getAbstractFileByPath(`Templates/${name}.md`);
  let text = f ? await app.vault.read(f) : "# {{title}}\n";
  for (const [k, v] of Object.entries(vars)) text = text.replaceAll(`{{${k}}}`, v);
  return text;
}
async function newNote(folder, base, template, vars = {}) {
  await ensureFolder(folder);
  let name = base, i = 2;
  while (app.vault.getAbstractFileByPath(`${folder}/${name}.md`)) name = `${base} ${i++}`;
  const text = await fromTemplate(template, { title: name, date: today.toISODate(), course: "", ...vars });
  const file = await app.vault.create(`${folder}/${name}.md`, text);
  await app.workspace.getLeaf(false).openFile(file);
}

// ── Daily note (uses the core Daily notes settings when that plugin is on) ──
const dailyCore = app.internalPlugins.getPluginById("daily-notes");
const dailyOpts = (dailyCore?.enabled && dailyCore.instance?.options) || {};
const dailyFolder = (dailyOpts.folder ?? "Daily").replace(/^\/|\/$/g, "") || (dailyCore?.enabled ? "" : "Daily");
const dailyName = window.moment().format(dailyOpts.format || "YYYY-MM-DD");
const dailyPath = `${dailyFolder ? dailyFolder + "/" : ""}${dailyName}.md`;
async function openDaily() {
  if (dailyCore?.enabled) return app.commands.executeCommandById("daily-notes");
  const f = app.vault.getAbstractFileByPath(dailyPath);
  if (f) return app.workspace.getLeaf(false).openFile(f);
  await ensureFolder(dailyFolder);
  const created = await app.vault.create(dailyPath, await fromTemplate("Daily", { title: dailyName, date: today.toISODate() }));
  await app.workspace.getLeaf(false).openFile(created);
}
const search = (q) => app.internalPlugins.getPluginById("global-search")?.instance?.openGlobalSearch(q);

// ── Data ──
const pages = dv.pages().where((p) => !skip(p));
const tasks = pages.file.tasks.where((t) =>
  t.path === dailyPath
  || (!t.completed && ((t.due && t.due <= endToday) || (t.scheduled && t.scheduled <= endToday)))
  || (t.completed && t.completion && t.completion.hasSame(today, "day"))
).array()
  .sort((a, b) => (a.completed - b.completed) || ((a.due?.toMillis() ?? Infinity) - (b.due?.toMillis() ?? Infinity)))
  .slice(0, 10);

const assignments = dv.pages('"School/Canvas/Assignments"').where((p) => p.due);
const dueSoon = assignments.where((p) => !p.submitted
  && p.due <= today.plus({ days: 14 }).endOf("day")
  && (p.due >= now || (p.submittable && p.due >= today.minus({ days: 7 })))
).sort((p) => p.due, "asc").array().slice(0, 8);
const dueThisWeek = assignments.where((p) => !p.submitted && p.due >= now && p.due <= today.plus({ days: 7 }).endOf("day")).length;
const courses = dv.pages('"School/Canvas/Courses"').where((p) => (p.assignments_total ?? 0) > 0).sort((p) => p.name, "asc");
const shortCode = (code) => String(code ?? "").replace(/\s*\([^)]*\)\s*$/, "");

// ── Header ──
const header = el(root, "div", "home-header");
const hl = el(header, "div", "home-header-text");
el(hl, "div", "home-path", `~/vault/${dv.current().file.path}`);
el(hl, "div", "home-title", "Home");
const open_ = tasks.filter((t) => !t.completed).length;
el(hl, "div", "home-sub", `${today.toFormat("cccc, LLLL d")} · ${open_} task${open_ === 1 ? "" : "s"} today · ${dueThisWeek} deadline${dueThisWeek === 1 ? "" : "s"} this week`);
try {
  const stats = await Promise.all([".git/FETCH_HEAD", ".git/logs/HEAD"].map((p) => app.vault.adapter.stat(p).catch(() => null)));
  const last = Math.max(...stats.map((s) => s?.mtime ?? 0));
  if (last) {
    const head = await app.vault.adapter.read(".git/HEAD");
    const branch = (head.match(/refs\/heads\/(\S+)/) || [])[1] ?? "detached";
    const badge = el(header, "div", "home-badge");
    badge.createSpan({ cls: "home-dot" });
    badge.appendText(`synced · ${branch} · ${ago(DateTime.fromMillis(last))} ago`);
  }
} catch (e) { /* no git folder (e.g. mobile): no badge */ }

// ── Quick actions ──
const actions = el(root, "div", "home-actions");
const action = (label, ic, fn, cls = "") => {
  const b = el(actions, "button", `home-btn ${cls}`);
  icon(b, ic); b.appendText(label); b.onclick = fn; return b;
};
action("Today's note", "cal", openDaily, "is-primary");
action("Lecture note", "plus", () => newNote("School/Lectures", `${today.toISODate()} Lecture`, "Lecture"));
action("Project note", "code", () => newNote("Projects", "New project", "Project"));
const inboxCount = app.vault.getMarkdownFiles().filter((f) => f.path.startsWith("Inbox/")).length;
const inboxBtn = action("Inbox", "inbox", () => search("path:Inbox/"));
el(inboxBtn, "span", "home-count", String(inboxCount));
action("Search vault", "search", () => search(""));

const card = (parent, title, meta) => {
  const c = el(parent, "section", "home-card");
  const h = el(c, "div", "home-card-head");
  el(h, "div", "home-h", title);
  if (meta) (typeof meta === "string" ? el(h, "span", "home-meta", meta) : h.appendChild(meta));
  return c;
};

// ── Graph ──
// Tweak these: band height in px, most-linked notes shown, always-visible labels, and the colour groups.
const GRAPH = { height: 380, maxNodes: 350, labels: 7 };
const graphGroups = [
  { name: "School", color: "--home-g-school", test: (p) => p.startsWith("School/") },
  { name: "Projects", color: "--home-g-projects", test: (p) => p.startsWith("Projects/") },
  { name: "Daily", color: "--home-g-daily", test: (p) => p.startsWith(`${dailyFolder || "Daily"}/`) },
  { name: "TIL", color: "--home-g-til", test: (p) => p.startsWith("TIL/") },
  { name: "Other", color: "--home-g-other", test: () => true },
];

// <graph-fn>
function drawGraph(host, data, opt) {
  const css = getComputedStyle(host);
  const colors = opt.groups.map((g) => css.getPropertyValue(g.color).trim() || "#888");
  const edgeColor = css.getPropertyValue("--text-faint").trim() || "#666";
  const labelColor = css.getPropertyValue("--text-muted").trim() || "#999";
  const strongColor = css.getPropertyValue("--text-normal").trim() || "#ddd";
  const bg = css.getPropertyValue("--background-secondary").trim() || "#111";
  const mono = css.getPropertyValue("--font-monospace").trim() || "monospace";

  const wrap = host.createDiv({ cls: "home-graph" });
  wrap.style.height = `${opt.height}px`;
  const canvas = wrap.createEl("canvas");
  const ctx = canvas.getContext("2d");
  const N = data.nodes;
  const index = new Map(N.map((n, i) => [n.path, i]));
  const E = data.edges.map(([s, t]) => [index.get(s), index.get(t)]);
  const near = N.map(() => new Set());
  for (const [a, b] of E) { near[a].add(b); near[b].add(a); }
  const cache = opt.cache;
  N.forEach((n, i) => {
    const c = cache[n.path], ang = i * 2.39996, r = 12 * Math.sqrt(i + 1);
    n.x = c ? c.x : Math.cos(ang) * r; n.y = c ? c.y : Math.sin(ang) * r;
    n.vx = n.vy = 0;
    n.r = 2.2 + Math.sqrt(n.deg) * 1.5;
  });
  const labelled = new Set([...N.keys()].sort((a, b) => N[b].deg - N[a].deg).slice(0, opt.labels));
  const reduce = window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
  let alpha = N.length && N.every((n) => cache[n.path]) ? 0.06 : 1;
  let W = 0, H = 0, dpr = 1, hover = -1, running = false;
  const view = { sx: 1, sy: 1, x: 0, y: 0 };

  function tick() {
    const k = alpha, gx = 0.012 * Math.max(0.25, H / (W || 1)), gy = 0.03;
    for (let i = 0; i < N.length; i++) {
      const a = N[i];
      for (let j = i + 1; j < N.length; j++) {
        const b = N[j];
        let dx = b.x - a.x, dy = b.y - a.y;
        const d2 = dx * dx + dy * dy || 0.01;
        if (d2 > 62500) continue;
        const d = Math.sqrt(d2), f = Math.min(8, (700 * k) / d2);
        dx /= d; dy /= d;
        a.vx -= dx * f; a.vy -= dy * f; b.vx += dx * f; b.vy += dy * f;
      }
    }
    for (const [i, j] of E) {
      const a = N[i], b = N[j];
      const dx = b.x - a.x, dy = b.y - a.y, d = Math.sqrt(dx * dx + dy * dy) || 0.01;
      const f = ((d - 34) * 0.05 * k) / d;
      a.vx += dx * f; a.vy += dy * f; b.vx -= dx * f; b.vy -= dy * f;
    }
    for (const n of N) {
      n.vx = (n.vx - n.x * gx * k) * 0.6; n.vy = (n.vy - n.y * gy * k) * 0.6;
      n.x += n.vx; n.y += n.vy;
    }
    alpha *= 0.982;
  }
  function fit(snap) {
    if (!N.length || !W) return;
    let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
    for (const n of N) { x0 = Math.min(x0, n.x); x1 = Math.max(x1, n.x); y0 = Math.min(y0, n.y); y1 = Math.max(y1, n.y); }
    const pad = 36;
    // Fill the wide band: stretch sideways up to 1.8x, never squash.
    const fx = (W - 2 * pad) / Math.max(1, x1 - x0), fy = (H - 2 * pad) / Math.max(1, y1 - y0);
    const sy = Math.min(fx, fy, 3), sx = Math.min(fx, sy * 1.8);
    const tx = W / 2 - ((x0 + x1) / 2) * sx, ty = H / 2 - ((y0 + y1) / 2) * sy;
    const t = snap ? 1 : 0.15;
    view.sx += (sx - view.sx) * t; view.sy += (sy - view.sy) * t; view.x += (tx - view.x) * t; view.y += (ty - view.y) * t;
  }
  const px = (n) => n.x * view.sx + view.x, py = (n) => n.y * view.sy + view.y;

  function draw() {
    if (!W) return;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, W, H);
    const lit = (i) => hover < 0 || i === hover || near[hover].has(i);
    ctx.lineWidth = 1;
    for (const [i, j] of E) {
      const on = hover >= 0 && (i === hover || j === hover);
      ctx.globalAlpha = on ? 0.8 : hover >= 0 ? 0.05 : 0.2;
      ctx.strokeStyle = on ? colors[N[hover].group] : edgeColor;
      ctx.beginPath(); ctx.moveTo(px(N[i]), py(N[i])); ctx.lineTo(px(N[j]), py(N[j])); ctx.stroke();
    }
    N.forEach((n, i) => {
      const c = colors[n.group], glow = i === hover || (hover < 0 && labelled.has(i));
      ctx.globalAlpha = lit(i) ? 1 : 0.15;
      ctx.shadowColor = c; ctx.shadowBlur = glow ? 14 : 0;
      ctx.fillStyle = c;
      ctx.beginPath(); ctx.arc(px(n), py(n), n.r * (i === hover ? 1.5 : 1), 0, Math.PI * 2); ctx.fill();
    });
    ctx.shadowBlur = 0;
    ctx.globalAlpha = 1;
    ctx.font = `11px ${mono}`;
    ctx.textBaseline = "middle";
    const show = hover >= 0 ? [hover, ...[...near[hover]].sort((a, b) => N[b].deg - N[a].deg).slice(0, 6)] : [...labelled];
    const placed = [];
    for (const i of show) {
      const n = N[i], label = n.name.length > 28 ? n.name.slice(0, 27) + "…" : n.name;
      const w = ctx.measureText(label).width;
      const x = Math.min(px(n) + n.r + 6, W - w - 6), y = py(n);
      const box = [x - 2, y - 8, x + w + 2, y + 8];
      if (i !== hover && placed.some((b) => box[0] < b[2] && box[2] > b[0] && box[1] < b[3] && box[3] > b[1])) continue;
      placed.push(box);
      ctx.lineWidth = 4; ctx.strokeStyle = bg; ctx.lineJoin = "round";
      ctx.strokeText(label, x, y);
      ctx.fillStyle = i === hover ? strongColor : labelColor;
      ctx.fillText(label, x, y);
    }
    ctx.globalAlpha = 1;
  }
  function frame() {
    if (!canvas.isConnected) { ro.disconnect(); running = false; return; }
    for (let s = 0; s < 2; s++) tick();
    fit(false); draw();
    if (alpha > 0.004) requestAnimationFrame(frame);
    else { running = false; fit(true); draw(); for (const n of N) cache[n.path] = { x: n.x, y: n.y }; }
  }
  function start() {
    if (reduce) { while (alpha > 0.004) tick(); fit(true); draw(); for (const n of N) cache[n.path] = { x: n.x, y: n.y }; return; }
    if (!running) { running = true; requestAnimationFrame(frame); }
  }
  function resize() {
    dpr = window.devicePixelRatio || 1; W = wrap.clientWidth; H = wrap.clientHeight;
    canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
    canvas.style.width = `${W}px`; canvas.style.height = `${H}px`;
    fit(true); draw();
  }
  const ro = new ResizeObserver(() => { resize(); start(); });
  ro.observe(wrap);
  const pick = (e) => {
    const r = canvas.getBoundingClientRect(), mx = e.clientX - r.left, my = e.clientY - r.top;
    let best = -1, bd = 14 * 14;
    N.forEach((n, i) => { const d = (px(n) - mx) ** 2 + (py(n) - my) ** 2; if (d < bd) { bd = d; best = i; } });
    return best;
  };
  canvas.onmousemove = (e) => { const h = pick(e); if (h !== hover) { hover = h; canvas.style.cursor = h >= 0 ? "pointer" : "default"; draw(); } };
  canvas.onmouseleave = () => { hover = -1; draw(); };
  canvas.onclick = (e) => { const h = pick(e); if (h >= 0) opt.onOpen(N[h].path); };

  const legend = host.createDiv({ cls: "home-legend" });
  opt.groups.forEach((g, gi) => {
    const count = N.filter((n) => n.group === gi).length;
    if (!count) return;
    const item = legend.createSpan({ cls: "home-legend-item" });
    item.createSpan({ cls: "home-legend-dot" }).style.background = colors[gi];
    item.appendText(`${g.name} ${count}`);
  });
  return legend;
}
// </graph-fn>

function graphData() {
  const ok = (p) => p.endsWith(".md") && !p.startsWith("Templates/") && p !== dv.current().file.path;
  const degree = {}, seen = new Set(), edges = [];
  for (const [s, targets] of Object.entries(app.metadataCache.resolvedLinks)) {
    if (!ok(s)) continue;
    for (const t of Object.keys(targets)) {
      const key = s < t ? `${s}\n${t}` : `${t}\n${s}`;
      if (!ok(t) || t === s || seen.has(key)) continue;
      seen.add(key); edges.push([s, t]);
      degree[s] = (degree[s] ?? 0) + 1; degree[t] = (degree[t] ?? 0) + 1;
    }
  }
  const keep = new Set(Object.keys(degree).sort((a, b) => degree[b] - degree[a]).slice(0, GRAPH.maxNodes));
  const nodes = [...keep].map((path) => ({
    path, deg: degree[path], name: path.split("/").pop().replace(/\.md$/, ""),
    group: graphGroups.findIndex((g) => g.test(path)),
  }));
  return { nodes, edges: edges.filter(([s, t]) => keep.has(s) && keep.has(t)) };
}

const gdata = graphData();
const graphCard = card(root, "Graph", `${gdata.nodes.length} notes · ${gdata.edges.length} links`);
graphCard.addClass("home-graph-card");
if (gdata.nodes.length < 3) {
  el(graphCard, "div", "home-empty", "Your graph fills in as you link notes with [[double brackets]].");
} else {
  window.__homeGraphCache ??= {};
  const legend = drawGraph(graphCard, gdata, { ...GRAPH, groups: graphGroups, cache: window.__homeGraphCache, onOpen: open });
  const full = el(legend, "button", "home-mini home-legend-open", "Open graph view");
  full.onclick = () => app.commands.executeCommandById("graph:open");
}

// ── Layout ──
const cols = el(root, "div", "home-cols");
const main = el(cols, "div", "home-main");
const side = el(cols, "div", "home-side");

// ── Today ──
async function toggleTask(t, done) {
  const file = app.vault.getAbstractFileByPath(t.path);
  if (!file) return;
  await app.vault.process(file, (data) => {
    const lines = data.split("\n");
    let line = lines[t.line];
    if (line === undefined || !/^\s*(?:[-*+]|\d+\.)\s+\[.\]/.test(line)) return data;
    if (done) {
      line = line.replace(/\[ \]/, "[x]");
      if (!line.includes("✅")) line += ` ✅ ${today.toISODate()}`;
    } else {
      line = line.replace(/\[[xX]\]/, "[ ]").replace(/\s*✅\s*\d{4}-\d{2}-\d{2}/u, "");
    }
    lines[t.line] = line;
    return lines.join("\n");
  });
}
const cleanTask = (t) => t.text
  .replace(/[📅⏳🛫✅➕⏫🔼🔽🔺⏬]️?\s*(\d{4}-\d{2}-\d{2})?/gu, "")
  .replace(/\[[\w-]+::[^\]]*\]/g, "")
  .replace(/(^|\s)#[\w/-]+/g, " ")
  .replace(/\s+/g, " ").trim();

const doneCount = tasks.filter((t) => t.completed).length;
const todayCard = card(main, "Today", `${doneCount} / ${tasks.length} done`);
if (!tasks.length) {
  el(todayCard, "div", "home-empty", "Nothing due today. Add a task with a 📅 date, or write one in today's note.");
}
for (const t of tasks) {
  const row = el(todayCard, "label", "home-task" + (t.completed ? " is-done" : ""));
  const box = row.createEl("input", { type: "checkbox" });
  box.checked = t.completed;
  box.onchange = () => toggleTask(t, box.checked);
  const text = el(row, "span", "home-task-text", cleanTask(t) || "(empty task)");
  text.onclick = (e) => { e.preventDefault(); open(t.path); };
  if (t.tags?.length) el(row, "span", "home-tag", t.tags[0]);
}

// ── Due soon (Canvas) ──
const dueCard = card(main, "Due soon", assignments.length ? "from Canvas" : null);
if (!courses.length) {
  el(dueCard, "div", "home-empty", "No Canvas data yet. Run the “Canvas sync” workflow in GitHub → Actions, then let the vault pull.");
} else if (!dueSoon.length) {
  el(dueCard, "div", "home-empty", "Nothing due in the next two weeks.");
} else {
  const wrap = el(dueCard, "div", "home-table-wrap");
  const table = el(wrap, "table", "home-table");
  const hr = el(el(table, "thead"), "tr");
  ["Assignment", "Course", "Due"].forEach((h) => el(hr, "th", null, h));
  const body = el(table, "tbody");
  for (const a of dueSoon) {
    const tr = el(body, "tr");
    const name = el(tr, "td");
    const link = el(name, "a", "home-link", a.title ?? a.file.name);
    link.onclick = () => open(a.file.path);
    if (a.url) {
      const ext = el(name, "a", "home-ext");
      ext.href = a.url; ext.setAttr("aria-label", "Open in Canvas"); icon(ext, "ext");
    }
    el(tr, "td", "home-muted", shortCode(a.course_code));
    const due = el(tr, "td", "home-due");
    const days = Math.round(a.due.startOf("day").diff(today, "days").days);
    const timeTxt = a.due.toFormat("HH:mm") === "23:59" ? "" : `, ${a.due.toFormat("h:mm a")}`;
    el(due, "span", "home-muted", a.due.toFormat("ccc LLL d") + timeTxt);
    const [label, tone] = a.due < now ? ["overdue", "is-red"]
      : days === 0 ? ["today", "is-amber"]
      : days === 1 ? ["tomorrow", "is-amber"]
      : [`${days} days`, days <= 2 ? "is-amber" : ""];
    el(due, "span", `home-chip ${tone}`, label);
  }
}

// ── Courses (Canvas) ──
if (courses.length) {
  const sec = el(main, "section", "home-section");
  el(sec, "div", "home-h", "Courses");
  const grid = el(sec, "div", "home-courses");
  for (const c of courses) {
    const box = el(grid, "div", "home-course");
    box.onclick = () => open(c.file.path);
    const top = el(box, "div", "home-course-top");
    el(top, "span", "home-course-name", c.name ?? c.file.name);
    const notes = c.file.inlinks.where((l) => { const p = dv.page(l.path); return p && !isOwned(p); }).length;
    el(top, "span", "home-meta", `${notes} note${notes === 1 ? "" : "s"}`);
    const bar = el(box, "div", "home-bar");
    bar.setAttr("title", `${c.assignments_done ?? 0} of ${c.assignments_total ?? 0} assignments done`);
    el(bar, "div", "home-bar-fill").style.width = `${Math.min(100, c.progress ?? 0)}%`;
    const next = assignments.where((a) => a.course_code === c.code && !a.submitted && a.due >= now).sort((a) => a.due, "asc").first();
    const foot = el(box, "div", "home-course-foot");
    el(foot, "span", "home-muted", next ? `Next: ${next.title} · ${next.due.toFormat("LLL d")}` : "Nothing due");
    const add = el(foot, "button", "home-mini", "+ note");
    add.setAttr("aria-label", `New lecture note for ${c.name}`);
    add.onclick = (e) => {
      e.stopPropagation();
      newNote("School/Lectures", `${today.toISODate()} ${shortCode(c.code) || "Lecture"}`, "Lecture", { course: `[[${c.file.name}]]` });
    };
  }
}

// ── Projects ──
// GitHub fields (gh_*) are filled by the Projects sync Action; notes without a repo still show.
const LANG = { TypeScript: "#3178c6", JavaScript: "#f1e05a", Python: "#3572a5", Rust: "#dea584", C: "#555555",
  "C++": "#f34b7d", "C#": "#178600", Java: "#b07219", Go: "#00add8", HTML: "#e34c26", CSS: "#663399", Kotlin: "#a97bff",
  Swift: "#f05138", Dart: "#00b4ab", Shell: "#89e051", Vue: "#41b883", Svelte: "#ff3e00", Ruby: "#701516", PHP: "#4f5d95", Lua: "#000080" };
const lastActive = (p) => (p.gh_pushed ? DateTime.fromISO(String(p.gh_pushed)) : p.file.mtime);
const projectStatus = (p) => {
  const s = String(p.status ?? "active").toLowerCase();
  return s === "active" && p.gh_pushed && now.diff(lastActive(p), "days").days > 14 ? "quiet" : s;
};
const projects = dv.pages('"Projects"').where((p) => !skip(p) && p.file.folder === "Projects" && p.status !== "archived")
  .array()
  .sort((a, b) => (projectStatus(a) !== "active") - (projectStatus(b) !== "active") || lastActive(b).toMillis() - lastActive(a).toMillis())
  .slice(0, 8);
const projCard = card(side, "Projects", projects.some((p) => p.gh_pushed) ? "from GitHub" : null);
if (!projects.length) el(projCard, "div", "home-empty", "No project notes yet. Use “Project note” above.");
for (const p of projects) {
  const row = el(projCard, "div", "home-project2");
  row.onclick = () => open(p.file.path);
  const top = el(row, "div", "home-project-top");
  const name = el(top, "span", "home-mono home-grow home-ellipsis", p.file.name);
  if (p.gh_private === true) { const lock = el(name, "span", "home-lock", " 🔒︎"); lock.setAttr("aria-label", "Private repo"); }
  if (p.gh_url) {
    const gh = el(top, "a", "home-ext");
    gh.href = p.gh_url; gh.setAttr("aria-label", "Open on GitHub"); icon(gh, "ext");
    gh.onclick = (e) => e.stopPropagation();
  }
  const status = projectStatus(p);
  el(top, "span", `home-pill is-${status}`, status[0].toUpperCase() + status.slice(1));
  if (p.gh_last_commit) el(row, "div", "home-commit home-ellipsis", `“${p.gh_last_commit}”`);
  const meta = el(row, "div", "home-project-meta");
  if (p.gh_language) {
    const lang = el(meta, "span", "home-lang");
    lang.createSpan({ cls: "home-lang-dot" }).style.background = LANG[p.gh_language] ?? "var(--text-faint)";
    lang.appendText(p.gh_language);
  }
  el(meta, "span", null, p.gh_pushed ? `pushed ${ago(lastActive(p))} ago` : `note updated ${ago(p.file.mtime)} ago`);
  if (p.gh_issues !== undefined && p.gh_issues !== null) el(meta, "span", null, `${p.gh_issues} issue${p.gh_issues === 1 ? "" : "s"}`);
  const weeks = Array.isArray(p.gh_activity) ? p.gh_activity.map(Number) : [];
  if (weeks.length) {
    const spark = el(meta, "span", "home-spark");
    spark.setAttr("title", `${weeks.reduce((a, b) => a + b, 0)} commits in the last ${weeks.length} weeks`);
    const max = Math.max(1, ...weeks);
    for (const w of weeks) {
      const bar = el(spark, "i");
      bar.style.height = `${Math.max(1, Math.round((w / max) * 16))}px`;
      bar.style.opacity = w ? String(0.45 + 0.55 * (w / max)) : "0.25";
    }
  }
}

// ── AI usage (LLM Usage Monitor) ──
// Reads the monitor's own cache file on whichever computer Obsidian is open on, so every device shows
// its own figures. Nothing is written to the vault, so none of it is committed or pushed.
// Desktop only (phones and tablets have no file access): the card is left out there.
const USAGE = { refreshSeconds: 60, staleMinutes: 15, warn: 70, high: 90 };
const nodeRequire = !app.isMobile && typeof window.require === "function" ? window.require : null;
if (nodeRequire) {
  const fs = nodeRequire("fs"), os = nodeRequire("os"), path = nodeRequire("path"), proc = nodeRequire("process");
  const plat = proc.platform, xdg = proc.env.XDG_CONFIG_HOME;
  const dataRoot = plat === "win32" ? proc.env.APPDATA
    : plat === "darwin" ? path.join(os.homedir(), "Library", "Application Support")
    : xdg && path.isAbsolute(xdg) ? xdg : path.join(os.homedir(), ".config");
  const usageFile = path.join(dataRoot ?? ".", "ClaudeCodeUsageMonitor", "usage-cache.json");
  const osName = { darwin: "macOS", win32: "Windows", linux: "Linux" }[plat] ?? plat;
  const device = os.hostname().replace(/\.local$/, "");
  const PROVIDERS = { claude_code: "Claude Code", codex: "Codex", cursor: "Cursor", opencode: "OpenCode", antigravity: "Antigravity" };
  const span = (secs) => {
    const m = Math.max(0, Math.round(secs / 60)), d = Math.floor(m / 1440), h = Math.floor((m % 1440) / 60);
    return d ? `${d}d ${h}h` : h ? `${h}h ${m % 60}m` : `${m}m`;
  };
  const money = (x) => `$${x.toFixed(x >= 100 ? 0 : 2)}`;

  const usageMeta = createSpan({ cls: "home-meta", text: `${device} · ${osName}` });
  const usageCard = card(side, "AI usage", usageMeta);
  const usageBody = el(usageCard, "div", "home-usage");
  const renderUsage = async () => {
    let cache = null, missing = false;
    try { cache = JSON.parse(await fs.promises.readFile(usageFile, "utf8")); }
    catch (e) {
      missing = e.code === "ENOENT";
      if (!missing && usageBody.childElementCount) return; // caught the monitor mid-write: keep what's shown
    }
    usageBody.empty();
    const nowSecs = Date.now() / 1000;
    if (!cache) {
      el(usageBody, "div", "home-empty", missing
        ? `No LLM Usage Monitor data on this ${osName} computer. Install and start the monitor here to see it.`
        : "Couldn't read the monitor's usage file.");
      return;
    }
    const age = nowSecs - (cache.updated_unix ?? 0);
    usageMeta.setText(`${device} · ${span(age)} ago`);
    usageMeta.setAttr("title", `Read from ${usageFile}`);

    const subs = Object.entries(cache.data ?? {}).filter(([k, v]) => k !== "__local__" && v && typeof v === "object");
    if (!subs.length) el(usageBody, "div", "home-empty", "No subscriptions signed in to the monitor on this computer.");
    for (const [key, u] of subs) {
      const block = el(usageBody, "div", "home-usage-provider");
      const top = el(block, "div", "home-usage-top");
      el(top, "span", "home-mono home-grow", PROVIDERS[key] ?? key);
      if (u.stale) el(top, "span", "home-chip", "not current");
      const windows = [["Session", u.session], [u.weekly_label ?? "Week", u.weekly], ["Month", u.monthly], ["Credits", u.credits]];
      for (const [label, w] of windows) {
        if (!w || typeof w.percentage !== "number") continue;
        const pct = Math.max(0, Math.min(100, w.percentage));
        const resets = w.resets_at?.secs_since_epoch;
        const row = el(block, "div", "home-usage-row");
        row.setAttr("title", `${label}: ${pct.toFixed(1)}% used` + (resets ? `, resets in ${span(resets - nowSecs)}` : ""));
        el(row, "span", "home-usage-label", label);
        const bar = el(row, "div", "home-bar home-grow");
        el(bar, "div", "home-bar-fill" + (pct >= USAGE.high ? " is-red" : pct >= USAGE.warn ? " is-amber" : "")).style.width = `${pct}%`;
        el(row, "span", "home-usage-pct", `${Math.round(pct)}%`);
        el(row, "span", "home-usage-reset", resets ? `↻ ${span(resets - nowSecs)}` : "");
      }
    }

    const local = Object.values(cache.data?.__local__ ?? {}).filter((v) => v && typeof v === "object" && v.today);
    if (local.length) {
      const sum = (k) => local.reduce((s, v) => s + (Number(v[k]?.cost) || 0), 0);
      el(usageBody, "div", "home-small home-usage-cost", `≈ ${money(sum("today"))} today · ${money(sum("month"))} this month at API prices`);
    }
    if (age > USAGE.staleMinutes * 60) {
      el(usageBody, "div", "home-small home-usage-warn", `Not updated for ${span(age)}. Is the monitor running on this computer?`);
    } else if (cache.poll_ok === false) {
      el(usageBody, "div", "home-small home-usage-warn", "The monitor's last check failed; these are the previous figures.");
    }
  };
  await renderUsage();
  const usageTimer = setInterval(() => (root.isConnected ? renderUsage() : clearInterval(usageTimer)), USAGE.refreshSeconds * 1000);
}

// ── Recently edited ──
const recentCard = card(side, "Recently edited");
for (const p of pages.sort((p) => p.file.mtime, "desc").array().slice(0, 5)) {
  const row = el(recentCard, "div", "home-row home-recent");
  row.onclick = () => open(p.file.path);
  el(row, "span", "home-grow home-ellipsis", p.file.name);
  el(row, "span", "home-meta", ago(p.file.mtime));
}

// ── Today I learned ──
const til = dv.pages('"TIL"').where((p) => !skip(p)).sort((p) => p.file.ctime, "desc").first();
const logLink = createEl("a", { cls: "home-link home-small", text: "New →" });
logLink.onclick = () => newNote("TIL", `${today.toISODate()} TIL`, "TIL");
const tilCard = card(side, "Today I learned", logLink);
if (til) {
  const t = el(tilCard, "a", "home-link home-til-title", til.file.name);
  t.onclick = () => open(til.file.path);
  const raw = await dv.io.load(til.file.path);
  const body = raw.replace(/^---[\s\S]*?\n---\s*/, "").replace(/^#\s.*\n?/m, "").trim().slice(0, 600);
  if (body) dv.el("div", body, { container: tilCard, cls: "home-til-body" });
} else {
  el(tilCard, "div", "home-empty", "Log something you learned with “New →”.");
}

// ── Tags ──
const counts = {};
for (const p of pages) for (const tag of p.file.etags ?? []) counts[tag] = (counts[tag] ?? 0) + 1;
const top = Object.entries(counts).sort((a, b) => b[1] - a[1]).slice(0, 8);
if (top.length) {
  const foot = el(root, "div", "home-tags");
  el(foot, "span", "home-muted", "Browse by tag");
  for (const [tag] of top) {
    const b = el(foot, "button", "home-tagbtn", tag);
    b.onclick = () => search(`tag:${tag}`);
  }
}
```
