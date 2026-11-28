import json
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parents[1]
paths=[root/'assets/data/jordan_osm_open_directory.json',root/'docs/research/jordan_discovery_dataset.json',root/'docs/research/audit-2026-11-24/cleaned.json']
data=json.loads(paths[0].read_text(encoding='utf-8'))
rows=data['places']; ids=[r.get('id') for r in rows]; errors=[]
if len(ids)!=len(set(ids)): errors.append('duplicate place IDs')
for row in rows:
 if not row.get('id') or not any(row.get(k) for k in ('name_en','name_ar','name_native')): errors.append(f"missing required identity: {row.get('id')}")
 if row.get('image_asset'):
  if not (root/row['image_asset']).is_file(): errors.append(f"missing image: {row['id']} {row['image_asset']}")
  mf=row.get('image_attribution_file')
  if not mf or not (root/mf).is_file(): errors.append(f"missing image manifest: {row['id']} {mf}")
 if row.get('description_source_urls') and not all(u.startswith('https://') for u in row['description_source_urls']): errors.append(f"invalid description source URL: {row['id']}")
for path in paths[1:]:
 if json.loads(path.read_text(encoding='utf-8')) != data: errors.append(f"dataset mirror differs: {path}")
en=sum(bool((r.get('description') or {}).get('en')) for r in rows)
ar=sum(bool((r.get('description') or {}).get('ar')) for r in rows)
both=sum(bool((r.get('description') or {}).get('en')) and bool((r.get('description') or {}).get('ar')) for r in rows)
imgs=sum(bool(r.get('image_asset')) for r in rows)
report={'record_count':len(rows),'unique_ids':len(set(ids)),'english_description_count':en,'arabic_description_count':ar,'bilingual_description_count':both,'image_asset_count':imgs,'missing_bilingual_description_count':len(rows)-both,'missing_image_count':len(rows)-imgs,'generated_illustration_count':sum(r.get('image_kind')=='ai_generated_illustrative' for r in rows),'documentary_photo_count':sum(r.get('image_kind')=='documentary_photo' for r in rows),'validation_errors':errors,'governorate_counts':dict(Counter(r.get('governorate') for r in rows))}
(root/'docs/research/audit-2026-11-24/content-enrichment-progress.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='governorate_counts'},ensure_ascii=False,indent=2))
