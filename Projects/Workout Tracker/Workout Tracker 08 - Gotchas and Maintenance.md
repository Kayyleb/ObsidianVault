---
tags:
  - code/workout-tracker
aliases:
  - "08-gotchas-and-maintenance"
---
# 08 · Gotchas & Maintenance

The landmines, the recurring patterns, and recipes for common changes. Skim this
before shipping anything — most of these are things that won't show up until they
bite you.

---

## Landmines (the non-obvious traps)

**1 — `query` variable shadowing.** In `workouts.js`, never name a local
variable `query` — it shadows the imported Firestore `query` function and breaks
the call. The code names it `q` and comments on it. Follow suit in any new query
function.

**2 — Two shapes of `sets`.** Template `sets` is a **number**; session `sets` is
an **array**. Same field, different collection, different shape. Always know
which one you're holding. Full table in [`03`](Workout%20Tracker%2003%20-%20Data%20Model.md).

**3 — `structuredClone` before editing shared state.** Both `Today` (prefill
effect) and `Routines` (`makeUpdater`) deep-clone before mutating, because the
objects come from the shared `workouts` array in `App.jsx`. Skip the clone and
edits leak across screens, or worse, mutate state React thinks is unchanged.

**4 — Edit by `id`, never by array index.** Sets and exercises get added/removed
mid-flow, so indices shift. Every editing helper matches on `id`. The `id` is
carried template → log → cleaned → template-overwrite precisely so things line
up. (The `done` checkmarks in TodayActive are the one exception — they key by
index because they're throwaway and never persisted.)

**5 — `set(merge:true)` vs `update()` for the rotation.** `completeSession` uses
`set(..., {merge:true})` to advance the cursor because `update()` throws on a
nonexistent nested field. This is what lets the rotation self-initialize on older
accounts. Don't "simplify" it to `update()`.

**6 — Composite indexes are required, not optional.** Any query combining
`where("ownerId", ...)` with `orderBy(...)` needs a Firestore composite index.
The first run errors in the console with a one-click creation link. Affects
`GetWorkouts`, `getAllSessions`, `getSessionsForWorkout`. Expected setup step per
environment, not a bug.

**7 — Timezone-correct dates only via `LocalDateString`.** Don't build
`YYYY-MM-DD` strings any other way, or you'll get UTC off-by-one-day errors.
Everything date-keyed (sessions, rest days) must go through it.

**8 — Brand name is hardcoded twice.** "ZENITH" in `Layout.jsx`, "TRACKER" in
`Auth.jsx`. They already disagree. Change both when rebranding.

---

## Data staleness (the one architectural soft spot)

There's no data-fetching library, so there's **no caching and no automatic
refetch.** Consequences to keep in mind:

- `App.jsx` loads `workouts` once when the user logs in. Routines edits update the
  *local* copy optimistically, so they stay in sync within a session. But if the
  same account is open in two tabs/devices, one won't see the other's changes
  until reload.
- History fetches once on mount. Finish a workout, switch to History — if History
  was already mounted, it won't show the new session without a remount. (Switching
  tabs unmounts/remounts in this tab-switch setup, so in practice it usually
  refetches — but don't rely on it if you change the navigation model.)

If this becomes a real problem, the clean fix is a data layer like React Query
(keyed by `ownerId`) rather than hand-rolled refetch logic.

---

## Security: client isolation is not server security

Every query filters by `ownerId`, which keeps users from seeing each other's data
*through the app*. **This is not access control.** A determined client can issue
any query it wants. The actual enforcement must live in **Firestore Security
Rules** that verify `request.auth.uid == resource.data.ownerId` on every
read/write. If those rules aren't in place, the per-user isolation is honor-system
only. Treat configuring them as a release requirement, and verify them whenever
you add a collection.

Also: `firebase.js` reads config from `VITE_FIREBASE_*` env vars. The Firebase
web API key is *not* a secret (it's shipped to the browser by design), but it
still belongs in env config, not hardcoded — and your security rules, not the
key, are what protect the data.

---

## Common tasks (recipes)

### Add a field to a routine template
1. Update the document shape in [`03-data-model.md`](Workout%20Tracker%2003%20-%20Data%20Model.md) (it's the
   schema).
2. Add the input to `RoutineCard`/`ExerciseRow` using `Field`/`NumField`.
3. It'll flow through `makeUpdater` → `UpdateWorkout` automatically (the patch
   sends `name` + `exercises`; widen it if your field is top-level).
4. If `completeSession`'s template-overwrite should preserve it, add it to the
   `templateExercises` mapping in `workouts.js` — otherwise the next finish will
   drop it.

### Add a new backend query
1. Write it in `workouts.js`, scoped with `where("ownerId", "==", uid())`.
2. Name the query variable `q`, not `query`.
3. If it combines `where` + `orderBy`, expect an index prompt on first run —
   click the link.
4. Call it from the component; **never** query Firestore from a component
   directly.

### Add a new tab
1. Build the screen component.
2. Add a `[key, label]` entry to the `tabs` array in `Layout.jsx`'s `Nav`.
3. Add a `{tab === "key" && <YourScreen/>}` branch in `App.jsx`.
4. If it needs shared data (workouts/cursor), read it from `App`'s state and pass
   as props; if it needs its own data, fetch in a `useEffect` with the `null`/`[]`
   loading pattern from `History`.

### Add a sensitive auth operation (change email, etc.)
Re-authenticate first. Copy the pattern from `changePassword`/`deleteAccount` in
`account.js` — call the private `reauthenticate(currentPassword)` before the
sensitive Firebase call, or you'll hit `auth/requires-recent-login`.

### Handle a new auth error nicely
Add a `case` to `prettyError()` in `Auth.jsx` mapping the Firebase code to a
friendly sentence.

---

## Conventions cheat-sheet

- **Data access only through `lib/`.** Components never import `firebase/*`.
- **`uid()` guards every query** — it throws when signed out, so unscoped queries
  can't happen.
- **Optimistic local update, then persist** (debounced where it's high-frequency,
  like routine edits).
- **Immutable updates, matched by `id`.**
- **`null` = loading, `[]` = empty** for fetched lists.
- **Deep-clone shared state before editing.**
- **Errors:** `console.error` + fail to a safe empty state; `alert` only for
  actions the user must know failed (saving a session).
- **Naming quirk:** routine CRUD is PascalCase (`GetWorkouts`), most other
  helpers are camelCase (`getAllSessions`, `completeSession`). Cosmetic, but be
  aware when grepping.

---

## File-by-file index

| File | Role | Deep-dive |
|------|------|-----------|
| `main.jsx` | Entry, provider hierarchy | [07](Workout%20Tracker%2007%20-%20Components%20and%20UI.md) |
| `App.jsx` | Shell, tab routing, owns workouts+cursor | [01](Workout%20Tracker%2001%20-%20Architecture.md) |
| `context/AuthContext.jsx` | Global auth state | [02](Workout%20Tracker%2002%20-%20Auth%20and%20Context.md) |
| `lib/firebase.js` | Firebase init | [02](Workout%20Tracker%2002%20-%20Auth%20and%20Context.md) |
| `lib/account.js` | Auth + profile service | [02](Workout%20Tracker%2002%20-%20Auth%20and%20Context.md) |
| `lib/workouts.js` | Workouts/sessions/rest-days, rotation | [04](Workout%20Tracker%2004%20-%20Workouts%20Backend.md) |
| `components/auth/Auth.jsx` | Login/signup form | [02](Workout%20Tracker%2002%20-%20Auth%20and%20Context.md) |
| `components/layout/Layout.jsx` | Shell, Header, Nav | [07](Workout%20Tracker%2007%20-%20Components%20and%20UI.md) |
| `components/workout/Today.jsx` | Three-phase orchestrator | [05](Workout%20Tracker%2005%20-%20Today%20Flow.md) |
| `components/workout/TodayPreview.jsx` | Phase 1 | [05](Workout%20Tracker%2005%20-%20Today%20Flow.md) |
| `components/workout/TodayActive.jsx` | Phase 2 (live logging) | [05](Workout%20Tracker%2005%20-%20Today%20Flow.md) |
| `components/workout/TodayDone.jsx` | Phase 3 | [05](Workout%20Tracker%2005%20-%20Today%20Flow.md) |
| `components/workout/ExerciseRow.jsx` | Shared exercise editor | [07](Workout%20Tracker%2007%20-%20Components%20and%20UI.md) |
| `components/routines/Routines.jsx` | Routines tab | [06](Workout%20Tracker%2006%20-%20Routines%20and%20History.md) |
| `components/routines/RoutineCard.jsx` | One routine card | [06](Workout%20Tracker%2006%20-%20Routines%20and%20History.md) |
| `components/history/History.jsx` | History tab | [06](Workout%20Tracker%2006%20-%20Routines%20and%20History.md) |
| `components/ui/primitives.jsx` | Field, NumField, SectionTitle, Empty | [07](Workout%20Tracker%2007%20-%20Components%20and%20UI.md) |
| `components/ui/helpers.js` | fmtTime, uid | [07](Workout%20Tracker%2007%20-%20Components%20and%20UI.md) |
| `components/ui/styles.js` (*) | `s` object + globalCss design system | [07](Workout%20Tracker%2007%20-%20Components%20and%20UI.md) |
| `index.css`, `App.css` | Mostly Vite starter leftovers | [07](Workout%20Tracker%2007%20-%20Components%20and%20UI.md) |

(*) referenced everywhere but not in the uploaded set.

---
### Related
- **Hub:** [[Personalized Workout Tracker]] · **Docs home:** [[Workout Tracker]]
- **Previous:** [[Workout Tracker 07 - Components and UI]]
