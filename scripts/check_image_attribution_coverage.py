import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
data=json.loads((root/'assets/data/jordan_osm_open_directory.json').read_text(encoding='utf-8'))
lines=(root/'assets/images/places/ATTRIBUTION.md').read_text(encoding='utf-8').splitlines()
ids=set()
for line in lines:
 if line.startswith('| `'):
  ids.add(line.split('`')[1])
missing=[r for r in data['places'] if r.get('image_asset') and r['id'] not in ids]
print('missing attribution rows',len(missing))
for r in missing: print(r['id'],r['image_asset'],r.get('image_kind'))
