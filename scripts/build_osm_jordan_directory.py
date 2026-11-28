"""Build a tourist-scope OpenStreetMap-derived Jordan place directory.

This output is intentionally separate from the curated Tourathi dataset because
OSM data is ODbL-licensed. Install osmium (`python -m pip install osmium`), then
run this script with network access; source extracts are cached in the OS temp
directory and are not copied into the repository.
"""
from __future__ import annotations

import collections
import json
import math
import re
import tempfile
import urllib.request
from datetime import date
from pathlib import Path

import osmium

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs' / 'research' / 'jordan_osm_candidates.json'
ASSET_OUT = ROOT / 'docs' / 'research' / 'jordan_osm_candidates_asset_preview.json'
CHECKED = date.today().isoformat()
PBF_URL = 'https://download.geofabrik.de/asia/jordan-latest.osm.pbf'
BOUNDARY_API = 'https://www.geoboundaries.org/api/current/gbOpen/JOR/ADM1/'
UA = 'TourathiResearch/1.0 (public dataset build; contact through project repository)'

ALLOWED_TAGS = {
    'amenity': {
        'restaurant', 'cafe', 'fast_food', 'food_court', 'ice_cream',
        'marketplace', 'theatre', 'cinema', 'arts_centre', 'nightclub',
        'events_venue', 'fountain',
    },
    'tourism': {
        'attraction', 'museum', 'viewpoint', 'zoo', 'aquarium', 'theme_park', 'water_park',
        'gallery', 'artwork', 'camp_site', 'caravan_site', 'picnic_site',
    },
    'historic': {
        'ruins', 'archaeological_site', 'yes', 'monument', 'castle', 'memorial',
        'tomb', 'building', 'city_gate', 'battlefield', 'church', 'city',
    },
    'leisure': {
        'park', 'nature_reserve', 'garden', 'marina', 'sports_centre', 'stadium',
        'golf_course', 'water_park', 'beach_resort', 'swimming_pool', 'ice_rink',
        'escape_game', 'amusement_arcade', 'fishing', 'track',
    },
    'natural': {
        'beach', 'cave_entrance', 'hot_spring', 'peak', 'waterfall', 'spring',
        'volcano', 'wood', 'cliff', 'rock', 'arch', 'water',
    },
    'shop': {
        'bakery', 'confectionery', 'tea', 'coffee', 'cheese', 'seafood',
        'art', 'antiques', 'craft', 'pottery',
    },
    'craft': {'handicraft', 'pottery', 'blacksmith'},
}
FOOD_AMENITIES = {'restaurant', 'cafe', 'fast_food', 'food_court', 'ice_cream'}
FOOD_SHOPS = {'bakery', 'confectionery', 'tea', 'coffee', 'cheese', 'seafood'}
ART_SHOPS = {'craft', 'art', 'antiques', 'pottery'}
CULTURAL_AMENITIES = {'marketplace', 'theatre', 'cinema', 'arts_centre', 'nightclub', 'events_venue'}
ACTIVITY_TOURISM = {'viewpoint', 'camp_site', 'caravan_site', 'picnic_site'}
# Match an existing, locally stored and attributed photo only to the exact
# mapped site it depicts. Unmatched rows deliberately retain no photo.
CURATED_IMAGE_BY_OSM_ID = {
    'osm-way-35200794': 'ajloun-castle',
    'osm-way-295183528': 'ajloun-forest-reserve',
    'osm-way-1056469265': 'ajloun-mar-elias',
    'osm-way-35200952': 'amman-citadel',
    'osm-node-3734455880': 'amman-darat-funun',
    'osm-way-179440338': 'amman-jordan-museum',
    'osm-way-608094627': 'amman-roman-theatre',
    'osm-way-758727658': 'jerash-cardo',
    'osm-node-3678876047': 'amman-qasr-al-abd',
    'osm-way-547928259': 'amman-royal-automobile-museum',
    'osm-way-93727476': 'aqaba-bird-observatory',
    'osm-way-106995824': 'aqaba-fort',
    'osm-way-696170481': 'balqa-abu-jaber-museum',
    'osm-node-10207916080': 'balqa-wadi-shuaib',
    'osm-way-769451030': 'irbid-pella',
    'osm-node-4788898321': 'irbid-umm-qais',
    'osm-way-468978209': 'irbid-yarmouk-reserve',
    'osm-way-350877997': 'karak-castle',
    'osm-node-546597034': 'maan-little-petra',
    'osm-way-424506592': 'maan-petra',
    'osm-node-5021313421': 'maan-wadi-rum',
    'osm-node-7107730068': 'madaba-mosaic-map',
    'osm-node-547993845': 'madaba-mount-nebo',
    'osm-way-48012532': 'madaba-mukawir',
    'osm-way-82908941': 'madaba-umm-ar-rasas',
    'osm-way-330177138': 'mafraq-dayr-al-kahf',
    'osm-way-1057951988': 'mafraq-umm-al-jimal',
    'osm-way-565964984': 'tafilah-dana',
    'osm-node-6782814888': 'tafilah-wadi-hasa',
    'osm-node-597303024': 'zarqa-qasr-amra',
    'osm-node-597297758': 'zarqa-qasr-azraq',
    'osm-way-981642437': 'zarqa-azraq-wetland',
    'osm-way-981642439': 'zarqa-shawmari',
}
GENERATED_IMAGE_BY_OSM_ID = {
    'osm-way-35200794': 'ajloun-castle-ai.webp',
    'osm-node-597303024': 'zarqa-qasr-amra-ai.webp',
    'osm-way-424506592': 'maan-petra-ai.webp',
    'osm-node-3734455880': 'amman-darat-funun-ai.webp',
    'osm-node-4788898321': 'irbid-umm-qais-ai.webp',
    'osm-way-608094627': 'amman-roman-theatre-ai.webp',
    'osm-way-35200952': 'amman-citadel-ai.webp',
    'osm-way-179440338': 'amman-jordan-museum-ai.webp',
    'osm-node-719144801': 'karak-bin-hammad-ai.webp',
    'osm-node-6336131592': 'aqaba-lawrence-face-ai.webp',
    'osm-node-1042541161': 'madaba-wadi-jadid-dolmens-ai.webp',
    'osm-way-1449540816': 'mafraq-qasr-burqu-ai.webp',
    'osm-node-802863434': 'balqa-ayn-um-butmah-ai.webp',
    'osm-node-606130361': 'karak-lots-cave-ai.webp',
    'osm-node-331570226': 'irbid-pella-ai.webp',
    'osm-node-548022979': 'aqaba-seven-pillars-ai.webp',
    'osm-node-534257935': 'madaba-dead-sea-panorama-ai.webp',
    'osm-node-548026041': 'aqaba-siq-al-khazali-ai.webp',
}
ADDRESS_TAGS = ('addr:housenumber', 'addr:street', 'addr:place', 'addr:suburb', 'addr:city', 'addr:postcode')
CONTACT_TAGS = ('phone', 'contact:phone', 'email', 'contact:email', 'website', 'contact:website',
                'contact:facebook', 'contact:instagram', 'contact:tiktok', 'contact:youtube')
