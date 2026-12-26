"""Build assets/ar/zarqa-hallabat-mosque/model.glb: the Umayyad mosque beside Qasr al-Hallabat with its porticoes and vaults.

Plan: I. Arce and others 2016, fig. 7. What stands: measured in five photographs of 2013, 2016 and 2026.
Numbers and sources: docs/ar/research/zarqa-hallabat-mosque.md
Usage: python tools/ar/build_zarqa_hallabat_mosque.py
"""
import math
from pathlib import Path

import numpy as np

from build_zarqa_hammam_as_sarah import arch, barrel, cord
from church import HYPOTHETICAL, INFERRED, JOINTS, MEASURED, TIMBER, Face, Mesh, around, box, column, finish, floor, grid, ground, hole, save, solid
from qaa import paving, stones

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'zarqa-hallabat-mosque'

# 0 is near the middle of the porch arch on its front line, at the foot of the pilasters. The visitor stands north of the mosque
# and looks south: +X is west (his right), +Z is north, +Y up.
BASE, FLOOR, TOP = -.75, .05, 5.72
NE, SE, NW, SW = (-6.47, -3.92), (-7.1, -16.05), (6.94, -3.92), (6.36, -16.05)       # corners of the prayer hall
LINE = -.24                                                                           # front face of the porch; the east part turns out a little
FRONT_E, BACK_E, FRONT_W, BACK_W = (-10.17, .02), (-10.8, -16.05), (10.78, LINE), (10.22, -16.05)
IMPOST, EAVE, CORNICE = 2.65, 4.62, 5.05
PORCH = (-1.79, 2.45)                                                                 # the bay that stands to the top
EAST, GATE, WEST = ((1.23, 3.67), (4.68, 7.41)), (-1.18, 1.78), ((3.30, 6.05), (7.0, 9.45))   # arches; EAST is counted from the corner
SIDES = {-1: ((1.22, 3.85), (4.7, 7.3), (8.15, 11.3), (12.2, 14.8)), 1: ((1.35, 3.9), (4.8, 7.35), (8.25, 11.4), (12.35, 14.85))}
STUMP = .27                                                                           # what is left of the outer piers
ROWS = ((-8.3, -7.68, (-5.62, -1.85, 1.68, 5.62)), (-12.2, -11.58, (-5.80, -2.02, 1.52, 5.45)))
VAULTS = ((-7.68, -4.68), (-11.58, -8.3), (-15.3, -12.2))
CAPITAL, SPRING = 3.76, 5.26
SOCKET, WIDE = (4.66, 4.99), .28                                                       # holes for the beams of the covered walks
FRONT_HOLES = {-1: (-5.69, -4.76, -3.85, -3.0, -2.08), 1: (3.36, 4.29, 5.22, 6.10)}     # their middles in the north wall, east and west of the porch
SIDE_HOLES = [.675 + .897 * k for k in range(13)]                                     # and in the long walls, counted from the north corner
# --- Guesses ---
SHELL, CROWN, DOME = .2, 6.7, 1.5

STONE, LIGHT, PLASTER, DARK = (214, 188, 144), (226, 204, 164), (230, 212, 184), (60, 50, 40)
CORE = (196, 172, 132)                                                                # rubble inside the walls
LOWER, MIDDLE, UPPER = (212, 188, 144), (213, 188, 144), (215, 188, 144)              # the same stone in the three kinds of rows of the hall walls
# Rows of the hall walls, read off the photograph on the north and east wall (both agree to 5 cm): from, to, first joint, height of a row.
ROWSETS = ((LOWER, -9, 1.875, .15, .345), (MIDDLE, 1.875, 4.33, 1.875, .41), (UPPER, 4.33, 9, 4.32, .35))
WOOD, EARTH, PAVING = TIMBER, (206, 186, 150), (212, 196, 166)
JOINTS.update({LOWER: (168, 142, 102), MIDDLE: (169, 142, 102), UPPER: (171, 142, 102), STONE: (170, 142, 102), LIGHT: (186, 160, 118), PLASTER: (212, 192, 164)})
ROUGHNESS = {STONE: .88, LOWER: .9, MIDDLE: .88, UPPER: .88, LIGHT: .84, PLASTER: .86, DARK: .95, WOOD: .8, EARTH: .97, PAVING: .88, CORE: .95, **{JOINTS[c]: .92 for c in (STONE, LIGHT, PLASTER, LOWER, MIDDLE, UPPER)}}

ahead = lambda z: Face((0, 0, z), (1, 0, 0), (0, 0, 1))                               # towards the visitor
behind = lambda z: Face((0, 0, z), (1, 0, 0), (0, 0, -1))
right = lambda x: Face((x, 0, 0), (0, 0, 1), (1, 0, 0))
left = lambda x: Face((x, 0, 0), (0, 0, 1), (-1, 0, 0))


