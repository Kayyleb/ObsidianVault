---
title: Troubleshooting
tags: [punch, troubleshooting]
---

# Troubleshooting

Back to [[Punch]]

> [!tip] Look at the terminal first
> Server errors print in the terminal running `npm run dev`, with a prefix: `Employee lookup failed:`, `Auth user creation failed:` or `Linking employee row failed:`. The browser only shows a friendly message.

## "We couldn't reach the database"

**Cause:** the Supabase query failed.

Check, in order:
1. Does `.env.local` have **real** values, not `your-project.supabase.co`? Is it **saved**? (Look for the unsaved dot on the editor tab.)
2. Is the URL `https://<ref>.supabase.co` with no quotes or spaces?
3. Is `SUPABASE_SERVICE_ROLE_KEY` the **service_role** key, not the anon key twice?
4. Did you **restart** `npm run dev` after editing?
5. Is the Supabase project paused (free tier, inactive)? Restore it from the dashboard.

## "That name isn't on file" / "We couldn't find that name"

- Sign-up matches **first name** only. Check the row exists: `select * from employees where first_name ilike 'kayleb';`
- Sign-in needs **first + last**, and the person must have **signed up** (`auth_user_id` not null).
- Look for extra spaces in the stored name.

## "Could not set up your account"

The terminal shows `Auth user creation failed:` with the reason.
- `weak_password` → the password is under 6 characters. `pinToPassword` fixes this; check it's still being used.
- `email_exists` → an auth user with that synthetic email already exists (a half-finished earlier attempt). Delete it under Authentication → Users and try again.

## "That PIN doesn't match"

A wrong PIN. If they've truly forgotten it, reset it: [[11 Operations & Common Tasks]].

## "More than one person has that first name"

Pre-fill `last_name` on those rows: [[11 Operations & Common Tasks]].

## Manager sees only their own punches

Their `role` isn't `'manager'`: `select first_name, role from employees;`

## `npm run build` fails with `next/font` "Cannot read properties of null"

It couldn't download Google Fonts, meaning no internet or blocked network. Build on a connected network. Vercel is fine.

## Page looks stale / old code after a build

`npm run build` replaced `.next`. Stop and restart `npm run dev`.

## The first bugs we hit on this project

| Symptom | Real cause | Fix |
|---------|-----------|-----|
| Sign-up said "not found" though the name was in the DB | `.env.local` still had template placeholders, so every query failed, and the code **ignored the error** and treated it as "no match" | Filled in real keys; added error handling so failures show "couldn't reach the database" |
| After that: "Could not set up your account" | Supabase rejects passwords under 6 characters, and the PIN is 4 | Added `pinToPassword` (`punch-` prefix) |

More in [[14 Project History & Decisions]].
