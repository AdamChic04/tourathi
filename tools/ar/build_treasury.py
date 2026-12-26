"""Build the Treasury facade: a published 3D scan covered with a real photograph and a hypothetical, light colouring.

Input, in tools/ar/treasury/:
  scan.glb    the scan (ThomasNicodeme Studio design 3D, CC BY 4.0), a relief drawn on the grid of an earlier picture
  photo.webp  the facade cut out of "Al Khazneh 2025.jpg" by Wikimedia user ほっきー, CC0
  camera.json where that photograph was taken from, in the frame of the scan
  paint.webp  the earlier AI-assisted picture; only the places of its red and blue paint are used
Output: assets/ar/petra-treasury/{model.glb, texture.webp}. landmarks.json (recognition) is not written here, but it lies on the corrected
shape: whoever changes straighten() must move its points too. See docs/ar/research/petra-treasury.md.
The scan was drawn from pictures and is bent: its lower columns are 6% too tall. The photograph corrects its width and height (0.3 m
on average, at most 1.2 m), the depth stays. The torn edge is cut to a clean outline and gets a side, holes along it are filled smoothly.
Rights and evidence: docs/ar/RECONSTRUCTION_EVIDENCE.md and docs/ar/research/petra-treasury.md.
Usage: python -X utf8 tools/ar/build_treasury.py
"""
import json
import struct
from pathlib import Path

import cv2
import numpy as np
from scipy import ndimage

HERE = Path(__file__).resolve().parent
IN, OUT = HERE / 'treasury', HERE.parents[1] / 'assets' / 'ar' / 'petra-treasury'
PICTURE = 1535, 1024                 # size of the earlier picture; all outline points are in its pixels
FRAME = 340, 130, 1000, 960          # part of it that shows the facade
SHARP = 2                            # pixels of the new texture for each of its pixels
BASE = -18.00                        # ground line in metres
SKIRT = .9                           # depth of the side
# The outline along the edges of the carving, clockwise from the lower left; the ground line is worked out from the scan.
OUTLINE = [(362, 930), (402, 632), (395, 588), (397, 560), (428, 548), (434, 512), (455, 372), (417, 328), (417, 306), (536, 212), (572, 212),
           (600, 262), (650, 262), (668, 178), (686, 166), (708, 168), (728, 200), (742, 250), (764, 246), (757, 190), (757, 160), (806, 158),
           (836, 178), (905, 176), (944, 190), (948, 222), (926, 282), (930, 444), (932, 492), (956, 506), (958, 534), (942, 572), (946, 632),
           (967, 930)]
# Camera of the photograph in the frame of the scan, from 22 stone corners matched by hand (focal length for a picture 2560 px wide).
FOCAL, MIDDLE = 2963.482, (1280, 960)
PHOTO_BOX, PHOTO_SCALE = (900, 0), 1.6      # where photo.webp lies in that picture


def read_scan():
    raw = (IN / 'scan.glb').read_bytes()
    size = struct.unpack_from('<I', raw, 12)[0]
    doc, blob = json.loads(raw[20:20 + size]), raw[28 + size:]
    get = lambda i, n: np.frombuffer(blob, '<f4', doc['accessors'][i]['count'] * n, doc['bufferViews'][i]['byteOffset']).reshape(-1, n).astype(float)
    return get(0, 3), get(1, 2) * PICTURE


class Scan:
    """The scan as a depth picture: every pixel of the earlier picture has one point in the world."""

    def __init__(self):
        points, pixels = read_scan()
        rows = []
        for p, (u, v) in zip(points[::6], pixels[::6]):
            q = np.append(p, 1)
            rows += [np.r_[q, 0 * q, -u * q], np.r_[0 * q, q, -v * q]]
        self.camera = np.linalg.svd(np.array(rows))[2][-1].reshape(3, 4)
        eye = np.linalg.svd(self.camera)[2][-1]
        self.eye, self.corner = eye[:3] / eye[3], pixels.min(0)
        self.step = (pixels.max(0) - self.corner) / (128, 168)
        i, j = np.rint((pixels - self.corner) / self.step).astype(int).T
        depth = np.full((169, 129), np.nan)
        depth[j, i] = points[:, 2]
        hole = np.isnan(depth)
        near = ndimage.distance_transform_edt(hole, return_distances=False, return_indices=True)
        smooth = depth[tuple(near)]
        for _ in range(400):
            smooth = np.where(hole, ndimage.uniform_filter(smooth, 3, mode='nearest'), depth)
        self.depth = smooth

    def world(self, x, y):
        x, y = np.ravel(x).astype(float), np.ravel(y).astype(float)
        z = ndimage.map_coordinates(self.depth, [(y - self.corner[1]) / self.step[1], (x - self.corner[0]) / self.step[0]], order=1, mode='nearest')
        ray = np.linalg.solve(self.camera[:, :3], np.array([x, y, np.ones(len(x))])).T
        return self.eye + ray * ((z - self.eye[2]) / ray[:, 2])[:, None]


