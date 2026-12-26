"""Can every mark that the visitor sets be seen in the photo of the simulation? Compares its distance with the standing parts of the model.

Usage: python -X utf8 tools/ar/check_marks.py [ids]     prints one line per photo with a mark that is hidden or outside
"""
import json
import sys

import numpy as np

import simulation_match as match
from simulation_sites import POSES, ROOT, project

catalogue = {e['id']: e for e in json.loads((ROOT / 'assets/ar/catalog.json').read_text(encoding='utf8'))['experiences']}
for pose in json.loads(POSES.read_text(encoding='utf8')):
    if sys.argv[1:] and pose['id'] not in sys.argv[1:]:
        continue
    marks = catalogue[pose['id']].get('calibration', {}).get('landmarks', [])
    if not marks:
        continue
    high = pose.get('markHeight', 1.2)
    high = high if isinstance(high, list) else [high] * len(marks)
    places = [[m['x'], m['y'] + h, m['z']] for m, h in zip(marks, high)]
    p, z = project(pose, places)
    V, F, _ = match.pe.glb(pose['id'])                     # measured parts only
    depth, _ = match.pe.raster(V, F, np.array(pose['view'], float).reshape(4, 4).T, pose['focal'], 640, pose['height'] / 2, 1280, round(pose['height']))
    out = []
    for m, (x, y), far in zip(marks, p, z):
        r = m.get('radius', 0) + .35
        if not (0 <= x < 1280 and 0 <= y < pose['height']) or far <= 0:
            out.append(m['id'] + ' outside')
            continue
        w = depth[max(0, int(y) - 3):int(y) + 4, max(0, int(x) - 3):int(x) + 4]
        near = np.nanmedian(np.where(np.isfinite(w), w, far)) if w.size else far
        if near < far - r - .3:
            out.append(f"{m['id']} behind something {far - near:.1f} m nearer")
    shown = pose.get('landmarks_visible', [False])
    on = all(shown)
    if on and (out or len(shown) != len(marks)) or not on and not out:
        print(f"{pose['id']:42} step {'shown' if on else 'not shown'}, {len(marks)} marks, {len(shown)} looked at:", '; '.join(out) or 'all seen')
