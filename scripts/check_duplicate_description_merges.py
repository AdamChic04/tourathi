import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
d=json.loads((root/'assets/data/jordan_osm_open_directory.json').read_text(encoding='utf-8'))
by={r['id']:r for r in d['places']}
a=json.loads((root/'docs/research/audit-2026-11-24/semantically-merged-duplicates.json').read_text(encoding='utf-8'))
for x in a['records']:
 c=by[x['merged_to']];s=x['duplicate_record'];cd=c.get('description') or {};sd=s.get('description') or {}
 missing=[k for k in ('en','ar') if not cd.get(k) and sd.get(k)]
 print(x['duplicate_id'],'->',x['merged_to'],'missing',missing,'canonical src',c.get('description_source_urls'),'duplicate src',s.get('description_source_urls'))
