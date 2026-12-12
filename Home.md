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
const courses = dv.pages('"School/Canvas/Courses"').sort((p) => p.name, "asc");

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

// ── Layout ──
const cols = el(root, "div", "home-cols");
const main = el(cols, "div", "home-main");
const side = el(cols, "div", "home-side");
const card = (parent, title, meta) => {
  const c = el(parent, "section", "home-card");
  const h = el(c, "div", "home-card-head");
  el(h, "div", "home-h", title);
  if (meta) (typeof meta === "string" ? el(h, "span", "home-meta", meta) : h.appendChild(meta));
  return c;
};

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
    el(tr, "td", "home-muted", a.course_code ?? "");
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
      newNote("School/Lectures", `${today.toISODate()} ${c.code ?? "Lecture"}`, "Lecture", { course: `[[${c.file.name}]]` });
    };
  }
}

// ── Projects ──
const projects = dv.pages('"Projects"').where((p) => !skip(p) && p.status !== "archived")
  .array()
  .sort((a, b) => ((a.status ?? "active") !== "active") - ((b.status ?? "active") !== "active") || b.file.mtime.toMillis() - a.file.mtime.toMillis())
  .slice(0, 6);
const projCard = card(side, "Projects");
if (!projects.length) el(projCard, "div", "home-empty", "No project notes yet. Use “Project note” above.");
for (const p of projects) {
  const row = el(projCard, "div", "home-row home-project");
  row.onclick = () => open(p.file.path);
  icon(row, "folder");
  const mid = el(row, "div", "home-grow");
  el(mid, "div", "home-mono", p.file.name);
  el(mid, "div", "home-small", `updated ${ago(p.file.mtime)} ago`);
  const status = String(p.status ?? "active").toLowerCase();
  el(row, "span", `home-pill is-${status}`, status[0].toUpperCase() + status.slice(1));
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
