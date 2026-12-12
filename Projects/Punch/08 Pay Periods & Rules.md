---
title: Pay Periods & Rules
tags: [punch, business-rules]
---

# Pay Periods & Rules

Back to [[Punch]]

## Pay periods: `lib/pay-period.ts`

**Semi-monthly:** two periods per month.

| Half | Days | ID format | Example label |
|------|------|-----------|---------------|
| A | 1st – 15th | `YYYY-MM-A` | `September 1–15` |
| B | 16th – last day | `YYYY-MM-B` | `September 16–30` |

- The last day is computed correctly for each month, including February in leap years.
- **A shift belongs to the period its *clock-in* falls in.** A shift from 10pm on the 15th to 2am on the 16th counts entirely in the A period.
- Periods start at 00:00:00.000 and end at 23:59:59.999 **local time of the server**.

| Function | Does |
|----------|------|
| `getPayPeriod(date)` | The period containing that date |
| `currentPayPeriod()` | Today's period |
| `recentPayPeriods(n = 12)` | The last `n` periods, newest first (for the dropdown) |
| `payPeriodById("2026-09-B")` | Turns a URL ID back into a period; returns `null` if it's malformed, and the page falls back to the current period |

To switch to **weekly** or **bi-weekly** pay, rewrite `getPayPeriod` and `payPeriodById` and keep the same `PayPeriod` shape (`id`, `start`, `end`, `label`). Everything else keeps working.

## Review flag

A shift is flagged **REVIEW** (red) when:
- it has **no clock-out** (still open, or they forgot), **or**
- it's **longer than 4 hours**

Change the 4 in one place: `REVIEW_THRESHOLD_HOURS` in `lib/punches.ts`.

> [!question] Why 4 hours?
> It was the original spec's threshold for "please double-check this". It's a prompt to look, not a rule that anything is wrong. Raise it (e.g. to 10) if normal shifts are long.

The flag is **calculated when the page loads**, not stored. Changing the threshold re-evaluates every past shift.

## Edited flag

Set once a manager saves a correction (`edited_at` is not null). The originals are kept. See [[07 Manager Dashboard & Export]].

## Other rules the system enforces

| Rule | Enforced where |
|------|----------------|
| One open shift per person | DB unique index + `clockInAction` |
| Clock-out after clock-in | DB check constraint |
| Employees only touch their own punches | RLS ([[09 Security]]) |
| No deleting punches through the app | RLS: there's no delete policy |
| Clock times come from the server | Server actions use the server's clock |
| Week starts Monday | `startOfWeek()` in `lib/format.ts` |
