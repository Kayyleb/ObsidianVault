---
title: Project History & Decisions
tags: [punch, history, decisions]
---

# Project History & Decisions

Back to [[Punch]]

## Timeline

### Initial build (≈ 2026-09-16)
The app was built as "Punch", with full-name + PIN login, the employee clock, the manager dashboard, CSV export, RLS, a seed file and a README.

### 2026-09-26: getting sign-up working
1. **"Not found" on sign-up.** `.env.local` still held placeholders. The lookup's error was ignored, so a failed connection looked like "name not on file."
   → Filled in the real Supabase values, and **sign-up/sign-in now check the query error** and show "We couldn't reach the database" (logging the real error).
2. **"Could not set up your account."** Tested directly against Supabase: `weak_password — Password should be at least 6 characters`.
   → Added **`pinToPassword()`**: the PIN gets a `punch-` prefix before going to Supabase. Also logs the real reason if account creation fails.
3. Kayleb Cook signed up successfully.

### 2026-09-26: last name entered at sign-up
**Request:** the database only needs first names; for security, people type their last name at sign-up, it's saved, and sign-in then needs first + last + PIN.

Changes:
- `last_name` became **nullable** (migration run on the live database).
- Sign-up matches **by first name**, then saves the typed last name. It handles pre-filled last names, duplicate first names, and the race where two people claim one row.
- Sign-in only matches **signed-up** rows, on first + last.
- Added `ilikeExact()` so `%`/`_` in names can't act as wildcards.
- Added `displayName()` so rows without a last name still display properly.

### 2026-09-26: GitHub prep
- Expanded `.gitignore` (env files, build output, OS/editor files, and more).
- Added `.env.example` with placeholders.
- Scanned every committable file for real keys and found none.

### 2026-09-26/27: cleanup
- **Removed:** the seed example file, the icon-generator script (the manifest pointed at PNGs that didn't exist; it now uses `icon.svg`), `components.json`, the unused Card component, unused ESLint and `tailwindcss-animate` packages, the unused `formatWeekday`, the pay-period `short` label, unused button variants, unused PIN input props, `normalizeName`, unused Tailwind settings, and the `pgcrypto` extension line.
- **Merged duplicates:** `lib/punches.ts` (`loadPunchRows`) replaced identical code in the dashboard and CSV route; `components/name-pin-form.tsx` replaced two nearly identical forms.
- **Comments** cut down to one-line headers on important functions.
- **README** rewritten from about 246 lines to about 60.
- Verified with the type check and a production build.

### 2026-09-27: git reset
Cleared stale staging, put the local branch on top of GitHub's `main`, and restaged. Ready to commit; see [[12 Deployment & GitHub]].

## Decisions & why

| Decision | Why | Alternative rejected |
|----------|-----|----------------------|
| **Name + PIN login** | Employees shouldn't need email; a PIN is fast on a phone | Email/magic link: more friction for a time clock |
| **Synthetic email** behind the scenes | Reuse Supabase Auth unchanged (sessions, hashing, rate limits) | Custom auth: more code, more risk |
| **`punch-` prefix on the PIN** | Supabase's 6-character minimum can't be lowered | 6-digit PINs: a worse experience for staff |
| **Last name typed at sign-up** | The manager only needs first names; the last name acts as a second "something you know" at sign-in | Manager enters full names: less secure, since names are guessable |
| **Service role only in auth pages** | Lookup must happen before login; keep the powerful key's use tiny | Public RLS read on employees: would expose names to everyone |
| **RLS as the real guard** | App bugs can't leak data | App-only checks |
| **No deletes in the app** | Payroll records shouldn't vanish by accident | A delete button |
| **Keep originals on first edit** | Audit trail for corrections | Overwrite |
| **Review flag computed, not stored** | Changing the threshold re-applies everywhere instantly | Stored flag column |
| **Server time for punches** | Can't be faked from a phone | Client time |
| **Semi-monthly periods** | Matches payroll | Weekly/bi-weekly (easy to change later) |
