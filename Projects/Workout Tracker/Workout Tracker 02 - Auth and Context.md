---
tags:
  - code/workout-tracker
aliases:
  - "02-auth-and-context"
---
# 02 · Auth & Context

How sign-in works, and the one mechanism that's worth really understanding: how
logging in flips the entire app from the login screen to the logged-in shell
**without any component setting user state directly**.

Files: `lib/account.js`, `context/AuthContext.jsx`, `components/auth/Auth.jsx`,
`lib/firebase.js`.

---

## The big idea: auth state is *observed*, not *set*

The natural-but-wrong way to do login: a component calls `login()`, gets a user
back, and stores it in state. This app deliberately doesn't do that.

Instead it uses Firebase's `onAuthStateChanged` as the single source of truth.
The flow:

```
Auth.jsx                  account.js              Firebase            AuthContext
  submit() ──────────────> login(email,pw) ───────> (signs in)
                                                         │
                                                         ▼
                                              fires auth-state change
                                                         │
                                                         ▼
                                            observeAuth callback runs ──> setUser(u)
                                                                              │
                                                                              ▼
                                                                       App re-renders
                                                                    (login screen → shell)
```

`Auth.jsx` says this in a comment and it's the key line to internalize:

> "No setUser here — AuthContext observes the change and flips the app."

**Why bother?** Because auth changes can come from *anywhere* — a fresh login, a
logout, a token expiring, the SDK restoring a session on page refresh. By
listening to one event instead of manually threading the user around, all of
those cases update the app through the same path. There's exactly one place that
calls `setUser`, and it's the observer.

---

## `AuthContext` — the global "who's logged in"

`AuthContext.jsx` holds two values and exposes them via `useAuth()`:

- `user` — the Firebase user object, or `null` when signed out.
- `loading` — `true` until the *first* auth check completes.

The subscription is set up once, on mount:

```js
useEffect(() => {
  const unsubscribe = observeAuth((u) => {
    setUser(u);
    if (u) backfillRestDays().catch(...);   // catch-up housekeeping, non-blocking
    setLoading(false);
  });
  return unsubscribe;   // ← React calls this on unmount to detach the listener
}, []);
```

Three things to notice:

1. **It returns the unsubscribe function.** `observeAuth` (which is just
   `onAuthStateChanged`) hands back a function that detaches the listener.
   Returning it from `useEffect` makes React clean it up automatically. Forget
   this and you leak a listener every time the provider remounts.

2. **`loading` exists to prevent a login-screen flash.** On a page refresh,
   Firebase needs a moment to restore the session. During that moment `user` is
   `null` even for someone who's actually logged in. Without the `loading` gate,
   they'd see the login form blink before the app appears. `App.jsx` checks
   `loading` first and shows a "Loading…" placeholder instead. (See
   [`05`](Workout%20Tracker%2005%20-%20Today%20Flow.md) and `App.jsx`'s early return.)

3. **Rest-day backfill rides along here.** When a logged-in user opens the app,
   `backfillRestDays()` runs to fill in any days they missed. It's wrapped in
   `.catch()` so a backfill failure can *never* block the app from rendering.
   The function itself is documented in [`04-workouts-backend.md`](Workout%20Tracker%2004%20-%20Workouts%20Backend.md).

`useAuth()` throws if used outside `<AuthProvider>` — a deliberate guard so a
misplaced component fails loudly instead of silently getting `null`.

The provider is wired in at the very top, in `main.jsx`:
`<StrictMode><AuthProvider><App/></AuthProvider></StrictMode>`.

---

## `Auth.jsx` — the login / signup form

One component, two modes (`"login"` / `"signup"`) toggled by a button pair.
Mechanically simple; the parts worth calling out:

- **Local form state only.** `email`, `pw`, `username`, plus `busy` (disables the
  button mid-request) and `err` (the message shown on failure). No user state —
  per the pattern above, success is handled by the observer.

- **Signup defaults the username.** If the user leaves username blank,
  `createAccount` is called with `username || email.split("@")[0]` — i.e. the
  part of the email before the `@`. So `sam@gmail.com` becomes `sam`.

- **`prettyError(e)` translates Firebase error codes into human sentences.**
  Firebase throws codes like `auth/invalid-credential` or
  `auth/email-already-in-use`; the `switch` maps the common ones to friendly
  text and falls back to the raw message otherwise. If you add an auth path
  (e.g. Google sign-in) and hit new error codes, this is where to handle them.

---

## `account.js` — the auth/profile service

Every auth and user-profile operation lives here, grouped by purpose. Two-line
tour:

| Function | Does |
|----------|------|
| `createAccount(email, pw, username)` | Creates the auth user, sets `displayName`, **writes a `users/{uid}` Firestore doc**, sends a verification email. |
| `login(email, pw)` | Email/password sign-in. |
| `logout()` | Signs out. (The observer then flips the app back to `<Auth/>`.) |
| `resendVerificationEmail()` | Re-sends verification to the current user. |
| `resetPassword(email)` | Sends a password-reset email. |
| `getProfile(uid)` | Reads the `users/{uid}` doc, or `null` if missing. |
| `updateUsername(username)` | Updates both the auth `displayName` **and** the Firestore doc. |
| `changePassword(cur, new)` | Re-authenticates, then updates the password. |
| `deleteAccount(cur)` | Re-authenticates, deletes the Firestore doc, then the auth user. |
| `observeAuth(cb)` | Subscribes to auth changes. Returns unsubscribe. |
| `getCurrentUser()` | Synchronous current user (or `null`). |

Two things that trip people up:

**There are two "names" for a user.** The Firebase Auth `displayName` and the
`username` field in the Firestore `users` doc. `createAccount` and
`updateUsername` deliberately keep both in sync. If you only update one, they'll
disagree. (The UI mostly reads `user.username`.)

**Sensitive operations need a recent login.** Firebase refuses to change a
password or delete an account if the sign-in is "old," throwing
`auth/requires-recent-login`. That's why `changePassword` and `deleteAccount`
call the private `reauthenticate(currentPassword)` helper first — it re-proves
the password via `EmailAuthProvider` before the sensitive call. If you add
another sensitive operation, reauthenticate first too.

**Deletion order matters.** `deleteAccount` removes the Firestore doc *before*
the auth user. Once the auth user is gone you've lost the `uid` and the
permissions to clean up their doc — so doc first, account second.

---

## `firebase.js` — initialization

Small but load-bearing. Reads config from Vite env vars
(`import.meta.env.VITE_FIREBASE_*`) and exports two singletons: `auth` and `db`.
Everything in `lib/` imports these. The env vars must be set (a `.env` file
locally, project settings in deploy) or initialization fails. Nothing else
imports `firebase/app`.

---
### Related
- **Hub:** [[Personalized Workout Tracker]] · **Docs home:** [[Workout Tracker]]
- **Previous:** [[Workout Tracker 01 - Architecture]] · **Next:** [[Workout Tracker 03 - Data Model]]
