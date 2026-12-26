"""Build assets/ar/amman-citadel-byzantine-church/model.glb: the Byzantine church on the Amman Citadel, 5th to 6th century.

Plan: J. L. Biscop in F. Zayadine, ADAJ 22 (1978), fig. 11; places of the lost southern columns: plan of 1938 in ADAJ 52 (2008), fig. 10.
Heights of what stands: measured in four photographs of 2009 to 2026 that were solved together against the plan.
Numbers and sources: docs/ar/research/amman-citadel-byzantine-church.md
Usage: python tools/ar/build_amman_citadel_byzantine_church.py
"""
import math
from pathlib import Path

import numpy as np

from basilica import nave_roof, screen, table
from church import (HYPOTHETICAL, INFERRED, MEASURED, TILES, TIMBER, Face, Mesh, apse, around, box, disc, east, finish, floor, gable_end, grille, grid, ground,
                    hole, north, place, ring, roof_face, save, shape, shed_roof, solid, south, west)
from solids import abacus, leaf, round_capital, slab

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'amman-citadel-byzantine-church'

# +X runs along the nave towards the apse, +Z is south; 0 is the middle of the west door on the outer face, at the floor of the nave.
FRONT, MOUTH, BACK, AISLE_E = .72, 17.55, 22.2, 18.05
NORTH, NORTH_IN = -7.1, -6.25
SOUTH_W, SOUTH_E, SOUTH_T = 6.39, 7.09, .85                       # the south wall runs at a slight angle: the church is wider in the east
DOOR, DOOR_IN = (-.815, 1.055), (-.93, 1.205)                     # the opening is wider on the inside
# Each column from west to east: x, z, kind of base, start of the shaft, height that stands today (None = only its place is known), bottom and top of the capital, colour.
# Measured in the photograph of 2026; the bases differ because every piece was taken from an older building.
SHAFTS, DUN, ROSY, ORANGE, SAND = (214, 198, 168), (196, 178, 156), (190, 150, 132), (206, 168, 134), (218, 196, 172)
N_ROW = ((2.70, -3.49, 'square', .62, 9, 3.19, 3.86, SHAFTS), (4.76, -3.50, 'round', .42, 9, 3.19, 3.85, DUN), (6.54, -3.57, 'block', .74, .38, 3.19, 3.85, SHAFTS),
         (8.66, -3.60, 'pedestal', .86, .86, 3.19, 3.85, SHAFTS), (10.44, -3.63, 'pedestal', .82, .82, 3.19, 3.85, SHAFTS),
         (12.84, -3.91, 'none', .03, 9, 3.39, 4.05, SHAFTS), (14.9, -3.93, 'none', .03, 9, 3.27, 3.86, SHAFTS))
S_ROW = ((3.13, 2.98, 'square', .42, None, 3.19, 3.85, SHAFTS), (5.15, 2.98, 'square', .42, None, 3.19, 3.85, SHAFTS), (7.27, 2.98, 'square', .42, None, 3.19, 3.85, SHAFTS),
         (9.11, 2.99, 'square', .40, 1.75, 3.19, 3.85, SHAFTS), (11.04, 2.98, 'square', .42, None, 3.19, 3.85, SHAFTS),
         (13.24, 2.89, 'slab', .1, 9, 3.12, 3.79, SAND), (15.39, 2.87, 'slab', .1, 9, 3.20, 3.83, SAND))
SHAFT = .30
JOINT = 1.35                                                     # the second column in the north: red-brown drum below, pale grey-brown above
APSE_X, APSE_Z, APSE_R, APSE_STANDS = 18.06, -.42, 2.88, 1.72
OLD = (14.94, 15.2, -3.5, 2.26)                                  # foundation of an older screen behind the later one
STEP_X, STEP_Z, STEP = 12.6, (-3.35, 1.97), .15
PORCH = ((-1.98, -3.64, 0, .2, .28), (-1.96, -1.54, 0, .205, .31), (-1.94, 1.70, 2.06, .232, .37), (-2.01, 3.98, 0, .2, .28), (-2.04, 5.85, 0, .2, .28), (-2.04, 7.58, 0, .2, .28))
PORCH_Y = .17                                                    # its floor lies a little higher than the nave
# --- Not known: chosen so that the parts above fit together. ---
IMPOST, CROWN, LOW, HIGH, NAVE, RIDGE = 4.05, 4.95, 4.4, 5.9, 7.5, 9.2
PORCH_TOP, PORCH_LOW, PORCH_HIGH = 2.9, 3.3, 4.0
ROW_N, ROW_S, THICK = -3.68, 2.96, .66
MIDDLE, INNER = (ROW_N + ROW_S) / 2, (ROW_S - ROW_N) / 2 + THICK / 2          # middle line of the nave and half its width with the walls

