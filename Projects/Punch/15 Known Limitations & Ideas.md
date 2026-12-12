---
title: Known Limitations & Ideas
tags: [punch, backlog]
---

# Known Limitations & Ideas

Back to [[Punch]]

Things that work today but have edges, roughly by importance.

## Limitations

### 1. Time zones ⚠️ (fix before going live on Vercel)
Times are formatted and pay periods calculated in the **server's** time zone. Locally that's your PC's zone, which is fine. On Vercel it's **UTC**, so:
- "8:02a" might display as "1:02p" (for a UTC−5 zone)
- pay-period and week boundaries shift by the offset
- the manager's edit time pickers are interpreted in the browser's zone but displayed in the server's

**Fix idea:** add a `TZ` setting (e.g. `America/Chicago`) and format with `Intl.DateTimeFormat(..., { timeZone })` in `lib/format.ts`, `lib/pay-period.ts` and the edit logic. Or set the `TZ` env var on Vercel (simplest; test it).

### 2. Editing overnight shifts
`mergeDateTime` in `components/punches-table.tsx` puts **both** edited times on the clock-in date. Editing a shift like 10p→2a gives clock-out < clock-in, the DB rejects it, and the save silently does nothing.
**Fix idea:** if out < in, add one day to out.

### 3. Errors on clock in/out and saves are silent
`clockInAction`, `clockOutAction` and `savePunchAction` don't check the Supabase `error`. If a write fails, the UI just refreshes with nothing changed.
**Fix idea:** check `error`, throw or return a message, and show it.

### 4. Employees could edit their own punch times via the raw API
The `punches: update own or manager` policy allows updating **any column** of your own punch. The app only sets `clock_out`, but a technical user with their session could call Supabase directly and change `clock_in`.
**Fix idea:** a Postgres trigger that, for non-managers, only allows setting `clock_out` from null to `now()`. Or remove the employee update policy and do clock-out through a `security definer` function.

### 5. Unclaimed rows can be claimed by anyone who knows the first name
See [[09 Security]]. Mitigate by having people sign up promptly, or pre-filling last names.

### 6. No self-service PIN reset
Resets are manual (see [[11 Operations & Common Tasks]]).

### 7. The review threshold is 4 hours
Normal full shifts get flagged red. Consider raising `REVIEW_THRESHOLD_HOURS`.

## Ideas

- [ ] Time-zone fix (above)
- [ ] Surface write errors to the user
- [ ] Overnight edit fix
- [ ] Manager can add a missing punch (for someone who forgot to clock in)
- [ ] Manager page to add employees / reset PINs without SQL
- [ ] Show the original times on hover for edited rows
- [ ] Per-employee totals on the manager page
- [ ] Break tracking
- [ ] PNG icons for better iOS home-screen support (`apple-touch-icon`)
- [ ] Automated tests for `pay-period.ts`, `csv.ts` and the sign-up matching logic
