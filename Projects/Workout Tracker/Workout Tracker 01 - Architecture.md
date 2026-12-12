---
tags:
  - code/workout-tracker
aliases:
  - "01-architecture"
---
# 01 · Architecture

This is the map. Everything else in the docs zooms into one region of it.

---

## The three layers

```
┌──────────────────────────────────────────────────────────┐
│  PRESENTATION   React components (src/components/**)       │
│                 Render UI, hold throwaway UI state.        │
│                 Call into the lib layer for any data.      │
├──────────────────────────────────────────────────────────┤
│  DATA / SERVICE  lib/account.js, lib/workouts.js           │
│                  The ONLY code that imports firebase/*.     │
│                  Wraps every read/write in a named function.│
├──────────────────────────────────────────────────────────┤
│  INFRASTRUCTURE  lib/firebase.js                           │
│                  Initializes the app, exports `auth`+`db`. │
└──────────────────────────────────────────────────────────┘
```

The hard boundary is between Presentation and Data. **No component imports
`firebase/firestore` or `firebase/auth`.** This is the single most important
convention in the codebase — it's why you can reason about data access by
reading two files instead of twenty. `workouts.js` says it out loud at the top:
nothing in components touches Firestore; they call these functions instead.

If you ever find yourself writing `import { doc } from "firebase/firestore"`
inside a component, stop — that logic belongs in `lib/`.

---

## Where state lives (and why)

State sits at the lowest level that still lets everyone who needs it see it.
Three tiers:

**Global — `AuthContext`**
Just the logged-in `user` and a `loading` flag. It's global because *every*
screen needs to know who's signed in, and because login can happen from one
place but must update the whole app. Covered in [`02-auth-and-context.md`](Workout%20Tracker%2002%20-%20Auth%20and%20Context.md).

**App-level — `App.jsx`**
`workouts[]` (the routine templates) and `cursor` (the rotation position) live
here. They're lifted to `App` because **two tabs share them**: Today reads the
current workout, Routines edits the list. If each tab fetched its own copy
they'd drift out of sync. One copy, passed down as props.

**Screen-local — individual components**
Which card is expanded, the running timer, the in-progress set log, form
inputs — all `useState` inside the component that cares. This state is
disposable; it doesn't matter once you leave the screen. Examples: `openId` in
Routines, `phase`/`elapsed` in Today, `done` checkmarks in TodayActive.

> **Rule of thumb when adding state:** keep it local until something else needs
> it, then lift it to the nearest common parent. The `exercises` array in Today
> got lifted out of TodayPreview for exactly this reason — the edits had to
> survive into the active phase.

---

## How a request flows (concrete example)

User finishes a workout and taps **Finish & save**:

```
TodayActive  "Finish & save" click
   └─> Today.finish()                        (collects the log, sets saving=true)
         └─> workouts.completeSession(...)    (lib layer)
               └─> Firestore writeBatch:
                     • add a session doc
                     • advance the rotation cursor
                     • overwrite the routine template
         └─> onComplete()  ──> App.jsx        (updates workouts[], cursor++)
   └─> phase = "done"                          (TodayDone renders)
```

Notice the component never sees Firestore. It calls one lib function and reacts
to the result. The messy multi-write transaction is hidden behind
`completeSession`. That's the layering paying off.

---

## Folder layout

Paths are inferred from the imports (e.g. `../ui/primitives`, `../../lib/...`).
The shape is:

```
src/
├── main.jsx                  App entry. Mounts <AuthProvider><App/>.
├── App.jsx                   Shell: routing-by-tab, owns workouts + cursor.
├── index.css                 Global CSS variables + base element styles.
│
├── context/
│   └── AuthContext.jsx       Global "who is logged in" provider + useAuth().
│
├── lib/                      ← THE DATA LAYER (only place Firebase lives)
│   ├── firebase.js           Initializes Firebase, exports auth + db.
│   ├── account.js            Signup / login / logout / profile / password.
│   └── workouts.js           Workouts, sessions, rest days, the rotation.
│
└── components/
    ├── auth/      Auth.jsx           Login + signup form.
    ├── layout/    Layout.jsx         Shell, Header, Nav.
    ├── workout/   Today.jsx          Three-phase session orchestrator.
    │              TodayPreview.jsx   Phase 1: review/edit before starting.
    │              TodayActive.jsx    Phase 2: live logging.
    │              TodayDone.jsx      Phase 3: completion summary.
    │              ExerciseRow.jsx    Shared editable exercise row.
    ├── routines/  Routines.jsx       Routines tab (list + CRUD).
    │              RoutineCard.jsx    One collapsible routine template.
    ├── history/   History.jsx        History tab (past sessions).
    └── ui/        primitives.jsx     Field, NumField, SectionTitle, Empty.
                   helpers.js         fmtTime, uid.
                   styles.js          The `s` style object + globalCss (*).
```

(*) `styles.js` isn't in the uploaded set, but every component imports `s` from
it and Layout imports `globalCss`. It's a plain object of inline-style objects
(`s.routineCard`, `s.primaryBtn`, …) plus a `globalCss` string injected once by
the Shell. Treat it as the design system. See [`07-components-and-ui.md`](Workout%20Tracker%2007%20-%20Components%20and%20UI.md).

---

## What's deliberately NOT here

Worth knowing so you don't go looking:

- **No router.** "Pages" are a `tab` string in `App.jsx` switching between three
  components. Fine for three tabs; revisit if it grows.
- **No global store (Redux/Zustand).** Context + lifted state covers it.
- **No data-fetching library (React Query/SWR).** Fetches are hand-rolled
  `useEffect` + `.then(setState)`. This means no caching and no automatic
  refetch — see the staleness note in [`08-gotchas-and-maintenance.md`](Workout%20Tracker%2008%20-%20Gotchas%20and%20Maintenance.md).
- **No TypeScript.** Document shapes live in [`03-data-model.md`](Workout%20Tracker%2003%20-%20Data%20Model.md)
  instead of in types — keep that file honest.

---
### Related
- **Hub:** [[Personalized Workout Tracker]] · **Docs home:** [[Workout Tracker]]
- **Previous:** [[Workout Tracker]] · **Next:** [[Workout Tracker 02 - Auth and Context]]
