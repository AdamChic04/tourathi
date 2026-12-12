create schema if not exists private;
create function private.tourathi_is_admin() returns boolean language sql stable security definer set search_path='' as $$
 select auth.uid() is not null and exists(select 1 from public.account_roles where user_id=auth.uid() and role='admin')
$$;
revoke all on function private.tourathi_is_admin() from public,anon;
grant usage on schema private to authenticated;
grant execute on function private.tourathi_is_admin() to authenticated;
grant select on public.account_roles,public.profiles,public.places,public.content_reports to authenticated;
grant update(role) on public.account_roles to authenticated;
grant update(is_published,description_en,description_ar) on public.places to authenticated;
grant update(status) on public.content_reports to authenticated;
create policy portal_admin_roles_read on public.account_roles for select to authenticated using ((select private.tourathi_is_admin()));
create policy portal_admin_roles_change on public.account_roles for update to authenticated using ((select private.tourathi_is_admin()) and role<>'admin' and user_id<>auth.uid()) with check ((select private.tourathi_is_admin()) and role in ('tourist','organizer','seller') and user_id<>auth.uid());
create policy portal_admin_profiles_read on public.profiles for select to authenticated using ((select private.tourathi_is_admin()));
create policy portal_admin_places_read on public.places for select to authenticated using ((select private.tourathi_is_admin()));
create policy portal_admin_places_change on public.places for update to authenticated using ((select private.tourathi_is_admin())) with check ((select private.tourathi_is_admin()));
create table public.portal_role_audit (
 id uuid primary key default gen_random_uuid(), actor_id uuid not null, target_id uuid not null,
 old_role text not null,new_role text not null,created_at timestamptz not null default now()
);
alter table public.portal_role_audit enable row level security;
revoke all on public.portal_role_audit from public,anon,authenticated;
grant select on public.portal_role_audit to authenticated;
create policy portal_audit_admin_read on public.portal_role_audit for select to authenticated using ((select private.tourathi_is_admin()));
create function private.portal_audit_role() returns trigger language plpgsql security definer set search_path='' as $$
begin
 if old.role<>new.role and auth.uid() is not null then
  if not private.tourathi_is_admin() then raise exception 'Admin required';end if;
  insert into public.portal_role_audit(actor_id,target_id,old_role,new_role) values(auth.uid(),new.user_id,old.role,new.role);
 end if;return new;
end $$;
revoke all on function private.portal_audit_role() from public,anon,authenticated;
create trigger portal_audit_role_change after update of role on public.account_roles for each row execute function private.portal_audit_role();
create table public.portal_booking_messages (
 id uuid primary key default gen_random_uuid(),booking_id uuid not null references public.organizer_bookings(id) on delete cascade,
 sender_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
 body text not null check(char_length(trim(body)) between 1 and 2000),created_at timestamptz not null default now()
);
create index portal_booking_messages_booking_idx on public.portal_booking_messages(booking_id,created_at);
alter table public.portal_booking_messages enable row level security;
revoke all on public.portal_booking_messages from public,anon,authenticated;
grant select on public.portal_booking_messages to authenticated;
grant insert(booking_id,body) on public.portal_booking_messages to authenticated;
create policy portal_booking_messages_read on public.portal_booking_messages for select to authenticated using(exists(select 1 from public.organizer_bookings b where b.id=booking_id));
create policy portal_booking_messages_send on public.portal_booking_messages for insert to authenticated with check(sender_id=auth.uid() and exists(select 1 from public.organizer_bookings b where b.id=booking_id and b.status in ('pending','confirmed')));
create table public.portal_attendance (
 booking_id uuid primary key references public.organizer_bookings(id) on delete cascade,
 checked_by uuid not null default auth.uid() references auth.users(id),checked_at timestamptz not null default now()
);
alter table public.portal_attendance enable row level security;
revoke all on public.portal_attendance from public,anon,authenticated;
grant select on public.portal_attendance to authenticated;
grant insert(booking_id) on public.portal_attendance to authenticated;
create policy portal_attendance_read on public.portal_attendance for select to authenticated using(exists(select 1 from public.organizer_bookings b where b.id=booking_id));
create policy portal_attendance_insert on public.portal_attendance for insert to authenticated with check(checked_by=auth.uid() and exists(select 1 from public.account_roles where user_id=auth.uid() and role='organizer') and exists(select 1 from public.organizer_bookings b join public.organizer_events e on e.id=b.event_id where b.id=booking_id and b.status='confirmed' and e.status='published' and e.organizer_id=auth.uid()));
create table public.portal_vendor_requests (
 id uuid primary key default gen_random_uuid(),event_id uuid not null references public.organizer_events(id) on delete cascade,
 vendor_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
 business_name text not null check(char_length(trim(business_name)) between 2 and 120),
 description text not null default '' check(char_length(description)<=1000),
 status text not null default 'pending' check(status in ('pending','approved','rejected')),
 stall text check(char_length(stall)<=80),created_at timestamptz not null default now(),unique(event_id,vendor_id)
);
create index portal_vendor_event_idx on public.portal_vendor_requests(event_id);
create index portal_vendor_owner_idx on public.portal_vendor_requests(vendor_id);
create unique index portal_vendor_stall_unique on public.portal_vendor_requests(event_id,lower(trim(stall))) where status='approved' and stall is not null;
alter table public.portal_vendor_requests enable row level security;
revoke all on public.portal_vendor_requests from public,anon,authenticated;
grant select on public.portal_vendor_requests to authenticated;
grant insert(event_id,business_name,description),update(status,stall) on public.portal_vendor_requests to authenticated;
create policy portal_vendor_read on public.portal_vendor_requests for select to authenticated using(vendor_id=auth.uid() or exists(select 1 from public.organizer_events e where e.id=event_id and e.organizer_id=auth.uid()));
create policy portal_vendor_apply on public.portal_vendor_requests for insert to authenticated with check(vendor_id=auth.uid() and status='pending' and stall is null and exists(select 1 from public.account_roles where user_id=auth.uid() and role='organizer') and exists(select 1 from public.organizer_events e where e.id=event_id and e.kind='market' and e.status='published' and e.starts_at>now() and e.organizer_id<>auth.uid()));
create policy portal_vendor_decision on public.portal_vendor_requests for update to authenticated using(exists(select 1 from public.account_roles where user_id=auth.uid() and role='organizer') and exists(select 1 from public.organizer_events e where e.id=event_id and e.organizer_id=auth.uid())) with check(status in ('approved','rejected') and (status<>'approved' or length(trim(stall))>0 and stall is not null) and exists(select 1 from public.account_roles where user_id=auth.uid() and role='organizer') and exists(select 1 from public.organizer_events e where e.id=event_id and e.organizer_id=auth.uid()));
