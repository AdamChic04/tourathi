"""Build assets/ar/madaba-machaerus-royal-courtyard/model.glb: the Herodian royal courtyard at Machaerus, about 30 BC to AD 36.

Every distance on the ground is printed on the excavator's plan: G. Voros, ADAJ 60, fig. 20. The height of the columns
comes from the one that was put up again in 2014. Beams, frieze and roofs follow his section drawing; no part of his
pictures is copied. Numbers and sources: docs/ar/research/madaba-machaerus-royal-courtyard.md
Usage: python tools/ar/build_madaba_machaerus_royal_courtyard.py
"""
from pathlib import Path
import math

import numpy as np

from church import (Face, HYPOTHETICAL, INFERRED, MEASURED, TILES, TIMBER, Mesh, apse, around, box, east, finish, floor, ground, hole, north, roof_face,
                    save, shape, skirt, solid, south, turned, west)

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'madaba-machaerus-royal-courtyard'

# Frame: middle of the ring of columns, on the paving. +X is north-east (the visitor's right), +Z is south-east, towards the visitor.
M = .345                                        # the builders' measure: the radius of a column with its plaster
CX, CZ = 7.95, 10.385                           # outer corners of the ring of columns
SHORT = (-5.20, -3.13, -1.06, 1.02, 3.09, 5.16)          # columns along the short sides, z = +-10.04
LONG = (-6.93, -4.16, -1.39, 1.38, 4.15, 6.92)           # columns along the long sides, x = +-7.61
COLUMN = 11 * M                                 # 3.80 m
EDGE = .20                                      # the step under the columns goes on past them
LEFT, RIGHT = -(CX + EDGE + 3.40), CX + EDGE + 3.50      # walls: 3.40 m of walkway on the south-west, 3.50 m elsewhere
BACK, FRONT = -(CZ + EDGE + 3.50), CZ + EDGE + 3.50
NICHE = (-.30, 3.45 / 2, 2.40)                  # middle, half width and depth of the niche in the north-west wall
STANDING = (1.02, 10.04)                        # the column that was put up again
FOUND = {(x, -10.04) for x in SHORT} | {(7.61, z) for z in LONG[:3]}       # best preserved side: marks of columns in the paving
# --- From the excavator's section; nothing of it was found in place except two blocks of the frieze. ---
BEAM, FRIEZE, CORNICE, EAVE, WALL_ROOF, WALL = COLUMN + .42, COLUMN + 1.02, COLUMN + 1.28, 5.14, 6.40, 7.60
WALLS = 1.0
LINE_ONLY = .15                                 # in photographs of 2017 most walls are no more than a line on the ground

PLASTER, STONE = (236, 228, 208), (214, 194, 160)
SHAFT = (240, 233, 216)
CEDAR = (132, 88, 56)
BAND, LINE = (142, 62, 50), (206, 168, 92)
CORE_STONE, CORE_RED, IRON = (212, 190, 156), (208, 180, 142), (84, 58, 38)
SLABS, SLABS2 = (208, 192, 162), (198, 180, 150)
GROUND = (188, 164, 128)
ROUGHNESS = {CORE_STONE: .85, CORE_RED: .85, IRON: .75, PLASTER: .62, STONE: .75, SHAFT: .5, CEDAR: .7, BAND: .55, LINE: .55, SLABS: .55, SLABS2: .58, GROUND: .96, TILES: .85, TIMBER: .8}


# The column that was put up again, read from a photograph through its solved camera: bare drums, worn capital.
CORE = ((0, .318), (1.0, .307), (2.0, .290), (3.54, .278))
JOINTS_AT = (.50, .92, 1.47, 1.91, 2.44, 2.96, 3.37)


def drums(mesh, x, z, lod):
    """The seven drums and the worn capital as they stand today, without plaster."""
    size = lambda y: float(np.interp(y, *zip(*CORE)))
    head = [(3.54, size(3.54)), (3.60, .33), (3.655, .398), (3.69, .398), (3.70, .385)]
    if lod:
        mesh.lathe(x, z, [(0, size(0)), *head], CORE_STONE, MEASURED, 12)
    else:                                       # in the photograph the lowest, the fourth and the last piece are redder than the others
        cuts = (0, *JOINTS_AT)
        for k, (a, b) in enumerate(zip(cuts, (*JOINTS_AT, None))):
            line = [(a, size(a) - .018 * (k > 0)), (a + .02, size(a))] + ([(b - .02, size(b)), (b, size(b) - .018)] if b else head)
            mesh.lathe(x, z, line, CORE_RED if k in (0, 3, 7) else CORE_STONE, MEASURED, 32)
    a = np.linspace(0, 2 * math.pi, 25)[:-1]
    shape(mesh, [(x + .385 * math.cos(t), z + .385 * math.sin(t)) for t in a], 3.70, CORE_STONE, MEASURED)