STONE, BLOCK, PLASTER = (214, 194, 158), (212, 190, 152), (232, 222, 202)
RUBBLE = (210, 192, 160)                                          # the low side walls as they stand: small stones
COARSE = (212, 193, 161)                                          # the low front wall: rough stones of every size
CAP, MARBLE, SLABS, GAP, EARTH, IRON = (222, 206, 176), (226, 226, 222), (202, 190, 164), (172, 150, 114), (184, 164, 128), (70, 62, 56)
WHITE, RED, YELLOW, BLUE = (230, 222, 202), (156, 80, 62), (208, 170, 100), (62, 68, 80)
ROUGHNESS = {STONE: .84, RUBBLE: .92, COARSE: .92, BLOCK: .84, PLASTER: .76, SHAFTS: .75, DUN: .65, ROSY: .6, ORANGE: .65, SAND: .75, IRON: .6, GAP: .9, CAP: .68, MARBLE: .35, SLABS: .85, EARTH: .96, WHITE: .5, RED: .5, YELLOW: .5, BLUE: .5, TILES: .85,
             TIMBER: .8}
H = HYPOTHETICAL
N_LINE = ((0, .7), (2.5, .9), (9.8, .9), (12, .96), (AISLE_E, 1.05))              # tops of the side walls today, from west to east
S_LINE = ((0, .72), (2.7, .8), (5.0, .72), (7, .85), (15, 1.05), (AISLE_E, 1.05))


def south_wall(y=0):
    """Outer face of the south wall; u is close to x."""
    d = np.array([AISLE_E, 0, SOUTH_E - SOUTH_W])
    d /= np.linalg.norm(d)
    return Face((0, y, SOUTH_W), d, (-d[2], 0, d[0]))


def base(mesh, x, z, y0, y1, r, wide, color, e, sides):
    """Attic base: two round mouldings with a hollow between them."""
    h = y1 - y0
    mesh.lathe(x, z, [(y0 + h * t, w) for t, w in ((0, wide - .02), (.12, wide), (.32, wide - .02), (.40, r * 1.20), (.56, r * 1.15), (.64, r * 1.26), (.80, r * 1.26), (.88, r * 1.07),
                                                  (1, r * 1.05))], color, e, sides)


def carved(mesh, x, z, y0, y1, r, lod, evidence):
    """Corinthian capital as the reused ones look today: two dense rows of cut acanthus leaves, corners worn short, no scrolls left."""
    if lod:
        return round_capital(mesh, x, z, y0, y1, r, lod, CAP, evidence)
    h = y1 - y0
    mesh.lathe(x, z, [(y0 - .002, r * .9), (y0, r * 1.08), (y0 + .05 * h, r * 1.08), (y0 + .06 * h, r * .92), (y0 + .5 * h, r * .97), (y0 + .74 * h, r * 1.13), (y0 + .86 * h, r * 1.24)], CAP, evidence, 24)

    def acanthus(a, low, tall, wide, lean, start):
        out = np.array([math.cos(a), 0, math.sin(a)])
        side = np.array([-out[2], 0, out[0]])
        foot = np.array([x, y0 + low * h, z]) + out * r * start
        leaf(mesh, foot, out, side, r * wide, tall * h, lean * r, 6, CAP, evidence, .30)
        for t, size in ((.18, .50), (.46, .44)):                      # cut lobes on both sides of the rib
            for k in (-1, 1):
                way = out * .5 + side * k
                way /= np.linalg.norm(way)
                leaf(mesh, foot + side * k * r * wide * .24 + out * (lean * r * t ** 2.2 - .02 * r) + np.array([0, tall * h * t, 0]), way, np.array([-way[2], 0, way[0]]),
                     r * wide * .42, tall * h * size, r * .20, 3, CAP, evidence)

    for j in range(8):
        acanthus(2 * math.pi * j / 8, .06, .40, .78, .24, 1.0), acanthus(2 * math.pi * (j + .5) / 8, .28, .42, .78, .28, .98)
    for q in range(4):                                                # leaves that carried the corner scrolls, and a pair between them
        a = math.pi / 4 + q * math.pi / 2
        acanthus(a, .50, .38, .66, .40, 1.0)
        for k in (-.42, .42):
            acanthus(a + math.pi / 4 + k * .6, .56, .30, .42, .22, 1.02)
    abacus(mesh, x, z, r * 1.24, y0 + .86 * h, y1, 0, lod, CAP, evidence)


