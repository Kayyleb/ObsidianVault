---
title: Ashtray — Project History & Decisions
tags: [ashtray, history, decisions]
---

# Project History & Decisions

Back to [[Ashtray]]

## Timeline

### Before any code: planning chat (claude.ai)
- Started as a cigarette-rating idea and weighed a collector-only version. **Decision:** pure collectors are too small a niche, so ratings stay in as the daily hook and collecting sits on top.
- Looked at the App Store and decided to go **web-first**. See [[Ashtray 01 — Overview]].
- Picked **Django + HTMX + Supabase on Render** to stay in Python.
- Built a single-file **HTML prototype** with the "Tobacconist" look and 10 invented brands.

### 2026-10-27: prototype into the repo
- `prototype/ashtray-prototype.html` saved verbatim.
- README rewritten as the product spec (commit `cedcc96`, the first commit on `skeleton-UI`; `main` is still at the original `Readme` commit `1b53265`).

### 2026-10-27: UI skeleton finished ✅
Branch **`skeleton-UI`**, 20 small commits, one feature or page each, all pushed.

**What exists now:** every prototype screen as a Django + HTMX page: the age gate, home, search, the cigarette page (Reviews / Versions / History), the Log it and Add to shelf sheets, the + menu with picker, and the Diary / Shelf / Wantlist tabs. It runs on the 10 sample brands; each visitor's diary/shelf/wantlist lives in their session. No accounts or database tables yet.

**Verified by:**
- 38 unit tests passing
- A Playwright run in real Chrome at phone size (390×844), light and dark, through every flow: age gate, tabs, log validation + save, shelf sheet, Escape/scrim close, focus return, Want toggle, + menu, Back button, search (no sideways scroll), profile tabs, picker, theme persistence, sheet-as-page submit, reset. No console errors.
- `collectstatic` with `DEBUG=False` works. `check --deploy` gives only the expected HSTS/SSL warnings.

**Commits, in order:**

| Commit | What |
|--------|------|
| `8976420` | Scaffold Django project |
| `c0477cb` | Base layout, design tokens and theme toggle |
| `eeec889` | Sample catalog, pack art and visitor state |
| `420212f` | Hashed static storage only in production ⚠️ also contains the age-gate middleware line |
| `06fdf8d` | Age gate page |
| `af93729` | Cigarette page |
| `24b8085` | Home page |
| `0f15497` | Search page |
| `faed7f2` | Profile layout and diary page |
| `905c1f4` | Bottom sheets and toast messages |
| `484cee8` | Log it sheet |
| `d03dd50` | Shelf page |
| `86016ad` | Add to shelf sheet |
| `e4c0fda` | Wantlist page and Want toggle |
| `5e1c7b1` | + button with log/shelf chooser and picker |
| `8a8e641` | Keep same-page actions and tab switches out of history |
| `bc49a5b` | Fix sideways page scroll from hidden chip inputs |
| `84d695a` | Hide the missing-rating error once a star is picked |
| `62e7e9a` | Web app manifest and icons |
| `ba36cfc` | README updated for the UI skeleton |

**Bugs the browser test caught (each fixed in its own commit):**
1. **Back stepped through every tab click and Want toggle** instead of leaving the page. It used `HX-Location` and `hx-push-url`, which pushed duplicate history entries. → Plain redirects with `hx-post` + `hx-target="body"`, and `hx-replace-url` for tabs and search.
2. **Picking an era in search scrolled the whole page sideways.** Hidden, absolutely positioned chip inputs were widening the page. → Gave their labels `position: relative`.
3. **The "choose a rating" error stayed visible** after picking a star. → A CSS `:has()` rule hides it.
4. (Also) `/favicon.ico` 404 → added the icon links in `base.html`.

**Loose end:** commit `420212f` accidentally includes the `AgeGateMiddleware` settings line, so it breaks if checked out on its own without `06fdf8d` after it. The branch as a whole is fine.

### 2026-10-27: Claude removed as co-author
Every `skeleton-UI` commit had a `Co-Authored-By: Claude` line. They were rewritten without it (same content and dates, new hashes) and force-pushed. Commits from here on are authored only by Kayleb. The temporary backup branch of the old history was deleted the same day.

