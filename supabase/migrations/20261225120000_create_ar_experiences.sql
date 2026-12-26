-- Extra AR monuments that can be published without an app update.
-- Each row points at an existing destination, so no destination data is duplicated.
-- "definition" has the same shape as an entry of assets/ar/catalog.json. Its "package" is
-- {"location": "https://…/folder", "files": {"model.glb": {"bytes": 1, "sha256": "…"}}}.
create table public.ar_experiences (
  id text primary key check (id ~ '^[a-z0-9]+(-[a-z0-9]+)*$'),
  place_id text not null references public.places (id) on delete cascade,
  model_version integer not null default 1 check (model_version > 0),
  download_bytes bigint not null default 0 check (download_bytes between 0 and 67108864),
  definition jsonb not null check (
    jsonb_typeof(definition) = 'object'
    and definition ? 'name' and definition ? 'tracking' and definition ? 'model'
    and definition ? 'package' and definition ? 'sources' and definition ? 'confidenceNote'
  ),
  is_published boolean not null default false,
  updated_at timestamptz not null default now()
);
create index ar_experiences_place_idx on public.ar_experiences (place_id);
alter table public.ar_experiences enable row level security;
revoke all on public.ar_experiences from anon, authenticated;
grant select on public.ar_experiences to authenticated;
create policy "Authenticated travelers can read published AR experiences"
  on public.ar_experiences for select to authenticated
  using (is_published = true);
