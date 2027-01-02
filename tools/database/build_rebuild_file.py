"""Joins the database files, in the only order that works, into supabase/rebuild_new_project.sql.

    python tools/database/build_rebuild_file.py          write the file
    python tools/database/build_rebuild_file.py --check  only say whether it is up to date
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2] / 'supabase'
OUT = ROOT / 'rebuild_new_project.sql'
ORDER = [
    'migrations/20261111_create_tourathi_auth_profiles_and_roles.sql',
    'migrations/20261111_restrict_signup_trigger_execution.sql',
    'migrations/20261111_create_tourathi_places_catalog.sql',
    'seed/20261111_61_jordan_places.sql',
    'migrations/20261111_add_destination_editorial_summaries.sql',
    'migrations/20261111_create_sourced_visitor_facts.sql',
    'seed/20261111_researched_visit_facts.sql',
    'seed/20261111_umm_ar_rasas_navigation_caution.sql',
    'seed/20261111_unesco_property_reference_coordinates.sql',
    'migrations/20261119_create_travel_journal.sql',
    'migrations/20261128_create_place_feedback.sql',
    'missing_tables_setup.sql',
    'organizer_portal_setup.sql',
    'organizer_marketplace_setup.sql',
    'portal_roadmap_setup.sql',
    'portal_social_setup.sql',
    'migrations/20261217111234_taste_jordan_local_meals.sql',
    'migrations/20261217113152_tourathi_admin_control_center.sql',
    'migrations/20261217113947_admin_portal_scoped_data_api_grants.sql',
    'migrations/20261222160000_add_foreign_key_indexes.sql',
    'migrations/20261225120000_create_ar_experiences.sql',
    'migrations/20261225180000_journal_photo_privacy.sql',
    'migrations/20261228200000_social_home_cooks_and_accounts.sql',
    'migrations/20261230190000_seller_portal.sql',
    'migrations/20270102150000_seller_research.sql',
    'migrations/20270102230000_ratings_codes_notices.sql',
    'seed/20261225190000_74_more_destinations.sql',
    'seed/20261225210000_3_ar_destinations.sql',
]
HEAD = """-- TouRathi: the whole database for a NEW, empty Supabase project.
-- Made by tools/database/build_rebuild_file.py. Edit the separate files, not this one.
-- Do NOT run this on the live project. If Tourathi's tables already exist it stops
-- at once and changes nothing.
begin;
do $$ begin
  if to_regclass('public.profiles') is not null or to_regclass('public.places') is not null then
    raise exception 'This database already has Tourathi tables. Nothing was changed.';
  end if;
end $$;
"""


def build():
    present = {p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*.sql')} - {OUT.name}
    if present != set(ORDER):
        sys.exit(f'Add to or remove from ORDER: {sorted(present ^ set(ORDER))}')
    parts = [HEAD]
    for name in ORDER:
        text = (ROOT / name).read_text(encoding='utf-8-sig').strip()
        # One transaction around everything, so files must not end it early.
        text = re.sub(r'^(begin|commit);\s*$', '', text, flags=re.M).strip()
        parts.append(f'\n-- ===== {name} =====\n{text}\n;\n')
    return ''.join(parts) + '\ncommit;\n'


if __name__ == '__main__':
    text = build()
    if '--check' in sys.argv:
        ok = OUT.exists() and OUT.read_text(encoding='utf-8') == text
        print('up to date' if ok else 'OUT OF DATE: run build_rebuild_file.py')
        sys.exit(not ok)
    OUT.write_text(text, encoding='utf-8', newline='\n')
    print(f'{OUT} written, {len(text) // 1024} KB')