def side(p, q, s):
    """Face of a side wall from its front corner p to its back corner q; the plan is not quite square. s: +1 right, -1 left."""
    d = np.array([q[0] - p[0], 0, q[1] - p[1]], float)
    long = np.linalg.norm(d)
    d /= long
    return Face((p[0], 0, p[1]), d, np.array([-d[2], 0, d[0]]) * s), long


def bay(a, b, y0, foot, evidence=INFERRED, most=1.36):
    rise = min((b - a) / 2, most)
    return hole(a, b, y0, foot + rise, rise=rise, evidence=evidence)


def cornice(mesh, face, a, b, y, evidence, deep=.0, color=LIGHT):
    """Crowning moulding in three steps, 0.43 m high."""
    for lo, hi, out in ((0, .14, .03), (.14, .3, .06), (.3, .43, .1)):
        face.box(mesh, a, b, y + lo, y + hi, -deep, out, color, evidence)


def pilaster(mesh, face, a, b, foot, evidence, lod):
    for lo, hi, wide, out in ((0, .10, .11, .20), (.10, .17, .10, .18), (.17, .27, .07, .13), (.27, .38, .04, .09)) if not lod else ((0, .17, .11, .19), (.17, .38, .05, .11)):      # moulded foot
        face.box(mesh, a - wide, b + wide, foot + lo, foot + hi, 0, out, LIGHT, evidence)
    face.box(mesh, a, b, foot + .38, IMPOST - .2, 0, .05, LIGHT, evidence)
    m, w = (a + b) / 2, (b - a) / 2
    for k in (-.62, 0, .62):                                                          # round rods with hollows between them
        cord(mesh, face, [(m + k * w, foot + .44), (m + k * w, IMPOST - .26)], lambda t: .034, .048, .03, lod, LIGHT, evidence)


def arcade(mesh, face, u0, u1, bays, foot, evidence, lod, stands, measured=(), standing=()):
    """Outer wall of the porticoes: arches on piers with pilasters, imposts and a cornice. standing: numbers of the piers that still stand above the arches' feet."""
    holes = [hole(a, b, foot, IMPOST + 1.70, rise=1.70, evidence=MEASURED) if i in measured else bay(a, b, foot, IMPOST, None) for i, (a, b) in enumerate(bays)]
    solid(mesh, face, u0, u1, foot - .001, EAVE, .55, LIGHT, holes, stands, evidence, lod=lod, cap=False)
    for i, h in enumerate(holes):
        e = MEASURED if i in measured else evidence
        stones(mesh, face, h, .32, (11, 7)[lod], LIGHT, e, .05)
        for a, b, n in ((h['a'] - .33, h['a'], i), (h['b'], h['b'] + .33, i + 1)):
            pilaster(mesh, face, a, b, 0, MEASURED if n in standing else e, lod)
    edges = [u0, *[h[k] for h in holes for k in 'ab'], u1]
    for i, (a, b) in enumerate(zip(edges[::2], edges[1::2])):
        e = MEASURED if i in measured or i - 1 in measured or i in standing else evidence
        m = (a + b) / 2                                                                # flat top of what is left of the pier
        y = float(np.interp(m, *zip(*stands))) if isinstance(stands, tuple) else stands
        if y < EAVE - .1:
            face.quad(mesh, ((a, y, 0), (b, y, 0), (b, y, -.55), (a, y, -.55)), LIGHT, MEASURED)
            face.quad(mesh, ((b, foot, -.55), (a, foot, -.55), (a, y, -.55), (b, y, -.55)), LIGHT, MEASURED)
            if y > IMPOST:                                                             # its sides above the foot of the lost arch
                face.quad(mesh, ((a, IMPOST, -.55), (a, IMPOST, 0), (a, y, 0), (a, y, -.55)), LIGHT, MEASURED)
                face.quad(mesh, ((b, IMPOST, 0), (b, IMPOST, -.55), (b, y, -.55), (b, y, 0)), LIGHT, MEASURED)
        face.box(mesh, a, b, IMPOST - .2, IMPOST - .1, 0, .07, LIGHT, e), face.box(mesh, a, b, IMPOST - .1, IMPOST, 0, .12, LIGHT, e)
    return holes


