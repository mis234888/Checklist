-- Daymark task dashboard: Supabase/Postgres starting schema
-- Run in Supabase SQL Editor. Auth credentials stay in Supabase Auth; never store passwords here.
create extension if not exists pgcrypto;

create type public.member_role as enum ('admin', 'member');
create type public.task_cadence as enum ('once', 'daily', 'weekly', 'monthly', 'yearly');
create type public.occurrence_status as enum ('open', 'in_progress', 'paused', 'blocked', 'completed', 'cancelled');

create table public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  full_name text not null,
  email text not null,
  role public.member_role not null default 'member',
  active boolean not null default true,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

-- Create a least-privileged member profile whenever Supabase Auth creates a user.
-- Admin promotion is a separate trusted action; never accept the role from sign-up metadata.
create or replace function public.handle_new_auth_user()
returns trigger language plpgsql security definer set search_path = ''
as $$
begin
  insert into public.profiles (id, full_name, email, role)
  values (
    new.id,
    coalesce(new.raw_user_meta_data ->> 'full_name', split_part(coalesce(new.email, ''), '@', 1)),
    coalesce(new.email, ''),
    'member'
  );
  return new;
end;
$$;
create trigger on_auth_user_created
  after insert on auth.users
  for each row execute function public.handle_new_auth_user();

create table public.holidays (
  holiday_date date primary key,
  label text not null,
  created_by uuid references public.profiles(id),
  created_at timestamptz not null default now()
);

