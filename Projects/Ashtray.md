---
title: Ashtray — Home
tags: [ashtray, moc, project]
aliases: [Ashtray, "Ashtray 00 — Home"]
status: active
next-action: Supabase Storage + email provider + DB roles; deploy to Render
created: 2026-10-27
updated: 2026-11-02
---

# Ashtray — Home

> [!abstract] What this is
> **Ashtray** lets people rate, review and collect cigarettes: Letterboxd meets Discogs, for tobacco. You log what you tried and rate it, browse a catalog with pack versions over the years, and keep a shelf of the packs and tins you own plus a wantlist. It's a web app (installable as a PWA), built with Django + HTMX.

This is the map of the project notes. Start with [[Ashtray 01 — Overview]], then follow the links in order.

## Where it's at

> [!success] 2026-11-02 · Usability features and catalog gaps merged into `main`
> `all-features` (edit/delete, sort and filter, error pages, data export, follow feed) and `catalog-gaps` merged and pushed. 212 tests pass. Run `migrate` (new `accounts.0002_follow`) and `loaddata catalog` locally.

> [!info] 2026-11-02 · Catalog checked against online sources (branch `catalog-gaps`)
> Compared with Wikidata, Wikipedia and the FDA: added 30 brands Wikidata doesn't tag as cigarette brands and 125 US brands from the FDA. Now **1,586 cigarettes from 636 brands**. Also fixed two FDA import bugs. See [[Ashtray 06 — Project History & Decisions]].

> [!info] 2026-11-02 · Six usability branches
> `cleanup`, `edit-entries` (edit/delete logs and packs), `list-filters` (sort/filter diary, shelf, reviews), `error-pages`, `export-data` (download your data) and `follow-feed` (follow members, feed). Each stands alone off `accounts`; `all-features` has them all merged. See [[Ashtray 06 — Project History & Decisions]].

> [!success] 2026-10-28 · SQL injection hardening (branch `accounts`)
> Audit found no raw SQL: everything goes through Django's parameterised ORM. Now tests try injection strings on log-in, sign-up, search and profiles, a test blocks raw SQL, NUL characters are refused, production connects over SSL, and `docs/database-roles.sql` gives the site a database role that can't change the schema. See [[Ashtray 06 — Project History & Decisions]].

> [!success] 2026-10-28 · Accounts (branch `accounts`)
> Sign up (date of birth, 18+), log in with username or email, password reset, public profiles at `/u/<username>/`, account settings and deletion. Diaries, shelves and wantlists are now **database tables**, and every page shows **everyone's** ratings and reviews. Logging, shelving, wanting and photo uploads need an account; guests get a "You need an account" sheet. See [[Ashtray 06 — Project History & Decisions]].

> [!success] 2026-10-27 · Specific cigarettes (branch `cigarette-variants`)
> You now rate **Camel Crush**, not just "Camel". Brands have their own pages listing their cigarettes, and 416 US variants with pack formats (King box, 100s soft pack…) came in from the FDA: **897 cigarettes from 481 brands** (after merging the FDA's duplicate spellings). Logging and shelving ask which pack it was. See [[Ashtray 06 — Project History & Decisions]].

> [!success] 2026-10-27 · Pack photos (branch `catalog-photos`)
> 47 brands show a credited Wikimedia Commons photo; anyone can upload their own (iPhone HEIC included), which takes its place. Search also gained a country filter and sort options (on `main`). Open upload issues for the accounts work are in `docs/accounts-handoff.md`.

> [!success] 2026-10-27 · Real catalog in the database
> Branch `database-cig-catalog`: every page reads a real catalog of **481 brands and 171 makers** imported from Wikidata + Wikipedia (`loaddata catalog`). The invented sample brands are gone. Your diary/shelf/wantlist are still kept in the browser session until accounts exist. See [[Ashtray 06 — Project History & Decisions]].

> [!done] 2026-10-27 · UI skeleton finished
> Every prototype screen as a Django + HTMX page; merged to `main` via PR #1.

## Notes

| # | Note | Read it when… |
|---|------|---------------|
| 01 | [[Ashtray 01 — Overview]] | You want the big picture and the rules the product follows |
| 02 | [[Ashtray 02 — Setup & Running Locally]] | You're setting up a machine or running the tests |
| 03 | [[Ashtray 03 — Architecture]] | You want to know how a request, a sheet or a form works |
| 04 | [[Ashtray 04 — Screens]] | You're working on a specific page |
| 05 | [[Ashtray 05 — Data Model]] | You're building the real database models |
| 06 | [[Ashtray 06 — Project History & Decisions]] | You want to know *why* things are the way they are |
| 07 | [[Ashtray 07 — Troubleshooting & Gotchas]] | Something's broken, or Windows is being Windows |
| 08 | [[Ashtray 08 — Known Limitations & Next Steps]] | You're planning what to build next |

## Quick facts

- **Code:** `C:\Users\kchit\OneDrive\Documents\Projects\Ashtray`
- **GitHub:** https://github.com/Kayyleb/Ashtray (`main`; open work on `cigarette-variants` and `accounts`, which is built on it)
- **Stack:** Django 5.2 · HTMX 2.0.4 · Supabase Postgres (production) / SQLite (local) · whitenoise · gunicorn · Render
- **Run locally:** `.venv\Scripts\activate`, `python manage.py migrate`, `python manage.py loaddata catalog` (first time), `python manage.py runserver`, then open http://127.0.0.1:8000
- **Tests:** `python manage.py test` (159 passing)
- **Prototype:** `prototype/ashtray-prototype.html` in the repo, the original click-through mockup

---
### Related
- **Hub:** [[Personal Code Projects]]
