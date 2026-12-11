create table public.organizer_events (
 id uuid primary key default gen_random_uuid(),
 organizer_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
 title text not null check (char_length(trim(title)) between 3 and 120),
 destination text not null check (char_length(trim(destination)) between 2 and 120),
 description text not null default '' check (char_length(description)<=3000),
 kind text not null check (kind in ('trip','event')),
 starts_at timestamptz not null,
 capacity integer not null check (capacity between 1 and 500),
 price_jod numeric(10,2) not null default 0 check (price_jod>=0),
 status text not null default 'draft' check (status in ('draft','published','cancelled')),
 announcement text not null default '' check (char_length(announcement)<=1000),
 created_at timestamptz not null default now()
);
create table public.organizer_bookings (
 id uuid primary key default gen_random_uuid(),
 event_id uuid not null references public.organizer_events(id) on delete cascade,
 tourist_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
 display_name text not null check (char_length(trim(display_name)) between 2 and 120),
 status text not null default 'pending' check (status in ('pending','confirmed','rejected','cancelled')),
 created_at timestamptz not null default now(),
 unique(event_id,tourist_id)
);
create index organizer_events_owner_idx on public.organizer_events(organizer_id);
create index organizer_events_public_idx on public.organizer_events(status,starts_at);
create index organizer_bookings_tourist_idx on public.organizer_bookings(tourist_id);
alter table public.organizer_events enable row level security;
alter table public.organizer_bookings enable row level security;
revoke all on public.organizer_events,public.organizer_bookings from public,anon,authenticated;
grant select on public.organizer_events,public.organizer_bookings to authenticated;
grant insert(title,destination,description,kind,starts_at,capacity,price_jod,status,announcement) on public.organizer_events to authenticated;
grant update(title,destination,description,kind,starts_at,capacity,price_jod,status,announcement) on public.organizer_events to authenticated;
grant insert(event_id,display_name) on public.organizer_bookings to authenticated;
grant update(status) on public.organizer_bookings to authenticated;
create policy organizer_event_read on public.organizer_events for select to authenticated using (status='published' or organizer_id=(select auth.uid()));
create policy organizer_event_insert on public.organizer_events for insert to authenticated with check (organizer_id=(select auth.uid()) and exists(select 1 from public.account_roles r where r.user_id=(select auth.uid()) and r.role='organizer'));
create policy organizer_event_update on public.organizer_events for update to authenticated using (organizer_id=(select auth.uid()) and exists(select 1 from public.account_roles r where r.user_id=(select auth.uid()) and r.role='organizer')) with check (organizer_id=(select auth.uid()) and exists(select 1 from public.account_roles r where r.user_id=(select auth.uid()) and r.role='organizer'));
create policy organizer_booking_read on public.organizer_bookings for select to authenticated using (tourist_id=(select auth.uid()) or (exists(select 1 from public.account_roles r where r.user_id=(select auth.uid()) and r.role='organizer') and exists(select 1 from public.organizer_events e where e.id=event_id and e.organizer_id=(select auth.uid()))));
create policy tourist_booking_insert on public.organizer_bookings for insert to authenticated with check (tourist_id=(select auth.uid()) and status='pending' and exists(select 1 from public.account_roles r where r.user_id=(select auth.uid()) and r.role='tourist') and exists(select 1 from public.organizer_events e where e.id=event_id and e.status='published' and e.starts_at>now()));
create policy organizer_booking_decision on public.organizer_bookings for update to authenticated using (status='pending' and exists(select 1 from public.account_roles r where r.user_id=(select auth.uid()) and r.role='organizer') and exists(select 1 from public.organizer_events e where e.id=event_id and e.organizer_id=(select auth.uid()))) with check (status in ('confirmed','rejected') and exists(select 1 from public.account_roles r where r.user_id=(select auth.uid()) and r.role='organizer') and exists(select 1 from public.organizer_events e where e.id=event_id and e.organizer_id=(select auth.uid())));
create policy tourist_booking_cancel on public.organizer_bookings for update to authenticated using (tourist_id=(select auth.uid()) and status in ('pending','confirmed')) with check (tourist_id=(select auth.uid()) and status='cancelled');
create schema if not exists private;
create function private.check_organizer_booking_capacity() returns trigger language plpgsql security invoker set search_path='' as $$
declare event_row public.organizer_events%rowtype; reserved integer;
begin
 if new.status='confirmed' and old.status<>'confirmed' then
  select * into event_row from public.organizer_events where id=new.event_id for update;
  if not found or event_row.organizer_id<>auth.uid() or event_row.status<>'published' or event_row.starts_at<=now() then raise exception 'Event is not available for confirmation'; end if;
  select count(*) into reserved from public.organizer_bookings where event_id=new.event_id and status='confirmed';
  if reserved>=event_row.capacity then raise exception 'Event is full'; end if;
 end if;
 return new;
end $$;
create trigger organizer_booking_capacity before update of status on public.organizer_bookings for each row execute function private.check_organizer_booking_capacity();
create function private.check_organizer_event_change() returns trigger language plpgsql security invoker set search_path='' as $$
begin
 if new.capacity < (select count(*) from public.organizer_bookings where event_id=old.id and status='confirmed') then raise exception 'Capacity cannot be lower than confirmed bookings'; end if;
 if old.status='cancelled' and new.status<>'cancelled' then raise exception 'Cancelled event cannot be reopened'; end if;
 if old.status='published' and new.status='draft' then raise exception 'Published event cannot return to draft'; end if;
 return new;
end $$;
create trigger organizer_event_change before update on public.organizer_events for each row execute function private.check_organizer_event_change();
