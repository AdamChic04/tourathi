import json
from pathlib import Path
root = Path(__file__).resolve().parents[1]
paths = [root/'assets/data/jordan_osm_open_directory.json', root/'docs/research/jordan_discovery_dataset.json', root/'docs/research/audit-2026-11-24/cleaned.json']
data = json.loads(paths[0].read_text(encoding='utf-8'))
updated = []
for row in data['places']:
    image = root/'assets/images/places'/f"{row['id']}.jpg"
    manifest = root/'assets/images/places'/f"{row['id']}.source.json"
    if not row.get('image_asset') and image.is_file() and manifest.is_file():
        row.update({'image_asset': image.relative_to(root).as_posix(), 'image_attribution_file': manifest.relative_to(root).as_posix(), 'image_kind': 'documentary_photo', 'image_is_documentary_photo': True})
        updated.append(row['id'])
for path in paths:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print('Mapped existing photo and manifest pairs:', len(updated), updated)