def print_(mesh, x, z):
    """Mark that a lost column left in the paving."""
    a = np.linspace(0, 2 * math.pi, 25)[:-1]
    shape(mesh, [(x + M * math.cos(t), z + M * math.sin(t)) for t in a], .003, SLABS2, MEASURED)


def doric(mesh, x, z, lod, stands):
    """Straight, slightly tapering shaft: smooth below, fluted in plaster above; flat round and square capital."""
    e = low = INFERRED                          # the white plaster is lost on every column
    if stands:
        drums(mesh, x, z, lod)
    elif any(math.hypot(x - a, z - b) < .1 for a, b in FOUND):
        print_(mesh, x, z)
    size = lambda y: M * (1 - .16 * y / COLUMN)
    top = COLUMN - .30
    mesh.lathe(x, z, [(0, size(0)), (.12, size(.12))], SHAFT, low, (40, 12)[lod])
    mesh.lathe(x, z, [(.12, size(.12)), (1.4, size(1.4))], SHAFT, e, (40, 12)[lod])
    if lod:
        mesh.lathe(x, z, [(1.4, size(1.4)), (top, size(top))], SHAFT, e, 12)
    else:
        mesh.lathe(x, z, [(1.4, size(1.4)), (1.44, size(1.44)), (2.4, size(2.4)), (top, size(top))], SHAFT, e, 80, flutes=20, depth=.045)
    q = size(top)
    mesh.lathe(x, z, [(top, q), (top + .03, q * 1.05), (top + .05, q), (top + .08, q * 1.03), (top + .17, q * 1.30)], SHAFT, e, (40, 12)[lod])
    box(mesh, x - q * 1.34, x + q * 1.34, top + .17, COLUMN, z - q * 1.34, z + q * 1.34, SHAFT, e)


def corner(mesh, sx, sz, lod):
    """Heart-shaped corner support: a square pier with half a column on its two inner sides."""
    ox, oz = sx * CX, sz * CZ
    if sz < 0:                                  # its mark was found in the paving
        floor(mesh, *sorted((ox, ox - sx * 2 * M)), *sorted((oz, oz - sz * 2 * M)), .003, SLABS2, MEASURED)
        print_(mesh, ox - sx * 2 * M, oz - sz * M)
        print_(mesh, ox - sx * M, oz - sz * 2 * M)
    for y0, y1, e in ((0, .12, INFERRED), (.12, COLUMN - .3, INFERRED)):
        box(mesh, ox, ox - sx * 2 * M, y0, y1, oz, oz - sz * 2 * M, SHAFT, e)
        for x, z in ((ox - sx * 2 * M, oz - sz * M), (ox - sx * M, oz - sz * 2 * M)):
            mesh.lathe(x, z, [(y0, M * .995), (y1, M * .95)], SHAFT, e, (32, 12)[lod])
    box(mesh, ox + sx * .06, ox - sx * (3 * M + .06), COLUMN - .3, COLUMN, oz + sz * .06, oz - sz * (2 * M + .06), SHAFT, INFERRED)
    box(mesh, ox + sx * .055, ox - sx * (2 * M + .055), COLUMN - .3, COLUMN - .001, oz + sz * .055, oz - sz * (3 * M + .06), SHAFT, INFERRED)


