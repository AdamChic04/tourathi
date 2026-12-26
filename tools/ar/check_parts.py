"""Lists surfaces without a part description, and marks that do not lie on standing stone. The same rules as CatalogueTest.kt, in seconds.

Usage: python -X utf8 tools/ar/check_parts.py [ids]
"""
import json
import struct
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2] / 'assets/ar'


def mesh(path):
    b = path.read_bytes()
    n = struct.unpack('<I', b[12:16])[0]
    d, start, attributes = json.loads(b[20:20 + n]), 28 + n, None
    attributes = d['meshes'][0]['primitives'][0]['attributes']

    def read(k):
        a = d['accessors'][k]
        v = d['bufferViews'][a['bufferView']]
        kind, width = np.dtype({5126: '<f4', 5121: 'u1', 5123: '<u2'}[a['componentType']]), {'VEC3': 3, 'VEC4': 4}[a['type']]
        size, at = kind.itemsize * width, start + v['byteOffset'] + a.get('byteOffset', 0)
        step = v.get('byteStride') or size
        raw = np.frombuffer(b, 'u1', (a['count'] - 1) * step + size, at)
        return np.lib.stride_tricks.as_strided(raw, (a['count'], size), (step, 1)).copy().view(kind).reshape(-1, width)
    return read(attributes['POSITION']), read(attributes['COLOR_0'])[:, 3] if 'COLOR_0' in attributes else None


def holds(p, v):
    x, z = v[:, 0] - p.get('x', 0), v[:, 2] - p.get('z', 0)
    t = np.radians(p.get('turn', 0))
    u, w = x * np.cos(t) + z * np.sin(t), z * np.cos(t) - x * np.sin(t)
    ok = (v[:, 1] >= p['low'] - .01) & (v[:, 1] <= p['high'] + .01) & (abs(u) >= p.get('inner', 0) - .01) & (abs(u) <= p.get('outer', 1e3) + .01)
    return ok & (w >= p.get('back', -1e3) - .01) & (w <= p.get('front', 1e3) + .01) & (u * p.get('side', 0) >= -.01)


def main():
    wrong = 0
    for e in json.loads((ROOT / 'catalog.json').read_text(encoding='utf8'))['experiences']:
        if sys.argv[1:] and e['id'] not in sys.argv[1:]:
            continue
        v, alpha = mesh(ROOT / e['id'] / 'model.glb')
        if alpha is None:
            continue
        building = v[alpha >= 80]
        left = building[~np.any([holds(p, building) for p in e['parts']], 0)]
        if len(left):
            wrong += 1
            print(f"{e['id']}: {len(left)} corners without a description, from {left.min(0).round(2)} to {left.max(0).round(2)}, for example {left[0].round(2)}")
        real = v[(alpha == 255) | (alpha == 40)]
        for m in e.get('calibration', {}).get('landmarks', []):
            near = np.hypot(real[:, 0] - m['x'], real[:, 2] - m['z']).min() if len(real) else 9
            if near > m['radius'] * 1.5 + .03:
                wrong += 1
                print(f"{e['id']}: mark {m['id']} is {near:.2f} m from the nearest standing stone")
    print(f'{wrong} problems')


main()
