---
title: Ashtray — Known Limitations & Next Steps
tags: [ashtray, roadmap]
---

# Known Limitations & Next Steps

Back to [[Ashtray]]

## Next up

- [x] **Accounts** and LogEntry / ShelfItem / WantlistItem tables (branch `accounts`, 2026-10-28)
- [x] Merge `cigarette-variants`, then `accounts` (PRs #4, #5)
- [x] **Review the 2026-11-02 branches** (`cleanup`, `edit-entries`, `list-filters`, `error-pages`, `export-data`, `follow-feed`), or merge `all-features` for all of them. Each includes the DB-settings fix `8493824` that `main` lacks; if none are kept, merge `accounts` again for it. Merged via `all-features` into `main` (2026-11-02)
- [x] **Review `catalog-gaps`** (catalog checked against online sources: +155 brands, +689 cigarettes, two FDA import bugs fixed). To use it locally, `loaddata catalog` on the current `db.sqlite3` is safe (its catalog matched the old fixture exactly on 2026-11-02; old rows keep their ids, the rest are added). Merged into `main` (2026-11-02)
- [ ] **Before launch** (see `docs/accounts-handoff.md` #2): run `docs/database-roles.sql` in Supabase and set `MIGRATE_DATABASE_URL` on Render, an SMTP provider for reset emails, login rate limiting (`django-axes`), decide on email verification, photo review if abused, a privacy page
- [ ] Open a PR to merge `database-cig-catalog` into `main`
- [ ] **Catalog cleanup in the admin**, then re-export the fixture:
  - Philip Morris International vs Philip Morris USA
  - Pall Mall's country came in as Brazil; R6 as "Weimar Republic" (China/England duplicates fixed in `ac37d39`)
  - Cigar brands from Wikidata (Arturo Fuente, Backwoods)
  - Company founding years stored as launch years (Cavanders 1775, Muratti 1821, Lambert & Butler 1834, Philip Morris 1847, Eckstein 1854, Donskoy Tabak 1857)
- [ ] Decide what "Recently catalogued" should show while every brand has the same import date (it shows Z→W right now)
- [ ] Credit Wikipedia (CC BY-SA) on an About / Sources page
- [x] Photos: import from Commons + user uploads (branch `catalog-photos`)
- [x] Merge `catalog-photos` into `main` (PR #3)
- [x] Specific cigarettes + pack formats (branch `cigarette-variants`)
- [ ] Open a PR to merge `cigarette-variants` into `main`
- [x] **Variant cleanup:** FDA duplicate spellings merged by `import_fda` itself (16), names tidied. Old "Lights" names next to their renamed versions (Marlboro Lights = Gold Pack) kept on purpose
- [ ] **Non-US variants:** no data source; add by hand in the admin or via "Suggest edit" later
- [x] Way to add US brands not in the catalog: `import_fda --missing` lists them, `--brand NAME` adds one
- [x] Decide which of them to add: 125 added on `catalog-gaps` (2026-11-02); the few left out are listed in the README's catalog section
- [x] Fix the BOM in two commit subjects on `cigarette-variants` (Kayleb ran `git filter-branch --msg-filter` and force-pushed)
- [ ] **Supabase Storage for uploads before deploy** (uploads only work locally right now). Written up in `docs/accounts-handoff.md` #1
- [ ] Review imported photos in the admin. A few aren't pack shots: Murad advertisement, Marigny poster, French warning-label photo, an NCI "death cigarettes" photo, "Non-Compliant Cigarettes"
- [x] Uploads need an account, credit the uploader, 10 per day (staff unlimited)
- [x] iPhone HEIC uploads (`47facd5`)
- [x] Accounts built here rather than handed off; `docs/accounts-handoff.md` now lists what's built and what's left

## Known gaps

- **No follow / feed, lists or Pro yet**; Home's "Trending" isn't back
- **Password reset can't send email in production** until an SMTP provider is set
- **No login rate limiting or email verification**
- **Reviews are capped at the newest 30** per cigarette (no paging yet)
- **Most brands are thin:** no versions or history yet, and only 185 of 636 have a launch year
- **Variants are US-only:** 155 brands have several cigarettes (1,105 in all, nearly all from the FDA); the rest have one each. FDA cigarettes have no launch years
- **No photos on FDA variants** yet; their pages show the brand's photo where there is one
- **Photos on only 47 of 636 brands**; the rest show the drawn pack until someone uploads one
- **No public/private shelf toggle**
- **No service worker**, so it's installable but doesn't work offline
- The Playwright smoke test isn't in the repo

## MVP roadmap

- [x] UI skeleton for every screen
- [x] Installable PWA (manifest + icons; service worker still to do)
- [x] Accounts with age verification
- [x] Catalog seeded from Wikidata and Wikipedia (481 brands)
- [x] Specific US cigarettes and pack formats from the FDA database
- [x] Cigarette pages with community ratings, tasting notes and versions
- [x] Logging, ratings and reviews (diary) saved to the database
- [ ] Pack shelf with versions and condition grades, and wantlist
- [ ] Follow and activity feed
- [ ] Deploy to Render

## Later

- [ ] "Suggest edit" with a moderation queue and contributor credits
- [ ] Barcode scanning to add packs (in-browser)
- [ ] Regional and historical variants (reformulations, country editions)
- [ ] Lists
- [ ] Pro subscription
- [ ] Year-in-review (brands tried, top-rated, shelf highlights, no consumption totals)
- [ ] Google Play (Trusted Web Activity), then iOS once there's real traction
