-- TouRathi: the whole database for a NEW, empty Supabase project.
-- Made by tools/database/build_rebuild_file.py. Edit the separate files, not this one.
-- Do NOT run this on the live project. If Tourathi's tables already exist it stops
-- at once and changes nothing.
begin;
do $$ begin
  if to_regclass('public.profiles') is not null or to_regclass('public.places') is not null then
    raise exception 'This database already has Tourathi tables. Nothing was changed.';
  end if;
end $$;

-- ===== migrations/20261111_create_tourathi_auth_profiles_and_roles.sql =====
-- TouRathi: profiles and protected account roles
-- Already applied to Supabase project nxzqoncpesywoahscpwq.
create table public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  full_name text not null default '' check (char_length(full_name) <= 120),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table public.account_roles (
  user_id uuid primary key references auth.users(id) on delete cascade,
  role text not null default 'tourist'
    check (role in ('tourist', 'organizer', 'seller', 'admin')),
  created_at timestamptz not null default now()
);

alter table public.profiles enable row level security;
alter table public.account_roles enable row level security;

create policy "User can read their own profile"
on public.profiles for select to authenticated
using (id = (select auth.uid()));

create policy "User can edit their own profile"
on public.profiles for update to authenticated
using (id = (select auth.uid()))
with check (id = (select auth.uid()));

create policy "User can read their own role"
on public.account_roles for select to authenticated
using (user_id = (select auth.uid()));

grant select, update on public.profiles to authenticated;
grant select on public.account_roles to authenticated;

create or replace function public.tourathi_create_user_profile()
returns trigger language plpgsql security definer set search_path = ''
as $$
begin
  insert into public.profiles (id, full_name)
    values (new.id, left(coalesce(new.raw_user_meta_data ->> 'full_name', ''), 120));
  insert into public.account_roles (user_id, role)
    values (new.id, 'tourist');
  return new;
end;
$$;

create trigger on_tourathi_auth_user_created
after insert on auth.users
for each row execute function public.tourathi_create_user_profile();

create or replace function public.tourathi_touch_profile()
returns trigger language plpgsql set search_path = ''
as $$
begin
  new.updated_at = now();
  return new;
end;
$$;
create trigger on_tourathi_profile_updated
before update on public.profiles
for each row execute function public.tourathi_touch_profile();
;

-- ===== migrations/20261111_restrict_signup_trigger_execution.sql =====
-- Prevent clients from executing the privileged user-creation trigger via RPC.
-- PostgreSQL can still invoke it as an auth.users trigger.
revoke execute on function public.tourathi_create_user_profile()
from public, anon, authenticated;
;

