---
title: Architecture
tags: [punch, architecture]
---

# Architecture

Back to [[Punch]]

## The big picture

```mermaid
flowchart LR
  B[Browser / phone] -->|every request| MW[middleware.ts<br/>refresh session + route guard]
  MW --> P[Pages<br/>Server Components]
  B -->|form submit / button| SA[Server Actions]
  P -->|as the signed-in user| SB[(Supabase<br/>Postgres + RLS)]
  SA -->|as the signed-in user| SB
  SA -.->|sign-up / sign-in only<br/>service role key| SB
  SB --- AUTH[Supabase Auth<br/>auth.users]
```

- There's **no separate backend.** Next.js runs the server code (pages, server actions, one API route) and talks to Supabase directly.
- **Two kinds of Supabase connection:**
  - **User client** (`createClient` in `lib/supabase/server.ts`): acts as the signed-in person, so row-level security applies. Used almost everywhere.
  - **Admin client** (`createAdminClient`): uses the service role key and **bypasses** RLS. Used only in sign-up and sign-in, because the person isn't signed in yet. See [[09 Security]].

## Key Next.js concepts used

| Concept | What it means here |
|---------|--------------------|
| **App Router** | Each folder under `app/` is a URL. `app/clock/page.tsx` → `/clock`. |
| **Server Components** | Pages run on the server, query Supabase, and send HTML. No database keys reach the browser except the public anon key. |
| **Client Components** (`"use client"`) | Interactive bits: the clock button, PIN boxes, edit table, period dropdown, sign-out button. |
| **Server Actions** (`"use server"`) | Functions the browser calls like a normal function; they run on the server. Used for sign-in, sign-up, clock in/out and saving edits. |
| **Route Handler** | `app/manager/export/route.ts` is a plain `GET` endpoint that returns the CSV file. |
| **Middleware** | `middleware.ts` runs before every page request. |
| `export const dynamic = "force-dynamic"` | On `/clock` and `/manager`, so they're never cached; they always show live data. |

## Request flow examples

### Opening the app (`/`)
1. **Middleware** refreshes the login cookie. `/` is public, so it continues.
2. `app/page.tsx` calls `currentEmployee()`:
   - not signed in → redirect to `/sign-in`
   - manager → `/manager`
   - employee → `/clock`

### Clocking in
1. The employee taps the green button (`components/clock-button.tsx`, a client component).
2. It calls the server action `clockInAction()` (`app/clock/actions.ts`).
3. The action checks for an open punch. If there's none, it inserts a new row with `clock_in = now`.
4. `revalidatePath("/clock")` + `router.refresh()` reload the page data, and the button turns red.

### Route guard (middleware)
In `lib/supabase/middleware.ts`:
- **Signed out** → only `/`, `/sign-in` and `/sign-up` are allowed; everything else redirects to `/sign-in`.
- **Signed in** → visiting `/sign-in` or `/sign-up` redirects to `/`.
- Static files, images, the icon and the manifest skip middleware entirely (the `matcher` in `middleware.ts`).

> [!note] Defence in depth
> The middleware is for convenience (redirects). The real protection is in each page (`currentEmployee()` / `isManager()` checks) and, underneath that, the database's RLS. See [[09 Security]].

## Folder layout

```
punch-db/punch-db/
├── app/                   ← pages and server code (URLs)
│   ├── layout.tsx         fonts, metadata, <html>
│   ├── page.tsx           "/" → redirects by role
│   ├── globals.css        paper background, .surface, .eyebrow
│   ├── icon.svg           favicon / app icon
│   ├── sign-in/page.tsx   sign-in page + server action
│   ├── sign-up/page.tsx   sign-up page + server action
│   ├── clock/             employee screen + clock in/out actions
│   └── manager/           dashboard, save-edit action, export/route.ts
├── components/            ← UI pieces (see [[10 Code Reference]])
│   └── ui/                generic building blocks (button, input, select, table, label)
├── lib/                   ← logic shared across pages
│   ├── auth.ts            login helpers
│   ├── punches.ts         loads rows for the manager view and CSV
│   ├── pay-period.ts      pay-period maths
│   ├── format.ts          time/date/hour formatting
│   ├── csv.ts             CSV building
│   ├── types.ts           TypeScript shapes of DB rows
│   └── supabase/          client factories + middleware logic
├── supabase/              ← SQL to create the database
├── public/                manifest.webmanifest
├── middleware.ts          hooks lib/supabase/middleware into Next
└── .env.example           template for .env.local
```
