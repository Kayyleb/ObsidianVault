---
tags:
  - code/workout-tracker
aliases:
  - "03-data-model"
---
# 03 · Data Model

There's no TypeScript and no schema file, so **this document is the schema.**
If you change a document shape in `lib/workouts.js` or `lib/account.js`, update
this file in the same commit.

Four Firestore collections: `users`, `workouts`, `sessions`, `restDays`.

---

## Ownership & isolation

Every workout/session/rest-day document carries an `ownerId` equal to the
creating user's `auth.uid`. Every query in `workouts.js` filters
`where("ownerId", "==", uid())`. That's how one user's data stays separate from
another's. The `uid()` helper throws if nobody's signed in, so a query can never
accidentally run unscoped.

> **This is application-level isolation, not security.** It keeps users from
> *seeing* each other's data through the app, but the real enforcement must live
> in **Firestore Security Rules** on the server. If rules aren't configured to
> check `ownerId`, the isolation is only as trustworthy as the client. See the
> security note in [`08-gotchas-and-maintenance.md`](Workout%20Tracker%2008%20-%20Gotchas%20and%20Maintenance.md).

---

## `users/{uid}`

One doc per account. The doc id **is** the Firebase Auth uid.

```js
{
  email:     "sam@example.com",
  username:  "sam",
  createdAt: <serverTimestamp>,

  // Added/maintained by the rotation logic, NOT at signup.
  // May be absent on older accounts — code treats missing as cursor 0.
  rotation: {
    cursor: 2,                       // index into the rotation, wraps around
    workoutOrder: ["id1","id2",...]  // OPTIONAL ordered list of workout ids
  }
}
```

Notes:

- `createAccount` writes `email`, `username`, `createdAt`. **It does not create
  `rotation`** — that appears later, the first time `completeSession` runs,
  which self-heals the field via `set(..., { merge: true })`.
- `rotation.workoutOrder` is optional. When it's missing, `completeSession`
  falls back to *counting* the user's workouts to know how far the cursor can go
  before wrapping. See [`04`](Workout%20Tracker%2004%20-%20Workouts%20Backend.md) for the wrap logic.
- The `username` here is kept in sync with the Auth `displayName` (see
  [`02`](Workout%20Tracker%2002%20-%20Auth%20and%20Context.md)).

---

## `workouts/{autoId}` — routine templates

A reusable plan. "Push Day," "Legs," etc. This is the *template*, not a record
of a specific day.

```js
{
  ownerId:   "<uid>",
  name:      "Push Day",
  order:     0,                  // sort position in the Routines list
  createdAt: <serverTimestamp>,
  exercises: [
    {
      id:     "k3f9a2x",         // client-generated (uid()) or cryptoId()
      name:   "Bench Press",
      sets:   3,                 // PLAN shape: a count
      reps:   10,                // target reps
      weight: 135                // target weight (lb)
    },
    ...
  ]
}
```

**The critical thing about `exercises` here:** in a *template*, `sets` is a
**number** (how many sets to do). Compare this to the session shape below, where
`sets` is an **array**. Same field name, different shape, depending on which
collection you're in. This trips everyone up at least once — see the "two shapes
of `sets`" section below.

- `order` controls display order in Routines (`GetWorkouts` sorts by it). New
  routines append at `order = workouts.length`.
- Each exercise has a stable `id`. It matters: when a session is saved, the
  template is overwritten by matching exercises **by `id`** (see
  [`04`](Workout%20Tracker%2004%20-%20Workouts%20Backend.md)). Lose the id and the carry-forward breaks.

---

## `sessions/{autoId}` — completed workouts

An immutable record of one workout you actually performed. This powers the
History tab and the per-set prefill.

```js
{
  ownerId:         "<uid>",
  workoutId:       "<workouts doc id>",   // which template this came from
  workoutName:     "Push Day",            // denormalized so history needs no join
  localDate:       "2026-06-01",          // user's local day, "YYYY-MM-DD"
  performedAt:     <serverTimestamp>,     // for ordering newest-first
  durationSeconds: 2730,                  // time in gym
  exercises: [
    {
      name:          "Bench Press",
      supersetGroup: null,                // or a group key like "A"
      sets: [                             // SESSION shape: an ARRAY, one per set
        { reps: 10, weight: 135 },
        { reps: 9,  weight: 135 },
        { reps: 8,  weight: 140 }
      ]
    },
    ...
  ]
}
```

- `workoutName` is **denormalized** (copied in, not looked up). History can
  render without fetching the workout doc — and the record stays accurate even
  if you later rename or delete the template.
- `localDate` is computed in the user's timezone (see `LocalDateString` in
  [`04`](Workout%20Tracker%2004%20-%20Workouts%20Backend.md)), so "what day was this" matches what the user
  experienced, not UTC.
- `performedAt` is the server timestamp used for `orderBy(..., "desc")`. A
  composite index on `(ownerId, performedAt)` is required — Firestore will hand
  you a one-click link to create it the first time History loads.

---

## `restDays/{autoId}` — rest records

One doc per day the user didn't (or chose not to) work out. Used to keep a
continuous calendar with no gaps.

```js
{
  ownerId:   "<uid>",
  localDate: "2026-06-02",   // "YYYY-MM-DD"
  auto:      true,           // true = backfilled by the system; false = user tapped "rest day"
  createdAt: <serverTimestamp>
}
```

- `auto: false` → the user *deliberately* logged a rest day (`logRestDay`).
- `auto: true` → the system filled a past gap during `backfillRestDays`.
  The distinction lets you tell intentional rest from "just didn't open the app."

---

## The two shapes of `sets` (read this twice)

The same exercise concept exists in two forms, and `sets` means something
different in each:

| | Template (`workouts`) | Session (`sessions`) |
|---|---|---|
| `sets` | a **number** — how many to do | an **array** — one `{reps, weight}` per set actually done |
| `reps` | target reps (single number) | lives inside each array entry |
| `weight`| target weight (single number) | lives inside each array entry |
| Purpose | the plan for next time | the record of what happened |

The conversions between them happen in exactly two places, both worth knowing:

- **Template → session (expand):** when you start a workout, `Today.start()`
  turns `{ sets: 3, reps: 10, weight: 135 }` into 3 array rows of
  `{ reps: 10, weight: 135 }`.
- **Session → template (collapse):** when you finish, `completeSession` collapses
  the logged array back to `{ sets: <count>, reps, weight }`, taking reps/weight
  from the **last** set (your top working set). Full per-set detail survives in
  the session record; only the template summary collapses.

Keep this table in mind whenever you read code that touches `exercises` — always
ask "am I in template-shape or session-shape right now?"

---
### Related
- **Hub:** [[Personalized Workout Tracker]] · **Docs home:** [[Workout Tracker]]
- **Previous:** [[Workout Tracker 02 - Auth and Context]] · **Next:** [[Workout Tracker 04 - Workouts Backend]]
