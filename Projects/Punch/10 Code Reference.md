---
title: Code Reference
tags: [punch, reference, code]
---

# Code Reference

Back to [[Punch]]

Every file, what it does, and the important functions. Paths are relative to `punch-db/punch-db/`.

## `app/` — pages & server code

| File | Purpose |
|------|---------|
| `layout.tsx` | Root HTML. Loads the three Google Fonts as CSS variables. Title "Punch", manifest link, viewport (no pinch zoom, theme colour). |
| `page.tsx` | `/`: redirects to `/sign-in`, `/manager` or `/clock` depending on who's logged in. |
| `globals.css` | Graph-paper background, tabular numbers, focus ring, `.surface` (card) and `.eyebrow` (small caps label) classes, reduced-motion support. |
| `icon.svg` | App icon: navy square, white "P", green dot. Also used by the PWA manifest. |
| `sign-in/page.tsx` | Sign-in page + `signInAction`. See [[05 Authentication]]. |
| `sign-up/page.tsx` | Sign-up page + `signUpAction`. See [[05 Authentication]]. |
| `clock/page.tsx` | Employee screen. See [[06 Employee Clock]]. |
| `clock/actions.ts` | `clockInAction()`, `clockOutAction(punchId)` |
| `manager/page.tsx` | Manager dashboard. See [[07 Manager Dashboard & Export]]. |
| `manager/actions.ts` | `savePunchAction(id, clockIn, clockOut)`, which keeps the original times |
| `manager/export/route.ts` | `GET` → CSV download |

## `components/`

| File | Type | Purpose |
|------|------|---------|
| `name-pin-form.tsx` | client | **Shared** first/last/PIN form for sign-in *and* sign-up. Props: `action`, `pinLabel`, `pinHint?`, `submitLabel`, `pendingLabel`. Shows the server's error message. |
| `pin-input.tsx` | client | Four one-digit boxes: auto-advance, backspace goes back, arrow keys, and pasting "1234" fills all four. Numeric keypad on phones. |
| `clock-button.tsx` | client | The big green/red button. |
| `weekly-list.tsx` | server | This week's shifts + total. |
| `punches-table.tsx` | client | Manager table with inline editing. Helpers: `toTimeInput`, `mergeDateTime`. |
| `period-selector.tsx` | client | Pay period dropdown; updates `?period=` in the URL. |
| `brand-mark.tsx` | server | "Punch." logo text. |
| `sign-out-button.tsx` | client | Signs out and goes to `/sign-in`. |
| `ui/button.tsx` | — | Button with variants `default`, `ghost` and sizes `default`, `sm`, `lg`, `icon`. `asChild` lets a link look like a button. |
| `ui/input.tsx`, `ui/label.tsx` | — | Styled input and label. |
| `ui/select.tsx` | client | Radix dropdown (used by the period selector). |
| `ui/table.tsx` | — | Styled table parts. |

## `lib/`

### `auth.ts`
| Function | Purpose |
|----------|---------|
| `currentEmployee()` | The logged-in person's `employees` row, or `null`. **Use this for "who is this?"** |
| `isManager(role)` | `role === "manager"` |
| `displayName(p)` | "First Last", or "First" if there's no last name |
| `syntheticEmail(first, last, id)` | Hidden login email. **Don't change it casually.** |
| `pinToPassword(pin)` | `"punch-" + pin`. **Don't change it casually.** |
| `ilikeExact(value)` | Escapes `% _ \` for exact case-insensitive matching |

### `punches.ts`
- `loadPunchRows(period)`: the punches for a period with names and flags. Used by the dashboard and the CSV.
- `REVIEW_THRESHOLD_HOURS = 4`

### `pay-period.ts`
`getPayPeriod`, `currentPayPeriod`, `recentPayPeriods`, `payPeriodById`. See [[08 Pay Periods & Rules]].

### `format.ts`
`formatTime`, `formatDay`, `shiftHours`, `formatHours`, `startOfWeek`. See [[06 Employee Clock]].

### `csv.ts`
`punchesToCsv(rows)`: sorted, escaped, CRLF CSV. See [[07 Manager Dashboard & Export]].

### `types.ts`
TypeScript shapes: `Role`, `Employee`, `Punch`, `PunchRow` (a punch plus `employee_name`, `hours`, `needs_review`, `is_edited`).

### `utils.ts`
`cn(...)` merges Tailwind class names (clsx + tailwind-merge).

### `supabase/`
| File | Purpose |
|------|---------|
| `server.ts` | `createClient()` (as the user, RLS applies) and `createAdminClient()` (service role, **server-only**) |
| `client.ts` | Browser client (used only for sign-out) |
| `middleware.ts` | `updateSession()`: refreshes the cookie and applies the route guard |

## Root files

| File | Purpose |
|------|---------|
| `middleware.ts` | Runs `updateSession` on every request except static files |
| `tailwind.config.ts` | Colour palette (`paper`, `ink`, `card`, `good`, `bad`, `warn`), fonts, `pulse-soft` animation |
| `next.config.mjs` | `reactStrictMode: true` |
| `postcss.config.mjs` | Tailwind + autoprefixer |
| `tsconfig.json` | Strict TypeScript; `@/…` means the project root |
| `package.json` | Scripts `dev`, `build`, `start` |
| `.env.example` | Template for `.env.local` |
| `.gitignore` | Ignores env files, `node_modules`, `.next`, logs, OS/editor junk |
| `public/manifest.webmanifest` | PWA "Add to Home Screen" settings |
| `supabase/schema.sql` | Tables, indexes, `is_manager()` |
| `supabase/policies.sql` | RLS rules |

## Colour palette

| Token | Hex | Used for |
|-------|-----|----------|
| `paper` | `#F5F8FC` | Background |
| `ink` | `#1C3D5A` | Text, primary buttons |
| `ink-soft` / `ink-faint` | `#4A6B87` / `#8CA3B8` | Secondary text |
| `good` | `#2F9E44` | Clock In, logo dot |
| `bad` | `#E03131` | Clock Out, review flag, errors |
| `warn` | `#B8710A` | Edited flag |