def pillar(mesh, x, z, kind, foot, stands, neck, top, color, lod):
    """A reused Roman column. What is missing is worked out from those that stand complete."""
    sides, e = (24, 12)[lod], INFERRED if stands is None else MEASURED
    block = lambda half, y0, y1, k=e, c=CAP: slab(mesh, (x, z), half, half, y0, y1, 0, c, k)
    if kind == 'square':
        block(.47, 0, foot * .36), base(mesh, x, z, foot * .36, foot, SHAFT, .46, CAP, e, sides)
    elif kind == 'round':
        base(mesh, x, z, 0, foot, SHAFT, .49, CAP, e, sides)
    elif kind == 'slab':
        block(.42, 0, foot)
    elif kind == 'block':                                             # a rough block is left; the base on it is lost
        block(.45, 0, stands), base(mesh, x, z, stands, foot, SHAFT, .43, CAP, INFERRED, sides)
    elif kind == 'pedestal':                                          # from the court of the Roman temple
        block(.44, 0, .1), block(.36, .1, foot - .34), block(.40, foot - .34, foot - .29), block(.45, foot - .29, foot - .22)
        base(mesh, x, z, foot - .22, foot, SHAFT, .41, CAP, e, sides)
    size = lambda y: SHAFT * (1.09 - .15 * max(0, y) / neck)
    real = min(neck, max(foot, stands or 0))
    drums = [(foot, min(real, JOINT), ROSY), (JOINT, real, color)] if color == DUN else [(foot, real, color)]
    if stands is None:
        drums, real = [], foot
    for a, b, c, level in [(*d, MEASURED) for d in drums] + [(real, neck, color, INFERRED)]:
        if b - a > .02:
            mesh.lathe(x, z, [(y, size(y)) for y in np.linspace(a, b, (5, 2)[lod])], c, level, sides)
    if real < neck and stands is not None:                            # closes the broken top
        y = stands if kind != 'block' else foot
        mesh.lathe(x, z, [(y, size(y) * .99), (y + .002, .01)], CAP, MEASURED if kind != 'block' else INFERRED, sides)
    carved(mesh, x, z, neck, top, size(neck) * .92, lod, MEASURED if real >= neck else INFERRED)


def rows(mesh, lod):
    for row, z in ((N_ROW, ROW_N), (S_ROW, ROW_S)):
        for x, zc, kind, foot, stands, neck, top, color in row:
            pillar(mesh, x, zc, kind, foot, stands, neck, top, color, lod)
            box(mesh, x - .36, x + .36, top, IMPOST + .002, z - .36, z + .36, CAP, INFERRED)
        xs = [p[0] for p in row]
        e = .33
        points = [FRONT - e, *xs, MOUTH - .4 + e]
        arches = [hole(a + e, b - e, IMPOST, CROWN, rise=min((b - a) / 2 - e, CROWN - IMPOST)) for a, b in zip(points, points[1:])]
        lights = [around((a + b) / 2, .6, 6.1, 7.0, rise=.3) for a, b in list(zip(xs, xs[1:]))[::2]]
        face = south(z + THICK / 2)
        solid(mesh, face, FRONT, MOUTH, IMPOST, HIGH, THICK, PLASTER, arches, None, H, lod=lod, cap=False)
        part = Mesh()                                                 # above the aisle roofs: plaster inside, the stone of the other walls outside
        solid(part, face, FRONT, MOUTH, HIGH, NAVE, THICK, PLASTER, lights, None, H, lod=lod)
        for v, n, c, f in zip(part.v, part.n, part.c, part.f):
            if (n[:, 2] * (1 if z > MIDDLE else -1) > .5).all():
                c[:, :3] = STONE
            mesh.v.append(v), mesh.n.append(n), mesh.c.append(c), mesh.f.append(f + mesh.count)
        mesh.count += part.count
        if not lod:
            for h in lights:
                grille(mesh, face, h, THICK, IRON, H)
        box(mesh, MOUTH - .4, MOUTH, 0, .5, z - .3, z + .3, STONE, MEASURED), box(mesh, MOUTH - .4, MOUTH, .5, IMPOST, z - .3, z + .3, PLASTER, INFERRED)     # half pillar at the apse wall
        box(mesh, FRONT, FRONT + .12, 0, IMPOST, z - .3, z + .3, PLASTER, H)


def tops(mesh, face, u0, u1, line, thick, gaps=(), lod=0, color=None):
    """Upper side of what stands today, so that the low walls do not look hollow when the rest is hidden."""
    line = line if isinstance(line, tuple) else ((u0, line), (u1, line))
    at = lambda u: float(np.interp(u, *zip(*line))) - .004
    marks = sorted({u0, u1, *[u for u, _ in line if u0 < u < u1], *[u for g in gaps for u in g if u0 < u < u1]})
    for a, b in zip(marks, marks[1:]):
        if b - a > .005 and not any(g[0] < (a + b) / 2 < g[1] for g in gaps):
            if lod or not color:
                face.quad(mesh, ((a, at(a), -.01), (b, at(b), -.01), (b, at(b), .01 - thick), (a, at(a), .01 - thick)), color or STONE, MEASURED)
                continue
            us, ds = np.linspace(a, b, max(2, round((b - a) / .24)) + 1), np.linspace(-.01, .01 - thick, 5)          # rough stones, level only at the edges
            up = np.random.default_rng(round(100 * abs(a)) + len(us)).uniform(-.035, .03, (len(us), 5))
            up[0], up[-1], up[:, 0], up[:, -1] = 0, 0, 0, 0
            q = np.array([[face.o + face.a * u + np.array([0, at(u) + up[i, j], 0]) + face.n * d for j, d in enumerate(ds)] for i, u in enumerate(us)])
            k = np.cross(np.gradient(q, axis=0), np.gradient(q, axis=1))
            k *= np.where(k[..., 1:2] < 0, -1, 1) / np.linalg.norm(k, axis=2, keepdims=True)
            grid(mesh, q, k, color, MEASURED)


