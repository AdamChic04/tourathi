create table if not exists public.place_feedback (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  place_id text not null,
  place_name text not null,
  governorate text not null,
  issue_type text not null check (issue_type in (
    'name_or_description', 'hours_or_status', 'price', 'location', 'image', 'other'
  )),
  details text not null default '' check (char_length(details) <= 1000),
  created_at timestamptz not null default now()
);

create index if not exists place_feedback_place_created_idx
  on public.place_feedback(place_id, created_at desc);

alter table public.place_feedback enable row level security;

create policy "Users submit their own place feedback"
  on public.place_feedback for insert to authenticated
  with check (user_id = auth.uid());

create policy "Users read their own place feedback"
  on public.place_feedback for select to authenticated
  using (user_id = auth.uid());
