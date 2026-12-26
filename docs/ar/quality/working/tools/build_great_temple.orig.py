"""Build the evidence-tagged reconstruction of the Great Temple porch, Petra.

Every vertex carries an evidence level in COLOR_0 alpha, so the app can hide
guesswork:   255 measured   170 inferred   85 hypothetical
             40 surviving platform (never drawn in AR, but hides what stands behind it)
             0 viewer-only ground
TEXCOORD_0 is not a texture position: x is baked ambient occlusion (how much sky a
point sees) and y is the roughness of the material.

Local frame (metres): origin = midpoint of the four porch columns at stylobate
level, +X = right as seen by a visitor facing the porch (west), +Y = up,
+Z = out of the porch towards the visitor (north).

Sources for every number are listed in docs/ar/RECONSTRUCTION_EVIDENCE.md.
Usage: python tools/ar/build_great_temple.py   (needs numpy only)
"""
import json
import math
import struct
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'petra-great-temple'
MEASURED, INFERRED, HYPOTHETICAL, PLATFORM, CONTEXT = 255, 170, 85, 40, 0

# Published by the Brown University excavations.
COLUMN_X = (-8.56, -3.53, 3.53, 8.56)   # Nadine, Pia, Martha, Artie: 5.03 / 7.06 / 5.03 m
COLUMN_RADIUS = 0.75                    # diameter 1.5 m
COLUMN_HEIGHT = 15.0                    # "approximately", from the fallen drums
RED_PLASTER = 3.76                      # flat coloured plaster above the Attic base
ANTA_X = 12.96                          # 4.40 m beyond the east column; west by symmetry
ANTA_FRONT = 6.5                        # stylobate edge to the front of the antae
TEMPLE_LENGTH = 42.5
STYLOBATE_WIDTH = 28.0
FORECOURT_DROP = 1.61                   # 905.626 - 904.016 m
TOTAL_HEIGHT = 19.0                     # hypothetical minimum, with entablature and pediment

# Not published; proportions chosen to fit the measured parts.
BASE_HEIGHT = 0.75
BASE_RADIUS = 1.02
CAPITAL_HEIGHT = 1.75
STYLOBATE_EDGE = 1.10
PORCH_BACK = -(ANTA_FRONT - STYLOBATE_EDGE)

RED = (158, 62, 44)
WHITE = (236, 226, 206)
LIMESTONE = (240, 233, 217)
SANDSTONE = (206, 160, 122)
PLASTER = (232, 216, 188)
GOLD = (214, 172, 92)
GROUND = (196, 158, 126)
ROUGHNESS = {RED: .55, WHITE: .60, PLASTER: .72, LIMESTONE: .78, GOLD: .50, SANDSTONE: .92, GROUND: .97}