def slope(z):
    """Height of the aisle walls under their sloping roofs, for the short walls in the west and east."""
    far, near = (-NORTH, -(MIDDLE - INNER)) if z < MIDDLE else (SOUTH_E, MIDDLE + INNER)
    return HIGH - (abs(z) - near) * (HIGH - LOW) / (far - near) - .1


def shell(mesh, lod):
    part = Mesh()
    walls(part, lod)
    for v, c in zip(part.v, part.c):
        for z, inner in zip(DOOR, DOOR_IN):                          # both sides of the west door run at a slant
            near = (v[:, 0] > .05) & (v[:, 0] < FRONT + .012) & (np.abs(v[:, 2] - z) < .012)
            v[near, 2] = z + (inner - z) * np.minimum(v[near, 0] / (FRONT - .01), 1)
        low = (c[:, 3] == MEASURED) & (c[:, :3] == STONE).all(1)
        if (low & (v[:, 0] > FRONT + .02)).all():                    # the side walls as they stand are of small stones
            c[:, :3] = RUBBLE
        elif (low & (v[:, 0] < FRONT + .02)).all() and v[:, 1].max() > .3:
            c[:, :3] = COARSE
    for v, n, c, f in zip(part.v, part.n, part.c, part.f):
        mesh.v.append(v), mesh.n.append(n), mesh.c.append(c), mesh.f.append(f + mesh.count)
    mesh.count += part.count


def walls(mesh, lod):
    k = dict(lod=lod)
    n, s = MIDDLE - INNER, MIDDLE + INNER
    door = hole(*DOOR, 0, 2.6, evidence=None)
    today = ((NORTH, .62), (-.82, .64), (-.815, .66), (1.055, .9), (2.2, .87), (4.2, .75), (SOUTH_W, .72))
    lights = [around(MIDDLE + d, .7, 6.0, 7.1, rise=.35, evidence=H) for d in (-1.3, 1.3)]
    solid(mesh, west(0), n, s, 0, 5.75, FRONT, STONE, [door], today, H, ends=True, **k)
    solid(mesh, west(0), n, s, 5.75, 7.25, FRONT, STONE, lights, None, H, ends=True, **k)
    solid(mesh, west(0), n, s, 7.25, NAVE, FRONT, STONE, (), None, H, ends=True, **k)
    if not lod:
        for w in lights:
            grille(mesh, west(0), w, FRONT, IRON, H)
    gable_end(mesh, 0, -1, MIDDLE, INNER, NAVE, RIDGE - .05, FRONT, STONE, H)
    solid(mesh, west(0), NORTH, n, 0, slope, FRONT, STONE, (), today, H, **k)
    solid(mesh, west(0), s, SOUTH_W, 0, slope, FRONT, STONE, (), today, H, **k)
    tops(mesh, west(0), NORTH, SOUTH_W, today, FRONT, (DOOR,), lod, COARSE)
    box(mesh, -.02, FRONT - .02, -.06, PORCH_Y + .01, *DOOR_IN, STONE, MEASURED)
    for z0, z1, y0, y1 in ((DOOR[0] - .25, DOOR[0] + .002, PORCH_Y, 2.6), (DOOR[1] - .002, DOOR[1] + .25, PORCH_Y, 2.6), (DOOR[0] - .25, DOOR[1] + .25, 2.598, 2.86)):
        box(mesh, -.06, .02, y0, y1, z0, z1, CAP, H)                                      # plain frame round the door
    box(mesh, -.055, FRONT + .01, 2.57, 2.61, DOOR[0] - .01, DOOR[1] + .01, CAP, H)
    box(mesh, -.12, .02, 2.86, 2.95, DOOR[0] - .31, DOOR[1] + .31, CAP, H)
    for z0, z1 in ((DOOR_IN[0] - .07, DOOR_IN[0] - .01), (DOOR_IN[1] + .01, DOOR_IN[1] + .07)):         # its two wings stand open
        box(mesh, FRONT + .02, FRONT + .95, .05, 2.55, z0, z1, TIMBER, H)
    for y0, y1, d in ((NAVE - .26, NAVE - .16, .07), (NAVE - .16, NAVE - .04, .13)):         # cornice below the gable
        box(mesh, -d, .02, y0, y1, n, s, CAP, H)
    # Side walls, each with one door.
    small = lambda *xs: [around(x, .55, 2.6, 3.5, rise=.27, evidence=H) for x in xs]
    solid(mesh, north(NORTH), 0, AISLE_E, 0, LOW, NORTH_IN - NORTH, STONE, [hole(9.9, 11.16, 0, 2.2, leaf=(TIMBER, IRON)), *small(3.0, 6.5, 14.5)], N_LINE, H, **k)
    tops(mesh, north(NORTH), 0, AISLE_E, N_LINE, NORTH_IN - NORTH, ((9.9, 11.16),), lod, RUBBLE), tops(mesh, south_wall(), 0, AISLE_E, S_LINE, SOUTH_T, ((.74, 2.75),), lod, RUBBLE)
    solid(mesh, south_wall(), 0, AISLE_E + .01, 0, LOW, SOUTH_T, STONE, [hole(.74, 2.75, 0, 2.3, leaf=(TIMBER, IRON)), *small(5.0, 8.7, 12.4, 15.6)], S_LINE, H, **k)
    box(mesh, 9.9, 11.16, -.06, .035, NORTH, NORTH_IN, STONE, MEASURED), box(mesh, .74, 2.75, -.06, .035, SOUTH_W - .8, SOUTH_W + .08, STONE, MEASURED)
    for a, b in ((NORTH, n), (s, SOUTH_E)):
        solid(mesh, east(AISLE_E), a, b, 0, slope, .5, STONE, (), 1.0, H, **k)
        tops(mesh, east(AISLE_E), a, b, 1.0, .5)
        shed_roof(mesh, -.2, AISLE_E + .2, (HIGH, n if a < 0 else s), (LOW, NORTH - .1 if a < 0 else SOUTH_E + .1), lod)
        for x in () if lod else np.linspace(1.6, 16.6, 9):
            box(mesh, x - .08, x + .08, LOW - .22, LOW - .05, *((NORTH_IN, n) if a < 0 else (s, 5.75)), TIMBER, H)
    part = Mesh()
    nave_roof(part, lod, 0, BACK, INNER, INNER - .33, NAVE, RIDGE)
    for v in part.v:
        v[:, 2] += MIDDLE
    for v, nn, c, f in zip(part.v, part.n, part.c, part.f):
        mesh.v.append(v), mesh.n.append(nn), mesh.c.append(c), mesh.f.append(f + mesh.count)
    mesh.count += part.count


