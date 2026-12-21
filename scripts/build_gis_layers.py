"""Build offline GIS layers from Jordan ADM1 GeoJSON and an OSM PBF.

Usage: python scripts/build_gis_layers.py --boundaries jordan-adm1.geojson --pbf jordan.osm.pbf
Requires osmium. OSM closed ways are mapped feature outlines, not legal
heritage boundaries. The source URLs and licenses are retained in the output.
"""
import argparse
import json
from pathlib import Path

import osmium

ROOT = Path(__file__).resolve().parents[1]
AR = {
    'Amman': 'عمّان', 'Zarqa': 'الزرقاء', 'Balqa': 'البلقاء',
    'Madaba': 'مادبا', 'Irbid': 'إربد', 'Jerash': 'جرش',
    'Ajloun': 'عجلون', 'Mafraq': 'المفرق', 'Karak': 'الكرك',
    'Tafilah': 'الطفيلة', "Ma'an": 'معان', 'Aqaba': 'العقبة',
}
SITES = {
    'amman-citadel', 'ajloun-castle', 'jerash-roman-city', 'karak-castle',
    'maan-petra', 'maan-shobak-castle', 'madaba-umm-ar-rasas',
    'mafraq-umm-al-jimal', 'zarqa-qasr-amra', 'mafraq-dayr-al-kahf',
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--boundaries', required=True, type=Path)
    parser.add_argument('--pbf', required=True, type=Path)
    args = parser.parse_args()
    boundaries = json.loads(args.boundaries.read_text(encoding='utf-8'))
    features = []
    for feature in boundaries['features']:
        name = feature['properties']['shapeName']
        features.append({
            'type': 'Feature', 'geometry': feature['geometry'],
            'properties': {
                'kind': 'governorate', 'id': name, 'name': name,
                'nameAr': AR.get(name, name),
                'source': 'https://www.geoboundaries.org/api/current/gbOpen/JOR/ADM1/',
                'license': 'CC BY 2.5 Generic',
            },
        })
    points = json.loads((ROOT / 'assets/data/tourathi_map_points.json').read_text(encoding='utf-8'))['places']
    catalog = json.loads((ROOT / 'assets/data/jordan_osm_open_directory.json').read_text(encoding='utf-8'))['places']
    names = {p['id']: p for p in catalog}
    ways = {}
    for pid in SITES:
        source = points.get(pid, {}).get('source_url', '')
        if '/way/' in source:
            ways[int(source.rsplit('/', 1)[1])] = pid

    class Collector(osmium.SimpleHandler):
        def way(self, way):
            if way.id not in ways or not way.is_closed():
                return
            ring = [[n.lon, n.lat] for n in way.nodes if n.location.valid()]
            if len(ring) < 4 or ring[0] != ring[-1]:
                return
            pid = ways[way.id]
            features.append({
                'type': 'Feature',
                'geometry': {'type': 'Polygon', 'coordinates': [ring]},
                'properties': {
                    'kind': 'heritage', 'id': pid, 'name': names[pid]['name_en'],
                    'nameAr': names[pid]['name_ar'],
                    'source': f'https://www.openstreetmap.org/way/{way.id}',
                    'license': 'ODbL 1.0',
                },
            })

    Collector().apply_file(str(args.pbf), locations=True, idx='flex_mem')
    output = ROOT / 'assets/data/jordan_gis.geojson'
    output.write_text(json.dumps({'type': 'FeatureCollection', 'features': features},
                                 ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    print(f'Wrote {len(features)} geographic features to {output}')


if __name__ == '__main__':
    main()
