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