def porticoes(mesh, lod):
    gap = FLOOR
    steps = lambda items: tuple((u + d, y) for u0, u1, y in items for u, d in (((u0, .002), (u1, -.002)) if y == gap else ((u0, -.001), (u1, .001))))
    f, long = side(FRONT_E, (PORCH[0], LINE), 1)
    f = f if f.n[2] > 0 else side(FRONT_E, (PORCH[0], LINE), -1)[0]
    (a, b), (c, d) = EAST
    arcade(mesh, f, 0, long, EAST, FLOOR, INFERRED, lod, steps(((0, a, STUMP), (a, b, gap), (b, c, STUMP + .07), (c, d, gap), (d, long, 3.0))), standing=(2,))
    face = ahead(LINE)
    (a, b), (c, d), (g0, g1) = *WEST, GATE
    arcade(mesh, face, PORCH[0], FRONT_W[0], (GATE, *WEST), FLOOR, INFERRED, lod,
           steps(((PORCH[0], PORCH[1], EAVE), (PORCH[1], a, 3.0), (a, b, gap), (b, c, STUMP), (c, d, gap), (d, FRONT_W[0], STUMP))), measured=(0,), standing=(0, 1))
    cornice(mesh, f, -.1, long - .1, EAVE, INFERRED), cornice(mesh, face, PORCH[1] + .1, FRONT_W[0] + .1, EAVE, INFERRED), cornice(mesh, face, PORCH[0] - .1, PORCH[1] + .1, EAVE, MEASURED)
    box(mesh, PORCH[0] - .1, PORCH[1] + .1, EAVE, CORNICE + .001, LINE - .49, LINE, LIGHT, MEASURED)
    for g, z, s in ((left(PORCH[0]), 0, 1), (right(PORCH[1]), 0, -1)):                     # both ends of the porch front are broken and show the core
        broken(mesh, g, LINE - .55, LINE, 3.0, EAVE, lod)
    for g, u0, u1 in ((f, 0, long), (face, PORCH[0], FRONT_W[0])):
        solid(mesh, g, u0, u1, BASE, FLOOR, .5, STONE, (), FLOOR, MEASURED, lod=lod, inside=False, cap=False)
        g.quad(mesh, ((u0, FLOOR - .006, 0), (u1, FLOOR - .006, 0), (u1, FLOOR - .006, -.5), (u0, FLOOR - .006, -.5)), STONE, MEASURED)
    for s, p, q, inner in ((-1, FRONT_E, BACK_E, (NE, SE)), (1, FRONT_W, BACK_W, (NW, SW))):
        f, long = side(p, q, s)
        arcade(mesh, f, 0, long, SIDES[s], FLOOR, INFERRED, lod, STUMP)
        cornice(mesh, f, -.1, long, EAVE, INFERRED)
        solid(mesh, f, 0, long, BASE, FLOOR, .5, STONE, (), FLOOR, MEASURED, lod=lod, inside=False, cap=False)
        f.quad(mesh, ((0, FLOOR - .006, 0), (long, FLOOR - .006, 0), (long, FLOOR - .006, -.5), (0, FLOOR - .006, -.5)), STONE, MEASURED)
        # The arch that carried the roof over the corner, from the bracket on the hall to the pier.
        x_in, x_out = (NE[0], p[0] + .73) if s < 0 else (NW[0], p[0] - .73)
        a, b = sorted((x_in, x_out))
        u0, u1 = sorted((x_in, p[0] - s * .3))
        for z, g in ((-3.98, ahead(-3.98)),):
            h = bay(a, b, FLOOR, 2.59, INFERRED, 1.45)
            solid(mesh, g, u0, u1, FLOOR, 4.55, .5, STONE, [h], STUMP - .02, INFERRED, lod=lod, cap=False)
            stones(mesh, g, h, .3, 9, LIGHT, INFERRED, .03)
        box(mesh, x_in, x_in + s * .21, 2.43, 2.59, -4.52, -3.95, LIGHT, MEASURED), box(mesh, x_in, x_in + s * .1, 2.27, 2.43, -4.5, -3.97, LIGHT, MEASURED)
        # Beams lie in the sockets of the hall wall.
        g, deep = side(*inner, s)
        for u in SIDE_HOLES:
            c = g.o + g.a * u
            reach = abs(p[0] + (q[0] - p[0]) * (c[2] / q[1]) - c[0]) - .5
            box(mesh, c[0] - s * .3, c[0] + s * reach, SOCKET[0], 4.91, c[2] - .13, c[2] + .13, WOOD, INFERRED)
        outer_x = lambda z: p[0] + (q[0] - p[0]) * (z - p[1]) / (q[1] - p[1])            # the side walls run a little askew
        roof = [(outer_x(-3.93), -3.93), (inner[0][0], -3.93), (inner[1][0], -16.05), (q[0], -16.05)]
        sheet(mesh, roof, 4.91), sheet(mesh, [(p[0], p[1]), (PORCH[0] if s < 0 else PORCH[1], LINE), (PORCH[0] if s < 0 else PORCH[1], -3.93), (outer_x(-3.93), -3.93)], 4.91)
        for x in FRONT_HOLES[s]:
            box(mesh, x - .13, x + .13, SOCKET[0], 4.91, -4.2, -.75, WOOD, INFERRED)
        inner_x = lambda z: outer_x(z) - s * .55
        x, edge = (PORCH[0] if s < 0 else PORCH[1]), inner_x(-3.95)                    # the sills of the arches lie outside this floor
        sheet(mesh, [(edge, -3.95), (x, -3.95), (x, LINE - .55), (inner_x(p[1] - .55), p[1] - .55)], FLOOR, PAVING, INFERRED, 0)
        slab = [(edge, -3.95), (inner[0][0], -3.95), (inner[1][0], -16), (inner_x(-16), -16)]
        sheet(mesh, slab, FLOOR, PAVING, INFERRED, 0)
    paving(mesh, *PORCH, -3.95, LINE - .55, FLOOR, PAVING, INFERRED)
    for y0, y1, x0, x1, z0, z1 in ((-.08, .08, -1.28, 1.85, LINE, .22), (-.25, -.055, -1.9, 2.4, LINE, .63),
                                   (-.32, -.2, -6.55, -5.2, .76, 1.2), (-.32, -.2, -5.2, -2.65, .55, 1.1), (-.32, -.2, -2.65, 2.3, .62, 1.05)):     # three steps; of the lowest only a strip of slabs is left
        box(mesh, x0, x1, y0, y1, z0, z1, STONE, MEASURED)
    box(mesh, -6.45, 2.25, -.52, -.215, LINE, 1.0, STONE, INFERRED)


