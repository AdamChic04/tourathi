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
