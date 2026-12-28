"""Builds the road, cash machine, trail and road-access files from OpenStreetMap downloads.

    python scripts/build_travel_maps.py FOLDER

FOLDER holds Overpass answers: road.json (highways 15, 35 with fuel, rest areas and viewpoints
near them), money.json (banks and ATMs), trail_petra.json, trail_dana.json, trail_rum.json and
surf.json (every road within 350 m of the app's places). Only mapped facts are kept.
"""
import collections
import json
import math
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1] / 'assets/data'
SOURCE = {'source': 'OpenStreetMap contributors', 'source_url': 'https://www.openstreetmap.org/copyright', 'license': 'ODbL 1.0', 'downloaded_on': '2026-12-28'}
ARABIC = re.compile('[\u0600-\u06ff]')
KM = 111.32


def dist(a, b):
    return math.hypot((a[0] - b[0]) * KM, (a[1] - b[1]) * KM * math.cos(math.radians(a[0])))


def names(t):
    n = (t.get('name') or '').strip()
    en = t.get('name:en') or t.get('int_name') or (n if n and not ARABIC.search(n) else None)
    ar = t.get('name:ar') or (n if ARABIC.search(n) else None)
    clean = lambda v: re.sub(r'\s*\(m&h\)', '', v).strip() if v else None
    return {k: v for k, v in (('en', clean(en)), ('ar', clean(ar))) if v}


def where(e):
    b = e.get('bounds')
    c = e.get('center') or ({'lat': (b['minlat'] + b['maxlat']) / 2, 'lon': (b['minlon'] + b['maxlon']) / 2} if b else e)
    return round(c['lat'], 5), round(c['lon'], 5)


def slim(line, tolerance):
    if len(line) < 3:
        return line
    keep, todo = {0, len(line) - 1}, [(0, len(line) - 1)]
    while todo:
        a, b = todo.pop()
        far, at = 0, None
        (ay, ax), (by, bx) = line[a], line[b]
        dx, dy = bx - ax, by - ay
        n = dx * dx + dy * dy
        for i in range(a + 1, b):
            py, px = line[i]
            t = 0 if n == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / n))
            d = math.hypot(px - ax - t * dx, py - ay - t * dy)
            if d > far:
                far, at = d, i
        if far > tolerance:
            keep.add(at)
            todo += [(a, at), (at, b)]
    return [line[i] for i in sorted(keep)]


