# Deploy Daymark with GitHub + Vercel

## Current status

Supabase Auth is now connected in the app for email/password sign-in, session refresh, sign-out, profile-based role navigation, password changes, and reset-email flow. However, task assignments, recurrence instances, checklist state, comments, timers and holidays are **still stored in each signed-in user's browser**. Different team members/devices will not share task updates yet. Deploy this version only for an authentication/UX preview, not as the live team task system.

`supabase-config.js` contains the project URL and public publishable/anon key. These are intended to be visible in the browser; they are safe only when RLS is enabled and tested. Never put the Supabase service-role/secret key, database password, or a user's password in this file or GitHub.

## 1. Push the project to GitHub

The repository root should contain:

```text
index.html
supabase-config.js
supabase_schema.sql
README.md
DEPLOYMENT.md
SUPABASE_SETUP.md
```

Create a GitHub repository, then from the project folder run:

```bash
git init
git add index.html supabase-config.js supabase_schema.sql README.md DEPLOYMENT.md SUPABASE_SETUP.md
git commit -m "Add Daymark task dashboard with Supabase Auth"
git branch -M main
git remote add origin https://github.com/YOUR-ACCOUNT/YOUR-REPOSITORY.git
git push -u origin main
```

Replace the remote URL with the one GitHub shows for your repository. Do not commit any service-role/secret key, database password, or user password.

## 2. Import it into Vercel

1. In Vercel choose **Add New → Project** and import the GitHub repository.
2. Use **Other** as the framework preset. Leave Build Command empty; if asked, set the output directory to `.` (repository root).
3. Deploy. No build step or Vercel environment variables are required for this static version; `supabase-config.js` is loaded by the browser.

## 3. Configure Supabase Auth redirects

In the Supabase project's Auth URL configuration, set the deployed Vercel site as the Site URL and add the production and preview URLs you use to the allowed redirect URLs. This is needed for the forgot-password email flow. Test the reset link on the actual deployed URL.

## 4. Before using it as the real team tool

- Replace localStorage task persistence with authenticated Supabase queries for templates, occurrences, checklist items, comments, events and holidays.
- Use a protected Edge Function for creating/inviting/deleting Auth accounts and changing roles. Verify the caller is an administrator server-side. The UI currently directs account setup to the Supabase dashboard; it cannot securely provision users by itself.
- Test RLS so members can access only assigned work and cannot alter their role, due dates, ownership or another user's records.
- Generate recurring task occurrences server-side and test holiday/weekend behavior, timer accounting, audit logging, backup/export and recovery.
- Test with separate admin and member accounts on separate browsers/devices before launch.
