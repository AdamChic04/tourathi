-- TouRathi: shops and home kitchens found by research, to be invited.
-- Administrators only. It holds open questions about private people, so the rows
-- are loaded straight into the database and never kept in this public repository.
-- Can be run again. Changes no existing row.
create table if not exists public.vendor_leads (
  id uuid primary key default gen_random_uuid(),
  kind text not null check (kind in ('shop','food')),
  number integer not null,
  name text not null,
  status text not null,
  governorate text not null check (governorate in ('Amman','Irbid','Zarqa','Balqa','Madaba','Karak','Tafilah','Ma''an','Aqaba','Jerash','Ajloun','Mafraq')),
  site text not null default '',
  place_id text,
  -- The report had no official name and describes the seller instead.
  descriptive boolean not null default false,
  summary text not null default '',
  to_check text not null default '',
  last_post text,
  area_ar text not null default '',
  note_ar text not null default '',
  sources text[] not null default '{}',
  report_page integer,
  -- Whether the app's own list of gift shops has it.
  shown boolean not null default false,
  contact text not null default 'new' check (contact in ('new','contacted','agreed','declined')),
  admin_note text not null default '' check (char_length(admin_note) <= 1000),
  created_at timestamptz not null default now(),
  unique (kind, number)
);
alter table public.vendor_leads enable row level security;
revoke all on public.vendor_leads from public, anon, authenticated;
grant select, update(contact, admin_note) on public.vendor_leads to authenticated;
drop policy if exists vendor_leads_read on public.vendor_leads;
create policy vendor_leads_read on public.vendor_leads for select to authenticated using ((select private.tourathi_is_admin()));
drop policy if exists vendor_leads_note on public.vendor_leads;
create policy vendor_leads_note on public.vendor_leads for update to authenticated
  using ((select private.tourathi_is_admin())) with check ((select private.tourathi_is_admin()));

-- Home kitchens that agreed to be shown. Travelers see the published ones only;
-- the private notes and open questions stay in vendor_leads.
create table if not exists public.home_food (
  number integer primary key,
  name text not null,
  name_ar text not null,
  governorate text not null check (governorate in ('Amman','Irbid','Zarqa','Balqa','Madaba','Karak','Tafilah','Ma''an','Aqaba','Jerash','Ajloun','Mafraq')),
  about text not null,
  about_ar text not null,
  last_post text,
  sources text[] not null default '{}',
  published boolean not null default false
);
alter table public.home_food enable row level security;
revoke all on public.home_food from public, anon, authenticated;
grant select on public.home_food to anon, authenticated;
grant update(published) on public.home_food to authenticated;
drop policy if exists guest_home_food on public.home_food;
create policy guest_home_food on public.home_food for select to anon using (published);
drop policy if exists home_food_read on public.home_food;
create policy home_food_read on public.home_food for select to authenticated using (published or (select private.tourathi_is_admin()));
drop policy if exists home_food_switch on public.home_food;
create policy home_food_switch on public.home_food for update to authenticated
  using ((select private.tourathi_is_admin())) with check ((select private.tourathi_is_admin()));