def broken(mesh, face, u0, u1, y0, y1, lod):
    """Broken end of a wall: squared stones on both sides and rough stones and lime between them. The single stones are not surveyed."""
    a, b, deep = u0 + .16, u1 - .14, .14
    for p, q in ((u0, a), (b, u1)):
        face.quad(mesh, ((p, y0, 0), (q, y0, 0), (q, y1, 0), (p, y1, 0)), LIGHT, MEASURED)
    face.quad(mesh, ((a, y0, -deep), (b, y0, -deep), (b, y1, -deep), (a, y1, -deep)), CORE, MEASURED)
    for u, way in ((a, 1), (b, -1)):
        q = ((u, y0, 0), (u, y0, -deep), (u, y1, -deep), (u, y1, 0))
        face.quad(mesh, q if way > 0 else q[::-1], LIGHT, MEASURED)
    if lod:
        return
    n, m = 6, 2
    turn, rise = np.linspace(0, 2 * math.pi, n + 1), np.linspace(0, math.pi / 2, m + 1)
    put = lambda p: face.o + face.a * p[0] + np.array([0, p[1], 0]) + face.n * p[2]
    chance = np.random.default_rng(7)
    y = y0 + .05
    while y < y1 - .05:
        wide = chance.uniform(.05, .10)
        for u, w in ((a + wide, wide), ((a + 2 * wide + b) / 2, (b - a) / 2 - wide)):       # two stones side by side fill the gap
            size, v, out = np.array([w * 1.05, chance.uniform(.055, .085), chance.uniform(.09, .15)]), y + chance.uniform(-.02, .03), chance.uniform(.82, 1.15, (n + 1, m + 1))
            out[-1], out[:, -1] = out[0], out[0, -1]
            shape = np.array([[[math.cos(e) * math.cos(t), math.cos(e) * math.sin(t), math.sin(e)] for e in rise] for t in turn]) * out[..., None]
            points = [[put(np.array([u, v, -deep]) + p * size) for p in row] for row in shape]
            normals = [[(lambda k: k / np.linalg.norm(k))(put(p / size) - face.o) for p in row] for row in shape]
            grid(mesh, points, normals, (STONE, LIGHT, CORE)[int(chance.integers(3))], MEASURED)
        y += .125


def sheet(mesh, points, y, color=PLASTER, evidence=HYPOTHETICAL, thick=.12):
    """Flat roof or floor over four ground points (x, z)."""
    p = [np.array([x, y, z], float) for x, z in points]
    if np.cross(p[1] - p[0], p[2] - p[0])[1] < 0:
        p = p[::-1]
    mesh.quad(*p, color, evidence)
    if thick:
        mesh.quad(*[v + [0, -.03, 0] for v in p[::-1]], WOOD, evidence)
        q = [v + [0, thick, 0] for v in p]
        mesh.quad(*q, color, evidence)
        for a, b in zip(range(4), (1, 2, 3, 0)):
            mesh.quad(p[a] - [0, .03, 0], p[b] - [0, .03, 0], q[b], q[a], color, evidence)


