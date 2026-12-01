-- Apply in a development Supabase project before testing the portal.
-- Private avatars: only the owner may access their objects.
insert into storage.buckets (id,name,public,file_size_limit,allowed_mime_types)
values ('profile-avatars','profile-avatars',false,5242880,array['image/jpeg','image/png','image/webp'])
on conflict (id) do nothing;
create policy "tourathi avatar owner read" on storage.objects for select to authenticated using (bucket_id='profile-avatars' and (storage.foldername(name))[1]=(select auth.uid())::text);
create policy "tourathi avatar owner insert" on storage.objects for insert to authenticated with check (bucket_id='profile-avatars' and (storage.foldername(name))[1]=(select auth.uid())::text);
create policy "tourathi avatar owner update" on storage.objects for update to authenticated using (bucket_id='profile-avatars' and (storage.foldername(name))[1]=(select auth.uid())::text) with check (bucket_id='profile-avatars' and (storage.foldername(name))[1]=(select auth.uid())::text);
create policy "tourathi avatar owner delete" on storage.objects for delete to authenticated using (bucket_id='profile-avatars' and (storage.foldername(name))[1]=(select auth.uid())::text);

create table public.portal_stories (
 id uuid primary key default gen_random_uuid(),
 user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
 body text not null check (char_length(trim(body)) between 1 and 300),
 destination text not null check(destination in ('Petra','Wadi Rum','Jerash','Dead Sea')),
 created_at timestamptz not null default now()
);
alter table public.portal_stories enable row level security;
grant select,insert,delete on public.portal_stories to authenticated;
create policy "active community stories" on public.portal_stories for select to authenticated using (created_at > now()-interval '24 hours' or user_id=(select auth.uid()));
create policy "own new stories" on public.portal_stories for insert to authenticated with check (user_id=(select auth.uid()) and created_at between now()-interval '1 minute' and now()+interval '1 minute');
create policy "own delete stories" on public.portal_stories for delete to authenticated using (user_id=(select auth.uid()));
create index portal_stories_recent on public.portal_stories(created_at desc);

create table public.portal_group_members (
 group_id text not null check(group_id in ('petra-night-photographers','wadi-rum-hikers','north-jordan-nature')),
 user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
 primary key(group_id,user_id)
);
alter table public.portal_group_members enable row level security;
grant select,insert,delete on public.portal_group_members to authenticated;
create policy "own memberships read" on public.portal_group_members for select to authenticated using(user_id=(select auth.uid()));
create policy "own memberships join" on public.portal_group_members for insert to authenticated with check(user_id=(select auth.uid()));
create policy "own memberships leave" on public.portal_group_members for delete to authenticated using(user_id=(select auth.uid()));

create table public.portal_group_messages (
 id uuid primary key default gen_random_uuid(),
 group_id text not null,
 user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
 body text not null check(char_length(trim(body)) between 1 and 2000),
 created_at timestamptz not null default now()
);
alter table public.portal_group_messages enable row level security;
grant select,insert,delete on public.portal_group_messages to authenticated;
create policy "members read group messages" on public.portal_group_messages for select to authenticated using(exists(select 1 from public.portal_group_members m where m.group_id=portal_group_messages.group_id and m.user_id=(select auth.uid())));
create policy "members send messages" on public.portal_group_messages for insert to authenticated with check(user_id=(select auth.uid()) and exists(select 1 from public.portal_group_members m where m.group_id=portal_group_messages.group_id and m.user_id=(select auth.uid())) and created_at between now()-interval '1 minute' and now()+interval '1 minute');
create policy "own messages delete" on public.portal_group_messages for delete to authenticated using(user_id=(select auth.uid()));
create index portal_group_messages_recent on public.portal_group_messages(group_id,created_at desc);