def stone(scan, paint):
    """The photograph laid into the frame of the earlier picture: through the scan first, then nudged until the carving fits."""
    photo = cv2.cvtColor(cv2.imdecode(np.fromfile(IN / 'photo.webp', np.uint8), 1), cv2.COLOR_BGR2RGB)
    view = np.array(json.loads((IN / 'camera.json').read_text())).reshape(4, 4).T
    x0, y0, x1, y1 = FRAME
    y, x = np.mgrid[y0:y1, x0:x1]
    seen = scan.world(x, y) @ view[:3, :3].T + view[:3, 3]
    where = np.c_[MIDDLE[0] - FOCAL * seen[:, 0] / seen[:, 2], MIDDLE[1] + FOCAL * seen[:, 1] / seen[:, 2]]
    where = ((where - PHOTO_BOX) * PHOTO_SCALE).reshape(y1 - y0, x1 - x0, 2).astype(np.float32)
    grey = lambda im: cv2.createCLAHE(3, (8, 8)).apply(cv2.cvtColor(im, cv2.COLOR_RGB2GRAY))
    target = grey(paint)
    slope = lambda im: np.hypot(cv2.Sobel(im, cv2.CV_32F, 1, 0), cv2.Sobel(im, cv2.CV_32F, 0, 1))
    gy, gx = np.mgrid[0:y1 - y0, 0:x1 - x0].astype(np.float32)
    soft = cv2.GaussianBlur(photo, (0, 0), .8)
    u, v = gx / gx.max() * 2 - 1, gy / gy.max() * 2 - 1
    terms = np.stack([u ** i * v ** j for i in range(6) for j in range(6 - i)], -1)
    for turn_ in range(6):
        now = grey(cv2.remap(soft, where, None, cv2.INTER_LINEAR))
        flow = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
        flow.setFinestScale(1)
        shift = flow.calc(target, now, None)
        trust = np.sqrt(np.minimum(cv2.GaussianBlur(slope(target), (0, 0), 1.5), cv2.GaussianBlur(slope(now), (0, 0), 1.5)))
        if turn_ < 4:                # one smooth bend for the whole picture, so that straight edges stay straight
            pick = np.s_[::3, ::3]
            A, B, w = terms[pick].reshape(-1, terms.shape[-1]), shift[pick].reshape(-1, 2), trust[pick].reshape(-1)
            weight = w
            for _ in range(12):
                fit = np.linalg.lstsq(A * weight[:, None], B * weight[:, None], rcond=None)[0]
                weight = w / (1 + (np.linalg.norm(A @ fit - B, axis=1) / 1.5) ** 2)
            shift = (terms @ fit).astype(np.float32)
        else:                        # then a small local correction, along edges only
            shift = np.clip(shift, -4, 4)
            shift = np.dstack([cv2.GaussianBlur(shift[..., k] * trust ** 2, (0, 0), 14) / cv2.GaussianBlur(trust ** 2 + 1, (0, 0), 14) for k in (0, 1)])
        where = cv2.remap(where, gx + shift[..., 0], gy + shift[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    big = cv2.resize(where, None, fx=SHARP, fy=SHARP, interpolation=cv2.INTER_CUBIC)
    return cv2.remap(photo, big, None, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), where / PHOTO_SCALE + PHOTO_BOX


def straighten(scan, seen, shape):
    """How far every point of the scan has to move sideways and up so that it lies where the photograph shows it, in metres."""
    x0, y0, x1, y1 = FRAME
    view = np.array(json.loads((IN / 'camera.json').read_text())).reshape(4, 4).T
    eye = -view[:3, :3].T @ view[:3, 3]
    y, x = np.mgrid[y0:y1, x0:x1]
    place = scan.world(x, y)
    ray = np.c_[(seen[..., 0].ravel() - MIDDLE[0]) / FOCAL, (MIDDLE[1] - seen[..., 1].ravel()) / FOCAL, -np.ones(x.size)] @ view[:3, :3]
    move = (eye + ray * ((place[:, 2] - eye[2]) / ray[:, 2])[:, None] - place)[:, :2].reshape(y1 - y0, x1 - x0, 2)
    inside = np.zeros(x.shape, np.float32)
    cv2.fillPoly(inside, [np.rint(np.array(shape) - (x0, y0)).astype(int)], 1)
    inside = cv2.erode(inside, np.ones((9, 9))) + 1e-6
    blur = lambda v: cv2.GaussianBlur(v.astype(np.float64), (0, 0), 10)
    move = np.dstack([blur(move[..., k] * inside) / blur(inside) for k in (0, 1)])

    def at(x, y):
        where = [np.clip(np.asarray(y, float) - y0, 0, y1 - y0 - 1), np.clip(np.asarray(x, float) - x0, 0, x1 - x0 - 1)]
        return np.stack([ndimage.map_coordinates(move[..., k], where, order=1) for k in (0, 1)], 1)
    return at


def colour(photo, paint):
    """Red and blue where the earlier picture has them, half as strong; its gold becomes pale plaster. All of it is a guess."""
    paint = cv2.resize(paint, photo.shape[1::-1], interpolation=cv2.INTER_CUBIC)
    lab = lambda im: cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
    a, b = lab(photo), lab(paint)
    soft = lambda v, lo, hi: np.clip((v - lo) / (hi - lo), 0, 1)
    blue = soft(18 - b[..., 2], 4, 22) * soft(b[..., 0], 14, 26)
    red = soft(b[..., 1] - .72 * b[..., 2], 6, 15) * soft(b[..., 1], 20, 28) * soft(b[..., 0], 16, 26)
    gold = soft(b[..., 2] - b[..., 1], 14, 30) * soft(b[..., 2], 30, 42)
    out = a.copy()
    for mask, tone, strength in ((gold, (84, 4, 18), .55), (red, (44, 38, 24), .7), (blue, (46, -3, -18), .7)):
        mask = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 1.6)[..., None] * strength
        light = a[..., :1] + (tone[0] - 62) * .55                   # keeps the carving's own light and shade
        out = out * (1 - mask) + np.dstack([light, np.full_like(light, tone[1]), np.full_like(light, tone[2])]) * mask
    return np.clip(cv2.cvtColor(out.astype(np.float32), cv2.COLOR_LAB2RGB) * 255 + .5, 0, 255).astype(np.uint8)


def outline(scan):
    """The drawn outline, closed below by the line where the scan reaches the ground."""
    left, right = OUTLINE[0][0], OUTLINE[-1][0]
    ground = []
    for x in np.linspace(right, left, 100):
        y = np.arange(840, 945, .25)
        height = scan.world(np.full(len(y), x), y)[:, 1]
        ground.append((x, y[np.argmax(height < BASE)] if (height < BASE).any() else y[-1]))
    return OUTLINE[1:-1] + ground


def cut(shape, x0, y0, x1, y1):
    """The part of the outline's inside that lies in one cell of the grid."""
    for axis, limit, sign in ((0, x0, 1), (0, x1, -1), (1, y0, 1), (1, y1, -1)):
        out = []
        for p, q in zip(shape, shape[1:] + shape[:1]):
            a, b = (p[axis] - limit) * sign, (q[axis] - limit) * sign
            if a >= 0:
                out.append(p)
            if (a > 0 and b < 0) or (a < 0 and b > 0):
                t = a / (a - b)
                m = [p[k] + t * (q[k] - p[k]) for k in (0, 1)]
                m[axis] = limit
                out.append(tuple(m))
        shape = out
        if not shape:
            return []
    clean = []
    for p in ((round(x, 3), round(y, 3)) for x, y in shape):
        if not clean or p != clean[-1]:
            clean.append(p)
    return clean[:-1] if len(clean) > 1 and clean[0] == clean[-1] else clean


def turn(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def ears(p):
    """Triangles of a small polygon, all facing the visitor."""
    if sum(turn((0, 0), a, b) for a, b in zip(p, p[1:] + p[:1])) > 0:
        p = p[::-1]
    out = []
    while len(p) > 2:
        for i in range(len(p)):
            a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]
            if turn(a, b, c) < 0 and not any(q not in (a, b, c) and turn(a, b, q) <= 0 and turn(b, c, q) <= 0 and turn(c, a, q) <= 0 for q in p):
                out.append((a, b, c))
                break
        else:
            i = min(range(len(p)), key=lambda k: abs(turn(p[k - 1], p[k], p[(k + 1) % len(p)])))      # a flat corner
        p = p[:i] + p[i + 1:]
    return out


def relief(scan, shape, stride, move):
    """Triangles of the scan's grid cut along the outline, and the side behind the cut."""
    step = scan.step * stride
    corner = scan.corner - step * int(16 / stride)
    points, faces, index = [], [], {}
    ring = np.array(shape, np.float32)

    def add(x, y, back=None):
        key = round(x, 3), round(y, 3), back
        if key not in index:
            index[key] = len(points)
            points.append(key)
        return index[key]
    for j in range(int(200 / stride)):
        for i in range(int(165 / stride)):
            x, y = corner + step * (i, j)
            x1, y1 = corner + step * (i + 1, j + 1)
            inside = cv2.pointPolygonTest(ring, (float(x + x1) / 2, float(y + y1) / 2), True)
            if inside > step[0]:
                a, b, c, d = add(x, y), add(x1, y), add(x1, y1), add(x, y1)
                faces += [(a, d, c), (a, c, b)]
            elif inside > -step[0]:
                faces += [tuple(add(*q) for q in t) for t in ears(cut(shape, *(round(v, 3) for v in (x, y, x1, y1))))]
    # The side: every edge used once runs along the outline.
    count = {}
    for f in faces:
        for a, b in zip(f, f[1:] + f[:1]):
            count[(a, b)] = count.get((a, b), 0) + 1
    mask = np.zeros(PICTURE[::-1], np.uint8)
    cv2.fillPoly(mask, [np.rint(ring).astype(int)], 1)
    down, across = np.gradient(cv2.GaussianBlur(cv2.distanceTransform(mask, cv2.DIST_L2, 5), (0, 0), 3))

    def inner(k):                    # the side shows the stone just inside the edge
        x, y, _ = points[k]
        way = np.array([across[int(y), int(x)], down[int(y), int(x)]])
        way *= 9 / max(np.hypot(*way), 1e-6)
        return add(x, y, (round(x + way[0], 2), round(y + way[1], 2)))
    for a, b in [e for e in count if e[::-1] not in count]:
        c, d = inner(a), inner(b)
        faces += [(b, a, c), (b, c, d)]
    front = scan.world([p[0] for p in points], [p[1] for p in points])
    front[:, :2] += move([p[0] for p in points], [p[1] for p in points])
    look = np.array([p[2] or p[:2] for p in points], float)
    front[:, 2] -= [SKIRT if p[2] else 0 for p in points]
    x0, y0, x1, y1 = FRAME
    return front.astype('<f4'), ((look - (x0, y0)) / (x1 - x0, y1 - y0)).astype('<f4'), np.array(faces, '<u4')


def write(levels):
    views, accessors, meshes, blob = [], [], [], b''
    for n, (position, uv, faces) in enumerate(levels):
        for data, target, kind in ((position, 34962, 'VEC3'), (uv, 34962, 'VEC2'), (faces.reshape(-1), 34963, 'SCALAR')):
            views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': data.nbytes, 'target': target})
            accessors.append({'bufferView': len(views) - 1, 'componentType': 5125 if kind == 'SCALAR' else 5126, 'count': len(data), 'type': kind}
                             | ({'min': data.min(0).tolist(), 'max': data.max(0).tolist()} if kind == 'VEC3' else {}))
            blob += data.tobytes()
        meshes.append({'name': f'lod{n}', 'primitives': [{'attributes': {'POSITION': 3 * n, 'TEXCOORD_0': 3 * n + 1}, 'indices': 3 * n + 2}]})
    doc = {'asset': {'version': '2.0', 'generator': 'TouRathi build_treasury.py', 'copyright':
                     'Shape: ThomasNicodeme Studio design 3D, CC BY 4.0. Texture: photo by Wikimedia user ほっきー, CC0, with hypothetical colours'},
           'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0, 'name': 'Treasury facade'}],
           'meshes': meshes, 'accessors': accessors, 'bufferViews': views, 'buffers': [{'byteLength': len(blob)}]}
    text = json.dumps(doc, separators=(',', ':')).encode()
    text += b' ' * (-len(text) % 4)
    (OUT / 'model.glb').write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(text) + len(blob)) + struct.pack('<II', len(text), 0x4E4F534A) +
                                    text + struct.pack('<II', len(blob), 0x004E4942) + blob)


def main():
    scan = Scan()
    x0, y0, x1, y1 = FRAME
    paint = cv2.cvtColor(cv2.imdecode(np.fromfile(IN / 'paint.webp', np.uint8), 1), cv2.COLOR_BGR2RGB)[y0:y1, x0:x1].copy()
    photo, seen = stone(scan, paint)
    picture = colour(photo, paint)
    from PIL import Image
    Image.fromarray(picture).save(OUT / 'texture.webp', quality=88, method=6)
    shape = outline(scan)
    move = straighten(scan, seen, shape)
    levels = [relief(scan, shape, s, move) for s in (1, 2)]
    write(levels)
    print([len(f) for _, _, f in levels], 'triangles', picture.shape, [(p.name, p.stat().st_size) for p in OUT.iterdir()],
          levels[0][0].min(0), levels[0][0].max(0))
    return photo, picture, shape


if __name__ == '__main__':
    main()
