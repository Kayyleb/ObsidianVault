# Obsidian vault: context for Claude

This repo is an Obsidian vault, synced across devices through GitHub. The owner uses Windows,
macOS and Linux (Fedora/Debian), is a CS student at Oregon Tech (Canvas: oit.instructure.com),
and also programs side projects. Setup steps for people live in `.github/README.md`.

## How the pieces fit

| Piece | Where | What it does |
|---|---|---|
| Device sync | Obsidian Git plugin, config in `.obsidian/plugins/obsidian-git/data.json` | Pull on start; commit + pull (merge) + push every 5 min. Device name = the per-device "{{hostname}} placeholder replacement" setting (Commit message section) |
| Optional headless sync | `.sync/vault-sync.sh`, `.sync/vault-sync.ps1`, `.sync/systemd/`, `.sync/launchd/` | Same cycle when Obsidian is closed; skips if `.git/index.lock` exists |
| Canvas sync | `.sync/canvas/canvas_sync.py` + `.github/workflows/canvas-sync.yml` | GitHub Action every 3 h. Needs repo secret `CANVAS_TOKEN`; optional Actions variable `CANVAS_EXCLUDE`. Writes `School/Canvas/Courses/*.md` and `School/Canvas/Assignments/<code>/*.md` |
| Projects sync | `.sync/github/projects_sync.py` + `.github/workflows/projects-sync.yml` | Action every 6 h. Writes only `gh_*` frontmatter (and `repo:` if missing) in `Projects/*.md`; creates notes for repos pushed in the last 30 days. Secret `GH_PROJECTS_TOKEN` (fine-grained, read-only) for private repos; variables `PROJECTS_EXCLUDE`, `PROJECTS_NEW_DAYS` |
| Homepage | `Home.md` (one `dataviewjs` block) | Header, quick-action buttons, link graph (canvas), Today tasks, Due soon + Courses from Canvas notes, Projects, AI usage, Recently edited, TIL, tags |
| Homepage styles | `.obsidian/snippets/home.css` | Palette block at the top (Pine and rust: forest green `#4e9a5e` dark / `#2f7a43` light, rust second colour), light + dark. Also tints all of Obsidian green |
| Templates | `Templates/` (Lecture, Project, TIL, Daily) | Used by homepage buttons; placeholders `{{title}}`, `{{date}}`, `{{course}}` |

Required Obsidian plugins: Git (Vinzent), Dataview (with "Enable JavaScript queries" on; preset in
`.obsidian/plugins/dataview/data.json`), Homepage (set to `Home`, Reading view). The `home` CSS
snippet must be enabled in Appearance.

## Rules

- **Never hand-edit `School/Canvas/`.** Every note there has `canvas-sync: true` and is rewritten or
  deleted by the Action. Formatting plugins (Linter etc.) must exclude that folder.
- Line endings are LF everywhere (`.gitattributes`), except `*.ps1` (CRLF).
- `.gitignore` keeps per-device state out (`workspace*.json`, `graph.json`, `.trash/`, OS junk).
- Projects on the homepage are notes directly in `Projects/` (not subfolders) with
  `status: active | paused | planning | done | archived`. Don't hand-edit `gh_*` fields; the sync owns them.
- Today tasks: unfinished tasks with `📅 YYYY-MM-DD` on or before today, plus all tasks in today's
  daily note (`Daily/YYYY-MM-DD.md`, or the core Daily notes plugin's folder/format if enabled).
- AI usage card: reads the LLM Usage Monitor's `usage-cache.json` from the local OS app-data folder
  (desktop only, via Node `fs`). Never copy those figures into vault files: the vault is pushed to GitHub,
  and the monitor is a confidential Harmonee project. Thresholds are in `USAGE` in `Home.md`.
- Graph colour groups and sizes: `GRAPH` and `graphGroups` near the top of `Home.md`; colours come
  from `--home-g-*` variables in `home.css`.

## Testing changes

- Canvas script: run with `CANVAS_URL`, `CANVAS_TOKEN`, and `VAULT_DIR` pointing at a scratch copy;
  it is stdlib-only Python 3.9+. Never print or commit the token.
- Homepage: it only runs inside Obsidian (Dataview API + `app`). After editing, reopen `Home.md`
  in Reading view and check the developer console (`Ctrl+Shift+I`) for errors.

## Common setup problems

- Obsidian Git says git isn't found (Windows): install Git for Windows, then fully restart Obsidian.
- Push asks for a password: run `gh auth login` then `gh auth setup-git`.
- Homepage shows the raw code block: Dataview missing, or JavaScript queries turned off.
- Homepage unstyled: `home` snippet not enabled in Settings → Appearance → CSS snippets.
- "No Canvas data yet": `CANVAS_TOKEN` secret missing, or the Action hasn't run; run it from the
  Actions tab, then Commit-and-sync in Obsidian. A 401 in the Action log means the token expired.
- Linux: the Flatpak build of Obsidian often can't see system git; use the .rpm/.deb or AppImage.