def porch(mesh, lod):
    """The middle bay: two side arches, pendentives and the ring that carried a dome."""
    for f, x in ((left(PORCH[0]), 0), (right(PORCH[1]), 0)):
        h = hole(-3.72, -.82, FLOOR, 4.39, rise=1.62, evidence=MEASURED)
        solid(mesh, f, -3.95, LINE - .5, FLOOR, 4.97, .62, LIGHT, [h], 4.97, MEASURED, lod=lod)
        stones(mesh, f, h, .3, 11, LIGHT, MEASURED, .02)
    x0, x1, z0, z1 = *GATE, -3.92, LINE - .55
    way = np.linspace(0, math.pi, (24, 12)[lod] + 1)                                      # the front arch is higher than the ones behind it
    edge = lambda k: [((x0 + x1) / 2 + (x1 - x0) / 2 * math.cos(t), IMPOST + k * math.sin(t), z1 + .004) for t in way]
    for p, q, u, v in zip(edge(1.70), edge(1.70)[1:], edge((x1 - x0) / 2 - .01)[1:], edge((x1 - x0) / 2 - .01)):
        mesh.quad(p, q, u, v, LIGHT, MEASURED)
    cx, cz, r = (x0 + x1) / 2, (z0 + z1) / 2, 1.46
    big = math.hypot((x1 - x0) / 2, (z1 - z0) / 2)
    n = (48, 24)[lod]
    points, normals = [], []
    for a in np.linspace(0, 2 * math.pi, n + 1):
        c, s = math.cos(a), math.sin(a)
        far = min((x1 - x0) / 2 / max(abs(c), 1e-6), (z1 - z0) / 2 / max(abs(s), 1e-6))
        far = max(far, r)
        row = [np.array([d * c, math.sqrt(max(0, big * big - d * d)), d * s]) for d in np.linspace(far, r, 5)]
        points.append([v + [cx, IMPOST, cz] for v in row]), normals.append([-v / big for v in row])
    grid(mesh, points, normals, STONE, MEASURED)
    ring = IMPOST + math.sqrt(big * big - r * r)
    sides = (32, 16)[lod]
    turn = np.linspace(0, 2 * math.pi, sides + 1)
    grid(mesh, [[(cx + r * math.cos(a), y, cz + r * math.sin(a)) for y in (ring, 5.0)] for a in turn], [[(-math.cos(a), 0, -math.sin(a))] * 2 for a in turn], LIGHT, MEASURED)
    mesh.lathe(cx, cz, [(4.7, r + .3), (5.0, r + .3), (5.0, r)], LIGHT, MEASURED, sides)
    t = np.linspace(0, 1.567, (9, 6)[lod])
    out = lambda k, a: np.array([math.cos(k) * math.cos(a), math.sin(k), math.cos(k) * math.sin(a)])
    for radius, sign in ((r + .22, 1), (r, -1)):
        grid(mesh, [[out(k, a) * radius + [cx, 4.98, cz] for k in t] for a in turn], [[out(k, a) * sign for k in t] for a in turn], PLASTER, HYPOTHETICAL)
    rim, k = r + .2, [(PORCH[0], z0), (PORCH[0], z1), (PORCH[1], z0), (PORCH[1], z1)]       # roof round the dome
    ways = sorted({*np.linspace(-math.pi, math.pi, sides + 1), *[math.atan2(z - cz, x - cx) for x, z in k]})
    for a, b in zip(ways, ways[1:]):
        far = [max(rim, min(((PORCH[1] if math.cos(t) > 0 else PORCH[0]) - cx) / (math.cos(t) or 1e-9), ((z1 if math.sin(t) > 0 else z0) - cz) / (math.sin(t) or 1e-9))) for t in (a, b)]
        if max(far) > rim + .005:
            q = [(cx + d * math.cos(t), 5.0, cz + d * math.sin(t)) for t, d in ((b, rim), (b, far[1]), (a, far[0]), (a, rim))]
            mesh.quad(*(q if far[1] > rim + .005 else q[2:] + q[:2]), PLASTER, HYPOTHETICAL)


def rows_of_stone(mesh, part):
    """Adds the walls in part to mesh, cut level where the height of the stone rows changes, each stretch with its own rows."""
    base = 0
    for v, n, c, f in zip(part.v, part.n, part.c, part.f):
        f, base = f - base, base + len(v)
        if len(v) != 4 or abs(n[0][1]) > .3 or tuple(int(k) for k in c[0][:3]) != STONE:
            mesh.v.append(v), mesh.n.append(n), mesh.c.append(c), mesh.f.append(f + mesh.count)
            mesh.count += len(v)
            continue
        for color, low, high, _, _ in ROWSETS:
            shape = [np.asarray(p, float) for p in v]
            for level, way in ((low, 1), (high, -1)):
                out = []
                for p, q in zip(shape, shape[1:] + shape[:1]):
                    a, b = way * (p[1] - level), way * (q[1] - level)
                    if a >= 0:
                        out.append(p)
                    if a * b < 0:
                        out.append(p + (q - p) * a / (a - b))
                shape = out
            if len(shape) < 3 or np.ptp([p[1] for p in shape]) < .003:
                continue
            k = len(shape)
            shade = np.tile(np.asarray(c[0]), (k, 1))
            shade[:, :3] = color
            order = [(0, i, i + 1) for i in range(1, k - 1)]
            flat = np.cross(shape[1] - shape[0], shape[-1] - shape[0])
            good = np.cross(v[f[0][1]] - v[f[0][0]], v[f[0][2]] - v[f[0][0]]) @ flat >= 0
            mesh.v.append(np.array(shape, dtype=np.asarray(v).dtype)), mesh.n.append(np.tile(np.asarray(n[0]), (k, 1))), mesh.c.append(shade)
            mesh.f.append(np.array(order if good else [t[::-1] for t in order]) + mesh.count)
            mesh.count += k


