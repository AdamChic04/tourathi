-- Journal photos: an entry may only open photos that belong to its own author.
--
-- Before this, the rule only looked for a shared entry that mentions the photo's
-- address. Anyone could write their own shared entry with somebody else's photo
-- address and so open a photo that is private, or was made private again.
--
-- Safe to run more than once. It changes no entries and no photos.
begin;

drop policy if exists "Community reads photos for shared entries" on storage.objects;
create policy "Community reads photos for shared entries" on storage.objects
  for select to authenticated
  using (bucket_id = 'journal-media' and exists (
    select 1 from public.travel_journal_entries e
    where e.photo_path = storage.objects.name
      and e.visibility = 'shared'
      and e.user_id::text = (storage.foldername(storage.objects.name))[1]
  ));

-- Also refuse such an address when an entry is saved. "not valid" leaves
-- existing rows alone and checks every new or edited one.
alter table public.travel_journal_entries
  drop constraint if exists travel_journal_photo_is_own;
alter table public.travel_journal_entries
  add constraint travel_journal_photo_is_own
  check (photo_path is null or photo_path like user_id::text || '/%') not valid;

commit;
