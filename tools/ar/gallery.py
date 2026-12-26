"""Pictures of every monument, and docs/ar/demo/gallery.html to look at them.

Three pictures each: what the visitor sees, the same view with only the parts found or measured at the site, and the whole building.
They are drawn from the app's own models with the app's own shaders. They are not photographs of the app on a phone.
Usage: python -X utf8 tools/ar/gallery.py [monument id ...]     without an id only the page is written again
"""
import html
import json
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'docs/ar/demo/gallery'
VIEWS = json.loads((Path(__file__).parent / 'gallery_views.json').read_text(encoding='utf8'))


def bounds(name):
    """Corners of the building itself, without the ground of the 3D viewer."""
    data = (ROOT / f'assets/ar/{name}/model.glb').read_bytes()
    size = struct.unpack('<I', data[12:16])[0]
    j, blob = json.loads(data[20:20 + size]), data[28 + size:]
    a = j['meshes'][0]['primitives'][0]['attributes']
    p = j['accessors'][a['POSITION']]

    def read(x, kind, width):
        v = j['bufferViews'][x['bufferView']]
        at, step = v.get('byteOffset', 0) + x.get('byteOffset', 0), v.get('byteStride', width)
        raw = np.frombuffer(blob, np.uint8, step * (x['count'] - 1) + width, at)
        return np.lib.stride_tricks.as_strided(raw, (x['count'], width), (step, 1)).copy().view(kind)
    points = read(p, np.float32, 12)
    if 'COLOR_0' in a:
        points = points[read(j['accessors'][a['COLOR_0']], np.uint8, 4)[:, 3] >= 80]
    return points.min(0), points.max(0)


def shoot(e):
    name = e['id']
    lo, hi = bounds(name)
    v = VIEWS.get(name, {})
    marks = e.get('calibration', {}).get('landmarks', [])
    far = e['viewing']['minMetres'] + .4 * (e['viewing']['maxMetres'] - e['viewing']['minMetres'])
    front = max([m['z'] for m in marks], default=hi[2])
    x = float(np.mean([m['x'] for m in marks])) if marks else 0
    y = float(np.mean([m['y'] for m in marks])) if marks else 0
    see = v.get('visitor') or f'{x},{y + 1.65},{front + far}>{x},{y + min(4, .3 * (hi[1] - y))},{min(m["z"] for m in marks) if marks else 0}'
    mid, r = (lo + hi) / 2, float(np.linalg.norm(hi - lo))
    all_ = v.get('whole') or f'{mid[0] + .62 * r},{hi[1] + .28 * r},{mid[2] + .68 * r}>{mid[0]},{mid[1]},{mid[2]}'
    with tempfile.TemporaryDirectory() as tmp:
        for i, (views, least, fov) in enumerate((((see,), .2, v.get('fov', 60)), ((see,), .8, v.get('fov', 60)), ((all_,), .2, 60))):
            if i == 1 and not e['model']['evidenceLevels']:
                continue                        # nothing is rebuilt there, so there is nothing to take away
            png = Path(tmp) / f'{i}.png'
            subprocess.run([sys.executable, '-X', 'utf8', str(Path(__file__).parent / 'preview.py'), name, str(png), *views, '--size', '800x520', '--min', str(least), '--fov', str(fov)], check=True)
            image = cv2.imread(str(png))
            cv2.imwrite(str(OUT / f"{name}-{('past', 'found', 'whole')[i]}.jpg"), image[:520, :800], [cv2.IMWRITE_JPEG_QUALITY, 84])


def page(items):
    t = lambda x: html.escape(x if isinstance(x, str) else x['en'])
    cards = []
    for e in items:
        n = e['id']
        if not (OUT / f'{n}-past.jpg').exists():
            continue
        way = 'Recognised by the camera, with marking as a fallback' if e['tracking'] == 'facade_recognition' and e.get('calibration', {}).get('landmarks') else \
            'Recognised by the camera' if e['tracking'] == 'facade_recognition' else 'The visitor marks points by hand'
        found = f'<figure><img loading="lazy" src="gallery/{n}-found.jpg" alt="Only the parts found at the site"><figcaption>Only what was found or measured at the site</figcaption></figure>' if (OUT / f'{n}-found.jpg').exists() else ''
        cards.append(f'''<article><h2>{t(e['name'])}</h2><p class="meta">{t(e['governorate'])} · {t(e['period'])}</p>
<div class="row"><figure><img loading="lazy" src="gallery/{n}-past.jpg" alt="Reconstruction of {t(e['name'])}"><figcaption>Reconstruction, from where the visitor stands</figcaption></figure>
{found}
<figure><img loading="lazy" src="gallery/{n}-whole.jpg" alt="The whole model"><figcaption>The whole model</figcaption></figure></div>
<p>{t(e['summary'])}</p><p class="note">{t(e['confidenceNote'])}</p><p class="meta">{way}</p></article>''')
    (OUT.parent / 'gallery.html').write_text(f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Tourathi AR: all monuments</title>
<style>body{{margin:0;font:16px/1.5 system-ui,sans-serif;background:#f7f2e8;color:#2c251c}}main{{max-width:1180px;margin:auto;padding:24px 16px}}h1{{font-size:28px;margin:0 0 4px}}h2{{font-size:20px;margin:0}}
article{{background:#fff;border:1px solid #e3d9c6;border-radius:10px;padding:16px;margin:18px 0}}.row{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:10px;margin:10px 0}}figure{{margin:0}}img{{width:100%;border-radius:6px;display:block}}
figcaption,.meta{{font-size:13px;color:#6b5f4d}}p{{margin:6px 0}}.note{{font-size:14px;color:#4c4336}}</style>
<main><h1>Tourathi AR: {len(cards)} monuments</h1><p>Computer pictures of the app's own 3D models. They are not photographs of the app on a phone, and no monument has been checked on site yet.</p>{''.join(cards)}</main></html>''', encoding='utf8', newline='\n')
    print(len(cards), 'monuments in the gallery')


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    items = json.loads((ROOT / 'assets/ar/catalog.json').read_text(encoding='utf8'))['experiences']
    for e in items:
        if e['id'] in sys.argv[1:]:
            shoot(e)
    page(items)
