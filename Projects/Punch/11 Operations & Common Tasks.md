---
title: Operations & Common Tasks
tags: [punch, operations, how-to]
---

# Operations & Common Tasks

Back to [[Punch]]

All SQL runs in **Supabase → SQL editor**. Changes there bypass the app's rules, so double-check `where` clauses.

## Add an employee

```sql
insert into employees (first_name, role) values ('Alex', 'employee');
```
Then tell them to go to `/sign-up`, enter their first name and **their** last name, and pick a PIN.

> [!tip] Two people with the same first name
> Pre-fill their last names so sign-up can tell them apart:
> ```sql
> insert into employees (first_name, last_name, role) values
>   ('Alex', 'Chen', 'employee'),
>   ('Alex', 'Park', 'employee');
> ```

## Reset someone's PIN (or undo a wrong sign-up)

1. **Supabase → Authentication → Users** → find their `…@punch.internal` email → **Delete user**. Their `auth_user_id` becomes null automatically.
2. Optional: clear the last name so they can type it again:
   ```sql
   update employees set last_name = null where first_name = 'Alex' and last_name = 'Chen';
   ```
3. They sign up again at `/sign-up`.

Their punches are kept, because they're linked to the employee row, not the login.

## Make someone a manager (or not)

```sql
update employees set role = 'manager'  where first_name = 'Karen' and last_name = 'Gray';
update employees set role = 'employee' where first_name = 'Karen' and last_name = 'Gray';
```
The change takes effect on their next page load.

## Remove an employee

> [!danger] This deletes all their punches too (`on delete cascade`)
> Export their hours first if you need them.

```sql
delete from employees where first_name = 'Alex' and last_name = 'Chen';
```
Then delete their login under Authentication → Users.

## Fix a forgotten clock-out

In the app: `/manager` → the red row → pencil → set **Out** → save.
Or in SQL:
```sql
update punches set clock_out = '2026-09-26 17:00:00-05'
where id = '…punch id…';
```
(Editing in the app records `edited_by` and keeps the original times; raw SQL doesn't.)

## Delete a punch (e.g. a duplicate)

The app can't delete. In SQL:
```sql
delete from punches where id = '…';
```

## Change the review threshold

Edit `REVIEW_THRESHOLD_HOURS` in `lib/punches.ts`. See [[08 Pay Periods & Rules]].

## Change the pay-period schedule

Edit `lib/pay-period.ts`. See [[08 Pay Periods & Rules]].

## Rotate keys

1. Supabase → Project Settings → API → regenerate.
2. Update `.env.local` **and** Vercel environment variables.
3. Restart `npm run dev` / redeploy.

## Pay-period checklist

- [ ] Open `/manager`; it defaults to the current period. Pick the one that just ended.
- [ ] Fix every **red** row (missing clock-outs, suspicious lengths).
- [ ] Check amber rows look right.
- [ ] **Export CSV** and upload it to Gusto (Smart Import).
