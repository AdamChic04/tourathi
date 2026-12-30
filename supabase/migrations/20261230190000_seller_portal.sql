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