-- ===== migrations/20261111_create_tourathi_places_catalog.sql =====
-- TouRathi's canonical, read-only tourist catalog.
create table public.places (
  id text primary key check (id ~ '^[a-z0-9]+(-[a-z0-9]+)*$'),
  name_en text not null,
  name_ar text not null,
  governorate text not null,
  category text not null check (category in ('heritage','museums','food','hiking','religious','adventure')),
  discovery_context text not null default '',
  description_en text not null default '',
  description_ar text not null default '',
  image_asset text not null default '',
  sort_order integer not null default 0,
  is_verified boolean not null default false,
  is_published boolean not null default true,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index places_category_idx on public.places (category);
create index places_governorate_idx on public.places (governorate);
create index places_published_order_idx on public.places (is_published, sort_order);
alter table public.places enable row level security;
revoke all on public.places from anon, authenticated;
grant select on public.places to authenticated;
create policy "Authenticated travelers can browse published places"
  on public.places for select to authenticated
  using (is_published = true);
;

-- ===== seed/20261111_61_jordan_places.sql =====
-- TouRathi canonical 61 places, supplied by project owner.
-- Idempotent import; does not overwrite records edited in the admin dashboard.
-- Images refer to bundled Flutter assets; no coordinates/prices/times implied.
insert into public.places (id, name_en, name_ar, governorate, category, discovery_context, description_en, description_ar, image_asset, sort_order) values
('amman-roman-theatre', 'Roman Theatre', 'المدرج الروماني', 'Amman', 'heritage', 'famous', 'famous discovery record. Visit details require verification.', 'سجل استكشاف (famous). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/amman-roman-theatre.jpg', 1),
('amman-citadel', 'Amman Citadel', 'جبل القلعة', 'Amman', 'heritage', 'famous', 'famous discovery record. Visit details require verification.', 'سجل استكشاف (famous). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/amman-citadel.jpg', 2),
('amman-jordan-museum', 'The Jordan Museum', 'متحف الأردن', 'Amman', 'museums', 'famous', 'famous discovery record. Visit details require verification.', 'سجل استكشاف (famous). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/amman-jordan-museum.jpg', 3),
('amman-darat-funun', 'Darat al Funun', 'دارة الفنون', 'Amman', 'museums', 'local culture', 'local culture discovery record. Visit details require verification.', 'سجل استكشاف (local culture). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/amman-darat-funun.jpg', 4),
('amman-al-balad-markets', 'Downtown Amman markets', 'أسواق وسط البلد', 'Amman', 'food', 'local experience', 'local experience discovery record. Visit details require verification.', 'سجل استكشاف (local experience). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/amman-al-balad-markets.jpg', 5),
('amman-jabal-luweibdeh', 'Jabal Al Lweibdeh arts district', 'حي جبل اللويبدة الفني', 'Amman', 'food', 'local culture', 'local culture discovery record. Visit details require verification.', 'سجل استكشاف (local culture). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/amman-jabal-luweibdeh.jpg', 6),
('amman-iraq-al-amir', 'Iraq Al Amir', 'عراق الأمير', 'Amman', 'heritage', 'heritage and community experience', 'heritage and community experience discovery record. Visit details require verification.', 'سجل استكشاف (heritage and community experience). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/amman-iraq-al-amir.jpg', 7),
('balqa-as-salt', 'Historic As-Salt', 'السلط التراثية', 'Balqa', 'heritage', 'famous', 'famous discovery record. Visit details require verification.', 'سجل استكشاف (famous). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/balqa-as-salt.jpg', 8),
('balqa-abu-jaber-museum', 'Abu Jaber House Museum', 'متحف بيت أبو جابر', 'Balqa', 'museums', 'heritage', 'heritage discovery record. Visit details require verification.', 'سجل استكشاف (heritage). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/balqa-abu-jaber-museum.jpg', 9),
('balqa-wadi-shuaib', 'Wadi Shuaib', 'وادي شعيب', 'Balqa', 'hiking', 'nature', 'nature discovery record. Visit details require verification.', 'سجل استكشاف (nature). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/balqa-wadi-shuaib.jpg', 10),
('balqa-iraq-al-amir', 'Iraq Al Amir women cooperative', 'تعاونية نساء عراق الأمير', 'Balqa', 'food', 'community craft', 'community craft discovery record. Visit details require verification.', 'سجل استكشاف (community craft). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/balqa-iraq-al-amir.jpg', 11),
('zarqa-azraq-wetland', 'Azraq Wetland Reserve', 'محمية الأزرق المائية', 'Zarqa', 'hiking', 'famous nature', 'famous nature discovery record. Visit details require verification.', 'سجل استكشاف (famous nature). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/zarqa-azraq-wetland.jpg', 12),
('zarqa-shawmari', 'Shaumari Wildlife Reserve', 'محمية الشومري', 'Zarqa', 'hiking', 'nature', 'nature discovery record. Visit details require verification.', 'سجل استكشاف (nature). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/zarqa-shawmari.jpg', 13),
('zarqa-qasr-amra', 'Qasr Amra', 'قصر عمرة', 'Zarqa', 'heritage', 'famous', 'famous discovery record. Visit details require verification.', 'سجل استكشاف (famous). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/zarqa-qasr-amra.jpg', 14),
('zarqa-qasr-kharana', 'Qasr Kharana', 'قصر الخرّانة', 'Zarqa', 'heritage', 'desert heritage', 'desert heritage discovery record. Visit details require verification.', 'سجل استكشاف (desert heritage). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/zarqa-qasr-kharana.jpg', 15),
('zarqa-qasr-azraq', 'Azraq Castle', 'قلعة الأزرق', 'Zarqa', 'heritage', 'heritage', 'heritage discovery record. Visit details require verification.', 'سجل استكشاف (heritage). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/zarqa-qasr-azraq.jpg', 16),
('irbid-umm-qais', 'Umm Qais', 'أم قيس', 'Irbid', 'heritage', 'famous', 'famous discovery record. Visit details require verification.', 'سجل استكشاف (famous). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/irbid-umm-qais.jpg', 17),
('irbid-pella', 'Pella (Tabaqat Fahl)', 'بيلا (طبقة فحل)', 'Irbid', 'heritage', 'archaeology', 'archaeology discovery record. Visit details require verification.', 'سجل استكشاف (archaeology). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/irbid-pella.jpg', 18),
('irbid-dar-saraya', 'Dar As-Saraya Museum', 'متحف دار السرايا', 'Irbid', 'museums', 'heritage', 'heritage discovery record. Visit details require verification.', 'سجل استكشاف (heritage). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/irbid-dar-saraya.jpg', 19),
('irbid-beit-arar', 'Beit Arar', 'بيت عرار', 'Irbid', 'museums', 'culture', 'culture discovery record. Visit details require verification.', 'سجل استكشاف (culture). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/irbid-beit-arar.jpg', 20),
('irbid-yarmouk-reserve', 'Yarmouk Forest Reserve', 'محمية غابات اليرموك', 'Irbid', 'hiking', 'nature', 'nature discovery record. Visit details require verification.', 'سجل استكشاف (nature). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/irbid-yarmouk-reserve.jpg', 21),
('irbid-wadi-ziglab', 'Wadi Ziglab', 'وادي زقلاب', 'Irbid', 'hiking', 'nature', 'nature discovery record. Visit details require verification.', 'سجل استكشاف (nature). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/irbid-wadi-ziglab.jpg', 22),
('jerash-roman-city', 'Jerash Archaeological City', 'مدينة جرش الأثرية', 'Jerash', 'heritage', 'famous', 'famous discovery record. Visit details require verification.', 'سجل استكشاف (famous). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/jerash-roman-city.jpg', 23),
('jerash-dibbeen', 'Dibbeen Forest Reserve', 'محمية غابات دبين', 'Jerash', 'hiking', 'nature', 'nature discovery record. Visit details require verification.', 'سجل استكشاف (nature). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/jerash-dibbeen.jpg', 24),
('jerash-souf', 'Souf Forest Reserve', 'محمية غابات سوف', 'Jerash', 'hiking', 'nature', 'nature discovery record. Visit details require verification.', 'سجل استكشاف (nature). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/jerash-souf.jpg', 25),
('jerash-sakib', 'Sakib village', 'قرية ساكب', 'Jerash', 'food', 'local rural experience', 'local rural experience discovery record. Visit details require verification.', 'سجل استكشاف (local rural experience). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/jerash-sakib.jpg', 26),
('ajloun-castle', 'Ajloun Castle', 'قلعة عجلون', 'Ajloun', 'heritage', 'famous', 'famous discovery record. Visit details require verification.', 'سجل استكشاف (famous). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/ajloun-castle.jpg', 27),
('ajloun-forest-reserve', 'Ajloun Forest Reserve', 'محمية غابات عجلون', 'Ajloun', 'hiking', 'famous nature', 'famous nature discovery record. Visit details require verification.', 'سجل استكشاف (famous nature). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/ajloun-forest-reserve.jpg', 28),
('ajloun-mar-elias', 'Mar Elias', 'مار إلياس', 'Ajloun', 'religious', 'heritage', 'heritage discovery record. Visit details require verification.', 'سجل استكشاف (heritage). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/ajloun-mar-elias.jpg', 29),
('ajloun-rajeb', 'Rajeb valley and seasonal falls', 'وادي راجب وشلالاته الموسمية', 'Ajloun', 'hiking', 'nature; seasonal conditions vary', 'nature; seasonal conditions vary discovery record. Visit details require verification.', 'سجل استكشاف (nature; seasonal conditions vary). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/ajloun-rajeb.jpg', 30),
('ajloun-rason', 'Rasoun village', 'قرية رأسون', 'Ajloun', 'food', 'local rural experience', 'local rural experience discovery record. Visit details require verification.', 'سجل استكشاف (local rural experience). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/ajloun-rason.jpg', 31),
('mafraq-umm-al-jimal', 'Umm Al Jimal', 'أم الجمال', 'Mafraq', 'heritage', 'famous', 'famous discovery record. Visit details require verification.', 'سجل استكشاف (famous). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/mafraq-umm-al-jimal.jpg', 32),
('mafraq-rehab', 'Rehab archaeological churches', 'كنائس رحاب الأثرية', 'Mafraq', 'religious', 'archaeology', 'archaeology discovery record. Visit details require verification.', 'سجل استكشاف (archaeology). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/mafraq-rehab.jpg', 33),
('mafraq-umm-qutayn', 'Umm Qutayn', 'أم القطين', 'Mafraq', 'heritage', 'archaeology', 'archaeology discovery record. Visit details require verification.', 'سجل استكشاف (archaeology). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/mafraq-umm-qutayn.jpg', 34),
('mafraq-dayr-al-kahf', 'Dayr Al Kahf', 'دير الكهف', 'Mafraq', 'heritage', 'lesser-known archaeology; access verify', 'lesser-known archaeology; access verify discovery record. Visit details require verification.', 'سجل استكشاف (lesser-known archaeology; access verify). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/mafraq-dayr-al-kahf.jpg', 35),
('madaba-mosaic-map', 'Madaba Mosaic Map', 'خريطة مادبا الفسيفسائية', 'Madaba', 'religious', 'famous heritage', 'famous heritage discovery record. Visit details require verification.', 'سجل استكشاف (famous heritage). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/madaba-mosaic-map.jpg', 36),
('madaba-mount-nebo', 'Mount Nebo', 'جبل نيبو', 'Madaba', 'religious', 'famous', 'famous discovery record. Visit details require verification.', 'سجل استكشاف (famous). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/madaba-mount-nebo.jpg', 37),
('madaba-umm-ar-rasas', 'Umm ar-Rasas', 'أم الرصاص', 'Madaba', 'heritage', 'archaeology', 'archaeology discovery record. Visit details require verification.', 'سجل استكشاف (archaeology). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/madaba-umm-ar-rasas.jpg', 38),
('madaba-mukawir', 'Mukawir (Machaerus)', 'مكاور', 'Madaba', 'heritage', 'archaeology', 'archaeology discovery record. Visit details require verification.', 'سجل استكشاف (archaeology). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/madaba-mukawir.jpg', 39),
('madaba-ma-in', 'Ma’in hot springs', 'حمامات ماعين', 'Madaba', 'adventure', 'nature; verify facility access', 'nature; verify facility access discovery record. Visit details require verification.', 'سجل استكشاف (nature; verify facility access). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/madaba-ma-in.jpg', 40),
('madaba-mosaic-workshops', 'Madaba mosaic workshops', 'مشاغل الفسيفساء في مادبا', 'Madaba', 'food', 'local craft; verify host availability', 'local craft; verify host availability discovery record. Visit details require verification.', 'سجل استكشاف (local craft; verify host availability). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/madaba-mosaic-workshops.jpg', 41),
('karak-castle', 'Karak Castle', 'قلعة الكرك', 'Karak', 'heritage', 'famous', 'famous discovery record. Visit details require verification.', 'سجل استكشاف (famous). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/karak-castle.jpg', 42),
('karak-wadi-bin-hammad', 'Wadi Bin Hammad', 'وادي بن حماد', 'Karak', 'hiking', 'nature; conditions and access verify', 'nature; conditions and access verify discovery record. Visit details require verification.', 'سجل استكشاف (nature; conditions and access verify). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/karak-wadi-bin-hammad.jpg', 43),
('karak-dhiban', 'Dhiban archaeological area', 'منطقة ذيبان الأثرية', 'Karak', 'heritage', 'archaeology', 'archaeology discovery record. Visit details require verification.', 'سجل استكشاف (archaeology). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/karak-dhiban.jpg', 44),
('karak-ghor-safi', 'Ghor as-Safi and museum', 'غور الصافي ومتحفه', 'Karak', 'museums', 'culture and landscape', 'culture and landscape discovery record. Visit details require verification.', 'سجل استكشاف (culture and landscape). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/karak-ghor-safi.jpg', 45),
('tafilah-dana', 'Dana Biosphere Reserve', 'محمية ضانا للمحيط الحيوي', 'Tafilah', 'hiking', 'famous nature', 'famous nature discovery record. Visit details require verification.', 'سجل استكشاف (famous nature). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/tafilah-dana.jpg', 46),
('tafilah-afra', 'Afra hot springs', 'حمامات عفرا المعدنية', 'Tafilah', 'adventure', 'nature; check current operation', 'nature; check current operation discovery record. Visit details require verification.', 'سجل استكشاف (nature; check current operation). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/tafilah-afra.jpg', 47),
('tafilah-busaira', 'Busaira archaeological sites', 'مواقع بصيرا الأثرية', 'Tafilah', 'heritage', 'archaeology', 'archaeology discovery record. Visit details require verification.', 'سجل استكشاف (archaeology). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/tafilah-busaira.jpg', 48),
('tafilah-wadi-hasa', 'Wadi Hasa', 'وادي الحسا', 'Tafilah', 'hiking', 'nature; route and conditions verify', 'nature; route and conditions verify discovery record. Visit details require verification.', 'سجل استكشاف (nature; route and conditions verify). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/tafilah-wadi-hasa.jpg', 49),
('tafilah-qadisiyah', 'Al Qadisiyah highlands', 'مرتفعات القادسية', 'Tafilah', 'hiking', 'nature', 'nature discovery record. Visit details require verification.', 'سجل استكشاف (nature). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/tafilah-qadisiyah.jpg', 50),
('maan-petra', 'Petra', 'البتراء', 'Ma’an', 'heritage', 'famous', 'famous discovery record. Visit details require verification.', 'سجل استكشاف (famous). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/maan-petra.jpg', 51),
('maan-little-petra', 'Little Petra (Siq al-Barid)', 'البتراء الصغيرة (السيق البارد)', 'Ma’an', 'heritage', 'archaeology', 'archaeology discovery record. Visit details require verification.', 'سجل استكشاف (archaeology). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/maan-little-petra.jpg', 52),
('maan-shobak-castle', 'Shobak Castle', 'قلعة الشوبك', 'Ma’an', 'heritage', 'heritage', 'heritage discovery record. Visit details require verification.', 'سجل استكشاف (heritage). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/maan-shobak-castle.jpg', 53),
('maan-jabal-haroun', 'Jabal Haroun', 'جبل هارون', 'Ma’an', 'religious', 'heritage; guided access recommended', 'heritage; guided access recommended discovery record. Visit details require verification.', 'سجل استكشاف (heritage; guided access recommended). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/maan-jabal-haroun.jpg', 54),
('maan-diseh', 'Disi village and farms', 'قرية ومزارع الديسة', 'Ma’an', 'food', 'local experience; host confirmation needed', 'local experience; host confirmation needed discovery record. Visit details require verification.', 'سجل استكشاف (local experience; host confirmation needed). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/maan-diseh.jpg', 55),
('maan-wadi-rum', 'Wadi Rum Protected Area', 'محمية وادي رم', 'Ma’an', 'adventure', 'famous nature; licensed operator required', 'famous nature; licensed operator required discovery record. Visit details require verification.', 'سجل استكشاف (famous nature; licensed operator required). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/maan-wadi-rum.jpg', 56),
('aqaba-marine-reserve', 'Aqaba Marine Reserve', 'محمية العقبة البحرية', 'Aqaba', 'adventure', 'nature; follow marine rules', 'nature; follow marine rules discovery record. Visit details require verification.', 'سجل استكشاف (nature; follow marine rules). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/aqaba-marine-reserve.jpg', 57),
('aqaba-fort', 'Aqaba Fort', 'قلعة العقبة', 'Aqaba', 'heritage', 'heritage', 'heritage discovery record. Visit details require verification.', 'سجل استكشاف (heritage). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/aqaba-fort.jpg', 58),
('aqaba-bird-observatory', 'Aqaba Bird Observatory', 'مرصد طيور العقبة', 'Aqaba', 'hiking', 'nature; seasonal', 'nature; seasonal discovery record. Visit details require verification.', 'سجل استكشاف (nature; seasonal). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/aqaba-bird-observatory.jpg', 59),
('aqaba-south-beaches', 'South Beach and reef areas', 'الشاطئ الجنوبي ومناطق الشعاب', 'Aqaba', 'adventure', 'nature; use designated access', 'nature; use designated access discovery record. Visit details require verification.', 'سجل استكشاف (nature; use designated access). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/aqaba-south-beaches.jpg', 60),
('aqaba-boat-trips', 'Red Sea boat and snorkeling experiences', 'رحلات القوارب والغطس في البحر الأحمر', 'Aqaba', 'adventure', 'local activity; verify licensed provider', 'local activity; verify licensed provider discovery record. Visit details require verification.', 'سجل استكشاف (local activity; verify licensed provider). يجب التحقق من تفاصيل الزيارة.', 'assets/images/places/aqaba-boat-trips.jpg', 61)
on conflict (id) do nothing;
;

-- ===== migrations/20261111_add_destination_editorial_summaries.sql =====
-- Editorial overviews, supplied/approved as draft TouRathi guide content.
-- This does NOT mark prices, hours, access or coordinates verified.
-- Only replace untouched generic prototype placeholder descriptions.
update public.places as p
set description_en = v.description_en,
    description_ar = v.description_ar,
    updated_at = now()
from (values
  ('amman-roman-theatre', 'A Roman-era theatre in downtown Amman, known for its broad stone seating and central-city setting.', 'مدرج روماني في وسط عمّان يتميز بمدرجاته الحجرية وموقعه في قلب المدينة.'),
  ('amman-citadel', 'A hilltop archaeological area overlooking central Amman, with remains that reflect several periods of the city''s history.', 'منطقة أثرية فوق تلة تطل على وسط عمّان وتضم بقايا من فترات متعددة من تاريخ المدينة.'),
  ('amman-jordan-museum', 'A museum dedicated to Jordan''s archaeological and cultural story, featuring collections from across the country.', 'متحف يعرض جوانب من تاريخ الأردن الأثري والثقافي عبر مجموعات من مناطق مختلفة.'),
  ('amman-darat-funun', 'A cultural destination for art and exhibitions in Amman, combining creative spaces with a historic urban setting.', 'وجهة ثقافية للفنون والمعارض في عمّان تجمع بين المساحات الإبداعية والطابع العمراني التاريخي.'),
  ('amman-al-balad-markets', 'Walk the shopping streets of downtown Amman and discover traditional markets, everyday food, and local businesses.', 'تجول في أسواق وسط عمّان واكتشف المحلات الشعبية والمأكولات المحلية والحياة اليومية.'),
  ('amman-jabal-luweibdeh', 'Explore a walkable Amman neighborhood known for its creative atmosphere, cafes, and artistic spaces.', 'اكتشف حياً في عمّان يتميز بأجوائه الفنية ومقاهيه ومساحاته الإبداعية.'),
  ('amman-iraq-al-amir', 'Discover the heritage of Iraq Al Amir and the surrounding countryside, with historic remains and local community experiences.', 'تعرّف على تراث عراق الأمير والريف المحيط بها، بما فيه الآثار والتجارب المجتمعية المحلية.'),
  ('balqa-as-salt', 'A heritage-rich hillside city known for its historic streets, traditional stone buildings, and community life.', 'مدينة تراثية على التلال تشتهر بشوارعها التاريخية ومبانيها الحجرية وحياتها المجتمعية.'),
  ('balqa-abu-jaber-museum', 'A historic house museum in As-Salt that offers a window into the city''s architecture and heritage.', 'متحف في بيت تاريخي بمدينة السلط يعرّف الزائر على عمارتها وتراثها.'),
  ('balqa-wadi-shuaib', 'A valley landscape near As-Salt with changing scenery and seasonal conditions; verify access before setting out.', 'وادي شعيب قرب السلط منطقة طبيعية تتغير أحوالها مع الفصول؛ تحقق من إمكانية الزيارة مسبقاً.'),
  ('balqa-iraq-al-amir', 'Learn about local handicrafts and community initiatives connected with the women of Iraq Al Amir; arrange visits ahead.', 'تعرّف على الحرف المحلية والمبادرات المجتمعية لنساء عراق الأمير، مع تنسيق الزيارة مسبقاً.'),
  ('zarqa-azraq-wetland', 'A wetland conservation area in eastern Jordan, valued for its oasis habitat and visiting birdlife.', 'محمية مائية في شرق الأردن تتميز ببيئتها الواحية والطيور التي تزورها.'),
  ('zarqa-shawmari', 'A wildlife reserve in Jordan''s eastern desert focused on protecting native animals and their habitat.', 'محمية للحياة البرية في الصحراء الشرقية تُعنى بحماية الحيوانات وموائلها الطبيعية.'),
  ('zarqa-qasr-amra', 'An early Islamic desert monument celebrated for its historic wall paintings and distinctive architecture.', 'معلم صحراوي من العصر الإسلامي المبكر معروف برسوماته الجدارية وعماراته المميزة.'),
  ('zarqa-qasr-kharana', 'A striking historic desert structure with imposing stone walls, best explored with background on its early Islamic context.', 'مبنى صحراوي تاريخي ذو جدران حجرية مميزة، وتزداد متعة زيارته بمعرفة خلفيته التاريخية.'),
  ('zarqa-qasr-azraq', 'A historic fortress built largely from dark basalt stone in the oasis town of Azraq.', 'قلعة تاريخية بُنيت إلى حد كبير من حجر البازلت الداكن في بلدة الأزرق.'),
  ('irbid-umm-qais', 'Explore the remains of ancient Gadara and enjoy wide views across the landscapes of northern Jordan.', 'اكتشف بقايا مدينة جدارا القديمة واستمتع بإطلالات واسعة على طبيعة شمال الأردن.'),
  ('irbid-pella', 'An archaeological landscape at Tabaqat Fahl with traces of multiple historical periods in the Jordan Valley.', 'منطقة أثرية في طبقة فحل تضم آثاراً من عصور تاريخية متعددة في وادي الأردن.'),
  ('irbid-dar-saraya', 'A museum in Irbid presenting aspects of the region''s history and archaeological heritage.', 'متحف في إربد يعرّف بجوانب من تاريخ المنطقة وتراثها الأثري.'),
  ('irbid-beit-arar', 'A cultural house-museum associated with Jordanian poetry and literary heritage.', 'بيت ثقافي يرتبط بالشعر الأردني والتراث الأدبي.'),
  ('irbid-yarmouk-reserve', 'A northern Jordan nature reserve with wooded terrain and habitats that vary with the seasons.', 'محمية طبيعية شمال الأردن تضم مناطق مشجرة وموائل تتغير مع الفصول.'),
  ('irbid-wadi-ziglab', 'A northern Jordan valley landscape suited to nature exploration after checking route and seasonal conditions.', 'وادي زقلاب من المناظر الطبيعية في الشمال، وتحتاج زيارته إلى التحقق من الطريق والظروف الموسمية.'),
  ('jerash-roman-city', 'One of Jordan''s best-known archaeological destinations, with colonnaded streets, plazas, theatres, and Roman-era monuments.', 'من أشهر المواقع الأثرية في الأردن، ويضم شوارع ذات أعمدة وساحات ومسارح ومعالم رومانية.'),
  ('jerash-dibbeen', 'A forest reserve in Jerash known for its woodland landscape and opportunities to enjoy nature.', 'محمية غابات في جرش تتميز بطبيعتها المشجرة وفرص الاستمتاع بالبيئة الطبيعية.'),
  ('jerash-souf', 'A green landscape near Souf in Jerash Governorate; check which areas and trails are open before traveling.', 'منطقة خضراء قرب سوف في محافظة جرش؛ تحقق من المناطق والمسارات المتاحة قبل الزيارة.'),
  ('jerash-sakib', 'A rural village in Jerash Governorate where countryside scenery and community experiences are the focus.', 'قرية ريفية في محافظة جرش تتميز بمشاهدها الطبيعية وتجاربها المجتمعية.'),
  ('ajloun-castle', 'A medieval hilltop castle overlooking the landscapes of Ajloun, with historic stone architecture.', 'قلعة تاريخية من العصور الوسطى تطل على طبيعة عجلون وتتميز بعمارتها الحجرية.'),
  ('ajloun-forest-reserve', 'A protected wooded landscape in Ajloun where visitors can discover forest scenery and designated activities.', 'منطقة غابات محمية في عجلون تتيح التعرف على الطبيعة والمسارات والأنشطة المعتمدة.'),
  ('ajloun-mar-elias', 'An archaeological and religious heritage site associated by tradition with the prophet Elijah.', 'موقع أثري وديني يرتبط في التقاليد بالنبي إيليا.'),
  ('ajloun-rajeb', 'A valley known for its scenery and seasonal waterfalls; trail safety and water conditions can change.', 'وادي يتميز بطبيعته وشلالاته الموسمية، وتتغير ظروف المسارات والمياه فيه.'),
  ('ajloun-rason', 'A village in the Ajloun highlands where local life and countryside scenery offer a quieter experience.', 'قرية في مرتفعات عجلون تتيح تجربة هادئة للطبيعة والحياة المحلية.'),
  ('mafraq-umm-al-jimal', 'An archaeological settlement in northeastern Jordan, known for buildings made from black basalt.', 'مستوطنة أثرية في شمال شرق الأردن تشتهر بمبانيها المصنوعة من البازلت الأسود.'),
  ('mafraq-rehab', 'Archaeological church sites in the Mafraq area, associated with the region''s early Christian heritage.', 'مواقع كنائس أثرية في منطقة المفرق ترتبط بالتراث المسيحي القديم فيها.'),
  ('mafraq-umm-qutayn', 'An archaeological heritage stop in Mafraq''s eastern landscape; confirm site access and local guidance.', 'موقع تراثي أثري في شرق المفرق؛ يُنصح بالتحقق من إمكانية الوصول والإرشاد المحلي.'),
  ('mafraq-dayr-al-kahf', 'A lesser-known archaeological area in Mafraq where access and visitor facilities should be confirmed in advance.', 'منطقة أثرية أقل شهرة في المفرق تستلزم التحقق مسبقاً من الوصول والخدمات المتاحة.'),
  ('madaba-mosaic-map', 'A celebrated Byzantine mosaic map preserved in Madaba, offering a remarkable view of historic geography.', 'خريطة فسيفسائية بيزنطية شهيرة في مادبا تُظهر تصوراً تاريخياً مميزاً للجغرافيا.'),
  ('madaba-mount-nebo', 'A religious and historic hilltop destination associated with biblical tradition and broad valley views.', 'موقع ديني وتاريخي على مرتفع يرتبط بالتقاليد الدينية ويتميز بإطلالاته الواسعة.'),
  ('madaba-umm-ar-rasas', 'An archaeological site noted for its historic ruins and intricate mosaic heritage.', 'موقع أثري معروف ببقاياه التاريخية وتراثه المميز من الفسيفساء.'),
  ('madaba-mukawir', 'A dramatic hilltop archaeological site associated with ancient Machaerus and wide surrounding views.', 'موقع أثري مرتفع يرتبط بقلعة مكاور القديمة ويتميز بإطلالات واسعة.'),
  ('madaba-ma-in', 'A hot-springs destination near Madaba; check current facility operations, admission rules, and access.', 'وجهة للينابيع الحارة قرب مادبا؛ تحقق من تشغيل المرافق وشروط الدخول والوصول.'),
  ('madaba-mosaic-workshops', 'Discover Madaba''s mosaic-making tradition through local craft workshops; contact hosts to arrange a visit.', 'اكتشف تقاليد صناعة الفسيفساء في مادبا من خلال الورش المحلية مع تنسيق الزيارة مسبقاً.'),
  ('karak-castle', 'A large medieval fortress overlooking Karak, with imposing stone structures and layered regional history.', 'قلعة كبيرة من العصور الوسطى تطل على الكرك وتتميز بمبانيها الحجرية وتاريخها العريق.'),
  ('karak-wadi-bin-hammad', 'A scenic canyon landscape with water and rock formations; verify hiking conditions and access before visiting.', 'وادٍ ذو مناظر خلابة وتشكيلات صخرية ومياه؛ تحقق من ظروف المشي والوصول قبل الزيارة.'),
  ('karak-dhiban', 'An archaeological area connected with the ancient settlement history of Dhiban; confirm the correct location before routing.', 'منطقة أثرية ترتبط بتاريخ ذيبان القديم؛ تحقق من الموقع الصحيح قبل تحديد المسار.'),
  ('karak-ghor-safi', 'A cultural and landscape destination in the southern Dead Sea region, with a local museum to explore.', 'وجهة ثقافية وطبيعية في منطقة جنوب البحر الميت تضم متحفاً محلياً.'),
  ('tafilah-dana', 'A protected landscape of mountains and valleys known for its biodiversity and hiking routes; some trails require guides.', 'منطقة طبيعية محمية تضم جبالاً وأودية وتنوعاً حيوياً ومسارات مشي، وقد تتطلب بعض المسارات مرشدين.'),
  ('tafilah-afra', 'A mineral hot-springs location in Tafilah; confirm whether facilities are operating before departure.', 'موقع للينابيع المعدنية الحارة في الطفيلة؛ تحقق من تشغيل المرافق قبل الانطلاق.'),
  ('tafilah-busaira', 'An archaeological landscape around Busaira with evidence of historical settlement in southern Jordan.', 'منطقة أثرية حول بصيرا تحمل شواهد على الاستيطان التاريخي في جنوب الأردن.'),
  ('tafilah-wadi-hasa', 'A long valley landscape with varied terrain; routes and water conditions require local verification.', 'وادي طويل ذو تضاريس متنوعة؛ تحتاج مساراته وظروف المياه فيه إلى تحقق محلي.'),
  ('tafilah-qadisiyah', 'A highland landscape in Tafilah offering mountain scenery and rural views; confirm access points before visiting.', 'مرتفعات في الطفيلة تتميز بالمشاهد الجبلية والريفية؛ تحقق من نقاط الوصول قبل الزيارة.'),
  ('maan-petra', 'A renowned Nabataean archaeological city carved into rose-colored sandstone, with monumental facades and winding passages.', 'مدينة أثرية نبطية شهيرة منحوتة في الحجر الرملي الوردي وتضم واجهات ضخمة وممرات متعرجة.'),
  ('maan-little-petra', 'A smaller Nabataean site near Petra with rock-cut spaces and a narrow canyon setting.', 'موقع نبطي أصغر قرب البتراء يضم فراغات منحوتة في الصخر وممراً ضيقاً.'),
  ('maan-shobak-castle', 'A historic hilltop fortress in southern Jordan with stone walls and panoramic views.', 'قلعة تاريخية على مرتفع في جنوب الأردن تتميز بأسوارها الحجرية وإطلالاتها الواسعة.'),
  ('maan-jabal-haroun', 'A mountain destination associated with religious heritage near Petra; seek local guidance for the hike.', 'جبل يرتبط بتراث ديني قرب البتراء، ويُنصح بالحصول على إرشاد محلي للمشي إليه.'),
  ('maan-diseh', 'A village-and-farms experience in the Disi area, where local host arrangements may be necessary.', 'تجربة ريفية في منطقة الديسة ومزارعها، وقد تتطلب تنسيقاً مسبقاً مع المضيفين.'),
  ('maan-wadi-rum', 'A protected desert landscape of dramatic sandstone mountains and open valleys, with visits often arranged through licensed operators.', 'منطقة صحراوية محمية تتميز بالجبال الرملية والأودية الواسعة، وغالباً ما تُنظم زياراتها عبر مشغلين مرخصين.'),
  ('aqaba-marine-reserve', 'A protected Red Sea coastal environment with coral and marine life; follow designated access and conservation rules.', 'بيئة بحرية محمية على البحر الأحمر تتميز بالشعاب والحياة البحرية، مع الالتزام بمناطق الوصول وقواعد الحماية.'),
  ('aqaba-fort', 'A historic fort near Aqaba''s coast, connected with the city''s maritime and regional heritage.', 'قلعة تاريخية قرب ساحل العقبة ترتبط بالتراث البحري والمحلي للمدينة.'),
  ('aqaba-bird-observatory', 'A birdwatching destination near Aqaba where seasonal migration and local habitats shape what visitors may see.', 'وجهة لمراقبة الطيور قرب العقبة تتأثر مشاهداتها بالهجرة الموسمية والموائل الطبيعية.'),
  ('aqaba-south-beaches', 'A coastal area of Aqaba known for beaches and nearby reefs; use marked access and follow marine guidance.', 'منطقة ساحلية في العقبة تتميز بالشواطئ والشعاب القريبة، مع الالتزام بمناطق الدخول والإرشادات البحرية.'),
  ('aqaba-boat-trips', 'Explore the Red Sea through boat or snorkeling excursions operated by licensed local providers; confirm availability.', 'اكتشف البحر الأحمر عبر رحلات القوارب أو الغطس مع مشغلين محليين مرخصين، بعد التأكد من التوفر.')
) as v(id, description_en, description_ar)
where p.id = v.id
  and p.is_verified = false
  and p.description_en like '%discovery record. Visit details require verification.%';
;

-- ===== migrations/20261111_create_sourced_visitor_facts.sql =====
-- TouRathi source-attributed visitor research for all 61 destinations.
-- Each field is optional and must have its own provenance; NULL = not yet verified.
-- Do not treat a source check as real-time admission or opening guarantees.
create table public.place_visit_facts (
  place_id text primary key references public.places(id) on delete cascade,
  gps_lat double precision,
  gps_lon double precision,
  gps_precision text check (gps_precision in ('site_point','area_reference')),
  gps_source_url text,
  gps_source_name text,
  gps_checked_on date,
  hours_text_en text,
  hours_text_ar text,
  hours_source_url text,
  hours_source_name text,
  hours_checked_on date,
  admission_kind text check (admission_kind in ('site_entry','museum_entry','reserve_entry','guided_experience','vehicle_entry')),
  admission_name_en text,
  admission_name_ar text,
  admission_jordanian numeric(10,2),
  admission_resident numeric(10,2),
  admission_international numeric(10,2),
  admission_day_visitor numeric(10,2),
  admission_unit_en text,
  admission_unit_ar text,
  admission_conditions_en text,
  admission_conditions_ar text,
  admission_source_url text,
  admission_source_name text,
  admission_checked_on date,
  review_notes text,
  updated_at timestamptz not null default now(),
  constraint all_or_no_coordinates check ((gps_lat is null) = (gps_lon is null)),
  constraint jordan_latitude_range check (gps_lat is null or (gps_lat between 29 and 34)),
  constraint jordan_longitude_range check (gps_lon is null or (gps_lon between 34 and 40)),
  constraint coordinates_have_source check (gps_lat is null or (gps_source_url is not null and gps_checked_on is not null)),
  constraint hours_have_source check (hours_text_en is null or (hours_source_url is not null and hours_checked_on is not null)),
  constraint fees_have_source check (admission_kind is null or (admission_source_url is not null and admission_checked_on is not null)),
  constraint positive_admission check (
    (admission_jordanian is null or admission_jordanian >= 0) and
    (admission_resident is null or admission_resident >= 0) and
    (admission_international is null or admission_international >= 0) and
    (admission_day_visitor is null or admission_day_visitor >= 0)
  )
);
alter table public.place_visit_facts enable row level security;
revoke all on public.place_visit_facts from anon, authenticated;
grant select on public.place_visit_facts to authenticated;
create policy "Authenticated users read researched visitor facts"
on public.place_visit_facts for select to authenticated
using (exists (select 1 from public.places p
  where p.id = place_id and p.is_published = true));
insert into public.place_visit_facts(place_id)
select id from public.places
on conflict (place_id) do nothing;
;

-- ===== seed/20261111_researched_visit_facts.sql =====
-- Reviewed published Jordan visitor references, checked 2026-11-11.
-- The source date is a check timestamp, NOT a guarantee of current operating status.
-- NULL means not independently verified. Source notes indicate grouped or older schedules.
update public.place_visit_facts set gps_lat = 31.95165805, gps_lon = 35.9393934, gps_precision = 'site_point', gps_source_url = 'https://doa.gov.jo/EN/ListDetails/Archeological_Sites/1157/2', gps_source_name = 'Jordan Department of Antiquities', gps_checked_on = '2026-11-11', hours_text_en = 'Winter (Nov–Apr): 08:00–16:00; Summer: 08:00–18:30; April/May: 08:00–17:30; Ramadan: 09:00–17:00. Confirm the seasonal schedule before travel.', hours_text_ar = 'الشتاء (نوفمبر–أبريل): 08:00–16:00؛ الصيف: 08:00–18:30؛ أبريل/مايو: 08:00–17:30؛ رمضان: 09:00–17:00. تحقق من الجدول الموسمي قبل الزيارة.', hours_source_url = 'https://ticket.gov.jo/en/opening-hours', hours_source_name = 'Jordan Department of Antiquities eTickets', hours_checked_on = '2026-11-11', admission_kind = 'site_entry', admission_name_en = 'Admission', admission_name_ar = 'رسوم الدخول', admission_jordanian = 0.25, admission_resident = NULL, admission_international = 2, admission_day_visitor = NULL, admission_unit_en = 'per person', admission_unit_ar = 'للفرد', admission_conditions_en = 'Published adult admission reference. Check eligibility and current ticket conditions.', admission_conditions_ar = 'راجع المصدر وشروط الزيارة الحالية قبل الحجز؛ قد تنطبق رسوم أو شروط إضافية.', admission_source_url = 'https://www.ticket.gov.jo/en/prices', admission_source_name = 'Jordan Department of Antiquities eTickets', admission_checked_on = '2026-11-11', updated_at=now() where place_id = 'amman-roman-theatre';

update public.place_visit_facts set gps_lat = 31.95401697, gps_lon = 35.93486821, gps_precision = 'site_point', gps_source_url = 'https://doa.gov.jo/EN/ListDetails/Archeological_Sites/1157/2', gps_source_name = 'Jordan Department of Antiquities', gps_checked_on = '2026-11-11', hours_text_en = 'Winter (Nov–Apr): 08:00–16:00; Summer: 08:00–18:30; April/May: 08:00–17:30; Ramadan: 09:00–17:00. Confirm the seasonal schedule before travel.', hours_text_ar = 'الشتاء (نوفمبر–أبريل): 08:00–16:00؛ الصيف: 08:00–18:30؛ أبريل/مايو: 08:00–17:30؛ رمضان: 09:00–17:00. تحقق من الجدول الموسمي قبل الزيارة.', hours_source_url = 'https://ticket.gov.jo/en/opening-hours', hours_source_name = 'Jordan Department of Antiquities eTickets', hours_checked_on = '2026-11-11', admission_kind = 'site_entry', admission_name_en = 'Admission', admission_name_ar = 'رسوم الدخول', admission_jordanian = 0.25, admission_resident = NULL, admission_international = 3, admission_day_visitor = NULL, admission_unit_en = 'per person', admission_unit_ar = 'للفرد', admission_conditions_en = 'Published adult admission reference. Check eligibility and current ticket conditions.', admission_conditions_ar = 'راجع المصدر وشروط الزيارة الحالية قبل الحجز؛ قد تنطبق رسوم أو شروط إضافية.', admission_source_url = 'https://www.ticket.gov.jo/en/prices', admission_source_name = 'Jordan Department of Antiquities eTickets', admission_checked_on = '2026-11-11', updated_at=now() where place_id = 'amman-citadel';

update public.place_visit_facts set admission_kind = 'site_entry', admission_name_en = 'Admission', admission_name_ar = 'رسوم الدخول', admission_jordanian = 0.25, admission_resident = NULL, admission_international = 1, admission_day_visitor = NULL, admission_unit_en = 'per person', admission_unit_ar = 'للفرد', admission_conditions_en = 'Published adult admission reference. Check eligibility and current ticket conditions.', admission_conditions_ar = 'راجع المصدر وشروط الزيارة الحالية قبل الحجز؛ قد تنطبق رسوم أو شروط إضافية.', admission_source_url = 'https://www.ticket.gov.jo/en/prices', admission_source_name = 'Jordan Department of Antiquities eTickets', admission_checked_on = '2026-11-11', updated_at=now() where place_id = 'amman-iraq-al-amir';

update public.place_visit_facts set hours_text_en = 'Winter (Nov–Apr): 08:00–16:00; Summer: 08:00–18:30; April/May: 08:00–17:30; Ramadan: 09:00–17:00. Confirm the seasonal schedule before travel.', hours_text_ar = 'الشتاء (نوفمبر–أبريل): 08:00–16:00؛ الصيف: 08:00–18:30؛ أبريل/مايو: 08:00–17:30؛ رمضان: 09:00–17:00. تحقق من الجدول الموسمي قبل الزيارة.', hours_source_url = 'https://ticket.gov.jo/en/opening-hours', hours_source_name = 'Jordan Department of Antiquities eTickets', hours_checked_on = '2026-11-11', admission_kind = 'site_entry', admission_name_en = 'Admission', admission_name_ar = 'رسوم الدخول', admission_jordanian = 0.25, admission_resident = NULL, admission_international = 5, admission_day_visitor = NULL, admission_unit_en = 'per person', admission_unit_ar = 'للفرد', admission_conditions_en = 'Published adult admission reference. Check eligibility and current ticket conditions.', admission_conditions_ar = 'راجع المصدر وشروط الزيارة الحالية قبل الحجز؛ قد تنطبق رسوم أو شروط إضافية.', admission_source_url = 'https://www.ticket.gov.jo/en/prices', admission_source_name = 'Jordan Department of Antiquities eTickets', admission_checked_on = '2026-11-11', updated_at=now() where place_id = 'irbid-umm-qais';

update public.place_visit_facts set admission_kind = 'site_entry', admission_name_en = 'Admission', admission_name_ar = 'رسوم الدخول', admission_jordanian = 0.25, admission_resident = NULL, admission_international = 2, admission_day_visitor = NULL, admission_unit_en = 'per person', admission_unit_ar = 'للفرد', admission_conditions_en = 'Published adult admission reference. Check eligibility and current ticket conditions.', admission_conditions_ar = 'راجع المصدر وشروط الزيارة الحالية قبل الحجز؛ قد تنطبق رسوم أو شروط إضافية.', admission_source_url = 'https://www.ticket.gov.jo/en/prices', admission_source_name = 'Jordan Department of Antiquities eTickets', admission_checked_on = '2026-11-11', updated_at=now() where place_id = 'irbid-pella';

update public.place_visit_facts set hours_text_en = 'Summer: 08:00–19:00; Winter: 08:00–16:00. E-ticket website lists different holiday/Friday hours; verify before travel.', hours_text_ar = 'الصيف: 08:00–19:00؛ الشتاء: 08:00–16:00. يذكر موقع التذاكر أوقاتاً مختلفة للعطل والجمعة؛ يرجى التأكد.', hours_source_url = 'https://museums.visitjordan.com/en/Museum/14', hours_source_name = 'Jordan Museums / Jordan Tourism Board', hours_checked_on = '2026-11-11', admission_kind = 'site_entry', admission_name_en = 'Admission', admission_name_ar = 'رسوم الدخول', admission_jordanian = 0.25, admission_resident = NULL, admission_international = 2, admission_day_visitor = NULL, admission_unit_en = 'per person', admission_unit_ar = 'للفرد', admission_conditions_en = 'Published adult admission reference. Check eligibility and current ticket conditions.', admission_conditions_ar = 'راجع المصدر وشروط الزيارة الحالية قبل الحجز؛ قد تنطبق رسوم أو شروط إضافية.', admission_source_url = 'https://www.ticket.gov.jo/en/prices', admission_source_name = 'Jordan Department of Antiquities eTickets', admission_checked_on = '2026-11-11', updated_at=now() where place_id = 'irbid-dar-saraya';

update public.place_visit_facts set hours_text_en = 'Winter (Nov–Apr): 08:00–16:00; Summer: 08:00–18:30; April/May: 08:00–17:30; Ramadan: 09:00–17:00. Confirm the seasonal schedule before travel.', hours_text_ar = 'الشتاء (نوفمبر–أبريل): 08:00–16:00؛ الصيف: 08:00–18:30؛ أبريل/مايو: 08:00–17:30؛ رمضان: 09:00–17:00. تحقق من الجدول الموسمي قبل الزيارة.', hours_source_url = 'https://ticket.gov.jo/en/opening-hours', hours_source_name = 'Jordan Department of Antiquities eTickets', hours_checked_on = '2026-11-11', admission_kind = 'site_entry', admission_name_en = 'Admission', admission_name_ar = 'رسوم الدخول', admission_jordanian = 0.5, admission_resident = NULL, admission_international = 10, admission_day_visitor = NULL, admission_unit_en = 'per person', admission_unit_ar = 'للفرد', admission_conditions_en = 'Published adult admission reference. Check eligibility and current ticket conditions.', admission_conditions_ar = 'راجع المصدر وشروط الزيارة الحالية قبل الحجز؛ قد تنطبق رسوم أو شروط إضافية.', admission_source_url = 'https://www.ticket.gov.jo/en/prices', admission_source_name = 'Jordan Department of Antiquities eTickets', admission_checked_on = '2026-11-11', updated_at=now() where place_id = 'jerash-roman-city';

update public.place_visit_facts set gps_lat = 32.32477, gps_lon = 35.7281, gps_precision = 'site_point', gps_source_url = 'https://doa.gov.jo/AR/ListDetails/%D9%85%D9%88%D8%A7%D9%82%D8%B9_%D8%A3%D8%AB%D8%B1%D9%8A%D8%A9/1145/7', gps_source_name = 'Jordan Department of Antiquities (published location)', gps_checked_on = '2026-11-11', hours_text_en = 'Winter (Nov–Apr): 08:00–16:00; Summer: 08:00–18:30; April/May: 08:00–17:30; Ramadan: 09:00–17:00. Confirm the seasonal schedule before travel.', hours_text_ar = 'الشتاء (نوفمبر–أبريل): 08:00–16:00؛ الصيف: 08:00–18:30؛ أبريل/مايو: 08:00–17:30؛ رمضان: 09:00–17:00. تحقق من الجدول الموسمي قبل الزيارة.', hours_source_url = 'https://ticket.gov.jo/en/opening-hours', hours_source_name = 'Jordan Department of Antiquities eTickets', hours_checked_on = '2026-11-11', admission_kind = 'site_entry', admission_name_en = 'Admission', admission_name_ar = 'رسوم الدخول', admission_jordanian = 0.25, admission_resident = NULL, admission_international = 3, admission_day_visitor = NULL, admission_unit_en = 'per person', admission_unit_ar = 'للفرد', admission_conditions_en = 'Published adult admission reference. Check eligibility and current ticket conditions.', admission_conditions_ar = 'راجع المصدر وشروط الزيارة الحالية قبل الحجز؛ قد تنطبق رسوم أو شروط إضافية.', admission_source_url = 'https://www.ticket.gov.jo/en/prices', admission_source_name = 'Jordan Department of Antiquities eTickets', admission_checked_on = '2026-11-11', updated_at=now() where place_id = 'ajloun-castle';

update public.place_visit_facts set admission_kind = 'site_entry', admission_name_en = 'Admission', admission_name_ar = 'رسوم الدخول', admission_jordanian = 0.25, admission_resident = NULL, admission_international = 3, admission_day_visitor = NULL, admission_unit_en = 'per person', admission_unit_ar = 'للفرد', admission_conditions_en = 'Published adult admission reference. Check eligibility and current ticket conditions.', admission_conditions_ar = 'راجع المصدر وشروط الزيارة الحالية قبل الحجز؛ قد تنطبق رسوم أو شروط إضافية.', admission_source_url = 'https://www.ticket.gov.jo/en/prices', admission_source_name = 'Jordan Department of Antiquities eTickets', admission_checked_on = '2026-11-11', updated_at=now() where place_id = 'ajloun-mar-elias';

update public.place_visit_facts set admission_kind = 'site_entry', admission_name_en = 'Admission', admission_name_ar = 'رسوم الدخول', admission_jordanian = 0.25, admission_resident = NULL, admission_international = 2, admission_day_visitor = NULL, admission_unit_en = 'per person', admission_unit_ar = 'للفرد', admission_conditions_en = 'Published adult admission reference. Check eligibility and current ticket conditions.', admission_conditions_ar = 'راجع المصدر وشروط الزيارة الحالية قبل الحجز؛ قد تنطبق رسوم أو شروط إضافية.', admission_source_url = 'https://www.ticket.gov.jo/en/prices', admission_source_name = 'Jordan Department of Antiquities eTickets', admission_checked_on = '2026-11-11', review_notes = 'The government ticket page lists Umm Al Jimal; confirm current operational entry and facilities.', updated_at=now() where place_id = 'mafraq-umm-al-jimal';

update public.place_visit_facts set gps_lat = 31.51401, gps_lon = 35.9202, gps_precision = 'site_point', gps_source_url = 'https://doa.gov.jo/AR/ListDetails/%D9%85%D9%88%D8%A7%D9%82%D8%B9_%D8%A3%D8%AB%D8%B1%D9%8A%D8%A9/1145/8', gps_source_name = 'Jordan Department of Antiquities (published location)', gps_checked_on = '2026-11-11', admission_kind = 'site_entry', admission_name_en = 'Admission', admission_name_ar = 'رسوم الدخول', admission_jordanian = 0.25, admission_resident = NULL, admission_international = 3, admission_day_visitor = NULL, admission_unit_en = 'per person', admission_unit_ar = 'للفرد', admission_conditions_en = 'Published adult admission reference. Check eligibility and current ticket conditions.', admission_conditions_ar = 'راجع المصدر وشروط الزيارة الحالية قبل الحجز؛ قد تنطبق رسوم أو شروط إضافية.', admission_source_url = 'https://www.ticket.gov.jo/en/prices', admission_source_name = 'Jordan Department of Antiquities eTickets', admission_checked_on = '2026-11-11', review_notes = 'Department of Antiquities lists Umm ar-Rasas under the capital-governorate archaeological sites; owner''s Madaba governorate classification needs administrative verification.', updated_at=now() where place_id = 'madaba-umm-ar-rasas';

update public.place_visit_facts set hours_text_en = 'Winter (Nov–Apr): 08:00–16:00; Summer: 08:00–18:30; April/May: 08:00–17:30; Ramadan: 09:00–17:00. Confirm the seasonal schedule before travel.', hours_text_ar = 'الشتاء (نوفمبر–أبريل): 08:00–16:00؛ الصيف: 08:00–18:30؛ أبريل/مايو: 08:00–17:30؛ رمضان: 09:00–17:00. تحقق من الجدول الموسمي قبل الزيارة.', hours_source_url = 'https://ticket.gov.jo/en/opening-hours', hours_source_name = 'Jordan Department of Antiquities eTickets', hours_checked_on = '2026-11-11', admission_kind = 'site_entry', admission_name_en = 'Admission', admission_name_ar = 'رسوم الدخول', admission_jordanian = 0.25, admission_resident = NULL, admission_international = 2, admission_day_visitor = NULL, admission_unit_en = 'per person', admission_unit_ar = 'للفرد', admission_conditions_en = 'Published adult admission reference. Check eligibility and current ticket conditions.', admission_conditions_ar = 'راجع المصدر وشروط الزيارة الحالية قبل الحجز؛ قد تنطبق رسوم أو شروط إضافية.', admission_source_url = 'https://www.ticket.gov.jo/en/prices', admission_source_name = 'Jordan Department of Antiquities eTickets', admission_checked_on = '2026-11-11', updated_at=now() where place_id = 'karak-castle';

update public.place_visit_facts set admission_kind = 'site_entry', admission_name_en = 'Admission', admission_name_ar = 'رسوم الدخول', admission_jordanian = 0.25, admission_resident = NULL, admission_international = 1, admission_day_visitor = NULL, admission_unit_en = 'per person', admission_unit_ar = 'للفرد', admission_conditions_en = 'Published adult admission reference. Check eligibility and current ticket conditions.', admission_conditions_ar = 'راجع المصدر وشروط الزيارة الحالية قبل الحجز؛ قد تنطبق رسوم أو شروط إضافية.', admission_source_url = 'https://www.ticket.gov.jo/en/prices', admission_source_name = 'Jordan Department of Antiquities eTickets', admission_checked_on = '2026-11-11', updated_at=now() where place_id = 'maan-shobak-castle';

update public.place_visit_facts set hours_text_en = 'Winter (Nov–Apr): 08:00–16:00; Summer: 08:00–18:30; April/May: 08:00–17:30; Ramadan: 09:00–17:00. Confirm the seasonal schedule before travel.', hours_text_ar = 'الشتاء (نوفمبر–أبريل): 08:00–16:00؛ الصيف: 08:00–18:30؛ أبريل/مايو: 08:00–17:30؛ رمضان: 09:00–17:00. تحقق من الجدول الموسمي قبل الزيارة.', hours_source_url = 'https://ticket.gov.jo/en/opening-hours', hours_source_name = 'Jordan Department of Antiquities eTickets', hours_checked_on = '2026-11-11', admission_kind = 'site_entry', admission_name_en = 'Admission', admission_name_ar = 'رسوم الدخول', admission_jordanian = 0.25, admission_resident = NULL, admission_international = 3, admission_day_visitor = NULL, admission_unit_en = 'per person', admission_unit_ar = 'للفرد', admission_conditions_en = 'Listed as part of Desert Castles category. Confirm whether your ticket covers multiple castles.', admission_conditions_ar = 'راجع المصدر وشروط الزيارة الحالية قبل الحجز؛ قد تنطبق رسوم أو شروط إضافية.', admission_source_url = 'https://www.ticket.gov.jo/en/prices', admission_source_name = 'Jordan Department of Antiquities eTickets', admission_checked_on = '2026-11-11', updated_at=now() where place_id = 'zarqa-qasr-amra';

update public.place_visit_facts set hours_text_en = 'Winter (Nov–Apr): 08:00–16:00; Summer: 08:00–18:30; April/May: 08:00–17:30; Ramadan: 09:00–17:00. Confirm the seasonal schedule before travel.', hours_text_ar = 'الشتاء (نوفمبر–أبريل): 08:00–16:00؛ الصيف: 08:00–18:30؛ أبريل/مايو: 08:00–17:30؛ رمضان: 09:00–17:00. تحقق من الجدول الموسمي قبل الزيارة.', hours_source_url = 'https://ticket.gov.jo/en/opening-hours', hours_source_name = 'Jordan Department of Antiquities eTickets', hours_checked_on = '2026-11-11', admission_kind = 'site_entry', admission_name_en = 'Admission', admission_name_ar = 'رسوم الدخول', admission_jordanian = 0.25, admission_resident = NULL, admission_international = 3, admission_day_visitor = NULL, admission_unit_en = 'per person', admission_unit_ar = 'للفرد', admission_conditions_en = 'Listed as part of Desert Castles category. Confirm whether your ticket covers multiple castles.', admission_conditions_ar = 'راجع المصدر وشروط الزيارة الحالية قبل الحجز؛ قد تنطبق رسوم أو شروط إضافية.', admission_source_url = 'https://www.ticket.gov.jo/en/prices', admission_source_name = 'Jordan Department of Antiquities eTickets', admission_checked_on = '2026-11-11', updated_at=now() where place_id = 'zarqa-qasr-kharana';

update public.place_visit_facts set hours_text_en = 'Winter (Nov–Apr): 08:00–16:00; Summer: 08:00–18:30; April/May: 08:00–17:30; Ramadan: 09:00–17:00. Confirm the seasonal schedule before travel.', hours_text_ar = 'الشتاء (نوفمبر–أبريل): 08:00–16:00؛ الصيف: 08:00–18:30؛ أبريل/مايو: 08:00–17:30؛ رمضان: 09:00–17:00. تحقق من الجدول الموسمي قبل الزيارة.', hours_source_url = 'https://ticket.gov.jo/en/opening-hours', hours_source_name = 'Jordan Department of Antiquities eTickets', hours_checked_on = '2026-11-11', admission_kind = 'site_entry', admission_name_en = 'Admission', admission_name_ar = 'رسوم الدخول', admission_jordanian = 0.25, admission_resident = NULL, admission_international = 3, admission_day_visitor = NULL, admission_unit_en = 'per person', admission_unit_ar = 'للفرد', admission_conditions_en = 'Listed as part of Desert Castles category. Confirm whether your ticket covers multiple castles.', admission_conditions_ar = 'راجع المصدر وشروط الزيارة الحالية قبل الحجز؛ قد تنطبق رسوم أو شروط إضافية.', admission_source_url = 'https://www.ticket.gov.jo/en/prices', admission_source_name = 'Jordan Department of Antiquities eTickets', admission_checked_on = '2026-11-11', updated_at=now() where place_id = 'zarqa-qasr-azraq';

update public.place_visit_facts set admission_kind = 'site_entry', admission_name_en = 'Admission', admission_name_ar = 'رسوم الدخول', admission_jordanian = 0.25, admission_resident = NULL, admission_international = 2, admission_day_visitor = NULL, admission_unit_en = 'per person', admission_unit_ar = 'للفرد', admission_conditions_en = 'Listed in a grouped Mafraq/Rehab/Um Al Jimal schedule; confirm access and inclusion for this specific church site.', admission_conditions_ar = 'راجع المصدر وشروط الزيارة الحالية قبل الحجز؛ قد تنطبق رسوم أو شروط إضافية.', admission_source_url = 'https://international.visitjordan.com/page/17/entrance-fees/', admission_source_name = 'Jordan Tourism Board', admission_checked_on = '2026-11-11', updated_at=now() where place_id = 'mafraq-rehab';

update public.place_visit_facts set admission_kind = 'site_entry', admission_name_en = 'Admission', admission_name_ar = 'رسوم الدخول', admission_jordanian = 0.5, admission_resident = NULL, admission_international = 3, admission_day_visitor = NULL, admission_unit_en = 'per person', admission_unit_ar = 'للفرد', admission_conditions_en = 'Visitor rates from the international Jordan Tourism Board schedule; confirm at the site.', admission_conditions_ar = 'راجع المصدر وشروط الزيارة الحالية قبل الحجز؛ قد تنطبق رسوم أو شروط إضافية.', admission_source_url = 'https://international.visitjordan.com/page/17/entrance-fees/', admission_source_name = 'Jordan Tourism Board', admission_checked_on = '2026-11-11', updated_at=now() where place_id = 'madaba-mount-nebo';

update public.place_visit_facts set admission_kind = 'museum_entry', admission_name_en = 'Museum admission', admission_name_ar = 'دخول المتحف', admission_jordanian = 0.25, admission_resident = NULL, admission_international = 2, admission_day_visitor = NULL, admission_unit_en = 'per person', admission_unit_ar = 'للفرد', admission_conditions_en = 'This reference applies to the Lowest Point Museum only; it does not price all Ghor as-Safi experiences.', admission_conditions_ar = 'راجع المصدر وشروط الزيارة الحالية قبل الحجز؛ قد تنطبق رسوم أو شروط إضافية.', admission_source_url = 'https://international.visitjordan.com/page/17/entrance-fees/', admission_source_name = 'Jordan Tourism Board', admission_checked_on = '2026-11-11', updated_at=now() where place_id = 'karak-ghor-safi';

update public.place_visit_facts set admission_kind = 'site_entry', admission_name_en = 'Admission', admission_name_ar = 'رسوم الدخول', admission_jordanian = 0.25, admission_resident = NULL, admission_international = 3, admission_day_visitor = NULL, admission_unit_en = 'per person', admission_unit_ar = 'للفرد', admission_conditions_en = 'Published for the grouped Aqaba Castle/Hamima/Sharif Hussein Bin Ali Mosque entry. Confirm current ticket at gate.', admission_conditions_ar = 'راجع المصدر وشروط الزيارة الحالية قبل الحجز؛ قد تنطبق رسوم أو شروط إضافية.', admission_source_url = 'https://international.visitjordan.com/page/17/entrance-fees/', admission_source_name = 'Jordan Tourism Board', admission_checked_on = '2026-11-11', updated_at=now() where place_id = 'aqaba-fort';

update public.place_visit_facts set admission_kind = 'site_entry', admission_name_en = 'Admission', admission_name_ar = 'رسوم الدخول', admission_jordanian = 1, admission_resident = NULL, admission_international = 5, admission_day_visitor = NULL, admission_unit_en = 'per person', admission_unit_ar = 'للفرد', admission_conditions_en = 'Wadi Rum protected-area entrance only; guided jeep tours, camps and transportation cost extra.', admission_conditions_ar = 'راجع المصدر وشروط الزيارة الحالية قبل الحجز؛ قد تنطبق رسوم أو شروط إضافية.', admission_source_url = 'https://international.visitjordan.com/page/17/entrance-fees/', admission_source_name = 'Jordan Tourism Board', admission_checked_on = '2026-11-11', updated_at=now() where place_id = 'maan-wadi-rum';

update public.place_visit_facts set hours_text_en = 'Sat–Thu: 09:00–17:00; Friday: 15:00–18:00; Tuesday: closed. The source lists both ''Sat–Thu'' and a Tuesday closure—confirm locally.', hours_text_ar = 'السبت–الخميس: 09:00–17:00؛ الجمعة: 15:00–18:00؛ الثلاثاء: مغلق. المصدر يذكر المدة من السبت إلى الخميس ويستثني الثلاثاء؛ يرجى التأكد.', hours_source_url = 'https://museums.visitjordan.com/en/Museum/5', hours_source_name = 'Jordan Museums / Jordan Tourism Board', hours_checked_on = '2026-11-11', admission_kind = 'museum_entry', admission_name_en = 'Museum admission', admission_name_ar = 'دخول المتحف', admission_jordanian = 1, admission_resident = 1, admission_international = 5, admission_day_visitor = NULL, admission_unit_en = 'per person', admission_unit_ar = 'للفرد', admission_conditions_en = 'Residents also listed at 1 JOD.', admission_conditions_ar = 'راجع المصدر وشروط الزيارة الحالية قبل الحجز؛ قد تنطبق رسوم أو شروط إضافية.', admission_source_url = 'https://international.visitjordan.com/page/17/entrance-fees/', admission_source_name = 'Jordan Tourism Board', admission_checked_on = '2026-11-11', updated_at=now() where place_id = 'amman-jordan-museum';

update public.place_visit_facts set hours_text_en = 'Summer (2 Mar–1 Oct 2026): 06:00–18:00. Winter (2 Oct 2026–1 Mar 2027): 06:30–17:00. These are site and visitor center hours; ticket-office schedules differ.', hours_text_ar = 'الصيف (2 آذار–1 تشرين الأول 2026): 06:00–18:00؛ الشتاء (2 تشرين الأول 2026–1 آذار 2027): 06:30–17:00. هذه ساعات الموقع ومركز الزوار، وقد تختلف مكاتب التذاكر.', hours_source_url = 'https://www.visitpetra.jo/en/Openinghours', hours_source_name = 'Petra Development & Tourism Region Authority', hours_checked_on = '2026-11-11', admission_kind = 'site_entry', admission_name_en = 'Admission', admission_name_ar = 'رسوم الدخول', admission_jordanian = 1, admission_resident = 10, admission_international = 50, admission_day_visitor = 90, admission_unit_en = 'per person for one-day daytime visit', admission_unit_ar = 'للفرد', admission_conditions_en = '50 JOD applies to accommodated international visitors for one day; 90 JOD to same-day international visitors. Arab nationalities 30 JOD. Two-day 55 JOD, three-day 60 JOD. Tickets subject to eligibility; Petra by Night separate.', admission_conditions_ar = 'راجع المصدر وشروط الزيارة الحالية قبل الحجز؛ قد تنطبق رسوم أو شروط إضافية.', admission_source_url = 'https://visitpetra.jo/en/Petrafees', admission_source_name = 'Petra Development & Tourism Region Authority', admission_checked_on = '2026-11-11', updated_at=now() where place_id = 'maan-petra';

update public.place_visit_facts set admission_kind = 'reserve_entry', admission_name_en = 'Reserve entry', admission_name_ar = 'دخول المحمية', admission_jordanian = 2, admission_resident = 5, admission_international = 10, admission_day_visitor = NULL, admission_unit_en = 'per person', admission_unit_ar = 'للفرد', admission_conditions_en = 'JTB lists 16% additional tax. Guided trails and transport may have separate prices; verify with RSCN.', admission_conditions_ar = 'راجع المصدر وشروط الزيارة الحالية قبل الحجز؛ قد تنطبق رسوم أو شروط إضافية.', admission_source_url = 'https://international.visitjordan.com/page/17/entrance-fees/', admission_source_name = 'Jordan Tourism Board', admission_checked_on = '2026-11-11', updated_at=now() where place_id = 'tafilah-dana';

update public.place_visit_facts set admission_kind = 'reserve_entry', admission_name_en = 'Reserve entry', admission_name_ar = 'دخول المحمية', admission_jordanian = 2.5, admission_resident = 6, admission_international = 8, admission_day_visitor = NULL, admission_unit_en = 'per person', admission_unit_ar = 'للفرد', admission_conditions_en = 'JTB lists 16% additional tax; verify with RSCN before travel.', admission_conditions_ar = 'راجع المصدر وشروط الزيارة الحالية قبل الحجز؛ قد تنطبق رسوم أو شروط إضافية.', admission_source_url = 'https://international.visitjordan.com/page/17/entrance-fees/', admission_source_name = 'Jordan Tourism Board', admission_checked_on = '2026-11-11', updated_at=now() where place_id = 'ajloun-forest-reserve';

update public.place_visit_facts set admission_kind = 'reserve_entry', admission_name_en = 'Reserve entry', admission_name_ar = 'دخول المحمية', admission_jordanian = 2.5, admission_resident = 6, admission_international = 8, admission_day_visitor = NULL, admission_unit_en = 'per person', admission_unit_ar = 'للفرد', admission_conditions_en = 'RSCN 2025 daily entrance rates are tax inclusive. JTB table also lists the rates but labels tax separately. Confirm 2026 rates with RSCN.', admission_conditions_ar = 'راجع المصدر وشروط الزيارة الحالية قبل الحجز؛ قد تنطبق رسوم أو شروط إضافية.', admission_source_url = 'https://www.rscn.org.jo/uploaded_files/reservation/AZRAQ%202025-1.pdf', admission_source_name = 'Royal Society for the Conservation of Nature (2025 rates)', admission_checked_on = '2026-11-11', updated_at=now() where place_id = 'zarqa-azraq-wetland';

update public.place_visit_facts set admission_kind = 'reserve_entry', admission_name_en = 'Reserve entry', admission_name_ar = 'دخول المحمية', admission_jordanian = 2.5, admission_resident = 6, admission_international = 8, admission_day_visitor = NULL, admission_unit_en = 'per person', admission_unit_ar = 'للفرد', admission_conditions_en = 'RSCN 2025 lists 2.5/6/8 JOD tax inclusive, but JTB lists different resident/international figures. Confirm the current rate with RSCN before visiting.', admission_conditions_ar = 'راجع المصدر وشروط الزيارة الحالية قبل الحجز؛ قد تنطبق رسوم أو شروط إضافية.', admission_source_url = 'https://rscn.org.jo/uploaded_files/reservation/Shaumari%202025-1.pdf', admission_source_name = 'Royal Society for the Conservation of Nature (2025 rates)', admission_checked_on = '2026-11-11', updated_at=now() where place_id = 'zarqa-shawmari';

update public.place_visit_facts set admission_kind = 'vehicle_entry', admission_name_en = 'Vehicle entrance fee', admission_name_ar = 'رسوم دخول المركبة', admission_jordanian = NULL, admission_resident = NULL, admission_international = NULL, admission_day_visitor = NULL, admission_unit_en = 'per vehicle', admission_unit_ar = 'للمركبة', admission_conditions_en = 'Dibbeen Forest: JOD 2 for a small car or JOD 3 for a large car, plus 16% tax. No per-person admission rate listed.', admission_conditions_ar = 'راجع المصدر وشروط الزيارة الحالية قبل الحجز؛ قد تنطبق رسوم أو شروط إضافية.', admission_source_url = 'https://international.visitjordan.com/page/17/entrance-fees/', admission_source_name = 'Jordan Tourism Board', admission_checked_on = '2026-11-11', updated_at=now() where place_id = 'jerash-dibbeen';

update public.place_visit_facts set hours_text_en = 'Summer: 08:30–19:00. Winter: 08:30–17:00; check holiday changes.', hours_text_ar = 'الصيف: 08:30–19:00. الشتاء: 08:30–17:00. تحقق من ساعات العطل.', hours_source_url = 'https://museums.visitjordan.com/en/museum/13', hours_source_name = 'Jordan Museums / Jordan Tourism Board', hours_checked_on = '2026-11-11', updated_at=now() where place_id = 'balqa-abu-jaber-museum';

update public.place_visit_facts set hours_text_en = 'Sunday–Thursday: 08:00–15:00; Friday and Saturday: closed.', hours_text_ar = 'الأحد–الخميس: 08:00–15:00؛ الجمعة والسبت: مغلق.', hours_source_url = 'https://museums.visitjordan.com/en/Museum/35', hours_source_name = 'Jordan Museums / Jordan Tourism Board', hours_checked_on = '2026-11-11', updated_at=now() where place_id = 'irbid-beit-arar';

update public.place_visit_facts set hours_text_en = 'Little Petra ticket office: summer (2 Mar–1 Oct 2026) 07:00–16:00; winter (2 Oct 2026–1 Mar 2027) 07:00–14:00. Ticket office hours, not guaranteed site access hours.', hours_text_ar = 'مكتب تذاكر البتراء الصغيرة: الصيف (2 آذار–1 تشرين الأول 2026) 07:00–16:00؛ الشتاء (2 تشرين الأول 2026–1 آذار 2027) 07:00–14:00. هي ساعات المكتب وليست ضماناً لفتح الموقع.', hours_source_url = 'https://www.visitpetra.jo/en/Openinghours', hours_source_name = 'Petra Development & Tourism Region Authority', hours_checked_on = '2026-11-11', updated_at=now() where place_id = 'maan-little-petra';

update public.place_visit_facts set gps_lat = 30.7457735, gps_lon = 35.60399, gps_precision = 'site_point', gps_source_url = 'https://doa.gov.jo/AR/ListDetails/%D9%85%D9%88%D8%A7%D9%82%D8%B9_%D8%A3%D8%AB%D8%B1%D9%8A%D8%A9/1145/14', gps_source_name = 'Jordan Department of Antiquities (archaeological area)', gps_checked_on = '2026-11-11', updated_at=now() where place_id = 'tafilah-busaira';

update public.place_visit_facts set review_notes = 'Jordan Department of Antiquities describes Dhiban as in Madaba Governorate. Owner''s catalog lists Karak; fix governorate after review. Source: https://doa.gov.jo/AR/ListDetails/%D9%85%D9%88%D8%A7%D9%82%D8%B9_%D8%A3%D8%AB%D8%B1%D9%8A%D8%A9/1145/9', updated_at=now() where place_id = 'karak-dhiban';

update public.place_visit_facts set review_notes = 'Government eTickets has a listing at https://ticket.gov.jo/en/location/mukawir showing JOD 2 without visitor category, so no nationality-specific fee has been entered.', updated_at=now() where place_id = 'madaba-mukawir';
;

-- ===== seed/20261111_umm_ar_rasas_navigation_caution.sql =====
-- Two official archaeological references identify different points around
-- Umm ar-Rasas. Treat the existing DoA coordinate as a heritage-area
-- reference only, NOT a reliable routing point or visitor entrance.
-- Preserve the source URL and original numeric values for later review.
update public.place_visit_facts
set gps_precision = 'area_reference',
    review_notes = concat_ws(' ', review_notes,
      'Department of Antiquities and UNESCO list differing location references for Umm ar-Rasas; check entrance position before using routing. UNESCO: https://whc.unesco.org/en/list/1093/maps'),
    updated_at = now()
where place_id = 'madaba-umm-ar-rasas'
  and gps_source_url like 'https://doa.gov.jo/%';
;

-- ===== seed/20261111_unesco_property_reference_coordinates.sql =====
-- Five UNESCO World Heritage property reference coordinates.
-- These are declared property positions, not entrance gates or driving pins.
update public.place_visit_facts set
 gps_lat=30.33056, gps_lon=35.44333, gps_precision='area_reference',
 gps_source_url='https://whc.unesco.org/en/list/326/maps',
 gps_source_name='UNESCO World Heritage Centre (Petra property)',
 gps_checked_on='2026-11-11',
 updated_at=now()
where place_id='maan-petra'
  and gps_lat is null;

update public.place_visit_facts set
 gps_lat=31.8018056, gps_lon=36.5873056, gps_precision='area_reference',
 gps_source_url='https://whc.unesco.org/en/list/327/maps',
 gps_source_name='UNESCO World Heritage Centre (Quseir Amra property)',
 gps_checked_on='2026-11-11',
 updated_at=now()
where place_id='zarqa-qasr-amra'
  and gps_lat is null;

update public.place_visit_facts set
 gps_lat=29.6397222, gps_lon=35.4338889, gps_precision='area_reference',
 gps_source_url='https://whc.unesco.org/en/list/1377/maps',
 gps_source_name='UNESCO World Heritage Centre (Wadi Rum property)',
 gps_checked_on='2026-11-11',
 review_notes='UNESCO''s Wadi Rum nomination documents identify the protected area as within Aqaba Governorate. Dataset governorate is Ma''an; needs correction.',
 updated_at=now()
where place_id='maan-wadi-rum'
  and gps_lat is null;

update public.place_visit_facts set
 gps_lat=32.0426111, gps_lon=35.7283056, gps_precision='area_reference',
 gps_source_url='https://whc.unesco.org/en/list/689/maps',
 gps_source_name='UNESCO World Heritage Centre (As-Salt historic urban property)',
 gps_checked_on='2026-11-11',
 updated_at=now()
where place_id='balqa-as-salt'
  and gps_lat is null;

update public.place_visit_facts set
 gps_lat=32.3269444, gps_lon=36.37, gps_precision='area_reference',
 gps_source_url='https://whc.unesco.org/en/list/1721/maps',
 gps_source_name='UNESCO World Heritage Centre (Umm Al-Jimāl property)',
 gps_checked_on='2026-11-11',
 updated_at=now()
where place_id='mafraq-umm-al-jimal'
  and gps_lat is null;
;

-- ===== migrations/20261119_create_travel_journal.sql =====
create extension if not exists pgcrypto;

create table if not exists public.travel_journal_entries (
  id text primary key,
  user_id uuid not null references auth.users(id) on delete cascade,
  title text not null check (char_length(title) between 1 and 80),
  body text not null default '' check (char_length(body) <= 1000),
  visibility text not null default 'private' check (visibility in ('private','shared')),
  place_id text,
  place_name text,
  trip_id text,
  trip_name text,
  photo_path text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create index if not exists travel_journal_owner_created_idx
  on public.travel_journal_entries(user_id, created_at desc);
create index if not exists travel_journal_shared_created_idx
  on public.travel_journal_entries(created_at desc) where visibility = 'shared';

alter table public.travel_journal_entries enable row level security;
create policy "Owners read their journal" on public.travel_journal_entries
  for select to authenticated using (auth.uid() = user_id);
create policy "Community reads shared journal entries" on public.travel_journal_entries
  for select to authenticated using (visibility = 'shared');
create policy "Owners create their journal entries" on public.travel_journal_entries
  for insert to authenticated with check (auth.uid() = user_id);
create policy "Owners update their journal entries" on public.travel_journal_entries
  for update to authenticated using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy "Owners delete their journal entries" on public.travel_journal_entries
  for delete to authenticated using (auth.uid() = user_id);

create table if not exists public.travel_journal_likes (
  entry_id text not null references public.travel_journal_entries(id) on delete cascade,
  user_id uuid not null references auth.users(id) on delete cascade,
  created_at timestamptz not null default now(),
  primary key(entry_id, user_id)
);
alter table public.travel_journal_likes enable row level security;
create policy "Users read likes on visible entries" on public.travel_journal_likes for select to authenticated
  using (user_id = auth.uid() or exists(select 1 from public.travel_journal_entries e where e.id = entry_id and e.visibility = 'shared'));
create policy "Users like visible entries" on public.travel_journal_likes for insert to authenticated
  with check (user_id = auth.uid() and exists(select 1 from public.travel_journal_entries e where e.id = entry_id and (e.visibility = 'shared' or e.user_id = auth.uid())));
create policy "Users remove their likes" on public.travel_journal_likes for delete to authenticated using (user_id = auth.uid());

create table if not exists public.travel_journal_comments (
  id uuid primary key default gen_random_uuid(),
  entry_id text not null references public.travel_journal_entries(id) on delete cascade,
  user_id uuid not null references auth.users(id) on delete cascade,
  body text not null check(char_length(body) between 1 and 280),
  created_at timestamptz not null default now()
);
create index if not exists travel_journal_comments_entry_created_idx on public.travel_journal_comments(entry_id, created_at);
alter table public.travel_journal_comments enable row level security;
create policy "Users read comments on visible entries" on public.travel_journal_comments for select to authenticated
  using (user_id = auth.uid() or exists(select 1 from public.travel_journal_entries e where e.id = entry_id and e.visibility = 'shared'));
create policy "Users comment on visible entries" on public.travel_journal_comments for insert to authenticated
  with check (user_id = auth.uid() and exists(select 1 from public.travel_journal_entries e where e.id = entry_id and (e.visibility = 'shared' or e.user_id = auth.uid())));

insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('journal-media','journal-media',false,10485760,array['image/jpeg','image/png','image/webp'])
on conflict (id) do nothing;
create policy "Owners upload journal photos" on storage.objects for insert to authenticated
  with check (bucket_id = 'journal-media' and (storage.foldername(name))[1] = auth.uid()::text);
create policy "Owners read journal photos" on storage.objects for select to authenticated
  using (bucket_id = 'journal-media' and (storage.foldername(name))[1] = auth.uid()::text);
create policy "Community reads photos for shared entries" on storage.objects for select to authenticated
  using (bucket_id = 'journal-media' and exists (
    select 1 from public.travel_journal_entries e
    where e.photo_path = name and e.visibility = 'shared'
  ));
create policy "Owners update journal photos" on storage.objects for update to authenticated
  using (bucket_id = 'journal-media' and (storage.foldername(name))[1] = auth.uid()::text)
  with check (bucket_id = 'journal-media' and (storage.foldername(name))[1] = auth.uid()::text);
create policy "Owners delete journal photos" on storage.objects for delete to authenticated
  using (bucket_id = 'journal-media' and (storage.foldername(name))[1] = auth.uid()::text);
;

-- ===== migrations/20261128_create_place_feedback.sql =====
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
;

-- ===== missing_tables_setup.sql =====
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
;

-- ===== organizer_portal_setup.sql =====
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
;

-- ===== organizer_marketplace_setup.sql =====
alter table public.organizer_events drop constraint organizer_events_kind_check;
alter table public.organizer_events add constraint organizer_events_kind_check check(kind in ('trip','event','market'));
create table public.marketplace_products (
 id uuid primary key default gen_random_uuid(),
 organizer_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
 title text not null check(char_length(trim(title)) between 2 and 120),
 description text not null default '' check(char_length(description)<=2000),
 category text not null check(category in ('crafts','food','souvenirs','clothing','other')),
 price_jod numeric(10,2) not null check(price_jod>=0),
 stock integer not null check(stock between 0 and 100000),
 published boolean not null default false,
 created_at timestamptz not null default now()
);
create table public.marketplace_orders (
 id uuid primary key default gen_random_uuid(),
 product_id uuid not null references public.marketplace_products(id) on delete restrict,
 buyer_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
 organizer_id uuid not null references auth.users(id) on delete cascade,
 product_name text not null,
 unit_price_jod numeric(10,2) not null,
 quantity integer not null check(quantity between 1 and 100),
 status text not null default 'pending' check(status in ('pending','accepted','rejected','cancelled','fulfilled')),
 created_at timestamptz not null default now()
);
create index marketplace_products_owner_idx on public.marketplace_products(organizer_id);
create index marketplace_orders_owner_idx on public.marketplace_orders(organizer_id);
create index marketplace_orders_buyer_idx on public.marketplace_orders(buyer_id);
create index marketplace_orders_product_idx on public.marketplace_orders(product_id);
alter table public.marketplace_products enable row level security;
alter table public.marketplace_orders enable row level security;
revoke all on public.marketplace_products,public.marketplace_orders from public,anon,authenticated;
grant select on public.marketplace_products,public.marketplace_orders to authenticated;
grant insert(title,description,category,price_jod,stock,published),update(title,description,category,price_jod,stock,published) on public.marketplace_products to authenticated;
grant insert(product_id,quantity),update(status) on public.marketplace_orders to authenticated;
create policy marketplace_product_read on public.marketplace_products for select to authenticated using(published or organizer_id=(select auth.uid()));
create policy marketplace_product_create on public.marketplace_products for insert to authenticated with check(organizer_id=(select auth.uid()) and exists(select 1 from public.account_roles where user_id=(select auth.uid()) and role='organizer'));
create policy marketplace_product_edit on public.marketplace_products for update to authenticated using(organizer_id=(select auth.uid()) and exists(select 1 from public.account_roles where user_id=(select auth.uid()) and role='organizer')) with check(organizer_id=(select auth.uid()) and exists(select 1 from public.account_roles where user_id=(select auth.uid()) and role='organizer'));
create policy marketplace_order_read on public.marketplace_orders for select to authenticated using(buyer_id=(select auth.uid()) or (organizer_id=(select auth.uid()) and exists(select 1 from public.account_roles where user_id=(select auth.uid()) and role='organizer')));
create policy marketplace_order_create on public.marketplace_orders for insert to authenticated with check(buyer_id=(select auth.uid()) and status='pending' and exists(select 1 from public.account_roles where user_id=(select auth.uid()) and role='tourist') and exists(select 1 from public.marketplace_products p where p.id=product_id and p.organizer_id=marketplace_orders.organizer_id and p.published));
create policy marketplace_order_decision on public.marketplace_orders for update to authenticated using(organizer_id=(select auth.uid()) and exists(select 1 from public.account_roles where user_id=(select auth.uid()) and role='organizer') and status in ('pending','accepted')) with check(organizer_id=(select auth.uid()) and exists(select 1 from public.account_roles where user_id=(select auth.uid()) and role='organizer') and status in ('accepted','rejected','fulfilled'));
create policy marketplace_order_cancel on public.marketplace_orders for update to authenticated using(buyer_id=(select auth.uid()) and status='pending') with check(buyer_id=(select auth.uid()) and status='cancelled');
create function private.marketplace_order_guard() returns trigger language plpgsql security invoker set search_path='' as $$
declare p public.marketplace_products%rowtype;
begin
 if tg_op='INSERT' then
  select * into p from public.marketplace_products where id=new.product_id and published;
  if not found or p.stock<new.quantity then raise exception 'Product unavailable or insufficient stock'; end if;
  new.organizer_id:=p.organizer_id; new.product_name:=p.title; new.unit_price_jod:=p.price_jod;
 elsif new.status is distinct from old.status then
  if old.status='pending' and new.status='accepted' then
   update public.marketplace_products set stock=stock-new.quantity where id=new.product_id and organizer_id=auth.uid() and stock>=new.quantity and published;
   if not found then raise exception 'Insufficient stock or product unpublished'; end if;
  elsif not ((old.status='pending' and new.status in ('rejected','cancelled')) or (old.status='accepted' and new.status='fulfilled')) then raise exception 'Invalid order transition';
  end if;
 end if;
 return new;
end $$;
create trigger marketplace_order_guard before insert or update of status on public.marketplace_orders for each row execute function private.marketplace_order_guard();
;

-- ===== portal_roadmap_setup.sql =====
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
;

-- ===== portal_social_setup.sql =====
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
;

-- ===== migrations/20261217111234_taste_jordan_local_meals.sql =====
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
;

-- ===== migrations/20261217113152_tourathi_admin_control_center.sql =====
-- Tourathi administrator control center. Privileged reads expose only necessary
-- account metadata and aggregate operations; private booking details remain private.
create table public.admin_listing_restrictions (
  entity_type text not null check(entity_type in ('event','product')),
  entity_id uuid not null,
  active boolean not null default true,
  reason text not null check(char_length(trim(reason)) between 3 and 500),
  actor_id uuid references auth.users(id) on delete set null,
  updated_at timestamptz not null default now(),
  primary key(entity_type,entity_id)
);
create table public.admin_control_audit (
  id uuid primary key default gen_random_uuid(),
  actor_id uuid references auth.users(id) on delete set null,
  entity_type text not null,
  entity_id text not null,
  action text not null,
  detail text not null default '',
  created_at timestamptz not null default now()
);
create index admin_control_audit_created_idx on public.admin_control_audit(created_at desc);
alter table public.admin_listing_restrictions enable row level security;
alter table public.admin_control_audit enable row level security;
revoke all on public.admin_listing_restrictions,public.admin_control_audit from anon,authenticated;
grant select on public.admin_listing_restrictions,public.admin_control_audit to authenticated;
create policy admin_restrictions_read on public.admin_listing_restrictions for select to authenticated using ((select private.tourathi_is_admin()));
create policy admin_audit_read on public.admin_control_audit for select to authenticated using ((select private.tourathi_is_admin()));
create policy admin_event_read on public.organizer_events for select to authenticated using ((select private.tourathi_is_admin()));
create policy admin_product_read on public.marketplace_products for select to authenticated using ((select private.tourathi_is_admin()));
-- Administrative moderation is a narrow, audited operation rather than a broad
-- admin update policy. An organizer cannot republish a restricted listing.
create function private.admin_guard_listing() returns trigger language plpgsql security definer set search_path='' as $$
declare kind text:=case when TG_TABLE_NAME='organizer_events' then 'event' else 'product' end;
begin
  if exists(select 1 from public.admin_listing_restrictions where entity_type=kind and entity_id=old.id and active) then
    if new.id<>old.id or new.organizer_id<>old.organizer_id then raise exception 'Restricted listing identity cannot change'; end if;
    if (kind='event' and to_jsonb(new)->>'status'='published') or
       (kind='product' and to_jsonb(new)->>'published'='true') then
       raise exception 'Listing restricted by administration. Contact support.';
    end if;
  end if;
  return new;
end $$;
revoke all on function private.admin_guard_listing() from public,anon,authenticated;
create trigger admin_event_guard before update on public.organizer_events for each row execute function private.admin_guard_listing();
create trigger admin_product_guard before update on public.marketplace_products for each row execute function private.admin_guard_listing();

create function private.admin_moderate_listing(p_type text,p_id uuid,p_restrict boolean,p_reason text) returns void
language plpgsql security definer set search_path='' as $$
declare who uuid:=auth.uid(); reason_text text:=trim(coalesce(p_reason,''));
begin
  if who is null or not private.tourathi_is_admin() then raise exception 'Administrator required' using errcode='42501'; end if;
  if p_type not in ('event','product') or p_id is null or p_restrict is null or char_length(reason_text) not between 3 and 500 then raise exception 'Invalid moderation request'; end if;
  if p_type='event' then perform 1 from public.organizer_events where id=p_id for update;
  else perform 1 from public.marketplace_products where id=p_id for update; end if;
  if not found then raise exception 'Listing does not exist'; end if;
  if p_restrict then
    insert into public.admin_listing_restrictions(entity_type,entity_id,active,reason,actor_id)
    values(p_type,p_id,true,reason_text,who)
    on conflict(entity_type,entity_id) do update set active=true,reason=excluded.reason,actor_id=excluded.actor_id,updated_at=now();
    if p_type='event' then update public.organizer_events set status='draft' where id=p_id and status='published';
    else update public.marketplace_products set published=false where id=p_id and published; end if;
  else
    update public.admin_listing_restrictions set active=false,reason=reason_text,actor_id=who,updated_at=now()
      where entity_type=p_type and entity_id=p_id and active;
    if not found then raise exception 'Listing is not restricted'; end if;
  end if;
  insert into public.admin_control_audit(actor_id,entity_type,entity_id,action,detail)
  values(who,p_type,p_id::text,case when p_restrict then 'restricted' else 'released' end,reason_text);
end $$;
revoke all on function private.admin_moderate_listing(text,uuid,boolean,text) from public,anon,authenticated;
grant execute on function private.admin_moderate_listing(text,uuid,boolean,text) to authenticated;
create function public.admin_moderate_listing(p_type text,p_id uuid,p_restrict boolean,p_reason text) returns void
language sql security invoker set search_path='' as $$ select private.admin_moderate_listing(p_type,p_id,p_restrict,p_reason) $$;
revoke all on function public.admin_moderate_listing(text,uuid,boolean,text) from public,anon,authenticated;
grant execute on function public.admin_moderate_listing(text,uuid,boolean,text) to authenticated;

create function private.admin_dashboard_summary() returns jsonb language plpgsql stable security definer set search_path='' as $$
begin
  if auth.uid() is null or not private.tourathi_is_admin() then raise exception 'Administrator required' using errcode='42501'; end if;
  return jsonb_build_object(
    'accounts',(select count(*) from public.account_roles),
    'tourists',(select count(*) from public.account_roles where role='tourist'),
    'organizers',(select count(*) from public.account_roles where role='organizer'),
    'sellers',(select count(*) from public.account_roles where role='seller'),
    'admins',(select count(*) from public.account_roles where role='admin'),
    'destinations',(select count(*) from public.places where is_published),
    'pending_food',(select count(*) from public.food_meals where status='pending'),
    'published_food',(select count(*) from public.food_meals where status='approved' and starts_at>now()),
    'open_reports',(select count(*) from public.content_reports where status in ('open','reviewing')),
    'published_events',(select count(*) from public.organizer_events where status='published' and starts_at>now()),
    'published_products',(select count(*) from public.marketplace_products where published),
    'trip_bookings',(select count(*) from public.organizer_bookings),
    'meal_bookings',(select count(*) from public.food_meal_bookings),
    'market_orders',(select count(*) from public.marketplace_orders),
    'vendor_requests',(select count(*) from public.portal_vendor_requests where status='pending'),
    'restrictions',(select count(*) from public.admin_listing_restrictions where active));
end $$;
revoke all on function private.admin_dashboard_summary() from public,anon,authenticated;
grant execute on function private.admin_dashboard_summary() to authenticated;
create function public.admin_dashboard_summary() returns jsonb language sql stable security invoker set search_path='' as $$select private.admin_dashboard_summary()$$;
revoke all on function public.admin_dashboard_summary() from public,anon,authenticated;
grant execute on function public.admin_dashboard_summary() to authenticated;

create function private.admin_account_directory() returns table(user_id uuid,full_name text,email text,role text,verified boolean,created_at timestamptz)
language plpgsql stable security definer set search_path='' as $$
begin
  if auth.uid() is null or not private.tourathi_is_admin() then raise exception 'Administrator required' using errcode='42501'; end if;
  return query select r.user_id,p.full_name,u.email::text,r.role,u.email_confirmed_at is not null,r.created_at
    from public.account_roles r join auth.users u on u.id=r.user_id left join public.profiles p on p.id=r.user_id order by r.created_at desc;
end $$;
revoke all on function private.admin_account_directory() from public,anon,authenticated;
grant execute on function private.admin_account_directory() to authenticated;
create function public.admin_account_directory() returns table(user_id uuid,full_name text,email text,role text,verified boolean,created_at timestamptz)
language sql stable security invoker set search_path='' as $$select * from private.admin_account_directory()$$;
revoke all on function public.admin_account_directory() from public,anon,authenticated;
grant execute on function public.admin_account_directory() to authenticated;

-- A published-place query omits both hidden places and absent legacy records.
-- Expose only explicitly unpublished IDs so the bundled fallback can respect
-- moderation without dropping missing legacy records.
create function private.tourathi_hidden_place_ids() returns text[] language plpgsql stable security definer set search_path='' as $$
begin
  if auth.uid() is null then raise exception 'Authentication required' using errcode='42501'; end if;
  return coalesce((select array_agg(id order by id) from public.places where not is_published),array[]::text[]);
end $$;
revoke all on function private.tourathi_hidden_place_ids() from public,anon,authenticated;
grant execute on function private.tourathi_hidden_place_ids() to authenticated;
create function public.tourathi_hidden_place_ids() returns text[] language sql stable security invoker set search_path='' as $$select private.tourathi_hidden_place_ids()$$;
revoke all on function public.tourathi_hidden_place_ids() from public,anon,authenticated;
grant execute on function public.tourathi_hidden_place_ids() to authenticated;

create function private.admin_audit_content_change() returns trigger language plpgsql security definer set search_path='' as $$
declare kind text; action_name text; detail_text text:='';
begin
  if auth.uid() is null or not private.tourathi_is_admin() then return new; end if;
  if TG_TABLE_NAME='places' then
    kind:='destination'; action_name:=case when old.is_published is distinct from new.is_published then case when new.is_published then 'published' else 'unpublished' end else 'updated' end;
  elsif TG_TABLE_NAME='content_reports' then
    if old.status is not distinct from new.status then return new; end if;
    kind:='report'; action_name:=new.status;
  elsif TG_TABLE_NAME='food_meals' then
    if old.status is not distinct from new.status then return new; end if;
    kind:='meal'; action_name:=new.status;
  else return new;
  end if;
  insert into public.admin_control_audit(actor_id,entity_type,entity_id,action,detail) values(auth.uid(),kind,new.id::text,action_name,detail_text);
  return new;
end $$;
revoke all on function private.admin_audit_content_change() from public,anon,authenticated;
create trigger admin_audit_place after update on public.places for each row execute function private.admin_audit_content_change();
create trigger admin_audit_report after update on public.content_reports for each row execute function private.admin_audit_content_change();
create trigger admin_audit_food after update on public.food_meals for each row execute function private.admin_audit_content_change();
;
;

-- ===== migrations/20261217113947_admin_portal_scoped_data_api_grants.sql =====
-- Existing RLS policies allowed organizer mutations but the Data API roles lacked
-- matching SQL grants. Grant only the fields that the app is designed to write.
grant update(name_en,name_ar,description_en,description_ar,is_published) on public.places to authenticated;
grant insert(title,destination,description,kind,starts_at,price_jod,capacity,announcement) on public.organizer_events to authenticated;
grant update(title,destination,description,kind,starts_at,price_jod,capacity,announcement,status) on public.organizer_events to authenticated;
grant insert(title,description,category,price_jod,stock) on public.marketplace_products to authenticated;
grant update(title,description,category,price_jod,stock,published) on public.marketplace_products to authenticated;
grant insert(event_id,display_name) on public.organizer_bookings to authenticated;
grant update(status) on public.organizer_bookings to authenticated;
grant insert(product_id,quantity) on public.marketplace_orders to authenticated;
grant update(status) on public.marketplace_orders to authenticated;
grant insert(event_id,business_name,description) on public.portal_vendor_requests to authenticated;
grant update(status,stall) on public.portal_vendor_requests to authenticated;
grant insert(booking_id,body) on public.portal_booking_messages to authenticated;
grant insert(booking_id) on public.portal_attendance to authenticated;
-- A restricted published event is temporarily hidden as a draft; only the
-- audited administrator operation can perform that exceptional transition.
create or replace function private.check_organizer_event_change() returns trigger
language plpgsql set search_path='' as $$
begin
  if new.capacity < (select count(*) from public.organizer_bookings where event_id=old.id and status='confirmed') then raise exception 'Capacity cannot be lower than confirmed bookings'; end if;
  if old.status='cancelled' and new.status<>'cancelled' then raise exception 'Cancelled event cannot be reopened'; end if;
  if old.status='published' and new.status='draft' and not (
    private.tourathi_is_admin() and exists(select 1 from public.admin_listing_restrictions where entity_type='event' and entity_id=old.id and active)
  ) then raise exception 'Published event cannot return to draft'; end if;
  return new;
end $$;
;
;

-- ===== migrations/20261222160000_add_foreign_key_indexes.sql =====
-- Cover foreign keys flagged by the TouRathi Supabase performance advisor.
create index if not exists admin_control_audit_actor_id_fk_idx on public.admin_control_audit (actor_id);
create index if not exists admin_listing_restrictions_actor_id_fk_idx on public.admin_listing_restrictions (actor_id);
create index if not exists place_feedback_user_id_fk_idx on public.place_feedback (user_id);
create index if not exists portal_attendance_checked_by_fk_idx on public.portal_attendance (checked_by);
create index if not exists portal_booking_messages_sender_id_fk_idx on public.portal_booking_messages (sender_id);
create index if not exists portal_group_members_user_id_fk_idx on public.portal_group_members (user_id);
create index if not exists portal_group_messages_user_id_fk_idx on public.portal_group_messages (user_id);
create index if not exists portal_stories_user_id_fk_idx on public.portal_stories (user_id);
create index if not exists travel_journal_comments_user_id_fk_idx on public.travel_journal_comments (user_id);
create index if not exists travel_journal_likes_user_id_fk_idx on public.travel_journal_likes (user_id);
create index if not exists user_saved_places_place_id_fk_idx on public.user_saved_places (place_id);
;

-- ===== migrations/20261225120000_create_ar_experiences.sql =====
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
;

-- ===== migrations/20261225180000_journal_photo_privacy.sql =====
-- Journal photos: an entry may only open photos that belong to its own author.
--
-- Before this, the rule only looked for a shared entry that mentions the photo's
-- address. Anyone could write their own shared entry with somebody else's photo
-- address and so open a photo that is private, or was made private again.
--
-- Safe to run more than once. It changes no entries and no photos.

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
;

-- ===== migrations/20261228200000_social_home_cooks_and_accounts.sql =====
-- Public profiles, follows, blocks, photo stories, private chats, home cooks, phone
-- numbers, account deletion, and browsing without an account.
--
-- Safe to run more than once. It removes no posts, stories, messages or bookings.
-- Existing accounts get a profile named "traveler_…": their real name is NOT made
-- public by this file. Each person chooses the public name in Edit profile.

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
;

-- ===== migrations/20261230190000_seller_portal.sql =====
-- TouRathi: the seller and home cook portal.
-- People who sell goods or food register by themselves. A shop is checked once by an
-- administrator; until then its goods wait, hidden from buyers.
-- Can be run again. Changes no existing row except the new columns.

-- ------------------------------------------------------------------- shops
create table if not exists public.shops (
  user_id uuid primary key default auth.uid() references auth.users(id) on delete cascade,
  shop_name text not null check (char_length(trim(shop_name)) between 2 and 80),
  governorate text not null check (governorate in ('Amman','Irbid','Zarqa','Balqa','Madaba','Karak','Tafilah','Ma''an','Aqaba','Jerash','Ajloun','Mafraq')),
  area text not null default '' check (char_length(area) <= 80),
  about text not null check (char_length(trim(about)) between 20 and 600),
  -- Pick-up, delivery, days: in the seller's own words.
  handover text not null default '' check (char_length(handover) <= 300),
  -- Only filled in when the seller chooses to show the number to signed-in buyers.
  public_phone text check (public_phone is null or public_phone ~ '^\+[1-9][0-9]{7,14}$'),
  photo_path text check (photo_path is null or photo_path like user_id::text || '/%'),
  rules_accepted boolean not null check (rules_accepted),
  status text not null default 'pending' check (status in ('pending','approved','rejected','paused')),
  created_at timestamptz not null default now()
);
create index if not exists shops_status_idx on public.shops(status, governorate);
alter table public.shops enable row level security;
revoke all on public.shops from public, anon, authenticated;
grant select, insert, update on public.shops to authenticated;
grant select(user_id, shop_name, governorate, area, about, handover, status, created_at, photo_path) on public.shops to anon;
drop policy if exists shop_read on public.shops;
create policy shop_read on public.shops for select to authenticated using (
  (status='approved' and not private.social_blocked(user_id)) or user_id=(select auth.uid()) or (select private.tourathi_is_admin()));
drop policy if exists guest_shops on public.shops;
create policy guest_shops on public.shops for select to anon using (status='approved');
drop policy if exists shop_apply on public.shops;
create policy shop_apply on public.shops for insert to authenticated with check (user_id=(select auth.uid()) and status='pending');
drop policy if exists shop_edit on public.shops;
create policy shop_edit on public.shops for update to authenticated
  using (user_id=(select auth.uid()) or (select private.tourathi_is_admin()))
  with check (user_id=(select auth.uid()) or (select private.tourathi_is_admin()));

create or replace function private.shop_guard() returns trigger language plpgsql security definer set search_path='' as $$
begin
  if auth.uid() is null then raise exception 'Authentication required'; end if;
  if tg_op='INSERT' then
    if new.status<>'pending' then raise exception 'A shop must be reviewed first'; end if;
    if not exists(select 1 from public.account_contacts c where c.user_id=new.user_id) then raise exception 'Add a phone number first'; end if;
    return new;
  end if;
  if new.user_id<>old.user_id or new.created_at<>old.created_at then raise exception 'Shop identity cannot change'; end if;
  if auth.uid()=old.user_id then
    if new.status<>old.status and not ((old.status='approved' and new.status='paused') or (old.status='paused' and new.status='approved') or (old.status='rejected' and new.status='pending')) then
      raise exception 'Only an administrator can approve a shop'; end if;
  elsif private.tourathi_is_admin() then
    if (to_jsonb(new)-'status')<>(to_jsonb(old)-'status') or new.status not in ('approved','rejected') then raise exception 'An administrator can only approve or reject'; end if;
  else raise exception 'Access denied'; end if;
  return new;
end $$;
revoke all on function private.shop_guard() from public, anon, authenticated;
drop trigger if exists shop_guard on public.shops;
create trigger shop_guard before insert or update on public.shops for each row execute function private.shop_guard();

-- ---------------------------------------------------------- who may sell what
-- A shop sells anything. A home cook without a shop sells food only.
-- May prepare listings: also while waiting for review.
create or replace function private.market_may_list(who uuid, what text) returns boolean language sql stable security definer set search_path='' as $$
  select exists(select 1 from public.account_roles r where r.user_id=who and r.role='organizer')
      or exists(select 1 from public.shops s where s.user_id=who and s.status<>'rejected')
      or (what='food' and exists(select 1 from public.home_cooks c where c.user_id=who and c.status<>'rejected'))
$$;
-- Buyers can see the listings.
create or replace function private.market_is_open(who uuid, what text) returns boolean language sql stable security definer set search_path='' as $$
  select exists(select 1 from public.account_roles r where r.user_id=who and r.role='organizer')
      or exists(select 1 from public.shops s where s.user_id=who and s.status='approved')
      or (what='food' and exists(select 1 from public.home_cooks c where c.user_id=who and c.status='approved'))
$$;
revoke all on function private.market_may_list(uuid,text), private.market_is_open(uuid,text) from public, anon, authenticated;
grant execute on function private.market_may_list(uuid,text) to authenticated;

-- ---------------------------------------------------------------- products
alter table public.marketplace_products add column if not exists photo_path text not null default '';
alter table public.marketplace_products add column if not exists allergens text not null default '';
-- Written by the database only, so that buyers need one simple question.
alter table public.marketplace_products add column if not exists seller_open boolean not null default false;
alter table public.marketplace_products add column if not exists seller_name text not null default '';
alter table public.marketplace_products add column if not exists seller_governorate text not null default '';
alter table public.marketplace_products drop constraint if exists product_photo_is_own;
alter table public.marketplace_products add constraint product_photo_is_own check (photo_path='' or (photo_path like organizer_id::text || '/%' and char_length(photo_path)<=400));
alter table public.marketplace_products drop constraint if exists product_allergens;
alter table public.marketplace_products add constraint product_allergens check (char_length(allergens)<=500 and (category<>'food' or char_length(trim(allergens))>=2)) not valid;
grant insert(photo_path, allergens), update(photo_path, allergens), delete on public.marketplace_products to authenticated;

create or replace function private.market_stamp_product() returns trigger language plpgsql security definer set search_path='' as $$
begin
  new.seller_open := private.market_is_open(new.organizer_id, new.category);
  select s.shop_name, s.governorate into new.seller_name, new.seller_governorate from public.shops s where s.user_id=new.organizer_id;
  if not found then
    select c.display_name, c.governorate into new.seller_name, new.seller_governorate from public.home_cooks c where c.user_id=new.organizer_id;
  end if;
  if not found then
    select p.display_name, '' into new.seller_name, new.seller_governorate from public.social_profiles p where p.user_id=new.organizer_id;
  end if;
  new.seller_name := coalesce(new.seller_name,''); new.seller_governorate := coalesce(new.seller_governorate,'');
  return new;
end $$;
revoke all on function private.market_stamp_product() from public, anon, authenticated;
drop trigger if exists market_stamp_product on public.marketplace_products;
create trigger market_stamp_product before insert or update on public.marketplace_products for each row execute function private.market_stamp_product();

-- A shop, cook or role that changes brings its products up to date.
create or replace function private.market_refresh_products() returns trigger language plpgsql security definer set search_path='' as $$
begin
  update public.marketplace_products set seller_open=seller_open where organizer_id=coalesce(new.user_id,old.user_id);
  return null;
end $$;
revoke all on function private.market_refresh_products() from public, anon, authenticated;
drop trigger if exists market_refresh on public.shops;
create trigger market_refresh after insert or update or delete on public.shops for each row execute function private.market_refresh_products();
drop trigger if exists market_refresh on public.home_cooks;
create trigger market_refresh after insert or update or delete on public.home_cooks for each row execute function private.market_refresh_products();
drop trigger if exists market_refresh on public.account_roles;
create trigger market_refresh after update of role on public.account_roles for each row execute function private.market_refresh_products();
update public.marketplace_products set seller_open=seller_open;

drop policy if exists marketplace_product_read on public.marketplace_products;
create policy marketplace_product_read on public.marketplace_products for select to authenticated using
  ((published and seller_open and not private.social_blocked(organizer_id)) or organizer_id=(select auth.uid()));
drop policy if exists guest_products on public.marketplace_products;
create policy guest_products on public.marketplace_products for select to anon using (published and seller_open);
drop policy if exists marketplace_product_create on public.marketplace_products;
create policy marketplace_product_create on public.marketplace_products for insert to authenticated with check
  (organizer_id=(select auth.uid()) and private.market_may_list((select auth.uid()), category));
drop policy if exists marketplace_product_edit on public.marketplace_products;
create policy marketplace_product_edit on public.marketplace_products for update to authenticated
  using (organizer_id=(select auth.uid()))
  with check (organizer_id=(select auth.uid()) and private.market_may_list((select auth.uid()), category));
drop policy if exists marketplace_product_remove on public.marketplace_products;
create policy marketplace_product_remove on public.marketplace_products for delete to authenticated using (organizer_id=(select auth.uid()));

-- ------------------------------------------------------------------ orders
alter table public.marketplace_orders add column if not exists note text not null default '';
alter table public.marketplace_orders drop constraint if exists order_note_length;
alter table public.marketplace_orders add constraint order_note_length check (char_length(note)<=300);
grant insert(note) on public.marketplace_orders to authenticated;
drop policy if exists marketplace_order_read on public.marketplace_orders;
create policy marketplace_order_read on public.marketplace_orders for select to authenticated using
  (buyer_id=(select auth.uid()) or organizer_id=(select auth.uid()));
drop policy if exists marketplace_order_create on public.marketplace_orders;
create policy marketplace_order_create on public.marketplace_orders for insert to authenticated with check
  (buyer_id=(select auth.uid()) and organizer_id<>(select auth.uid()) and status='pending'
   and exists(select 1 from public.account_roles where user_id=(select auth.uid()) and role in ('tourist','seller'))
   and exists(select 1 from public.marketplace_products p where p.id=product_id and p.organizer_id=marketplace_orders.organizer_id and p.published and p.seller_open));
drop policy if exists marketplace_order_decision on public.marketplace_orders;
create policy marketplace_order_decision on public.marketplace_orders for update to authenticated
  using (organizer_id=(select auth.uid()) and status in ('pending','accepted'))
  with check (organizer_id=(select auth.uid()) and status in ('accepted','rejected','fulfilled'));

create or replace function private.marketplace_order_guard() returns trigger language plpgsql security invoker set search_path='' as $$
declare p public.marketplace_products%rowtype;
begin
 if tg_op='INSERT' then
  select * into p from public.marketplace_products where id=new.product_id and published and seller_open;
  if not found or p.stock<new.quantity then raise exception 'Product unavailable or insufficient stock'; end if;
  if p.organizer_id=auth.uid() then raise exception 'You cannot order your own product'; end if;
  new.organizer_id:=p.organizer_id; new.product_name:=p.title; new.unit_price_jod:=p.price_jod;
 elsif new.status is distinct from old.status then
  if old.status='pending' and new.status='accepted' then
   update public.marketplace_products set stock=stock-new.quantity where id=new.product_id and organizer_id=auth.uid() and stock>=new.quantity;
   if not found then raise exception 'Insufficient stock'; end if;
  elsif not ((old.status='pending' and new.status in ('rejected','cancelled')) or (old.status='accepted' and new.status='fulfilled')) then raise exception 'Invalid order transition';
  end if;
 end if;
 return new;
end $$;

-- ------------------------------------------------------------------ photos
insert into storage.buckets (id,name,public,file_size_limit,allowed_mime_types)
values ('market-photos','market-photos',false,5242880,array['image/jpeg','image/png','image/webp'])
on conflict (id) do nothing;
drop policy if exists market_photo_add on storage.objects;
create policy market_photo_add on storage.objects for insert to authenticated with check
  (bucket_id='market-photos' and (storage.foldername(name))[1]=(select auth.uid())::text and private.market_may_list((select auth.uid()),'food'));
drop policy if exists market_photo_read on storage.objects;
create policy market_photo_read on storage.objects for select to authenticated using
  (bucket_id='market-photos' and ((storage.foldername(name))[1]=(select auth.uid())::text
    or exists(select 1 from public.marketplace_products p where p.photo_path=storage.objects.name)
    or exists(select 1 from public.shops s where s.photo_path=storage.objects.name)));
drop policy if exists guest_market_photos on storage.objects;
create policy guest_market_photos on storage.objects for select to anon using
  (bucket_id='market-photos' and (
    exists(select 1 from public.marketplace_products p where p.photo_path=storage.objects.name)
    or exists(select 1 from public.shops s where s.photo_path=storage.objects.name)));
drop policy if exists market_photo_remove on storage.objects;
create policy market_photo_remove on storage.objects for delete to authenticated using
  (bucket_id='market-photos' and (storage.foldername(name))[1]=(select auth.uid())::text
   and not exists(select 1 from public.marketplace_products p where p.photo_path=storage.objects.name)
   and not exists(select 1 from public.shops s where s.photo_path=storage.objects.name));

-- ---------------------------------------------------------------- accounts
-- Registering in the portal makes a seller account. Nothing else that a person
-- sends while signing up can change the role.
create or replace function public.tourathi_create_user_profile()
returns trigger language plpgsql security definer set search_path = ''
as $$
declare full_name text := left(coalesce(new.raw_user_meta_data ->> 'full_name', ''), 120);
        phone text := coalesce(new.raw_user_meta_data ->> 'phone', '');
begin
  insert into public.profiles (id, full_name) values (new.id, full_name);
  insert into public.account_roles (user_id, role) values (new.id, case when new.raw_user_meta_data ->> 'account_type' = 'seller' then 'seller' else 'tourist' end);
  insert into public.social_profiles (user_id, username, display_name)
    values (new.id, private.social_free_username(full_name, new.id), left(full_name, 80));
  -- A number that is not valid must never stop someone from signing up.
  if phone ~ '^\+[1-9][0-9]{7,14}$' then
    insert into public.account_contacts (user_id, phone) values (new.id, phone);
  end if;
  return new;
end;
$$;

-- Sellers may also travel: book meals and trips like everybody else.
create or replace function private.food_guard_booking() returns trigger language plpgsql security definer set search_path='' as $$
declare caller uuid:=auth.uid(); meal public.food_meals%rowtype; taken integer; caller_role text;
begin
  if caller is null then raise exception 'Authentication required'; end if;
  select role into caller_role from public.account_roles where user_id=caller;
  select * into meal from public.food_meals where id=new.meal_id for update;
  if not found then raise exception 'Meal not found'; end if;
  if tg_op='INSERT' then
    if coalesce(caller_role,'') not in ('tourist','seller') or new.guest_id<>caller or meal.organizer_id=caller or meal.status<>'approved' or meal.starts_at<=now() or new.status<>'pending' or new.party_size>meal.capacity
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
drop policy if exists food_booking_create on public.food_meal_bookings;
create policy food_booking_create on public.food_meal_bookings for insert to authenticated with check
  (guest_id=(select auth.uid()) and status='pending' and exists(select 1 from public.account_roles r where r.user_id=(select auth.uid()) and r.role in ('tourist','seller')));
drop policy if exists tourist_booking_insert on public.organizer_bookings;
create policy tourist_booking_insert on public.organizer_bookings for insert to authenticated with check
  (tourist_id=(select auth.uid()) and status='pending'
   and exists(select 1 from public.account_roles r where r.user_id=(select auth.uid()) and r.role in ('tourist','seller'))
   and exists(select 1 from public.organizer_events e where e.id=event_id and e.status='published' and e.starts_at>now()));

create or replace function public.prepare_account_deletion() returns void language plpgsql security definer set search_path='' as $$
begin
  if auth.uid() is null then raise exception 'Authentication required'; end if;
  if exists(select 1 from public.account_roles where user_id=auth.uid() and role='admin') then
    raise exception 'An administrator account cannot be deleted in the app'; end if;
  delete from public.food_meals where organizer_id=auth.uid();
  -- Orders keep their product, so they have to go first.
  delete from public.marketplace_orders where organizer_id=auth.uid() or buyer_id=auth.uid();
  delete from public.marketplace_products where organizer_id=auth.uid();
  delete from public.shops where user_id=auth.uid();
  delete from public.home_cooks where user_id=auth.uid();
end $$;

-- ----------------------------------------------------------------- reports
alter table public.content_reports drop constraint if exists content_reports_content_type_check;
alter table public.content_reports add constraint content_reports_content_type_check check (content_type in
  ('community_story','journal_entry','journal_comment','group_message','food_meal','direct_message','profile','home_cook','shop','product'));
;

-- ===== migrations/20270102150000_seller_research.sql =====
-- TouRathi: shops and home kitchens found by research, to be invited.
-- Administrators only. It holds open questions about private people, so the rows
-- are loaded straight into the database and never kept in this public repository.
-- Can be run again. Changes no existing row.
create table if not exists public.vendor_leads (
  id uuid primary key default gen_random_uuid(),
  kind text not null check (kind in ('shop','food')),
  number integer not null,
  name text not null,
  status text not null,
  governorate text not null check (governorate in ('Amman','Irbid','Zarqa','Balqa','Madaba','Karak','Tafilah','Ma''an','Aqaba','Jerash','Ajloun','Mafraq')),
  site text not null default '',
  place_id text,
  -- The report had no official name and describes the seller instead.
  descriptive boolean not null default false,
  summary text not null default '',
  to_check text not null default '',
  last_post text,
  area_ar text not null default '',
  note_ar text not null default '',
  sources text[] not null default '{}',
  report_page integer,
  -- Whether the app's own list of gift shops has it.
  shown boolean not null default false,
  contact text not null default 'new' check (contact in ('new','contacted','agreed','declined')),
  admin_note text not null default '' check (char_length(admin_note) <= 1000),
  created_at timestamptz not null default now(),
  unique (kind, number)
);
alter table public.vendor_leads enable row level security;
revoke all on public.vendor_leads from public, anon, authenticated;
grant select, update(contact, admin_note) on public.vendor_leads to authenticated;
drop policy if exists vendor_leads_read on public.vendor_leads;
create policy vendor_leads_read on public.vendor_leads for select to authenticated using ((select private.tourathi_is_admin()));
drop policy if exists vendor_leads_note on public.vendor_leads;
create policy vendor_leads_note on public.vendor_leads for update to authenticated
  using ((select private.tourathi_is_admin())) with check ((select private.tourathi_is_admin()));

-- Home kitchens that agreed to be shown. Travelers see the published ones only;
-- the private notes and open questions stay in vendor_leads.
create table if not exists public.home_food (
  number integer primary key,
  name text not null,
  name_ar text not null,
  governorate text not null check (governorate in ('Amman','Irbid','Zarqa','Balqa','Madaba','Karak','Tafilah','Ma''an','Aqaba','Jerash','Ajloun','Mafraq')),
  about text not null,
  about_ar text not null,
  last_post text,
  sources text[] not null default '{}',
  published boolean not null default false
);
alter table public.home_food enable row level security;
revoke all on public.home_food from public, anon, authenticated;
grant select on public.home_food to anon, authenticated;
grant update(published) on public.home_food to authenticated;
drop policy if exists guest_home_food on public.home_food;
create policy guest_home_food on public.home_food for select to anon using (published);
drop policy if exists home_food_read on public.home_food;
create policy home_food_read on public.home_food for select to authenticated using (published or (select private.tourathi_is_admin()));
drop policy if exists home_food_switch on public.home_food;
create policy home_food_switch on public.home_food for update to authenticated
  using ((select private.tourathi_is_admin())) with check ((select private.tourathi_is_admin()));
;

-- ===== migrations/20270102230000_ratings_codes_notices.sql =====
-- TouRathi: ratings for goods, saved goods and shops, discount codes of sellers,
-- and the list of notices (new order, answer to a booking, message).
-- Can be run again. Changes no existing row except the new columns.

-- ---------------------------------------------------------------- ratings
alter table public.marketplace_products add column if not exists rating numeric(3,2) not null default 0;
alter table public.marketplace_products add column if not exists rating_count integer not null default 0;
create table if not exists public.product_reviews (
  id uuid primary key default gen_random_uuid(),
  order_id uuid not null unique references public.marketplace_orders(id) on delete cascade,
  product_id uuid not null references public.marketplace_products(id) on delete cascade,
  seller_id uuid not null references auth.users(id) on delete cascade,
  author_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  author_name text not null default '',
  rating integer not null check (rating between 1 and 5),
  comment text not null default '' check (char_length(comment)<=500),
  created_at timestamptz not null default now()
);
create index if not exists product_reviews_product_idx on public.product_reviews(product_id, created_at desc);
create index if not exists product_reviews_seller_idx on public.product_reviews(seller_id, created_at desc);
create index if not exists product_reviews_author_idx on public.product_reviews(author_id);
alter table public.product_reviews enable row level security;
revoke all on public.product_reviews from public, anon, authenticated;
grant select(id, product_id, seller_id, author_name, rating, comment, created_at) on public.product_reviews to anon;
grant select, insert(order_id, rating, comment), update(rating, comment), delete on public.product_reviews to authenticated;
drop policy if exists guest_reviews on public.product_reviews;
create policy guest_reviews on public.product_reviews for select to anon using
  (exists(select 1 from public.marketplace_products p where p.id=product_id));
drop policy if exists review_read on public.product_reviews;
create policy review_read on public.product_reviews for select to authenticated using
  (author_id=(select auth.uid()) or seller_id=(select auth.uid()) or (select private.tourathi_is_admin())
   or exists(select 1 from public.marketplace_products p where p.id=product_id));
drop policy if exists review_add on public.product_reviews;
create policy review_add on public.product_reviews for insert to authenticated with check (author_id=(select auth.uid()));
drop policy if exists review_edit on public.product_reviews;
create policy review_edit on public.product_reviews for update to authenticated
  using (author_id=(select auth.uid())) with check (author_id=(select auth.uid()));
drop policy if exists review_remove on public.product_reviews;
create policy review_remove on public.product_reviews for delete to authenticated using
  (author_id=(select auth.uid()) or (select private.tourathi_is_admin()));

-- Only a buyer who received the order may rate it. Who, what and from whom is
-- taken from the order, and others see the first name only.
create or replace function private.review_guard() returns trigger language plpgsql security definer set search_path='' as $$
declare o public.marketplace_orders%rowtype;
begin
  select * into o from public.marketplace_orders where id=new.order_id;
  if not found or o.buyer_id is distinct from auth.uid() or o.status<>'fulfilled' then
    raise exception 'Only a delivered order can be rated'; end if;
  new.product_id:=o.product_id; new.seller_id:=o.organizer_id; new.author_id:=o.buyer_id; new.created_at:=now();
  select split_part(trim(s.display_name),' ',1) into new.author_name from public.social_profiles s where s.user_id=o.buyer_id;
  new.author_name:=coalesce(new.author_name,'');
  return new;
end $$;
create or replace function private.review_refresh() returns trigger language plpgsql security definer set search_path='' as $$
declare item uuid:=coalesce(new.product_id,old.product_id);
begin
  update public.marketplace_products set
    rating=coalesce((select avg(r.rating) from public.product_reviews r where r.product_id=item),0),
    rating_count=(select count(*) from public.product_reviews r where r.product_id=item)
  where id=item;
  return null;
end $$;
revoke all on function private.review_guard(), private.review_refresh() from public, anon, authenticated;
drop trigger if exists review_guard on public.product_reviews;
create trigger review_guard before insert on public.product_reviews for each row execute function private.review_guard();
drop trigger if exists review_refresh on public.product_reviews;
create trigger review_refresh after insert or update or delete on public.product_reviews for each row execute function private.review_refresh();

-- ------------------------------------------------------------------ saved
create table if not exists public.market_saves (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  product_id uuid references public.marketplace_products(id) on delete cascade,
  seller_id uuid references auth.users(id) on delete cascade,
  created_at timestamptz not null default now(),
  check (num_nonnulls(product_id, seller_id)=1),
  unique (user_id, product_id), unique (user_id, seller_id)
);
create index if not exists market_saves_product_idx on public.market_saves(product_id);
create index if not exists market_saves_seller_idx on public.market_saves(seller_id);
alter table public.market_saves enable row level security;
revoke all on public.market_saves from public, anon, authenticated;
grant select, insert(product_id, seller_id), delete on public.market_saves to authenticated;
drop policy if exists saves_own on public.market_saves;
create policy saves_own on public.market_saves for all to authenticated
  using (user_id=(select auth.uid())) with check (user_id=(select auth.uid()));

-- --------------------------------------------------------- discount codes
create table if not exists public.discount_codes (
  id uuid primary key default gen_random_uuid(),
  seller_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  code text not null check (code ~ '^[A-Z0-9]{3,20}$'),
  percent integer not null check (percent between 5 and 90),
  ends_on date,
  max_uses integer check (max_uses between 1 and 10000),
  active boolean not null default true,
  created_at timestamptz not null default now(),
  unique (seller_id, code)
);
alter table public.discount_codes enable row level security;
revoke all on public.discount_codes from public, anon, authenticated;
grant select, insert(code, percent, ends_on, max_uses), update(active), delete on public.discount_codes to authenticated;
drop policy if exists codes_read on public.discount_codes;
create policy codes_read on public.discount_codes for select to authenticated using (seller_id=(select auth.uid()));
drop policy if exists codes_add on public.discount_codes;
create policy codes_add on public.discount_codes for insert to authenticated with check
  (seller_id=(select auth.uid()) and private.market_may_list((select auth.uid()),'food'));
drop policy if exists codes_edit on public.discount_codes;
create policy codes_edit on public.discount_codes for update to authenticated
  using (seller_id=(select auth.uid())) with check (seller_id=(select auth.uid()));
drop policy if exists codes_remove on public.discount_codes;
create policy codes_remove on public.discount_codes for delete to authenticated using (seller_id=(select auth.uid()));

alter table public.marketplace_orders add column if not exists discount_code text;
alter table public.marketplace_orders add column if not exists discount_percent integer not null default 0;
grant insert(discount_code) on public.marketplace_orders to authenticated;

-- The discount of a code that works today, or nothing. Buyers cannot list codes.
create or replace function private.market_discount(seller uuid, wanted text) returns integer language plpgsql volatile security definer set search_path='' as $$
declare c public.discount_codes%rowtype;
begin
  select * into c from public.discount_codes d where d.seller_id=seller and d.code=upper(trim(wanted)) and d.active
    and (d.ends_on is null or d.ends_on>=(now() at time zone 'Asia/Amman')::date) for update;
  if not found then return null; end if;
  if c.max_uses is not null and (select count(*) from public.marketplace_orders o where o.organizer_id=seller
      and o.discount_code=c.code and o.status not in ('rejected','cancelled'))>=c.max_uses then return null; end if;
  return c.percent;
end $$;
revoke all on function private.market_discount(uuid,text) from public, anon, authenticated;
grant execute on function private.market_discount(uuid,text) to authenticated;
-- Shows the new price before the order is sent.
create or replace function public.check_discount(p_seller uuid, p_code text) returns integer language sql volatile security invoker set search_path='' as
$$ select private.market_discount(p_seller, p_code) $$;
revoke all on function public.check_discount(uuid,text) from public, anon;
grant execute on function public.check_discount(uuid,text) to authenticated;

create or replace function private.marketplace_order_guard() returns trigger language plpgsql security invoker set search_path='' as $$
declare p public.marketplace_products%rowtype;
begin
 if tg_op='INSERT' then
  select * into p from public.marketplace_products where id=new.product_id and published and seller_open;
  if not found or p.stock<new.quantity then raise exception 'Product unavailable or insufficient stock'; end if;
  if p.organizer_id=auth.uid() then raise exception 'You cannot order your own product'; end if;
  new.organizer_id:=p.organizer_id; new.product_name:=p.title; new.unit_price_jod:=p.price_jod;
  new.discount_percent:=0; new.discount_code:=nullif(upper(trim(new.discount_code)),'');
  if new.discount_code is not null then
   new.discount_percent:=private.market_discount(p.organizer_id,new.discount_code);
   if new.discount_percent is null then raise exception 'This discount code does not work'; end if;
   new.unit_price_jod:=round(p.price_jod*(100-new.discount_percent)/100,2);
  end if;
 elsif new.status is distinct from old.status then
  if old.status='pending' and new.status='accepted' then
   update public.marketplace_products set stock=stock-new.quantity where id=new.product_id and organizer_id=auth.uid() and stock>=new.quantity;
   if not found then raise exception 'Insufficient stock'; end if;
  elsif not ((old.status='pending' and new.status in ('rejected','cancelled')) or (old.status='accepted' and new.status='fulfilled')) then raise exception 'Invalid order transition';
  end if;
 end if;
 return new;
end $$;

-- ---------------------------------------------------------------- notices
-- Written by the database only. [ref] is what to open, [detail] what it is about.
create table if not exists public.notices (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  kind text not null,
  ref text not null default '',
  detail text not null default '',
  created_at timestamptz not null default now(),
  read_at timestamptz
);
create index if not exists notices_user_idx on public.notices(user_id, created_at desc);
create index if not exists notices_unread_idx on public.notices(user_id) where read_at is null;
alter table public.notices enable row level security;
revoke all on public.notices from public, anon, authenticated;
grant select, update(read_at), delete on public.notices to authenticated;
drop policy if exists notices_read on public.notices;
create policy notices_read on public.notices for select to authenticated using (user_id=(select auth.uid()));
drop policy if exists notices_seen on public.notices;
create policy notices_seen on public.notices for update to authenticated using (user_id=(select auth.uid())) with check (user_id=(select auth.uid()));
drop policy if exists notices_remove on public.notices;
create policy notices_remove on public.notices for delete to authenticated using (user_id=(select auth.uid()));

create or replace function private.notify(who uuid, what text, about text, words text) returns void language plpgsql security definer set search_path='' as $$
begin
  if who is null or who=auth.uid() then return; end if;
  insert into public.notices(user_id,kind,ref,detail) values (who,what,coalesce(about,''),left(coalesce(words,''),200));
  -- The list stays short: nobody reads what is older than three months.
  delete from public.notices where user_id=who and created_at<now()-interval '90 days';
end $$;
create or replace function private.notice_order() returns trigger language plpgsql security definer set search_path='' as $$
begin
  if tg_op='INSERT' then perform private.notify(new.organizer_id,'order_new',new.id::text,new.quantity||' × '||new.product_name);
  elsif new.status is distinct from old.status then
    perform private.notify(case when new.status='cancelled' then new.organizer_id else new.buyer_id end,'order_'||new.status,new.id::text,new.product_name);
  end if;
  return null;
end $$;
create or replace function private.notice_meal() returns trigger language plpgsql security definer set search_path='' as $$
begin
  if tg_op='INSERT' then perform private.notify(new.organizer_id,'meal_new',new.id::text,new.meal_title);
  elsif new.status is distinct from old.status then
    perform private.notify(case when new.status='cancelled' then new.organizer_id else new.guest_id end,'meal_'||new.status,new.id::text,new.meal_title);
  end if;
  return null;
end $$;
create or replace function private.notice_trip() returns trigger language plpgsql security definer set search_path='' as $$
declare e public.organizer_events%rowtype;
begin
  select * into e from public.organizer_events where id=new.event_id;
  if tg_op='INSERT' then perform private.notify(e.organizer_id,'trip_new',new.id::text,e.title);
  elsif new.status is distinct from old.status then
    perform private.notify(case when new.status='cancelled' then e.organizer_id else new.tourist_id end,'trip_'||new.status,new.id::text,e.title);
  end if;
  return null;
end $$;
create or replace function private.notice_review() returns trigger language plpgsql security definer set search_path='' as $$
begin
  perform private.notify(new.seller_id,'review_new',new.product_id::text,new.rating||' ★ '||(select p.title from public.marketplace_products p where p.id=new.product_id));
  return null;
end $$;
-- One unread notice for each person who writes, however many messages there are.
create or replace function private.notice_message() returns trigger language plpgsql security definer set search_path='' as $$
declare other uuid; sender text;
begin
  if tg_op='UPDATE' then
    if new.read_at is not null and old.read_at is null then
      update public.notices set read_at=now() where user_id=auth.uid() and kind='message' and ref=new.sender_id::text and read_at is null;
    end if;
    return null;
  end if;
  select case when t.user_a=new.sender_id then t.user_b else t.user_a end into other from public.direct_threads t where t.id=new.thread_id;
  select s.display_name into sender from public.social_profiles s where s.user_id=new.sender_id;
  update public.notices set created_at=now() where user_id=other and kind='message' and ref=new.sender_id::text and read_at is null;
  if not found then perform private.notify(other,'message',new.sender_id::text,sender); end if;
  return null;
end $$;
create or replace function private.notice_seller() returns trigger language plpgsql security definer set search_path='' as $$
begin
  if new.status is distinct from old.status and new.status in ('approved','rejected') then
    perform private.notify(new.user_id,tg_argv[0]||'_'||new.status,'',case when tg_argv[0]='shop' then to_jsonb(new)->>'shop_name' else to_jsonb(new)->>'display_name' end);
  end if;
  return null;
end $$;
revoke all on function private.notify(uuid,text,text,text), private.notice_order(), private.notice_meal(), private.notice_trip(),
  private.notice_review(), private.notice_message(), private.notice_seller() from public, anon, authenticated;
drop trigger if exists notice_order on public.marketplace_orders;
create trigger notice_order after insert or update of status on public.marketplace_orders for each row execute function private.notice_order();
drop trigger if exists notice_meal on public.food_meal_bookings;
create trigger notice_meal after insert or update of status on public.food_meal_bookings for each row execute function private.notice_meal();
drop trigger if exists notice_trip on public.organizer_bookings;
create trigger notice_trip after insert or update of status on public.organizer_bookings for each row execute function private.notice_trip();
drop trigger if exists notice_review on public.product_reviews;
create trigger notice_review after insert on public.product_reviews for each row execute function private.notice_review();
drop trigger if exists notice_message on public.direct_messages;
create trigger notice_message after insert or update of read_at on public.direct_messages for each row execute function private.notice_message();
drop trigger if exists notice_shop on public.shops;
create trigger notice_shop after update of status on public.shops for each row execute function private.notice_seller('shop');
drop trigger if exists notice_cook on public.home_cooks;
create trigger notice_cook after update of status on public.home_cooks for each row execute function private.notice_seller('cook');

-- ---------------------------------------------------------------- reports
alter table public.content_reports drop constraint if exists content_reports_content_type_check;
alter table public.content_reports add constraint content_reports_content_type_check check (content_type in
  ('community_story','journal_entry','journal_comment','group_message','food_meal','direct_message','profile','home_cook','shop','product','product_review'));
;

-- ===== seed/20261225190000_74_more_destinations.sql =====
-- The 74 destinations that were built into the app but missing from the database.
-- Copied from assets/data/tourathi_curated_destinations.json as the app shows them.
-- They are not marked verified. A destination that is already there is left alone.
insert into public.places (id, name_en, name_ar, governorate, category, discovery_context, description_en, description_ar, image_asset, sort_order) values
('listing-bait-shocair', 'Bait Shocair', 'بيت شقير', 'Amman', 'adventure', 'public_directory_lead', 'Bait Shocair is a cultural venue in a heritage house in Old Amman, built in 1927 and described by the tourism profile as a home for music and art. Visitors may find workshops, performances, exhibitions and community events, as well as a cultural kitchen and terrace; check what is scheduled and book ahead.', 'بيت شقير مساحة ثقافية في منزل تراثي بوسط عمّان القديمة، بُني عام 1927 ويصفه الملف السياحي بأنه بيت للموسيقى والفنون. قد يجد الزوار ورشًا وعروضًا ومعارض وفعاليات مجتمعية، إلى جانب مطبخ ثقافي وشرفة؛ يُرجى التحقق من البرنامج والحجز مسبقًا.', 'assets/images/places/amman-bait-shocair-ai.webp', 101),
('listing-arabesque', 'Arabesque', 'ورش أرابيسك للخزف', 'Amman', 'adventure', 'public_directory_lead', 'Arabesque in Amman offers guided ceramic workshops, including shaping clay, painting ceramics and decorating finished pottery. The directory lists a two-hour, family-friendly experience; verify current availability and booking requirements with the operator.', 'تقدّم أرابيسك في عمّان ورشًا إرشادية للخزف تشمل تشكيل الطين ورسم الخزف وتزيين القطع الجاهزة. يدرج الدليل تجربة مدتها ساعتان ومناسبة للعائلات؛ يُرجى التحقق من التوفر الحالي ومتطلبات الحجز مع الجهة المنظمة.', 'assets/images/places/amman-arabesque-ai.webp', 102),
('listing-safi-crafts', 'Safi Crafts', 'حرف الصافي', 'Karak', 'adventure', 'public_directory_lead', 'Safi Crafts is a hands-on textile activity in Ghor as-Safi where local women introduce tie-dye and natural dyes made from plant materials and Dead Sea sand.', 'سافي كرافتس نشاط عملي للنسيج في غور الصافي، تعرّف فيه نساء محليات الزوار إلى الصباغة بالعقد والأصباغ الطبيعية المستخرجة من النباتات ورمال البحر الميت.', 'assets/images/places/listing-safi-crafts-ai.webp', 103),
('listing-peace-land-workshop', 'Peace Land Workshop', 'ورشة أرض السلام للحرف', 'Madaba', 'adventure', 'public_directory_lead', 'Peace Land Workshop in Madaba introduces visitors to local craft traditions, including mosaic-making and arabesque. It also has a showroom of traditional crafts and products.', 'تعرّف ورشة بيس لاند في مادبا الزوار إلى الحرف المحلية، ومنها صنع الفسيفساء والأرابيسك. وتضم كذلك معرضاً للحرف والمنتجات التقليدية.', 'assets/images/places/listing-peace-land-workshop-ai.webp', 104),
('listing-haret-jdoudna', 'Haret Jdoudna', 'حارة جدودنا', 'Madaba', 'food', 'public_directory_lead', 'Haret Jdoudna is a Madaba heritage-house and dining experience in a house described as dating to the 19th century. The listing mentions mosaics, handicrafts, saj baking, Jordanian dishes and storytelling about local history and legends.', 'حارة جدودنا تجربة منزل تراثي وطعام في مادبا، في بيت يذكر الدليل أنه يعود إلى القرن التاسع عشر. وتشمل التجربة الفسيفساء والحرف وخبز الصاج والأطباق الأردنية ورواية قصص عن تاريخ المكان وحكاياته.', 'assets/images/places/listing-haret-jdoudna-ai.webp', 105),
('listing-darb-mosaic-workshop', 'Darb Madaba Mosaic Workshop', 'ورشة درب مادبا للفسيفساء', 'Madaba', 'adventure', 'public_directory_lead', 'Darb Mosaic Workshop offers a hands-on introduction to mosaic making in Madaba. The listing describes an artist-led session where visitors can learn basic assembly and design techniques; confirm current booking availability with the host.', 'تقدم ورشة درب للفسيفساء في مادبا تجربة عملية للتعرّف إلى صناعة الفسيفساء. ويصف الدليل جلسة بإشراف فنان يتعلم فيها الزوار مبادئ تركيب القطع والتصميم؛ يُرجى التأكد من توفر الحجز حالياً مع المضيف.', 'assets/images/places/listing-darb-mosaic-workshop-ai.webp', 106),
('listing-ya-hala-restaurant', 'Ya Hala Restaurant', 'مطعم يا هلا', 'Jerash', 'food', 'public_directory_lead', 'Ya Hala is listed as an Arabic-cuisine restaurant in Qasabet Jerash. Accessible Jordan notes casual dining, takeaway, outdoor seating and a children’s play area; it lists no accessibility features. Check current facilities and operating details with the venue.', 'يُدرج مطعم يا هلا ضمن مطاعم المأكولات العربية في قصبة جرش. ويذكر دليل Accessible Jordan جلسات غير رسمية وخدمة السفري وجلسات خارجية ومساحة لعب للأطفال، ولا يذكر ميزات مهيأة لذوي الإعاقة. يُرجى التأكد من المرافق ومعلومات التشغيل الحالية مع المطعم.', 'assets/images/places/listing-ya-hala-restaurant-ai.webp', 107),
('listing-artemis-restaurant', 'Artemis Restaurant', 'مطعم أرتيمس', 'Jerash', 'food', 'public_directory_lead', 'Artemis is a restaurant in Qasabet Jerash. Accessible Jordan lists international cuisine, casual dining, takeaway, outdoor seating and a children’s play area; its page reports no accessibility features. Check current facilities and service with the venue before visiting.', 'مطعم أرتميس يقع في قصبة جرش. يذكر دليل Accessible Jordan أنه يقدم مأكولات عالمية ويوفر جلسات غير رسمية وخدمة السفري وجلسات خارجية ومنطقة للأطفال؛ كما لا يذكر الدليل ميزات مهيأة لذوي الإعاقة. يُرجى التأكد من المرافق والخدمات الحالية مع المطعم قبل الزيارة.', 'assets/images/places/listing-artemis-restaurant-ai.webp', 108),
('listing-baba-za-atar', 'Baba Za’atar', 'بابا زعتر', 'Aqaba', 'food', 'public_directory_lead', 'Baba Za’atar is an Aqaba restaurant listed in the Visit Aqaba dining guide. A current restaurant directory describes it as serving manakish and other bakery-style foods, alongside café drinks; its menu and hours can change, so check with the venue before visiting.', 'بابا زعتر مطعم في العقبة مُدرج في دليل الطعام لزيارة العقبة. ويصفه دليل مطاعم حالي بأنه يقدم المناقيش وأطعمة أخرى من المخبوزات إلى جانب مشروبات المقاهي؛ قد تتغير القائمة وساعات العمل، لذا تحقق من المطعم قبل الزيارة.', 'assets/images/places/listing-baba-za-atar-ai.webp', 109),
('listing-jasmine-sham-restaurant', 'Jasmine Sham Restaurant', 'مطعم ياسمين الشام', 'Zarqa', 'food', 'public_directory_lead', 'Jasmine Sham is a Syrian and Middle Eastern restaurant on Army Street in Zarqa. Local restaurant profiles list breakfast, lunch and dinner, plus dine-in, takeaway and delivery; use the venue’s published contact details to confirm the current menu and hours.', 'مطعم ياسمين الشام مطعم سوري وشرق أوسطي في شارع الجيش بالزرقاء. وتذكر أدلة المطاعم المحلية تقديم الفطور والغداء والعشاء، مع خيارات تناول الطعام في المكان والسفري والتوصيل؛ يُرجى استخدام بيانات التواصل المنشورة للمطعم للتأكد من القائمة وساعات العمل الحالية.', 'assets/images/places/zarqa-jasmine-sham-ai.webp', 110),
('listing-al-wadi-restaurant', 'Al Wadi Restaurant', 'مطعم الوادي في وادي موسى', 'Ma’an', 'food', 'public_directory_lead', 'Tripadvisor lists Al Wadi Restaurant in Petra–Wadi Musa; a local tourism listing describes it as serving Jordanian and Bedouin dishes, including vegetarian choices. The current menu, address, and hours should be confirmed directly before visiting.', 'يُدرج Tripadvisor مطعم الوادي في البتراء–وادي موسى؛ ويصفه دليل سياحي محلي بأنه يقدم أطباقاً أردنية وبدوية، منها خيارات نباتية. ينبغي التحقق مباشرة من القائمة والعنوان وساعات العمل الحالية قبل الزيارة.', 'assets/images/places/listing-al-wadi-restaurant-ai.webp', 111),
('listing-elan-restaurant', 'Elan Restaurant', 'مطعم إيلان', 'Ma’an', 'food', 'public_directory_lead', 'Elan Restaurant is listed in downtown Wadi Musa. Its current business-managed Tripadvisor listing describes a broad menu spanning pizza, barbecue, contemporary and Arabic dishes, with recent visitor activity. Verify current opening times and offerings directly.', 'يُدرج مطعم Elan في وسط وادي موسى. ويصف إدراجه الحالي المُدار من النشاط التجاري على Tripadvisor قائمة متنوعة تشمل البيتزا والمشاوي والأطباق العصرية والعربية، مع نشاط حديث للزوار. تحقق مباشرة من ساعات العمل والأطباق الحالية.', 'assets/images/places/listing-elan-restaurant-ai.webp', 112),
('listing-beit-al-barakah-restaurant', 'Beit Al-Barakah Restaurant', 'مطعم بيت البركة', 'Ma’an', 'food', 'public_directory_lead', 'Beit Al-Barakah is a business-claimed restaurant listing near Al Shaheed roundabout in Wadi Musa, beside Al Rashid Hotel Midtown. Tripadvisor categorizes it as Mediterranean and barbecue dining; confirm its current menu and hours with the restaurant.', 'مطعم Beit Al-Barakah مدرج بصفحة يطالب بها النشاط التجاري قرب دوار الشهيد في وادي موسى، بجوار فندق الراشد ميدتاون. يصنفه Tripadvisor ضمن مطاعم البحر المتوسط والمشاوي؛ تحقق من قائمته وساعات عمله الحالية مع المطعم.', 'assets/images/places/listing-beit-al-barakah-restaurant-ai.webp', 113),
('listing-petra-kitchen', 'Petra Kitchen', 'مطبخ البتراء', 'Ma’an', 'food', 'public_directory_lead', 'Petra Kitchen offers hands-on Jordanian cooking classes and shared dinners in Wadi Musa. Its official site says visitors cook with local chefs and learn dishes such as hummus, baba ghanoush, and maqluba; Royal Jordanian identifies the venue on Tourism Street at Petra Boutique Hotel. Reserve and check current class details directly.', 'تقدم Petra Kitchen دروساً عملية في الطهي الأردني وعشاءً مشتركاً في وادي موسى. ويذكر موقعها الرسمي أن الزوار يطبخون مع طهاة محليين ويتعلمون أطباقاً مثل الحمص وبابا غنوج والمقلوبة؛ ويحدد موقع الملكية الأردنية المكان في شارع السياحة بفندق Petra Boutique. احجز وتحقق من تفاصيل الدروس الحالية مباشرة.', 'assets/images/places/listing-petra-kitchen-ai.webp', 114),
('listing-my-mom-s-recipe-restaurant', 'My Mom’s Recipe Restaurant', 'مطعم وصفات أمي', 'Ma’an', 'food', 'public_directory_lead', 'My Mom’s Recipe Restaurant is listed on Tourism Street in Petra–Wadi Musa. A recent booking-directory page provides a restaurant listing and contact details, while a Jordan trademark notice records the business name and Wadi Musa address. Its current opening status and menu need direct confirmation.', 'يُدرج مطعم My Mom’s Recipe في شارع السياحة بالبتراء–وادي موسى. وتعرض صفحة حديثة للحجوزات إدراجاً للمطعم وبيانات اتصال، فيما يوثق إشعار علامة تجارية أردني الاسم التجاري وعنواناً في وادي موسى. يجب التأكد مباشرة من استمرار العمل والقائمة الحالية.', 'assets/images/places/listing-my-mom-s-recipe-restaurant-ai.webp', 115),
('listing-reem-beladi-restaurant', 'Reem Beladi Restaurant', 'مطعم ريم بلادي', 'Ma’an', 'food', 'public_directory_lead', 'Reem Beladi Restaurant is listed on Tourism Street in Petra–Wadi Musa. Its business-claimed Tripadvisor profile categorizes its food as Mediterranean, barbecue, Middle Eastern, and Arabic; confirm current service details directly with the restaurant.', 'يُدرج مطعم ريم بلادي في شارع السياحة بالبتراء–وادي موسى. ويصنف ملفه الذي يطالب به النشاط التجاري على Tripadvisor مطبخه ضمن البحر المتوسط والمشاوي والشرق أوسطي والعربي؛ تحقق مباشرة من تفاصيل الخدمة الحالية مع المطعم.', 'assets/images/places/listing-reem-beladi-restaurant-ai.webp', 116),
('osm-node-4788898321', 'Umm Qais Museum', 'متحف أم قيس', 'Irbid', 'museums', 'source_verified_osm_candidate', 'The Umm Qais Archaeological Museum is inside the ancient Gadara site, in a former House of the Rosan family built in 1860. Its rooms surround a broad courtyard, and the historic building itself helps visitors understand life in the Ottoman-era village. The Jordan Museums portal lists seasonal hours; check them before visiting.', 'يقع متحف أم قيس الأثري داخل موقع مدينة جدارا القديمة، في بيت سابق لعائلة الروسان بُني عام 1860. تحيط الغرف بساحة واسعة، ويشكّل المبنى التاريخي نفسه جزءاً من تجربة التعرف إلى القرية في العهد العثماني. تورد بوابة متاحف الأردن ساعات موسمية؛ يُرجى التحقق منها قبل الزيارة.', 'assets/images/places/irbid-umm-qais.webp', 117),
('osm-way-1449540816', 'Qasr Burquʿ', 'قصر برقع', 'Mafraq', 'heritage', 'source_verified_osm_candidate', 'Qasr Burqu is a remote desert archaeological complex in Mafraq Governorate. The Jordan Tourism Board describes its Roman construction around a freshwater source; research documents later Roman-to-early-Islamic use and water-management works. Visitors should verify access and travel arrangements before setting out.', 'قصر برقع مجمّع أثري صحراوي ناءٍ في محافظة المفرق. يذكر موقع هيئة تنشيط السياحة الأردنية أن الرومان بنوه للتحكم بمصدر للمياه العذبة؛ وتوثّق الأبحاث استخدامًا امتد من العصر الروماني إلى بدايات العصر الإسلامي ومنشآت لإدارة المياه. يُنصح بالتحقق من إمكانية الوصول وترتيبات الرحلة قبل التوجه إليه.', 'assets/images/places/mafraq-qasr-burqu-ai.webp', 118),
('amman-royal-automobile-museum', 'Royal Automobile Museum', 'متحف السيارات الملكي', 'Amman', 'heritage', 'museum and royal history', 'The Royal Automobile Museum in Amman displays more than 100 classic royal cars and motorcycles. Its collection offers a perspective on Jordan’s Hashemite history through vehicles associated with the Royal Family. Check the museum’s official website for current opening and ticket details.', 'يعرض متحف السيارات الملكي في عمّان أكثر من 100 سيارة ودراجة نارية كلاسيكية ملكية. وتقدم مجموعته نافذة على تاريخ الأردن الهاشمي من خلال مركبات ارتبطت بالعائلة المالكة. يُرجى مراجعة الموقع الرسمي للمتحف لمعرفة أوقات الزيارة وأسعار التذاكر الحالية.', 'assets/images/places/amman-royal-automobile-museum.webp', 119),
('amman-childrens-museum', 'Children’s Museum Jordan', 'متحف الأطفال الأردن', 'Amman', 'museums', 'famous', 'A hands-on learning museum with more than 185 interactive exhibits, indoor and outdoor spaces and year-round programs. Families can explore the art studio, library, Tinker Lab and Secret Garden.', 'متحف للتعلّم التفاعلي يضم أكثر من 185 معروضة ومساحات داخلية وخارجية وبرامج طوال العام. يمكن للعائلات استكشاف استوديو الفنون والمكتبة ومختبر الابتكار والحديقة السرية.', 'assets/images/places/amman-childrens-museum-ai.webp', 120),
('amman-qasr-al-abd', 'Qasr al-Abd', 'قصر العبد', 'Amman', 'heritage', 'source_verified_addition', 'Qasr al-Abd is a large Hellenistic-period monument about 500 metres south of Iraq al-Amir village, west of Amman. The Department of Antiquities dates it to the 2nd century BC and describes a rectangular limestone building measuring about 18 by 37.5 metres. Visitors can view its monumental stonework and architectural remains; current access arrangements should be confirmed before travel.', 'قصر العبد معلم أثري كبير من العصر الهلنستي، يقع على بعد نحو 500 متر جنوب قرية عراق الأمير غرب عمّان. تؤرخه دائرة الآثار العامة إلى القرن الثاني قبل الميلاد، وتصفه بأنه مبنى مستطيل من الحجر الكلسي يقارب قياسه 18 في 37.5 متراً. يمكن للزوار مشاهدة حجارة البناء الضخمة وبقاياه المعمارية؛ يُرجى التأكد من ترتيبات الدخول الحالية قبل الزيارة.', 'assets/images/places/amman-qasr-al-abd.webp', 121),
('amman-beit-sitti', 'Beit Sitti — cook and dine', 'بيت ستي — اطبخ وتذوّق', 'Amman', 'food', 'source_added_candidate', 'Beit Sitti offers hands-on cooking sessions in Jabal Al Lweibdeh, where guests prepare a Levantine menu and share the meal. The operator lists morning breakfast sessions and afternoon cooking classes; check its booking page for current schedules and prices.', 'تقدّم بيت ستي في جبل اللويبدة جلسات طهي عملية يُحضّر خلالها الضيوف قائمة شامية ثم يتشاركون الوجبة. يدرج الموقع جلسات إفطار صباحية ودروس طهي بعد الظهر؛ يُرجى مراجعة صفحة الحجز لمعرفة المواعيد والأسعار الحالية.', 'assets/images/places/amman-beit-sitti-ai.webp', 122),
('amman-hashem', 'Hashem Restaurant', 'مطعم هاشم', 'Amman', 'food', 'source_added_candidate', 'Hashem is a downtown Amman restaurant known for falafel and other simple local dishes. Royal Jordanian describes it as a long-running falafel spot dating to 1952; confirm the branch before routing.', 'مطعم هاشم في وسط عمّان معروف بالفلافل وأطباق محلية بسيطة. وتصفه الملكية الأردنية بأنه مطعم فلافل عريق يعود إلى عام 1952؛ يُرجى التأكد من الفرع قبل التوجه إليه.', 'assets/images/places/amman-hashem-falafel-ai.webp', 123),
('amman-falafel-al-quds', 'Falafel Al-Quds', 'فلافل القدس', 'Amman', 'food', 'source_added_candidate', 'Royal Jordanian’s Amman food guide identifies Falafel Al-Quds on Rainbow Street and describes its falafel as a signature draw. It is a street-food stop for visitors exploring Jabal Amman; the guide does not provide current opening hours, so check before visiting.', 'يعرّف دليل الطعام للملكية الأردنية مطعم فلافل القدس في شارع الرينبو، ويصف الفلافل لديه بأنها من أبرز ما يجذب الزوار. وهو محطة للطعام الشعبي أثناء استكشاف جبل عمّان؛ لا يذكر الدليل ساعات العمل الحالية، لذا يُرجى التحقق قبل الزيارة.', 'assets/images/places/amman-falafel-al-quds-ai.webp', 124),
('amman-habiba-downtown', 'Habiba Downtown', 'حبيبة وسط البلد', 'Amman', 'food', 'source_added_candidate', 'Habiba Downtown is a central Amman sweets shop known for knafeh, a cheese-filled Levantine pastry topped with syrup. Royal Jordanian identifies its downtown listing at Marwan Madi Complex on Al-Azhar Street; this record refers to that branch.', 'حبيبة وسط البلد محل حلويات في عمّان معروف بالكنافة، وهي حلوى شامية محشوة بالجبن ومغطاة بالقطر. تحدد الملكية الأردنية فرع وسط البلد في مجمع مروان ماضي بشارع الأزهر؛ ويشير هذا السجل إلى ذلك الفرع تحديدًا.', 'assets/images/places/amman-habiba-knafeh-ai.webp', 125),
('amman-shawarma-reem', 'Shawarma Reem', 'شاورما ريم', 'Amman', 'food', 'source_added_candidate', 'Royal Jordanian lists Shawarma Reem in Jabal Amman and highlights its shawarma and spice-forward flavors. The listing includes a contact number, but not verified hours or current address details; confirm them with the restaurant before setting out.', 'تدرج الملكية الأردنية مطعم شاورما ريم في جبل عمّان، وتشير إلى الشاورما ونكهات التوابل فيه. يتضمن الدليل رقمًا للتواصل لكنه لا يوضح ساعات العمل أو تفاصيل العنوان الحالية؛ يُرجى التأكد من المطعم قبل التوجه إليه.', 'assets/images/places/amman-shawarma-reem-ai.webp', 126),
('salt-gherbal-restaurant', 'Al Gherbal Restaurant', 'مطعم الغربال', 'Balqa', 'food', 'source_added_candidate', 'Al Gherbal serves traditional Salti and Jordanian dishes inside a heritage building in As-Salt dating to 1827. Its décor presents the city through photographs, artifacts and furniture. The As-Salt destination site lists daily hours of noon to midnight; confirm before visiting.', 'يقدّم مطعم الغربال أطباقًا سلطية وأردنية تقليدية داخل مبنى تراثي في السلط يعود إلى عام 1827. ويعرض ديكوره المدينة من خلال الصور والمقتنيات والأثاث. يذكر موقع السلط السياحي ساعات يومية من الظهر حتى منتصف الليل؛ يُرجى التأكد قبل الزيارة.', 'assets/images/places/balqa-al-gherbal-ai.webp', 127),
('salt-jalad-hills-restaurant', 'Jalad Hills Restaurant', 'مطعم تلال جلعد', 'Balqa', 'food', 'source_added_candidate', 'The Jordan Restaurant Association lists Jalad Hills in As-Salt for local and Jordanian food, with indoor and outdoor dining, family facilities, parking and group suitability. Its profile lists hours of 08:00–00:00 and a contact number; verify current details before travelling.', 'تدرج جمعية المطاعم الأردنية مطعم تلال جلعد في السلط للمأكولات المحلية والأردنية، وتذكر جلسات داخلية وخارجية ومرافق للعائلات وموقفًا للسيارات وملاءمته للمجموعات. يذكر ملفه ساعات من 08:00 إلى 00:00 ورقمًا للتواصل؛ يُرجى التحقق من التفاصيل الحالية قبل الذهاب.', 'assets/images/places/balqa-jalad-hills-ai.webp', 128),
('amman-jordan-heritage-kitchen', 'Jordan Heritage Kitchen', 'مطبخ التراث الأردني', 'Amman', 'food', 'source_added_candidate', 'In Jabal Al-Weibdeh, Jordan Heritage Kitchen presents dishes from several Jordanian regions, including mansaf, maqluba and specialties associated with As-Salt, Irbid and Aqaba. The tourism profile describes dining in a historic house with a summer courtyard and notes that local families contribute to food preparation.', 'يقدّم مطبخ التراث الأردني في جبل اللويبدة أطباقًا من مناطق أردنية عدة، منها المنسف والمقلوبة وأطباق مرتبطة بالسلط وإربد والعقبة. ويصف الملف السياحي تناول الطعام في منزل تاريخي مع فناء صيفي، ويذكر مساهمة عائلات محلية في إعداد الأطباق.', 'assets/images/places/amman-jordan-heritage-kitchen-ai.webp', 129),
('mafraq-um-al-jimal-women-heritage', 'Um Al-Jimal Women Heritage', 'تراث نساء أم الجمال', 'Mafraq', 'adventure', 'source_added_candidate', 'The Umm al-Jimal Association for Heritage Preservation offers visitor activities led by local women, including hands-on weaving, spinning and basalt-stone craft workshops, alongside traditional food and opportunities to learn about local heritage preservation. The association was established in 2017. Confirm which activities are available and arrange a visit in advance.', 'تقدّم جمعية أم الجمال لصون التراث أنشطة للزوار بإشراف سيدات من المجتمع المحلي، ومنها ورش عملية في النسيج والغزل والحرف باستخدام حجر البازلت، إلى جانب الطعام التقليدي والتعرّف إلى جهود صون التراث المحلي. تأسست الجمعية عام 2017. يُرجى التأكد من الأنشطة المتاحة وترتيب الزيارة مسبقاً.', 'assets/images/places/mafraq-um-al-jimal-women-heritage-ai.webp', 130),
('jerash-beesan-beekeeping', 'Beesan Beekeeping', 'تجربة تربية النحل في جرش', 'Jerash', 'adventure', 'source_added_candidate', 'A family-run beekeeping visit in Jerash listed as a two-to-three-hour experience. Guests share breakfast, walk with the host to an apiary, put on protective bee suits and learn about honey production and the role of bees. The listing marks it easy and family-friendly for groups of up to 20; confirm the season and booking with the host.', 'زيارة لتجربة تربية النحل لدى عائلة في جرش، ومدتها المذكورة من ساعتين إلى ثلاث ساعات. يتناول الضيوف الإفطار، ثم يمشون مع المضيف إلى المنحل ويرتدون بدلات الوقاية ويتعرفون إلى إنتاج العسل ودور النحل. وتصنف الصفحة التجربة سهلة ومناسبة للعائلات لمجموعات تصل إلى 20 شخصاً؛ يُرجى تأكيد الموسم والحجز مع المضيف.', 'assets/images/places/jerash-beesan-beekeeping-ai.webp', 131),
('jerash-bait-khairat-souf', 'Bait Khairat Souf', 'بيت خيرات سوف', 'Jerash', 'food', 'source_added_candidate', 'Bait Khairat Souf is a women-led community organization and food venue in Souf, Jerash. The Jordan Tourism Board describes local breakfasts, traditional cooking lessons, seasonal fruit jams and a caffeine-free acorn coffee made by the group. Contact the venue to confirm current experiences and booking.', 'بيت خيرات سوف منظمة مجتمعية ومكان لتجربة الطعام في سوف بجرش، تقوده سيدات من المنطقة. وتذكر هيئة تنشيط السياحة الأردنية وجبات إفطار محلية ودروساً في الطبخ التقليدي ومربيات من الفاكهة الموسمية وقهوة بلوط خالية من الكافيين تعدّها المجموعة. يُرجى التواصل مع المكان لتأكيد التجارب والحجز حالياً.', 'assets/images/places/jerash-bait-khairat-souf-ai.webp', 132),
('aqaba-by-locals', 'Aqaba by Locals', 'العقبة بعيون أهلها', 'Aqaba', 'adventure', 'source_added_candidate', 'A locally curated printed map with suggested routes through Aqaba’s historic sites, markets and eateries. Check the provider’s current availability and booking details before relying on the map.', 'خريطة مطبوعة أعدّها سكان محليون وتقترح مسارات بين المواقع التاريخية والأسواق ومطاعم العقبة. تحقق من توفرها حالياً وتفاصيل الحجز لدى الجهة المقدمة قبل الاعتماد عليها.', 'assets/images/places/aqaba-by-locals-ai.webp', 133),
('madaba-beit-al-beiruti', 'Beit Al-Beiruti', 'بيت البيروتي', 'Madaba', 'adventure', 'source_added_candidate', 'A hosted cultural visit in an old Madaba house, with an introduction to the house’s history and local archaeological and religious sites. Bookable activities listed include traditional cooking, henna, weaving and mosaic.', 'زيارة ثقافية مستضافة في منزل قديم بمادبا، تتضمن تعريفاً بتاريخ المنزل والمواقع الأثرية والدينية المحلية. وتشمل الأنشطة القابلة للحجز الطبخ التقليدي والحناء والنسيج والفسيفساء.', 'assets/images/places/madaba-beit-al-beiruti-ai.webp', 134),
('madaba-mrah-salameh-culinary', 'Mrah Salameh Culinary Experience', 'تجربة مطعم مغارة مراح سلامة', 'Madaba', 'food', 'source_added_candidate', 'A culinary experience in Madaba’s Mrah Salameh cave restaurant, described by the listing as offering Eastern and Western cuisine. The cave’s geological age and history are not independently verified here; confirm current access and menu with the venue.', 'تجربة طعام في مطعم مغارة مراح سلامة في مادبا، ويذكر الدليل أنه يقدم أطباقاً شرقية وغربية. لم يتم التحقق مستقلاً هنا من العمر الجيولوجي للمغارة أو تاريخها؛ تحقق من إمكانية الزيارة والقائمة الحالية مع المكان.', 'assets/images/places/madaba-mrah-salameh-culinary-ai.webp', 135),
('jerash-festival-culture-arts', 'Jerash Festival for Culture and Arts', 'مهرجان جرش للثقافة والفنون', 'Jerash', 'adventure', 'source_added_candidate', 'The annual Jerash Festival for Culture and Arts brings music, folk performances, poetry, theatre, dance, crafts and art to venues in the ancient city. The Jordan Tourism Board says it usually falls in late July or early August, but dates and programming vary each year. Check the official festival site for the current edition.', 'يجمع مهرجان جرش السنوي للثقافة والفنون الموسيقى والعروض الفلكلورية والشعر والمسرح والرقص والحرف والفنون في مواقع داخل المدينة الأثرية. وتذكر هيئة تنشيط السياحة الأردنية أنه يُقام عادةً في أواخر تموز أو أوائل آب، لكن المواعيد والبرنامج يتغيران سنوياً. يُرجى مراجعة الموقع الرسمي للمهرجان لمعرفة النسخة الحالية.', 'assets/images/places/jerash-festival-culture-arts-ai.webp', 136),
('listing-nebo-s-pearl', 'Nebo’s Pearl', 'لؤلؤة نيبو', 'Madaba', 'adventure', 'public_directory_lead', 'Nebo’s Pearl is a Madaba craft workshop where visitors can try mosaic-making, pottery, glassblowing and arabesque art with guidance from artisans.', 'لؤلؤة نيبو ورشة حرفية في مادبا تتيح للزوار تجربة صنع الفسيفساء والفخار والنفخ في الزجاج وفن الأرابيسك بإرشاد حرفيين.', 'assets/images/places/listing-nebo-s-pearl-ai.webp', 137),
('listing-jabal-amman-photo-gallery', 'Jabal Amman Photo Gallery', 'معرض صور جبل عمّان', 'Amman', 'adventure', 'public_directory_lead', 'The Jabal Amman Photo Gallery on Rainbow Street presents photographs of Jordanian landmarks and people, with context about the area''s cultural history. The tourism listing describes it as a one-hour visit hosted by the Jabal Amman Resident Association; check current access arrangements before going.', 'يعرض معرض صور جبل عمّان في شارع الرينبو صورًا لمعالم أردنية وشخصيات من المجتمع، مع معلومات عن التاريخ الثقافي للمنطقة. ويصفه الدليل السياحي بأنه زيارة مدتها ساعة تستضيفها جمعية سكان جبل عمّان؛ يُرجى التحقق من ترتيبات الدخول الحالية قبل الذهاب.', 'assets/images/places/amman-jabal-amman-gallery-ai.webp', 138),
('listing-gilgamesh', 'Gilgamesh', 'ورشة جلجامش الإبداعية', 'Amman', 'adventure', 'public_directory_lead', 'Gilgamesh is a creative workshop in Al-Weibdeh offering sessions inspired by Japanese pottery and glass arts, including Raku, Kintsugi repair and stained-glass coloring. The directory lists a 1–2 hour experience; verify the current program and booking details in advance.', 'جيلجامش ورشة إبداعية في اللويبدة تقدّم أنشطة مستوحاة من فنون الفخار والزجاج اليابانية، ومنها راكو وإصلاح الفخار بطريقة كينتسوغي وتلوين الزجاج المعشّق. يدرج الدليل تجربة مدتها ساعة إلى ساعتين؛ يُرجى التحقق مسبقًا من البرنامج والحجز الحاليين.', 'assets/images/places/amman-gilgamesh-ai.webp', 139),
('listing-tree-of-life-workshop', 'Tree of Life Workshop', 'ورشة شجرة الحياة للفسيفساء', 'Madaba', 'adventure', 'public_directory_lead', 'At this Madaba workshop, visitors can learn about mosaic art and take part in mosaic-making; the listing also mentions pottery, silver crafts and embroidery.', 'تعرّف هذه الورشة في مادبا الزوار إلى فن الفسيفساء وتتيح لهم المشاركة في صنعه؛ ويذكر الدليل أيضاً الفخار والحرف الفضية والتطريز.', 'assets/images/places/listing-tree-of-life-workshop-ai.webp', 140),
('listing-madaba-art-gallery', 'Madaba Art Gallery', 'معرض مادبا للفنون', 'Madaba', 'adventure', 'public_directory_lead', 'Madaba Art Gallery displays paintings inspired by Madaba and nearby villages, and the listing describes painting courses and works by local artists.', 'يعرض معرض مادبا للفنون لوحات مستوحاة من مادبا والقرى المجاورة، ويذكر الدليل دورات للرسم وأعمالاً لفنانين محليين.', 'assets/images/places/listing-madaba-art-gallery-ai.webp', 141),
('listing-jordan-jewel-art-mosaic', 'Jordan Jewel Art & Mosaic', 'جوردن جويل للفن والفسيفساء', 'Madaba', 'adventure', 'public_directory_lead', 'Jordan Jewel Art & Mosaic in Madaba offers mosaic-making and hands-on craft activities including pottery and glassblowing, alongside an arabesque workshop and showroom.', 'يقدم جوردن جويل آرت أند موزاييك في مادبا صنع الفسيفساء وأنشطة حرفية عملية مثل الفخار والنفخ في الزجاج، إلى جانب ورشة أرابيسك ومعرض.', 'assets/images/places/listing-jordan-jewel-art-mosaic-ai.webp', 142),
('listing-stone-and-chisel', 'Stone and Chisel', 'ورشة الحجر والإزميل في أم قيس', 'Irbid', 'adventure', 'public_directory_lead', 'At Umm Qais, artisan Sultan Al Rusan leads a practical stone-carving session connected with the site’s craft traditions. Visitors select a piece of stone and learn shaping, carving and finishing techniques. Confirm workshop availability and visitor access arrangements before booking.', 'في أم قيس، يقدّم الحرفي سلطان الروسان جلسة عملية في نحت الحجر مرتبطة بالحرف التقليدية في الموقع. يختار الزوار قطعة حجر ويتعلّمون تشكيلها ونحتها وتشطيبها. يُرجى التأكد من توفر الورشة وترتيبات دخول الزوار قبل الحجز.', 'assets/images/places/listing-stone-and-chisel-ai.webp', 143),
('listing-journey-through-1916', 'Journey Through 1916', 'رحلة عبر عام 1916', 'Aqaba', 'adventure', 'public_directory_lead', 'Journey Through 1916 is a staged tourist experience in Wadi Rum that uses a heritage-style train and a dramatic reenactment inspired by the 1916 Arab Revolt. The battle scene is theatrical, not a documentary reconstruction.', 'رحلة عبر 1916 تجربة سياحية تمثيلية في وادي رم تستخدم قطاراً تراثياً ومشهداً درامياً مستوحى من الثورة العربية عام 1916. مشهد المعركة تمثيل مسرحي وليس إعادة تصوير وثائقية.', 'assets/images/places/listing-journey-through-1916-ai.webp', 144),
('listing-aqaba-team-hunter', 'Aqaba Team Hunter', 'تجربة فريق هانتر العقبة', 'Aqaba', 'adventure', 'public_directory_lead', 'Aqaba Team Hunter offers a guided mountain outing to a high point near Aqaba, with the listing describing sunrise or sunset trips, views toward Aqaba, a campfire meal, and simsimiyya music. Terrain, schedule, and safety requirements should be confirmed with the operator.', 'يقدم فريق صيادي العقبة رحلة جبلية بإرشاد إلى قمة مرتفعة قرب العقبة. ويذكر الدليل رحلات عند الشروق أو الغروب وإطلالات باتجاه العقبة ووجبة حول نار وموسيقى السمسمية. ينبغي تأكيد المسار والموعد ومتطلبات السلامة مع المشغّل.', 'assets/images/places/listing-aqaba-team-hunter-ai.webp', 145),
('listing-rise-adventure-park', 'Rise Adventure Park', 'رايز لمغامرات العقبة', 'Aqaba', 'adventure', 'public_directory_lead', 'Rise Adventure Park is located in Ayla Oasis, Aqaba. The listing describes outdoor activities including zip lines, ropes courses, mini-golf, climbing walls, and a children''s area; check current facilities, age requirements, and availability before visiting.', 'تقع حديقة رايز للمغامرات في واحة أيلة بالعقبة. ويذكر الدليل أنشطة خارجية تشمل الحبال الانزلاقية ومسارات الحبال والغولف المصغر وجدران التسلق ومنطقة للأطفال؛ تحقق من المرافق ومتطلبات الأعمار والتوفر قبل الزيارة.', 'assets/images/places/listing-rise-adventure-park-ai.webp', 146),
('listing-climbing-rum-with-salameh', 'Climbing Rum with Salameh', 'تسلّق وادي رم مع سلامة', 'Aqaba', 'adventure', 'public_directory_lead', 'Climbing Rum with Salameh is a guided rock-climbing outing in Wadi Rum. The listing describes a jeep ride to a climbing area, route options, equipment checks and a safety briefing before the climb; visitors should confirm route suitability and conditions with the guide.', 'تسلّق رم مع سلامة رحلة تسلق صخري بإرشاد في وادي رم. ويصف الدليل انتقالاً بسيارة جيب إلى موقع التسلق وخيارات للمسارات وفحص المعدات وإحاطة للسلامة قبل البدء؛ ينبغي للزوار تأكيد ملاءمة المسار والظروف مع المرشد.', 'assets/images/places/listing-climbing-rum-with-salameh-ai.webp', 147),
('listing-archaeological-tour-irbid', 'Archaeological Tour Irbid', 'جولة المواقع الأثرية في إربد', 'Irbid', 'adventure', 'public_directory_lead', 'This guided archaeological tour takes place at Pella (Tabaqat Fahl) in Irbid Governorate. The listing describes an approximately one-hour walk led by local women guides among remains from several periods, including Roman temples, Byzantine churches and Umayyad structures. Confirm access, the current tour route and booking in advance.', 'تُقام هذه الجولة الأثرية بإرشاد محلي في بيلا (طبقة فحل) بمحافظة إربد. وتصف الصفحة جولة تقارب ساعة تقودها مرشدات محليات بين آثار تعود إلى فترات متعددة، منها معابد رومانية وكنائس بيزنطية ومنشآت أموية. يُرجى التأكد مسبقاً من الدخول ومسار الجولة والحجز.', 'assets/images/places/listing-archaeological-tour-irbid-ai.webp', 148),
('listing-nature-lovers-camp', 'Nature Lovers Camp', 'مخيّم محبي الطبيعة في جرش', 'Jerash', 'adventure', 'public_directory_lead', 'Nature Lovers Camp describes a 4-kilometre round-trip hike on the Wadi Al-Sham Trail in the Sakib area of Jerash, with views and interpretation of local trees and plants. The experience can include time at a forest camp and a barbecue. Check trail conditions and camp arrangements with the host before visiting.', 'يصف مخيم محبي الطبيعة مسار وادي الشام في منطقة ساكب بمحافظة جرش، بطول أربعة كيلومترات ذهاباً وإياباً، مع إطلالات وتعرّف إلى الأشجار والنباتات المحلية. ويمكن أن تتضمن التجربة استراحة في مخيم بين الأشجار ووجبة شواء. يُرجى التأكد من حالة المسار وترتيبات المخيم مع المنظّم قبل الزيارة.', 'assets/images/places/listing-nature-lovers-camp-ai.webp', 149),
('listing-ziplining-ajloun-s-forest', 'Ziplining Ajloun’s Forest', 'الانزلاق بالحبل في غابات عجلون', 'Ajloun', 'adventure', 'public_directory_lead', 'A supervised zipline activity in Ajloun’s forest, listed at about 15 minutes per ride. The operator provides safety equipment and a briefing; one rider goes at a time. The national tourism listing rates it moderate and family-friendly, but visitors should confirm current operating conditions, age/weight limits and booking details with the operator.', 'نشاط انزلاق بالحبل بإشراف في غابات عجلون، وتذكر صفحة التجربة أن مدة الجولة نحو 15 دقيقة. يوفر المشغّل معدات السلامة وإرشاداتها، ويشارك شخص واحد في كل مرة. تصنفه صفحة السياحة الوطنية متوسط الصعوبة ومناسباً للعائلات؛ ينبغي تأكيد التشغيل الحالي والقيود العمرية أو الوزنية وتفاصيل الحجز مع المشغّل.', 'assets/images/places/ajloun-ziplining-forest-ai.webp', 150),
('listing-cycling-amman', 'Cycling Amman', 'ركوب الدراجات في عمّان', 'Amman', 'adventure', 'public_directory_lead', 'Cycling Amman is a guided city-bike tour led by local operator Hassan Morad. Its tourism profile describes a roughly 90-minute ride through city streets and cultural stops, with helmets and basic refreshments; confirm route, date and suitability with the operator.', 'سايكلينغ عمّان جولة دراجات داخل المدينة بإرشاد المنظم المحلي حسن مراد. يصف الملف جولة تقارب 90 دقيقة عبر شوارع المدينة ومحطات ثقافية، مع توفير خوذات وبعض المرطبات؛ يُرجى تأكيد المسار والموعد ومدى ملاءمة الجولة.', 'assets/images/places/amman-cycling-ai.webp', 151),
('listing-rum-stables', 'Rum Stables', 'إسطبلات وادي رم', 'Aqaba', 'adventure', 'public_directory_lead', 'Rum Stables offers guided horseback excursions in Wadi Rum. The listing says trips cross desert terrain with local guides and welcomes riders of different skill levels; ask the operator about route suitability, riding requirements, and current availability.', 'تقدم إسطبلات رم رحلات ركوب خيل بإرشاد في وادي رم. ويذكر الدليل أن الرحلات تعبر تضاريس صحراوية مع مرشدين محليين وتستقبل مستويات مختلفة من الخبرة؛ اسأل المشغّل عن ملاءمة المسار ومتطلبات الركوب والتوفر.', 'assets/images/places/listing-rum-stables-ai.webp', 152),
('listing-frog-man-diving', 'Frog Man Diving', 'تجربة الغوص في العقبة — فروغ مان', 'Aqaba', 'adventure', 'public_directory_lead', 'Frog Man Diving is a hosted diving experience in Aqaba led by an instructor. The listing describes recreational and certification diving options, with guidance on Red Sea marine life and responsible diving; confirm certification, health, and conditions with the operator.', 'فرَوغ مان دايفنغ تجربة غوص مستضافة في العقبة بإشراف مدرب. ويذكر الدليل خيارات للغوص الترفيهي ودورات الشهادات، مع تعريف بالحياة البحرية في البحر الأحمر وممارسات الغوص المسؤول؛ تحقق من الشهادات والحالة الصحية والظروف مع المشغّل.', 'assets/images/places/listing-frog-man-diving-ai.webp', 153),
('listing-balloons-over-rum', 'Balloons over Rum', 'رحلة المناطيد فوق وادي رم', 'Aqaba', 'adventure', 'public_directory_lead', 'Balloons over Rum is a hot-air balloon activity above Wadi Rum. The listing describes a launch briefing and balloon flight over the desert landscape; flights depend on weather and operator availability, so verify conditions and booking details before travel.', 'بالونات فوق رم نشاط لمنطاد الهواء الساخن فوق وادي رم. ويصف الدليل إحاطة قبل الإقلاع ورحلة جوية فوق المشهد الصحراوي؛ تعتمد الرحلات على الطقس وتوفر المشغّل، لذا تحقق من الظروف وتفاصيل الحجز قبل السفر.', 'assets/images/places/listing-balloons-over-rum-ai.webp', 154),
('listing-off-roading-aqaba', 'Off-Roading Aqaba', 'القيادة الوعرة في العقبة', 'Aqaba', 'adventure', 'public_directory_lead', 'Travel Jordanian lists an off-road trip near Aqaba hosted by Eslam Saleh of Rock Adventure Village. The page describes a roughly two-hour route through rocky valleys and dunes toward Mount Um Aldami, with a stop at a Bedouin campsite. It is distinct from the separate Rahmeh/Al-Nkheleh buggy experience; confirm route and booking availability with the operator.', 'يُدرج Travel Jordanian رحلة قيادة خارج الطرق قرب العقبة تستضيفها إسلام صالح من Rock Adventure Village. وتصف الصفحة مساراً يقارب ساعتين عبر أودية صخرية وكثبان باتجاه جبل أم الدامي، مع توقف في مخيم بدوي. وهي مختلفة عن تجربة عربات رحمة/النخيلة المنفصلة؛ تحقق من المسار والتوافر مع المشغّل.', 'assets/images/places/listing-off-roading-aqaba-ai.webp', 155),
('listing-rum-sky', 'Rum Sky', 'سماء رم', 'Aqaba', 'adventure', 'public_directory_lead', 'Rum Sky is a hosted stargazing activity in Wadi Rum. The listing describes an introductory presentation followed by telescope viewing and a short explanation of stargazing and navigation; check conditions and current session times with the operator.', 'رم سكاي نشاط رصد نجوم مستضاف في وادي رم. ويصف الدليل عرضاً تمهيدياً يتبعه رصد بالتلسكوب وشرح موجز لمشاهدة النجوم والاستدلال بها؛ تحقق من الظروف ومواعيد الجلسات الحالية مع المشغّل.', 'assets/images/places/listing-rum-sky-ai.webp', 156),
('listing-bayt-al-karam', 'Bayt Al-Karam', 'بيت الكرم', 'Amman', 'adventure', 'public_directory_lead', 'Bayt Al-Karam in Amman is a hosted cultural and food experience where guests share homemade Jordanian dishes and may join a culture evening with traditional music and Arabic calligraphy. The profile lists a 1–2 hour visit; contact the host to confirm activities and arrangements.', 'بيت الكرم في عمّان تجربة ثقافية وغذائية باستضافة محلية، يتشارك فيها الضيوف أطباقًا أردنية منزلية وقد يشاركون في أمسية تضم موسيقى تقليدية وخطًا عربيًا. يذكر الملف زيارة من ساعة إلى ساعتين؛ يُرجى التواصل مع المضيف لتأكيد الأنشطة والترتيبات.', 'assets/images/places/amman-bayt-al-karam-ai.webp', 157),
('listing-qasr-alsultan-restaurant', 'Qasr Alsultan Restaurant', 'مطعم قصر السلطان', 'Jerash', 'food', 'public_directory_lead', 'Qasr Alsultan is listed as a restaurant in Jerash’s tourism directory. A local restaurant listing describes Middle Eastern dishes, indoor and outdoor seating and a children’s play area. Confirm current menu, facilities and opening hours with the restaurant.', 'يُدرج دليل السياحة في جرش مطعم قصر السلطان كوجهة للطعام. ويصفه دليل مطاعم محلي بأنه يقدّم أطباقاً من الشرق الأوسط مع جلسات داخلية وخارجية ومساحة للأطفال. يُرجى التأكد من القائمة والمرافق وساعات العمل الحالية مع المطعم.', 'assets/images/places/listing-qasr-alsultan-restaurant-ai.webp', 158),
('listing-nowwara', 'Nowwara', 'مطعم نوّارة', 'Jerash', 'food', 'public_directory_lead', 'Nowwara is an Arabic-cuisine restaurant listed in Al Mastabeh, Jerash. Accessible Jordan describes casual dining, takeaway, outdoor seating and a children’s play area; a current Tripadvisor listing also identifies the venue in Jerash. Confirm current menu, hours and facilities before visiting.', 'مطعم نوارة للمأكولات العربية مُدرج في منطقة المصطبة بجرش. ويذكر دليل Accessible Jordan جلسات غير رسمية وخدمة السفري وجلسات خارجية ومنطقة للأطفال؛ كما يؤكد إدراج حديث على Tripadvisor وجود المطعم في جرش. يُرجى التأكد من القائمة وساعات العمل والمرافق الحالية قبل الزيارة.', 'assets/images/places/listing-nowwara-ai.webp', 159),
('listing-al-tanoor-restaurant', 'Al Tanoor Restaurant', 'مطعم التنور', 'Tafilah', 'food', 'public_directory_lead', 'A current Tripadvisor listing identifies Al Tanoor Restaurant on King Way in Tafilah and categorizes it as Lebanese and fast food, among other cuisines. The listing includes an unclaimed-profile notice, so confirm menu and operation directly before visiting.', 'يعرّف إدراج حديث على Tripadvisor مطعم التنور في طريق الملك بالطفيلة، ويصنفه ضمن المأكولات اللبنانية والوجبات السريعة وغيرها. ويشير الإدراج إلى أن الملف غير مُطالب به من المالك؛ لذا تحقق مباشرة من القائمة واستمرار العمل قبل الزيارة.', 'assets/images/places/listing-al-tanoor-restaurant-ai.webp', 160),
('listing-arafa-restaurant', 'Arafa Restaurant', 'مطعم عرفة', 'Irbid', 'food', 'public_directory_lead', 'Arafa Restaurant is a family-run breakfast venue in Aydoun, Irbid. Its menu includes Middle Eastern breakfast dishes such as hummus, falafel, foul and pastries, alongside international breakfast options. The restaurant’s website traces its family food business to recipes from 1976 and says the venue opened in 2018. Check current service details with the restaurant before visiting.', 'مطعم عرفة وجهة عائلية للإفطار في أيدون بمحافظة إربد. تشمل قائمته أطباق إفطار من مطبخ الشرق الأوسط مثل الحمص والفلافل والفول والمعجنات، إلى جانب خيارات إفطار عالمية. ويذكر موقع المطعم أن خبرة العائلة تعود إلى وصفات عام 1976 وأن المطعم افتُتح عام 2018. يُرجى التأكد من تفاصيل الخدمة الحالية قبل الزيارة.', 'assets/images/places/listing-arafa-restaurant-ai.webp', 161),
('listing-grand-omaya-restaurant', 'Grand Omaya Restaurant', 'مطعم جراند أمية', 'Irbid', 'food', 'public_directory_lead', 'Grand Omaya’s own website lists its Irbid branch and describes the chain as serving Arabic and international cuisine. It also publishes a reservation contact and general hours. Check the Irbid branch directly for current service and menu details before visiting.', 'يذكر موقع مطاعم أمية الكبرى فرع إربد ويصف السلسلة بأنها تقدّم المأكولات العربية والعالمية. كما ينشر رقم الحجز وساعات عامة. يُرجى التواصل مباشرة مع فرع إربد للتأكد من الخدمات والقائمة الحالية قبل الزيارة.', 'assets/images/places/listing-grand-omaya-restaurant-ai.webp', 162),
('listing-yamama-umm-qais', 'Yamama Umm Qais', 'مطعم يمامة أم قيس', 'Irbid', 'food', 'public_directory_lead', 'Yamama Umm Qais is a restaurant at the gates of Umm Qais. Its official website promotes dining in Umm Qais and provides booking/contact details; a current Tripadvisor listing describes Arabic, Mediterranean and healthy cuisine and lists outdoor seating. Check the venue’s current menu and hours before visiting.', 'مطعم يمامة أم قيس يقع عند بوابات أم قيس. يروّج موقعه الرسمي لتجربة الطعام في أم قيس ويوفر معلومات للحجز والتواصل؛ ويصفه إدراج حديث على Tripadvisor بأنه يقدم المأكولات العربية والمتوسطية والصحية ويذكر وجود جلسات خارجية. يُرجى مراجعة القائمة وساعات العمل الحالية قبل الزيارة.', 'assets/images/places/listing-yamama-umm-qais-ai.webp', 163),
('listing-loof-restaurant', 'Loof Restaurant', 'مطعم لوف', 'Irbid', 'food', 'public_directory_lead', 'Loof Restaurant is inside Yarmouk Lodge at the Yarmouk Forest Reserve Visitor Center near Umm Qais. The lodge’s official site describes its food as inspired by Hourani heritage, with seasonal local ingredients and a panoramic terrace. It welcomes day visitors for lunch by prior reservation; check the official site for current service and booking details.', 'يقع مطعم لوف داخل نزل اليرموك في مركز زوار محمية غابات اليرموك قرب أم قيس. ويصف موقع النزل الرسمي مطبخه بأنه مستوحى من تراث حوران ويعتمد مكونات محلية موسمية، مع تراس ذي إطلالة واسعة. يستقبل المطعم زوار اليوم للغداء بالحجز المسبق؛ يُرجى مراجعة الموقع الرسمي للتأكد من تفاصيل الخدمة والحجز الحالية.', 'assets/images/places/listing-loof-restaurant-ai.webp', 164),
('listing-jaw-zaman-restaurant-and-caffe', 'Jaw Zaman Restaurant and Caffe', 'مطعم ومقهى جوّ زمان', 'Madaba', 'food', 'public_directory_lead', 'Jaw Zaman is a restaurant and cafe in Madaba’s Tourism Street, serving local dishes in a historic building. A Jordan Ministry of Tourism and Antiquities visitor brochure describes the building as the street’s oldest, dating to the early 20th century; it hosted the municipal council in 1912 before being renovated as a restaurant and cafe in the early 21st century.', 'جَوّ زمان مطعم ومقهى في شارع السياحة بمادبا يقدم أطباقاً محلية داخل مبنى تاريخي. ويذكر كتيب للزوار صادر عن وزارة السياحة والآثار الأردنية أن المبنى أقدم مباني الشارع ويعود إلى أوائل القرن العشرين؛ وقد استضاف المجلس البلدي عام 1912 قبل ترميمه وتحويله إلى مطعم ومقهى في أوائل القرن الحادي والعشرين.', 'assets/images/places/madaba-jaw-zaman-ai.webp', 165),
('listing-the-cave-bar', 'The Cave Bar', 'بار الكهف في البتراء', 'Ma’an', 'food', 'public_directory_lead', 'Petra Guest House Hotel describes The Cave Bar as a bar set in a rock-cut Nabataean tomb beside the hotel, with carved stonework and a courtyard. The hotel currently lists daily service from 2 p.m. to midnight; verify current access and hours with the hotel before visiting.', 'يصف فندق Petra Guest House فندقَ The Cave Bar بأنه حانة داخل مقبرة نبطية منحوتة في الصخر بجوار الفندق، وتحيط بها نقوش حجرية وساحة. ويذكر الفندق حالياً ساعات يومية من الثانية بعد الظهر حتى منتصف الليل؛ تحقق من الدخول والدوام الحاليين مع الفندق قبل الزيارة.', 'assets/images/places/listing-the-cave-bar-ai.webp', 166),
('listing-beit-khairat-ajloun', 'Beit Khairat Ajloun', 'بيت خيرات عجلون', 'Ajloun', 'food', 'public_directory_lead', 'Beit Khairat Ajloun is a restaurant in Ain Janna, Ajloun, reported by local news as a home-turned-restaurant serving locally made Jordanian dishes. The report describes a focus on regional food and home-prepared ingredients. Check the current address, menu and hours with the venue before travelling.', 'بيت خيرات عجلون مطعم في عين جنة، حوّل أصحابه منزلاً إلى مطعم يقدّم أطباقاً أردنية محلية، وفق تقرير صحفي محلي. ويصف التقرير تركيزاً على الطعام البلدي والمكونات المحضّرة منزلياً. يُرجى التأكد من العنوان والقائمة وساعات العمل الحالية مع المكان قبل التوجّه إليه.', 'assets/images/places/listing-beit-khairat-ajloun-ai.webp', 167),
('listing-panorama-ajloun-restaurant', 'Panorama Ajloun Restaurant', 'مطعم بانوراما عجلون', 'Ajloun', 'food', 'public_directory_lead', 'Panorama Ajloun is a restaurant and café in Ajloun. Recent venue posts describe breakfast, lunch and dinner, hot and cold drinks, family seating and views over the area; the listing provides a reservation phone number. Confirm current menu and hours directly with the venue.', 'بانوراما عجلون مطعم ومقهى في عجلون. وتذكر منشورات حديثة للمكان وجبات الإفطار والغداء والعشاء والمشروبات الساخنة والباردة والجلسات العائلية والإطلالة على المنطقة؛ كما يورد الإدراج رقم هاتف للحجز. يُرجى التأكد مباشرة من القائمة وساعات العمل الحالية.', 'assets/images/places/listing-panorama-ajloun-restaurant-ai.webp', 168),
('listing-castle-view-restaurant-and-cafe', 'Castle View Restaurant and Cafe', 'مطعم ومقهى إطلالة القلعة', 'Ajloun', 'food', 'public_directory_lead', 'Castle View is a restaurant and café on Al-Hussein Ben Ali Street in Ajloun. A current Tripadvisor listing describes Italian, Lebanese, seafood, Mediterranean, barbecue and Arabic cuisine, and its 2026 reviews mention the castle view. Check current menu, access and hours directly with the venue.', 'مطعم وكافيه إطلالة القلعة يقع في شارع الحسين بن علي بمدينة عجلون. ويذكر إدراج حديث على Tripadvisor مطابخ إيطالية ولبنانية وبحرية ومتوسطية ومشاوي وأطباقاً عربية، كما تشير مراجعات عام 2026 إلى إطلالة على القلعة. يُرجى التأكد مباشرة من القائمة وإمكانية الوصول وساعات العمل الحالية.', 'assets/images/places/listing-castle-view-restaurant-and-cafe-ai.webp', 169),
('aqaba-seven-pillars', 'Seven Pillars of Wisdom, Wadi Rum', 'أعمدة الحكمة السبعة في وادي رم', 'Aqaba', 'hiking', 'named natural landmark within Wadi Rum Protected Area', 'The Seven Pillars of Wisdom is a sandstone landmark in Wadi Rum that the Jordan Tourism Board lists among the area’s notable sites. Its name is associated with T. E. Lawrence’s memoir. Visitors can view the formation as part of a guided Wadi Rum excursion; routes and access depend on local operators and conditions.', 'أعمدة الحكمة السبعة معلم من الحجر الرملي في وادي رم تذكره هيئة تنشيط السياحة الأردنية ضمن المواقع البارزة في المنطقة. ويرتبط اسمه بمذكرات تي. إي. لورنس. يمكن مشاهدة التكوين ضمن جولة إرشادية في وادي رم؛ ويعتمد المسار وإمكانية الوصول على المشغّلين المحليين والظروف.', 'assets/images/places/aqaba-seven-pillars-ai.webp', 170),
('balqa-prophet-shuaib-shrine', 'Prophet Shu''ayb Shrine and Mosque', 'ضريح نبي الله سيدنا شعيب عليه السلام', 'Balqa', 'religious', 'heritage', 'A mosque and shrine in Wadi Shuaib, Balqa, associated by the site’s managing committee with Prophet Shu''ayb. The complex is listed with men’s and women’s prayer halls, a shrine, a library, restrooms and ablution facilities. The committee publishes visiting hours of 08:30–19:00; days of operation are not stated. The religious attribution is presented as the site''s tradition, not an independently verified archaeological identification. Confirm access before travelling.', 'مسجد ومقام في وادي شعيب بمحافظة البلقاء، تربطه الجهة المشرفة بالنبي شعيب عليه السلام. يضم الموقع، بحسب اللجنة، مصليات للرجال والنساء ومقامًا ومكتبة ودورات مياه ومرافق للوضوء. تنشر اللجنة ساعات زيارة من 08:30 إلى 19:00 من دون تحديد أيام التشغيل. تُعرض النسبة الدينية بوصفها تقليد الموقع، لا تعريفًا أثريًا مستقلاً تم التحقق منه. يُرجى التأكد من إمكانية الزيارة قبل التوجه إليه.', 'assets/images/places/balqa-prophet-shuaib-shrine-ai.webp', 171),
('jerash-al-mawa-wildlife-reserve', 'Al Ma''wa for Nature and Wildlife', 'مأوى للحياة البرية والطبيعة', 'Jerash', 'hiking', 'source_verified_addition', 'Al Ma’wa is a wildlife sanctuary near Souf, in the mountains north of Jerash Archaeological Park. Visit Jerash describes it as a permanent refuge for injured and rescued wildlife, with a visitor entrance, café, children’s play area and hiking trails. Guided walking visits are described for groups of 20; confirm access and booking arrangements with the reserve before visiting.', 'مأوى للحياة البرية والطبيعة يقع قرب سوف، في الجبال شمال موقع جرش الأثري. ويصفه دليل زيارة جرش بأنه ملاذ دائم للحيوانات البرية المصابة أو المنقذة، ويذكر مدخلاً للزوار ومقهى ومنطقة لعب للأطفال ومسارات مشي. يذكر الدليل جولات مشي بإرشاد للمجموعات المكوّنة من 20 شخصاً؛ يُرجى التأكد من إمكانية الزيارة والحجز مع المحمية قبل التوجه.', 'assets/images/places/jerash-al-mawa-wildlife-reserve-ai.webp', 172),
('jerash-al-safsafeh-dibeen-trail', 'Al-Safsafeh Dibeen Trail', 'مسار الصفصافة دبين', 'Jerash', 'adventure', 'source_verified_addition', 'This hiking route begins in the Al-Safsafa forests and branches from the Jordan Trail after passing through Sakib, continuing down toward Umm Jouza and Al-Safsafa. Visit Jerash describes a highland viewpoint at about 1,050 metres above sea level, with views across several governorates. Check route conditions and wayfinding before setting out; the source does not publish a current schedule or fee.', 'يبدأ هذا المسار في غابات الصفصافة ويتفرع عن درب الأردن بعد المرور بساكب، ثم يواصل باتجاه أم جوزة والصفصافة. ويذكر دليل زيارة جرش نقطة إطلالة جبلية على ارتفاع يقارب 1,050 متراً فوق سطح البحر، تكشف مشاهد عبر عدة محافظات. يُرجى التحقق من حالة المسار وإرشاداته قبل الانطلاق؛ فالمصدر لا ينشر جدولاً أو رسوماً حالية.', 'assets/images/places/jerash-al-safsafeh-dibeen-trail-ai.webp', 173),
('listing-dana-restaurant-and-rest-house', 'Dana Restaurant for Turkish Barbecue', 'مطعم ضانا للمشاوي التركية', 'Tafilah', 'food', 'verified_directory_listing', 'A current local business listing identifies Dana Restaurant for Turkish Barbecue in At-Tafilah, on the King’s Highway, and describes grilled food. A related Arabic-language social listing gives the Dana Restaurant name and the same phone number. Confirm the exact branch and current details directly; the generated image is illustrative, not a venue photo.', 'يعرّف إدراج تجاري محلي حديث مطعم ضانا للمشاوي التركية في مدينة الطفيلة على الطريق الملوكي، ويذكر تقديم المشاوي. كما يورد إدراج محلي باللغة العربية اسم مطعم ضانا ورقم الهاتف نفسه. يُرجى التأكد مباشرة من الفرع والتفاصيل الحالية؛ الصورة المولدة توضيحية وليست صورة للمطعم.', 'assets/images/places/listing-dana-restaurant-and-rest-house-ai.webp', 174)
on conflict (id) do nothing;
;

-- ===== seed/20261225210000_3_ar_destinations.sql =====
-- Three destinations added to the app with their AR reconstructions on 25 December 2026.
-- Copied from assets/data/tourathi_curated_destinations.json as the app shows them.
-- They are not marked verified. A destination that is already there is left alone.
insert into public.places (id, name_en, name_ar, governorate, category, discovery_context, description_en, description_ar, image_asset, sort_order) values
('zarqa-qasr-al-hallabat', 'Qasr al-Hallabat', 'قصر الحلابات', 'Zarqa', 'heritage', 'source_verified_addition', 'Qasr al-Hallabat began as a Roman frontier fort, became a palace and monastery in the 6th century and was then an Umayyad residence in the 8th century. The partly restored ruins, with walls of dark basalt and pale limestone, stand beside a small Umayyad mosque. Hammam as-Sarah, the bathhouse of the same estate, lies about 3.5 km to the east. Confirm current access before travelling.', 'بدأ قصر الحلابات حصنًا رومانيًا على الحدود، ثم صار قصرًا وديرًا في القرن السادس، ثم مقرًا أمويًا في القرن الثامن. تقف أطلاله المرممة جزئيًا، بجدرانها من البازلت الداكن والحجر الجيري الفاتح، بجانب مسجد أموي صغير. ويقع حمام السراح، وهو حمام المجمع نفسه، على بعد نحو 3.5 كم إلى الشرق. تأكد من ترتيبات الدخول قبل الزيارة.', 'assets/images/places/zarqa-qasr-al-hallabat.webp', 175),
('amman-qasr-al-mushatta', 'Qasr al-Mushatta', 'قصر المشتى', 'Amman', 'heritage', 'source_verified_addition', 'Qasr al-Mushatta is a large Umayyad palace south of Amman, usually linked to the caliph al-Walid II (743–744) and never finished. Its outer walls enclose a square of about 144 by 144 metres. Visitors can see the restored triple arch, the brick walls of the hall and throne room, and carved stones. Most of the famous carved front has been in Berlin since 1903. Confirm current access before travelling.', 'قصر المشتى قصر أموي كبير جنوب عمّان، يُنسب عادةً إلى الخليفة الوليد الثاني (743–744) ولم يكتمل بناؤه. يحيط سوره بمربع يقارب 144 في 144 مترًا. يمكن للزوار مشاهدة القوس الثلاثي المرمم وجدران الطوب في القاعة وقاعة العرش وحجارة منحوتة. أما معظم واجهته المنحوتة الشهيرة فموجود في برلين منذ عام 1903. تأكد من ترتيبات الدخول قبل الزيارة.', 'assets/images/places/amman-qasr-al-mushatta.webp', 176),
('irbid-abila', 'Abila (Quwaylibah)', 'أبيلا (قويلبة)', 'Irbid', 'heritage', 'source_verified_addition', 'Abila, today called Quwaylibah, lies north of Irbid and was one of the cities of the Decapolis. Excavators have found five Byzantine churches here, and a strong earthquake struck the town in 749. Rows of dark basalt columns still mark two of the churches. The ground is uneven. Confirm current access before travelling.', 'تقع أبيلا، المعروفة اليوم باسم قويلبة، شمال إربد، وكانت إحدى مدن الديكابولس. كشف المنقبون فيها عن خمس كنائس بيزنطية، وضربها زلزال قوي عام 749. وما زالت صفوف من أعمدة البازلت الداكنة تدل على كنيستين منها. الأرض غير مستوية. تأكد من ترتيبات الدخول قبل الزيارة.', 'assets/images/places/irbid-abila.webp', 177)
on conflict (id) do nothing;
;

commit;
