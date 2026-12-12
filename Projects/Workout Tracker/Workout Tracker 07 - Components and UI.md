---
tags:
  - code/workout-tracker
aliases:
  - "07-components-and-ui"
---
# 07 · Components & UI

The shared building blocks, the app shell, and the styling conventions. Nothing
here is complex — the value is in knowing what already exists so you reuse it
instead of rebuilding it.

---

## The shell (`Layout.jsx`)

Three exported components that frame every screen:

**`Shell`** — the outer wrapper. Renders a centered, phone-width frame and
**injects `globalCss` once** via an inline `<style>` tag. Everything in the app
renders inside `Shell` (it's wrapped around each branch in `App.jsx`). This is
where the global font/reset comes from at runtime.

**`Header`** — top bar: brand ("ZENITH"), a greeting (`Hey, {user.username}`),
and a Sign out button wired to `onLogout`. Reads `user.username` — the field
kept in sync with the auth displayName (see [`02`](Workout%20Tracker%2002%20-%20Auth%20and%20Context.md)).

**`Nav`** — the tab switcher. A list of `[key, label]` pairs for `today`,
`history`, `routines`. Clicking calls `setTab`; the active tab gets
`s.navBtnActive` merged onto its style. This *is* the app's "router" — there's no
URL routing (see [`01`](Workout%20Tracker%2001%20-%20Architecture.md)).

> Heads up: `Header` shows the brand "ZENITH" while `Auth.jsx` shows "TRACKER".
> If you're rebranding, both strings need changing — they're hardcoded in two
> places.

---

## Shared primitives (`primitives.jsx`)

Small reusable inputs and layout atoms. Reach for these before writing raw
`<input>`s:

| Component | Use |
|-----------|-----|
| `Field` | Labeled text/email/password input. `type` defaults to `"text"`. Calls `onChange(value)` with the raw string. |
| `NumField` | Compact numeric input for sets/reps/weight. **Coerces to `Number`** before calling `onChange` — so consumers get a number, not a string. |
| `SectionTitle` | The eyebrow + heading pairing at the top of each screen (`<SectionTitle eyebrow="Today">Push Day</SectionTitle>`). |
| `Empty` | Centered placeholder text for empty/loading states. |

The `Field` vs `NumField` distinction matters: `NumField` does the
string→number coercion for you, which is why numeric edits elsewhere can assume
numbers. If you add a numeric input, prefer `NumField` so the coercion stays
consistent.

---

## `ExerciseRow.jsx` — the shared exercise editor

One editable exercise: a name input plus `NumField`s for sets/reps/weight and a
remove button. **It's used in two places** — the Today preview and the Routines
editor — which is exactly why it's a standalone component. Both screens pass
`onEdit(id, key, value)` and `onRemove(id)` handlers; the row itself is stateless
and doesn't know or care which screen it's in.

Because it edits by `id` (passing the exercise's id back up), it slots into the
id-based immutable update pattern used everywhere else (see
[`05`](Workout%20Tracker%2005%20-%20Today%20Flow.md) and [`06`](Workout%20Tracker%2006%20-%20Routines%20and%20History.md)).

---

## Helpers (`helpers.js`)

Two tiny pure functions, shared app-wide:

- **`fmtTime(seconds)` → `"MM:SS"`** — zero-padded. Used by the timer
  (TodayActive), the completion screen (TodayDone), and history durations.
- **`uid()` → short random string** — a quick client-side id for new
  exercises/routines *before* they're persisted. Note this is the **same
  algorithm** as `cryptoId()` in `workouts.js` (`Math.random().toString(36)`),
  just living in two places. Not a real UUID — fine for local keys, not for
  anything requiring guaranteed uniqueness.

---

## Styling: the `s` object and `globalCss`

**Important:** `styles.js` wasn't in the uploaded files, but every component
imports `s` from `../ui/styles` (and `Layout` imports `globalCss`). Here's what
to know about it:

- **`s` is a plain object of inline-style objects** — `s.routineCard`,
  `s.primaryBtn`, `s.numRow`, `s.timerBar`, etc. Components apply them as
  `style={s.whatever}` and merge for variants:
  `style={{ ...s.navBtn, ...(active ? s.navBtnActive : {}) }}`. This merge-on-
  active pattern recurs throughout (Nav, the auth toggle, done checkmarks).
- **`globalCss` is a string** of CSS injected once by `Shell`. It holds the
  font, reset, and anything that can't be expressed as inline styles.
- **This is the app's design system.** There's no CSS-in-JS library and no
  Tailwind in the app components — just this object. If you're restyling, you're
  almost always editing `styles.js`.

A few one-off inline styles do appear directly in components (e.g. the error text
color in `Auth.jsx`, the loading color in `App.jsx`, the done-checkmark green in
`TodayActive`). Those are deliberate local exceptions, not the norm.

### The other CSS files (`index.css`, `App.css`)

These are **mostly Vite starter-template leftovers** and are largely unused by
the app:

- **`index.css`** — defines the `:root` design tokens (CSS custom properties:
  `--text`, `--bg`, `--accent`, fonts, a dark-mode block via
  `prefers-color-scheme`) and base element styles. Some of this (the tokens,
  base resets) may still apply globally; the `#root { width: 1126px }` desktop
  layout, however, is template scaffolding that the phone-width `Shell` frame
  overrides in practice.
- **`App.css`** — pure Vite starter leftovers (`.hero`, `.vite`, `.logo`,
  `#next-steps`…). **None of these classes are referenced by the app components.**
  Safe to treat as dead code; could be deleted in a cleanup.

> If you're hunting for where a style comes from, check `styles.js` (`s.*` and
> `globalCss`) **first** — that's the live system. `index.css`/`App.css` are
> mostly inherited noise.

---

## `main.jsx` — the entry point

The smallest file with the most leverage. It mounts the app and establishes the
provider hierarchy:

```jsx
createRoot(...).render(
  <StrictMode>
    <AuthProvider>      {/* must wrap App so useAuth() works everywhere */}
      <App />
    </AuthProvider>
  </StrictMode>
);
```

Two things: `AuthProvider` wraps `App` so every component can call `useAuth()`,
and `StrictMode` is on — which intentionally **double-invokes effects in dev**.
That's relevant for the timer and subscriptions: if something runs twice in
development but once in production, StrictMode is usually why. It's a feature
(it surfaces missing cleanup), not a bug.

---
### Related
- **Hub:** [[Personalized Workout Tracker]] · **Docs home:** [[Workout Tracker]]
- **Previous:** [[Workout Tracker 06 - Routines and History]] · **Next:** [[Workout Tracker 08 - Gotchas and Maintenance]]