VISITOR_TAGS = ('opening_hours', 'fee', 'charge', 'wheelchair', 'toilets', 'toilets:wheelchair',
                 'parking', 'outdoor_seating', 'takeaway', 'delivery', 'cuisine', 'operator', 'brand')


def fetch(url: str, destination: Path) -> None:
    if destination.exists() and destination.stat().st_size > 1000:
        return
    request = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(request, timeout=180) as response, destination.open('wb') as output:
        while chunk := response.read(1024 * 1024):
            output.write(chunk)


def in_ring(lon: float, lat: float, ring: list) -> bool:
    inside = False
    j = len(ring) - 1
    for i, (xi, yi, *_) in enumerate(ring):
        xj, yj, *_ = ring[j]
        if (yi > lat) != (yj > lat):
            crossing = (xj - xi) * (lat - yi) / ((yj - yi) or 1e-30) + xi
            if lon < crossing:
                inside = not inside
        j = i
    return inside


def in_geometry(lon: float, lat: float, geometry: dict) -> bool:
    polygons = geometry['coordinates'] if geometry['type'] == 'MultiPolygon' else [geometry['coordinates']]
    for polygon in polygons:
        if in_ring(lon, lat, polygon[0]) and not any(in_ring(lon, lat, hole) for hole in polygon[1:]):
            return True
    return False


