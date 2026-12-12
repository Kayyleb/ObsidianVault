---
tags:
  - code/workout-tracker
  - project
aliases:
  - "Workout Tracker README"
  - "Workout Tracker 00 - README"
status: active
repo: https://github.com/Kayyleb/workout-tracker
---
# Workout Tracker — Documentation
[[Personal Code Projects]]

A mobile-first workout tracking app. You build **routines** (templates), the app
serves you one **today** on a rotating schedule, you log the actual sets you do,
and every finished workout lands in your **history**. Auth, routines, sessions,
and rest days are all persisted in Firebase.

**Stack:** React + Vite on the front end, Firebase Auth + Cloud Firestore on the
back end. No Redux, no router — state is plain React `useState`/`useContext`, and
"navigation" is a tab switcher.

---

## How to read these docs

Start at the top and work down — each file assumes you've read the ones before it.

| File | What it covers | Read it when… |
|------|----------------|---------------|
| [`01-architecture.md`](Workout%20Tracker%2001%20-%20Architecture.md) | The big picture: layers, folders, how data flows | You want the mental model before touching anything |
| [`02-auth-and-context.md`](Workout%20Tracker%2002%20-%20Auth%20and%20Context.md) | Login/signup, and the trick that flips the app to "logged in" | You're working on sign-in, sign-out, or "why did the whole app re-render?" |
| [`03-data-model.md`](Workout%20Tracker%2003%20-%20Data%20Model.md) | Firestore collections and the exact shape of every document | You're reading or writing Firestore data |
| [`04-workouts-backend.md`](Workout%20Tracker%2004%20-%20Workouts%20Backend.md) | `workouts.js` — every backend function and its tricky parts | You're changing how data is saved, the rotation, or rest days |
| [`05-today-flow.md`](Workout%20Tracker%2005%20-%20Today%20Flow.md) | The three-phase workout session (preview → active → done) | You're touching the Today tab — the most complex UI |
| [`06-routines-and-history.md`](Workout%20Tracker%2006%20-%20Routines%20and%20History.md) | The Routines editor and History list | You're working on those two tabs |
| [`07-components-and-ui.md`](Workout%20Tracker%2007%20-%20Components%20and%20UI.md) | Shared primitives, layout shell, styling conventions | You're building or restyling UI |
| [`08-gotchas-and-maintenance.md`](Workout%20Tracker%2008%20-%20Gotchas%20and%20Maintenance.md) | Landmines, common tasks, and how to extend things safely | Before you ship a change — and when something breaks |

---

## The 60-second mental model

```
  Firebase (Auth + Firestore)
        ▲
        │   lib/account.js   ← all auth calls
        │   lib/workouts.js  ← all workout/session/rest-day calls
        │
        │   (Components NEVER import Firebase directly. They go through lib/.)
        │
  ┌─────┴───────────────────────────────────────────┐
  │  AuthContext  →  knows "who is logged in"        │
  │       │                                          │
  │      App.jsx  →  owns workouts[] + rotation      │
  │       │            cursor, picks the tab         │
  │       ├── Today      (run a workout)             │
  │       ├── Routines   (edit templates)            │
  │       └── History    (view past sessions)        │
  └──────────────────────────────────────────────────┘
```

Two rules explain most of the structure:

1. **The `lib/` layer is the only thing that talks to Firebase.** Components call
   `lib/account.js` and `lib/workouts.js` and never import `firebase/*`
   themselves. If you need new data, add a function to `lib/`.

2. **Logged-in state is global; everything else is local.** `AuthContext` holds
   the user. Workouts and the rotation cursor live in `App.jsx` so the Today and
   Routines tabs share one copy. Individual screens own their own throwaway UI
   state (which card is open, timer value, etc.).

See [`01-architecture.md`](Workout%20Tracker%2001%20-%20Architecture.md) for the full version.

---
### Related
- **Hub:** [[Personalized Workout Tracker]]
- **Next:** [[Workout Tracker 01 - Architecture]]
