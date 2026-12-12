---
title: Security
tags: [punch, security]
---

# Security

Back to [[Punch]]

## Layers

```mermaid
flowchart TB
  L1[1. Middleware<br/>redirects signed-out users] --> L2[2. Page & action checks<br/>currentEmployee / isManager]
  L2 --> L3[3. Row-Level Security in Postgres<br/>the real boundary]
```

If layers 1 and 2 had a bug, layer 3 still refuses to show or change data the person shouldn't touch.

## Keys

| Key | Where it's used | Can do |
|-----|-----------------|--------|
| **Anon key** (`NEXT_PUBLIC_…`) | Browser and server | Only what RLS allows for the logged-in user. Safe to be public. |
| **Service role key** | Server only: sign-up and sign-in lookups, creating login accounts | **Everything, ignoring RLS.** Must stay secret. |

- `.env.local` is git-ignored; only `.env.example` (placeholders) is committed.
- Before the first GitHub push we scanned every file that would be committed for the real keys and project ID and found no leaks.
- If the service role key ever leaks: in Supabase, generate a new one under Project Settings → API, update `.env.local` and Vercel, and redeploy.

## Row-level security rules (`supabase/policies.sql`)

### `employees`
| Policy | Who | Allows |
|--------|-----|--------|
| `employees: read own` | any signed-in user | Read **their own** row |
| `employees: manager reads all` | managers | Read **all** rows |
| *(none)* | — | **No insert, update or delete** through the app. Only the service role (sign-up) or the SQL editor can change employees. |

### `punches`
| Policy | Who | Allows |
|--------|-----|--------|
| `punches: read own` | signed-in user | Read their own punches |
| `punches: manager reads all` | managers | Read all punches |
| `punches: insert own` | signed-in user | Insert punches **only for themselves** |
| `punches: update own or manager` | owner or manager | Update the punch |
| *(none)* | — | **No deletes** |

## PIN security, honestly

- A 4-digit PIN has only 10,000 combinations. What protects it:
  - the attacker also needs the exact **first + last name**
  - Supabase Auth has built-in **rate limiting** on sign-in attempts
- PINs are **never stored in our tables**. Supabase stores a hashed password (`punch-` + PIN) in `auth.users`.
- **Claiming risk:** anyone who knows an **unclaimed** employee's first name can sign up as them with any last name. Once a person has signed up, this is closed for them. Have people sign up promptly, or pre-fill last names.
- Sign-in messages reveal whether a name exists ("couldn't find that name" vs "PIN doesn't match"). That's fine for a small internal tool, but it's worth knowing.

## Things to be aware of

See [[15 Known Limitations & Ideas]] for details:
- The update policy lets an employee change **any field** on their own punches (including `clock_in`) if they call Supabase directly with their session, bypassing the app. The app never does this, but the database would allow it.
- The admin client is only imported in the two auth pages. Keep it that way: **never** import `createAdminClient` in a client component.
