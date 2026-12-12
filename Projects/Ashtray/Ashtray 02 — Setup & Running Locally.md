---
title: Ashtray — Setup & Running Locally
tags: [ashtray, setup]
---

# Setup & Running Locally

Back to [[Ashtray]]

## First time on a machine

```powershell
git clone https://github.com/Kayyleb/Ashtray.git
cd Ashtray
py -m venv .venv            # `python` isn't on PATH on this PC; use `py`
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env      # then edit it, see below
python manage.py migrate    # creates the session table (SQLite)
```

## `.env`

For local work you only need:

```
SECRET_KEY=any-long-random-string
DEBUG=True
```

> [!warning] Save `.env` without a BOM
> PowerShell's `Set-Content -Encoding utf8` adds a byte-order mark, which breaks the first variable. Write it from VS Code, or with `[IO.File]::WriteAllText(path, text, (New-Object Text.UTF8Encoding $false))`. See [[Ashtray 07 — Troubleshooting & Gotchas]].

The rest of `.env.example` is for deployment:

| Variable | What it's for |
|----------|---------------|
| `DATABASE_URL` | Supabase Postgres connection string. Empty means SQLite (`db.sqlite3`) |
| `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS` | Comma-separated hostnames / origins for production |
| `SUPABASE_URL`, `SUPABASE_STORAGE_KEY`, `STORAGE_BUCKET` | Pack-photo storage (not used yet) |

`SECRET_KEY` is required whenever `DEBUG` is off.

## Running it

```powershell
.venv\Scripts\activate
python manage.py runserver
```

Open http://127.0.0.1:8000. You'll hit the age gate first, then **Log in** (top right) or join. Password reset emails print in the terminal running the server until `EMAIL_HOST` is set in `.env`.

> [!warning] After pulling the `accounts` branch: rebuild the local database once
> It switches to a custom user model (`accounts.User`), which an existing database can't migrate to. Back up `db.sqlite3`, delete it, then `migrate` and `loaddata catalog` again, and `createsuperuser`. (Done for Kayleb's machine on 2026-10-28, with the superuser copied across; backup in the Claude scratchpad.)

## Admin

```powershell
python manage.py createsuperuser   # once per database
```

Then open http://127.0.0.1:8000/admin/. You'll pass the age gate first, then log in. The catalog (makers, cigarettes, versions) is edited here.

## Loading the catalog (normal way)

```powershell
python manage.py loaddata catalog     # 636 brands, 1,586 cigarettes from catalog/fixtures/catalog.json (branch catalog-gaps; 481 / 897 before it)
```

Use this on a new machine and on Supabase at deploy, **into empty catalog tables only** (see [[Ashtray 07 — Troubleshooting & Gotchas]]).

After cleaning up in the admin, re-export the fixture and commit it:

```powershell
$env:PYTHONUTF8=1; python manage.py dumpdata catalog.Manufacturer catalog.Brand catalog.Cigarette catalog.Version catalog.Photo --indent 1 -o catalog/fixtures/catalog.json
```

## Importing the catalog (rebuilding from the sources)

```powershell
python manage.py import_wikidata                    # live query, ~158 brands
python manage.py import_wikidata --save wd.json     # also keep the raw response
python manage.py import_wikidata --file wd.json     # import from a saved response, offline
```

Then fill the gaps from Wikipedia (run it **after** Wikidata):

```powershell
python manage.py import_wikipedia                   # ~481 brands in total afterwards
```

Then add specific cigarettes for US brands from the FDA (run it **last**):

```powershell
python manage.py import_fda                         # downloads the FDA export
python manage.py import_fda --file export.csv       # or a CSV saved from the site in a browser
```

If fda.gov blocks the download, use "Download All Records" on https://www.accessdata.fda.gov/scripts/searchtobacco/ and pass `--file`. The file is Latin-1. It's safe to re-run: matches by brand + name, only adds new formats, and merges duplicate spellings of one cigarette (Camel Light / Camel Lights) already in the database, moving their photos and versions across.

US brands that aren't in the catalog are skipped (there's no telling where a name like "Kentucky's Best Silver" ends). To add some:

```powershell
python manage.py import_fda --missing                                  # brands not in the catalog, most cigarettes first
python manage.py import_fda --brand "Kentucky's Best" --brand Monarch  # add these, with their cigarettes
```

A new brand is a US brand made by the company the FDA lists, matched to a maker already in the catalog where possible (Monarch → "R. J. Reynolds Tobacco Company" through Camel). Then re-export the fixture.

Both are safe to re-run. The Wikidata import matches on Wikidata id (or on name for hand-added entries), creates new brands, and only fills **blank** fields, so admin edits are kept. Don't add it to Render's deploy steps.

## Photos

```powershell
python manage.py import_commons_photos            # ~47 photos from Wikimedia Commons (after import_wikidata)
```

Uploads from the site go to `media/packs/` (gitignored) and are served only while `DEBUG=True`. The fixture already includes the imported photos. Re-export it from a database **without uploads** (a test checks), and include `catalog.Photo` in the `dumpdata` command.

## Tests

```powershell
python manage.py test
```

38 tests as of the skeleton UI. Shared helper: `core.testing.AdultTestCase` (a test case whose session has already passed the age gate).

A Playwright browser smoke test was used during the skeleton build. It isn't in the repo yet; it lived in the Claude scratchpad as `smoke.py`.

## Checking a production build

```powershell
$env:DEBUG="False"; python manage.py collectstatic --noinput
python manage.py check --deploy
```

`check --deploy` only warns about HSTS and SSL redirect. That's expected, because Render handles HTTPS.
