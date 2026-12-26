-- For a NEW database only. Your live project already has these three tables.
--
-- They were made directly in the live project and their original SQL was never
-- saved. The columns, checks, indexes and row rules below were copied from the
-- live project on 25 December 2026. Only the grants are tighter here: the live
-- tables use Supabase's wide defaults, and the row rules do the protecting.
-- Each block does nothing if its table exists.

do $$
begin
  if to_regclass('public.content_reports') is null then
    create table public.content_reports (
      id uuid primary key default gen_random_uuid(),
      reporter_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
      -- 20261217111234_taste_jordan_local_meals.sql replaces this check by name.
      content_type text not null constraint content_reports_content_type_check
        check (content_type in ('community_story','journal_entry','journal_comment','group_message')),
      content_id text not null check (char_length(content_id) between 1 and 160),
      reason text not null check (reason in ('spam','harassment','unsafe','misinformation','privacy','other')),
      details text not null default '' check (char_length(details) <= 1000),
      status text not null default 'open' check (status in ('open','reviewing','resolved','dismissed')),
      created_at timestamptz not null default now(),
      unique (reporter_id, content_type, content_id)
    );
    create index content_reports_open_recent_idx on public.content_reports(created_at desc)
      where status in ('open','reviewing');
    alter table public.content_reports enable row level security;
    revoke all on public.content_reports from public, anon, authenticated;
    grant select on public.content_reports to authenticated;
    grant insert(reporter_id, content_type, content_id, reason, details) on public.content_reports to authenticated;
    grant update(status) on public.content_reports to authenticated;
    create policy "Users submit content reports as themselves" on public.content_reports for insert to authenticated
      with check (reporter_id = (select auth.uid()) and status = 'open');
    create policy "Users read their own reports" on public.content_reports for select to authenticated
      using (reporter_id = (select auth.uid()));
    create policy "Admins read content reports" on public.content_reports for select to authenticated
      using (exists (select 1 from public.account_roles r where r.user_id = (select auth.uid()) and r.role = 'admin'));
    create policy "Admins update content report status" on public.content_reports for update to authenticated
      using (exists (select 1 from public.account_roles r where r.user_id = (select auth.uid()) and r.role = 'admin'))
      with check (exists (select 1 from public.account_roles r where r.user_id = (select auth.uid()) and r.role = 'admin'));
  end if;

  -- The app keeps saved places and plans on the phone and does not use these two tables yet.
  if to_regclass('public.user_saved_places') is null then
    create table public.user_saved_places (
      user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
      place_id text not null references public.places(id) on delete cascade,
      is_saved boolean not null default true,
      updated_at timestamptz not null default now(),
      primary key (user_id, place_id)
    );
    create index user_saved_places_saved_idx on public.user_saved_places(user_id, updated_at desc) where is_saved;
    alter table public.user_saved_places enable row level security;
    revoke all on public.user_saved_places from public, anon, authenticated;
    grant select, insert, update on public.user_saved_places to authenticated;
    create policy "Users read their saved places" on public.user_saved_places for select to authenticated
      using (user_id = (select auth.uid()));
    create policy "Users save their places" on public.user_saved_places for insert to authenticated
      with check (user_id = (select auth.uid()));
    create policy "Users update their saved places" on public.user_saved_places for update to authenticated
      using (user_id = (select auth.uid())) with check (user_id = (select auth.uid()));
  end if;

  if to_regclass('public.user_saved_itineraries') is null then
    create table public.user_saved_itineraries (
      user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
      plan_id text not null check (char_length(plan_id) between 1 and 120),
      plan_data jsonb not null check (jsonb_typeof(plan_data) = 'object' and pg_column_size(plan_data) <= 524288),
      is_deleted boolean not null default false,
      updated_at timestamptz not null default now(),
      primary key (user_id, plan_id)
    );
    create index user_saved_itineraries_recent_idx on public.user_saved_itineraries(user_id, updated_at desc);
    alter table public.user_saved_itineraries enable row level security;
    revoke all on public.user_saved_itineraries from public, anon, authenticated;
    grant select, insert, update on public.user_saved_itineraries to authenticated;
    create policy "Users read their saved itineraries" on public.user_saved_itineraries for select to authenticated
      using (user_id = (select auth.uid()));
    create policy "Users save their itineraries" on public.user_saved_itineraries for insert to authenticated
      with check (user_id = (select auth.uid()));
    create policy "Users update their itineraries" on public.user_saved_itineraries for update to authenticated
      using (user_id = (select auth.uid())) with check (user_id = (select auth.uid()));
  end if;
end $$;

-- The journal and place feedback files rely on Supabase opening new tables to
-- signed-in users by itself, which newer projects may not do. The row rules
-- in those files still decide which rows each person can reach.
grant select, insert, update, delete on public.travel_journal_entries to authenticated;
grant select, insert, update, delete on public.travel_journal_likes to authenticated;
grant select, insert on public.travel_journal_comments to authenticated;
grant select, insert on public.place_feedback to authenticated;