def beams(mesh, lod):
    """Cedar beam, frieze with grooved blocks and a projecting edge, all round."""
    inner, outer = 2 * M - .05, .05             # measured from the outside of the columns, towards the yard and away from it
    def ring(y0, y1, a, b, color):
        for s in (1, -1):
            box(mesh, -CX - b, CX + b, y0, y1, s * (CZ - a), s * (CZ + b), color, INFERRED)
            box(mesh, s * (CX - a), s * (CX + b), y0, y1, -(CZ - a), CZ - a, color, INFERRED)
    ring(COLUMN, BEAM, inner, outer, CEDAR)
    ring(BEAM, FRIEZE, inner - .03, outer - .03, PLASTER)
    ring(FRIEZE, CORNICE, inner + .22, outer, PLASTER)
    if lod:
        return
    zi, xi = CZ - inner + .03, CX - inner + .03
    for s in (1, -1):
        for count, face, half in ((20, lambda u: ('z', u), xi), (27, lambda u: ('x', u), zi)):
            for u in np.linspace(-half + .16, half - .16, count):
                axis = face(u)[0]
                for du in (-.10, 0, .10):
                    if axis == 'z':
                        box(mesh, u + du - .035, u + du + .035, BEAM + .02, FRIEZE - .06, s * zi, s * (zi - .035), PLASTER, INFERRED)
                    else:
                        box(mesh, s * xi, s * (xi - .035), BEAM + .02, FRIEZE - .06, u + du - .035, u + du + .035, PLASTER, INFERRED)