def east_end(mesh, lod):
    """Round inside, straight outside: built of large blocks from the Roman temple nearby."""
    n, s = MIDDLE - INNER, MIDDLE + INNER
    spring = 3.9
    a, b = APSE_Z - APSE_R, APSE_Z + APSE_R
    for u0, u1 in ((n, a), (b, s)):
        solid(mesh, west(MOUTH), u0, u1, 0, APSE_STANDS, APSE_X - MOUTH, BLOCK, (), APSE_STANDS, H, lod=lod, cap=False, ends=True)
    solid(mesh, west(MOUTH), n, s, APSE_STANDS, NAVE, APSE_X - MOUTH, PLASTER, [hole(a, b, APSE_STANDS, spring + APSE_R, APSE_R)], None, H, lod=lod, ends=True)
    apse(mesh, APSE_X, APSE_Z, APSE_R, .5, 0, APSE_STANDS, spring, lod, STONE, PLASTER, None, rest=H, shell=False)
    k = np.linspace(-np.pi / 2, np.pi / 2, (15, 9)[lod])
    for p, q in zip(k, k[1:]):                                     # the round wall that stands, and the marble in front of it
        for r, y0, y1, color, e in ((APSE_R, 0, APSE_STANDS, BLOCK, MEASURED), (APSE_R - .03, STEP, APSE_STANDS, MARBLE, INFERRED)):
            at = lambda a, y: (APSE_X + r * np.cos(a), y, APSE_Z + r * np.sin(a))
            mesh.quad(at(p, y0), at(q, y0), at(q, y1), at(p, y1), color, e)
        at = lambda a, r: (APSE_X + r * np.cos(a), APSE_STANDS, APSE_Z + r * np.sin(a))
        mesh.quad(at(p, APSE_R - .03), at(q, APSE_R - .03), at(q, APSE_R), at(p, APSE_R), MARBLE, INFERRED)
    for face, u0, u1 in ((east(BACK), n, s), (north(n), AISLE_E - .5, BACK), (south(s), AISLE_E - .5, BACK)):
        solid(mesh, face, u0, u1, 0, NAVE, .6, STONE, (), 1.3, H, lod=lod, ends=True)
    gable_end(mesh, BACK, 1, MIDDLE, INNER, NAVE, RIDGE - .05, .6, STONE, H)
    tops(mesh, west(MOUTH), n, s, APSE_STANDS, APSE_X - MOUTH, ((a, b),)), tops(mesh, east(BACK), n, s, 1.3, .6)
    tops(mesh, north(n), AISLE_E, BACK - .6, 1.3, .6), tops(mesh, south(s), AISLE_E, BACK - .6, 1.3, .6)
    t = np.linspace(-np.pi / 2, np.pi / 2, (17, 9)[lod])
    rim = lambda k, r, h: (APSE_X + r * np.cos(k), h, APSE_Z + r * np.sin(k))
    for p, q in zip(t, t[1:]):
        mesh.quad(rim(p, APSE_R + .55, APSE_STANDS), rim(p, APSE_R, APSE_STANDS), rim(q, APSE_R, APSE_STANDS), rim(q, APSE_R + .55, APSE_STANDS), STONE, MEASURED)
        mesh.triangle((APSE_X, STEP, APSE_Z), rim(q, APSE_R + .02, STEP), rim(p, APSE_R + .02, STEP), SLABS, MEASURED)
    for t0 in (-1, 1):                                             # edge of the marble
        z = APSE_Z + t0 * APSE_R
        q = ((APSE_X, STEP, z), (APSE_X, STEP, z - t0 * .03), (APSE_X, APSE_STANDS, z - t0 * .03), (APSE_X, APSE_STANDS, z))
        mesh.quad(*(q if t0 > 0 else q[::-1]), MARBLE, INFERRED)
    # Raised floor, screen, seats of the clergy and altar.
    box(mesh, STEP_X, APSE_X + .1, 0, STEP, STEP_Z[0] - .1, STEP_Z[1] + .7, SLABS, MEASURED)
    box(mesh, OLD[0], OLD[1], 0, STEP + .03, OLD[2], OLD[3], SLABS, MEASURED)
    x, gate = STEP_X + .15, (-.92, .18)
    screen(mesh, [((x, STEP_Z[0] + .1), (x, gate[0] - .15)), ((x, gate[1] + .15), (x, STEP_Z[1] + .4))], STEP, .95, MARBLE, INFERRED, lod)
    for z in gate:                                                 # two square pillars stood beside the way in
        box(mesh, x - .15, x + .15, STEP, STEP + 1.25, z - .15, z + .15, MARBLE, INFERRED)
        box(mesh, x - .18, x + .18, STEP + 1.25, STEP + 1.32, z - .18, z + .18, MARBLE, H)
    floor(mesh, OLD[1] + .1, 15.8, APSE_Z - 1.5, APSE_Z + 1.5, STEP + .004, WHITE, INFERRED)
    field(mesh, 15.8, APSE_X, APSE_Z - 1.5, APSE_Z + 1.5, STEP + .004, lod, frame=False)
    letters(mesh, 15.55, APSE_Z, STEP + .012)
    for r0, r1, y in ((1.62, 1.98, .42),):
        at = lambda k, r, h: (17.95 + r * np.cos(k), h, APSE_Z + r * np.sin(k))
        for p, q in zip(t, t[1:]):
            mesh.quad(at(p, r0, STEP), at(q, r0, STEP), at(q, r0, y), at(p, r0, y), STONE, MEASURED)
            mesh.quad(at(p, r1, y), at(p, r0, y), at(q, r0, y), at(q, r1, y), STONE, MEASURED)
            mesh.quad(at(q, r1, STEP), at(p, r1, STEP), at(p, r1, y), at(q, r1, y), STONE, MEASURED)
    for z0, z1 in ((APSE_Z - 1.98, APSE_Z - 1.62), (APSE_Z + 1.62, APSE_Z + 1.98)):
        box(mesh, 17.2, 17.95, STEP, .42, z0, z1, STONE, MEASURED)
    table(mesh, 17.0, APSE_Z, STEP, MARBLE, lod)


