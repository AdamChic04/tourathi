"""Turns a photo matched to a model (simulation_poses.json) into the settings of the simulation page.

The marks are the model's own marking points, projected into the photo, so they can't be put in a more flattering place.
Texts for each monument are in simulation_texts.py.
"""
import json
import struct
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
POSES = Path(__file__).with_name('simulation_poses.json')
W, SCREEN = 1280, (372, 826)                 # the photo's width in scene units; the screen on which views are chosen


def vertices(model):
    raw = (ROOT / 'assets/ar' / model / 'model.glb').read_bytes()
    size = struct.unpack_from('<I', raw, 12)[0]
    doc, base = json.loads(raw[20:20 + size]), 28 + size
    a = doc['accessors'][doc['meshes'][0]['primitives'][0]['attributes']['POSITION']]
    v = doc['bufferViews'][a['bufferView']]
    step = v.get('byteStride', 12)
    data = np.frombuffer(raw, np.uint8, a['count'] * step - (step - 12), base + v['byteOffset'])
    return np.stack([np.frombuffer(np.lib.stride_tricks.as_strided(data[k * 4:], (a['count'], 4), (step, 1)).tobytes(), '<f4') for k in range(3)], 1).astype(float)


def project(pose, points):
    """Pixels in the 1280-wide photo, and the distance in front of the camera."""
    m = np.array(pose['view']).reshape(4, 4).T
    c = np.c_[np.atleast_2d(np.array(points, float)), np.ones(len(np.atleast_2d(points)))] @ m.T
    z = -c[:, 2]
    with np.errstate(divide='ignore', invalid='ignore'):
        return np.stack([W / 2 + pose['focal'] * c[:, 0] / z, pose['height'] / 2 - pose['focal'] * c[:, 1] / z], 1), z


def framing(pose, monument, part):
    v = vertices(monument['id'])
    p, z = project(pose, v)
    p = p[z > .5]
    h = pose['height']
    # The building as it shows in the photo's width; a few stray corners don't decide.
    seen = p[(p[:, 0] > -40) & (p[:, 0] < W + 40)]
    left, right = (max(0, np.percentile(seen[:, 0], 1)), min(W, np.percentile(seen[:, 0], 99)))
    top, bottom = np.percentile(seen[:, 1], .2), min(h, np.percentile(seen[:, 1], 99))
    sky = int(np.ceil(max(0, 90 - max(top, -1700))))     # room for all of it, even where the view starts lower
    top = max(top, -1000)
    left, right, top, bottom = [*(pose.get('frame') or []), *[left, right, top, bottom][len(pose.get('frame') or []):]]
    scale = float(np.clip(min(SCREEN[0] / (right - left) / 1.06, 500 / (bottom - top)), .3, .75))
    if pose.get('indoor'):                    # stay close, so that little has to be added above the photo
        scale = max(scale, .56)
    x = float(np.clip((left + right) / 2 - SCREEN[0] / 2 / scale, 0, max(0, W - SCREEN[0] / scale)))
    y = (top + bottom) / 2 - 370 / scale
    lowest = h - 610 / scale                  # the lower edge of the photo just behind the lower panel
    y = lowest if pose.get('indoor') else min(y, lowest)
    low, high = float(v[:, 1].min()), float(v[:, 1].max())
    out = {
        'height': h, 'sky': sky, 'scale': round(scale, 3), 'focal': pose['focal'], 'camera': pose['camera'], 'view': pose['view'], 'sun': pose['sun'],
        'whole': [round(x), round(y)], 'low': round(low - .2, 2), 'rise': round(high - low + 1.5, 2),
        'part': [next(i for i, q in enumerate(monument['parts']) if q['name']['en'] == part[0]), part[1]] if part else [0, 1],
    }
    side = 110 if x < W - SCREEN[0] / scale - 60 else -110
    out['start'] = [round(x + 2 * side), round(y + 90)]
    out['first'] = [round(x + side), round(y + 60)]
    for key in ('clouds', 'indoor', 'fade', 'top', 'min'):
        if pose.get(key):
            out[key] = pose[key]
    marks = monument.get('calibration', {}).get('landmarks', [])
    if marks and all(pose.get('landmarks_visible', [False])):
        foot, foot_z = project(pose, [[m['x'], m['y'], m['z']] for m in marks])
        height = pose.get('markHeight', 1.2)                 # one height, or one for each mark
        height = height if isinstance(height, list) else [height] * len(marks)
        up, _ = project(pose, [[m['x'], m['y'] + h, m['z']] for m, h in zip(marks, height)])
        first = monument['calibration'].get('floorLandmark', 0)
        out |= {'columns': [round(float(q), 1) for q in up[:, 0]], 'mark': [round(float(q)) for q in up[:, 1]], 'floor': round(float(foot[first, 1]), 1),
                'close': True, 'markScale': .88}
        nearest = float(foot_z.min())
        if nearest * 1.0 > 28 and not pose.get('close', True):
            out['close'] = False
    return out
