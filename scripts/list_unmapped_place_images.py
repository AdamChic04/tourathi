import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
data=json.loads((root/'assets/data/jordan_osm_open_directory.json').read_text(encoding='utf-8'))
linked={r.get('image_asset') for r in data['places'] if r.get('image_asset')}
for p in sorted((root/'assets/images/places').glob('*')):
 if p.suffix.lower() in {'.jpg','.jpeg','.png','.webp'} and p.relative_to(root).as_posix() not in linked:
  print(p.name)
