"""Builds the Tourathi database in a temporary PostgreSQL on this computer and checks its rules.

    python tools/database/local_test.py ["C:/Program Files/PostgreSQL/16/bin"]

It never contacts Supabase and does not touch any PostgreSQL that is already installed or
running: it makes its own server in a temporary folder and deletes it at the end. Supabase's
own parts (accounts, photo storage) are small stand-ins, so this checks the SQL, not Supabase.
"""
import pathlib
import shutil
import socket
import subprocess
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
SUPABASE = HERE.parents[1] / 'supabase'
BIN = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 and __name__ == "__main__" else "C:/Program Files/PostgreSQL/16/bin")
A, B, C, ADMIN, ORG = (f'{n}0000000-0000-4000-8000-000000000000' for n in (1, 2, 3, 4, 5))
failed = []


def main(tmp):
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        port = str(s.getsockname()[1])
    data = tmp / 'data'
    subprocess.run([BIN / 'initdb', '-D', data, '-U', 'postgres', '-A', 'trust', '-E', 'UTF8', '--locale=C'], check=True, capture_output=True)
    log = open(tmp / 'log.txt', 'w')
    # Use TCP only. Linux distributions may default their Unix socket directory
    # to /var/run/postgresql, which an unprivileged CI runner cannot write to.
    server = subprocess.Popen([BIN / 'postgres', '-D', data, '-p', port, '-h', '127.0.0.1',
                               '-c', 'unix_socket_directories='], stdout=log, stderr=log)
    try:
        for _ in range(60):
            if server.poll() is not None:
                log.flush()
                raise RuntimeError(f'PostgreSQL exited before becoming ready:\n{(tmp / "log.txt").read_text()}')
            if subprocess.run([BIN / 'pg_isready', '-h', '127.0.0.1', '-p', port], capture_output=True).returncode == 0:
                break
            time.sleep(.5)
        else:
            log.flush()
            raise RuntimeError(f'PostgreSQL did not become ready:\n{(tmp / "log.txt").read_text()}')
        checks(port)
    finally:
        subprocess.run([BIN / 'pg_ctl', '-D', data, '-m', 'immediate', '-w', 'stop'], capture_output=True)
        server.wait(20)
        log.close()


