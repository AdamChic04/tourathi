-- Public profiles, follows, blocks, photo stories, private chats, home cooks, phone
-- numbers, account deletion, and browsing without an account.
--
-- Safe to run more than once. It removes no posts, stories, messages or bookings.
-- Existing accounts get a profile named "traveler_…": their real name is NOT made
-- public by this file. Each person chooses the public name in Edit profile.
begin;

create schema if not exists private;
grant usage on schema private to authenticated;

-- ---------------------------------------------------------------- profiles
create table if not exists public.social_profiles (
  user_id uuid primary key references auth.users(id) on delete cascade,
  username text not null constraint social_username_shape check (username ~ '^[a-z0-9_.]{3,30}$'),
  display_name text not null default '' check (char_length(display_name) <= 80),
  bio text not null default '' check (char_length(bio) <= 300),
  avatar_path text check (avatar_path is null or avatar_path like user_id::text || '/%'),
  created_at timestamptz not null default now()
);
create unique index if not exists social_profiles_username_key on public.social_profiles(username);

-- Phone numbers are private: the owner and an administrator only.
create table if not exists public.account_contacts (
  user_id uuid primary key references auth.users(id) on delete cascade,
  phone text not null check (phone ~ '^\+[1-9][0-9]{7,14}$'),
  updated_at timestamptz not null default now()
);

create table if not exists public.social_follows (
  follower_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  following_id uuid not null references auth.users(id) on delete cascade,
  created_at timestamptz not null default now(),
  primary key (follower_id, following_id), check (follower_id <> following_id)
);
create index if not exists social_follows_following_idx on public.social_follows(following_id, created_at desc);

create table if not exists public.social_blocks (
  blocker_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  blocked_id uuid not null references auth.users(id) on delete cascade,
  created_at timestamptz not null default now(),
  primary key (blocker_id, blocked_id), check (blocker_id <> blocked_id)
);
create index if not exists social_blocks_blocked_idx on public.social_blocks(blocked_id);

-- Whether either of the caller and [other] has blocked the other.
create or replace function private.social_blocked(other uuid) returns boolean
language sql stable security definer set search_path='' as $$
  select exists(select 1 from public.social_blocks b
    where (b.blocker_id=auth.uid() and b.blocked_id=other) or (b.blocker_id=other and b.blocked_id=auth.uid()))
$$;
-- Only whether [other] blocked the caller, so that people can still unblock.
create or replace function private.social_blocked_me(other uuid) returns boolean
language sql stable security definer set search_path='' as $$
  select exists(select 1 from public.social_blocks b where b.blocker_id=other and b.blocked_id=auth.uid())
$$;
revoke all on function private.social_blocked(uuid), private.social_blocked_me(uuid) from public, anon;
grant execute on function private.social_blocked(uuid), private.social_blocked_me(uuid) to authenticated;

create or replace function private.social_free_username(full_name text, id uuid) returns text
language plpgsql security definer set search_path='' as $$
declare base text; candidate text; tries integer := 0;
begin
  base := left(trim(both '.' from regexp_replace(lower(coalesce(full_name,'')), '[^a-z0-9]+', '.', 'g')), 20);
  if char_length(base) < 3 then base := 'traveler'; candidate := 'traveler_' || left(replace(id::text,'-',''), 8);
  else candidate := base; end if;
  while exists(select 1 from public.social_profiles p where p.username=candidate) loop
    tries := tries + 1;
    candidate := base || '_' || left(md5(id::text || tries::text), 6);
  end loop;
  return candidate;
end $$;
revoke all on function private.social_free_username(text,uuid) from public, anon, authenticated;

insert into public.social_profiles(user_id, username)
  select u.id, private.social_free_username('', u.id) from auth.users u
  where not exists(select 1 from public.social_profiles p where p.user_id=u.id);

-- New accounts: the sign-up form says that the name is public and the phone is not.
create or replace function public.tourathi_create_user_profile()
returns trigger language plpgsql security definer set search_path = ''
as $$
declare full_name text := left(coalesce(new.raw_user_meta_data ->> 'full_name', ''), 120);
        phone text := coalesce(new.raw_user_meta_data ->> 'phone', '');
