---
title: Ashtray — Overview
tags: [ashtray, overview]
---

# Overview

Back to [[Ashtray]]

## The idea

Smokers already compare brands informally: which one burns evenly, which got worse after a reformulation, which is worth finding when traveling. Collectors of vintage packs and tins have no dedicated catalog. Ashtray is for both groups, and has three layers:

| Layer | Like | What it does |
|-------|------|--------------|
| **Ratings & reviews** | Letterboxd / Untappd | The everyday hook. Log a cigarette, give it 1–5 stars, tag the taste and the moment, write a review |
| **Catalog** | Discogs | The backbone. Each cigarette has a page with community ratings, tasting notes, pack **versions** over the years, rarity, regional editions and history |
| **Shelf & wantlist** | Discogs collection | For collectors: the packs you own (version + condition grade) and the ones you're hunting for |

The layers support each other. A review can say "the 2009 reformulation lost the fig note," and a collector can see what a discontinued brand actually tasted like.

## Product rules

> [!important] These are deliberate. Don't drift from them.
> - **Rate the cigarette, not the amount.** No daily counts, streaks, "smoked 40 this week" badges or anything that gamifies consumption.
> - **User-driven only.** No deals, no "where to buy," no retailer links, no brand money or sponsored placement.
> - **Photos are real photos, credited.** Users' own uploads, or freely licensed Wikimedia Commons photos shown with author + licence. A user's photo always wins over an imported one. No logos or official brand artwork. *(Changed 2026-10-27; was "user-submitted only".)*
> - **Honest positioning.** It's a rating and collecting app. Don't market it as a quit-smoking or health app.
> - **18+ age gate** before anything loads.

## Why web-first

Apple's App Store guidelines prohibit apps that encourage tobacco use, and review is inconsistent, so iOS approval is a long shot. A web app has no gatekeeper, fits a Python stack, and makes every catalog entry and shelf a shareable, searchable page. Collectors already live on the web (Discogs, eBay, forums).

The order is: **web (PWA) → Google Play (Trusted Web Activity) → iOS only once there's real traction.**

## Money

Ad networks (AdSense included) won't serve ads on tobacco pages, and tobacco sponsorship is illegal in many countries. The plan is a **Pro subscription** (deeper personal stats, advanced shelf tools) instead of ads.

## Catalog data sources

| Source | Use |
|--------|-----|
| Wikidata (CC0) | Seed brands, manufacturers, parent companies, launch dates |
| FDA Searchable Tobacco Products Database | Seed current US products |
| Community "Suggest edit" | Vintage packs, versions, history, international variants |
| TPackSS, REMAP | **Reference only.** Don't scrape them; ask before reusing anything |

## Look and feel: "Tobacconist"

- **Fonts:** Playfair Display (headings), Work Sans (body)
- **Light theme:** cream and deep green
- **Dark theme:** green-black and brass
- Follows the system theme, with a manual toggle
- App icon: a cream "a." on dark green
