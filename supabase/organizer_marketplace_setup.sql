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
