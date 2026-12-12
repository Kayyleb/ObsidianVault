---
title: Database
tags: [punch, database, supabase]
---

# Database

Back to [[Punch]]

The database is Postgres, hosted by Supabase. It's defined in `supabase/schema.sql` (tables) and `supabase/policies.sql` (access rules, see [[09 Security]]).

```mermaid
erDiagram
  AUTH_USERS ||--o| EMPLOYEES : "auth_user_id"
  EMPLOYEES ||--o{ PUNCHES : "employee_id"
  EMPLOYEES ||--o{ PUNCHES : "edited_by"
  EMPLOYEES {
    uuid id PK
    uuid auth_user_id FK "null until sign-up"
    text first_name "required"
    text last_name "null until sign-up"
    text role "employee | manager"
    timestamptz created_at
  }
  PUNCHES {
    uuid id PK
    uuid employee_id FK
    timestamptz clock_in
    timestamptz clock_out "null = still clocked in"
    timestamptz edited_at
    uuid edited_by FK
    timestamptz original_clock_in
    timestamptz original_clock_out
    timestamptz created_at
  }
```

## `employees`

One row per person.

| Column | Meaning |
|--------|---------|
| `id` | Random unique ID (UUID). The first 8 characters are also part of the person's hidden login email; see [[05 Authentication]]. |
| `auth_user_id` | Links to the Supabase login account (`auth.users`). **Null = hasn't signed up yet.** Filled in at sign-up. If the login account is deleted, this goes back to null automatically. |
| `first_name` | Entered by the manager. **Required.** |
| `last_name` | **Null until the person signs up**; they type it and it's saved here. The manager *can* pre-fill it (useful when two people share a first name). |
| `role` | `employee` (default) or `manager`. Anything else is rejected. |
| `created_at` | When the row was added. |

**Rules on the table**
- `unique (first_name, last_name)`: no two people can have the same full name. Postgres treats nulls as different, so several unclaimed rows can have a null last name.
- `auth_user_id` is unique: one login per employee.

## `punches`

One row per shift.

| Column | Meaning |
|--------|---------|
| `employee_id` | Whose shift. Deleting an employee deletes their punches (`on delete cascade`). |
| `clock_in` | When they clocked in. |
| `clock_out` | When they clocked out. **Null means the shift is still open.** |
| `edited_at` / `edited_by` | Set when a manager corrects the row. |
| `original_clock_in` / `original_clock_out` | The times **before the first manager edit**. Later edits don't overwrite these, so the true originals are always kept. |

**Rules on the table**
- `clock_out` must be after `clock_in` (or null).
- **Only one open shift per person**: a partial unique index on `employee_id where clock_out is null`. Even if the app had a bug, the database refuses a second open punch.
- Indexes on `employee_id` and `clock_in desc` keep lookups fast.

## `is_manager()` function

```sql
select exists (select 1 from employees
               where auth_user_id = auth.uid() and role = 'manager');
```

- `auth.uid()` is Supabase's "who is making this request".
- Marked `security definer` so it can read `employees` without triggering the same RLS rules that call it. Without that it would loop forever.
- Used by the manager policies in [[09 Security]].

## Current data (as of 2026-09-27)

| First | Last | Signed up? | Role |
|-------|------|------------|------|
| Karen | Gray | no | manager |
| Penny | DeLuca | no | employee |
| Kayleb | Cook | **yes** | employee |

> [!note] Migration already applied
> Originally `last_name` was `not null`. When we switched to "last name entered at sign-up" (see [[14 Project History & Decisions]]), we ran:
> ```sql
> alter table public.employees alter column last_name drop not null;
> ```
> That's done on the live database, and `schema.sql` already reflects it, so a fresh setup doesn't need it.

## Useful SQL

```sql
-- Who has / hasn't signed up
select first_name, last_name, role, auth_user_id is not null as signed_up
from employees order by first_name;

-- Open shifts right now
select e.first_name, p.clock_in
from punches p join employees e on e.id = p.employee_id
where p.clock_out is null;

-- Hours per person between two dates
select e.first_name, e.last_name,
       round(sum(extract(epoch from (p.clock_out - p.clock_in)) / 3600)::numeric, 2) as hours
from punches p join employees e on e.id = p.employee_id
where p.clock_in >= '2026-09-16' and p.clock_in < '2026-10-01'
  and p.clock_out is not null
group by 1, 2 order by 1;
```

More day-to-day SQL is in [[11 Operations & Common Tasks]].
