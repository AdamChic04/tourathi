"""Build supplementary map pins from a local Jordan OSM PBF and ADM1 GeoJSON.

Usage: python scripts/build_map_points.py --pbf jordan.osm.pbf --boundaries jordan-adm1.geojson
Requires osmium. The PBF is available from Geofabrik; boundaries from geoBoundaries.
Explicit project OSM links take priority. Other matches require an exact name
and governorate, with no competing distant candidate. These are map references,
not surveyed entrances. Ambiguous or missing matches are left unpinned.
"""
import argparse
import json
import math
import re
import unicodedata
from collections import defaultdict
from pathlib import Path

import osmium
import build_osm_jordan_directory as osm

ROOT = Path(__file__).resolve().parents[1]

# Reviewed against OSM names and governorates in the Jordan extract.
REVIEWED_OSM_LINKS = {
    'jerash-roman-city': 'way/91339020',
    'maan-shobak-castle': 'way/108392488',
    'maan-jabal-haroun': 'node/3379067633',
    'salt-gherbal-restaurant': 'node/11295034869',
    'listing-artemis-restaurant': 'way/1504715360',
    'listing-panorama-karak-castle': 'node/2509852444',
    'listing-jaw-zaman-restaurant-and-caffe': 'node/6323697397',
    'listing-petra-kitchen': 'node/3377390237',
    'amman-childrens-museum': 'way/264397040',
    'listing-fokar-bhar': 'node/6672482185',
    'listing-jasmine-sham-restaurant': 'node/4319559010',
    'listing-lo-lo-t-alrawda-restaurant': 'node/13546091701',
}


def normalize(value):
    text = unicodedata.normalize('NFKD', value or '').casefold()
    return ''.join(c for c in text if c.isalnum() and not unicodedata.combining(c))


def governorate(value):
    key = normalize(value)
    return {'maan': 'maan', 'maan governorate': 'maan', 'tafilah': 'tafileh'}.get(key, key)


def separation(a, b):
    return math.hypot((a['latitude'] - b['latitude']) * 111,
                      (a['longitude'] - b['longitude']) * 96)


def area_reference(geometry):
    polygons = geometry['coordinates'] if geometry['type'] == 'MultiPolygon' else [geometry['coordinates']]
    def centroid(ring):
        cross = [a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:])]
        area = sum(cross)
        if not area:
            return 0, ring[0][0], ring[0][1]
        return abs(area), sum((a[0] + b[0]) * c for a, b, c in zip(ring, ring[1:], cross)) / (3 * area), sum((a[1] + b[1]) * c for a, b, c in zip(ring, ring[1:], cross)) / (3 * area)
    _, lon, lat = max((centroid(p[0]) for p in polygons), key=lambda x: x[0])
    if osm.in_geometry(lon, lat, geometry):
        return {'latitude': round(lat, 6), 'longitude': round(lon, 6)}
    for polygon in polygons:
        for x, y in polygon[0]:
            # Move slightly toward the polygon centroid to avoid a boundary point.
            for fraction in (0.01, 0.05, 0.1):
                xx, yy = x + (lon - x) * fraction, y + (lat - y) * fraction
                if osm.in_geometry(xx, yy, geometry):
                    return {'latitude': round(yy, 6), 'longitude': round(xx, 6)}
    raise ValueError('No interior reference point found')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--pbf', required=True, type=Path)
    parser.add_argument('--boundaries', required=True, type=Path)
    parser.add_argument('--output', type=Path, default=ROOT / 'assets/data/tourathi_map_points.json')
    args = parser.parse_args()
    catalog = json.loads((ROOT / 'assets/data/jordan_osm_open_directory.json').read_text(encoding='utf-8'))['places']
    by_id = {p['id']: p for p in catalog}
    names = defaultdict(set)
    for p in catalog:
        for name in (p.get('name_en'), p.get('name_ar')):
            if normalize(name):
                names[normalize(name)].add(p['id'])
                # Catalog titles sometimes append an activity description.
                # Match the named venue before the separator as well.
                base = re.split(r'\s+[—–]\s+', name)[0].strip()
                if len(normalize(base)) >= 7:
                    names[normalize(base)].add(p['id'])
    explicit = {key.removeprefix('osm-').replace('-', '/'): pid
                for key, pid in osm.CURATED_IMAGE_BY_OSM_ID.items() if pid in by_id}
    explicit.update({key: pid for pid, key in REVIEWED_OSM_LINKS.items() if pid in by_id})
    for p in catalog:
        match = re.fullmatch(r'https?://(?:www\.)?openstreetmap\.org/(node|way)/(\d+)', p.get('source_url') or '')
        if match:
            explicit['/'.join(match.groups())] = p['id']
    features = json.loads(args.boundaries.read_text(encoding='utf-8'))['features']
    boundaries = [(f['properties']['shapeName'], f['geometry']) for f in features]
    matches = defaultdict(list)

    class Collector(osmium.SimpleHandler):
        def collect(self, obj, kind, lat, lon):
            key = f'{kind}/{obj.id}'
            tags = dict(obj.tags)
            candidates = set()
            for tag in ('name', 'name:en', 'name:ar'):
                candidates.update(names.get(normalize(tags.get(tag)), ()))
            if key in explicit:
                candidates.add(explicit[key])
            if not candidates:
                return
            if (not osm.osm_categories(tags) and key not in explicit and
                    not any(k in tags for k in ('shop', 'office', 'craft'))):
                return
            gov = osm.governorate_at(lon, lat, boundaries)
            for pid in candidates:
                if governorate(by_id[pid]['governorate']) != governorate(gov):
                    continue
                matches[pid].append({
                    'latitude': round(lat, 7), 'longitude': round(lon, 7),
                    'source_url': f'https://www.openstreetmap.org/{key}',
                    'precision': 'osm_node' if kind == 'node' else 'osm_way_vertex_mean',
                    'match': 'project_osm_link' if explicit.get(key) == pid else 'exact_name_and_governorate',
                    'osm_name': tags.get('name:en') or tags.get('name') or tags.get('name:ar'),
                })

        def node(self, obj):
            if obj.location.valid():
                self.collect(obj, 'node', obj.location.lat, obj.location.lon)

        def way(self, obj):
            key = f'way/{obj.id}'
            tags = dict(obj.tags)
            if key not in explicit and not any(normalize(tags.get(k)) in names for k in ('name', 'name:en', 'name:ar')):
                return
            points = [(n.lat, n.lon) for n in obj.nodes if n.location.valid()]
            if points:
                self.collect(obj, 'way', sum(p[0] for p in points) / len(points), sum(p[1] for p in points) / len(points))

    Collector().apply_file(str(args.pbf), locations=True, idx='flex_mem')
    output = {}
    for pid, candidates in matches.items():
        preferred = [c for c in candidates if c['match'] == 'project_osm_link'] or candidates
        first = preferred[0]
        if all(separation(first, other) <= 0.15 for other in preferred[1:]):
            output[pid] = first
    areas = {governorate(name): area_reference(geometry) for name, geometry in boundaries}
    result = {'places': dict(sorted(output.items())), 'governorate_areas': areas,
              'area_source': 'https://www.geoboundaries.org/api/current/gbOpen/JOR/ADM1/',
              'area_license': 'CC BY 2.5 Generic'}
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'{len(output)} matching OSM map references; {len(catalog) - len(output)} without a unique match')


if __name__ == '__main__':
    main()
