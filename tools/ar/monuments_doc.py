"""Write docs/ar/MONUMENTS.md: one section for every monument, taken from the app's own catalogue so it cannot drift.
Usage: python -X utf8 tools/ar/monuments_doc.py
"""
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NOTES = {  # research note, where its name differs from the monument's
    'irbid-gadara-octagonal-church': 'irbid-gadara-octagonal-church', 'madaba-mount-nebo-basilica': 'madaba-mount-nebo-basilica',
    'amman-qasr-al-abd': 'amman-qasr-al-abd', 'amman-roman-theatre-stage': 'amman-roman-theatre-stage-building', 'ajloun-castle': 'ajloun-castle-ayyubid-phases',
    'ajloun-mar-elias-church': 'ajloun-mar-elias-great-church', 'karak-castle-reception-hall': 'karak-castle-palace-reception-hall',
    'maan-shobak-reception-hall': 'maan-shobak-ayyubid-palace-hall', 'maan-jabal-haroun-church': 'maan-jabal-harun-monastery-church',
    'madaba-umm-ar-rasas-st-stephen': 'amman-umm-ar-rasas-st-stephen'}
SCRIPTS = {'petra-great-temple': 'build_great_temple', 'petra-treasury': 'build_treasury', 'amman-temple-of-hercules': 'build_amman_hercules'}


def triangles(name):
    data = (ROOT / f'assets/ar/{name}/model.glb').read_bytes()
    j = json.loads(data[20:20 + struct.unpack('<I', data[12:16])[0]])
    return [j['accessors'][m['primitives'][0]['indices']]['count'] // 3 for m in j['meshes']]


def tracking(e):
    recognised = 'landmarksFile' in e.get('calibration', {}) or e['tracking'] == 'facade_recognition'
    marks = [m for m in e.get('calibration', {}).get('landmarks', [])]
    if recognised and marks:
        return 'Camera recognition, with marking as a fallback'
    return 'Camera recognition' if recognised else 'The visitor marks points by hand'


def main():
    items = json.loads((ROOT / 'assets/ar/catalog.json').read_text(encoding='utf8'))['experiences']
    out = ['# The monuments', '', f'{len(items)} reconstructions ship with the app. This page is written by `tools/ar/monuments_doc.py` from `assets/ar/catalog.json`. '
           'Pictures: [gallery](demo/gallery.html). No monument has been checked on a phone or on site.', '',
           '| Monument | Governorate | Destination | How it is aligned | Distance | Triangles (light version) | Download |', '|---|---|---|---|---|---|---|']
    for e in items:
        t = triangles(e['id'])
        size = sum(f.stat().st_size for f in (ROOT / f"assets/ar/{e['id']}").iterdir()) / 1e6
        places = ', '.join(f'`{p}`' for p in (e['placeId'], *e.get('alsoAt', ())))
        v = e['viewing']
        out.append(f"| [{e['name']['en']}](#{e['id']}) | {e['governorate']} | {places} | {tracking(e)} | {v['minMetres']}–{v['maxMetres']} m | {t[0]:,}{f' ({t[1]:,})' if len(t) > 1 else ''} | {size:.1f} MB |")
    for e in items:
        n = e['id']
        script = SCRIPTS.get(n, 'build_' + n.replace('-', '_'))
        assert (ROOT / f'tools/ar/{script}.py').exists(), script
        note = NOTES.get(n, n)
        note = f'[research note](research/{note}.md), ' if (ROOT / f'docs/ar/research/{note}.md').exists() else '[evidence](RECONSTRUCTION_EVIDENCE.md), '
        out += ['', f'<a id="{n}"></a>', f"## {e['name']['en']}", '', f"{e['summary']['en']}", '',
                f"- **Evidence ({e['confidence']}):** {e['confidenceNote']['en']}",
                f"- **Where to stand:** {e['viewing']['hint']['en']}",
                f"- **Position:** {e['latitude']}, {e['longitude']}, {'direction of the front not recorded' if e.get('facadeBearing') is None else 'front facing %s°' % e['facadeBearing']}. {e['coordinateSource'] if isinstance(e['coordinateSource'], str) else e['coordinateSource'].get('en', '')}",
                f'- **Files:** `assets/ar/{n}/`, `tools/ar/{script}.py`, {note.rstrip(", ")}',
                '- **Sources:** ' + '; '.join(f"[{s['title'] if isinstance(s['title'], str) else s['title']['en']}]({s['url']})" if s.get('url') else str(s.get('title')) for s in e['sources'])]
    (ROOT / 'docs/ar/MONUMENTS.md').write_text('\n'.join(out) + '\n', encoding='utf8', newline='\n')
    print(len(items), 'monuments')


if __name__ == '__main__':
    main()
