import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
paths=[root/'assets/data/jordan_osm_open_directory.json',root/'docs/research/jordan_discovery_dataset.json',root/'docs/research/audit-2026-11-24/cleaned.json']
for path in paths:
 data=json.loads(path.read_text(encoding='utf-8'))
 rows=data['places']
 for governorate, block in data.get('coverage_by_governorate',{}).items():
  block['records']=sum(r.get('governorate')==governorate for r in rows)
  cats=block.setdefault('categories',{})
  for category in list(cats):
   cats[category]=sum(r.get('governorate')==governorate and r.get('tourism_category')==category for r in rows)
 path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