class Mesh:
    def __init__(self):
        self.v, self.n, self.c, self.f, self.count = [], [], [], [], 0

    def add(self, verts, normals, faces, color, evidence):
        verts = np.asarray(verts, float)
        normals = np.asarray(normals, float)
        normals = normals / np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-9)
        color = np.asarray(color)
        if color.ndim == 1:
            color = np.tile(color, (len(verts), 1))
        self.v.append(verts)
        self.n.append(normals)
        self.c.append(np.c_[color, np.full(len(verts), evidence)])
        self.f.append(np.asarray(faces, int).reshape(-1, 3) + self.count)
        self.count += len(verts)

    def quad(self, a, b, c, d, color, evidence):
        """Counter-clockwise when seen from outside."""
        p = np.array([a, b, c, d], float)
        n = np.cross(p[1] - p[0], p[2] - p[0])
        self.add(p, np.tile(n, (4, 1)), [(0, 1, 2), (0, 2, 3)], color, evidence)

    def triangle(self, a, b, c, color, evidence):
        p = np.array([a, b, c], float)
        n = np.cross(p[1] - p[0], p[2] - p[0])
        self.add(p, np.tile(n, (3, 1)), [(0, 1, 2)], color, evidence)

    def box(self, lo, hi, color, evidence):
        (x0, y0, z0), (x1, y1, z1) = lo, hi
        self.quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), color, evidence)
        self.quad((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0), color, evidence)
        self.quad((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1), color, evidence)
        self.quad((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0), color, evidence)
        self.quad((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0), color, evidence)
        self.quad((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), color, evidence)

    def lathe(self, cx, cz, profile, color, evidence, sides, flutes=0, depth=0.0):
        """Surface of revolution. profile: (y, radius) from bottom to top."""
        angle = np.linspace(0, 2 * math.pi, sides, endpoint=False)
        wave = 0.5 + 0.5 * np.cos(flutes * angle)
        verts, normals = [], []
        for i, (y, r) in enumerate(profile):
            rr = r * (1 - depth * wave) if flutes else np.full(sides, r)
            slope = r * depth * flutes * 0.5 * np.sin(flutes * angle) if flutes else np.zeros(sides)
            before, after = profile[max(i - 1, 0)], profile[min(i + 1, len(profile) - 1)]
            rise = after[0] - before[0]
            tilt = -(after[1] - before[1]) / rise if abs(rise) > 1e-6 else 0
            for a, q, s in zip(angle, rr, slope):
                verts.append((cx + q * math.cos(a), y, cz + q * math.sin(a)))
                normals.append((q * math.cos(a) + s * math.sin(a), tilt * q,
                                q * math.sin(a) - s * math.cos(a)))
        faces = []
        for i in range(len(profile) - 1):
            for j in range(sides):
                a, b = i * sides + j, i * sides + (j + 1) % sides
                faces += [(a, a + sides, b), (b, a + sides, b + sides)]
        self.add(verts, normals, faces, color, evidence)


def leaf_ring(mesh, cx, cz, y, radius, count, height, lean, steps, phase=0.0):
    """Acanthus leaves as curved ribs. The motif is attested; its carving here is simplified."""
    for j in range(count):
        a = 2 * math.pi * (j + phase) / count
        radial = np.array([math.cos(a), 0, math.sin(a)])
        side = np.array([-math.sin(a), 0, math.cos(a)])
        verts, normals = [], []
        for k in range(steps + 1):
            t = k / steps
            out = radius + 0.03 + lean * t ** 2.2
            up = y + height * (t - 0.16 * t ** 6)
            half = 0.98 * math.pi * radius / count * math.sin(math.pi * (0.12 + 0.80 * t)) ** 0.7
            middle = np.array([cx, up, cz]) + radial * out
            verts += [middle - side * half, middle + radial * 0.06, middle + side * half]
            normals += [radial - side * 0.7, radial, radial + side * 0.7]
        faces = []
        for k in range(steps):
            for s in range(2):
                p = 3 * k + s
                faces += [(p, p + 3, p + 1), (p + 1, p + 3, p + 4)]
        mesh.add(verts, normals, faces, LIMESTONE, INFERRED)


