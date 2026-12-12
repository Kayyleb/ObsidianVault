---
title: Ashtray — Architecture
tags: [ashtray, architecture]
---

# Architecture

Back to [[Ashtray]]

## The big picture

```mermaid
flowchart LR
  B[Browser / phone] -->|every request| AG[AgeGateMiddleware<br/>redirect to /age/ until confirmed]
  AG --> V[Django views<br/>core · catalog · diary · collection]
  V --> T[Templates<br/>base.html + app templates]
  V <-->|logs, shelf, wantlist| S[(Session<br/>VisitorState)]
  V -->|brands, makers, versions| D[(Database<br/>catalog tables)]
  T -->|HTML| B
  B -.->|HTMX swaps| V
```

- **Server-rendered HTML.** No JS framework. HTMX makes it feel like an app.
- **Catalog in the database** (SQLite locally, Supabase at deploy). Each visitor's diary/shelf/wantlist is still in their session (`core/state.py`) until accounts exist. See [[Ashtray 05 — Data Model]].

## Django apps

| App | What's in it |
|-----|--------------|
| `ashtray/` | Settings, root URLs, WSGI/ASGI |
| `core/` | Age gate + middleware, + menu and picker, reset, profile layout, sheet and HTMX helpers (`htmx.py`), `VisitorState` (`state.py`), `{% pack %}` tag + `stars`/`isodate` filters, theme context processor |
| `catalog/` | Models + admin, home, search, cigarette pages, `wikidata.py` / `wikipedia.py` / `importing.py` imports, `fixtures/catalog.json` |
| `diary/` | Diary tab, Log it sheet, `LogForm` |
| `collection/` | Shelf, wantlist, Add to shelf sheet, Want toggle, `ShelfItemForm` |
| `templates/base.html` | Page shell: header + theme toggle, `main#view`, tab bar, `#layer` (sheet overlay), toasts |
| `static/` | `css/app.css` (whole theme), `js/app.js` (small), `vendor/htmx.min.js`, `manifest.json`, `icons/` |

## How the UI works

### Navigation
- `<body hx-boost="true">` turns every link and form into an AJAX swap of the page, so clicks feel instant.
- **Cigarette tabs and search** use `hx-get` + `hx-select` + **`hx-replace-url`**. The URL updates (so it can be shared), but no history entry is added, so Back leaves the page instead of stepping through tabs.

### Sheets (bottom-sheet overlays)
- A sheet is a **real URL** (`/log/<slug>/`, `/shelf/add/<slug>/`, `/add/`…).
- Opened from a button: `hx-get="…" hx-target="#layer"` loads it into the overlay.
- Visited directly, or with JS off: the same template renders as a full page.
- `core/htmx.py → render_sheet()` decides which. It's a modal if the request is HTMX and targets `layer`, or sends `sheet=modal` (POSTed sheet forms, and the picker's own search box via GET). Templates use `{% extends sheet_layout %}`, which is `core/sheet_modal.html` or `core/sheet_page.html`.
- Closing: the scrim, the ✕ (`data-close`) or Escape. `app.js` puts focus back on the button that opened it.

### Same-page actions (Want, Remove, Reset, saving a sheet)
- `hx-post` + `hx-target="body"`. The server returns a **plain redirect**, the XHR follows it, and the new page swaps in **without a history push**.
- Where to go back to (`core.htmx.return_url`): the POSTed `next`, then the `HX-Current-URL` header, then a default.
- **Validation error in a modal sheet:** the server sets `HX-Retarget: #layer` + `HX-Reswap: innerHTML`, so the sheet re-renders with errors instead of replacing the page.

### Forms without JavaScript
Star ratings, condition grades and filter chips are **plain radio/checkbox inputs** styled with CSS `:has()`. The "choose a rating" error hides itself once a star is checked (`form:has(.star-row input:checked) .rating-error`).

### Theme
The toggle saves a `theme` cookie. The `core.context_processors.theme` processor puts `data-theme` on `<html>`, so the server renders the right theme with no flash.

### Messages
Django messages render as CSS-animated toasts at the bottom of `base.html`.

### Back button
`[data-back]` buttons call `history.back()` when the previous page was in the app (`history.state?.htmx`), and otherwise follow their link.

## Age gate
`core.middleware.AgeGateMiddleware` is the last middleware. If `session["age_confirmed"]` isn't set, it redirects to `/age/?next=<where you were going>`. `/age/` and `/static/` are exempt.

## Settings worth knowing
- `DEBUG`, `SECRET_KEY`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS` and `DATABASE_URL` come from `.env` (python-dotenv + dj-database-url).
- Static storage: plain `StaticFilesStorage` when `DEBUG` or running tests, whitenoise `CompressedManifestStaticFilesStorage` in production. See [[Ashtray 07 — Troubleshooting & Gotchas]].
- Secure cookies + proxy SSL header when `DEBUG` is off.