begin
  insert into public.profiles (id, full_name) values (new.id, full_name);
  insert into public.account_roles (user_id, role) values (new.id, 'tourist');
  insert into public.social_profiles (user_id, username, display_name)
    values (new.id, private.social_free_username(full_name, new.id), left(full_name, 80));
  -- A number that is not valid must never stop someone from signing up.
  if phone ~ '^\+[1-9][0-9]{7,14}$' then
    insert into public.account_contacts (user_id, phone) values (new.id, phone);
  end if;
  return new;
end;
$$;
revoke execute on function public.tourathi_create_user_profile() from public, anon, authenticated;

alter table public.social_profiles enable row level security;
alter table public.account_contacts enable row level security;
alter table public.social_follows enable row level security;
alter table public.social_blocks enable row level security;
revoke all on public.social_profiles, public.account_contacts, public.social_follows, public.social_blocks from public, anon, authenticated;
grant select, update(username, display_name, bio, avatar_path) on public.social_profiles to authenticated;
grant select, insert(user_id, phone), update(phone, updated_at), delete on public.account_contacts to authenticated;
grant select, insert(following_id), delete on public.social_follows to authenticated;
grant select, insert(blocked_id), delete on public.social_blocks to authenticated;

drop policy if exists social_profile_read on public.social_profiles;
create policy social_profile_read on public.social_profiles for select to authenticated using (not private.social_blocked_me(user_id));
drop policy if exists social_profile_edit on public.social_profiles;
create policy social_profile_edit on public.social_profiles for update to authenticated using (user_id=(select auth.uid())) with check (user_id=(select auth.uid()));
drop policy if exists contact_read on public.account_contacts;
create policy contact_read on public.account_contacts for select to authenticated using (user_id=(select auth.uid()) or (select private.tourathi_is_admin()));
drop policy if exists contact_add on public.account_contacts;
create policy contact_add on public.account_contacts for insert to authenticated with check (user_id=(select auth.uid()));
drop policy if exists contact_edit on public.account_contacts;
create policy contact_edit on public.account_contacts for update to authenticated using (user_id=(select auth.uid())) with check (user_id=(select auth.uid()));
drop policy if exists contact_remove on public.account_contacts;
create policy contact_remove on public.account_contacts for delete to authenticated using (user_id=(select auth.uid()));
drop policy if exists follow_read on public.social_follows;
create policy follow_read on public.social_follows for select to authenticated using (true);
drop policy if exists follow_add on public.social_follows;
create policy follow_add on public.social_follows for insert to authenticated with check (follower_id=(select auth.uid()) and not private.social_blocked(following_id));
drop policy if exists follow_remove on public.social_follows;
create policy follow_remove on public.social_follows for delete to authenticated using (follower_id=(select auth.uid()) or following_id=(select auth.uid()));
drop policy if exists block_read on public.social_blocks;
create policy block_read on public.social_blocks for select to authenticated using (blocker_id=(select auth.uid()));
drop policy if exists block_add on public.social_blocks;
create policy block_add on public.social_blocks for insert to authenticated with check (blocker_id=(select auth.uid()));
drop policy if exists block_remove on public.social_blocks;
create policy block_remove on public.social_blocks for delete to authenticated using (blocker_id=(select auth.uid()));

create or replace function private.social_after_block() returns trigger language plpgsql security definer set search_path='' as $$
begin
  delete from public.social_follows where (follower_id=new.blocker_id and following_id=new.blocked_id) or (follower_id=new.blocked_id and following_id=new.blocker_id);
  return new;
end $$;
revoke all on function private.social_after_block() from public, anon, authenticated;
drop trigger if exists social_after_block on public.social_blocks;
create trigger social_after_block after insert on public.social_blocks for each row execute function private.social_after_block();

drop policy if exists "tourathi avatar public profile read" on storage.objects;
create policy "tourathi avatar public profile read" on storage.objects for select to authenticated using (
  bucket_id='profile-avatars' and exists(select 1 from public.social_profiles p where p.avatar_path=storage.objects.name));

-- ------------------------------------------------------------------- posts
drop policy if exists "Community reads shared journal entries" on public.travel_journal_entries;
create policy "Community reads shared journal entries" on public.travel_journal_entries
  for select to authenticated using (visibility='shared' and not private.social_blocked(user_id));
