---
title: Deployment & GitHub
tags: [punch, deployment, git]
---

# Deployment & GitHub

Back to [[Punch]]

## GitHub

- **Repo:** https://github.com/Kayyleb/Punch
- **Branch:** `main`
- **Local repo root:** `C:\Users\kchit\projects\time clock\punch-db\punch-db`. The *inner* folder; the outer `punch-db` and `time clock` folders are not in git.

### State as of 2026-09-27
- GitHub `main` had one commit ("Initial commit", a 2-line README GitHub created).
- The local branch was set on top of it, and all 47 project files were staged cleanly (the old stale staging was cleared).
- **Not yet committed or pushed.** To finish:
  ```bash
  git commit -m "Initial commit of Punch time clock"
  git push -u origin main
  ```
  No force-push is needed.

### What's never committed (`.gitignore`)
- `.env`, `.env.local`, every `.env.*` **except** `.env.example`
- `node_modules/`, `.next/`, build output, `*.tsbuildinfo`, `next-env.d.ts`
- Logs, coverage, `.vercel`, Supabase CLI temp folders
- Windows/Mac junk (`Thumbs.db`, `Desktop.ini`, `.DS_Store`), editor folders, `.claude/`

> [!tip] Before every commit
> Run `git status` and make sure `.env.local` is **not** listed. Keep the repo **private**. The code itself has no secrets, but there's no reason to expose it.

> [!note] Line-ending warnings
> On Windows, git prints "LF will be replaced by CRLF". It's harmless.

## Hosting (Vercel + Supabase)

Not deployed yet. When ready:

1. Sign in at vercel.com with GitHub and **import** the `Punch` repo. Next.js is detected automatically.
2. **Settings → Environment Variables:** add all four from `.env.example` with real values:
   - `NEXT_PUBLIC_SUPABASE_URL`
   - `NEXT_PUBLIC_SUPABASE_ANON_KEY`
   - `SUPABASE_SERVICE_ROLE_KEY`
   - `PUNCH_AUTH_EMAIL_DOMAIN` = `punch.internal` (**must match** what was used locally, or existing logins break; see [[05 Authentication]])
3. Deploy. Every push to `main` redeploys automatically.
4. Optional: a custom domain (e.g. `time.yourcompany.com`) via a CNAME record.
5. On phones: open the site → Share / menu → **Add to Home Screen**.

> [!warning] Time zone
> Vercel servers run in UTC. Read [[15 Known Limitations & Ideas]] before going live. Displayed times and pay-period boundaries may be off by your UTC offset.

Both Vercel and Supabase free tiers are plenty for about 9 people. Note: Supabase pauses free projects after about a week of **no activity**; normal daily use keeps it awake.