def column(mesh, x, z, lod, shaft_evidence):
    sides = (144, 48)[lod]
    smooth = (48, 24)[lod]
    top = COLUMN_HEIGHT - CAPITAL_HEIGHT
    # White limestone Attic base: attested type, estimated profile.
    b = BASE_RADIUS
    mesh.lathe(x, z, [(0.0, b), (0.05, b * 1.02), (0.14, b * 1.035), (0.23, b * 1.02), (0.28, b),
                      (0.30, b * .93), (0.38, b * .87), (0.46, b * .89), (0.48, b * .93),
                      (0.55, b * .945), (0.63, b * .92), (0.66, .80), (BASE_HEIGHT, COLUMN_RADIUS)],
               LIMESTONE, INFERRED, smooth)
    # Flat coloured plaster to 3.76 m above the base, ridged white plaster above it.
    split = BASE_HEIGHT + RED_PLASTER

    def radius(y):
        t = (y - BASE_HEIGHT) / (top - BASE_HEIGHT)
        return COLUMN_RADIUS * (1 - 0.13 * t ** 1.6)     # taper is not published

    mesh.lathe(x, z, [(y, radius(y)) for y in np.linspace(BASE_HEIGHT, split, 3)], RED, shaft_evidence, smooth)
    mesh.lathe(x, z, [(split, radius(split) * 1.012), (split + .06, radius(split) * 1.012)],
               WHITE, shaft_evidence, smooth)
    mesh.lathe(x, z, [(y, radius(y)) for y in np.linspace(split + .06, top, (7, 4)[lod])],
               WHITE, shaft_evidence, sides, flutes=24, depth=0.055)
    # Nabataean Corinthian capital: two leaf tiers, corner volutes, abacus.
    r = radius(top)
    mesh.lathe(x, z, [(top, r * 1.09), (top + .09, r * 1.09), (top + .10, r * .98), (top + .85, r * 1.03),
                      (top + 1.25, r * 1.18), (top + 1.50, r * 1.42)], LIMESTONE, INFERRED, smooth)
    steps = (6, 3)[lod]
    leaf_ring(mesh, x, z, top + .10, r, 8, .62, .20, steps)
    leaf_ring(mesh, x, z, top + .42, r * 1.02, 8, .68, .28, steps, .5)
    for sx in (-1, 1):
        for sz in (-1, 1):
            d = r * 1.10
            mesh.lathe(x + sx * d, z + sz * d,
                       [(top + 1.12, .03), (top + 1.17, .13), (top + 1.30, .18), (top + 1.43, .15), (top + 1.50, .06)],
                       LIMESTONE, INFERRED, (12, 6)[lod])
    w = r * 1.52
    mesh.box((x - w, top + 1.50, z - w), (x + w, COLUMN_HEIGHT, z + w), LIMESTONE, INFERRED)


def antae(mesh):
    """Side walls end in antae. The lowest 3.5 m survive on the west; the rest is hypothetical."""
    half, front, back = 0.80, PORCH_BACK, -(TEMPLE_LENGTH - STYLOBATE_EDGE)
    survives = 3.52
    for s in (-1, 1):
        x0, x1 = s * ANTA_X - half, s * ANTA_X + half
        mesh.box((x0 - .16, 0, front - 1.4), (x1 + .16, .55, front + .16), LIMESTONE, INFERRED)
        mesh.box((x0, .55, back), (x1, survives, front), PLASTER, INFERRED)
        mesh.box((x0, survives, back), (x1, COLUMN_HEIGHT - 1.2, front), PLASTER, HYPOTHETICAL)
        mesh.box((x0 - .14, COLUMN_HEIGHT - 1.2, back), (x1 + .14, COLUMN_HEIGHT, front + .14),
                 LIMESTONE, HYPOTHETICAL)


def moulding(mesh, x0, x1, z0, z1, bands):
    for y0, y1, grow, color in bands:
        mesh.box((x0 - grow, y0, z0 - grow), (x1 + grow, y1, z1 + grow), color, HYPOTHETICAL)


