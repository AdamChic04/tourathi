"""Builds assets/data/jordan_restaurants.json from an OpenStreetMap download.

    python scripts/build_restaurants.py overpass.json

overpass.json is the answer of an Overpass server to:
    [out:json];area["ISO3166-1"="JO"][admin_level=2]->.jo;
    nwr["amenity"~"^(restaurant|cafe|fast_food)$"]["name"](area.jo);out center tags;

Only what OpenStreetMap says is kept. Nothing is translated, guessed or rated.
"""
import collections
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
GIS = json.loads((ROOT / 'assets/data/jordan_gis.geojson').read_text(encoding='utf-8'))
AREAS = [(f['properties']['name'], f['geometry']['coordinates'][0]) for f in GIS['features'] if f['properties']['kind'] == 'governorate']
ARABIC = re.compile('[\u0600-\u06ff]')
LATIN = re.compile('[A-Za-z]')
# Stalls inside refugee camps were mapped for aid work, not for visitors.
CAMP = ('license:unhcr', 'survey:date', 'water_tank:quantity', 'restaurant:warm_meals', 'waste:disposal')


def inside(lon, lat, ring):
    hit = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        if (y1 > lat) != (y2 > lat) and lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1:
            hit = not hit
    return hit


def governorate(lon, lat):
    for name, ring in AREAS:
        if inside(lon, lat, ring):
            return name
    # The simplified border can miss a venue right on the coast or an edge.
    near = min((min((x - lon) ** 2 + (y - lat) ** 2 for x, y in ring), name) for name, ring in AREAS)
    return near[1] if near[0] < .03 ** 2 else None


def phone(value):
    for part in re.split('[;,/]', value or ''):
        digits = re.sub(r'[^\d+]', '', part)
        digits = re.sub(r'^00', '+', digits)
        digits = re.sub(r'^\+9620', '+962', digits)
        if digits.startswith('962'):
            digits = '+' + digits
        elif re.fullmatch(r'0[2-7]\d{7,8}', digits):
            digits = '+962' + digits[1:]
        if re.fullmatch(r'\+962(7\d{8}|[2-6]\d{7})', digits):
            return digits
    return None


def payment(t):
    """'cash' when cards are mapped as refused, 'card' when any card is accepted."""
    cards = [v for k, v in t.items() if re.match('payment:(cards|credit_cards|debit_cards|visa|mastercard)', k)]
    return 'card' if 'yes' in cards else 'cash' if 'no' in cards else None


def main(path):
    rows, seen = [], set()
    for e in json.loads(pathlib.Path(path).read_text(encoding='utf-8'))['elements']:
        t = e['tags']
        if any(k in t for k in CAMP) or any(k.split(':')[0] in ('disused', 'abandoned', 'closed', 'was') for k in t):
            continue
        name = t['name'].strip()
        en = t.get('name:en') or t.get('int_name') or (name if LATIN.search(name) and not ARABIC.search(name) else None)
        ar = t.get('name:ar') or (name if ARABIC.search(name) else None)
        if not (en or ar) or any(re.fullmatch(r'[A-Za-z]?\s?\d+', x or '') for x in (en, name)) or max(len(en or ''), len(ar or '')) < 2 or 'لا اسم' in name:
            continue
        lat, lon = (e.get('lat') or e['center']['lat']), (e.get('lon') or e['center']['lon'])
        area = governorate(lon, lat)
        if not area:
            continue
        key = ((en or ar).lower().strip(), round(lat, 3), round(lon, 3))
        if key in seen:
            continue
        seen.add(key)
        web = t.get('website') or t.get('contact:website') or ''
        row = {
            'id': f"{e['type']}/{e['id']}", 'en': en and en.strip(), 'ar': ar and ar.strip(), 'area': area,
            'lat': round(lat, 5), 'lon': round(lon, 5), 'kind': t['amenity'],
            'cuisine': [c.strip().lower() for c in re.split('[;,/]', t.get('cuisine', '')) if c.strip()][:4],
            'street': None if re.search(r'\w{4}\+\w{2}', t.get('addr:street', '')) else t.get('addr:street'), 'city': t.get('addr:city'),
            'phone': phone(t.get('phone') or t.get('contact:phone') or t.get('contact:mobile')),
            'web': web if web.startswith(('http://', 'https://')) else None,
            'hours': t.get('opening_hours'), 'chain': 'brand:wikidata' in t or None,
            'pay': payment(t),
            'veg': True if t.get('diet:vegetarian') in ('yes', 'only') else None,
        }
        rows.append({k: v for k, v in row.items() if v not in (None, '', [])})
    rows.sort(key=lambda r: (r['area'], r.get('chain', False), (r.get('en') or r['ar']).lower()))
    out = {
        'source': 'OpenStreetMap contributors', 'source_url': 'https://www.openstreetmap.org/copyright',
        'license': 'ODbL 1.0', 'downloaded_on': '2026-12-28', 'places': rows,
    }
    text = json.dumps(out, ensure_ascii=False, separators=(',', ':')).replace('{"id"', '\n{"id"')
    (ROOT / 'assets/data/jordan_restaurants.json').write_text(text + '\n', encoding='utf-8')
    print(len(rows), collections.Counter(r['area'] for r in rows), collections.Counter(r['kind'] for r in rows), sum('phone' in r for r in rows), sum('hours' in r for r in rows), len(text) // 1024, 'KB')


if __name__ == '__main__':
    main(sys.argv[1])