drop policy if exists "Admins remove shared entries" on public.travel_journal_entries;
create policy "Admins remove shared entries" on public.travel_journal_entries
  for delete to authenticated using (visibility='shared' and (select private.tourathi_is_admin()));
grant select, insert, update, delete on public.travel_journal_entries to authenticated;
grant select, insert, delete on public.travel_journal_likes, public.travel_journal_comments to authenticated;
drop policy if exists "Writers, post owners and admins remove comments" on public.travel_journal_comments;
create policy "Writers, post owners and admins remove comments" on public.travel_journal_comments for delete to authenticated using (
  user_id=(select auth.uid()) or (select private.tourathi_is_admin())
  or exists(select 1 from public.travel_journal_entries e where e.id=entry_id and e.user_id=(select auth.uid())));
create index if not exists travel_journal_likes_user_idx on public.travel_journal_likes(user_id);

-- Counts for a page of posts in one request. Runs with the caller's own rights.
create or replace function public.social_post_stats(ids text[])
returns table(entry_id text, likes bigint, comments bigint, liked boolean)
language sql stable security invoker set search_path='' as $$
  select e.id, (select count(*) from public.travel_journal_likes l where l.entry_id=e.id),
    (select count(*) from public.travel_journal_comments c where c.entry_id=e.id),
    exists(select 1 from public.travel_journal_likes l where l.entry_id=e.id and l.user_id=auth.uid())
  from public.travel_journal_entries e where e.id = any(ids[1:60])
$$;
revoke all on function public.social_post_stats(text[]) from public, anon;
grant execute on function public.social_post_stats(text[]) to authenticated;

-- ----------------------------------------------------------------- stories
alter table public.portal_stories add column if not exists photo_path text;
alter table public.portal_stories drop constraint if exists portal_stories_body_check;
alter table public.portal_stories drop constraint if exists portal_stories_destination_check;
alter table public.portal_stories drop constraint if exists portal_story_content;
alter table public.portal_stories add constraint portal_story_content check (
  char_length(body) <= 300 and (photo_path is not null or char_length(trim(body)) >= 1));
alter table public.portal_stories drop constraint if exists portal_story_place;
alter table public.portal_stories add constraint portal_story_place check (char_length(destination) <= 120);
alter table public.portal_stories drop constraint if exists portal_story_own_photo;
alter table public.portal_stories add constraint portal_story_own_photo check (photo_path is null or photo_path like user_id::text || '/%');
alter table public.portal_stories alter column destination set default '';
drop policy if exists "active community stories" on public.portal_stories;
create policy "active community stories" on public.portal_stories for select to authenticated using (
  user_id=(select auth.uid()) or (created_at > now()-interval '24 hours' and not private.social_blocked(user_id)));
drop policy if exists "admin delete stories" on public.portal_stories;
create policy "admin delete stories" on public.portal_stories for delete to authenticated using ((select private.tourathi_is_admin()));

create table if not exists public.portal_story_views (
  story_id uuid not null references public.portal_stories(id) on delete cascade,
  viewer_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  created_at timestamptz not null default now(),
  primary key (story_id, viewer_id)
);
create index if not exists portal_story_views_viewer_idx on public.portal_story_views(viewer_id);
alter table public.portal_story_views enable row level security;
revoke all on public.portal_story_views from public, anon, authenticated;
grant select, insert(story_id) on public.portal_story_views to authenticated;
drop policy if exists story_view_read on public.portal_story_views;
create policy story_view_read on public.portal_story_views for select to authenticated using (
  viewer_id=(select auth.uid()) or exists(select 1 from public.portal_stories s where s.id=story_id and s.user_id=(select auth.uid())));
drop policy if exists story_view_add on public.portal_story_views;
create policy story_view_add on public.portal_story_views for insert to authenticated with check (
  viewer_id=(select auth.uid()) and exists(select 1 from public.portal_stories s where s.id=story_id));

insert into storage.buckets (id,name,public,file_size_limit,allowed_mime_types) values
  ('story-media','story-media',false,10485760,array['image/jpeg','image/png','image/webp']),
  ('chat-media','chat-media',false,10485760,array['image/jpeg','image/png','image/webp'])
on conflict (id) do nothing;
drop policy if exists story_photo_add on storage.objects;
create policy story_photo_add on storage.objects for insert to authenticated with check (
  bucket_id in ('story-media','chat-media') and (storage.foldername(name))[1]=(select auth.uid())::text);
