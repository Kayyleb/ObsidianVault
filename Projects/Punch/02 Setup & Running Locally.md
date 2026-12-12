---
title: Setup & Running Locally
tags: [punch, setup]
---

# Setup & Running Locally

Back to [[Punch]]

## Prerequisites

- **Node.js** (the project was run on v24; anything 18.17+ works for Next 14)
- A **Supabase** account (free tier is fine)
- **Git**, if you're cloning from GitHub

## 1. Get the code and install

```bash
git clone https://github.com/Kayyleb/Punch.git
cd Punch
npm install
```

On this machine the code lives at `C:\Users\kchit\projects\time clock\punch-db\punch-db`. Run commands from that **inner** `punch-db` folder, which contains `package.json`.

## 2. Set up the database (new Supabase project only)

In the Supabase dashboard, open the **SQL editor** and run, in order:

1. `supabase/schema.sql`: creates the `employees` and `punches` tables, indexes, and the `is_manager()` function
2. `supabase/policies.sql`: turns on row-level security and adds the access rules

Then add your people by **first name only**, with exactly one manager:

```sql
insert into employees (first_name, role) values
  ('Karen', 'manager'),
  ('Alex',  'employee'),
  ('Penny', 'employee');
```

See [[04 Database]] for what each column means.

> [!warning] Existing project
> The current Supabase project (`webtieprsreybbszjpji`) is already set up. Don't re-run the SQL on it unless you know why. It's written to be safe to re-run, but there's no reason to.

## 3. Environment variables

Copy `.env.example` to `.env.local` and fill it in:

| Variable | Where to find it | Secret? |
|----------|------------------|---------|
| `NEXT_PUBLIC_SUPABASE_URL` | Supabase → Project Settings → API → Project URL | No |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | Same page → `anon` / publishable key | No (sent to browsers) |
| `SUPABASE_SERVICE_ROLE_KEY` | Same page → `service_role` / secret key | **YES: never share or commit it** |
| `PUNCH_AUTH_EMAIL_DOMAIN` | Anything; use `punch.internal` | No |

> [!danger] The service role key
> This key **bypasses every security rule** in the database. It lives only in `.env.local` (git ignores it) and in Vercel's environment settings. If it ever leaks, rotate it in Supabase right away.

> [!tip] Make sure you actually saved the file
> The very first bug on this project was a `.env.local` that still had placeholder values (`your-project.supabase.co`). See [[13 Troubleshooting]].

## 4. Run it

```bash
npm run dev
```

Open http://localhost:3000. Sign-up is at `/sign-up`.

> [!important] Restart after editing `.env.local`
> Next.js reads env vars **only when the server starts**. After changing `.env.local`, stop the server (Ctrl+C) and run `npm run dev` again.

## Other commands

| Command | What it does |
|---------|--------------|
| `npm run dev` | Development server with hot reload |
| `npm run build` | Production build (also type-checks). Needs internet to download Google Fonts. |
| `npm run start` | Serve the production build (run `build` first) |
| `npx tsc --noEmit` | Type-check only |

> [!note]
> `npm run build` overwrites the `.next` folder. If the dev server was running, restart it afterwards.
