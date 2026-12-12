---
tags:
  - code/workout-tracker
aliases:
  - "05-today-flow"
---
# 05 · The Today Flow (the three-phase workout)

The Today tab is the most complex part of the UI. It's a small state machine
with three phases, and `Today.jsx` is the orchestrator that owns everything the
phases share. Worth understanding well — it's where the most state and the
trickiest effects live.

Files: `Today.jsx`, `TodayPreview.jsx`, `TodayActive.jsx`, `TodayDone.jsx`
(plus `ExerciseRow.jsx`, shared with Routines).

---

## The state machine

```
   preview ──onStart──► active ──onFinish──► done ──onReset──► preview
   (review/edit)        (log sets,           (summary)        (back to start)
                         timer running)
```

`phase` is a string in `Today.jsx`: `"preview" | "active" | "done"`. Each phase
renders a different child component. Transitions are the only way phase changes,
and each transition does a bit of setup:

- **`start()`** (preview→active): expands the template into a per-set log, resets
  the timer, unpauses, sets phase active.
- **`finish()`** (active→done): stops the timer, saves the session, advances the
  rotation, sets phase done.
- **`onReset`** (done→preview): zeroes the timer, back to preview.

---

## Why `Today.jsx` owns the shared state

The three phase-components are dumb-ish; `Today` holds anything that must survive
*across* a phase boundary:

| State | Why it's here, not in a child |
|-------|------------------------------|
| `phase` | It *is* the machine. |
| `exercises` | Template-shape, editable. Edited in **preview**, read by **start** to build the log. Lifted here so preview edits survive into active. |
| `log` | Session-shape per-set data. Built at start, edited live in active, saved at finish. |
| `elapsed` / `paused` | The timer. Must keep ticking regardless of which child is mounted. |
| `lastDuration` | Snapshotted at finish so **done** can display it after the timer's gone. |
| `saving` | Disables the finish button mid-save. |

If any of these lived inside a phase component, it'd be destroyed when that
component unmounts on the phase switch. That's the whole reason they're lifted.

---

## Two effects worth understanding

**Prefill on workout change:**

```js
useEffect(() => {
  if (workout) setExercises(structuredClone(workout.exercises));
}, [workout?.id]);
```

When the day's workout changes (different `id`), copy its exercises into local
editable state. **`structuredClone` is load-bearing** — without a deep copy,
editing a set in preview would mutate the shared `workouts` array up in
`App.jsx` and leak edits everywhere. The dependency is `workout?.id` (not
`workout`) so it only re-runs when the *identity* of the workout changes, not on
every re-render that hands down a new object reference.

**The pausable timer:**

```js
useEffect(() => {
  if (phase === "active" && !paused) {
    timerRef.current = setInterval(() => setElapsed((e) => e + 1), 1000);
    return () => clearInterval(timerRef.current);
  }
}, [phase, paused]);
```

The interval exists *only* while active **and** not paused. Because `paused` is
in the dependency array, toggling pause tears down the interval (cleanup
function) and toggling back sets up a fresh one. That's how pause works without
any manual start/stop bookkeeping — the effect's lifecycle *is* the timer's
on/off switch. `setElapsed((e) => e + 1)` uses the functional updater so it never
goes stale on the closed-over value.

---

## Phase 1 — `TodayPreview`

Review and tweak today's workout before starting. It receives `exercises` and
`setExercises` from the parent (lifted, per above) and offers edit / add / remove
on the exercise list, then a **Start workout** button. Each exercise is rendered
with the shared `ExerciseRow`. New exercises get a client-side `uid()`.

The hint text — "Edits carry to next time" — is true because of
`completeSession`'s template-overwrite (see [`04`](Workout%20Tracker%2004%20-%20Workouts%20Backend.md)).

---

## Phase 2 — `TodayActive` (the dense one)

Live logging. On top of editing reps/weight per set, it layers three features,
each with its own local state:

**1 — Per-set "done" checkmarks.** `done` is an object keyed by
`"exIdx-setIdx"`. Tapping the ✓ toggles a key in/out; the card header shows
`doneCount / total`. Purely visual progress tracking — **this state is not saved
to Firestore.** It's a within-session aid that vanishes when you finish.

**2 — Collapsible exercise cards.** `open` is a `Set` of expanded exercise
indices, initialized to `new Set([0])` so the first exercise starts open. Tapping
a header adds/removes its index.

**3 — Pause/resume timer.** The timer bar is tappable; it calls `onTogglePause`
up in the parent (the parent owns `paused` because the *effect* that runs the
timer lives there). The dot/label reflect paused state.

Editing helpers all operate on `log` immutably, matching exercises **by `e.id`**
(not array index — ids are stable, indices shift when you add/remove):

- `editSet(exId, setIdx, key, val)` — change one field of one set; coerces to
  `Number(val) || 0`.
- `addSet(exId)` — appends a copy of the last set (sensible default = repeat your
  last).
- `removeSet(exId, setIdx)` — removes a set, but **guards `length > 1`** so an
  exercise can't drop to zero sets.
- `toggleSuperset(exId)` — flips `supersetGroup` between `null` and `"A"`.

> **Why edit by id, not index:** sets and exercises get added and removed mid
> workout, so positions are unstable. The `id` is the reliable handle. This
> mirrors the same choice in Routines and the template-overwrite logic.

Finishing calls `onFinish` → parent's `finish()`, which cleans the log down to
`{ id, name, supersetGroup, sets }` (keeping `id` for the template match) and
hands it to `completeSession`. If the save throws, it `alert`s the user and stays
on the active phase so nothing is lost — they can retry.

---

## Phase 3 — `TodayDone`

A pure summary screen: a check mark, "<name> complete," the time in gym
(`fmtTime(duration)` from the snapshotted `lastDuration`), and a **Back to
today** button that calls `onReset`. No logic, no state — just a confirmation.

---

## How it connects back to `App.jsx`

`Today` gets `workout` (today's pick) and `onComplete` from `App`. On finish,
after `completeSession` succeeds, `onComplete({ ...workout })` runs in `App`,
which updates the local `workouts` copy and **increments `cursor`** — so the
rotation only advances when a workout is actually completed, never just from
opening the tab. The Firestore cursor was already advanced inside
`completeSession`; this keeps the in-memory copy in step.

---
### Related
- **Hub:** [[Personalized Workout Tracker]] · **Docs home:** [[Workout Tracker]]
- **Previous:** [[Workout Tracker 04 - Workouts Backend]] · **Next:** [[Workout Tracker 06 - Routines and History]]