drop policy if exists story_photo_remove on storage.objects;
create policy story_photo_remove on storage.objects for delete to authenticated using (
  bucket_id in ('story-media','chat-media') and (storage.foldername(name))[1]=(select auth.uid())::text);
drop policy if exists story_photo_read on storage.objects;
create policy story_photo_read on storage.objects for select to authenticated using (
  bucket_id='story-media' and ((storage.foldername(name))[1]=(select auth.uid())::text
    or exists(select 1 from public.portal_stories s where s.photo_path=storage.objects.name)));

-- ----------------------------------------------------------- private chats
create table if not exists public.direct_threads (
  id uuid primary key default gen_random_uuid(),
  user_a uuid not null references auth.users(id) on delete cascade,
  user_b uuid not null references auth.users(id) on delete cascade,
  last_message_at timestamptz not null default now(),
  created_at timestamptz not null default now(),
  check (user_a < user_b), unique (user_a, user_b)
);
create index if not exists direct_threads_b_idx on public.direct_threads(user_b, last_message_at desc);
create index if not exists direct_threads_a_idx on public.direct_threads(user_a, last_message_at desc);
create table if not exists public.direct_messages (
  id uuid primary key default gen_random_uuid(),
  thread_id uuid not null references public.direct_threads(id) on delete cascade,
  sender_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  body text not null default '' check (char_length(body) <= 2000),
  photo_path text check (photo_path is null or photo_path like sender_id::text || '/%'),
  entry_id text references public.travel_journal_entries(id) on delete set null,
  created_at timestamptz not null default now(),
  read_at timestamptz
);
create index if not exists direct_messages_recent on public.direct_messages(thread_id, created_at desc);
create index if not exists direct_messages_unread on public.direct_messages(thread_id) where read_at is null;
create index if not exists direct_messages_sender on public.direct_messages(sender_id);
create index if not exists direct_messages_entry on public.direct_messages(entry_id);
alter table public.direct_threads enable row level security;
alter table public.direct_messages enable row level security;
revoke all on public.direct_threads, public.direct_messages from public, anon, authenticated;
grant select, insert(user_a, user_b) on public.direct_threads to authenticated;
grant select, insert(thread_id, body, photo_path, entry_id), update(read_at), delete on public.direct_messages to authenticated;
drop policy if exists thread_read on public.direct_threads;
create policy thread_read on public.direct_threads for select to authenticated using ((select auth.uid()) in (user_a, user_b));
drop policy if exists thread_start on public.direct_threads;
create policy thread_start on public.direct_threads for insert to authenticated with check (
  (select auth.uid()) in (user_a, user_b)
  and not private.social_blocked(case when user_a=(select auth.uid()) then user_b else user_a end));
drop policy if exists message_read on public.direct_messages;
create policy message_read on public.direct_messages for select to authenticated using (
  exists(select 1 from public.direct_threads t where t.id=thread_id and (select auth.uid()) in (t.user_a, t.user_b)));
drop policy if exists message_send on public.direct_messages;
create policy message_send on public.direct_messages for insert to authenticated with check (
  sender_id=(select auth.uid()) and exists(select 1 from public.direct_threads t where t.id=thread_id
    and (select auth.uid()) in (t.user_a, t.user_b)
    and not private.social_blocked(case when t.user_a=(select auth.uid()) then t.user_b else t.user_a end)));
drop policy if exists message_seen on public.direct_messages;
create policy message_seen on public.direct_messages for update to authenticated using (
  sender_id<>(select auth.uid()) and exists(select 1 from public.direct_threads t where t.id=thread_id and (select auth.uid()) in (t.user_a, t.user_b)))
  with check (sender_id<>(select auth.uid()));
drop policy if exists message_unsend on public.direct_messages;
create policy message_unsend on public.direct_messages for delete to authenticated using (sender_id=(select auth.uid()));

create or replace function private.direct_message_guard() returns trigger language plpgsql security definer set search_path='' as $$
begin
  if char_length(trim(new.body))=0 and new.photo_path is null and new.entry_id is null then raise exception 'Empty message'; end if;
  if (select count(*) from public.direct_messages m where m.sender_id=new.sender_id and m.created_at>now()-interval '1 minute') >= 40 then
    raise exception 'Too many messages. Please wait a minute.'; end if;
  new.created_at := now(); new.read_at := null;
  update public.direct_threads set last_message_at=now() where id=new.thread_id;
  return new;
