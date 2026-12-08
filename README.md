# Daymark checklist dashboard

A responsive checklist dashboard with Supabase Auth sign-in and a local-only task demo.

## Supabase login

`index.html` loads `supabase-config.js`, which contains the Supabase Project URL and **publishable/anon key** supplied for this project. This is a browser-visible public key, not a secret; keep RLS enabled and never put a service-role/secret key in the file.

Authentication currently supports:

- Email and password sign-in through Supabase Auth.
- Profile lookup from `public.profiles`; the role in that table controls admin/member navigation. There is no client-side role switcher in Auth mode.
- Session persistence and refresh, sign-out, change-password, and forgot-password email flow.
- Active/disabled profile checking.

The first admin needs to exist as an Auth user and be promoted in SQL, for example:

```sql
update public.profiles set role = 'admin' where email = 'your-admin-email@example.com';
```

New Auth users get a `member` profile through the trigger in `supabase_schema.sql`. User invitation/deletion from the app UI still needs a protected Edge Function; for now use Supabase Auth Dashboard for invitations and do not expose a service-role key.

## Important: task data is not connected yet

Task assignments, recurring occurrences, checklist state, comments, timer data and holidays are **still stored in each signed-in user's browser local storage**. Signing in does not make task changes visible to coworkers or across devices. The overview shows a warning and Settings explains this. Do not use this as the live team system until the task screens are connected to the Supabase tables and the RLS policies are tested.

The auth form requires a successful run of `supabase_schema.sql`. Passwords are never stored in the app database. If password recovery is used, configure the Vercel site URL and deployed URL in Supabase Auth's allowed redirect URLs.

## Preview and deploy

Run a static server in this folder, or deploy through GitHub + Vercel. Include `index.html`, `supabase-config.js`, `supabase_schema.sql`, and the documentation files in the repository. The site is static and has no build step. See `DEPLOYMENT.md` and `SUPABASE_SETUP.md`.

## Local demo features

When Supabase configuration is absent, the original browser-only demo mode is shown: Admin/member role switcher, assignment creation, daily/weekly/monthly/yearly cadence, checklist steps, comments/activity, blocker updates, timer pause/resume, holiday calendar, performance dashboard and CSV export. That demo data is not shared across devices.
