# Obsidian vault, synced through GitHub

This repo **is** the vault. Every computer clones it, opens the folder in Obsidian, and the
**Obsidian Git** plugin keeps it in sync automatically:

- pulls when Obsidian starts
- commits + pulls + pushes every 5 minutes
- pulls every 5 minutes
- commit messages include the device name, so you can see where every edit came from

An optional background timer (`.sync/`) can also sync when Obsidian is closed.

> This file lives in `.github/` so GitHub shows it but Obsidian doesn't list it as a note.

---

## 1. Install git + GitHub CLI (each computer, once)

| OS | Command |
|---|---|
| Windows | `winget install Git.Git GitHub.cli` (then reopen the terminal) |
| macOS | `brew install git gh` |
| Fedora | `sudo dnf install git gh` |
| Debian | `sudo apt install git gh` |

Then sign git in to GitHub (same on every OS):

```sh
gh auth login        # GitHub.com → HTTPS → login with browser
gh auth setup-git    # lets git (and the Obsidian plugin) push without asking
git config --global user.name  "Your Name"
git config --global user.email "you@example.com"
```

## 2. First computer: move the vault in

```sh
gh repo clone Kayyleb/ObsidianVault ~/obsidian-vault
```

1. Close Obsidian.
2. Copy **everything** from your old vault folder into `~/obsidian-vault`, including the hidden
   `.obsidian` folder (turn on "show hidden files" if you can't see it). Don't overwrite
   `.obsidian/plugins/obsidian-git/data.json` if asked; that's the sync config.
3. Open Obsidian → **Open folder as vault** → pick `~/obsidian-vault`.
4. Settings → Community plugins → turn off Restricted mode → Browse → install **Git**
   (by Vinzent / "Obsidian Git") → Enable. It picks up the settings already in this repo.
5. Set this computer's **device name**: in Settings, type `hostname` in the search box and fill in
   **{{hostname}} placeholder replacement** (Git plugin → Commit message), e.g. `desktop-win`,
   `macbook`, `fedora`. It's stored per device, so it never syncs.
6. Command palette (`Ctrl/Cmd+P`) → **Git: Commit-and-sync**. Your whole vault is now on GitHub.

Once it works, you can delete (or archive) the old vault folder.

## 3. Every other computer

```sh
gh repo clone Kayyleb/ObsidianVault ~/obsidian-vault
```

Open the folder as a vault in Obsidian, turn off Restricted mode when it asks (the Git plugin
comes down with the repo, so there's nothing to install), and set a **Device name** (step 5 above).
Done.

**Linux note:** use the `.rpm`/`.deb` or AppImage build of Obsidian. The Flatpak build is
sandboxed and often can't find the system `git` or your GitHub login.

## 4. Optional: sync even when Obsidian is closed

Useful if you edit notes with other apps, or want a machine to keep pulling in the background.
The script skips a run if the plugin is mid-sync, so both can be on at once.

**Fedora / Debian (systemd):**
```sh
chmod +x ~/obsidian-vault/.sync/vault-sync.sh
mkdir -p ~/.config/systemd/user
cp ~/obsidian-vault/.sync/systemd/vault-sync.* ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now vault-sync.timer
journalctl --user -u vault-sync -f     # watch it run
```

**macOS (launchd):** keep the vault outside `~/Documents`, `~/Desktop` and `~/Downloads`. macOS
privacy protection blocks background jobs from reading those folders, and the log shows
`Operation not permitted`. `~/obsidian-vault` works. Replace `YOUR_USER` in the plist, then:
```sh
chmod +x ~/obsidian-vault/.sync/vault-sync.sh
cp ~/obsidian-vault/.sync/launchd/com.obsidian.vault-sync.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.obsidian.vault-sync.plist
```

**Windows (Task Scheduler)**, in PowerShell:
```powershell
schtasks /Create /SC MINUTE /MO 5 /TN "Obsidian Vault Sync" /TR "powershell -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File $HOME\obsidian-vault\.sync\vault-sync.ps1"
```

## 5. Homepage (`Home.md`)

A dashboard note with today's tasks, Canvas deadlines, course progress, projects, recent notes and
your latest "Today I learned". It needs two community plugins and one CSS snippet (once per vault;
the settings then sync to your other computers):

1. Settings → Community plugins → Browse → install and enable **Dataview** and **Homepage**.
2. Settings → Dataview → turn on **Enable JavaScript queries** (already set if you see it on).
3. Settings → Appearance → CSS snippets → reload → turn on **home**.
4. Settings → Homepage → set the homepage to **Home**, and "Use when opening normally" to
   **Reading view**.

How it finds things:

| Section | Comes from |
|---|---|
| Today | Unfinished tasks due today or earlier (`- [ ] thing 📅 2026-12-12`), plus every task in today's daily note |
| Due soon, Courses | `School/Canvas/`, filled by the Canvas sync below |
| Course "notes" count | Notes that link to the course note, e.g. `course: "[[CST 356 Web Development]]"` in a lecture note |
| Projects | Notes in `Projects/` with `status: active`, `paused`, `done` or `archived` (archived ones are hidden) |
| Today I learned | The newest note in `TIL/` |
| Inbox | Notes in `Inbox/` |
| AI usage | The LLM Usage Monitor's cache file on the computer you're on (`~/Library/Application Support/ClaudeCodeUsageMonitor` on macOS, `%APPDATA%\ClaudeCodeUsageMonitor` on Windows, `~/.config/ClaudeCodeUsageMonitor` on Linux). Read live every minute and never saved into the vault. Not shown on phones |
| Graph | Links between your notes, coloured by folder. Hover a note to light up its links, click to open it. Change the colours, height and note limit in the `GRAPH` and `graphGroups` lines near the top of `Home.md` |

The buttons create notes from `Templates/` (Lecture, Project, TIL, Daily). Edit those templates freely.

## 6. Canvas sync

A GitHub Action (`.github/workflows/canvas-sync.yml`) runs every 3 hours, reads your current
courses and assignments from oit.instructure.com, and commits them as notes under
`School/Canvas/`. Your devices pull them like any other change.

One-time setup:

1. In Canvas: Account → Settings → **+ New Access Token**. Purpose "Obsidian", leave the expiry
   empty (or pick a date and repeat this when it expires). Copy the token.
2. On GitHub: this repo → Settings → Secrets and variables → Actions → **New repository secret**.
   Name `CANVAS_TOKEN`, paste the token. Don't put it anywhere else.
3. Actions tab → **Canvas sync** → **Run workflow**. After a minute, `School/Canvas/` appears.

Notes:
- Notes in `School/Canvas/` are rewritten on every run. Write your own notes elsewhere and link
  to them.
- A course you don't want (orientation, a club): Settings → Secrets and variables → Actions →
  Variables → `CANVAS_EXCLUDE` = comma-separated words from the course names, e.g. `orientation,club`.
- Old courses drop off by themselves when their term ends.
- If a run fails with "401", the token expired or was deleted: make a new one and update the secret.

## 7. GitHub projects sync

A second Action (`.github/workflows/projects-sync.yml`) runs every 6 hours and adds GitHub activity to
the notes in `Projects/`: language, last push, open issues, last commit message and an 8-week
commit chart. It only writes `gh_*` lines (and `repo:` when missing) at the top of each note.

- A note is linked through its `repo:` line, or automatically when its name matches one of your
  repos ("Workout Tracker" ↔ `workout-tracker`).
- A repo of yours pushed in the last 30 days with no note gets a new note from `Templates/Project.md`.
  To skip repos, add an Actions variable `PROJECTS_EXCLUDE` (comma-separated names); to stop
  creating notes, set `PROJECTS_NEW_DAYS` to `0`.
- Active projects with no push in 14 days show as **Quiet**. A `status:` you set yourself
  (paused, planning, done) always wins.

Without a token it sees public repos only. For private repos:

1. GitHub → Settings → Developer settings → Fine-grained tokens → **Generate new token**.
   Repository access: **All repositories**. Permissions: **Contents: Read-only**,
   **Issues: Read-only**, **Pull requests: Read-only** (Metadata is added automatically).
2. This repo → Settings → Secrets and variables → Actions → **New repository secret**:
   name `GH_PROJECTS_TOKEN`, paste the token.
3. Actions tab → **Projects sync** → **Run workflow**.

## 8. If two devices edit the same note

Usually git merges it on its own. If both changed the **same lines**, you'll get a conflict notice:

1. Open the note. Look for the blocks between `<<<<<<<` and `>>>>>>>`.
2. Keep the text you want, delete the markers.
3. Run **Git: Commit-and-sync**.

To avoid most conflicts: let a device finish syncing (status bar) before you close it, and give a
newly opened device a few seconds to pull before typing.

## What is and isn't synced

| Synced | Not synced (per device) |
|---|---|
| Notes, images, attachments | Open tabs / pane layout (`workspace.json`) |
| Themes, plugins, hotkeys, settings | Graph view layout, cache |
| Obsidian Git config | `.trash/`, OS junk files |

GitHub rejects single files over 100 MB, so keep big videos or PDFs out of the vault.

## iOS (if you ever want it)

The Git plugin is unreliable on iPhone/iPad. The usual route is the **Working Copy** app: clone
this repo there, link the folder to Obsidian, and use Shortcuts automations to pull when Obsidian
opens and push when it closes.
