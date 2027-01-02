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
        check(f'[{db}] 138 places, 43 tables, none without row rules', out.split() == ['138', '43', '0'], out)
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


        social = file('migrations/20261228200000_social_home_cooks_and_accounts.sql')
        ok, out = sql(social, db)
        check(f'[{db}] the social and home cook file can be run again', ok, out)
        D, COOK = '60000000-0000-4000-8000-000000000000', '70000000-0000-4000-8000-000000000000'
        ok, out = sql(f"""insert into auth.users(id,email,raw_user_meta_data) values
          ('{D}','d@example.test','{{"full_name":"Lina Haddad","phone":"+962791234567"}}'),
          ('{COOK}','cook@example.test','{{"full_name":"Lina Haddad","phone":"not a number"}}')""", db)
        check(f'[{db}] sign-up works with a phone number and with a wrong one', ok, out)

        def one(text, who=None):
            ok, out = sql(text, db, who)
            return out if ok else 'ERROR ' + out

        def guest(text):
            ok, out = sql("set role anon;" + text, db)
            return out if ok else 'ERROR ' + out

        check(f'[{db}] same names get different usernames', one(f"select count(distinct username) from public.social_profiles where display_name='Lina Haddad'") == '2')
        check(f'[{db}] older accounts keep their real name private', one(f"select username like 'traveler%' and display_name='' from public.social_profiles where user_id='{A}'") == 't')
        phones = 'select count(*) from public.account_contacts'
        check(f'[{db}] a phone number is seen by its owner and an admin only', [one(phones, u) for u in (D, A, ORG, ADMIN)] == ['1', '0', '0', '1'])
        check(f'[{db}] nobody can edit another profile', one(f"update public.social_profiles set bio='x' where user_id='{D}' returning 1", A) == '')
        check(f"[{db}] nobody can use another person's photo as their own", 'ERROR' in one(f"update public.social_profiles set avatar_path='{D}/a' where user_id='{A}'", A))

        entry(A, 'p1', 'shared', f'{A}/p1.jpg')
        one("insert into public.travel_journal_likes(entry_id,user_id) values('p1','%s')" % B, B)
        one("insert into public.travel_journal_comments(entry_id,user_id,body) values('p1','%s','nice')" % B, B)
        check(f'[{db}] a post shows its likes and comments', one("select likes,comments,liked from public.social_post_stats(array['p1'])", B) == '1|1|t', one("select * from public.social_post_stats(array['p1'])", B))
        check(f'[{db}] someone else cannot delete a comment', one('delete from public.travel_journal_comments returning 1', D) == '')
        check(f'[{db}] the post owner can', one("delete from public.travel_journal_comments where entry_id='p1' returning 1", A) == '1')
        check(f'[{db}] a person can follow only as themselves', one(f"insert into public.social_follows(following_id) values('{A}') returning 1", B) == '1' and 'ERROR' in one(f"insert into public.social_follows(follower_id,following_id) values('{D}','{A}')", B))

        one(f"insert into storage.objects(bucket_id,name) values('story-media','{A}/s.jpg')", A)
        ok, out = sql(f"insert into public.portal_stories(body,destination,photo_path) values('','Aqaba','{A}/s.jpg')", db, A)
        check(f'[{db}] a story can be a photo of any place', ok, out)
        check(f'[{db}] an empty story is refused', 'ERROR' in one("insert into public.portal_stories(body,destination) values(' ','')", A))
        story = one('select id from public.portal_stories', A)
        check(f'[{db}] others see the story and its photo', one('select count(*) from public.portal_stories', B) == '1' and sees(B, f'{A}/s.jpg'))
        one(f"insert into public.portal_story_views(story_id) values('{story}')", B)
        views = 'select count(*) from public.portal_story_views'
        check(f'[{db}] only the author sees who watched', [one(views, u) for u in (A, B, D)] == ['1', '1', '0'])
        sql("alter table public.portal_stories disable trigger all; update public.portal_stories set created_at=now()-interval '25 hours'", db)
        check(f'[{db}] after 24 hours the story and its photo are gone for others', one('select count(*) from public.portal_stories', B) == '0' and not sees(B, f'{A}/s.jpg') and sees(A, f'{A}/s.jpg'))

        thread = one(f"insert into public.direct_threads(user_a,user_b) values('{A}','{B}') returning id", A)
        check(f'[{db}] a chat needs the caller in it', 'ERROR' in one(f"insert into public.direct_threads(user_a,user_b) values('{A}','{B}')", D))
        say = f"insert into public.direct_messages(thread_id,body) values('{thread}','%s') returning 1"
        check(f'[{db}] both people can write', one(say % 'hi', A) == '1' and one(say % 'hello', B) == '1')
        check(f'[{db}] nobody else can write or read', 'ERROR' in one(say % 'me too', D) and one('select count(*) from public.direct_messages', D) == '0' and one('select count(*) from public.direct_messages', ADMIN) == '0')
        check(f'[{db}] an empty message is refused', 'ERROR' in one(say % ' ', A))
        check(f'[{db}] the inbox shows the last message and what is unread', one('select last_body,unread from public.direct_inbox()', A) == 'hello|1', one('select * from public.direct_inbox()', A))
        told = "select count(*)||'|'||coalesce(max(kind||' '||detail),'') from public.notices where kind='message' and read_at is null"
        one(say % 'hello', B)
        check(f'[{db}] several messages from one person are one notice', one(told, A).startswith('1|message'), one(told, A))
        one("update public.direct_messages set read_at=now() where read_at is null", A)
        check(f'[{db}] opening the chat clears the notice', one(told, A) == '0|')
        check(f'[{db}] reading marks only the messages received', one('select unread from public.direct_inbox()', A) == '0' and one('select unread from public.direct_inbox()', B) != '0')
        check(f"[{db}] a message's text cannot be changed", 'ERROR' in one("update public.direct_messages set body='x'", B))
        one(f"insert into storage.objects(bucket_id,name) values('chat-media','{A}/c.jpg')", A)
        one(f"insert into public.direct_messages(thread_id,photo_path) values('{thread}','{A}/c.jpg')", A)
        check(f'[{db}] a chat photo is seen by the two people only', sees(B, f'{A}/c.jpg') and not sees(D, f'{A}/c.jpg') and not sees(ADMIN, f'{A}/c.jpg'))
        one(f"insert into public.social_blocks(blocked_id) values('{B}')", A)
        check(f'[{db}] after a block: no messages, follows, posts or profile', 'ERROR' in one(say % 'again', B) and one('select count(*) from public.social_follows') == '0'
              and one("select count(*) from public.travel_journal_entries where id='p1'", B) == '0' and one(f"select count(*) from public.social_profiles where user_id='{A}'", B) == '0')
        check(f'[{db}] the person blocked is not told who did it', one('select count(*) from public.social_blocks', B) == '0')
        check(f'[{db}] and it can be undone', one(f"delete from public.social_blocks where blocked_id='{B}' returning 1", A) == '1' and one(say % 'back', B) == '1')

        apply = "insert into public.home_cooks(display_name,governorate,about,specialties,public_phone,safety_acknowledged%s) values('Um Ahmad','Aqaba','I cook the food my mother taught me.','Sayadieh',%s,true%s) returning 1"
        check(f'[{db}] a home cook needs a phone number', 'phone' in one(apply % ('', 'null', ''), COOK))
        one(f"insert into public.account_contacts(user_id,phone) values('{COOK}','+962790000000')", COOK)
        check(f'[{db}] and cannot approve themselves', 'ERROR' in one(apply % (',status', 'null', ",'approved'"), COOK))
        check(f'[{db}] anyone can ask to become a home cook', one(apply % ('', "'+962790000000'", ''), COOK) == '1')
        cooks = 'select count(*) from public.home_cooks'
        check(f'[{db}] a new cook waits for review', one(cooks, A) == '0' and one(cooks, ADMIN) == '1' and 'ERROR' in one("update public.home_cooks set status='approved'", COOK))
        meal = "insert into public.food_meals(title,host_name,city,menu,allergens,starts_at,price_jod,capacity,safety_acknowledged) values('Sayadieh','Um Ahmad','Aqaba','Fish and rice','Fish',now()+interval '3 days',10,4,true) returning id"
        check(f'[{db}] and cannot offer a meal yet', 'ERROR' in one(meal, COOK))
        check(f'[{db}] an admin approves the cook', one("update public.home_cooks set status='approved' returning 1", ADMIN) == '1' and one(cooks, A) == '1')
        check(f'[{db}] other people still cannot offer meals', 'ERROR' in one(meal, A))
        dish = one(meal, COOK)
        check(f'[{db}] the cook offers a meal, hidden until reviewed', 'ERROR' not in dish and one('select count(*) from public.food_meals', A) == '0', dish)
        one("update public.food_meals set status='approved'", ADMIN)
        book = one(f"insert into public.food_meal_bookings(meal_id,organizer_id,guest_id,guest_name,meal_title,starts_at,party_size,price_jod) values('{dish}','{COOK}','{A}','Guest','x',now(),2,1) returning id", A)
        check(f'[{db}] a guest books it at the real price', one('select price_jod,status from public.food_meal_bookings', A) == '10.00|pending', book)
        check(f'[{db}] the cook confirms and shares the address privately', one("update public.food_meal_bookings set status='confirmed', meeting_instructions='Call me at the mosque' returning 1", COOK) == '1' and one('select count(*) from public.food_meal_bookings', D) == '0')

        check(f'[{db}] a visitor without an account sees places, trips, cooks and meals', [guest(f'select count(*) from public.{t}') for t in ('places', 'organizer_events', 'food_meals')] == ['138', '1', '1'] and guest('select display_name from public.home_cooks') == 'Um Ahmad', guest('select count(*) from public.places'))
        check(f'[{db}] but no phone number', 'ERROR' in guest('select public_phone from public.home_cooks'))
        closed = ('social_profiles', 'account_contacts', 'direct_threads', 'direct_messages', 'travel_journal_entries', 'travel_journal_comments', 'portal_stories', 'portal_group_messages', 'food_meal_bookings', 'organizer_bookings', 'notices', 'market_saves', 'discount_codes', 'profiles', 'account_roles', 'social_follows', 'social_blocks', 'content_reports')
        check(f'[{db}] and nothing that travelers wrote', all(guest(f'select count(*) from public.{t}') == '0' or 'ERROR' in guest(f'select count(*) from public.{t}') for t in closed))
        check(f'[{db}] and can change nothing', all('ERROR' in guest(q) or guest(q) == '' for q in ("update public.places set name_en='x' returning 1", 'delete from public.food_meals returning 1', "insert into public.home_cooks(display_name) values('x') returning 1")))

        entry(D, 'bad', 'shared', f'{D}/bad.jpg')
        entry(D, 'secret', 'private', f'{D}/secret.jpg')
        check(f'[{db}] an admin can remove a shared post, others cannot', one("delete from public.travel_journal_entries where id='bad' returning 1", A) == '' and one("delete from public.travel_journal_entries where id='bad' returning 1", ADMIN) == '1')
        check(f'[{db}] an admin neither sees nor removes private memories', one("select count(*) from public.travel_journal_entries where id='secret'", ADMIN) == '0' and one("delete from public.travel_journal_entries where id='secret' returning 1", ADMIN) == '')
        one("insert into public.portal_attendance(booking_id) select id from public.organizer_bookings", ORG)
        for who, what in ((COOK, 'a cook with bookings'), (ORG, 'an organizer with trips'), (A, 'a traveler with posts and chats')):
            ok, out = sql('select public.prepare_account_deletion(); select public.delete_my_account()', db, who)
            check(f'[{db}] {what} can delete the account', ok and one(f"select count(*) from auth.users where id='{who}'") == '0', out)
        left = one(f"select (select count(*) from public.direct_messages)+(select count(*) from public.travel_journal_entries where user_id='{A}')+(select count(*) from public.food_meals)+(select count(*) from public.account_contacts where user_id='{COOK}')")
        check(f'[{db}] and nothing of theirs is left', left == '0', left)
        check(f'[{db}] other accounts stay', one('select count(*) from auth.users') == '4')
        check(f'[{db}] an admin account cannot be deleted by accident', 'ERROR' in one('select public.delete_my_account()', ADMIN) and 'ERROR' in one('select public.prepare_account_deletion()', ADMIN))

        # ------------------------------------------------ sellers and home cooks
        S, K, X = ('%d0000000-0000-4000-8000-000000000000' % n for n in (8, 9, 0))
        ok, out = sql(file('migrations/20270102150000_seller_research.sql') + "; insert into public.vendor_leads(kind,number,name,status,governorate,summary,sources) values('food',1,'Um Test','Hold','Irbid','Cheese','{https://example.test}')", db)
        check(f'[{db}] the seller research file can be run again', ok, out)
        research = 'select count(*) from public.vendor_leads'
        check(f'[{db}] only administrators see seller research', one(research, ADMIN) == '1' and one(research, B) == '0' and 'ERROR' in guest(research), guest(research))
        check(f'[{db}] they note the contact and change nothing else', one("update public.vendor_leads set contact='agreed', admin_note='Called' returning contact", ADMIN) == 'agreed' and 'ERROR' in one("update public.vendor_leads set name='X'", ADMIN) and one("update public.vendor_leads set contact='declined' returning 1", B) == '' and 'ERROR' in one('delete from public.vendor_leads', ADMIN))
        sql("insert into public.home_food(number,name,name_ar,governorate,about,about_ar,published) values(1,'A','ا','Irbid','x','x',true),(2,'B','ب','Irbid','x','x',false)", db)
        kitchens = 'select count(*) from public.home_food'
        check(f'[{db}] travelers see only the home kitchens that are published', [guest(kitchens), one(kitchens, B), one(kitchens, ADMIN)] == ['1', '1', '2'])
        switch = 'update public.home_food set published=true where number=2 returning 1'
        check(f'[{db}] only an administrator publishes one', one(switch, B) == '' and 'ERROR' in guest(switch) and one(switch, ADMIN) == '1' and guest(kitchens) == '2' and 'ERROR' in one("update public.home_food set name='X'", ADMIN))
        ok, out = sql(file('migrations/20261230190000_seller_portal.sql'), db)
        check(f'[{db}] the seller portal file can be run again', ok, out)
        ok, out = sql(file('migrations/20270102230000_ratings_codes_notices.sql'), db)
        check(f'[{db}] the ratings, codes and notices file can be run again', ok, out)
        notices = "select coalesce(string_agg(kind||'|'||detail,' / ' order by created_at),'') from public.notices where read_at is null"
        ok, out = sql(f"""insert into auth.users(id,email,raw_user_meta_data) values
          ('{S}','s@example.test','{{"full_name":"Rana Odeh","phone":"+962791111111","account_type":"seller"}}'),
          ('{K}','k@example.test','{{"full_name":"Um Omar","phone":"+962792222222","account_type":"seller"}}'),
          ('{X}','x@example.test','{{"full_name":"Trick","account_type":"admin","role":"admin"}}')""", db)
        roles = f"select string_agg(role,',' order by user_id) from public.account_roles where user_id in ('{S}','{K}','{X}')"
        check(f'[{db}] registering in the portal makes a seller, never an administrator', one(roles) == 'tourist,seller,seller', out + one(roles))

        def product(who, category='crafts', extra='', name='Olive soap'):
            return one(f"insert into public.marketplace_products(title,description,category,price_jod,stock,published,allergens) values('{name}','d','{category}',4,5,true,'{extra}') returning id", who)

        goods = 'select count(*) from public.marketplace_products'
        check(f'[{db}] nobody sells before opening a shop', 'ERROR' in product(S) and 'ERROR' in product(B))
        shop = "insert into public.shops(shop_name,governorate,about,public_phone,rules_accepted%s) values('Rana Soap','Ajloun','Olive oil soap made at home in Ajloun.',%s,true%s) returning 1"
        check(f'[{db}] a shop needs a phone number', 'phone' in one(shop % ('', 'null', ''), X))
        check(f'[{db}] a shop cannot approve itself', 'ERROR' in one(shop % (',status', 'null', ",'approved'"), S))
        check(f'[{db}] a seller opens a shop', one(shop % ('', "'+962791111111'", ''), S) == '1')
        check(f'[{db}] and still cannot approve it', 'ERROR' in one("update public.shops set status='approved'", S))
        soap = product(S)
        check(f'[{db}] goods can be added while waiting, buyers do not see them', 'ERROR' not in soap and one(goods, S) == '1' and one(goods, B) == '0' and guest(goods) == '0', soap)
        buy = f"insert into public.marketplace_orders(product_id,quantity,note) values('{soap}',2,'After 5 pm') returning id"
        check(f'[{db}] nor order them', 'ERROR' in one(buy, B))
        check(f'[{db}] a seller cannot open their own goods', 'ERROR' in one('update public.marketplace_products set seller_open=true', S) and 'ERROR' in one("update public.marketplace_products set seller_name='x'", S))
        one(f"insert into storage.objects(bucket_id,name) values('market-photos','{S}/a.jpg')", S)
        check(f"[{db}] a photo goes in the seller's own folder only", 'ERROR' in one(f"insert into storage.objects(bucket_id,name) values('market-photos','{K}/a.jpg')", S) and 'ERROR' in one(f"insert into storage.objects(bucket_id,name) values('market-photos','{B}/a.jpg')", B))
        one(f"update public.marketplace_products set photo_path='{S}/a.jpg'", S)
        check(f'[{db}] the photo is hidden with the goods', sees(S, f'{S}/a.jpg') and not sees(B, f'{S}/a.jpg'))
        check(f"[{db}] another person's photo is refused", 'ERROR' in one(f"update public.marketplace_products set photo_path='{K}/a.jpg'", S))
        check(f'[{db}] only an administrator approves', one("update public.shops set status='approved' returning 1", B) == '' and one("update public.shops set status='approved' returning 1", ADMIN) == '1')
        check(f'[{db}] then everyone sees the goods, the photo and the shop name', one(goods, B) == '1' and sees(B, f'{S}/a.jpg') and guest("select seller_name||'|'||seller_governorate from public.marketplace_products") == 'Rana Soap|Ajloun' and guest("select count(*) from storage.objects where bucket_id='market-photos'") == '1')
        check(f'[{db}] a guest sees the shop without its phone number', guest('select shop_name from public.shops') == 'Rana Soap' and 'ERROR' in guest('select public_phone from public.shops') and one('select public_phone from public.shops', B) == '+962791111111')
        check(f'[{db}] food needs its allergens', 'product_allergens' in product(S, 'food', '', 'Jam'))

        cook = "insert into public.home_cooks(display_name,governorate,about,specialties,safety_acknowledged) values('Um Omar','Irbid','I cook what my grandmother cooked.','Makmoura',true) returning 1"
        check(f'[{db}] a home cook sells food without a shop, and nothing else', one(cook, K) == '1' and 'ERROR' not in product(K, 'food', 'Milk, wheat', 'Kaak') and 'ERROR' in product(K, 'crafts', '', 'Basket'))
        check(f'[{db}] the food waits for the review of the cook', one(goods, B) == '1')
        one(f"update public.home_cooks set status='approved' where user_id='{K}'", ADMIN)
        check(f'[{db}] and shows afterwards', one(goods, B) == '2' and one("select seller_name from public.marketplace_products where title='Kaak'", B) == 'Um Omar')

        order = one(buy, B)
        check(f'[{db}] a buyer orders at the real price', 'ERROR' not in order and one('select product_name,unit_price_jod,status,note from public.marketplace_orders', B) == 'Olive soap|4.00|pending|After 5 pm', order)
        check(f'[{db}] a seller can order from another seller, not from themselves', 'ERROR' not in one(buy, K) and 'ERROR' in one(buy, S))
        check(f'[{db}] orders are seen by buyer and seller only', [one('select count(*) from public.marketplace_orders', u) for u in (B, K, S, D, ADMIN)] == ['1', '1', '2', '0', '0'])
        check(f'[{db}] a buyer cannot accept', one(f"update public.marketplace_orders set status='accepted' where id='{order}' returning 1", B) in ('',) or 'ERROR' in one(f"update public.marketplace_orders set status='accepted' where id='{order}'", B))
        check(f'[{db}] accepting takes it out of the stock', one(f"update public.marketplace_orders set status='accepted' where id='{order}' returning 1", S) == '1' and one(f"select stock from public.marketplace_products where id='{soap}'", S) == '3')
        check(f'[{db}] then it can be handed over', one(f"update public.marketplace_orders set status='fulfilled' where id='{order}' returning 1", S) == '1')
        check(f'[{db}] buyer and seller are told what happened to the order', one(notices, B).endswith('order_accepted|Olive soap / order_fulfilled|Olive soap') and 'order_new|2 × Olive soap' in one(notices, S), one(notices, B) + ' # ' + one(notices, S))
        rate = "insert into public.product_reviews(order_id,rating,comment) values('%s',%d,'Lovely') returning 1"
        check(f'[{db}] only the buyer rates, and only what was delivered', 'ERROR' in one(rate % (order, 5), S) and 'ERROR' in one(rate % (order, 5), D) and 'ERROR' in one(rate % (one('select id from public.marketplace_orders', K), 5), K) and 'ERROR' in one(rate % (order, 6), B) and one(rate % (order, 4), B) == '1' and 'ERROR' in one(rate % (order, 5), B))
        check(f'[{db}] the product shows its rating, also to visitors', guest("select rating,rating_count from public.marketplace_products where title='Olive soap'") == '4.00|1' and guest('select rating,comment from public.product_reviews') == '4|Lovely' and 'ERROR' in guest('select author_id from public.product_reviews'), guest('select rating,comment from public.product_reviews'))
        check(f'[{db}] nobody writes a rating by hand or changes that of others', 'ERROR' in one('update public.marketplace_products set rating=5', S) and one('update public.product_reviews set rating=5 returning 1', S) == '' and one('update public.product_reviews set rating=5 returning 1', B) == '1' and one("select rating from public.marketplace_products where title='Olive soap'", S) == '5.00')
        check(f'[{db}] the seller hears about the rating', 'review_new|4 ★ Olive soap' in one(notices, S))
        check(f'[{db}] notices are private and cannot be written', one('select count(*) from public.notices', D) == '0' and 'ERROR' in one(f"insert into public.notices(user_id,kind) values('{B}','x')", S) and 'ERROR' in one("update public.notices set detail='x'", B) and one('update public.notices set read_at=now() where read_at is null returning 1', B) != '' and one(notices, B) == '')

        save = f"insert into public.market_saves(%s) values('%s') returning 1"
        check(f'[{db}] people save goods and shops for themselves only', one(save % ('product_id', soap), B) == '1' and one(save % ('seller_id', S), B) == '1' and 'ERROR' in one(save % ('product_id', soap), B) and one('select count(*) from public.market_saves', S) == '0' and 'ERROR' in one(f"insert into public.market_saves(product_id,seller_id) values('{soap}','{S}')", B) and one('delete from public.market_saves returning 1', S) == '')

        code = "insert into public.discount_codes(code,percent%s) values('%s',%d%s) returning 1"
        check(f'[{db}] sellers make discount codes, others do not', one(code % (',max_uses', 'JORDAN25', 25, ',1'), S) == '1' and one(code % (',ends_on', 'OLD', 50, ",'2020-01-01'"), S) == '1' and 'ERROR' in one(code % ('', 'FREE', 100, ''), S) and 'ERROR' in one(code % ('', 'MINE', 10, ''), B))
        check(f'[{db}] buyers can test a code but not list them', one(f"select public.check_discount('{S}',' jordan25 ')", B) == '25' and one(f"select public.check_discount('{S}','OLD')", B) == '' and one('select count(*) from public.discount_codes', B) == '0' and 'ERROR' in guest(f"select public.check_discount('{S}','JORDAN25')"))
        cheap = f"insert into public.marketplace_orders(product_id,quantity,discount_code) values('{soap}',1,'%s') returning unit_price_jod||'|'||discount_percent"
        check(f'[{db}] the code lowers the price once', one(cheap % 'jordan25', B) == '3.00|25' and 'ERROR' in one(cheap % 'JORDAN25', B) and 'ERROR' in one(cheap % 'OLD', B) and 'ERROR' in one(f"insert into public.marketplace_orders(product_id,quantity,discount_percent) values('{soap}',1,90)", B), one(cheap % 'jordan25', B))
        check(f'[{db}] goods with orders stay, others can be deleted', 'ERROR' in one(f"delete from public.marketplace_products where id='{soap}'", S) and one("delete from public.marketplace_products where title='Kaak' returning 1", K) == '1' and one(f"delete from public.marketplace_products where id='{soap}' returning 1", K) == '')
        one("update public.shops set status='paused', shop_name='Rana and sisters'", S)
        check(f'[{db}] a paused shop is hidden with its goods', one(goods, B) == '0' and one(goods, S) == '1' and one('select seller_name from public.marketplace_products', S) == 'Rana and sisters')
        one("update public.shops set status='approved'", S)
        one(f"insert into public.social_blocks(blocked_id) values('{S}')", B)
        check(f'[{db}] a blocked seller is hidden', one(goods, B) == '0' and one('select count(*) from public.shops', B) == '0')
        one("update public.shops set status='rejected'", ADMIN)
        check(f'[{db}] a shop that is refused disappears and cannot add goods', guest(goods) == '0' and 'ERROR' in product(S))
        check(f'[{db}] it can ask again', one("update public.shops set status='pending' returning 1", S) == '1')
        ok, out = sql('select public.prepare_account_deletion(); select public.delete_my_account()', db, S)
        check(f'[{db}] a seller with orders can delete the account', ok and one('select (select count(*) from public.shops)+(select count(*) from public.marketplace_products)+(select count(*) from public.marketplace_orders)') == '0', out)
        ok, out = sql(f"insert into auth.users(id,email) values('{ORG}','org@example.test'); update public.account_roles set role='organizer' where user_id='{ORG}'", db)
        check(f'[{db}] an organizer still sells without a shop', 'ERROR' not in product(ORG) and guest(goods) == '1', out)
        one(f"update public.account_roles set role='tourist' where user_id='{ORG}'", ADMIN)
        check(f'[{db}] until an administrator takes the role away', guest(goods) == '0')


if __name__ == '__main__':
    folder = pathlib.Path(tempfile.mkdtemp(prefix='tourathi-db-test-'))
    try:
        main(folder)
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    print(f'\n{len(failed)} failed' if failed else '\nAll passed')
    sys.exit(bool(failed))