def roofs(mesh, lod):
    e = .28
    x, z = CX - 2 * M - e, CZ - 2 * M - e
    a = [(-x, EAVE, z), (x, EAVE, z), (x, EAVE, -z), (-x, EAVE, -z)]
    b = [(LEFT, WALL_ROOF, FRONT), (RIGHT, WALL_ROOF, FRONT), (RIGHT, WALL_ROOF, BACK), (LEFT, WALL_ROOF, BACK)]
    for i in range(4):
        j = (i + 1) % 4
        roof_face(mesh, [a[j], a[i], b[i], b[j]], lod, spacing=.5)
    for x0, x1, z0, z1 in ((LEFT, RIGHT, CZ - .1, FRONT), (LEFT, RIGHT, BACK, -CZ + .1), (LEFT, -CX + .1, -CZ + .1, CZ - .1), (CX - .1, RIGHT, -CZ + .1, CZ - .1)):
        mesh.quad((x0, CORNICE - .01, z0), (x1, CORNICE - .01, z0), (x1, CORNICE - .01, z1), (x0, CORNICE - .01, z1), TIMBER, HYPOTHETICAL)
        n = round(max(x1 - x0, z1 - z0) / 1.2)
        for t in np.linspace(.02, .98, (n, n // 2)[lod]):
            if x1 - x0 > z1 - z0:
                c = x0 + (x1 - x0) * t
                box(mesh, c - .08, c + .08, CORNICE - .2, CORNICE - .012, z0, z1, CEDAR, HYPOTHETICAL)
            else:
                c = z0 + (z1 - z0) * t
                box(mesh, x0, x1, CORNICE - .2, CORNICE - .012, c - .08, c + .08, CEDAR, HYPOTHETICAL)


def stucco(mesh, face, a, b, lod):
    """Framed panels, every second one with a flower of six rounded petals. Such mouldings were found in the palace; that they were here is a guess."""
    def pad(cu, cy, turn, long, wide, high):
        """Rounded cushion, lying flat on the wall: one petal, or the button in the middle."""
        c, s, m = math.cos(turn), math.sin(turn), 14
        rows, normals = [], []
        for size, up in ((1.0, 0.0), (.82, .62), (.45, .93)):
            for j in range(m):
                t = 2 * math.pi * j / m
                x, y = long * size * math.cos(t), wide * size * math.sin(t)
                rows.append(face.o + face.a * (cu + x * c - y * s) + np.array([0, cy + x * s + y * c, 0]) + face.n * high * up)
                out = face.a * (math.cos(t) * c - math.sin(t) * s) + np.array([0, math.cos(t) * s + math.sin(t) * c, 0])
                normals.append(out * size ** 1.5 + face.n * (1.15 - size))
        rows.append(face.o + face.a * cu + np.array([0, cy, 0]) + face.n * high)
        normals.append(face.n)
        f = [q for k in range(2) for j in range(m) for i in ((j + 1) % m,) for q in ((k * m + j, k * m + i, k * m + m + i), (k * m + j, k * m + m + i, k * m + m + j))]
        f += [(2 * m + j, 2 * m + (j + 1) % m, 3 * m) for j in range(m)]
        mesh.add(rows, normals, [q[::-1] for q in f] if face.flip else f, PLASTER, HYPOTHETICAL)
    n = int((b - a - .3) / 1.9)
    if n < 1 or lod:
        return
    wide, gap = 1.45, (b - a - n * 1.45) / (n + 1)
    for i in range(n):
        u0 = a + gap + i * (wide + gap)
        u1, y0, y1 = u0 + wide, 1.75, 3.55
        rims = [[(u0 + o, y0 + o, d), (u1 - o, y0 + o, d), (u1 - o, y1 - o, d), (u0 + o, y1 - o, d)] for o, d in ((0, 0), (.045, .06), (.10, .06), (.16, 0))]
        for p, q in zip(rims, rims[1:]):        # moulding with sloping sides
            for j in range(4):
                face.quad(mesh, (p[j], p[(j + 1) % 4], q[(j + 1) % 4], q[j]), PLASTER, HYPOTHETICAL)
        if i % 2:
            continue
        cu, cy = (u0 + u1) / 2, (y0 + y1) / 2
        for k in range(6):
            t = math.pi / 6 + k * math.pi / 3
            pad(cu + .28 * math.cos(t), cy + .28 * math.sin(t), t, .185, .115, .05)
        pad(cu, cy, 0, .085, .085, .06)


def walls(mesh, lod):
    door = lambda u, w=1.4, h=2.6: {**around(u, w, 0, h, evidence=HYPOTHETICAL), 'leaf': (CEDAR, IRON)}
    high = [around(u, .7, 6.65, 7.25, evidence=HYPOTHETICAL) for u in (-8, -4, 0, 4, 8)]
    c, r, depth = NICHE
    sides = (                                   # inner faces look at the yard, so each wall is drawn with that side as its front
        (north(FRONT), LEFT - WALLS, RIGHT + WALLS, [door(.02, 2.0, 2.9), *high], LINE_ONLY),
        (south(BACK), LEFT - WALLS, RIGHT + WALLS, [hole(c - r, c + r, 0, 2.55 + r, rise=r), *high], ((LEFT - WALLS, LINE_ONLY), (c - r - 1, LINE_ONLY), (c - r - .99, .5), (c + r + .99, .5), (c + r + 1, LINE_ONLY), (RIGHT + WALLS, LINE_ONLY))),
        (east(LEFT), BACK, FRONT, [door(-8.2), door(0, 1.8, 2.8), door(8.2), *high], LINE_ONLY),
        (west(RIGHT), BACK, FRONT, [door(5.5), *high], LINE_ONLY))
    for face, u0, u1, holes, stands in sides:
        long = face.n[2] != 0                   # the two long walls close the corners
        solid(mesh, face, u0, u1, 0, WALL, depth - r if holes[0]['rise'] else WALLS, PLASTER, holes, stands, HYPOTHETICAL, lod=lod, ends=long)
        thick = depth - r if holes[0]['rise'] else WALLS
        outer = Face(face.o - face.n * (thick + .013), face.a, -face.n)       # bare stone outside
        plain = [{**h, 'leaf': False} for h in holes]
        solid(mesh, outer, u0 - (0 if long else WALLS), u1 + (0 if long else WALLS), -.05, WALL, .012, STONE, plain, stands, HYPOTHETICAL, lod=lod, inside=False, cap=False)
        gaps = sorted((h['a'], h['b']) for h in holes if h['y0'] == 0)
        at = u0
        for a, b in [*gaps, (u1, u1)]:          # painted foot of the wall
            if a - at > .05:
                face.box(mesh, at, a, .002, 1.38, 0, .012, BAND, HYPOTHETICAL)
                face.box(mesh, at, a, 1.38, 1.45, 0, .016, LINE, HYPOTHETICAL)
                stucco(mesh, face, max(at, u0 + WALLS), min(a, u1 - (WALLS if long else 0)), lod)
            at = b
    part = Mesh()                               # the round niche behind the north-west wall
    apse(part, 0, 0, r, .5, 0, .45, 2.55, lod, STONE, PLASTER, .75, rest=HYPOTHETICAL)
    turned(mesh, part, 90, (c, 0, BACK - (depth - r) + .004))
    for i in range(3):                          # platform with steps
        box(mesh, c - r + .01, c + r - .01, .15 * i, .15 * (i + 1), BACK - .3 * i - .1, BACK - depth, STONE, HYPOTHETICAL)


def paving(mesh, lod):
    x, z = CX + EDGE, CZ + EDGE
    w = WALLS                                   # goes on under the walls
    for x0, x1, z0, z1, e in ((LEFT - w, RIGHT + w, z, FRONT + 1.0, INFERRED), (LEFT - w, RIGHT + w, BACK - w, -z, MEASURED), (LEFT - w, -x, -z, z, INFERRED), (x, RIGHT + w, -z, z, INFERRED)):
        floor(mesh, x0, x1, z0, z1, -.02, SLABS2, e)
    for s in (1, -1):                           # row of blocks under the columns
        # Found: the whole north-west row and the first half of the north-east one, with the prints; on the visitor's side only the place of the base.
        ends = CZ - 2 * M - EDGE
        for a, b, e in (((-x, x, MEASURED),) if s < 0 else ((-x, STANDING[0] - .6, INFERRED), (STANDING[0] - .6, STANDING[0] + .6, MEASURED), (STANDING[0] + .6, x, INFERRED))):
            box(mesh, a, b, -.02, 0, s * ends, s * z, SLABS, e)
        for a, b, e in (((-ends, ends, INFERRED),) if s < 0 else ((-ends, LONG[2] + .6, MEASURED), (LONG[2] + .6, ends, INFERRED))):
            box(mesh, s * (CX - 2 * M - EDGE), s * x, -.02, 0, a, b, SLABS, e)
    hx, hz = CX - 2 * M - EDGE, CZ - 2 * M - EDGE
    if lod:
        floor(mesh, -hx, hx, -hz, hz, -.01, SLABS, INFERRED)
        return
    row, i = -hz, 0                             # large slabs; the size of each one is an example
    while row < hz - .01:
        d = min((.62, .70, .58)[i % 3], hz - row)
        u, k = -hx, i
        while u < hx - .01:
            w = min((1.05, .85, 1.25, .95)[k % 4], hx - u)
            # Most of the paving that visitors see today is modern, so none of it is shown as found.
            floor(mesh, u + .008, u + w - .008, row + .008, row + d - .008, -.008, SLABS if (k * 7 + i * 3) % 5 else SLABS2, INFERRED)
            u += w
            k += 1
        row += d
        i += 1
    floor(mesh, -hx, hx, -hz, hz, -.016, (150, 132, 104), INFERRED)


ROUGHNESS[(150, 132, 104)] = .9


def bare_stone(mesh):
    """The low walls that stand are bare stone. Their lost plaster becomes a skin of its own, worked out, 12 mm in front of the stone."""
    start = 0
    for v, n, c, f in list(zip(mesh.v, mesh.n, mesh.c, mesh.f)):
        first, start = start, start + len(v)
        if len(c) and (c[:, 3] == MEASURED).all() and (c[:, :3] == PLASTER).all():
            mesh.add(v.copy(), n, f - first, PLASTER, INFERRED)
            v -= n * .012
            c[:, :3] = STONE


def build(lod):
    mesh = Mesh()
    for s in (1, -1):
        for x in SHORT:
            doric(mesh, x, s * 10.04, lod, (x, s * 10.04) == STANDING)
        for z in LONG:
            doric(mesh, s * 7.61, z, lod, False)
        for t in (1, -1):
            corner(mesh, s, t, lod)
    beams(mesh, lod)
    roofs(mesh, lod)
    walls(mesh, lod)
    paving(mesh, lod)
    bare_stone(mesh)
    skirt(mesh, LEFT - WALLS, RIGHT + WALLS, BACK - WALLS, FRONT + WALLS, STONE)
    ground(mesh, (LEFT - 1, RIGHT + 1, BACK - 1, FRONT + 1), (-40, 40, -40, 40), -.05, GROUND)
    return finish(mesh, lod, ROUGHNESS, limit=(1.6, 3.2), light=170)


def check(v, n, c, f):
    real = v[c[:, 3] == MEASURED]
    shaft = real[(np.hypot(real[:, 0] - STANDING[0], real[:, 2] - STANDING[1]) < .4) & (real[:, 1] > -.001) & (real[:, 1] < 1.3)]
    assert abs(np.ptp(shaft[:, 0]) - .636) < .02 and abs(real[np.hypot(real[:, 0] - 1.02, real[:, 2] - 10.04) < .6][:, 1].max() - 3.70) < .01
    assert abs(RIGHT - LEFT - 23.20) < .02 and abs(FRONT - BACK - 28.17) < .1


if __name__ == '__main__':
    save(OUT, build, check, 'Royal courtyard, Machaerus', Path(__file__).name)
