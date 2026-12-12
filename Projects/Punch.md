---
title: Punch — Home
tags: [punch, moc, project]
aliases: ["00 Punch — Home", "Basin Punch"]
status: active
next-action: Commit and push to GitHub, then deploy on Vercel
created: 2026-09-27
---

# Punch — Home

> [!abstract] What this is
> **Punch** is a web time clock for a small team. Employees clock in and out from their phones. The manager reviews hours by semi-monthly pay period, fixes mistakes, and exports a CSV for Gusto payroll.

This is the map of the project notes. Start with [[01 Overview]], then follow the links in order.

## Notes

| # | Note | Read it when… |
|---|------|---------------|
| 01 | [[01 Overview]] | You want the big picture in five minutes |
| 02 | [[02 Setup & Running Locally]] | You're setting up a new machine or a new Supabase project |
| 03 | [[03 Architecture]] | You want to know how a request moves through the app |
| 04 | [[04 Database]] | You're touching tables, SQL or data |
| 05 | [[05 Authentication]] | You're debugging sign-up or sign-in, or changing how login works |
| 06 | [[06 Employee Clock]] | You're working on the clock-in/out screen |
| 07 | [[07 Manager Dashboard & Export]] | You're working on the manager view or the CSV |
| 08 | [[08 Pay Periods & Rules]] | You're changing pay periods or the review flag |
| 09 | [[09 Security]] | You want to know who can see and change what |
| 10 | [[10 Code Reference]] | You need to find a file or function |
| 11 | [[11 Operations & Common Tasks]] | You're adding people, resetting PINs, and similar |
| 12 | [[12 Deployment & GitHub]] | You're pushing code or putting the app online |
| 13 | [[13 Troubleshooting]] | Something's broken |
| 14 | [[14 Project History & Decisions]] | You want to know *why* things are the way they are |
| 15 | [[15 Known Limitations & Ideas]] | You're planning what to improve next |

## Quick facts

- **Code:** `C:\Users\kchit\projects\time clock\punch-db\punch-db`
- **GitHub:** https://github.com/Kayyleb/Punch (branch `main`)
- **Database:** Supabase project `webtieprsreybbszjpji`
- **Stack:** Next.js 14.2 · React 18 · Supabase (Postgres + Auth) · Tailwind CSS · TypeScript
- **Run locally:** `npm run dev`, then open http://localhost:3000

---
### Related
- **Hub:** [[Personal Code Projects]]
 
