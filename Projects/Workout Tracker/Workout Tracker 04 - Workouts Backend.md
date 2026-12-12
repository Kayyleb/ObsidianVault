---
tags:
  - code/workout-tracker
aliases:
  - "04-workouts-backend"
---
# 04 · The Workouts Backend (`lib/workouts.js`)

This is the busiest file in the app and where the genuinely tricky logic lives:
the rotation, the atomic "finish workout" transaction, and the rest-day
backfill. Read [`03-data-model.md`](Workout%20Tracker%2003%20-%20Data%20Model.md) first — this file makes a
lot more sense once the document shapes are in your head.

Reminder: this is the only place (besides `account.js`) that touches Firestore.
Components call these functions; they never query directly.

---

## Two helpers everything depends on

**`uid()`** — returns `auth.currentUser.uid`, or **throws** if nobody's signed
in. Every query calls it. This is why a logged-out user can never accidentally
run an unscoped query: the call fails fast instead.

**`LocalDateString(d = new Date())`** — returns the date as `"YYYY-MM-DD"` **in
the user's local timezone**, not UTC. It does this by subtracting the timezone
offset before calling `toISOString()`:

```js
const TimeZoneOffset = d.getTimezoneOffset() * 60000; // minutes → ms
return new Date(d - TimeZoneOffset).toISOString().slice(0, 10);
```

Why it matters: a workout finished at 11pm Pacific should count as *that* day,
not tomorrow (which is what raw UTC would give). Every `localDate` field in the
database flows through this. If date handling ever looks off by a day, start
here.

---

## Routine CRUD (the easy half)

Straightforward wrappers over Firestore. Names are PascalCase here (a quirk of
this file — most other helpers are camelCase).

| Function | What it does |
|----------|--------------|
| `GetWorkouts()` | All of the user's templates, ordered by `order` asc. |
| `CreateWorkout(name, order, exercises)` | Adds a new template, returns the new doc **id**. |
| `UpdateWorkout(workoutId, patch)` | Patches `name` and/or `exercises`. |
| `DeleteWorkout(workoutId)` | Deletes the template. |

> **⚠️ The `query` shadowing trap.** Inside `GetWorkouts` the local variable is
> named `q`, not `query`, and there's a comment explaining why:
> naming it `query` would shadow the imported Firestore `query` function and
> break the very call you're trying to make. If you copy this pattern into a new
> function, keep calling the local `q`.

`CreateWorkout` returning the id is important: the Routines tab uses it to swap
the temporary client-side id for the real Firestore id right after creating
(see [`06`](Workout%20Tracker%2006%20-%20Routines%20and%20History.md)).

---

## The rotation

The app serves one workout per "today" and rotates through your routines. The
rotation state is two fields on the **user** doc:

```js
rotation: { cursor: <int>, workoutOrder: [<ids>] }  // workoutOrder optional
```

`cursor` is the current position; it advances by one each time you finish a
workout and **wraps back to 0** at the end. Note that in normal use the live
cursor is also mirrored in `App.jsx` local state — the Firestore copy is the
durable record, the React copy is what the UI reads turn-to-turn.

**`GetNextWorkout()`** reads `rotation` off the user doc, takes
`workoutOrder[cursor]`, and fetches that workout. (Note: the live app actually
picks today's workout in `App.jsx` via `workouts[cursor % workouts.length]`;
`GetNextWorkout` is the server-side equivalent and depends on `workoutOrder`
existing.)

---

## `completeSession()` — the heart of the app

This is the most important function to understand. When a user finishes a
workout it does **three writes atomically** in a single `writeBatch`, so they
either all land or none do — you can never end up with a saved session but an
un-advanced rotation, for example.

Signature: `completeSession(workout, exercises, durationSeconds)` where
`exercises` is the **session-shape** log (sets as arrays).

### Step 0 — resolve the rotation defensively

Before writing, it reads the user doc and figures out the cursor and how far it
can go:

```js
const rotation = userSnap.data()?.rotation || {};
const cursor = Number.isInteger(rotation.cursor) ? rotation.cursor : 0;
```

Older accounts may have no `rotation` field at all. Rather than crash, it
**treats a missing rotation/cursor as 0 and writes it back** (self-healing).

Then it needs `rotationLength` to know when to wrap. It prefers
`rotation.workoutOrder.length`, but if that's missing it **counts the user's
workouts** with a query — and guards with `|| 1` so it can *never divide by
zero*:

```js
rotationLength = (await getDocs(wq)).size || 1;
```

### The three batched writes

**1 — Save the session record.** A new doc in `sessions` with the full per-set
log, duration, `localDate`, and a `performedAt` server timestamp. This is the
permanent history entry; nothing here is lossy.

