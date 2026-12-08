# Supabase setup before adding real login

The app is not connected to Supabase yet. Because you do not have a project, start here. Once the project is ready, its public client settings are needed to finish the app-side login integration.

## 1. Create a Supabase project

1. Open [supabase.com](https://supabase.com/) and create/sign in to your account.
2. Create an organization if prompted, then choose **New project**.
3. Give the project a name (for example, `daymark-tasks`). Choose a strong database password and save it in your password manager; this is separate from user login passwords.
4. Choose the region closest to your users (for North India, choose Mumbai if it is offered).
5. Wait for the database project to finish provisioning.

## 2. Create the database tables and policies

1. Open the project’s **SQL Editor**.
2. Open `supabase_schema.sql` from this workspace and copy its contents into a new SQL query.
3. Review it, then run it once. It creates the profile, task, occurrence, holiday, checklist, comment and audit tables, along with starter row-level security policies.
4. The schema includes a trigger that creates a basic `member` profile when a Supabase Auth user is created. It intentionally does not trust sign-up metadata to assign the admin role.

Run the schema only once on a fresh project. If the SQL editor reports an error, stop and share the error text rather than repeatedly running a partially applied script.

## 3. Create and promote the first administrator

1. In Supabase, open **Authentication → Users** and create the first Auth user with your administrator email and a temporary password (or use the invitation flow if available).
2. In **SQL Editor**, promote that one profile to admin, replacing the email below with the account you just created:

```sql
update public.profiles
set role = 'admin'
where email = 'your-admin-email@example.com';
```

3. Verify exactly one intended first account was updated:

```sql
select id, full_name, email, role from public.profiles;
```

The browser app must never be allowed to set its own role. Add subsequent users through a protected server-side admin function; do not expose Supabase's service-role/secret key in front-end code.

## 4. Find the public client settings

In the project’s API/settings area, copy:

- **Project URL**
- **Publishable key** (or legacy `anon` public key)

These are designed for browser use when row-level security is correctly enabled. Do **not** share or put the `service_role` / secret key into this app, GitHub, or Vercel client-side variables. The database password is also not needed by the website.

The Project URL and publishable/anon key are now configured in `supabase-config.js`, and the app has Supabase Auth sign-in, session refresh, sign-out, password change, password reset, and profile-role loading. Add your deployed Vercel URL under the Auth site's allowed redirect URLs so reset emails return to the app. Task tables are not yet wired to the dashboard, so assigned work remains browser-local until a separate task-data integration is completed.
