-- Taste Jordan: reviewed local meals, guest reservations and verified-booking reviews.
create table public.food_meals (
  id uuid primary key default gen_random_uuid(),
  organizer_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  title text not null check (char_length(trim(title)) between 3 and 100),
  host_name text not null check (char_length(trim(host_name)) between 2 and 80),
  city text not null check (char_length(trim(city)) between 2 and 80),
  menu text not null check (char_length(trim(menu)) between 5 and 2000),
  allergens text not null check (char_length(trim(allergens)) between 3 and 1000),
  dietary_options text not null default '' check (char_length(dietary_options)<=500),
  starts_at timestamptz not null,
  price_jod numeric(8,2) not null check (price_jod > 0 and price_jod <= 500),
  capacity integer not null check (capacity between 1 and 50),
  photo_path text not null default '' check (photo_path = '' or (photo_path like organizer_id::text || '/%' and char_length(photo_path)<=400)),
  safety_acknowledged boolean not null check (safety_acknowledged),
  status text not null default 'pending' check (status in ('pending','approved','rejected','archived')),
  created_at timestamptz not null default now()
);
create table public.food_meal_bookings (
  id uuid primary key default gen_random_uuid(),
  meal_id uuid not null references public.food_meals(id) on delete cascade,
  guest_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  organizer_id uuid not null references auth.users(id) on delete cascade,
  guest_name text not null check (char_length(trim(guest_name)) between 2 and 80),
  meal_title text not null,
  starts_at timestamptz not null,
  party_size integer not null check (party_size between 1 and 50),
  price_jod numeric(8,2) not null,
  status text not null default 'pending' check (status in ('pending','confirmed','declined','cancelled')),
  meeting_instructions text not null default '' check (char_length(meeting_instructions)<=1000),
  created_at timestamptz not null default now()
);
create unique index food_one_active_booking on public.food_meal_bookings(meal_id,guest_id) where status in ('pending','confirmed');
create index food_meals_owner_idx on public.food_meals(organizer_id);
create index food_meals_status_date_idx on public.food_meals(status,starts_at);
create index food_booking_meal_idx on public.food_meal_bookings(meal_id);
create index food_booking_guest_idx on public.food_meal_bookings(guest_id);
create index food_booking_host_idx on public.food_meal_bookings(organizer_id);
create table public.food_meal_reviews (
  booking_id uuid primary key references public.food_meal_bookings(id) on delete cascade,
  meal_id uuid not null references public.food_meals(id) on delete cascade,
  rating integer not null check (rating between 1 and 5),
  comment text not null default '' check (char_length(comment)<=500),
  created_at timestamptz not null default now()
);
create index food_reviews_meal_idx on public.food_meal_reviews(meal_id);
alter table public.food_meals enable row level security;
alter table public.food_meal_bookings enable row level security;
alter table public.food_meal_reviews enable row level security;
revoke all on public.food_meals,public.food_meal_bookings,public.food_meal_reviews from anon,authenticated;
grant select,insert,update on public.food_meals to authenticated;
grant select,insert,update on public.food_meal_bookings to authenticated;
grant select,insert on public.food_meal_reviews to authenticated;
create policy food_meals_read on public.food_meals for select to authenticated using
  (status='approved' or organizer_id=(select auth.uid()) or (select private.tourathi_is_admin()));
create policy food_meals_create on public.food_meals for insert to authenticated with check
  (organizer_id=(select auth.uid()) and status='pending' and starts_at>now() and
   exists(select 1 from public.account_roles r where r.user_id=(select auth.uid()) and r.role='organizer'));
create policy food_meals_edit on public.food_meals for update to authenticated using
  ((organizer_id=(select auth.uid()) and exists(select 1 from public.account_roles r where r.user_id=(select auth.uid()) and r.role='organizer'))
   or (select private.tourathi_is_admin()))
with check ((organizer_id=(select auth.uid()) and exists(select 1 from public.account_roles r where r.user_id=(select auth.uid()) and r.role='organizer'))
   or (select private.tourathi_is_admin()));
create policy food_booking_read on public.food_meal_bookings for select to authenticated using
  (guest_id=(select auth.uid()) or organizer_id=(select auth.uid()));
create policy food_booking_create on public.food_meal_bookings for insert to authenticated with check
  (guest_id=(select auth.uid()) and status='pending' and exists(select 1 from public.account_roles r where r.user_id=(select auth.uid()) and r.role='tourist'));
create policy food_booking_update on public.food_meal_bookings for update to authenticated using
  (guest_id=(select auth.uid()) or organizer_id=(select auth.uid()))
with check (guest_id=(select auth.uid()) or organizer_id=(select auth.uid()));
create policy food_reviews_read on public.food_meal_reviews for select to authenticated using
  (exists(select 1 from public.food_meals m where m.id=meal_id));
create policy food_reviews_insert on public.food_meal_reviews for insert to authenticated with check
  (exists(select 1 from public.food_meal_bookings b where b.id=booking_id and b.meal_id=food_meal_reviews.meal_id and b.guest_id=(select auth.uid()) and b.status='confirmed' and b.starts_at<now()));
