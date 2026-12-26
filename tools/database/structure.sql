-- Read-only. Lists the database's structure, one line per kind, for comparing the live project with these files.
with t as (select c.oid, c.relname from pg_class c where c.relnamespace = 'public'::regnamespace and c.relkind = 'r'),
x(kind, item) as (
  select 'table', relname || ':' || (select relrowsecurity from pg_class where oid = t.oid) from t
  union all select 'column', t.relname || '.' || a.attname || ':' || format_type(a.atttypid, a.atttypmod) || ':' || a.attnotnull from t join pg_attribute a on a.attrelid = t.oid and a.attnum > 0 and not a.attisdropped
  union all select 'policy', tablename || '/' || policyname || ':' || cmd || ':' || left(md5(regexp_replace(coalesce(qual, '') || '#' || coalesce(with_check, ''), '\s+', ' ', 'g')), 6) from pg_policies where schemaname in ('public', 'storage')
  union all select 'function', n.nspname || '.' || p.proname || ':' || p.prosecdef || ':' || left(md5(regexp_replace(p.prosrc, '\s+', '', 'g')), 6) from pg_proc p join pg_namespace n on n.oid = p.pronamespace where n.nspname in ('public', 'private')
  union all select 'trigger', g.tgrelid::regclass || '/' || g.tgname || ':' || g.tgenabled::text from pg_trigger g join pg_class c on c.oid = g.tgrelid where not g.tgisinternal and (c.relnamespace = 'public'::regnamespace or g.tgname like '%tourathi%')
  union all select 'constraint', t.relname || '/' || k.conname || ':' || left(md5(pg_get_constraintdef(k.oid)), 6) from t join pg_constraint k on k.conrelid = t.oid and k.contype <> 'n'
  union all select 'index', indexname from pg_indexes where schemaname = 'public'
  union all select 'grant', t.relname || ':' || p || ':' || has_table_privilege('authenticated', t.oid, p) || ':' || has_any_column_privilege('authenticated', t.oid, case p when 'DELETE' then 'SELECT' else p end) from t, unnest(array['SELECT', 'INSERT', 'UPDATE', 'DELETE']) p
  union all select 'anon', t.relname || ':' || has_table_privilege('anon', t.oid, 'SELECT') from t
  union all select 'bucket', id || ':' || public || ':' || file_size_limit from storage.buckets
)
select kind, count(*) as n, string_agg(item, ' ; ' order by item) as items from x group by kind order by kind