def superstructure(mesh, lod):
    """The architrave was never found. Everything here is a labelled hypothesis."""
    h = COLUMN_HEIGHT
    x1, z0, z1 = COLUMN_X[-1] + .85, PORCH_BACK - .8, .85
    bands = [(h, h + .22, 0, PLASTER), (h + .22, h + .46, .05, PLASTER), (h + .46, h + .56, .12, WHITE),
             (h + .56, h + 1.08, .04, RED), (h + 1.08, h + 1.20, .16, WHITE), (h + 1.20, h + 1.50, .46, LIMESTONE)]
    moulding(mesh, -x1, x1, z0, z1, bands)
    count = (44, 22)[lod]
    for i in range(count):
        x = -x1 + (i + .5) * 2 * x1 / count
        mesh.box((x - .11, h + 1.02, z1 + .1), (x + .11, h + 1.20, z1 + .34), WHITE, HYPOTHETICAL)
    for i in range((15, 9)[lod]):
        x = -x1 + (i + .5) * 2 * x1 / (15, 9)[lod]
        mesh.lathe(x, z1 + .02, [(h + .67, .02), (h + .70, .13), (h + .82, .17), (h + .94, .13), (h + .97, .02)],
                   GOLD, HYPOTHETICAL, 10)
    y0, y1, w = h + 1.50, TOTAL_HEIGHT, x1 + .46
    front, back, inset = z1 + .46, z0 - .46, z1 - .02
    mesh.triangle((-w + 1.3, y0, inset), (w - 1.3, y0, inset), (0, y1 - .36, inset), PLASTER, HYPOTHETICAL)
    mesh.triangle((w, y0, back), (-w, y0, back), (0, y1, back), PLASTER, HYPOTHETICAL)
    for s in (-1, 1):
        a, b = (s * w, y0, front), (0, y1, front)
        c, d = (0, y1 - .36, front), (s * (w - 1.3), y0, front)
        ci, di = (0, y1 - .36, inset), (s * (w - 1.3), y0, inset)
        ab, bb = (s * w, y0, back), (0, y1, back)
        if s > 0:
            mesh.quad(d, a, b, c, LIMESTONE, HYPOTHETICAL)
            mesh.quad(c, ci, di, d, WHITE, HYPOTHETICAL)
            mesh.quad(a, ab, bb, b, SANDSTONE, HYPOTHETICAL)
        else:
            mesh.quad(a, d, c, b, LIMESTONE, HYPOTHETICAL)
            mesh.quad(d, di, ci, c, WHITE, HYPOTHETICAL)
            mesh.quad(ab, a, b, bb, SANDSTONE, HYPOTHETICAL)


def ground(mesh):
    """Shown only in the 3D viewer: at the site the real platform is there."""
    w, back = STYLOBATE_WIDTH / 2, -(TEMPLE_LENGTH - STYLOBATE_EDGE)
    mesh.box((-w, -FORECOURT_DROP, back), (w, 0, STYLOBATE_EDGE), SANDSTONE, PLATFORM)
    for i in range(6):
        y = -FORECOURT_DROP * (i + 1) / 7
        z = STYLOBATE_EDGE + .36 * (i + 1)
        mesh.box((-4.2, -FORECOURT_DROP, STYLOBATE_EDGE), (4.2, y, z), LIMESTONE, CONTEXT)
    mesh.quad((-26, -FORECOURT_DROP, 24), (26, -FORECOURT_DROP, 24), (26, -FORECOURT_DROP, back - 5),
              (-26, -FORECOURT_DROP, back - 5), GROUND, CONTEXT)


def subdivide(v, n, c, f, limit):
    """Split long edges so that shading baked per vertex has somewhere to live."""
    while True:
        a, b, d = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
        lengths = np.stack([np.linalg.norm(b - a, axis=1), np.linalg.norm(d - b, axis=1), np.linalg.norm(a - d, axis=1)], 1)
        # Thin slivers such as flutes are left alone: they are long in one direction only.
        area = np.linalg.norm(np.cross(b - a, d - a), axis=1) / 2
        split = (lengths.max(1) > limit) & (area > .22 * limit)
        if not split.any():
            return v, n, c, f
        edge = lengths[split].argmax(1)
        g = f[split]
        k = np.arange(len(g))
        i, j, o = g[k, edge], g[k, (edge + 1) % 3], g[k, (edge + 2) % 3]
        middle = len(v) + k
        v = np.r_[v, (v[i] + v[j]) / 2]
        n = np.r_[n, n[i]]
        c = np.r_[c, c[i]]
        f = np.r_[f[~split], np.c_[i, middle, o], np.c_[middle, j, o]]