end $$;
revoke all on function private.direct_message_guard() from public, anon, authenticated;
drop trigger if exists direct_message_guard on public.direct_messages;
create trigger direct_message_guard before insert on public.direct_messages for each row execute function private.direct_message_guard();

drop policy if exists chat_photo_read on storage.objects;
create policy chat_photo_read on storage.objects for select to authenticated using (
  bucket_id='chat-media' and ((storage.foldername(name))[1]=(select auth.uid())::text
    or exists(select 1 from public.direct_messages m where m.photo_path=storage.objects.name)));

-- The caller's chats, newest first, with the last message and the unread count.
create or replace function public.direct_inbox()
returns table(thread_id uuid, other_id uuid, last_body text, last_photo boolean, last_post boolean, last_sender uuid, last_at timestamptz, unread bigint)
language sql stable security invoker set search_path='' as $$
  select t.id, case when t.user_a=auth.uid() then t.user_b else t.user_a end,
    m.body, m.photo_path is not null, m.entry_id is not null, m.sender_id, m.created_at,
    (select count(*) from public.direct_messages u where u.thread_id=t.id and u.read_at is null and u.sender_id<>auth.uid())
  from public.direct_threads t
  join lateral (select * from public.direct_messages x where x.thread_id=t.id order by x.created_at desc limit 1) m on true
  where auth.uid() in (t.user_a, t.user_b)
  order by m.created_at desc limit 100
$$;
revoke all on function public.direct_inbox() from public, anon;
grant execute on function public.direct_inbox() to authenticated;

-- -------------------------------------------------------------- home cooks
create table if not exists public.home_cooks (
  user_id uuid primary key default auth.uid() references auth.users(id) on delete cascade,
  display_name text not null check (char_length(trim(display_name)) between 2 and 80),
  governorate text not null check (governorate in ('Amman','Irbid','Zarqa','Balqa','Madaba','Karak','Tafilah','Ma''an','Aqaba','Jerash','Ajloun','Mafraq')),
  area text not null default '' check (char_length(area) <= 80),
  about text not null check (char_length(trim(about)) between 20 and 600),
  specialties text not null check (char_length(trim(specialties)) between 3 and 300),
  languages text not null default '' check (char_length(languages) <= 120),
  -- Only filled in when the cook chooses to show the number to signed-in guests.
  public_phone text check (public_phone is null or public_phone ~ '^\+[1-9][0-9]{7,14}$'),
  photo_path text check (photo_path is null or photo_path like user_id::text || '/%'),
  safety_acknowledged boolean not null check (safety_acknowledged),
  status text not null default 'pending' check (status in ('pending','approved','rejected','paused')),
  created_at timestamptz not null default now()
);
create index if not exists home_cooks_status_idx on public.home_cooks(status, governorate);
alter table public.home_cooks enable row level security;
revoke all on public.home_cooks from public, anon, authenticated;
grant select, insert, update on public.home_cooks to authenticated;
drop policy if exists cook_read on public.home_cooks;
create policy cook_read on public.home_cooks for select to authenticated using (
  (status='approved' and not private.social_blocked(user_id)) or user_id=(select auth.uid()) or (select private.tourathi_is_admin()));
drop policy if exists cook_apply on public.home_cooks;
create policy cook_apply on public.home_cooks for insert to authenticated with check (user_id=(select auth.uid()) and status='pending');
drop policy if exists cook_edit on public.home_cooks;
create policy cook_edit on public.home_cooks for update to authenticated
  using (user_id=(select auth.uid()) or (select private.tourathi_is_admin()))
  with check (user_id=(select auth.uid()) or (select private.tourathi_is_admin()));