def governorate_at(lon: float, lat: float, boundaries: list[tuple[str, dict]]) -> str | None:
    return next((canonical_governorate(name) for name, geometry in boundaries
                 if in_geometry(lon, lat, geometry)), None)


def canonical_governorate(name: str) -> str:
    # Use the spelling already used in the Tourathi-curated dataset.
    return 'Tafileh' if name.casefold() == 'tafilah' else name


def osm_categories(tags: dict) -> list[str]:
    categories = []
    for key, allowed in ALLOWED_TAGS.items():
        value = tags.get(key)
        if value and (value in allowed or '*' in allowed):
            categories.append(f'{key}:{value}')
    return categories


def record_type(tags: dict) -> str:
    if tags.get('amenity') in FOOD_AMENITIES or tags.get('shop') in FOOD_SHOPS:
        return 'restaurant'
    if tags.get('craft') or tags.get('shop') in ART_SHOPS or tags.get('amenity') in CULTURAL_AMENITIES:
        return 'experience'
    if tags.get('leisure') or tags.get('natural') or tags.get('tourism') in ACTIVITY_TOURISM:
        return 'activity'
    return 'place'


def clean_name(tags: dict, key: str) -> str | None:
    value = tags.get(key)
    if value:
        return value.strip() or None
    fallback = tags.get('name')
    if not fallback:
        return None
    # Only place a generic name in a language field when the script supports it.
    if key == 'name:ar' and re.search(r'[\u0600-\u06ff]', fallback):
        return fallback
    if key == 'name:en' and not re.search(r'[\u0600-\u06ff]', fallback):
        return fallback
    return None


def is_neighborhood_name(tags: dict) -> bool:
    names = ' '.join(tags.get(key, '') for key in ('name', 'name:en', 'name:ar'))
    if re.search(r'\bneighbou?rhood\b', names, flags=re.IGNORECASE):
        return True
    # Arabic labels for a residential quarter/neighborhood, matched as words.
    return bool(re.search(r'(?<!\S)(?:حي|الحي|حارة|الحارة)(?!\S)', names))


def address_from(tags: dict) -> str | None:
    if tags.get('addr:full'):
        return tags['addr:full']
    parts = [tags[k] for k in ADDRESS_TAGS if tags.get(k)]
    return ', '.join(dict.fromkeys(parts)) or None


def get_categories(tags: dict) -> list[str]:
    cats = osm_categories(tags)
    if tags.get('cuisine'):
        cats.extend('cuisine:' + item.strip() for item in tags['cuisine'].split(';') if item.strip())
    if tags.get('sport'):
        cats.extend('sport:' + item.strip() for item in tags['sport'].split(';') if item.strip())
    return cats


