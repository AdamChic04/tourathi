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
