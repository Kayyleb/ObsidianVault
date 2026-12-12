---
title: Ashtray — Troubleshooting & Gotchas
tags: [ashtray, troubleshooting]
---

# Troubleshooting & Gotchas

Back to [[Ashtray]]

## Windows / tooling

| Problem | Cause | Fix |
|---------|-------|-----|
| `python` not found | Not on PATH on this PC | Use `py`, or `.venv\Scripts\python.exe` |
| First `.env` variable ignored or garbled | PowerShell `Set-Content -Encoding utf8` writes a **BOM** | Save from VS Code, or `[IO.File]::WriteAllText(path, text, (New-Object Text.UTF8Encoding $false))` |
| `git commit -m "…"` message mangled | PowerShell 5.1 mangles double quotes passed to native commands | Write the message to a file and use `git commit -F msg.txt` |
| Playwright install fails with path errors | Windows long-path limit (the temp path is long) | Map a short drive: `subst Q: <long path>`, install there, then `subst Q: /d` |

## Django / app

| Problem | Cause | Fix |
|---------|-------|-----|
| Tests fail with `ValueError: Missing staticfiles manifest entry` | whitenoise's `CompressedManifestStaticFilesStorage` needs `collectstatic` first | Settings use plain `StaticFilesStorage` when `DEBUG` or running tests (`TESTING = "test" in sys.argv`) |
| Every page redirects to `/age/` | Age gate session flag not set | Confirm on `/age/`. In tests, extend `core.testing.AdultTestCase` |
| Production refuses to start | `SECRET_KEY` missing while `DEBUG=False` | Set it in the environment |
| Accented names in the fixture are garbled (`Ã`, `Ä`, `�`) | `dumpdata` on Windows wrote the file in the system code page | Set `PYTHONUTF8=1` before `dumpdata`. A test (`CatalogFixtureTests`) catches this |
| `loaddata` fails after a model change ("Cigarette has no field named 'manufacturer'") | `loaddata` always uses the **current** models, not the ones the fixture was made with | Load the old fixture with the old code (`git worktree add --detach <dir> HEAD`, copy `.env` in, `migrate` + `loaddata` there against a scratch `DATABASE_URL`), then `migrate` with the new code and `dumpdata` |
| Odd invisible character at the start of a file or commit message | PowerShell's `Out-File` / `Set-Content -Encoding utf8` write a byte-order mark (BOM) | Write files with Python or the editor instead; `git show … > file` from Git Bash is fine. Editing a file that already has a BOM keeps it, so delete the file and write it fresh |
| `manage.py test` / shell prints `Invalid HTTP_HOST header: 'testserver'` outside tests | The test client's default host isn't in `ALLOWED_HOSTS` when run against the dev settings | `Client(HTTP_HOST="localhost")` |
| `InconsistentMigrationHistory` / `auth_user` errors after pulling `accounts` | The project switched to a custom user model; old databases have `auth.User` | Back up and delete `db.sqlite3`, then `migrate`, `loaddata catalog`, `createsuperuser` |
| A test meant for a guest lands on `/age/` | `client.logout()` empties the session, age answer included | Use `CatalogTestCase.as_guest()` |
| `git stash -u` then `pop` and a new folder vanished | Git doesn't track empty folders, so a stashed empty dir isn't restored | Create folders right before writing files into them |
| `loaddata catalog` overwrote rows | Fixtures write by ID, so rows with the same ID are **replaced** | Only load into empty catalog tables. Once the site is live, the live database is the real catalog: edit there, don't reload |
| Uploaded photo shows as a broken image | `media/` is only served when `DEBUG=True` | Locally, check `DEBUG`; in production, Supabase Storage is still to do |
| Two photos uploaded at once and the "wrong" one shows | Same `created_at` on Windows' coarse clock | Already handled: ties are broken by id |
| Wrote a commit to `main` by accident | The repo had been switched to `main` in the IDE | Run `git branch --show-current` before committing |
| `check --deploy` warns about HSTS / SSL redirect | Expected: Render terminates HTTPS | Leave it, or set them once a domain is live |

## HTMX behaviour

| Symptom | What to check |
|---------|---------------|
| Back button steps through tab clicks | Tabs/search must use `hx-replace-url`, not `hx-push-url` |
| A modal form's errors replace the whole page | The form needs `<input type="hidden" name="sheet" value="modal">`, so `render_sheet` sets `HX-Retarget: #layer` |
| A same-page action lands on the wrong page afterwards | `return_url` order: POSTed `next`, then `HX-Current-URL`, then the default |
| Page scrolls sideways | Something absolutely positioned (e.g. a hidden input) needs a `position: relative` parent |

## Git

- **`skeleton-UI` was force-pushed on 2026-10-27** (Claude co-author lines removed). If another clone still has the old hashes: `git fetch` then `git reset --hard origin/skeleton-UI` (only if that clone has no work of its own).
- Commit `420212f` doesn't run on its own (see [[Ashtray 06 — Project History & Decisions]]).