-- A template is the administrator's recurring assignment definition.
create table public.task_templates (
  id uuid primary key default gen_random_uuid(),
  title text not null,
  instructions text not null default '',
  assigned_to uuid not null references public.profiles(id),
  created_by uuid not null references public.profiles(id),
  cadence public.task_cadence not null default 'once',
  starts_on date not null,
  estimated_minutes integer check (estimated_minutes is null or estimated_minutes > 0),
  priority text not null default 'normal' check (priority in ('low','normal','high','urgent')),
  is_active boolean not null default true,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

-- One row per scheduled execution. due_on is the adjusted working-day date;
-- scheduled_for keeps the original recurrence date for audit and reporting.
create table public.task_occurrences (
  id uuid primary key default gen_random_uuid(),
  template_id uuid not null references public.task_templates(id) on delete cascade,
  assigned_to uuid not null references public.profiles(id),
  scheduled_for date not null,
  due_on date not null,
  status public.occurrence_status not null default 'open',
  active_seconds integer not null default 0 check (active_seconds >= 0),
  timer_started_at timestamptz,
  first_started_at timestamptz,
  completed_at timestamptz,
  completion_note text not null default '',
  created_at timestamptz not null default now(),
  unique (template_id, scheduled_for),
  check ((status = 'completed') = (completed_at is not null))
);

create table public.task_events (
  id bigint generated always as identity primary key,
  occurrence_id uuid not null references public.task_occurrences(id) on delete cascade,
  actor_id uuid not null references public.profiles(id),
  event_type text not null check (event_type in ('created','started','paused','resumed','completed','reopened','reassigned','due_date_changed','deleted','comment_added','checklist_item_toggled','blocked','unblocked')),
  details jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now()
);

create table public.task_checklist_items (
  id uuid primary key default gen_random_uuid(),
  occurrence_id uuid not null references public.task_occurrences(id) on delete cascade,
  label text not null,
  position integer not null default 0,
  is_done boolean not null default false,
  completed_by uuid references public.profiles(id),
  completed_at timestamptz,
  created_at timestamptz not null default now()
);

create table public.task_comments (
  id uuid primary key default gen_random_uuid(),
  occurrence_id uuid not null references public.task_occurrences(id) on delete cascade,
  author_id uuid not null references public.profiles(id),
  body text not null check (length(trim(body)) between 1 and 5000),
  is_blocker boolean not null default false,
  created_at timestamptz not null default now()
);

create index task_templates_assignee_idx on public.task_templates(assigned_to, is_active);
create index task_occurrences_assignee_due_idx on public.task_occurrences(assigned_to, due_on, status);
create index task_occurrences_template_scheduled_idx on public.task_occurrences(template_id, scheduled_for);
create index task_events_occurrence_idx on public.task_events(occurrence_id, created_at desc);

create or replace function public.is_admin()
returns boolean language sql stable security definer set search_path = public
as $$ select exists (select 1 from public.profiles p where p.id = auth.uid() and p.role = 'admin' and p.active); $$;

alter table public.profiles enable row level security;
alter table public.holidays enable row level security;
alter table public.task_templates enable row level security;
alter table public.task_occurrences enable row level security;
alter table public.task_events enable row level security;
alter table public.task_checklist_items enable row level security;
alter table public.task_comments enable row level security;

-- Profiles: members can see the team directory, and edit only their own display name.
create policy "active members read profiles" on public.profiles for select to authenticated
using (active or public.is_admin());
create policy "admins manage profiles" on public.profiles for all to authenticated
using (public.is_admin()) with check (public.is_admin());
create policy "member updates own name" on public.profiles for update to authenticated
using (id = auth.uid() and not public.is_admin()) with check (id = auth.uid());

create policy "signed-in users read holiday calendar" on public.holidays for select to authenticated using (true);
create policy "admins manage holidays" on public.holidays for all to authenticated
using (public.is_admin()) with check (public.is_admin());

create policy "members read assigned templates" on public.task_templates for select to authenticated
using (public.is_admin() or assigned_to = auth.uid());
create policy "admins manage templates" on public.task_templates for all to authenticated
using (public.is_admin()) with check (public.is_admin());

create policy "members read assigned occurrences" on public.task_occurrences for select to authenticated
using (public.is_admin() or assigned_to = auth.uid());
create policy "admins manage occurrences" on public.task_occurrences for all to authenticated
using (public.is_admin()) with check (public.is_admin());
create policy "members update their own occurrence" on public.task_occurrences for update to authenticated
using (assigned_to = auth.uid()) with check (assigned_to = auth.uid());

create policy "members read visible task events" on public.task_events for select to authenticated
using (public.is_admin() or exists (select 1 from public.task_occurrences o where o.id = occurrence_id and o.assigned_to = auth.uid()));
create policy "members append own events" on public.task_events for insert to authenticated
with check (actor_id = auth.uid() and (public.is_admin() or exists (select 1 from public.task_occurrences o where o.id = occurrence_id and o.assigned_to = auth.uid())));

create policy "members read visible checklist" on public.task_checklist_items for select to authenticated
using (public.is_admin() or exists (select 1 from public.task_occurrences o where o.id = occurrence_id and o.assigned_to = auth.uid()));
create policy "members update assigned checklist" on public.task_checklist_items for update to authenticated
using (exists (select 1 from public.task_occurrences o where o.id = occurrence_id and o.assigned_to = auth.uid()))
with check (exists (select 1 from public.task_occurrences o where o.id = occurrence_id and o.assigned_to = auth.uid()));
create policy "admins manage checklist" on public.task_checklist_items for all to authenticated
using (public.is_admin()) with check (public.is_admin());

create policy "members read visible comments" on public.task_comments for select to authenticated
using (public.is_admin() or exists (select 1 from public.task_occurrences o where o.id = occurrence_id and o.assigned_to = auth.uid()));
create policy "members add own comments" on public.task_comments for insert to authenticated
with check (author_id = auth.uid() and (public.is_admin() or exists (select 1 from public.task_occurrences o where o.id = occurrence_id and o.assigned_to = auth.uid())));
create policy "admins manage comments" on public.task_comments for all to authenticated
using (public.is_admin()) with check (public.is_admin());

-- Restrict profile columns: clients must not be able to grant themselves admin.
revoke update on public.profiles from authenticated;
grant update (full_name) on public.profiles to authenticated;
-- Admin profile/role provisioning is deliberately performed by a trusted Edge Function
-- using the Supabase service role, never by a browser client.

-- Suggested occurrence-generation algorithm (run in a trusted server/Edge Function/cron):
-- 1. For each active template, calculate each due date from starts_on and cadence.
-- 2. Set due_on to the original date, then move backwards while it is Sunday or exists in holidays.
-- 3. Insert with ON CONFLICT (template_id, scheduled_for) DO NOTHING.
-- For reliable timers, record start/pause/resume events and add elapsed time on pause/complete;
-- do not trust a client-supplied completion duration without server-side validation.