def ambient_occlusion(v, n, c, f, directions=96, grid=640):
    """Share of the sky each vertex can see, from depth maps drawn along many directions."""
    rng = np.random.default_rng(7)
    solid = f[c[f[:, 0], 3] >= PLATFORM]
    a, b, d = v[solid[:, 0]], v[solid[:, 1]], v[solid[:, 2]]
    area = np.linalg.norm(np.cross(b - a, d - a), axis=1) / 2
    pick = np.repeat(np.arange(len(solid)), np.ceil(area * 420).astype(int) + 2)
    s, t = np.sqrt(rng.random(len(pick))), rng.random(len(pick))
    cloud = a[pick] * (1 - s)[:, None] + b[pick] * (s * (1 - t))[:, None] + d[pick] * (s * t)[:, None]
    seen = np.zeros(len(v))
    total = np.zeros(len(v))
    size = np.linalg.norm(np.ptp(v[c[:, 3] >= PLATFORM], 0))
    centre = (cloud.max(0) + cloud.min(0)) / 2
    probe = v + n * .07
    for i in range(directions):
        up = 1 - (i + .5) / directions * 1.35           # a little light also comes from below the horizon
        turn = i * math.pi * (3 - math.sqrt(5))
        flat = math.sqrt(max(0, 1 - up * up))
        w = np.array([flat * math.cos(turn), up, flat * math.sin(turn)])
        x = np.cross(w, [0, 0, 1.0] if abs(w[1]) > .9 else [0, 1.0, 0])
        x /= np.linalg.norm(x)
        y = np.cross(w, x)
        scale = grid / size

        def cell(p):
            q = np.clip(((p - centre) @ np.c_[x, y] * scale + grid / 2).astype(int), 0, grid - 1)
            return q[:, 0] * grid + q[:, 1]
        nearest = np.full(grid * grid, -1e9)
        np.maximum.at(nearest, cell(cloud), cloud @ w)
        weight = np.maximum(n @ w, 0) * (1 if up > 0 else .35)
        seen += weight * (nearest[cell(probe)] < probe @ w + 1.6 / scale)
        total += weight
    return np.where(total > 0, seen / np.maximum(total, 1e-9), .5) ** .9


def build(lod):
    mesh = Mesh()
    for x in COLUMN_X:
        column(mesh, x, 0.0, lod, MEASURED)
    for x in COLUMN_X[1:3]:                       # two pronaos columns, same 1.5 m diameter
        column(mesh, x, PORCH_BACK, lod, INFERRED)
    antae(mesh)
    superstructure(mesh, lod)
    ground(mesh)
    return shade(mesh, (1.6, 3.2)[lod], ROUGHNESS)


def shade(mesh, limit, roughness):
    """Vertex data with baked ambient occlusion and the roughness of each colour."""
    v, n, c, f = (np.concatenate(a) for a in (mesh.v, mesh.n, mesh.c, mesh.f))
    v, n, c, f = subdivide(v, n, c, f, limit)
    rough = np.zeros(len(v))
    for color, value in roughness.items():
        rough[(c[:, :3] == color).all(1)] = value
    assert (rough > 0).all()
    detail = np.round(np.c_[np.ones(len(v)), rough] * 255)       # the light is worked out by materials/finish.py
    return v.astype('<f4'), n, c.astype('u1'), f, detail.astype('u1')


