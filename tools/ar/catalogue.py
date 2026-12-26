"""Puts a monument's texts from tools/ar/content/<id>.py into the app: catalogue and pubspec.

Text is written as ('English', 'Arabic'). Running it again replaces the entry, so edit the content file, not the catalogue.
Usage: python -X utf8 tools/ar/catalogue.py <id> [<id> ...] [--check]     --check changes nothing
"""
import json
import re
import runpy
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
CATALOG, PUBSPEC = ROOT / 'assets/ar/catalog.json', ROOT / 'pubspec.yaml'
DIGITS = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')


ORDINALS = [None, 'الأول', 'الثاني', 'الثالث', 'الرابع', 'الخامس', 'السادس', 'السابع', 'الثامن', 'التاسع', 'العاشر', 'الحادي عشر', 'الثاني عشر',
            'الثالث عشر', 'الرابع عشر', 'الخامس عشر', 'السادس عشر', 'السابع عشر', 'الثامن عشر', 'التاسع عشر', 'العشرون', 'الحادي والعشرون']


def arabic(text):
    """Written Arabic has its own digits and decimal mark, and names centuries with words: القرن السادس, not القرن 6."""
    text = text.translate(DIGITS)
    text = re.sub(r'(?<=[٠-٩])\.(?=[٠-٩])', '٫', text)
    alone = re.fullmatch(r'\s*القرن [٠-٩]+(?: م)?\s*', text) is not None

    def word(n):
        name = ORDINALS[int(n)]
        # In a sentence the century follows a preposition or another noun; alone, as a date, it does not.
        return name if alone else name.replace('العشرون', 'العشرين').replace('والعشرون', 'والعشرين')

    def replace(m):
        out = f"{m['lead']} {word(m['first'])}"
        if m['second']:
            # القرنان ٥–٦ names two centuries; after القرن a dash means "to"
            link = ' و' if m['lead'].startswith('القرنا') or m['lead'].startswith('القرني') else ' إلى '
            link = link if m['link'].strip() in ('–', '-') else m['link']
            out += link + word(m['second'])
        return out

    # "و" joins a second century only after the dual: in "القرن ٢ و١٨ عمودًا" the second number is something else.
    number = r'(?P<{}>1?[٠-٩]|[١٢][٠-٩])(?![٠-٩٫])'
    dual = rf"(?P<lead>القرن(?:ان|ين)) {number.format('first')}(?:(?P<link>[–-]| و){number.format('second')})?"
    single = rf"(?P<lead>القرن) {number.format('first')}(?:(?P<link>[–-]| أو أوائل | أو أواخر | أو | حتى | إلى ){number.format('second')})?"
    return re.sub(single, replace, re.sub(dual, replace, text))


def polished(value):
    """All Arabic texts of an entry, also those that were typed into the catalogue by hand."""
    if isinstance(value, dict):
        return {k: arabic(v) if k == 'ar' and isinstance(v, str) else polished(v) for k, v in value.items()}
    return [polished(v) for v in value] if isinstance(value, list) else value