def porch(mesh, lod):
    z0, z1 = -4.1, 8.0
    for x, z, stand, r, wide in PORCH:                             # round bases that differ in size
        sides, color = (24, 12)[lod], ORANGE if stand else SHAFTS
        foot, real = PORCH_Y + (.30 if stand else .22), stand or PORCH_Y + .23
        base(mesh, x, z, PORCH_Y, foot, r, wide, CAP, MEASURED, sides)
        neck = PORCH_TOP - .4
        for a, b, e in ((foot, real, MEASURED), (real, neck, INFERRED)):
            mesh.lathe(x, z, [(a, r), (b, r * .97)], color, e, sides)
        mesh.lathe(x, z, [(real, r * .99), (real + .002, .01)], CAP, MEASURED, sides)
        round_capital(mesh, x, z, neck, PORCH_TOP, r * .95, lod, CAP, H, lobes=0)
    box(mesh, -2.25, -1.75, PORCH_TOP, PORCH_LOW, z0, z1, TIMBER, H)
    x, y = -2.55, PORCH_LOW - .06
    p = np.array([(x, y, z0 - .2), (x, y, z1 + .2), (0, PORCH_HIGH, z1 + .2), (0, PORCH_HIGH, z0 - .2)], float)
    roof_face(mesh, p, lod)
    down = np.cross(p[1] - p[0], p[2] - p[0])
    down *= -.12 / np.linalg.norm(down)
    for a, b in ((p[1], p[2]), (p[3], p[0])):                      # sides of the roof
        mesh.quad(a + down, b + down, b, a, TIMBER, H)
    floor(mesh, -2.4, 0, z0, 6.4, PORCH_Y, SLABS, MEASURED), floor(mesh, -2.4, 0, 6.4, z1, PORCH_Y, SLABS, INFERRED)
    x, z = PORCH[-1][:2]                                           # the stone under the last base in the south
    box(mesh, x - .32, x + .32, -.06, PORCH_Y + .002, z - .32, z + .32, SLABS, MEASURED)
    for face, u0, u1 in ((west(-2.4), z0, z1), (north(z0), -2.4, 0), (south(z1), -2.4, 0)):
        face.quad(mesh, ((u0, -.06, 0), (u1, -.06, 0), (u1, PORCH_Y, 0), (u0, PORCH_Y, 0)), SLABS, INFERRED)
    if not lod:
        for i in range(17):
            u = z0 + .72 * i
            floor(mesh, -2.4, -.8 if i % 2 else -.02, u, u + .015, PORCH_Y + .004, GAP, INFERRED)


