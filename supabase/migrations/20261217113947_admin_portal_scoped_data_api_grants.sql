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