### 2026-10-27: skeleton merged, database work starts
- `skeleton-UI` merged into `main` through **PR #1**.
- New branch **`database-cig-catalog`** for the catalog database. Plan: models → admin → Wikidata import → fill gaps from the Wikipedia list → fixture → pages read from the DB.
- **Decided:** SQLite while building; Supabase Postgres only at deploy, because Render wipes local files and user data needs a real database with backups. The import runs **once per database** (then `loaddata` from a fixture). It never runs on every deploy, and re-runs only add new brands and fill blank fields.
- `a4fd1c1` Catalog models: Manufacturer, Cigarette, Version.
- `a1c67b5` Catalog in the Django admin (`/admin/`): versions inline on each cigarette, a maker's cigarettes on its page, search by name/maker/Wikidata id.
- `a0c03ab` **Wikidata import** (`python manage.py import_wikidata`). A live run gives **158 brands, 18 makers**: 188 items are tagged "cigarette brand", and 30 have no English name, so they're skipped.
  - Maker = "manufacturer" (P176), else "owned by" (P127). Country = "country of origin" (P495), else "country" (P17). Years = "inception" (P571), "dissolved" (P576).
  - **Data problem found:** Marlboro's owner on Wikidata was a person ("Suraj Pawar", almost certainly vandalism), and Manchester and John Player Special also listed people. → The query now ignores makers and owners that are humans (Q5).
  - Coverage is thin: only ~37 brands have a maker, ~47 a country, ~36 a year. Some entries are cigars (Arturo Fuente, Backwoods). This needs the Wikipedia-list pass and admin cleanup.
- `7f31e94` **Wikipedia import** (`python manage.py import_wikipedia`) from "List of cigarette brands" (419 rows, using the rendered HTML table, not the wiki markup). Takes facts only (brand, maker, country, launch year); credit Wikipedia (CC BY-SA) on a sources page later.
  - Run after Wikidata: **481 brands, 171 makers**; 432 have a maker, 437 a country, 174 a year. Marlboro now gets Philip Morris International.
  - Makers are matched ignoring spaces and punctuation ("R.J." = "R. J."), which removed 5 duplicate makers.
  - Rules: when a cell lists several makers, the first is used; decades ("1940s") aren't stored as years; asides in brackets are dropped from names; if a brand appears twice in the list, only its first row is used.
  - Shared helpers moved to `catalog/importing.py`.
  - Cleanup for later in the admin: Philip Morris International vs Philip Morris USA, Pall Mall's origin came in as Brazil, cigar brands from Wikidata, "United States of America" (Wikidata) vs "United States" (Wikipedia).
- `07be57b` **Catalog fixture** `catalog/fixtures/catalog.json` (481 brands, 171 makers, ~250 KB). `loaddata catalog` fills an empty database with no internet. Tested by migrate + loaddata into a brand-new database. The local catalog tables were rebuilt first so IDs start at 1 (the admin log showed no hand edits to lose).