-- The privileged triggers run only for a caller authenticated by RLS. They lock the
-- meal to serialize capacity decisions, derive authoritative snapshots and keep
-- private meeting instructions out of the public meal row.
create function private.food_guard_meal() returns trigger language plpgsql security definer set search_path='' as $$
declare caller uuid:=auth.uid(); admin boolean:=private.tourathi_is_admin();
begin
  if caller is null then raise exception 'Authentication required'; end if;
  if tg_op='INSERT' then
    if new.organizer_id<>caller or new.status<>'pending' or new.starts_at<=now() then raise exception 'Invalid meal submission'; end if;
    return new;
  end if;
  if new.id<>old.id or new.organizer_id<>old.organizer_id or new.created_at<>old.created_at then raise exception 'Meal identity cannot change'; end if;
  if admin and caller<>old.organizer_id then
    if (to_jsonb(new)-'status')<>(to_jsonb(old)-'status') or not ((old.status='pending' and new.status in ('approved','rejected')) or (old.status='approved' and new.status='archived')) then raise exception 'Review pending submissions or remove approved listings'; end if;
    if new.status='approved' and new.starts_at<=now() then raise exception 'Meal date has passed'; end if;
  elsif caller=old.organizer_id then
    if new.status not in ('pending','archived') then raise exception 'Meals must be reviewed before publication'; end if;
    if old.status='archived' then raise exception 'Archived meal cannot be edited'; end if;
    if exists(select 1 from public.food_meal_bookings where meal_id=old.id and status in ('pending','confirmed')) then raise exception 'Resolve active bookings before changing this meal'; end if;
    if new.status='pending' and new.starts_at<=now() then raise exception 'Choose a future meal date'; end if;
  else raise exception 'Access denied';
  end if;
  return new;
end $$;
revoke all on function private.food_guard_meal() from public,anon,authenticated;
create trigger food_meal_guard before insert or update on public.food_meals for each row execute function private.food_guard_meal();
create function private.food_guard_booking() returns trigger language plpgsql security definer set search_path='' as $$
declare caller uuid:=auth.uid(); meal public.food_meals%rowtype; taken integer; caller_role text;
begin
  if caller is null then raise exception 'Authentication required'; end if;
  select role into caller_role from public.account_roles where user_id=caller;
  select * into meal from public.food_meals where id=new.meal_id for update;
  if not found then raise exception 'Meal not found'; end if;
  if tg_op='INSERT' then
    if caller_role is distinct from 'tourist' or new.guest_id<>caller or meal.organizer_id=caller or meal.status<>'approved' or meal.starts_at<=now() or new.status<>'pending' or new.party_size>meal.capacity then raise exception 'Meal not available for booking'; end if;
    new.organizer_id:=meal.organizer_id; new.meal_title:=meal.title; new.starts_at:=meal.starts_at; new.price_jod:=meal.price_jod; new.meeting_instructions:='';
  else
    if (to_jsonb(new)-'status'-'meeting_instructions')<>(to_jsonb(old)-'status'-'meeting_instructions') then raise exception 'Booking details cannot be modified'; end if;
    if caller=old.guest_id then
      if old.status not in ('pending','confirmed') or new.status<>'cancelled' or old.starts_at<=now() then raise exception 'Booking cannot be cancelled'; end if;
      new.meeting_instructions:='';
    elsif caller=old.organizer_id and caller_role='organizer' then
      if old.status<>'pending' or new.status not in ('confirmed','declined') then raise exception 'Only pending bookings can be decided'; end if;
      if new.status='confirmed' then
        if meal.status<>'approved' or meal.starts_at<=now() or char_length(trim(new.meeting_instructions))<3 then raise exception 'Provide private meeting instructions for a future approved meal'; end if;
        select coalesce(sum(party_size),0)::integer into taken from public.food_meal_bookings where meal_id=meal.id and status='confirmed';
        if taken+new.party_size>meal.capacity then raise exception 'Not enough remaining seats'; end if;
      else new.meeting_instructions:='';
      end if;
    else raise exception 'Access denied';
    end if;
  end if;
  return new;
end $$;
revoke all on function private.food_guard_booking() from public,anon,authenticated;
create trigger food_booking_guard before insert or update on public.food_meal_bookings for each row execute function private.food_guard_booking();
alter table public.content_reports drop constraint content_reports_content_type_check;
alter table public.content_reports add constraint content_reports_content_type_check check(content_type in ('community_story','journal_entry','journal_comment','group_message','food_meal'));

insert into storage.buckets (id,name,public,file_size_limit,allowed_mime_types)
values ('food-meal-photos','food-meal-photos',false,5242880,array['image/jpeg','image/png','image/webp'])
on conflict (id) do nothing;
create policy food_photo_upload on storage.objects for insert to authenticated with check
(bucket_id='food-meal-photos' and (storage.foldername(name))[1]=(select auth.uid())::text
and exists(select 1 from public.account_roles r where r.user_id=(select auth.uid()) and r.role='organizer'));
create policy food_photo_read on storage.objects for select to authenticated using
(bucket_id='food-meal-photos' and ((storage.foldername(name))[1]=(select auth.uid())::text
or (select private.tourathi_is_admin()) or exists(select 1 from public.food_meals m where m.photo_path=name and m.status='approved')));
create policy food_photo_delete on storage.objects for delete to authenticated using
(bucket_id='food-meal-photos' and (storage.foldername(name))[1]=(select auth.uid())::text
and not exists(select 1 from public.food_meals m where m.photo_path=name));