def write(name, data):
    text = json.dumps({**SOURCE, **data}, ensure_ascii=False, separators=(',', ':'))
    (ROOT / name).write_text(text + '\n', encoding='utf-8')
    print(name, len(text) // 1024, 'KB')


def load(folder, name):
    return json.loads((folder / f'{name}.json').read_text(encoding='utf-8'))['elements']


TOWNS = {
    '15': [('Queen Alia Airport', 'مطار الملكة علياء', 31.72, 35.99), ('Qatraneh', 'القطرانة', 31.24, 36.05), ('Al-Hasa', 'الحسا', 30.86, 35.98), ("Ma'an", 'معان', 30.19, 35.73), ('Ras an-Naqab', 'رأس النقب', 29.99, 35.48), ('Quweira', 'القويرة', 29.80, 35.31), ('Aqaba', 'العقبة', 29.55, 35.02)],
    '35': [('Madaba', 'مادبا', 31.716, 35.794), ('Dhiban and Wadi Mujib', 'ذيبان ووادي الموجب', 31.47, 35.785), ('Karak', 'الكرك', 31.18, 35.70), ('Tafilah', 'الطفيلة', 30.84, 35.60), ('Dana and Qadisiyah', 'ضانا والقادسية', 30.65, 35.62), ('Shobak', 'الشوبك', 30.52, 35.56), ('Wadi Musa (Petra)', 'وادي موسى (البتراء)', 30.32, 35.48)],
}
BOUNDS = {'15': (29.4, 31.75), '35': (30.2, 31.78)}


def roads(folder):
    data = load(folder, 'road')
    ways = [e for e in data if 'geometry' in e]
    spots = [e for e in data if 'geometry' not in e]
    out = []
    for ref, title, title_ar in (('15', 'Desert Highway', 'الطريق الصحراوي'), ('35', "King's Highway", 'طريق الملوك')):
        low, high = BOUNDS[ref]
        line = [(p['lat'], p['lon']) for w in ways if ref in w['tags'].get('ref', '').split(';') for p in w['geometry'] if low <= p['lat'] <= high]
        stops, taken = [], []
        for e in spots:
            t, at = e['tags'], where(e)
            kind = 'fuel' if t.get('amenity') == 'fuel' else 'rest' if t.get('highway') in ('rest_area', 'services') else 'view' if t.get('tourism') == 'viewpoint' else None
            if not kind or not low <= at[0] <= high:
                continue
            name = names(t)
            # Hotels and a zoo that someone tagged as a viewpoint.
            if kind == 'view' and re.search('فندق|حديقة|اسكان|[Rr]oof|باخرة|شاطئ', ' '.join(name.values())):
                continue
            if min(dist(at, p) for p in line) > (.4 if kind != 'view' else 1.5) or any(k == kind and dist(at, p) < .15 for k, p in taken):
                continue
            taken.append((kind, at))
            town = min(TOWNS[ref], key=lambda x: dist(at, x[2:]))
            stops.append({'kind': kind, **name, 'town': TOWNS[ref].index(town), 'lat': at[0], 'lon': at[1], **({'hours': t['opening_hours']} if 'opening_hours' in t else {})})
        stops.sort(key=lambda s: (s['town'], -s['lat']))
        out.append({'id': ref, 'en': title, 'ar': title_ar, 'towns': [{'en': a, 'ar': b, 'lat': c, 'lon': d} for a, b, c, d in TOWNS[ref]], 'stops': stops})
        print(title, collections.Counter(s['kind'] for s in stops))
    write('road_trips.json', {'roads': out})


def cash(folder):
    rows, taken = [], []
    for e in load(folder, 'money'):
        t = e['tags']
        if t['amenity'] == 'bank' and t.get('atm') != 'yes':
            continue
        at = where(e)
        name = names(t) or {k: v for k, v in (('en', t.get('operator:en') or t.get('operator') or t.get('brand')),) if v}
        if any(dist(at, p) < .02 for p in taken):
            continue
        taken.append(at)
        rows.append({**name, 'lat': at[0], 'lon': at[1]})
    rows.sort(key=lambda r: (r['lat'], r['lon']))
    print('atms', len(rows))
    write('cash_machines.json', {'places': rows})


AREAS = [('petra', 'Petra', 'البتراء', (30.29, 35.40, 30.375, 35.49)), ('dana', 'Dana and Feynan', 'ضانا وفينان', (30.60, 35.46, 30.72, 35.66)), ('rum', 'Wadi Rum', 'وادي رم', (29.46, 35.33, 29.68, 35.56))]


def trails(folder):
    out = []
    for key, en, ar, (s, w, n, e_) in AREAS:
        lines, points, seen = [], [], set()
        for e in load(folder, f'trail_{key}'):
            t = e['tags']
            if t.get('access') in ('private', 'no'):
                continue
            if 'geometry' in e and 'highway' in t:
                kind = {'path': 0, 'footway': 0, 'steps': 0, 'track': 1}.get(t['highway'], 2)
                line = slim([(p['lat'], p['lon']) for p in e['geometry'] if s <= p['lat'] <= n and w <= p['lon'] <= e_], .00004)
                if len(line) > 1:
                    lines.append([kind, [round(v, 5) for p in line for v in p]])
            else:
                name = names(t)
                kind = next((k for k in ('peak', 'spring', 'arch', 'viewpoint', 'camp_site', 'toilets', 'restaurant', 'cafe') if k in t.values()), 'site')
                if not name and kind != 'toilets':
                    continue
                at = where(e)
                if re.search('[\U0001F300-\U0001FAFF\u2600-\u27BF]', ' '.join(name.values())):
                    continue  # the "I love Petra" sign and the like
                label = (name.get('en') or name.get('ar') or kind).lower()
                if (label, round(at[0], 3), round(at[1], 3)) in seen or not (s <= at[0] <= n and w <= at[1] <= e_):
                    continue
                if t.get('tourism') in ('hotel', 'guest_house', 'hostel', 'apartment', 'museum') and key == 'petra' and at[1] > 35.468:
                    continue
                seen.add((label, round(at[0], 3), round(at[1], 3)))
                points.append({'kind': kind, **name, 'lat': at[0], 'lon': at[1]})
        out.append({'id': key, 'en': en, 'ar': ar, 'box': [s, w, n, e_], 'lines': lines, 'points': points})
        print(key, len(lines), len(points), collections.Counter(p['kind'] for p in points))
    write('trail_maps.json', {'areas': out})


PAVED = {'asphalt', 'paved', 'concrete', 'paving_stones', 'sett', 'concrete:plates', 'cobblestone'}
MAIN = {'motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'residential', 'motorway_link', 'trunk_link', 'primary_link', 'secondary_link', 'tertiary_link'}


def access(folder):
    points = json.loads((folder / 'pts.json').read_text())
    ways = [e for e in load(folder, 'surf') if 'geometry' in e]
    out = {}
    for pid, at in points.items():
        best = {}
        for w in ways:
            t = w['tags']
            if t.get('access') in ('no', 'private') or t.get('motor_vehicle') in ('no', 'private'):
                continue
            surface, road = t.get('surface'), t['highway']
            if road == 'track' and surface not in PAVED:
                kind = 'track'
            elif road in MAIN | {'service', 'unclassified', 'track'}:
                kind = 'paved' if surface in PAVED else 'rough' if surface else 'paved' if road in MAIN else 'unknown'
            else:
                continue
            line = [(p['lat'], p['lon']) for p in w['geometry']]
            near = min(dist(at, p) for p in line)
            for a, b in zip(line, line[1:]):
                near = min(near, *(dist(at, (a[0] + (b[0] - a[0]) * f / 6, a[1] + (b[1] - a[1]) * f / 6)) for f in range(1, 6)))
            if near <= .35:
                best[kind] = min(near, best.get(kind, 9))
        if 'paved' in best:
            out[pid] = {'road': 'paved', 'metres': round(best['paved'] * 1000 / 10) * 10}
        elif 'rough' in best or 'track' in best:
            out[pid] = {'road': 'rough', 'metres': round(min(best.get('rough', 9), best.get('track', 9)) * 1000 / 10) * 10}
    print('access', len(points), collections.Counter(v['road'] for v in out.values()), [p for p, v in out.items() if v['road'] == 'rough'], [p for p in points if p not in out])
    write('place_access.json', {'places': out})


if __name__ == '__main__':
    folder = pathlib.Path(sys.argv[1])
    roads(folder)
    cash(folder)
    trails(folder)
    access(folder)