def row_joints(mesh, face, u):
    """Two level joints of each kind of rows. The last step of the build takes them out again and draws the rows from their heights."""
    for color, low, high, first, step in ROWSETS:
        for k in (1, 2):
            y = first + step * k
            face.quad(mesh, ((u, y - .008, .004), (u + .3, y - .008, .004), (u + .3, y + .008, .004), (u, y + .008, .004)), JOINTS[color], MEASURED)


def pierced_wall(mesh, face, a, b, thick, holes, pits, lod):
    """Wall of the hall with windows and doors right through it, and holes for beams that end inside it."""
    for y0, y1, ways in ((FLOOR, SOCKET[0], holes), (SOCKET[0], SOCKET[1], pits), (SOCKET[1], TOP, ())):
        solid(mesh, face, a, b, y0, y1, thick, STONE, ways, TOP, MEASURED, lod=lod, inside=False, cap=y1 == TOP)
    solid(mesh, Face(face.o - face.n * thick, face.a, -face.n), a, b, FLOOR, TOP, .02, STONE, holes, TOP, MEASURED, lod=lod, inside=False, cap=False)
    for h in pits:
        face.quad(mesh, ((h['a'], h['y0'], -.45), (h['b'], h['y0'], -.45), (h['b'], h['y1'], -.45), (h['a'], h['y1'], -.45)), DARK, MEASURED)


def far_column(mesh, x, z, stands):
    """The same column in few pieces, for the view from afar."""
    e = MEASURED if stands is None else INFERRED
    box(mesh, x - .36, x + .36, FLOOR, FLOOR + .13, z - .36, z + .36, LIGHT, MEASURED)
    cut = stands or 1
    mesh.lathe(x, z, [(FLOOR + .13, .36), (FLOOR + .3, .31), (cut, .27)], LIGHT, MEASURED, 10)
    mesh.lathe(x, z, [(cut, .27), (CAPITAL - .72, .25), (CAPITAL - .12, .36)], LIGHT, e, 10)
    if stands:
        mesh.lathe(x, z, [(cut, .27), (cut + .002, .01)], LIGHT, MEASURED, 10)
    box(mesh, x - .36, x + .36, CAPITAL - .12, CAPITAL, z - .36, z + .36, LIGHT, e)


def lobes(mesh, face, h, thick, lod, count=7, deep=.1):
    """Edge of an arched window cut into round lobes, right through the wall."""
    c, r, y = (h['a'] + h['b']) / 2, h['rise'], h['y1'] - h['rise']
    turn = np.linspace(0, math.pi, count * (6, 3)[lod] + 1)
    edge = [r - .02 - deep * (1 - abs(math.sin(count * t)) ** .7) for t in turn]
    put = lambda q, t, d: face.o + face.a * (c + q * math.cos(t)) + np.array([0, y + q * math.sin(t), 0]) + face.n * d
    for i, (s, t) in enumerate(zip(turn, turn[1:])):
        e, g = edge[i], edge[i + 1]
        for d, way in ((.002, 1), (-thick - .002, -1)):
            q = [put(e, s, d), put(r + .01, s, d), put(r + .01, t, d), put(g, t, d)]
            flat = np.cross(q[1] - q[0], q[2] - q[0]) @ face.n * way > 0
            mesh.quad(*(q if flat else q[::-1]), LIGHT, MEASURED)
        q = [put(e, s, 0), put(g, t, 0), put(g, t, -thick), put(e, s, -thick)]
        inward = put(0, 0, 0) - q[0]
        mesh.quad(*(q if np.cross(q[1] - q[0], q[2] - q[0]) @ inward > 0 else q[::-1]), LIGHT, MEASURED)


def hall(whole, lod):
    """The prayer hall, its walls with the rows of stone as they are."""
    mesh = Mesh()
    walls(mesh, lod)
    row_joints(whole, ahead(-3.92), -5.5)
    rows_of_stone(whole, mesh)


