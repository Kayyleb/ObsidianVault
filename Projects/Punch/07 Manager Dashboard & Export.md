---
title: Manager Dashboard & Export
tags: [punch, feature, manager]
---

# Manager Dashboard & Export (`/manager`)

Back to [[Punch]]

Only for people whose `role = 'manager'`. Everyone else is redirected to `/clock`.

Files: `app/manager/page.tsx`, `app/manager/actions.ts`, `app/manager/export/route.ts`, `lib/punches.ts`, `lib/csv.ts`, `components/punches-table.tsx`, `components/period-selector.tsx`.

## What's on screen

- **Title:** the pay period, e.g. "September 16–30"
- **Summary line:** "12 punches · 96.5 hours total · 2 needing review"
- **Pay period dropdown:** the last 12 periods. Choosing one changes the URL to `/manager?period=2026-09-B`.
- **Export CSV** button
- **The table**, newest first:

| Employee | Date | In | Out | Hours | Status | ✏️ |
|----------|------|----|-----|-------|--------|----|

### Row colours

| Colour | Status pill | Meaning |
|--------|-------------|---------|
| **Red tint** | 🔴 REVIEW | Shift **over 4 hours**, or **no clock-out**. Hover the pill for the reason. |
| **Amber tint** | ✏️ EDITED | A manager has corrected this row (and it isn't flagged for review). |
| none | — | Normal |

The rules are in [[08 Pay Periods & Rules]].

## Loading the data: `loadPunchRows(period)` in `lib/punches.ts`

Used by **both** the dashboard and the CSV export, so they always agree.

1. Fetches every punch whose `clock_in` is inside the period, plus every employee's name, in parallel.
2. Runs as the signed-in manager. RLS allows managers to see everything; see [[09 Security]].
3. For each punch it adds:
   - `employee_name`: via `displayName()` ("First Last", or just "First" if no last name yet)
   - `hours`: via `shiftHours()`
   - `needs_review`: no clock-out, or hours > `REVIEW_THRESHOLD_HOURS` (4)
   - `is_edited`: `edited_at` is set

## Editing a punch

1. Click the **pencil**. **In** and **Out** become time pickers.
2. Change the times, then **Save** (💾) or **Cancel** (✖).
3. The browser combines the new times with **the date of the original clock-in** and calls `savePunchAction(id, clockIn, clockOut)`.

### `savePunchAction` (`app/manager/actions.ts`)
- Checks that the caller is a manager.
- Reads the current row.
- Updates `clock_in`, `clock_out`, `edited_at = now`, `edited_by = manager's id`.
- **First edit only:** copies the old times into `original_clock_in` / `original_clock_out`. Later edits leave them alone, so the true originals survive any number of corrections.

> [!warning] Overnight shifts
> Both times are placed on the **same date** as the clock-in. Editing a shift that crosses midnight (e.g. 10p → 2a) makes clock-out earlier than clock-in, and the database rejects it. See [[15 Known Limitations & Ideas]].

## CSV export (`GET /manager/export?period=…`)

- Returns 401 if not signed in and 403 if not a manager.
- Uses `loadPunchRows`, then `punchesToCsv()` from `lib/csv.ts`.
- The file is named `punch-2026-09-B.csv`.
- **Sorted by employee name**, then oldest shift first, so it's easy to check person by person.
- **Columns** (named so Gusto Smart Import auto-matches them):

| Employee | Date | Clock In | Clock Out | Hours | Notes |
|----------|------|----------|-----------|-------|-------|
| Kayleb Cook | Sep 16 | 8:02a | 4:30p | 8.47 | |
| Penny DeLuca | Sep 17 | 9:00a | | | Review |

- Hours have **2 decimals** in the CSV (1 on screen).
- Notes are `Edited`, `Review`, or blank.
- Values are escaped properly (quotes, commas), and lines end in CRLF, which Excel and Gusto prefer.
