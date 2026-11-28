import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
paths=[root/'assets/data/jordan_osm_open_directory.json',root/'docs/research/jordan_discovery_dataset.json',root/'docs/research/audit-2026-11-24/cleaned.json']
for p in paths:
 d=json.loads(p.read_text(encoding='utf-8'))
 row=next(r for r in d['places'] if r['id']=='amman-iraq-al-amir')
 row.update({'image_asset':'assets/images/places/amman-qasr-al-abd.webp','image_attribution_file':'assets/images/places/amman-qasr-al-abd.source.json','image_kind':'documentary_photo','image_is_documentary_photo':True})
 p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
md=root/'assets/images/places/ATTRIBUTION.md'
text=md.read_text(encoding='utf-8')
lines=text.splitlines()
new='| `amman-iraq-al-amir` | `amman-qasr-al-abd.webp` | [Qasr al-Abd Palace photo](https://www.flickr.com/photos/79721788@N00/36453505272) | D-Stanley | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) | Location-specific Qasr al-Abd photo; source metadata in `amman-qasr-al-abd.source.json`. |'
found=False
for i,line in enumerate(lines):
 if line.startswith('| `amman-iraq-al-amir` |'):
  lines[i]=new; found=True
if not found: raise SystemExit('Attribution row not found')
md.write_text('\n'.join(lines)+'\n',encoding='utf-8')
print('Mapped Qasr al-Abd to the exact licensed photo and updated the attribution row.')
