# Tourathi database files

## 1. The live project

`migrations/20261225180000_journal_photo_privacy.sql` was run on the live project on 25 December 2026. Checked right afterwards: the new rule and the new check are there, and no existing entry used somebody else's photo.

To check it again in the **SQL Editor**, run this. The answer should contain `e.user_id`:

```sql
select qual from pg_policies where policyname = 'Community reads photos for shared entries';
```

`migrations/20261225120000_create_ar_experiences.sql` and `migrations/20261222160000_add_foreign_key_indexes.sql` were run there the same day. The AR table is empty: it is only for publishing AR monuments without an app update, and the current ones are inside the app.

### Compared with the live project, 25 December 2026

`tools/database/structure.sql` lists the structure and only reads. Run on the live project and on a database built from these files, the tables, columns, checks, indexes, row rules, functions, triggers and storage buckets match (28 tables, 74 indexes).

The live tables also keep Supabase's wide default grants on some tables. The row rules do the protecting there: a check without signing in returned no rows and no files.

The live project has 138 destinations, all published. That is the app's full list of 129, so the admin portal can edit or hide each one, plus 9 the app does not show: `ajloun-rason`, `amman-jabal-luweibdeh`, `balqa-wadi-shuaib`, `jerash-sakib`, `jerash-souf`, `karak-ghor-safi`, `maan-diseh`, `tafilah-busaira`, `tafilah-qadisiyah`. The 74 that had been missing came from `seed/20261225190000_74_more_destinations.sql`, run on 25 December 2026; the live rows were compared with the file and are identical. They are not marked verified.

`zarqa-qasr-al-hallabat`, `amman-qasr-al-mushatta` and `irbid-abila` were added to the live project on the evening of 25 December 2026 with `seed/20261225210000_3_ar_destinations.sql`. Checked afterwards as a signed-in visitor: 138 destinations, all published; the three match the app's data; the other 135 rows are unchanged.

`migrations/20261230190000_seller_portal.sql` (shops, photos for goods, orders with a note, sign-up for sellers) and `migrations/20270102150000_seller_research.sql` (seller research for administrators, home kitchens for travelers) were run on the live project on 2 January 2027 and checked there. The research rows and the home kitchens are about private people: they were loaded straight into the database and are not in this repository, so a new project starts without them. `migrations/20270102230000_ratings_codes_notices.sql` (ratings, saved goods, discount codes, notices) was run on the live project the same evening.

## 2. A new, empty project

Paste `rebuild_new_project.sql` into the SQL Editor and run it once. It builds everything in the right order. If Tourathi's tables already exist it stops and changes nothing.

It holds structure and 138 destinations. It does **not** hold accounts, journals, bookings, photos, or changes made in the admin portal; those need a Supabase backup. The app has all of its 129 destinations built in. The first admin has to be set by hand in `account_roles`.

## 3. Tables made by hand

`content_reports`, `user_saved_places` and `user_saved_itineraries` were made directly in the live project and their original SQL was never saved. `missing_tables_setup.sql` was copied from their live definitions on 25 December 2026. The app does not use the two `user_saved_` tables yet: saved places and plans stay on the phone.

## 4. After changing a file

```powershell
python tools/database/build_rebuild_file.py
```

```powershell
python tools/database/local_test.py
```

The second builds the whole database in a temporary PostgreSQL on this computer, checks its rules and deletes it. It never contacts Supabase.