**2 — Advance the rotation.** `cursor = (cursor + 1) % rotationLength`, written
back with **`set(..., { merge: true })`**, *not* `update()`. This is deliberate
and commented: `update()` fails if the nested `rotation` field doesn't exist yet,
but `set`-with-merge *creates* it. So this same line both advances an existing
rotation and initializes a missing one.

**3 — Overwrite the template with what was just done.** This is the clever bit
and the source of the "edits carry to next time" feeling. The logged session
(arrays of sets) is **collapsed back into template shape**:

```js
const templateExercises = exercises.map((e) => {
  const last = e.sets[e.sets.length - 1] || { reps: 0, weight: 0 };
  return {
    id: e.id || cryptoId(),
    name: e.name,
    sets: e.sets.length,   // count of sets you did
    reps: last.reps,       // reps/weight from your LAST (top) set
    weight: last.weight,
  };
});
```

So if you benched 3 sets and your last was 8 reps @ 140, the template becomes
`{ sets: 3, reps: 8, weight: 140 }` and next time it's prefilled with those
numbers. **Only the template summary collapses** — the full per-set detail is
safe in the session record from step 1.

> **Why `id` is carried all the way through.** The whole point of step 3 is to
> overwrite the *matching* template exercises. The `id` is preserved from
> template → expanded log → cleaned log → here precisely so the right exercise
> gets updated. `cryptoId()` is a tiny fallback for any exercise that somehow
> arrives without one.

### Mental model

```
        START (Today.start)                FINISH (completeSession)
template ──────────────────► session log ──────────────────────► template'
{sets:3, reps:10, w:135}    [{10,135},{9,135},     collapse to    {sets:3, reps:8, w:140}
   (expand to 3 rows)        {8,140}]              last set
                                  │
                                  └──────────► saved verbatim in `sessions`
```

---

## Rest days

**`logRestDay()`** — user explicitly taps "rest day": writes a `restDays` doc
for today with `auto: false`.

**`backfillRestDays()`** — the catch-up routine, run once on app open from
`AuthContext` (see [`02`](Workout%20Tracker%2002%20-%20Auth%20and%20Context.md)). Purpose: fill any *past* day
that has neither a session nor a rest record with an automatic rest day, so the
calendar has no holes.

How it works:

1. Pull every `localDate` from both `sessions` and `restDays` (in parallel via
   `Promise.all`) into one `Set` of "accounted-for" days.
2. If that set is empty, it's a brand-new user → nothing to backfill, return.
3. Walk day-by-day from the **earliest** logged date up to (but not including)
   today. For every gap, batch a `restDays` doc with `auto: true`.
4. Commit the batch.

The loop bound is the subtle part: `LocalDateString(d) < today` and stepping
`d.setDate(d.getDate() + 1)`. It stops *before* today, because today isn't a gap
yet — the user might still work out. And it only writes days not already in the
set, so re-running is safe (idempotent for past gaps).

---

## History reads

**`getAllSessions()`** — every session for the user, `performedAt` desc. Powers
the History tab.

**`getSessionsForWorkout(workoutId)`** — sessions for one specific template,
newest first. Intended for a per-routine progress view (e.g. "Push Day over
time"). Both require the `(ownerId, performedAt)` composite index.

**`getPrefillExercises(workoutId, template)`** — returns starting exercises for a
session: if there's a prior session for this workout, it carries those exercises
forward (stripping superset grouping, which resets each session); otherwise it
falls back to the template's exercises with empty `sets`. Note: the current
Today flow prefills from the *template* directly (which `completeSession` keeps
fresh), so this function is the alternative "prefill from last session" path.

---

## Quick reference

| Function | Reads/Writes | Notes |
|----------|--------------|-------|
| `LocalDateString(d?)` | — | Timezone-aware `YYYY-MM-DD`. |
| `uid()` | — | Throws if signed out. |
| `GetWorkouts()` | read `workouts` | Ordered by `order`. |
| `CreateWorkout(...)` | write `workouts` | Returns new id. |
| `UpdateWorkout(id, patch)` | write `workouts` | Partial update. |
| `DeleteWorkout(id)` | delete `workouts` | |
| `GetNextWorkout()` | read `users`,`workouts` | Needs `workoutOrder`. |
| `getPrefillExercises(...)` | read `sessions` | Carry-forward or template fallback. |
| `completeSession(...)` | batch: `sessions`+`users`+`workouts` | **Atomic.** The big one. |
| `logRestDay()` | write `restDays` | `auto:false`. |
| `backfillRestDays()` | read both, batch `restDays` | Idempotent, non-blocking. |
| `getAllSessions()` | read `sessions` | History tab. |
| `getSessionsForWorkout(id)` | read `sessions` | Per-routine progress. |

---
### Related
- **Hub:** [[Personalized Workout Tracker]] · **Docs home:** [[Workout Tracker]]
- **Previous:** [[Workout Tracker 03 - Data Model]] · **Next:** [[Workout Tracker 05 - Today Flow]]
