import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
paths=[root/'assets/data/jordan_osm_open_directory.json',root/'docs/research/jordan_discovery_dataset.json',root/'docs/research/audit-2026-11-24/cleaned.json']
data=json.loads(paths[0].read_text(encoding='utf-8'))
changed=0
for row in data['places']:
 if not row.get('image_asset'): continue
 if not row.get('image_attribution_file'):
  row['image_attribution_file']=str(Path(row['image_asset']).with_suffix('.source.json')).replace('\\','/')
 if not row.get('image_kind'):
  ai=Path(row['image_asset']).stem.endswith('-ai')
  row['image_kind']='ai_generated_illustrative' if ai else 'documentary_photo'
  row['image_is_documentary_photo']=not ai
  changed+=1
for p in paths: p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('completed image metadata for',changed,'records')
