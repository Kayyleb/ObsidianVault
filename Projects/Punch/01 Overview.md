---
title: Overview
tags: [punch, overview]
---

# Overview

Back to [[Punch]]

## The problem it solves

A small team (about 9 people) needs to record when each person starts and ends a shift. The manager then turns those shifts into hours for payroll. Punch replaces paper timesheets and the manual adding-up.

## Who uses it

| Role | What they do | Where |
|------|--------------|-------|
| **Employee** | Sign in with name + PIN, tap one big button to clock in or out, see this week's shifts and total | `/clock` → [[06 Employee Clock]] |
| **Manager** | See every punch in a pay period, spot problems, correct times, export CSV | `/manager` → [[07 Manager Dashboard & Export]] |

The `role` column on the employee's database row decides which one a person is (see [[04 Database]]).

## A day in the life

1. The manager has already added the employee's **first name** to the database.
2. The first time, the employee opens `/sign-up`, types their first name, **their last name**, and picks a **4-digit PIN**. The last name is saved to their row. See [[05 Authentication]].
3. Each shift: they open the app, sign in with **first name + last name + PIN**, and tap the **green Clock In** button. It turns into a **red Clock Out** button.
4. At the end of the shift they tap **Clock Out**. The shift shows in "This week" with its hours.
5. At the end of the pay period (the 15th or month end), the manager opens `/manager`:
   - **red rows** are shifts over 4 hours or with no clock-out
   - the manager fixes mistakes with the pencil icon, and those rows turn **amber** ("Edited")
   - **Export CSV** downloads the file for Gusto

## Main ideas

- **Name + PIN login, not email.** Employees never type an email address. Behind the scenes each person gets a made-up email so Supabase's login system works. See [[05 Authentication]].
- **The database enforces the rules.** Postgres row-level security (RLS) decides who can see what, so a bug in the app can't leak someone else's hours. See [[09 Security]].
- **Semi-monthly pay periods:** 1st–15th and 16th–end of month. See [[08 Pay Periods & Rules]].
- **Nothing is deleted through the app.** Manager edits keep the original times on the row.

## Tech stack in plain words

| Piece | What it is | Why it's here |
|-------|-----------|---------------|
| **Next.js 14** (App Router) | React framework that runs both the pages and the server code | One codebase for UI and server; deploys easily to Vercel |
| **Supabase** | Hosted Postgres database + login system | Free tier, built-in auth, row-level security |
| **Tailwind CSS** | Utility CSS classes | Fast styling with a small custom colour palette |
| **Radix UI** (via shadcn-style components) | Accessible building blocks (dropdown, label) | Accessible select menu without writing it from scratch |
| **TypeScript** | Typed JavaScript | Catches mistakes before running |
| **lucide-react** | Icon set | Pencil, save, download and similar icons |

## Look and feel

- Light "graph paper" background, navy ink text, green for good/clock-in, red for problems/clock-out, amber for edited.
- Fonts: **Space Grotesk** (headings), **Inter** (body), **IBM Plex Mono** (times and numbers).
- Brand mark: "Punch" followed by a green full stop.
- Installable as a home-screen app (PWA manifest in `public/manifest.webmanifest`).