def walls(mesh, lod):
    """The prayer hall. Its walls stand to the top; the two rows of arches and the three vaults are gone."""
    door = hole(-.63, 1.09, .2, 2.92, evidence=MEASURED)
    face = ahead(-3.92)
    pits = [around(x, WIDE, *SOCKET, evidence=MEASURED) for x in (*FRONT_HOLES[-1], *FRONT_HOLES[1])]
    pierced_wall(mesh, face, NE[0], NW[0], .72, [door], pits, lod)
    face.box(mesh, -1.0, 1.46, 2.92, 3.45, 0, .03, LIGHT, MEASURED)
    stones(mesh, face, hole(-.98, 1.44, 2.92, 4.13, rise=1.21), .24, 9, LIGHT, MEASURED, .03)
    for s, p, q in ((-1, NE, SE), (1, NW, SW)):
        f, long = side(p, q, s)
        z = [hole(a - 3.93, b - 3.93, y0, y1, rise=rise, evidence=MEASURED) for a, b, y0, y1, rise in
             ((6.06, 6.72, 3.12, 4.12, .33), (9.6, 10.56, .2, 2.29, 0), (9.66, 10.48, 2.74, 4.18, .41), (13.35, 14.05, 3.14, 4.18, .35))]
        pierced_wall(mesh, f, 0, long, .75, z, [around(u, WIDE, *SOCKET, evidence=MEASURED) for u in SIDE_HOLES], lod)
        for h in (z[0], z[2], z[3]):
            stones(mesh, f, h, .25, 7, LIGHT, MEASURED, .012)
        lobes(mesh, f, z[2], .75, lod)
        f.box(mesh, 9.24 - 3.93, 10.98 - 3.93, 2.29, 2.74, 0, .02, LIGHT, MEASURED)
    niche = hole(-1.105, .205, FLOOR, 2.98, rise=.655, evidence=MEASURED)
    back = behind(-16.05)
    marks = ((BACK_E[0], 1.05), (SE[0] - .01, 1.05), (SE[0], TOP), (SW[0], TOP), (SW[0] + .01, .95), (BACK_W[0], .95))
    solid(mesh, back, SE[0], SW[0], -.3, TOP, .75, STONE, [niche], TOP, MEASURED, lod=lod)
    solid(mesh, back, BACK_E[0], BACK_W[0], BASE, -.3, .75, STONE, (), None, INFERRED, lod=lod, inside=False, cap=False)      # foot; the ground behind the mosque is not measured
    for a, b, h in ((BACK_E[0], SE[0], 1.05), (SW[0], BACK_W[0], .95)):
        solid(mesh, back, a, b, -.3, CORNICE, .6, STONE, (), h, INFERRED, lod=lod)
    for y0, y1, out in ((3.46, 3.83, .26), (2.63, 3.03, .27), (1.76, 2.15, .30), (1.05, 1.39, .28)):     # stones left standing out of the hall corners where the south wall went on
        box(mesh, SE[0] - out, SE[0], y0, y1, -16.03, -15.7, STONE, MEASURED)
    qibla = ahead(-15.3)
    stones(mesh, qibla, niche, .3, 9, LIGHT, MEASURED, .05)
    for a, b in ((-1.59, -1.12), (.22, .69)):                                          # fluted pilasters, frame and moulding round the niche
        qibla.box(mesh, a - .02, b + .02, FLOOR, .3, 0, .13, LIGHT, MEASURED), qibla.box(mesh, a, b, .3, 1.98, 0, .06, LIGHT, MEASURED), qibla.box(mesh, a - .03, b + .02, 1.98, 2.3, 0, .11, LIGHT, MEASURED)
        for k in (.09, .235, .38):
            cord(mesh, qibla, [(a + k, .34), (a + k, 1.96)], lambda t: .045, .058, .035, lod, LIGHT, MEASURED)
    for y0, y1, d in ((3.46, 3.56, .07), (3.56, 3.7, .12), (3.7, 3.76, .16)):
        qibla.box(mesh, -1.62, .72, y0, y1, 0, d, LIGHT, MEASURED)
    c, z, r = -.45, -16.05, .655                                                       # niche, and its round back outside
    a = np.linspace(math.pi, 2 * math.pi, (17, 9)[lod])
    ring = lambda radius, y: [(c + radius * math.cos(t), y, z + radius * math.sin(t)) for t in a]
    k = np.linspace(0, 1.567, (7, 4)[lod])
    out = lambda t, h: np.array([math.cos(h) * math.cos(t), math.sin(h), math.cos(h) * math.sin(t)])
    for radius, sign, y0, y1, color, e in ((r, -1, FLOOR, 2.325, STONE, INFERRED), (1.5, 1, BASE, 3.1, STONE, INFERRED)):
        grid(mesh, [[p, q] for p, q in zip(ring(radius, y0), ring(radius, y1))], [[(sign * math.cos(t), 0, sign * math.sin(t))] * 2 for t in a], color, e)
        flat = 1 if sign < 0 else .6
        grid(mesh, [[out(t, h) * [radius, radius * flat, radius] + [c, y1, z] for h in k] for t in a], [[out(t, h) * sign for h in k] for t in a], PLASTER if sign > 0 else STONE, HYPOTHETICAL if sign > 0 else INFERRED)
    paving(mesh, -6.3, 6.2, -15.3, -4.6, FLOOR, PAVING, INFERRED)
    for t, u in zip(a, a[1:]):                                                        # floor of the niche
        mesh.quad((c, FLOOR, z), (c + r * math.cos(u), FLOOR, z + r * math.sin(u)), (c + r * math.cos(t), FLOOR, z + r * math.sin(t)), (c, FLOOR, z), PAVING, INFERRED)
    paving(mesh, -.63, 1.09, -4.65, -3.92, .2, LIGHT, MEASURED)
    # Two rows of arches.
    for z0, z1, xs in ROWS:
        for i, x in enumerate(xs):
            on_wall = i in (0, 3)
            if lod:
                far_column(mesh, x, (z0 + z1) / 2, None if on_wall else .47)
                continue
            column(mesh, x, (z0 + z1) / 2, FLOOR, CAPITAL, .27, lod, LIGHT, MEASURED, stands=None if on_wall else .47, base=.4, capital=.72, square=1.35)
        spans = [bay(p + .3, q - .3, CAPITAL, CAPITAL, INFERRED, 1.35) for p, q in zip(xs, xs[1:])]
        solid(mesh, ahead(z1), xs[0] - .3, xs[3] + .3, CAPITAL, SPRING, z1 - z0, STONE, spans, None, INFERRED, lod=lod, cap=False)
        for f in (ahead(z1), behind(z0)):
            for h in spans:
                stones(mesh, f, h, .28, (9, 5)[lod], LIGHT, INFERRED, .012)
    east_x, west_x = (lambda z: NE[0] + (SE[0] - NE[0]) * (z + 3.92) / -12.13), (lambda z: NW[0] + (SW[0] - NW[0]) * (z + 3.92) / -12.13)
    for z, k in ((-4.64, -1), (-15.3, 1), *[(q, 1) for _, q, _ in ROWS], *[(p, -1) for p, _, _ in ROWS]):
        box(mesh, -6.1, 6.0, SPRING - .17, SPRING, z, z + k * .1, LIGHT, MEASURED if z in (-4.64, -15.3) else INFERRED)
    for p, q in VAULTS:
        m, half = (p + q) / 2, (q - p) / 2
        a, b = east_x(m), west_x(m)
        barrel(mesh, 'x', m, half, SPRING, CROWN, a + .7, b - .7, lod, PLASTER, HYPOTHETICAL, inside=True)
        barrel(mesh, 'x', m, half + SHELL, SPRING, CROWN + SHELL, a, b, lod, PLASTER, HYPOTHETICAL)
        t, foot = arch(m, half + SHELL, SPRING, CROWN + SHELL), TOP - .02
        w = (half + SHELL) * math.sqrt(1 - ((foot - SPRING) / (CROWN + SHELL - SPRING)) ** 2)
        us = m - w * np.cos(np.linspace(0, math.pi, (15, 9)[lod]))
        for f, back_f in ((left(a), right(a + .72)), (right(b), left(b - .72))):
            for g, low in ((f, foot), (back_f, SPRING)):
                for u, v in zip(us, us[1:]):
                    s = [(u, low, 0), (v, low, 0), (v, t(v), 0), (u, t(u), 0)]
                    g.quad(mesh, s if t(v) > t(u) else s[1:] + s[:1], STONE, HYPOTHETICAL)
    sheet(mesh, [NE, NW, SW, SE], TOP - .04, PLASTER, HYPOTHETICAL, 0)


def build(lod):
    mesh = Mesh()
    porticoes(mesh, lod), porch(mesh, lod), hall(mesh, lod)
    ground(mesh, (-10.1, 10.2, -16, -.05), (-26, 26, -30, 18), -.5, EARTH)
    return finish(mesh, lod, ROUGHNESS, limit=(1.4, 3.8))


def check(v, n, c, f):
    real = v[c[:, 3] == MEASURED]
    for x, z in (NE, NW, (GATE[0], LINE), (GATE[1], LINE), FRONT_E, FRONT_W):
        assert (np.hypot(real[:, 0] - x, real[:, 2] - z) < .05).any(), (x, z)


if __name__ == '__main__':
    save(OUT, build, check, 'Mosque of Qasr al-Hallabat', Path(__file__).name)
