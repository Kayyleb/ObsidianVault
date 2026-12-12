---
title: Ashtray — Data Model
tags: [ashtray, database]
---

# Data Model

Back to [[Ashtray]]

> [!info] Status: catalog and member data are real (branch `accounts`)
> **Built:** `Manufacturer`, `Brand`, `Cigarette`, `Version`, `Photo` in `catalog/models.py`, filled with 481 real brands and 897 cigarettes (see [[Ashtray 02 — Setup & Running Locally]]). Every page reads them.
> **Also built (2026-10-28):** `accounts.User`, `diary.LogEntry`, `collection.ShelfItem`, `collection.WantlistItem`, and `Photo.uploaded_by`.
> **Still planned:** List, Follow, EditSuggestion, TastingTag (tags are a fixed list in `diary/choices.py`).

## Catalog models as built

- **Manufacturer:** name, slug, country, founded, parent (self), `wikidata_id`
- **Brand:** manufacturer (optional), name, slug, country, year_introduced, year_discontinued, history, pack art, `wikidata_id`. `Brand.photo` = the photo of its cigarette named after it, else of any of its cigarettes (prefetch `cigarettes__photos`). Page at `/b/<slug>/`
- **Cigarette** (the thing people rate, e.g. Camel Crush): brand, name (full name, brand included), slug, `formats` (JSON list like `["King box", "100s soft pack"]`), strength, blend, pack_size, year_introduced, year_discontinued, pack art. Unique per (brand, name). `Cigarette.objects.search(q)` matches name, brand, maker or country. `maker`, `country` and `maker_and_country` come from the brand; `years` and `era` are worked out. Every brand has at least one cigarette; ones with no known variants have just the one named after the brand
- **Version:** cigarette, name, year_start, year_end, region, rarity (Common / Uncommon / Scarce / Rare), description
- **Photo:** cigarette, source (`commons` / `upload`), image (uploads, in `media/packs/`), url (imported, shown from Commons), author, licence, source_url, created_at. `Cigarette.photo` = newest upload, else newest imported, else None (prefetch `photos` on lists)

`wikidata_id` (now on Brand) is unique but nullable, so the import matches on them and hand-added entries don't clash. `regions` and TastingTag are left for later (tags belong with logs).

## Planned entities

| Entity | Key fields |
|--------|-----------|
| **User** | id, username, bio, location, birthdate (age verification), is_pro |
| **Manufacturer** | id, name, country, founded, parent_id, wikidata_id |
| **Brand** | id, manufacturer_id, name, country, year_introduced, year_discontinued, history, wikidata_id |
| **Cigarette** | id, brand_id, name, formats[], strength, blend, pack_size, year_introduced, year_discontinued |
| **Version** | id, cigarette_id, name, year_start, year_end, region, rarity, description |
| **TastingTag** | id, name |
| **LogEntry** | id, user_id, cigarette_id, rating (1–5), tasting_tags[], moment_tags[], review, first_time, logged_at |
| **ShelfItem** | id, user_id, version_id, condition (sealed/mint/good/worn), provenance, photos[], notes, is_public, added_at |
| **WantlistItem** | id, user_id, cigarette_id, version_id (optional), added_at |
| **List** | id, user_id, title, description, cigarette_ids[] |
| **Follow** | follower_id, following_id |
| **EditSuggestion** | id, user_id, target_type, target_id, changes (JSON), status (pending/approved/rejected), reviewed_by, created_at |

A cigarette's average rating, tasting-note counts and have/want counts are **derived** from LogEntry, ShelfItem and WantlistItem, not stored.

## `catalog/sample_data.py`: deleted

The 10 invented brands were removed on 2026-10-27 (`0eab4c0`). The fixed form choices moved to `diary/choices.py` (rating words, taste and moment tags) and `collection/choices.py` (condition grades).

## Member data (replaced the session-backed `core/state.py` on 2026-10-28)

| Model | Fields | Notes |
|------|--------|-------|
| `accounts.User` (`AUTH_USER_MODEL`) | username, email, birthdate, bio, location (+ Django's) | Username and email unique **in any case** (`Lower()` constraints). `age()`, `stats()` (rated / reviews / shelf / want), `get_absolute_url()` → `/u/<username>/`. Superusers have no birthdate |
| `diary.LogEntry` | user, cigarette, rating 1–5, tags[], moments[], review (≤500), first, pack, logged_on, created_at | Newest first. Cigarette FK is **PROTECT** |
| `collection.ShelfItem` | user, cigarette, version (nullable, SET_NULL), grade, source, pack, added_at | `details` = "Green band, King box". Cigarette FK is **PROTECT** |
| `collection.WantlistItem` | user, cigarette, added_at | Unique per (user, cigarette) |
| `catalog.Photo.uploaded_by` | user (null for imports) | CASCADE: deleting an account deletes its photos |

Ratings: `diary.models.rated(cigarettes, logs)` and `rated_brand(brand, logs)` average a LogEntry queryset; pages pass **all** logs (community), and `logs_of(user)` gives a member's own (none for guests). `import_fda` merges move logs, shelf items and wants onto the cigarette that's kept.
