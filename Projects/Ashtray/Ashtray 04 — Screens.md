---
title: Ashtray — Screens
tags: [ashtray, ui]
---

# Screens

Back to [[Ashtray]]

Bottom bar: **Home · Search · + · Diary · Shelf**

| Screen | URL | View | Notes |
|--------|-----|------|-------|
| Age gate | `/age/` | `core.views.age_gate` | 18+ confirmation for guests. Members skip it; sign up, log in and password reset work before it |
| Sign up | `/signup/?next=` | `accounts.views.signup` | Username, email, date of birth (turned away under `MINIMUM_AGE` = 18), password. Logs in and returns to `next` |
| Log in / out | `/login/`, `/logout/` (POST) | `accounts.views.LoginView`, `logout` | Username **or** email, any case. Logging out keeps the age answer |
| Password reset | `/password/reset/`, `…/sent/`, `…/<uidb64>/<token>/` | Django's auth views | Email with a link (console locally); sets the password and logs in |
| Public profile | `/u/<username>/` | `accounts.views.profile` | Ratings, reviews and taste tags (newest 30). Not moments, shelf or wantlist |
| Account | `/account/`, `/account/password/`, `/account/delete/` | `accounts.views` | Email, location, bio; change password; delete account (asks for the password; deletes logs, shelf, wantlist, photos) |
| "You need an account" (sheet) | any member-only sheet, as a guest | `accounts.decorators.member_required` | Join / Log in buttons that come back to the page underneath. Non-sheet requests go to `/login/?next=` |
| Home | `/` | `catalog.views.home` | **Database.** Recently catalogued (newest 8, "See all N") and Browse by era chips. Trending and the feed return with accounts |
| Search | `/search/?q=&country=&sort=&era=&page=` | `catalog.views.search` | **Database.** Lists cigarettes; brands with 2+ cigarettes matching the query are shown first. Search by name, brand, maker or country; country dropdown (with counts); sort A–Z / Country / Oldest / Newest; era chips from the catalog's decades; 30 per page with "Show more" |
| Brand page | `/b/<slug>/` | `catalog.views.brand` | **Database.** Maker/country/years, its cigarettes (formats, everyone's rating of each), everyone's rating across them, history |
| Cigarette page | `/c/<slug>/?tab=reviews\|versions\|history` | `catalog.views.cigarette` | **Database.** A specific cigarette. Maker/country, years, pack formats, "All N Camel cigarettes" link, everyone's rating + 1–5 chart, the most-used taste tags, "N collectors have it · N want it", what you last rated it, Reviews tab with everyone's reviews (newest 30, usernames link to profiles), Versions, History (the brand's), actions. No photo of its own → the brand's, credited "Photo of Camel" |
| Add a photo (sheet) | `/c/<slug>/photo/` | `catalog.views.upload_photo` | Members only. Upload your own pack photo (replaces any shown photo, credited to your username); "I took this myself" required; resized, metadata dropped; 10 per 24 hours (staff unlimited) |
| Log it (sheet) | `/log/<slug>/` | `diary.views.log_cigarette` | Stars (required), taste + moment tags, pack (if formats known; optional), review, first-try toggle |
| Add to shelf (sheet) | `/shelf/add/<slug>/` | `collection.views.add_to_shelf` | Version (only if the cigarette has versions; "Not sure" allowed), pack (if formats known), condition grade (Sealed / Mint / Good / Worn), provenance |
| + menu (sheet) | `/add/?c=<slug>` | `core.views.add_menu` | "Log a cigarette" or "Add a pack". On a cigarette page it skips straight to that cigarette |
| Picker (sheet) | `/add/pick/?for=log\|shelf&q=` | `core.views.pick` | Your recent brands, or search (first 20 matches) |
| Profile: Diary | `/diary/` | `diary.views.diary` | Members only. Username, links to your public profile and account, stats + your logs |
| Profile: Shelf | `/shelf/?sealed=1` | `collection.views.shelf` | Your packs with grades; "sealed only" filter |
| Profile: Wantlist | `/wantlist/` | `collection.views.wantlist` | What you're hunting for, with Remove |
| Clear my data | `POST /reset/` | `core.views.reset` | Empties your diary, shelf and wantlist (asks to confirm) |

## Cigarette page actions

- **Log it** opens the Log it sheet (`hx-get` into `#layer`)
- **Add to shelf** opens the Add to shelf sheet
- **Want** is a form that toggles the wantlist and re-renders the page in place

## Changes from the prototype

- **Every screen has its own URL.** Search terms, cigarette tabs and the shelf filter live in the address bar, so pages can be linked and found by search engines.
- **Sheets are real pages too.** Tapped, they slide up as before. Opened directly or with JS off, they show as a normal page.
- **Most things work without JavaScript** (CSS-styled radio buttons and checkboxes).
- **The age gate is its own page**, not an overlay with the app loaded underneath.
- **Installable** to a home screen (manifest + icons).
- **Theme choice is remembered** in a cookie and rendered by the server.