### 2026-10-27: dropping the mock data for the real catalog
**Decided:** remove the 10 invented brands entirely; no demo data mixed with real brands. Ratings, reviews, notes and versions show "nothing yet" until real users log. The visitor's diary, shelf and wantlist start empty. Home shows recently added brands; Trending and the friends feed are hidden until there's activity. The + picker gets a search box.
Plan: choices → search → cigarette page → home → diary/shelf/wantlist/picker → delete `sample_data.py`.
- `12193f1` Fixed choices moved to the app they belong to: `diary/choices.py` (rating words, taste and moment tags), `collection/choices.py` (condition grades). No behaviour change.
- `fc809ce` **Search reads the database.** It matches name, maker or country (taste search returns once there are real tasting notes). Era chips are the decades the catalog actually has (1870s–2010s, 21 chips). Results come 30 at a time with "Show more" (htmx swaps the button for the next 30 plus a new button; without JS it's a link to page 2). Ratings are now **this visitor's logs only**: no invented averages, no stars if unrated. Cigarette gained `maker` / `maker_and_country`; pack art reads `pack_colour` / `band_colour`.
  - Checked in Chrome at phone size against all 481 brands: Show more 30 → 60, "reynolds" gives 14, the 1920s chip gives 11, no sideways scroll, no console errors.
  - More cleanup found: R6's country is "Weimar Republic" (historical Wikidata country).
  - Between this commit and the cigarette-page commit, clicking a search result 404s (the cigarette page still reads the fake brands).
- From here on, commits go ahead without asking each time (tested first). See the commit-workflow memory.
- `56d846f` **All cigarette lookups use the database**: cigarette page, Log it, Add to shelf, Want, the + menu, diary, shelf, wantlist. The plan changed here: these share slugs, so switching them separately would have let you log a real brand and then crash the diary.
  - Cigarette page shows only real things: rating, 1–5 chart and taste tags from your own logs ("No ratings yet" otherwise), empty states on Reviews / Versions / History, invented "collectors have / want" counts removed.
  - Add to shelf asks about the version only if the brand has versions, and "Not sure" is allowed. Shelf items store the Version **id** (or None).
  - New visitors start empty. "Reset prototype data" → **"Clear my data"** (with a confirm). Logs of brands that left the catalog are skipped.
  - Tests: new `CatalogTestCase` (two brands in the test DB) and `set_session()` helper.
- `faf1d01` **Picker search box**: opens on your recent brands, typing searches (first 20 matches). Search inside the overlay sends `sheet=modal` so results open the next sheet in the overlay (`render_sheet` now reads it from GET too). The search logic moved to `Cigarette.objects.search()`, shared with the search page.
- `25daf8c` **Home from the real catalog**: Recently catalogued (newest first, "See all 481"), plus a new **Browse by era** row linking into search. Trending and the friends feed are removed until there's real activity.
  - ⚠️ Every brand was imported at once, so "Recently catalogued" currently shows the end of the alphabet (Ziganov, Zenfi, Yuxi…).
  - More cleanup found: eras start in the **1770s** because some brands carry their company's founding year (Cavanders 1775, Muratti 1821, Lambert & Butler 1834, Philip Morris 1847, Eckstein 1854, Donskoy Tabak 1857).
- `0eab4c0` Deleted `catalog/sample_data.py`. The message also mentions the README, but the README wasn't in it; see the next commit.
- `4dc1c7b` README updated for the real catalog (status, screens, loaddata, rebuilding, re-exporting, deploy step, Wikipedia credit, roadmap).
  - **Why it was split:** the commit script's `git add` failed silently because the deleted file no longer existed. The script now uses `git add -A` and stops if staging fails. A follow-up commit was used instead of rewriting pushed history.
- Verified in Chrome at phone size, light and dark: log, shelf and want on Marlboro; picker search keeps focus while typing and opens the sheet in the overlay; home era chips land on the right filter. No console errors or 4xx/5xx responses.

### 2026-10-27: search by country, sorting, and the photos question
- `database-cig-catalog` merged into `main` through **PR #2**. Accounts are on hold; work went back to search.
- `a21d803` **Country filter** on search: a dropdown listing every country with its count, combinable with text and era. "Show more" now uses Django's `{% querystring %}` so it keeps every filter.
- `c012301` **Sort** dropdown: A–Z (default), Country, Oldest, Newest. Brands with no country or year go last. Labels shortened ("Sort: Newest") because "Newest first" was cut off at phone width.
- `ac37d39` **One name per country**: "People's Republic of China" → China (9 brands), "England" → United Kingdom (1), plus "United States of America" → United States for future imports. Both imports translate them; the fixture was re-exported. Historical states (Soviet Union, East Germany, Czechoslovakia, Weimar Republic…) are kept on purpose for vintage packs.
- ⚠️ **These three commits went straight to `main`** (and were pushed). The local repo had been switched to `main` after PR #2, and Claude didn't check the branch before committing. They were tested (74 tests, Chrome checks) and nothing deploys yet, but they skipped the branch → PR flow. Lesson: **check the current branch before every commit.**
- **Photos researched (nothing built yet):** 56 of Wikidata's brands link a Wikimedia Commons photo (29 also have a logo). Licences: CC BY-SA 3.0 ×16, public domain ×15, CC BY-SA 4.0 ×12, CC0 ×8, others CC BY ×5. All are free, but most need **credit (author + licence)** shown with the photo. This conflicts with the product rule "photos are user-submitted, not brand artwork", so it's the user's call.

### 2026-10-27: pack photos (branch `catalog-photos`)
**Decided:** import the free Commons photos, and let users upload their own. An upload either adds a photo or replaces the imported one, the same either way. The README rule changed from "photos are user-submitted" to "real photos, credited; no logos or brand artwork". The three search commits stay on `main` (option 1); this work is on the new branch `catalog-photos`.
- `d37d922` **Photo model.** Each photo is imported (a URL plus author / licence / Commons page for the credit) or an upload (an image file). `Cigarette.photo` shows the **newest upload, else the newest imported photo, else the drawn pack**. Older photos are kept (undo in the admin). Ties are broken by id: a test caught two uploads in the same Windows clock tick. Pack art shows the photo everywhere except version rows. Credit line under the hero. Pillow **12.3.0** pinned (13.0.0 was only 11 days old).
- `19aac90` **`import_commons_photos`.** Wikidata P18 → Commons API. **47 photos** for catalog brands (6 more belong to brands not in the catalog). Logos skipped (files named "… logo.png": Merit, Philip Morris, Salem). Credits cleaned: hidden duplicate names ("Unknown artistUnknown artist") and "No machine-readable author" boilerplate removed. Tracking `?utm_source` stripped. Shown straight from Wikimedia (all 47 URLs checked: 200 OK).
- `ac740e1` **Uploads.** "Add a photo" / "Upload your own" on every cigarette page opens the same sheet. You must tick "I took this photo myself". Max 15 MB; turned upright, **shrunk to 1600px, re-saved as JPEG, which drops metadata such as GPS location**. Non-images are rejected. Tested in Chrome: an upload on Virginia Slims replaced its Commons photo; the test upload was then removed from the local data.
- `43484b8` Fixture now includes the 47 imported photos (`loaddata catalog` gives 699 objects). A test fails if an uploaded photo ever ends up in the fixture.
- `7362133` README photo principle updated.
- ⚠️ **Before deploy:** uploads are stored in `media/` and served only when `DEBUG` is on. Production needs Supabase Storage (Render wipes its disk on each deploy).
- `47facd5` **iPhone HEIC uploads work.** pillow-heif **1.8.1** registers a HEIC reader in `CatalogConfig.ready()`; uploads are still re-saved as JPEG. The file picker also offers .heic/.heif.
- `2322d09` **`docs/accounts-handoff.md`**: the two open upload issues (permanent storage; anyone can replace photos), written as paste-ready GitHub issues for whoever builds accounts, with files, suggested fix and "done when" checklists, plus where accounts plug in (session diary/shelf/wantlist, age gate). Linked from the README.
  - **Context:** accounts may be handed to someone else, so these were written down for them rather than fixed now.
- `catalog-photos` merged into `main` (PR #3).

### 2026-10-27: specific cigarettes, not just brands (branch `cigarette-variants`)
**The ask:** "it currently runs off brands, is there a way to go off specifics, like instead of broad camels, camel crushers, camel reds, etc."

**Research:** the FDA's [Searchable Tobacco Products Database](https://www.accessdata.fda.gov/scripts/searchtobacco/) has a "Download All Records" CSV (17,951 rows, 4,096 cigarettes) listing US products **pack by pack** ("Camel Crush 100's Box"). Public domain. No source was found for non-US variants.

**Decisions (agreed before building):**
1. People rate the **specific cigarette** (Camel Crush), not the brand. A brand page lists its cigarettes.
2. **Pack format** (King box, 100s soft pack) is an optional detail picked when logging/shelving, **not** a separate entry (otherwise Camel alone would have ~100 near-identical pages, and a box tastes the same as a soft pack).
3. Branch from `main` after merging `catalog-photos`.

**Commits:**
- `9321674` **Brand model split out.** New `Brand` holds maker, country, years, history, Wikidata id. `Cigarette` now belongs to a brand and has `formats` (a JSON list). Migration `0003_brand` gives every existing entry a brand with the **same name and slug**, so URLs and visitors' saved logs (which use slugs) keep working. The imports create brands plus one cigarette named after each; Commons photos go on that cigarette.
  - The fixture was rebuilt by loading the old fixture with the **old code** (a temporary git worktree), then migrating with the new code, in a scratch database. `loaddata` always uses the *current* models, so the old fixture can't be loaded directly.
- `bef73a0` **Brand pages** at `/b/<slug>/`. A cigarette page links to "All N Camel cigarettes" and, without a photo of its own, shows its brand's photo credited "Photo of Camel".
- `a40e3bc` **`import_fda`.** Splits each FDA name into cigarette + format: strips ®, fixes lost apostrophes ("100?s"), spelled-out sizes ("Seventy-Twos"), "25's", "(Also Referred To As …)", ALL CAPS, doubled words; a pack with no size is **King**. Matches the **longest** catalog brand name. `NOT_THE_SAME_BRAND` skips 9 catalog brands that share a name with a different US brand (Silver ≠ Silver Eagle, Players, Royal, Mustang, Main → Main Street, Cool → Cool Harbor, Classic, Bristol, West), checked against the companies in the export.
- `3a6723f` **Pack picker** in the Log and Add-to-shelf sheets (only when formats are known; "Not sure" default). Saved as `pack` in the session; shown in the diary and on the shelf.
- `502b344` **Search lists matching brands first** (only brands with 2+ cigarettes). Profile stat renamed "Cigarettes rated".
- `2bc6b18` **Fixture now has the FDA cigarettes:** 432 added to 46 US brands (Camel 61, Marlboro 38, Natural American Spirit 25…), 26 brands' own cigarettes got formats. **913 cigarettes, 481 brands.** README updated.
- `886a40b` Accounts handoff notes the `pack` field.

**Checked in Chrome:** search "camel" → Camel brand row + 61 cigarettes; brand page; Camel Crush page; logging it with "King box" → diary shows "King box", brand page shows the rating across its cigarettes. No console or network errors. 116 tests.

**Cleanup (same branch, asked for after the first pass):**
- `12c8ce5` **Spellings of one cigarette merged.** Two names are the same cigarette if they match ignoring "Light"/"Lights", the word "Pack", and either spaces ("Superslims" / "Super Slims") or word order ("Salem Full Flavor Green Label" / "Salem Green Label Full Flavor"). The merged one is named the way most FDA rows spell it (ties: the longer name, then the first seen); the cigarette named after its brand always keeps its name. Re-running the import merges duplicates already in a database: the oldest keeps its page and slug, photos and versions move across. Also tidied: typos (`TYPOS`: Utlra, Silver100s, S200s), "(USDF SLS)" duty-free codes, "(2009)", "Cigarettes", "Kent III", "Non-Filter", "Green Tip". New `--missing` and `--brand` options (see [[Ashtray 02 — Setup & Running Locally]]).
- `132252a` **Fixture rebuilt:** 16 duplicates merged, 7 renamed → **897 cigarettes** (Camel 60, Marlboro 35). Dev DB cleaned the same way (backup in the scratchpad).
- Left alone on purpose: **Marlboro Lights next to Marlboro Gold Pack** (and other pre-2010 "Lights" names). They're the same cigarette renamed after the US ban on "light", but both names were sold and people remember either.
- 122 tests.
- Two commit subjects (`886a40b`, `12c8ce5`) start with an invisible byte-order mark, from a PowerShell-written message file. Fixed with `git filter-branch -f --msg-filter "sed '1s/^ï»¿//'" main..cigarette-variants` and a force-push; they're now `fc5af98` and `a4322f4` (fixture commit `ad3a61a`).
- `c3a716d` README: Windows (PowerShell) run instructions.

### 2026-10-28: accounts (branch `accounts`, built on `cigarette-variants`)
**The ask:** "make a branch and make the account system" (Kayleb had considered handing it off).

**Commits:**
- `be66580` **Custom user model** `accounts.User` (birthdate, bio, location; username/email unique in any case; log in with either). Done now because switching later means rebuilding every database. The local DB was rebuilt from the fixture (it matched byte for byte) and the superuser copied across with its password.
- `1be43ee` **Sign up / log in / log out / password reset.** Date of birth at sign-up, turned away under `MINIMUM_AGE` (18). Members skip the age gate; sign-up and log-in are exempt from it; log-out keeps the age answer. Reset emails print to the console until `EMAIL_HOST`. Header shows "Log in" or the member's initial.
- `b41bff3` **LogEntry, ShelfItem, WantlistItem** replace `core/state.py`. `member_required(why)` guards log/shelf/want/+ menu: a sheet for guests ("You need an account" → Join / Log in, back to the same page), else redirect to log in (`HX-Redirect` for htmx posts). "Clear my data" removed. FDA merges move member data. Tests: `CatalogTestCase` logs a member in (`as_guest()`, `log()`), MD5 hasher in tests (76 s → 4 s).
- `33d12b4` **Everyone's ratings and reviews** on cigarette, brand and search pages; collectors have/want counts; "You've logged this once (★★★★)".
- `2997cdf` **Photo uploads tied to accounts:** login, `uploaded_by`, username credit, 10 per 24 h (staff unlimited). Closes handoff issue #2.
- `34fd29b` **Public profiles** `/u/<username>/` and **account settings** (email/location/bio, password change, delete with password).
- `8c5c009` README, `.env.example` (EMAIL_*), handoff doc rewritten (built / storage issue / before launch).

**Checked in Chrome** (copy of the DB): guest → age gate → Log it → "You need an account" sheet → sign up → back on Camel Crush → log 4★ with a review → "4.0, 1 rating", review with username → Want → diary stats → public profile → account location saved → log out → log in by email (any case) → wantlist. Under-18 sign-up refused. A second guest sees the rating and the review's profile link. No console or network errors. 159 tests.

### 2026-10-28: SQL injection hardening (branch `accounts`)
**The ask:** "structure the database and login to prevent sql injection".

**Audit first:** no raw SQL anywhere (`.raw`, `.extra`, `RawSQL`, `cursor`). Every query goes through the ORM, which sends values separately from the SQL. User input only reaches `order_by()` and filter names through fixed lists (search sorts, eras, countries, tabs), and the log-in backend picks its own field (`email__iexact` or `username__iexact`). So nothing was injectable; the work locks that in.

**Commit `a102e76`:**
- Tests in `core/tests.py` send classic injection strings (`' OR '1'='1`, `'; DROP TABLE accounts_user; --`…) to log-in (both fields), sign-up, search, pick, `/u/<name>/` and `/add/?c=`: no log-in succeeds, nothing matches everything, tables intact. `O'Brien's Best` is found by searching `o'brien`.
- A test fails if raw SQL ever appears in the project's code.
- `RejectNullBytesMiddleware`: URLs with NUL → 400. Postgres can't store NUL, so a search for `a%00` would have been a 500 in production.
- Production DB connection requires SSL (only when `DATABASE_URL` is set, so SQLite is unaffected).
- `docs/database-roles.sql`: the site runs as `ashtray_app` (rows only, no schema changes); migrations run as `postgres` via `MIGRATE_DATABASE_URL` in Render's pre-deploy; Supabase's anon/authenticated roles lose access to the tables (the Data API would otherwise let anyone with the public anon key read them). 166 tests.

### 2026-11-02: usability branches to review (while Kayleb was away)
**The ask:** "make branches … of features we can add for usability … clean up code … if things look good I will keep them or remove them".

Meanwhile `cigarette-variants` (PR #4) and `accounts` (PR #5) were merged into `main`.

**Fix on `accounts` first (`8493824`):** the SQL-injection commit required SSL for *any* `DATABASE_URL`, which crashed a `sqlite:///` URL; and an empty `DATABASE_URL=` (as `.env.example` has it) gave no database at all. Now only Postgres gets `sslmode=require` (overridable with `?sslmode=disable`), and empty means local SQLite. **Not on `main` yet**, but every branch below includes it.

**Six independent branches, each off `accounts`, pushed:**

| Branch | What | Tests |
|---|---|---|
| `cleanup` | Fixed inline styles → CSS classes; shared `_back.html` / `_pack_field.html`; one `is_local_url` check; dropped unused `Dated.era`. Before/after screenshots of 22 pages matched except a few px of spacing made consistent | 166 |
| `edit-entries` | Edit / delete diary logs (incl. the day, not in the future) and shelf packs; Edit link on "You've logged this". Others' entries 404 | 180 |
| `list-filters` | Diary sort (newest/oldest/highest/lowest) + star filter + Show more; shelf sort (added/A–Z/oldest/country) + any condition (`?sealed=1` → `?grade=Sealed`); reviews Newest/Highest/Lowest | 174 |
| `error-pages` | Styled 404 (with search), 500, 403, CSRF-expired and 400 pages | 170 |
| `export-data` | Account → Your data: everything as JSON, diary as CSV (formula-looking cells kept as text) | 171 |
| `follow-feed` | Follow/Following on profiles, follower counts, `/feed/` + "From people you follow" on home. Ratings and reviews only: shelves, wantlists and moments stay private. New `accounts.Follow` (migration 0002) | 177 |

**`all-features`:** all six merged with conflicts resolved (mostly `cleanup` vs. the others touching the same template lines). 208 tests; the edit, filter, feed and export flows re-checked in Chrome on a copy of the DB, no errors.

**Verified:** each branch's flows driven in Chrome (Playwright) against a copy of the DB; the real `db.sqlite3` wasn't touched or migrated.

### 2026-11-02: catalog checked against online sources (branch `catalog-gaps`)
**The ask:** "go through the database and compare it with real online data of cigarettes … make sure we're not missing anything".

**Compared against:** a fresh Wikidata query, Wikipedia's "List of cigarette brands" and its "Cigarette brands" category tree (256 pages), Wikipedia articles titled "(cigarette)", Wikidata items described as cigarette brands in ~25 languages, the FDA export (data as of 10/30/2026), and a checklist of ~250 well-known brands worldwide.

**Found:**
- Everything the original Wikidata query, the Wikipedia list and the FDA list for *catalog* brands was already in.
- Wikidata calls many cigarette brands just "brand" or "trademark" (Barclay, Kim, Laramie), so the import's query never saw them; some only have non-English names (Duett, Sopianae).
- The FDA lists ~125 US brands not in the catalog (Seneca, Kentucky's Best, Smokin Joes, Monarch, Carlton…).
- **Bug:** the FDA pack-format patterns were alternations without a group, so only the first and last alternatives were held to whole words. Kingston, Jacks and Kingsboro would have come in as "ton", "Jac" and "BORO". No existing catalog names were affected.
- **Bug:** `import_fda --save` doubled line endings on Windows, so `--file` couldn't read the saved copy back.

**Commits:**
- `0c9b6de` `import_wikidata --item Q…` imports hand-checked items (names fall back to other languages); FDA reads Grand River's hyphenated names, lost apostrophes, Benson and Hedges / L & M / Parlliament spellings; `--save` keeps line endings
- `2f5fea8` format patterns grouped; LIP (= FSC), 85s, slide boxes, "Soft Packs", more typos
- `fb77482` new FDA makers named for the business, not the owner ("Joseph Anderson d/b/a Smokin Joes" → Smokin Joes)
- `fb782d8` fixture: +30 Wikidata brands (country/maker/years from their Wikipedia articles; Bohem and Dji Sam Soe 234 were already in and just got linked; Greca dropped, its Wikidata item is a military insignia), +125 FDA brands with 659 cigarettes. **1,586 cigarettes, 636 brands, 217 makers** (was 897 / 481 / 171)

**Left out on purpose:** FDA lines that clash with a catalog brand (PM USA Players, RJR Mustang, Classic, Royal, Bristol, West), Nat Sherman's sub-lines (FDA lists them without the brand), Mild Seven (Mevius's old name), and one-offs ("New", "ICE", "DIS COUNT", RAW). Not in any open source: Carlton (international), Glamour, Kiss, Peter Jackson, Holiday, Horizon, Troika, Yava, Maltepe, Samsun, so they're for members to add.

**Verified:** 170 tests; both imports re-run on the result change nothing; new brand, cigarette and search pages render; merges cleanly with `all-features`. Built on a scratch copy; the real `db.sqlite3` wasn't touched.

### 2026-11-02: usability features and catalog gaps merged
- `all-features` (`a0732b8`), then `catalog-gaps` (`dea2b86`) merged into `main` locally with `--no-ff` and pushed; no conflicts. `main` already had `accounts` (with `8493824`) and `cleanup` (PR #6).
- **Verified:** 212 tests, no missing migrations. On a copy of `db.sqlite3`: `migrate` applies `accounts.0002_follow`, `loaddata catalog` gives 217 makers, 636 brands, 1,586 cigarettes, 47 photos.

## Decisions & why

| Decision | Why | Alternative rejected |
|----------|-----|----------------------|
| **Web app / PWA first** | App Store's tobacco rule makes iOS a long shot; the web has no gatekeeper | Native iOS app |
| **Ratings + catalog + shelf hybrid** | Collectors alone are too niche; ratings bring people back daily | Collector-only app |
| **No consumption counts or streaks** | Rate the cigarette, not the amount; don't gamify smoking | Untappd-style badges |
| **Pro subscription** | Ad networks won't serve tobacco content | Ads, brand sponsorship |
| **Django + HTMX** | All Python, server-rendered, shareable URLs | React SPA |
| **Session state + sample data first** | Build and test every screen before designing the tables | Models first |
| **Sheets are real URLs** | Shareable, work without JS, one template for both modal and page | JS-only modals |
| **Forms work without JS (CSS `:has()`)** | Fewer moving parts, accessible, works if HTMX fails | JS star widgets |
| **Same-page POSTs return plain redirects** | Keeps Back working sensibly (no extra history entries) | `HX-Location` / `hx-push-url` |
| **Age gate as its own page + middleware** | Nothing loads underneath until you confirm | Overlay on top of the app |
| **Theme in a cookie** | Server renders the right theme, no flash | `localStorage` only |
| **Imported photos shown from Commons, not copied** | No storage needed; the credit links back to the file page | Downloading to our storage |
| **Uploads always beat imported photos; newest upload wins; old photos kept** | One rule covers both "add" and "replace"; bad uploads can be undone | Replacing/deleting the old photo |
| **Uploads shrunk and re-saved as JPEG** | Removes GPS and other metadata; small files | Storing originals |
| **Vendored htmx** (`static/vendor/`) | No CDN dependency, pinned version | CDN script tag |
| **Small commits, one per page/feature** | Easy to review and roll back | One big commit |
| **Custom user model before launch** | Django can't switch user models on an existing database | Profile model beside `auth.User` |
| **Minimum age 18, one setting** | Lowest legal age among likely visitors; the US's 21 relies on honesty | Per-country ages |
| **Browsing open, actions need an account** | Ratings mean more when they're tied to members; guests still see everything | Keeping guest diaries in the session |
| **Public profiles show ratings, reviews and taste tags only** | Like Letterboxd, but moments ("with coffee"), shelf and wantlist stay private | Everything public / profiles private |
| **Uploads live straight away, 10 a day** | Simple; earlier photos are kept so the admin can roll one back | A review queue (later, if abused) |
| **Deleting an account deletes everything, photos included** | Simplest honest promise | Keeping photos as catalog content |
| **ORM only, no raw SQL (enforced by a test)** | Parameters make injection impossible as long as nothing bypasses them | Raw SQL with careful escaping |
| **Site's DB role can't change the schema; migrations use the owner** | Limits the damage of any bug or leaked app password | One `postgres` connection for everything |
| **Feed shows ratings and reviews only** | Shelves, wantlists and moments were already private on profiles | Shelf additions in the feed, as the README first said |
| **Feature branches independent, plus a combined `all-features`** | Keep or drop each one; or take everything with conflicts already resolved | Stacking branches on each other |
| **Rate the specific cigarette; brands group them** | Camel Crush and Camel Blue taste different | Rating brands, variant as a log detail |
| **Pack format is a detail, not an entry** | Same tobacco in a box or soft pack; avoids ~100 Camel pages | One entry per FDA SKU |
| **Existing entries kept their slugs as both brand and cigarette** | Old URLs and session logs keep working | New slugs |
| **Merge FDA spellings automatically, not by hand in the admin** | The same rules fix the dev DB, the fixture and (later) Supabase, and future FDA exports | Admin cleanup |
| **New US brands only when named (`--brand`)** | A name's brand part can't be told from the rest automatically ("Kentucky's Best Silver") | Guessing from the first word |
| **Hand-checked `NOT_THE_SAME_BRAND` list** | Name-prefix matching wrongly joined US brands to foreign ones; a country rule would have dropped real imports (Dunhill, Export A) | Only matching US brands |