class Collector(osmium.SimpleHandler):
    def __init__(self, boundaries: list[tuple[str, dict]]) -> None:
        super().__init__()
        self.boundaries = boundaries
        self.records: list[dict] = []

    def add(self, obj, lon: float, lat: float, object_type: str) -> None:
        tags = {tag.k: tag.v for tag in obj.tags}
        if is_neighborhood_name(tags):
            return
        categories = osm_categories(tags)
        if not categories or not any(tags.get(k) for k in ('name', 'name:en', 'name:ar')):
            return
        governorate = governorate_at(lon, lat, self.boundaries)
        if not governorate:
            return
        object_id = f'{object_type}/{obj.id}'
        source_url = f'https://www.openstreetmap.org/{object_type}/{obj.id}'
        contact = {k: tags[k] for k in CONTACT_TAGS if tags.get(k)} or None
        opening = tags.get('opening_hours')
        fee = tags.get('fee') or tags.get('charge')
        visitor = {k: tags[k] for k in VISITOR_TAGS if tags.get(k)} or None
        locality = tags.get('addr:city') or tags.get('addr:town') or tags.get('addr:village') or tags.get('addr:suburb')
        name_en = clean_name(tags, 'name:en')
        name_ar = clean_name(tags, 'name:ar')
        if not name_en and not name_ar:
            return
        self.records.append({
            'id': 'osm-' + object_id.replace('/', '-'),
            'name_en': name_en,
            'name_ar': name_ar,
            'name_native': tags.get('name'),
            'record_type': record_type(tags),
            'categories': get_categories(tags),
            'governorate': governorate,
            'locality': locality,
            'address': address_from(tags),
            'coordinates': {'latitude': lat, 'longitude': lon, 'precision': 'OSM node or approximate way vertex mean',
                            'checked_on': CHECKED},
            'description': None,
            'visitor_activities': None,
            'opening_hours': {'text': opening, 'checked_on': CHECKED} if opening else None,
            'prices': None,
            'fee_note': fee,
            'visit_duration_minutes': None,
            'accessibility': {'wheelchair': tags.get('wheelchair'), 'accessible_toilet': tags.get('toilets:wheelchair')} if tags.get('wheelchair') or tags.get('toilets:wheelchair') else None,
            'facilities': {k: tags[k] for k in ('toilets', 'parking', 'outdoor_seating', 'takeaway', 'delivery') if tags.get(k)} or None,
            'contact': contact,
            'operator': tags.get('operator'),
            'booking_url': tags.get('booking') or tags.get('reservation'),
            'source_ids': ['openstreetmap'],
            'source_url': source_url,
            'osm_object': object_id,
            'source_tags': {k: tags[k] for k in ('amenity', 'tourism', 'historic', 'leisure', 'natural', 'shop', 'craft', 'place', 'cuisine', 'sport') if tags.get(k)},
            'data_quality': {'status': 'community_mapped_unverified',
                             'notes': ['OpenStreetMap is community-contributed. This record confirms a mapped object, not that the business/site is currently open or visitor-ready.',
                                       'Check opening hours, fees, access and current operation with the operator before relying on them.']},
            'license': 'ODbL-1.0',
        })

    def node(self, node) -> None:
        if node.location.valid():
            self.add(node, node.location.lon, node.location.lat, 'node')

    def way(self, way) -> None:
        points = [(node.lon, node.lat) for node in way.nodes if node.location.valid()]
        if points:
            # Approximate point for administrative assignment and map preview.
            self.add(way, sum(x for x, _ in points) / len(points), sum(y for _, y in points) / len(points), 'way')


def deduplicate(records: list[dict]) -> list[dict]:
    # Merge only exact-name, same-type objects within 20 metres, typically a
    # business POI node and its mapped building. Nearby branches stay separate.
    groups: dict[tuple, list[dict]] = collections.defaultdict(list)
    output: list[dict] = []
    for record in records:
        name = record.get('name_en') or record.get('name_ar') or record.get('name_native') or ''
        key = (record['governorate'], record['record_type'], re.sub(r'[^\w]+', '', name.casefold()))
        candidate = None
        for existing in groups[key]:
            a, b = existing['coordinates'], record['coordinates']
            dy = (a['latitude'] - b['latitude']) * 111_000
            dx = (a['longitude'] - b['longitude']) * 111_000 * math.cos(math.radians(a['latitude']))
            if math.hypot(dx, dy) <= 20:
                candidate = existing
                break
        if candidate is None:
            groups[key].append(record)
            output.append(record)
            continue
        candidate['duplicate_osm_objects'] = candidate.get('duplicate_osm_objects', [candidate['osm_object']]) + [record['osm_object']]
        candidate['source_urls'] = candidate.get('source_urls', [candidate['source_url']]) + [record['source_url']]
        candidate['categories'] = sorted(set(candidate['categories']) | set(record['categories']))
        for field in ('contact', 'opening_hours', 'fee_note', 'address', 'locality', 'accessibility', 'facilities', 'operator'):
            if not candidate.get(field) and record.get(field):
                candidate[field] = record[field]
    return output