def field(mesh, x0, x1, z0, z1, y, lod, frame=True):
    """White mosaic with rosettes of three leaves and red flowers in slanting rows. The motifs and colours are published, their number is not."""
    if frame:                                                      # outer edge and inner double line as on the excavators' plan
        for i, (d, color) in enumerate(((0, BLUE), (.05, WHITE), (.50, RED), (.56, WHITE), (.62, BLUE), (.68, WHITE))):
            floor(mesh, x0 + d, x1 - d, z0 + d * .95, z1 - d * .95, y + .003 * i, color, INFERRED)
        if not lod:
            for a, b, z in ((x0 + .28, x1 - .28, z0 + .26), (x0 + .28, x1 - .28, z1 - .26)):
                for x in np.linspace(a, b, 34):
                    disc(mesh, x, z, .05, y + .006, RED, INFERRED, 6)
            for x in (x0 + .28, x1 - .28):
                for z in np.linspace(z0 + .26, z1 - .26, 18)[1:-1]:
                    disc(mesh, x, z, .05, y + .006, RED, INFERRED, 6)
        x0, x1, z0, z1, y = x0 + .75, x1 - .75, z0 + .7, z1 - .7, y + .017
    else:
        floor(mesh, x0, x1, z0, z1, y, WHITE, INFERRED)
        y += .003
    size = (.44, .9)[lod]
    nx, nz = max(1, round((x1 - x0) / size)), max(1, round((z1 - z0) / size))
    for i in range(nx):
        for j in range(nz):
            x, z = x0 + (x1 - x0) * (i + .5) / nx, z0 + (z1 - z0) * (j + .5) / nz
            three = (i + j) % 2 == 0
            r, count = ((.15, 3) if three else (.10, 4)) if not lod else ((.2, 3) if three else (.14, 4))
            for m in range(count):
                t = 2 * math.pi * m / count + math.pi
                a, b, c = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)]), np.array([x, z])
                w = .42 if three else .34
                leaf = [c + a * .12 * r, c + a * .45 * r + b * w * r, c + a * .85 * r + b * w * .7 * r, c + a * r, c + a * .85 * r - b * w * .7 * r, c + a * .45 * r - b * w * r]
                shape(mesh, [tuple(q) for q in leaf], y, (BLUE if j % 2 else YELLOW) if three else RED, INFERRED)
                if three and not lod:
                    shape(mesh, [tuple(c + (q - c - a * .55 * r) * .55 + a * .55 * r) for q in leaf], y + .002, WHITE, INFERRED)


