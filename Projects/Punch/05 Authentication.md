---
title: Authentication
tags: [punch, auth, security]
---

# Authentication

Back to [[Punch]]

> [!summary]
> People log in with **first name + last name + 4-digit PIN**. Supabase Auth only understands **email + password**, so the app turns the name into a hidden made-up email and the PIN into a password.

## The bridge: name + PIN → email + password

Both functions live in `lib/auth.ts`.

### `syntheticEmail(first, last, employeeId)`
Builds a fake but stable email:

```
kayleb.cook.1a2b3c4d@punch.internal
└─ first.last ─┘ └ first 8 chars of employee id ┘ └ PUNCH_AUTH_EMAIL_DOMAIN
```

- Lowercased; anything that isn't a letter, digit or dot is removed.
- No email is ever sent, and you don't need to own the domain.
- The ID part keeps it unique even if names repeat.

> [!warning] It must be built the same way every time
> Sign-up creates the account with this email, and sign-in rebuilds it from the database row. If you change this function, **everyone who already signed up can no longer log in** until their accounts are reset. See [[11 Operations & Common Tasks]].

### `pinToPassword(pin)`
Returns `punch-` + the PIN, so `1234` becomes `punch-1234`.

Supabase requires passwords of **at least 6 characters**, and that minimum can't be lowered. A bare 4-digit PIN was rejected with `weak_password`. See [[14 Project History & Decisions]]. The user only ever types the 4 digits.

> [!warning] Same caution
> Changing the prefix breaks every existing login.

## Sign-up flow (`app/sign-up/page.tsx`)

```mermaid
flowchart TD
  A[Form: first, last, PIN] --> B{Valid input?<br/>names present, PIN = 4 digits}
  B -- no --> E1[Error message]
  B -- yes --> C[Admin client: find employees<br/>with this first name]
  C --> D{Any rows?}
  D -- no --> E2["That name isn't on file"]
  D -- yes --> F{Row whose last_name<br/>matches what they typed?}
  F -- "yes, already signed up" --> E3["Already set up, try signing in"]
  F -- "yes, not signed up" --> G[Use that row]
  F -- no --> H{Unclaimed rows with<br/>NO last name}
  H -- more than 1 --> E4["More than one person has that first name"]
  H -- 0 --> E5["We couldn't match that name"]
  H -- exactly 1 --> G
  G --> I[Create Supabase Auth user<br/>email = syntheticEmail, password = pinToPassword]
  I --> J[Update row: last_name + auth_user_id<br/>ONLY IF auth_user_id is still null]
  J -- "0 rows (someone beat them)" --> K[Delete the auth user again, error]
  J -- ok --> L[Sign in, redirect to /]
```

Details worth knowing:
- **Case-insensitive matching**: `kayleb` matches `Kayleb`. Uses Postgres `ilike`.
- **`ilikeExact()`** escapes `%`, `_` and `\` in what people type. Without it, typing `%` as a name would act as a wildcard and match anyone.
- **Pre-filled last names win.** If the manager already put a last name on the row, the person must type that exact last name (case-insensitive). They can't replace it.
- **Race protection.** The update has `.is("auth_user_id", null)`, so if two people try to claim the same row at the same moment, only one wins, and the loser's orphaned login account is deleted.
- The last name is saved **as typed** (trimmed). If someone types `cook`, their name shows as "Kayleb cook".

## Sign-in flow (`app/sign-in/page.tsx`)

1. Check that both names are present and the PIN is 4 digits.
2. Admin client looks up the row where first name **and** last name match (case-insensitive, escaped) **and** `auth_user_id` is not null.
3. Not found → "We couldn't find that name."
4. Rebuild `syntheticEmail` from the row, then `signInWithPassword` with `pinToPassword(pin)`.
5. Wrong PIN → "That PIN doesn't match." Right PIN → session cookie set, redirect to `/`.

## Sessions

- Supabase stores the session in **cookies** (via `@supabase/ssr`).
- `middleware.ts` refreshes the cookie on each request, so people stay logged in.
- `currentEmployee()` (in `lib/auth.ts`) is the standard "who's logged in?" check: it gets the auth user, then their `employees` row.
- **Sign out** (`components/sign-out-button.tsx`) calls `supabase.auth.signOut()` in the browser and goes to `/sign-in`.

## Error messages → meaning

| Message | Cause |
|---------|-------|
| "We couldn't reach the database…" | The Supabase query failed: wrong URL or keys, network, or Supabase down. The server terminal has the real error ("Employee lookup failed"). |
| "That name isn't on file" | No row with that first name (sign-up). |
| "We couldn't find that name" | No **signed-up** row with that first + last name (sign-in). |
| "This account is already set up" | That full name is already claimed. Use sign-in. |
| "More than one person has that first name" | Two or more unclaimed rows share the first name. The manager needs to pre-fill last names. |
| "We couldn't match that name" | The first name exists but every matching row is already claimed under a different last name. |
| "Could not set up your account" | Supabase refused to create the login. The terminal has "Auth user creation failed" with the reason. |
| "Could not finish setup" | Linking the row failed; the login was rolled back. |
| "That PIN doesn't match" | Wrong PIN. |

See also [[13 Troubleshooting]].