create or replace function private.home_cook_guard() returns trigger language plpgsql security definer set search_path='' as $$
begin
  if auth.uid() is null then raise exception 'Authentication required'; end if;
  if tg_op='INSERT' then
    if new.status<>'pending' then raise exception 'A cook must be reviewed first'; end if;
    if not exists(select 1 from public.account_contacts c where c.user_id=new.user_id) then raise exception 'Add a phone number first'; end if;
    return new;
  end if;
  if new.user_id<>old.user_id or new.created_at<>old.created_at then raise exception 'Cook identity cannot change'; end if;
  if auth.uid()=old.user_id then
    if new.status<>old.status and not ((old.status='approved' and new.status='paused') or (old.status='paused' and new.status='approved') or (old.status='rejected' and new.status='pending')) then
      raise exception 'Only an administrator can approve a cook'; end if;
  elsif private.tourathi_is_admin() then
    if (to_jsonb(new)-'status')<>(to_jsonb(old)-'status') or new.status not in ('approved','rejected') then raise exception 'An administrator can only approve or reject'; end if;
  else raise exception 'Access denied'; end if;
  return new;
end $$;
revoke all on function private.home_cook_guard() from public, anon, authenticated;
drop trigger if exists home_cook_guard on public.home_cooks;
create trigger home_cook_guard before insert or update on public.home_cooks for each row execute function private.home_cook_guard();

-- Organizers, as before, and now approved home cooks may offer meals.
create or replace function private.food_can_host(who uuid) returns boolean language sql stable security definer set search_path='' as $$
  select exists(select 1 from public.account_roles r where r.user_id=who and r.role='organizer')
      or exists(select 1 from public.home_cooks c where c.user_id=who and c.status in ('approved','paused'))
$$;
revoke all on function private.food_can_host(uuid) from public, anon;
grant execute on function private.food_can_host(uuid) to authenticated;
drop policy if exists food_meals_create on public.food_meals;
create policy food_meals_create on public.food_meals for insert to authenticated with check
  (organizer_id=(select auth.uid()) and status='pending' and starts_at>now() and private.food_can_host((select auth.uid())));
drop policy if exists food_meals_edit on public.food_meals;
create policy food_meals_edit on public.food_meals for update to authenticated
  using ((organizer_id=(select auth.uid()) and private.food_can_host((select auth.uid()))) or (select private.tourathi_is_admin()))
  with check ((organizer_id=(select auth.uid()) and private.food_can_host((select auth.uid()))) or (select private.tourathi_is_admin()));
drop policy if exists food_photo_upload on storage.objects;
create policy food_photo_upload on storage.objects for insert to authenticated with check
  (bucket_id='food-meal-photos' and (storage.foldername(name))[1]=(select auth.uid())::text
   and (private.food_can_host((select auth.uid())) or exists(select 1 from public.home_cooks c where c.user_id=(select auth.uid()))));
drop policy if exists food_cook_photo_read on storage.objects;
create policy food_cook_photo_read on storage.objects for select to authenticated using
  (bucket_id='food-meal-photos' and exists(select 1 from public.home_cooks c where c.photo_path=storage.objects.name));

-- The same booking rules as before; only "may this person decide" now includes home cooks.
create or replace function private.food_guard_booking() returns trigger language plpgsql security definer set search_path='' as $$
declare caller uuid:=auth.uid(); meal public.food_meals%rowtype; taken integer; caller_role text;
begin
  if caller is null then raise exception 'Authentication required'; end if;
  select role into caller_role from public.account_roles where user_id=caller;
  select * into meal from public.food_meals where id=new.meal_id for update;
  if not found then raise exception 'Meal not found'; end if;
  if tg_op='INSERT' then
    if caller_role is distinct from 'tourist' or new.guest_id<>caller or meal.organizer_id=caller or meal.status<>'approved' or meal.starts_at<=now() or new.status<>'pending' or new.party_size>meal.capacity
      or private.social_blocked(meal.organizer_id) then raise exception 'Meal not available for booking'; end if;
    new.organizer_id:=meal.organizer_id; new.meal_title:=meal.title; new.starts_at:=meal.starts_at; new.price_jod:=meal.price_jod; new.meeting_instructions:='';
  else
    if (to_jsonb(new)-'status'-'meeting_instructions')<>(to_jsonb(old)-'status'-'meeting_instructions') then raise exception 'Booking details cannot be modified'; end if;
    if caller=old.guest_id then
      if old.status not in ('pending','confirmed') or new.status<>'cancelled' or old.starts_at<=now() then raise exception 'Booking cannot be cancelled'; end if;
      new.meeting_instructions:='';
    elsif caller=old.organizer_id and private.food_can_host(caller) then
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
revoke all on function private.food_guard_booking() from public, anon, authenticated;