def spread(value):
    """('English', 'Arabic') becomes {'en': ..., 'ar': ...}, everywhere."""
    if isinstance(value, tuple) and len(value) == 2 and all(isinstance(v, str) for v in value):
        assert any('\u0600' <= ch <= '\u06ff' for ch in value[1]) or value[1].strip('0123456789٠١٢٣٤٥٦٧٨٩–-/') == '', f'No Arabic: {value}'
        return {'en': value[0], 'ar': arabic(value[1])}
    if isinstance(value, dict):
        return {k: spread(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [spread(v) for v in value]
    return value


def entry(name):
    e = spread(runpy.run_path(str(ROOT / f'tools/ar/content/{name}.py'))['ENTRY'])
    out = {'id': name, **e, 'model': {'version': 1, 'format': 'glb', 'file': 'model.glb', 'evidenceLevels': True, 'metresPerUnit': 1, **e['model']},
           'package': {'location': f'assets/ar/{name}'}, 'published': True}
    names = {n['en']: n['note'] for n in out.pop('notes')}
    labels = {n['en']: {'en': n['en'], 'ar': n['ar']} for n in (spread({'x': k})['x'] for k in ENTRY_NOTES(name))}
    out['parts'] = [{**p, 'name': labels[p['name']], 'note': names[p['name']]} for p in out['parts']]
    unused = set(names) - {p['name']['en'] for p in out['parts']}
    assert not unused, f'Texts without a place: {unused}'
    return out


def ENTRY_NOTES(name):
    return [(n['en'], n['ar']) for n in runpy.run_path(str(ROOT / f'tools/ar/content/{name}.py'))['ENTRY']['notes']]


def vertices(name):
    """Positions and evidence levels of the detailed model."""
    raw = (ROOT / f'assets/ar/{name}/model.glb').read_bytes()
    size = int.from_bytes(raw[12:16], 'little')
    doc, blob = json.loads(raw[20:20 + size]), raw[28 + size:]
    where = doc['meshes'][0]['primitives'][0]['attributes']
    get = lambda key, kind, width: np.frombuffer(blob, kind, doc['accessors'][where[key]]['count'] * width, doc['bufferViews'][doc['accessors'][where[key]]['bufferView']]['byteOffset']).reshape(-1, width)
    return get('POSITION', '<f4', 3), get('COLOR_0', 'u1', 4)[:, 3]


def check(e):
    """Same rules as the Android tests: every surface has a text and every mark lies on real stone."""
    v, level = vertices(e['id'])
    left = v[level >= 80]
    for p in e['parts']:
        a = np.radians(p.get('turn', 0))
        dx, dz = left[:, 0] - p.get('x', 0), left[:, 2] - p.get('z', 0)
        u, w = dx * np.cos(a) + dz * np.sin(a), dz * np.cos(a) - dx * np.sin(a)
        x = np.abs(u)
        held = (left[:, 1] >= p['low']) & (left[:, 1] <= p['high']) & (x >= p.get('inner', 0)) & (x <= p.get('outer', 1000)) & \
            (w >= p.get('back', -1000)) & (w <= p.get('front', 1000)) & (u * p.get('side', 0) >= 0)
        print(f"  {p['name']['en']:28} {held.sum():6}")
        left = left[~held]
    if len(left):
        raise SystemExit(f"{e['id']}: {len(left)} vertices have no text, for example {np.round(left[::max(1, len(left) // 8)][:8], 2).tolist()}")
    real = v[(level == 255) | (level == 40)]
    for m in e.get('calibration', {}).get('landmarks', []):
        near = np.hypot(real[:, 0] - m['x'], real[:, 2] - m['z']).min()
        assert near <= m['radius'] * 1.5 + .03, f"{m['id']}: nearest real stone is {near:.2f} m away"


def certainty(measured, inferred, hypothetical):
    """The sentence that the app shows for a whole part. Same limits as Certainty.kt and app_demo_template.html."""
    whole = measured + inferred + hypothetical
    if whole <= 0:
        return 'worked out'
    if measured / whole > .6:
        return 'found'
    if hypothetical / whole > .5:
        return 'guess'
    return 'worked out' if measured / whole < .05 else 'partly found'


def evidence(e):
    """Shares of each part's surface that were measured, worked out and guessed, from the model that the page and the phone read."""
    raw = (ROOT / f"assets/ar/{e['id']}/model.glb").read_bytes()
    size = int.from_bytes(raw[12:16], 'little')
    doc, blob = json.loads(raw[20:20 + size]), raw[28 + size:]
    mesh = doc['meshes'][-1]['primitives'][0]
    if 'COLOR_0' not in mesh['attributes']:
        return {}

    def read(accessor, kind, width):
        a = doc['accessors'][accessor]
        view = doc['bufferViews'][a['bufferView']]
        start, step = view['byteOffset'], view.get('byteStride') or np.dtype(kind).itemsize * width
        rows = np.lib.stride_tricks.as_strided(np.frombuffer(blob, 'u1')[start:], (a['count'], np.dtype(kind).itemsize * width), (step, 1))
        return np.ascontiguousarray(rows).view(kind).reshape(-1, width)

    index = read(mesh['indices'], '<u4', 1).reshape(-1, 3)
    level = read(mesh['attributes']['COLOR_0'], 'u1', 4)[index[:, 0], 3]
    index, level = index[level >= 80], level[level >= 80]
    a, b, c = (read(mesh['attributes']['POSITION'], '<f4', 3)[index[:, i]].astype(float) for i in range(3))
    area, middle = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2, (a + b + c) / 3
    free, out = np.ones(len(middle), bool), {}
    for i, p in enumerate(e['parts']):
        t = np.radians(p.get('turn', 0))
        dx, dz = middle[:, 0] - p.get('x', 0), middle[:, 2] - p.get('z', 0)
        u, w = dx * np.cos(t) + dz * np.sin(t), dz * np.cos(t) - dx * np.sin(t)
        held = free & (middle[:, 1] >= p['low']) & (middle[:, 1] <= p['high']) & (np.abs(u) >= p.get('inner', 0)) & (np.abs(u) <= p.get('outer', 1000)) & \
            (w >= p.get('back', -1000)) & (w <= p.get('front', 1000)) & (u * p.get('side', 0) >= 0)
        free &= ~held
        out[i] = tuple(float(area[held & k].sum()) for k in (level > 229, (level >= 128) & (level <= 229), level < 128))
    return out


GROUND = re.compile(r'\b(foot|feet|floor|sill|platform|step|threshold|mosaic|border)\b|;', re.I)


def warnings(e):
    """Texts that would read wrongly in the app. Printed, not fatal: they are written by hand in the content files."""
    c = e.get('calibration') or {}
    marks = c.get('landmarks') or []
    if not marks:
        return []
    out = []
    for key, text in (('floorLandmark', 'level'), ('secondFloorLandmark', 'secondLevel')):
        if key not in c or text in c:
            continue
        foot = marks[c[key]]
        why = 'its name already says a foot, a floor or a platform' if GROUND.search(foot['name']['en']) else f"it lies {foot['y']:.1f} m above the ground" if foot['y'] > .3 else None
        if why:
            out.append(f"{e['id']}: calibration.{text} is missing. The app says 'where {foot['name']['en']} meets the ground', but {why}.")
    if c.get('marks') != 'edges':
        out += [f"{e['id']}: the app says 'the middle of {m['name']['en']}'. Set marks = 'edges' in calibration." for m in marks
                if re.search(r'\b(corner|side|edge)\b', m['name']['en'], re.I) and not re.match(r'the (corner |\w+ )?column\b', m['name']['en'], re.I)]
    return out


def main(names):
    if '--check' in names:                    # only check, change nothing
        found = []
        for name in names:
            if name != '--check':
                e = entry(name)
                check(e)
                for i, shares in evidence(e).items():
                    whole = sum(shares) or 1
                    print(f"  {e['parts'][i]['name']['en']:28} {certainty(*shares):12} measured {shares[0] / whole:4.0%}  worked out {shares[1] / whole:4.0%}  guessed {shares[2] / whole:4.0%}")
                found += warnings(e)
        return print('\n'.join(['Texts to correct:', *found]) if found else 'no problems found')
    data = json.loads(CATALOG.read_text(encoding='utf8'))
    pubspec = PUBSPEC.read_text(encoding='utf8')
    places = json.loads((ROOT / 'assets/data/tourathi_curated_destinations.json').read_text(encoding='utf8'))
    places = places if isinstance(places, list) else next(v for v in places.values() if isinstance(v, list))
    for name in names:
        e = entry(name)
        for place in (e['placeId'], *e.get('alsoAt', ())):
            assert any(p['id'] == place for p in places), f'Unknown destination {place}'
        assert (ROOT / f'assets/ar/{name}/model.glb').is_file(), 'Build the model first'
        check(e)
        items = data['experiences']
        at = next((i for i, x in enumerate(items) if x['id'] == name), None)
        if at is None:
            items.append(e)
        else:
            e['model']['version'] = items[at]['model']['version']
            items[at] = e
        line = f'    - assets/ar/{name}/\n'
        if line not in pubspec:
            last = [x for x in pubspec.splitlines(True) if x.startswith('    - assets/ar/')][-1]
            pubspec = pubspec.replace(last, last + line)
    data['experiences'] = [polished(e) for e in data['experiences']]
    CATALOG.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf8', newline='\n')
    PUBSPEC.write_text(pubspec, encoding='utf8', newline='')
    print(len(data['experiences']), 'monuments in the app')
    found = [w for e in data['experiences'] for w in warnings(e)]
    if found:
        print('\n'.join([f'{len(found)} texts to correct:', *found]))


if __name__ == '__main__':
    main(sys.argv[1:])