GREEK = {'E': ((0, 0, 0, 1), (0, 1, .7, 1), (0, .5, .6, .5), (0, 0, .7, 0)), 'Y': ((.4, 0, .4, 1), (0, 1, 0, .6), (.8, 1, .8, .6), (0, .6, .8, .6)),
         'H': ((0, 0, 0, 1), (.7, 0, .7, 1), (0, .5, .7, .5)), 'F': ((.4, 0, .4, 1), (0, .3, .8, .3), (0, .75, .8, .75), (0, .3, 0, .75), (.8, .3, .8, .75)),
         'W': ((0, .9, 0, .1), (0, 0, .4, 0), (.4, 0, .4, .6), (.4, 0, .8, 0), (.8, .1, .8, .9)), 'Q': ((0, 0, 0, 1), (.7, 0, .7, 1), (0, 0, .7, 0), (0, 1, .7, 1), (.1, .5, .6, .5)),
         'D': ((0, 0, .4, 1), (.4, 1, .8, 0), (0, 0, .8, 0)), 'I': ((.1, 0, .1, 1),), 'A': ((0, 0, .4, 1), (.4, 1, .8, 0), (.2, .4, .6, .4)),
         'C': ((0, .1, 0, .9), (0, 0, .6, 0), (0, 1, .6, 1)), 'P': ((0, 0, 0, 1), (.7, 0, .7, 1), (0, 1, .7, 1)), 'O': ((0, 0, 0, 1), (.7, 0, .7, 1), (0, 0, .7, 0), (0, 1, .7, 1)),
         'U': ((.4, 0, .4, .5), (.4, .5, 0, 1), (.4, .5, .8, 1)), 'K': ((0, 0, 0, 1), (0, .45, .7, 1), (0, .5, .7, 0)), 'M': ((0, 0, 0, 1), (0, 1, .4, .4), (.4, .4, .8, 1), (.8, 1, .8, 0)),
         'T': ((.4, 0, .4, 1), (0, 1, .8, 1)), 'N': ((0, 0, 0, 1), (0, 1, .7, 0), (.7, 0, .7, 1))}


def letters(mesh, x, z, y):
    """Greek line found in the mosaic near the apse: 'was paved with mosaic by the zeal and labours'. Black letters 7 to 8 cm high on white.
    The last word is restored by the excavator. The exact spot is not published."""
    h = .075
    for k, (text, known) in enumerate((('EYHFWQH', 7), ('DIACPOUDHCKAIKAMATWN', 12))):
        u, foot = z - len(text) * h * .5, x - k * .13
        for i, c in enumerate(text):
            for x0, y0, x1, y1 in GREEK[c]:
                a, b = np.array([foot + y0 * h, u + x0 * h]), np.array([foot + y1 * h, u + x1 * h])
                d = (b - a) / np.linalg.norm(b - a) * .006
                n = np.array([-d[1], d[0]])
                shape(mesh, [tuple(a - d - n), tuple(b + d - n), tuple(b + d + n), tuple(a - d + n)], y, BLUE, INFERRED if i < known else H)
            u += h * (1.02 if c != 'I' else .5)


def floors(mesh, lod):
    floor(mesh, FRONT, AISLE_E - .3, NORTH_IN - .1, ROW_N + .5, 0, SLABS, MEASURED), shape(mesh, [(FRONT, ROW_S - .5), (AISLE_E - .3, ROW_S - .5), (AISLE_E - .3, 6.5), (FRONT, 5.8)], 0, SLABS, MEASURED)
    floor(mesh, FRONT, STEP_X, ROW_N + .5, ROW_S - .5, .001, WHITE, INFERRED)
    field(mesh, 1.25, 11.2, -3.0, 2.12, .004, lod)
    if not lod:                                                   # joints between the slabs of the aisles, as an example
        for a, b in ((NORTH_IN, -4.0), (3.4, 5.72)):
            for i in range(26):
                x = FRONT + .65 * i
                if x < MOUTH:
                    floor(mesh, x, x + .015, a, b, .004, GAP, INFERRED)
            for k in (1, 2):
                z = a + (b - a) * k / 3
                floor(mesh, FRONT, MOUTH, z, z + .015, .004, GAP, INFERRED)


def build(lod):
    mesh = Mesh()
    rows(mesh, lod), shell(mesh, lod), east_end(mesh, lod), porch(mesh, lod), floors(mesh, lod)
    ground(mesh, (-2.4, BACK, NORTH, SOUTH_E), (-22, 40, -28, 28), -.06, EARTH)
    place(mesh, (0, 0, 0), 90)
    return finish(mesh, lod, ROUGHNESS, limit=(2.0, 4), light=195)


def check(v, n, c, f):
    real = v[(c[:, 3] == MEASURED) & (v[:, 1] > .2) & (v[:, 1] < 3.42)]
    for x, z in ((PORCH[2][1], -PORCH[2][0]), (N_ROW[0][1], -N_ROW[0][0]), (N_ROW[5][1], -N_ROW[5][0]), (S_ROW[3][1], -S_ROW[3][0])):
        shaft = real[np.hypot(real[:, 0] - x, real[:, 2] - z) < .4]
        assert len(shaft) and abs((shaft[:, 0].max() + shaft[:, 0].min()) / 2 - x) < .01, (x, z)


if __name__ == '__main__':
    save(OUT, build, check, 'Byzantine church, Amman Citadel', Path(__file__).name)