-- ------------------------------------------------------ trips on WhatsApp
-- A number that the organizer chooses to publish with a trip.
alter table public.organizer_events add column if not exists whatsapp text;
alter table public.organizer_events drop constraint if exists organizer_event_whatsapp;
alter table public.organizer_events add constraint organizer_event_whatsapp check (whatsapp is null or whatsapp ~ '^\+[1-9][0-9]{7,14}$');
grant insert(whatsapp), update(whatsapp) on public.organizer_events to authenticated;

-- ----------------------------------------------------------------- reports
alter table public.content_reports drop constraint if exists content_reports_content_type_check;
alter table public.content_reports add constraint content_reports_content_type_check check (content_type in
  ('community_story','journal_entry','journal_comment','group_message','food_meal','direct_message','profile','home_cook'));
drop policy if exists "admin removes group messages" on public.portal_group_messages;
create policy "admin removes group messages" on public.portal_group_messages for delete to authenticated using ((select private.tourathi_is_admin()));

-- ------------------------------------------------- browsing without account
-- Visitors who have not signed in may read what is already published. Nothing
-- written by travelers (posts, stories, profiles, chats) and no phone number is open.
grant usage on schema public to anon;
grant select on public.places, public.place_visit_facts, public.organizer_events, public.marketplace_products, public.food_meals, public.food_meal_reviews to anon;
revoke all on public.home_cooks from anon;
grant select(user_id, display_name, governorate, area, about, specialties, languages, status, created_at, photo_path) on public.home_cooks to anon;
drop policy if exists guest_places on public.places;
create policy guest_places on public.places for select to anon using (is_published);
drop policy if exists guest_facts on public.place_visit_facts;
create policy guest_facts on public.place_visit_facts for select to anon using (true);
drop policy if exists guest_events on public.organizer_events;
create policy guest_events on public.organizer_events for select to anon using (status='published');
drop policy if exists guest_products on public.marketplace_products;
create policy guest_products on public.marketplace_products for select to anon using (published);
drop policy if exists guest_meals on public.food_meals;
create policy guest_meals on public.food_meals for select to anon using (status='approved');
drop policy if exists guest_reviews on public.food_meal_reviews;
create policy guest_reviews on public.food_meal_reviews for select to anon using (exists(select 1 from public.food_meals m where m.id=meal_id));
drop policy if exists guest_cooks on public.home_cooks;
create policy guest_cooks on public.home_cooks for select to anon using (status='approved');
drop policy if exists guest_food_photos on storage.objects;
create policy guest_food_photos on storage.objects for select to anon using (bucket_id='food-meal-photos' and (
  exists(select 1 from public.food_meals m where m.photo_path=storage.objects.name and m.status='approved')
  or exists(select 1 from public.home_cooks c where c.photo_path=storage.objects.name and c.status='approved')));

-- -------------------------------------------------------- deleting account
-- Removes the caller's own account; every table above and before deletes its rows
-- with it. The app removes the person's photos first, through the storage service.
create or replace function public.delete_my_account() returns void language plpgsql security definer set search_path='' as $$
begin
  if auth.uid() is null then raise exception 'Authentication required'; end if;
  if exists(select 1 from public.account_roles where user_id=auth.uid() and role='admin') then
    raise exception 'An administrator account cannot be deleted in the app'; end if;
  delete from auth.users where id=auth.uid();
end $$;
revoke all on function public.delete_my_account() from public, anon;
grant execute on function public.delete_my_account() to authenticated;

-- First step of deleting an account: refuses administrators before anything is
-- touched, and removes meal listings, whose photos can't be deleted while listed.
create or replace function public.prepare_account_deletion() returns void language plpgsql security definer set search_path='' as $$
begin
  if auth.uid() is null then raise exception 'Authentication required'; end if;
  if exists(select 1 from public.account_roles where user_id=auth.uid() and role='admin') then
    raise exception 'An administrator account cannot be deleted in the app'; end if;
  delete from public.food_meals where organizer_id=auth.uid();
  delete from public.home_cooks where user_id=auth.uid();
end $$;
revoke all on function public.prepare_account_deletion() from public, anon;
grant execute on function public.prepare_account_deletion() to authenticated;

notify pgrst, 'reload schema';
commit;
