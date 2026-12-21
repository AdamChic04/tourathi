"""Extract named hospitals, emergency clinics and police stations from Jordan OSM.

Usage: python scripts/build_safety_services.py --pbf jordan.osm.pbf
Requires osmium. Locations are OSM references and do not establish availability.
"""
import argparse
import json
from pathlib import Path

import osmium

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--pbf', required=True, type=Path)
    args = parser.parse_args()
    records = []

    class Collector(osmium.SimpleHandler):
        def add(self, obj, kind, lat, lon, tags):
            amenity = tags.get('amenity')
            emergency = tags.get('emergency') == 'yes'
            if amenity == 'police':
                service = 'police'
            elif amenity == 'hospital':
                service = 'emergency_hospital' if emergency else 'hospital'
            elif amenity in ('clinic', 'doctors') and emergency:
                service = 'emergency_clinic'
            else:
                return
            name = tags.get('name:en') or tags.get('name') or tags.get('name:ar')
            if not name or not (29 <= lat <= 34 and 34 <= lon <= 40):
                return
            records.append({
                'id': f'{kind}/{obj.id}', 'name': name,
                'nameAr': tags.get('name:ar') or tags.get('name') or name,
                'type': service, 'lat': round(lat, 7), 'lon': round(lon, 7),
                'source': f'https://www.openstreetmap.org/{kind}/{obj.id}',
            })

        def node(self, obj):
            if obj.location.valid() and obj.tags:
                self.add(obj, 'node', obj.location.lat, obj.location.lon, dict(obj.tags))

        def way(self, obj):
            tags = dict(obj.tags)
            if tags.get('amenity') not in ('police', 'hospital', 'clinic', 'doctors'):
                return
            points = [(n.lat, n.lon) for n in obj.nodes if n.location.valid()]
            if points:
                self.add(obj, 'way', sum(p[0] for p in points) / len(points),
                         sum(p[1] for p in points) / len(points), tags)

    Collector().apply_file(str(args.pbf), locations=True, idx='flex_mem')
    output = ROOT / 'assets/data/jordan_safety_services.json'
    output.write_text(json.dumps(sorted(records, key=lambda r: r['id']),
                                 ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    print(f'Wrote {len(records)} mapped services to {output}')


if __name__ == '__main__':
    main()