def main() -> None:
    temp = Path(tempfile.gettempdir()) / 'tourathi_osm_research'
    temp.mkdir(parents=True, exist_ok=True)
    pbf_path = temp / 'jordan-latest.osm.pbf'
    meta_path = temp / 'geoBoundaries-JOR-ADM1-metadata.json'
    geo_path = temp / 'geoBoundaries-JOR-ADM1.geojson'
    fetch(PBF_URL, pbf_path)
    fetch(BOUNDARY_API, meta_path)
    metadata = json.loads(meta_path.read_text(encoding='utf-8'))
    fetch(metadata['gjDownloadURL'], geo_path)
    feature_collection = json.loads(geo_path.read_text(encoding='utf-8'))
    boundaries = [(feature['properties']['shapeName'], feature['geometry']) for feature in feature_collection['features']]
    collector = Collector(boundaries)
    collector.apply_file(str(pbf_path), locations=True, idx='flex_mem')
    records = deduplicate(collector.records)
    for record in records:
        image_id = CURATED_IMAGE_BY_OSM_ID.get(record['id'])
        if image_id:
            record['image_asset'] = f'assets/images/places/{image_id}.jpg'
            record['image_attribution_file'] = f'assets/images/places/{image_id}.source.json'
        generated_image = GENERATED_IMAGE_BY_OSM_ID.get(record['id'])
        if generated_image:
            record['image_asset'] = f'assets/images/places/{generated_image}'
            record['image_attribution_file'] = f"assets/images/places/{generated_image.removesuffix('.png')}.source.json"
            record['image_kind'] = 'ai_generated_illustrative'
            record['image_is_documentary_photo'] = False
    counts = collections.Counter(record['governorate'] for record in records)
    gov_names = sorted({canonical_governorate(name) for name, _ in boundaries})
    data = {
        'dataset_id': 'tourathi-jordan-osm-open-directory',
        'schema_version': '1.0.0',
        'generated_on': CHECKED,
        'record_count': len(records),
        'record_target_per_governorate': 300,
        'coverage_by_governorate': {name: {'records': counts[name], 'target': 300,
                                           'remaining_to_target': max(0, 300 - counts[name]),
                                           'target_met': counts[name] >= 300} for name in gov_names},
        'coverage_statement': 'Filtered OpenStreetMap tourist attractions, heritage sites, food venues, activities and cultural experiences. Standalone settlements, residential neighborhood labels, accommodation, generic worship buildings and everyday services are excluded. This is a community-mapped candidate directory, not an exhaustive or individually verified visitor guide. Verified licensed photos and explicitly marked AI-generated illustrative images are attached only where available.',
        'license': {'data': 'Open Database License 1.0 (ODbL-1.0)',
                    'attribution': '© OpenStreetMap contributors',
                    'attribution_url': 'https://www.openstreetmap.org/copyright',
                    'share_alike_note': 'Redistributed database extracts and substantial derivative databases must follow ODbL attribution and share-alike requirements.'},
        'sources': {
            'openstreetmap': {'url': PBF_URL, 'source_type': 'community_contributed_open_map',
                              'license': 'ODbL-1.0', 'checked_on': CHECKED,
                              'object_links': 'Each record includes a direct OpenStreetMap node/way link.'},
            'geoboundaries': {'url': metadata['gjDownloadURL'], 'source_type': 'administrative_boundary_dataset',
                              'license': metadata.get('boundaryLicense', 'CC BY 2.5'), 'checked_on': CHECKED,
                              'purpose': 'Administrative point-to-governorate assignment; boundary geometry is not embedded in the output.'},
        },
        'places': records,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    ASSET_OUT.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(data, ensure_ascii=False, indent=2) + '\n'
    OUT.write_text(serialized, encoding='utf-8')
    ASSET_OUT.write_text(serialized, encoding='utf-8')
    print(f'Wrote {OUT} and {ASSET_OUT}; raw={len(collector.records)} deduplicated={len(records)} governorates={len(gov_names)}')
    for name in gov_names:
        item = data['coverage_by_governorate'][name]
        print(f"{name}: {item['records']} / 300")


if __name__ == '__main__':
    main()
