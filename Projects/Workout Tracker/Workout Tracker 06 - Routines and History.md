---
tags:
  - code/workout-tracker
aliases:
  - "06-routines-and-history"
---
# 06 · Routines & History

The two simpler tabs. Routines is interesting for its **debounced saving** and
**optimistic updates**; History is mostly read-and-display with a couple of neat
formatting helpers.

---

## Routines (`Routines.jsx` + `RoutineCard.jsx`)

The templates editor: list your routines, expand one at a time, add/edit/delete,
and persist all of it to Firestore.

### Owned vs. passed-down state

`Routines` does **not** own the workouts list — `workouts` and `setWorkouts` are
passed in from `App.jsx`. That's deliberate: the Today tab needs to see the same
data, so the single copy lives in the shell (see [`01`](Workout%20Tracker%2001%20-%20Architecture.md)).
What Routines owns locally:

- `openId` — which routine card is expanded (one at a time).
- `saveTimers` — a `useRef` mapping `workoutId → setTimeout handle`, for
  debouncing. A ref (not state) because changing it shouldn't trigger a
  re-render.

### The three operations

**Add (`addRoutine`)** — note the id swap:

```js
const newId = await CreateWorkout(name, order, exercises); // real Firestore id
setWorkouts((ws) => [...ws, { id: newId, ...blank }]);
setOpenId(newId);
```

It creates the doc, gets the **real** Firestore id back, and only then adds it to
local state with that id. New routines append at `order = workouts.length` so
they sort to the end.

**Edit (`makeUpdater`)** — this is the clever part: **optimistic UI +
debounced write.**

```js
const makeUpdater = (workoutId) => (fn) => {
  setWorkouts((ws) => {
    const next = ws.map((x) => x.id === workoutId ? fn(structuredClone(x)) : x);
    const updated = next.find((x) => x.id === workoutId);
    if (updated) {
      clearTimeout(saveTimers.current[workoutId]);
      saveTimers.current[workoutId] = setTimeout(() => {
        UpdateWorkout(workoutId, { name: updated.name, exercises: updated.exercises })
          .catch(...);
      }, 600);
    }
    return next;
  });
};
```

What's happening, in order:

1. **Update local state immediately** so typing feels instant (optimistic — the
   UI doesn't wait for the server).
2. **`structuredClone(x)`** before applying the change, so the updater function
   can mutate freely without touching the previous state object (immutability).
3. **Debounce the Firestore write**: clear any pending timer for this workout and
   set a new 600ms one. So a flurry of keystrokes results in **one** write 600ms
   after you stop typing, not one per character. The per-workout timer map means
   editing two routines doesn't cancel each other's saves.

`makeUpdater(w.id)` returns a function shaped exactly like a `setState` updater,
which is why `RoutineCard` can call `update((x) => ({ ...x, name: v }))`
naturally.

**Delete (`removeRoutine`)** — calls `DeleteWorkout`, then drops it from local
state, then clears `openId` if it was the open one. Server first, then local —
if the delete fails, local state isn't wrongly emptied.

### `RoutineCard.jsx`

A presentational, collapsible card for one template. The header shows name +
exercise count and toggles open. The body has:

- a `Field` to edit the name → `update((x) => ({ ...x, name: v }))`
- an `ExerciseRow` per exercise (shared component — see [`07`](Workout%20Tracker%2007%20-%20Components%20and%20UI.md))
  wired to edit/remove handlers that patch `x.exercises` immutably by `id`
- **+ Add exercise** → appends a new exercise with a client `uid()` and sensible
  defaults (`sets: 3, reps: 10, weight: 0`)
- **Delete routine** → `onDelete`

Every mutation goes through the single `update` prop, so all of them ride the
same optimistic-write-then-debounce path. The card itself knows nothing about
Firestore.

---

## History (`History.jsx`)

Read-only list of completed sessions, newest first. Tap a card to expand and see
what you logged that day.

### Loading pattern (and the `null` sentinel)

```js
const [sessions, setSessions] = useState(null); // null = still loading
useEffect(() => {
  getAllSessions().then(setSessions).catch((e) => { console.error(...); setSessions([]); });
}, []);
```

`sessions` has **three** meaningful states, distinguished cleverly with `null`:

- `null` → still loading → render "Loading your history…"
- `[]` → loaded, but empty → render the empty-state message
- non-empty → render the list

The `.catch` sets `[]` rather than leaving it `null`, so a failed load shows the
empty state instead of **spinning forever**. Simple and robust.

> **Firestore index note:** `getAllSessions` orders by `performedAt`, which needs
> a composite index `(ownerId, performedAt)`. The first run logs a console error
> with a one-click link to create it. This is expected, not a bug — click it
> once per environment.

### `HistoryCard` + the formatting helpers

Each card mirrors `RoutineCard`'s head/body shape for visual consistency. The
header shows the workout name, the date, the duration (`fmtTime`), and the
exercise count (correctly singular/plural). Two small pure helpers do the
display work:

**`formatDate("2026-06-01")` → `"Jun 1, 2026"`** — splits the `YYYY-MM-DD`
string and indexes a month-name array. Deliberately avoids pulling in a date
library for one bit of formatting.

**`summarizeSets(sets)`** — compresses a session's set array into a readable
line:

- all sets identical → `"3 × 8 @ 135 lb"` (count × reps @ weight)
- mixed sets → lists them: `"8@135, 9@135, 8@140"`
- empty → `"no sets logged"`

This is the read-side counterpart to the set arrays described in
[`03`](Workout%20Tracker%2003%20-%20Data%20Model.md). It also handles weightless sets (bodyweight) by
omitting the `@ weight` part.

---
### Related
- **Hub:** [[Personalized Workout Tracker]] · **Docs home:** [[Workout Tracker]]
- **Previous:** [[Workout Tracker 05 - Today Flow]] · **Next:** [[Workout Tracker 07 - Components and UI]]