def write_glb(path, lods, extras, name='Great Temple porch', script='build_great_temple.py'):
    blob, views, accessors, meshes = b'', [], [], []

    def store(data, target, **accessor):
        nonlocal blob
        blob += b'\0' * (-len(blob) % 4)
        views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': len(data), 'target': target})
        if 'stride' in accessor:
            views[-1]['byteStride'] = accessor.pop('stride')
        accessors.append({'bufferView': len(views) - 1, **accessor})
        blob += data
        return len(accessors) - 1

    from materials.finish import finish
    lods, masonry, ranges = finish(path.parent.name, lods)
    extras = {**extras, 'masonry': masonry, 'ranges': ranges, 'detail': 'TEXCOORD_0: x how open the point is, y roughness; _SURFACE: x square root of the light from other surfaces, y material number + 16 x kind of masonry'}
    for i, (v, n, c, f, detail) in enumerate(lods):
        packed = np.zeros((len(n), 4), 'i1')
        packed[:, :3] = np.round(n * 127)
        attributes = {
            'POSITION': store(v.tobytes(), 34962, componentType=5126, count=len(v), type='VEC3',
                              min=v.min(0).tolist(), max=v.max(0).tolist()),
            'NORMAL': store(packed.tobytes(), 34962, componentType=5120, normalized=True, count=len(v),
                            type='VEC3', stride=4),
            'COLOR_0': store(c.tobytes(), 34962, componentType=5121, normalized=True, count=len(v), type='VEC4'),
            'TEXCOORD_0': store(detail.tobytes(), 34962, componentType=5121, normalized=True, count=len(v), type='VEC2', stride=4),
        }
        accessors.append({**accessors[-1], 'byteOffset': 2})        # the same bytes, two further on
        attributes['_SURFACE'] = len(accessors) - 1
        indices = store(f.astype('<u4').tobytes(), 34963, componentType=5125, count=f.size, type='SCALAR')
        meshes.append({'name': f'lod{i}', 'primitives': [{'attributes': attributes, 'indices': indices, 'material': 0}]})
    doc = {'asset': {'version': '2.0', 'generator': f'TouRathi {script}', 'extras': extras},
           'extensionsUsed': ['KHR_mesh_quantization'], 'extensionsRequired': ['KHR_mesh_quantization'],
           'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0, 'name': name}],
           'materials': [{'name': 'plaster and stone', 'pbrMetallicRoughness': {'metallicFactor': 0, 'roughnessFactor': 1}}],
           'meshes': meshes, 'accessors': accessors, 'bufferViews': views, 'buffers': [{'byteLength': len(blob)}]}
    text = json.dumps(doc, separators=(',', ':')).encode()
    text += b' ' * (-len(text) % 4)
    blob += b'\0' * (-len(blob) % 4)
    path.write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(text) + len(blob)) +
                     struct.pack('<II', len(text), 0x4E4F534A) + text +
                     struct.pack('<II', len(blob), 0x004E4942) + blob)


def check(v, n, c, f):
    """The build fails if the model stops matching the published measurements."""
    assert np.isfinite(v).all() and f.max() < len(v)
    solid = v[c[:, 3] >= HYPOTHETICAL]
    assert abs(solid[:, 1].max() - TOTAL_HEIGHT) < 1e-4 and solid[:, 1].min() >= -1e-6
    shaft = v[(c[:, 3] == MEASURED)]
    for x in COLUMN_X:
        near = shaft[np.abs(shaft[:, 0] - x) < 1.0]
        low = near[near[:, 1] < BASE_HEIGHT + 1e-4]
        width = low[:, 0].max() - low[:, 0].min()
        assert abs(width - 1.5) < 0.01, f'column diameter {width}'
        assert abs((low[:, 0].max() + low[:, 0].min()) / 2 - x) < 0.005
    tri = v[f]
    face = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    agree = np.einsum('ij,ij->i', face, n[f].mean(1))
    area = np.linalg.norm(face, axis=1)
    flipped = (agree < 0) & (area > 1e-9)
    assert flipped.mean() < 0.002, f'{flipped.sum()} triangles face the wrong way'


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(2) as pool:
        lods = list(pool.map(build, (0, 1)))
    for lod in lods:
        check(*lod[:4])
    write_glb(OUT / 'model.glb', lods, {
        'license': 'Original geometry for TouRathi, built from published measurements',
        'evidence': 'COLOR_0 alpha: 255 measured, 170 inferred, 85 hypothetical, 40 surviving platform, 0 viewer-only ground',
        'detail': 'TEXCOORD_0: x ambient occlusion, y roughness'})
    print('model.glb', (OUT / 'model.glb').stat().st_size, 'bytes; triangles', [len(x[3]) for x in lods],
          'vertices', [len(x[0]) for x in lods])