def checks(port):
    def sql(text, db='postgres', who=None):
        """Runs SQL; as a signed-in person when [who] is given. Returns (worked, output)."""
        if who:
            text = f"set role authenticated; set request.jwt.claim.sub = '{who}';\n{text}"
        r = subprocess.run([BIN / 'psql', '-h', '127.0.0.1', '-p', port, '-U', 'postgres', '-d', db, '-X', '-q', '-t', '-A', '-v', 'ON_ERROR_STOP=1', '-f', '-'],
                           input=text.encode(), capture_output=True)
        return r.returncode == 0, (r.stdout + r.stderr).decode('utf-8', 'replace').strip()

    def check(what, ok, detail=''):
        print(('PASS  ' if ok else 'FAIL  ') + what + ('' if ok else f'\n      {detail[:600]}'))
        if not ok:
            failed.append(what)

    def file(name):
        return (SUPABASE / name).read_text(encoding='utf-8-sig')

    stand_in = (HERE / 'supabase_stand_in.sql').read_text(encoding='utf-8')
    rebuild, fix = file('rebuild_new_project.sql'), file('migrations/20261225180000_journal_photo_privacy.sql')

    # Older Supabase projects open new tables to signed-in users by themselves; newer ones may not.
    opened = 'alter default privileges in schema public grant all on tables to anon, authenticated, service_role;'
    for db, extra in (('strict', ''), ('open', opened)):
        sql(f'create database {db}')
        if db == 'open':  # Roles are shared by all databases of one server.
            stand = stand_in.split('\n', 2)[2]
        else:
            stand = stand_in
        ok, out = sql(stand + extra, db)
        check(f'[{db}] stand-in for Supabase', ok, out)
        ok, out = sql(rebuild, db)
        check(f'[{db}] the whole database is built from the project files', ok, out)
        ok, out = sql("select count(*) from public.places; select count(*) from pg_tables where schemaname='public'; select count(*) from pg_tables where schemaname='public' and not rowsecurity", db)
        check(f'[{db}] 138 places, 28 tables, none without row rules', out.split() == ['138', '28', '0'], out)
        # Definer functions run with their owner's privileges. Keep the search
        # path fixed and prevent anonymous callers from executing them.
        ok, out = sql("""select count(*) from pg_proc p
          join pg_namespace n on n.oid=p.pronamespace
          where n.nspname in ('public','private') and p.prosecdef
            and (has_function_privilege('anon',p.oid,'execute') or not exists (
              select 1 from unnest(coalesce(p.proconfig,array[]::text[])) setting
              where setting in ('search_path=""','search_path=')
            ))""", db)
        check(f'[{db}] definer functions have a fixed empty search path and deny anonymous execution',
              ok and out == '0', out)
        ok, out = sql("""select count(*) from pg_class c
          join pg_namespace n on n.oid=c.relnamespace
          where n.nspname='public' and c.relkind='v'
            and not coalesce(c.reloptions @> array['security_invoker=true'],false)""", db)
        check(f'[{db}] public views use invoker security', ok and out == '0', out)
        ok, out = sql(rebuild, db)
        check(f'[{db}] a second run is refused and changes nothing', not ok and 'Nothing was changed' in out, out)
        more = file('seed/20261225190000_74_more_destinations.sql') + file('seed/20261225210000_3_ar_destinations.sql')
        ok, out = sql(more + 'select count(*) from public.places', db)
        check(f'[{db}] adding the 74 and the 3 destinations again changes nothing', ok and out.split()[-1] == '138', out)
        ok, out = sql(file('missing_tables_setup.sql') + fix + fix, db)
        check(f'[{db}] the missing-tables and photo files can be run again', ok, out)

        people = ','.join(f"('{u}','{n}@example.test')" for u, n in ((A, 'a'), (B, 'b'), (C, 'c'), (ADMIN, 'admin'), (ORG, 'org')))
        sql(f"insert into auth.users(id,email) values {people}; update public.account_roles set role='admin' where user_id='{ADMIN}'; update public.account_roles set role='organizer' where user_id='{ORG}'", db)

        def entry(who, id, visibility, photo):
            return sql(f"insert into public.travel_journal_entries(id,user_id,title,visibility,photo_path) values('{id}','{who}','t','{visibility}','{photo}') on conflict(id) do update set visibility=excluded.visibility, photo_path=excluded.photo_path;", db, who)

        def sees(who, name):
            ok, out = sql(f"select count(*) from storage.objects where name='{name}'", db, who)
            return ok and out.split()[-1:] == ['1']

        photo = f'{A}/j1.jpg'
        ok, out = sql(f"insert into storage.objects(bucket_id,name) values('journal-media','{photo}')", db, A)
        check(f'[{db}] an author can upload a photo', ok, out)
        ok, out = entry(A, 'j1', 'private', photo)
        check(f'[{db}] an author can save an entry', ok, out)
        check(f'[{db}] a private photo is seen by its author only', sees(A, photo) and not sees(B, photo))
        entry(A, 'j1', 'shared', photo)
        check(f'[{db}] a shared photo is seen by others', sees(B, photo))
        entry(A, 'j1', 'private', photo)
        check(f'[{db}] made private again, it is hidden again', not sees(B, photo))
        ok, out = entry(B, 'trick', 'shared', photo)
        check(f"[{db}] nobody can save an entry with someone else's photo", not ok and 'travel_journal_photo_is_own' in out, out)
        # An entry like that may already be in the live database from before the fix.
        sql(f"alter table public.travel_journal_entries drop constraint travel_journal_photo_is_own; insert into public.travel_journal_entries(id,user_id,title,visibility,photo_path) values('trick','{B}','t','shared','{photo}')", db)
        check(f'[{db}] an old entry like that no longer opens the photo', not sees(B, photo) and not sees(C, photo))
        old_rule = file('migrations/20261119_create_travel_journal.sql')
        old_rule = old_rule[old_rule.index('create policy "Community reads photos'):old_rule.index('create policy "Owners update journal photos"')]
        sql('drop policy "Community reads photos for shared entries" on storage.objects;' + old_rule, db)
        check(f'[{db}] (the old rule really did let it through)', sees(B, photo))
        ok, out = sql(fix, db)
        check(f'[{db}] the fix installs over the old rule with such an entry present', ok and not sees(B, photo), out)

        ok, out = sql("insert into public.travel_journal_likes(entry_id,user_id) values('trick','%s') on conflict(entry_id,user_id) do update set user_id=excluded.user_id; insert into public.travel_journal_comments(entry_id,user_id,body) values('trick','%s','hi'); insert into public.place_feedback(user_id,place_id,place_name,governorate,issue_type) values('%s','maan-petra','Petra','Maan','price')" % (A, A, A), db, A)
        check(f'[{db}] likes, comments and place feedback can be saved', ok, out)

        report = f"insert into public.content_reports(reporter_id,content_type,content_id,reason,details) values('%s','food_meal','x','other','d')"
        ok, out = sql(report % A, db, A)
        check(f'[{db}] a report can be sent, as the app sends it', ok, out)
        check(f"[{db}] not in someone else's name", not sql(report % B, db, A)[0])
        count = 'select count(*) from public.content_reports'
        check(f'[{db}] reports are read by their sender and an admin only', [sql(count, db, u)[1] for u in (A, B, ADMIN)] == ['1', '0', '1'])
        sql("update public.content_reports set status='dismissed'", db, A)
        check(f'[{db}] a sender cannot decide a report', sql('select status from public.content_reports', db)[1] == 'open')
        ok, out = sql("update public.content_reports set status='resolved'", db, ADMIN)
        check(f'[{db}] an admin can, and it is written in the audit list', ok and sql("select count(*) from public.admin_control_audit where entity_type='report' and action='resolved'", db)[1] == '1', out)
        ok, out = sql('select public.admin_dashboard_summary()', db, ADMIN)
        check(f'[{db}] the admin overview works', ok and '"accounts": 5' in out, out)
        check(f'[{db}] and is refused to a tourist', not sql('select public.admin_dashboard_summary()', db, A)[0])
        sql("update public.account_roles set role='admin'", db, A)
        check(f'[{db}] a tourist cannot become an admin', sql(f"select role from public.account_roles where user_id='{A}'", db)[1] == 'tourist')

        ok, out = sql("insert into public.user_saved_places(place_id) values('maan-petra')", db, A)
        check(f'[{db}] saved places belong to one person', ok and [sql('select count(*) from public.user_saved_places', db, u)[1] for u in (A, B)] == ['1', '0'], out)
        ok, out = sql("insert into public.organizer_events(title,destination,kind,starts_at,capacity) values('Trip','Petra','trip',now()+interval '9 days',5); update public.organizer_events set status='published'", db, ORG)
        check(f'[{db}] an organizer can publish a trip', ok, out)
        ok, out = sql("insert into public.organizer_bookings(event_id,display_name) select id,'Guest' from public.organizer_events", db, A)
        check(f'[{db}] a tourist can book it', ok and sql('select count(*) from public.organizer_bookings', db)[1] == '1', out)


if __name__ == '__main__':
    folder = pathlib.Path(tempfile.mkdtemp(prefix='tourathi-db-test-'))
    try:
        main(folder)
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    print(f'\n{len(failed)} failed' if failed else '\nAll passed')
    sys.exit(bool(failed))
