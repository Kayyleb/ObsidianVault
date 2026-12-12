---
title: Employee Clock
tags: [punch, feature, employee]
---

# Employee Clock (`/clock`)

Back to [[Punch]]

The screen every employee uses. Files: `app/clock/page.tsx`, `app/clock/actions.ts`, `components/clock-button.tsx`, `components/weekly-list.tsx`.

## What's on screen

1. **Header:** the Punch logo and a **Sign out** button.
2. **"Signed in as"** with the person's full name (`displayName()`).
3. **The big round button:**
   - **Green "Clock In"** (gently pulsing) when not clocked in
   - **Red "Clock Out"** when clocked in, with "Clocked in at 8:02a" under it
4. **"This week":** every shift since **Monday 00:00** (local time), newest first:
   - finished shifts show the date, "8:02a – 4:30p" and hours (e.g. `8.5 hr`)
   - an open shift shows "In progress" in green
   - a **Week total** at the bottom (open shifts don't count toward it)

## How the page loads (server)

`ClockPage` in `app/clock/page.tsx`:
1. `currentEmployee()`; if nobody is signed in, redirect to `/sign-in`.
2. Query the **open punch** (`clock_out is null`) for this employee.
3. Query **this week's punches** (`clock_in >= startOfWeek(now)`).
4. Render. `dynamic = "force-dynamic"` means it always fetches fresh data.

## Actions (`app/clock/actions.ts`)

### `clockInAction()`
- Must be signed in.
- If there's already an open punch, it **does nothing** (no error). The database also blocks it with the one-open-shift index; see [[04 Database]].
- Otherwise it inserts `{ employee_id, clock_in: now }`.

### `clockOutAction(punchId)`
- Must be signed in.
- Sets `clock_out = now` on that punch, **only if** it belongs to this employee and is still open.

Both call `revalidatePath("/clock")`, and the button calls `router.refresh()`, so the screen updates immediately.

> [!note] Time comes from the server
> "Now" is the **server's** clock (`new Date()` in the action), not the phone's. Employees can't fake times by changing their phone clock.

## Formatting (`lib/format.ts`)

| Function | Example |
|----------|---------|
| `formatTime` | `8:02a`, `10:45p` |
| `formatDay` | `Aug 18` |
| `formatHours` | `8.5` (one decimal) |
| `shiftHours` | hours between clock-in and clock-out; `null` if open |
| `startOfWeek` | Monday 00:00 of the current week |

> [!info] Time zones
> Dates are formatted in the time zone of whatever machine renders them. On Vercel that's usually **UTC**, which can show times shifted from local time. See [[15 Known Limitations & Ideas]].
