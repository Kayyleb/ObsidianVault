---
cssclasses:
  - dashboard-desktop
---

> [!hero] `=dateformat(date(today), "EEEE, MMMM d")`
>
> ![[header-bg.jpg]]
>
> Week `=dateformat(date(today), "W")`

> [!big] This week
> ```dataviewjs
> // Shows your newest note whose name starts with "To Do"
> const note = dv.pages('""')
>   .where(p => p.file.name.startsWith("To Do"))
>   .sort(p => p.file.ctime, "desc")
>   .first();
> if (!note) {
>   dv.paragraph("No to-do list yet. Make a note whose name starts with **To Do**.");
> } else {
>   dv.paragraph(note.file.link);
>   const text = await dv.io.load(note.file.path);
>   dv.paragraph(text.replace(/^---[\s\S]*?---\n/, ""));
> }
> ```

> [!side] Projects
> ```dataview
> TABLE WITHOUT ID
>   link(file.path, regexreplace(file.name, "^[0-9]+ | ?([0-9]+ )?[—-] (Home|README)$", "")) AS "Project",
>   status AS "Status"
> FROM #project
> WHERE status != "done" AND status != "archived"
> SORT file.name ASC
> ```

> [!side] Recent
> ```dataview
> LIST
> FROM ""
> WHERE !contains(file.path, "Dashboard")
>   AND !contains(file.path, "_Archive")
>   AND !contains(file.path, "Tags/")
> SORT file.mtime DESC
> LIMIT 6
> ```

> [!tile] [[School]]
> Classes and notes
>
> - [[Discrete|Discrete Math]]
> - [[Linear Algebra]]
> - [[Mathematical Stats]]
> - [[Linux]]
> - [[Senior Project]]

> [!tile] [[Personal Code Projects|Code Projects]]
> Apps and docs
>
> - [[00 Punch — Home|Punch]]
> - [[Ashtray 00 — Home|Ashtray]]
> - [[Personalized Workout Tracker|Workout Tracker]]
> - [[Web Pool Project|Web Pool]]
> - [[Docker]]

> [!tile] [[Career]]
> Jobs and portfolio
>
> - [[Job Applications]]
> - [[Personal Code Projects|Portfolio projects]]

> [!tile] [[2026 Goals|Goals]]
> Goals and life areas
>
> - [[2026 Goals]]
> - [[Q4 Focus]]
> - [[Monthly Review]]
> - [[Health Log|Health]]
> - [[Finance Overview|Finance]]
> - [[Reading List|Reading]]
