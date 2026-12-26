"""Build assets/ar/maan-jabal-haroun-church/model.glb: the first monastery church and its chapel on Jabal Harun, late 5th century.

Plan: measured from the excavators' phase plan (Mikkola and others 2008) with the published sizes. Column height: from columns found fallen.
Eaves and roof: read off the excavators' own view of the church, good to about 0.7 m. Standing heights: from the matched photo.
Numbers and sources: docs/ar/research/maan-jabal-harun-monastery-church.md
Usage: python tools/ar/build_maan_jabal_haroun_church.py
"""
import math
from pathlib import Path

import numpy as np

from basilica import footing, slope, table
from church import (HYPOTHETICAL, INFERRED, JOINTS, MEASURED, TILES, TIMBER, Mesh, arcade, around, box, column, east, finish, floor, gable_end, gable_roof, grid, ground,
                    hole, north, place, save, shape, shed_roof, solid, south, west)

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'maan-jabal-haroun-church'

# +X runs along the nave towards the apse, +Z is south; 0 is the inner face of the west wall on the middle line.
XS, ROW, SHAFT, COLUMN = (2.4, 5.0, 7.4, 9.8, 12.3, 14.8, 17.2), 3.5, .275, 3.85
IN_Z, WALL = 6.55, .78
OUT_Z, OUT_W, MOUTH, OUT_E = IN_Z + WALL, -.78, 20.05, 23.7
APSE_R, THICK = 2.6, .56
LOW, HIGH, NAVE, RIDGE = 4.6, 5.9, 7.3, 8.3             # from the excavators' view
SPRING, MW, BACK = 3.6, .4, .7
CH_W, CH_IN, CH_OUT, CH_MOUTH, CH_R = 6.8, 7.4, 13.8, 21.4, 1.45       # chapel: outside and inside of its west wall, north side, apse
CH_LOW, CH_RIDGE = 4.0, 5.3                             # not known
CH_MID = (OUT_Z + CH_OUT) / 2
BEMA_X, BEMA_Z, BEMA = 14.5, 3.2, .2                    # outline on the phase plan; its height is not published

# Heights still standing, read in the matched photo: (place, height).
STANDS_S = ((-.78, .6), (5.0, .9), (10.6, 1.3), (16.4, 1.5), (23.7, 1.26))
STANDS_N = ((-.78, .5), (2.4, .5), (7.85, 1.25), (14.0, 1.6), (23.7, 1.36))
STANDS_W = ((-7.33, .98), (7.33, .6))
STANDS_E = ((-13.8, 1.08), (-9.8, 1.29), (-6.9, 1.36), (-6.1, .9), (-4.6, .92), (-4.3, 1.45), (-.3, 1.56), (3.3, 1.5), (7.33, 1.26))
STANDS_CH = ((6.8, .3), (11.1, .64), (16.1, 1.0), (20.3, 1.32), (23.7, 1.1))
COLUMNS = {(-ROW, 2.4): .85, (-ROW, 5.0): 1.2, (ROW, 12.3): 1.09}       # first columns that are still in their place

STONE, PLASTER, DRUM = (186, 134, 104), (230, 218, 198), (196, 148, 118)
ALTAR = (225, 223, 219)          # the same marble, polished: a little whiter than the walls behind it
MARBLE, MARBLE2, BENCH = (224, 222, 218), (208, 208, 210), (212, 188, 162)
SEAM = (172, 168, 164)
GROUND = (178, 138, 104)
JOINTS[STONE] = (146, 100, 78)
ROUGHNESS = {STONE: .88, PLASTER: .74, DRUM: .82, MARBLE: .35, ALTAR: .3, MARBLE2: .35, SEAM: .6, BENCH: .8, GROUND: .96, TILES: .85, TIMBER: .8, JOINTS[STONE]: .92}
INNER = ROW + THICK / 2
DOOR = hole(15.75, 17.2, 0, 2.2)      # from the church to the chapel
FONT, FONT_Z = 10.6, -10.17


def coat(mesh, face, u0, u1, top, holes, stands, lod, thick=.02):
    """Plaster on an inner wall: worked out as far as the wall stands, a guess above."""
    solid(mesh, face, u0, u1, 0, top, thick, PLASTER, holes, stands, HYPOTHETICAL, lod=lod, cap=False, sure=INFERRED)


def layers(mesh, face, u0, u1, base, top, thick, color, ways, windows, stands, lod, inside=True, sure=MEASURED):
    """Wall with a row of arched windows. The rows below and above the windows stay whole, so that their stones are drawn in full."""
    low, high = min(w['y0'] for w in windows) - .08, max(w['y1'] for w in windows) + .08
    solid(mesh, face, u0, u1, base, low, thick, color, ways, stands, HYPOTHETICAL, lod=lod, cap=False, inside=inside, sure=sure)
    solid(mesh, face, u0, u1, low, high, thick, color, windows, None, HYPOTHETICAL, lod=lod, cap=False, inside=inside)
    solid(mesh, face, u0, u1, high, top, thick, color, (), None, HYPOTHETICAL, lod=lod, cap=False, inside=inside)


def rafters(mesh, s, inner, wall, x0, x1, count, lod):
    """Sloping beams under the boards of an aisle roof."""
    if lod:
        return
    a, b = (s * (inner - .02), HIGH - .16), (s * wall, slope(wall, inner, OUT_Z, HIGH, LOW) - .02)
    for x in np.linspace(x0, x1, count):
        u, w = x - .07, x + .07
        p = [(u, a[1] - .18, a[0]), (w, a[1] - .18, a[0]), (w, b[1] - .18, b[0]), (u, b[1] - .18, b[0])]
        q = [(k[0], k[1] + .18, k[2]) for k in p]
        if s < 0:
            p, q = p[::-1], q[::-1]
        mesh.quad(*p, TIMBER, HYPOTHETICAL)
        mesh.quad(*((p[1], q[1], q[2], p[2]) if s > 0 else (p[2], q[2], q[3], p[3])), TIMBER, HYPOTHETICAL)
        mesh.quad(*((p[3], q[3], q[0], p[0]) if s > 0 else (p[0], q[0], q[1], p[1])), TIMBER, HYPOTHETICAL)


def church(mesh, lod):
    e = HYPOTHETICAL
    lights = [around(x, .55, 6.05, 6.95, rise=.27, evidence=e) for x in (1.2, 4.9, 8.6, 12.3, 16.0, 19.0)]
    for s in (-1, 1):
        z = s * ROW
        for x in XS:
            h = COLUMNS.get((z, x))
            if lod and not h:                           # rebuilt ones inside the church, seen from afar
                mesh.lathe(x, z, [(0, SHAFT * 1.32), (.24, SHAFT * 1.2), (.3, SHAFT), (COLUMN - .45, SHAFT * .92)], DRUM, INFERRED, 8)
                mesh.lathe(x, z, [(COLUMN - .45, SHAFT * .95), (COLUMN - .1, SHAFT * 1.32)], DRUM, e, 8)
                box(mesh, x - SHAFT * 1.38, x + SHAFT * 1.38, COLUMN - .1, COLUMN, z - SHAFT * 1.38, z + SHAFT * 1.38, DRUM, e)
                continue
            column(mesh, x, z, 0, COLUMN, SHAFT, lod, DRUM, MEASURED if h else INFERRED, stands=h, base=.3, capital=.45, square=1.5, known=e)
        arcade(mesh, .5, MOUTH, XS, z, THICK, COLUMN, COLUMN + .95, NAVE, SHAFT, lod, PLASTER, None, e, lights)
        layers(mesh, south(INNER + .02) if s > 0 else north(-INNER - .02), OUT_W - .01, OUT_E + .01, HIGH - .3, NAVE, .018, STONE, (), lights, None, lod, inside=False)
        box(mesh, 0, .5, 0, .7, z - .3, z + .3, STONE, MEASURED)
        box(mesh, 0, .515, 0, COLUMN, z - .315, z + .315, PLASTER, INFERRED)
        solid(mesh, west(0), *sorted((z - .28, z + .28)), COLUMN, NAVE, .5, PLASTER, (), None, e, lod=lod, cap=False)
        for x0, x1 in ((0, MOUTH - .3),) if s > 0 else ((0, DOOR['a'] - .1), (DOOR['b'] + .1, MOUTH - .3)):
            box(mesh, x0, x1, 0, .42, *sorted((s * (IN_Z - .45), s * IN_Z)), BENCH, MEASURED)
        # outer wall and roof of the aisle
        small = [around(x, .5, 2.7, 3.5, rise=.25, evidence=e) for x in ((3, 8, 13, 18) if s > 0 else (3, 5.6))]
        ways, stands = [] if s > 0 else [DOOR], STANDS_S if s > 0 else STANDS_N
        layers(mesh, south(OUT_Z) if s > 0 else north(-OUT_Z), OUT_W, OUT_E, 0, LOW, WALL, STONE, ways, small, stands, lod)
        layers(mesh, south(IN_Z) if s > 0 else north(-IN_Z), .02, OUT_E - BACK, 0, LOW, .02, PLASTER, ways, small, stands, lod, sure=INFERRED)
        shed_roof(mesh, OUT_W - .2, OUT_E + .2, (HIGH, s * INNER), (LOW, s * (OUT_Z + .1)), lod)
        rafters(mesh, s, INNER, IN_Z, 1.2, OUT_E - 1.6, 9, lod)
    box(mesh, DOOR['a'], DOOR['b'], -.05, .034, -OUT_Z, -IN_Z, STONE, MEASURED)
    gable_roof(mesh, OUT_W - .3, OUT_E + .3, 0, INNER + .02, NAVE, RIDGE, lod)
    for x in () if lod else np.linspace(1.2, OUT_E - 1.6, 8):
        box(mesh, x - .1, x + .1, NAVE - .24, NAVE - .02, -INNER + .1, INNER - .1, TIMBER, e)
    west_wall(mesh, lod)
    east_end(mesh, lod)
    raised_floor(mesh, lod)


def west_wall(mesh, lod):
    e = HYPOTHETICAL
    doors = [around(z, w, 0, h) for z, w, h in ((-4.8, 1.2, 2.3), (.1, 1.75, 3.0), (4.6, 1.0, 2.2))]
    light = around(.1, .8, 5.5, 6.3, evidence=e)
    fall = lambda z: slope(z, INNER, OUT_Z, HIGH, LOW)
    for w in doors:
        box(mesh, OUT_W - .03, 0, -.05, .034, w['a'], w['b'], STONE, MEASURED)
    for a, b, top, ways in ((-INNER, INNER, NAVE, [doors[1], light]), (-OUT_Z, -INNER, fall, doors[:1]), (INNER, OUT_Z, fall, doors[2:])):
        solid(mesh, west(OUT_W), a, b, 0, top, WALL, STONE, ways, STANDS_W, e, lod=lod, inside=False)
        solid(mesh, east(0), a, b, 0, .6, .01, STONE, [w for w in ways if w['y0'] == 0], .6, e, lod=lod, cap=False, inside=False)
        coat(mesh, west(0), max(a, -IN_Z), min(b, IN_Z), top, ways, STANDS_W, lod)
    gable_end(mesh, OUT_W, -1, 0, INNER, NAVE, RIDGE - .05, WALL, STONE, e, PLASTER)


def hollow(mesh, x, z, r, spring, stands, back, lod):
    """Half-round end: bare stone as far as it stands, plaster in front of it, and a half dome."""
    n = (20, 10)[lod]
    angle = np.linspace(-math.pi / 2, math.pi / 2, n + 1)
    at = lambda a, q, y: (x + q * math.cos(a), y, z + q * math.sin(a))
    for a, b in zip(angle, angle[1:]):
        for q, y0, y1, color, known in ((r + .02, 0, stands, STONE, MEASURED), (r, 0, stands, PLASTER, INFERRED), (r, stands, spring, PLASTER, HYPOTHETICAL)):
            mesh.quad(at(a, q, y0), at(b, q, y0), at(b, q, y1), at(a, q, y1), color, known)
        mesh.quad(at(a, r + .02, stands), at(b, r + .02, stands), (back, stands, at(b, r + .02, 0)[2]), (back, stands, at(a, r + .02, 0)[2]), STONE, MEASURED)
    rise = np.linspace(0, math.pi / 2, (9, 5)[lod])
    grid(mesh, [[(x + r * math.cos(t) * math.cos(a), spring + r * math.sin(t), z + r * math.cos(t) * math.sin(a)) for t in rise] for a in angle[::-1]],
         [[(-math.cos(t) * math.cos(a), -math.sin(t), -math.cos(t) * math.sin(a)) for t in rise] for a in angle[::-1]], PLASTER, HYPOTHETICAL)


def east_end(mesh, lod):
    e, r = HYPOTHETICAL, APSE_R - .15
    fall = lambda z: slope(z, INNER, OUT_Z, HIGH, LOW)
    front = 1.75
    for a, b in ((-INNER, -r - .02), (r + .02, INNER)):
        solid(mesh, west(MOUTH), a, b, 0, front, MW - .02, STONE, (), front, e, lod=lod, ends=True)
    coat(mesh, west(MOUTH - .015), -INNER, INNER, NAVE, [hole(-r, r, 0, SPRING + r, r)], front, lod, MW + .015)
    for a, b, z, w, h in ((-IN_Z, -INNER, -4.9, 1.35, 2.3), (INNER, IN_Z, 4.86, .87, 2.1)):
        way = around(z, w, 0, h, evidence=INFERRED)
        for u0, u1 in ((a, way['a'] - .02), (way['b'] + .02, b)):
            solid(mesh, west(MOUTH), u0, u1, 0, 1.6, MW - .02, STONE, (), 1.6, e, lod=lod, ends=True)
        coat(mesh, west(MOUTH - .015), a, b, fall, [way], 1.6, lod, MW + .015)
        s = 1 if z > 0 else -1                          # wall between the side room and the apse
        inner = 3.05
        box(mesh, MOUTH + MW, OUT_E - BACK, 0, 1.3, *sorted((s * (r + .02), s * inner)), STONE, MEASURED)      # solid as far as the apse
        solid(mesh, south(s * inner + .015) if s > 0 else north(s * inner - .015), MOUTH + MW, OUT_E - BACK, 0, fall(INNER) - .1, .03, PLASTER, (), 1.3, e, lod=lod, cap=False, sure=INFERRED)
        coat(mesh, west(OUT_E - BACK - .02), *sorted((s * inner, s * IN_Z)), lambda q: slope(max(abs(q), INNER), INNER, OUT_Z, HIGH, LOW), (), 1.3, lod)
    for a, b, top in ((-INNER, INNER, NAVE), (-OUT_Z, -INNER, fall), (INNER, OUT_Z, fall)):
        solid(mesh, east(OUT_E), a, b, 0, top, BACK, STONE, (), STANDS_E, e, lod=lod, cap=False)
    gable_end(mesh, OUT_E, 1, 0, INNER, NAVE, RIDGE - .05, BACK, STONE, e, PLASTER)
    gable_end(mesh, MOUTH + MW, 1, 0, INNER, NAVE, RIDGE - .05, MW + .015, PLASTER, e)
    hollow(mesh, MOUTH + MW, 0, r, SPRING, 1.45, OUT_E - BACK, lod)
    n = (20, 10)[lod]                                   # two steps of seats round the apse
    a = np.linspace(-np.pi / 2, np.pi / 2, n + 1)
    at = lambda q, t, y: (MOUTH + MW + q * np.cos(t), y, q * np.sin(t))
    for p, q in zip(a, a[1:]):
        for k, r0 in enumerate((r - .8, r - .4)):
            y0, y1 = .38 * k, .38 * (k + 1)
            mesh.quad(at(r0, p, y0), at(r0, q, y0), at(r0, q, y1), at(r0, p, y1), BENCH, MEASURED)
            mesh.quad(at(r0, p, y1), at(r0, q, y1), at(r0 + .4, q, y1), at(r0 + .4, p, y1), BENCH, MEASURED)


def slabs(mesh, x0, x1, z0, z1, y, evidence=INFERRED, long=.98, wide=.58, free=()):
    """Joints of a floor of marble slabs. The size follows the slabs in the plan of the ruin, the layout is an example. free: places without joints (x0, x1, z0, z1), cut out exactly."""
    g = .006

    def left(a, b, holes):
        """What remains of the line a..b without the holes."""
        for c, d in sorted(holes):
            if a < c < b:
                yield a, c
            if c < b:
                a = max(a, d)
        if a < b:
            yield a, b

    n = max(1, round((z1 - z0) / wide))
    m = max(1, round((x1 - x0) / long))
    w, k = (z1 - z0) / n, (x1 - x0) / m
    for j in range(n + 1):
        z = z0 + w * j
        for i in range(m):
            for u, v in left(x0 + k * i, x0 + k * (i + 1), [(a, b) for a, b, c, d in free if c < z < d]) if j < n else ():
                floor(mesh, u, v, z - g, z + g, y, SEAM, evidence)
            x = x0 + k * (i + (0 if j % 2 else .5))
            for u, v in left(z, z + w, [(c, d) for a, b, c, d in free if a < x < b]) if j < n and x0 < x < x1 else ():
                floor(mesh, x - g, x + g, u, v, y, SEAM, evidence)


def screen(mesh, runs, y, height, lod, gap=1.25):
    """Low marble screen: posts with knobs and plain slabs in raised frames. The pieces were found; their shape and place are examples."""
    for (ax, az), (bx, bz) in runs:
        long = math.hypot(bx - ax, bz - az)
        n = max(1, round(long / gap))
        ux, uz = (bx - ax) / long, (bz - az) / long
        for i in range(n + 1):
            x, z = ax + (bx - ax) * i / n, az + (bz - az) * i / n
            box(mesh, x - .07, x + .07, y, y + height + .06, z - .07, z + .07, MARBLE, INFERRED)
            if not lod:
                mesh.lathe(x, z, [(y + height + .06, .045), (y + height + .09, .03), (y + height + .13, .052), (y + height + .18, .048), (y + height + .21, .0)], MARBLE, HYPOTHETICAL, 10)
            if i == n:
                break
            p, q = .07, long / n - .07
            for lo, hi, d in ((0, .09, .045), (.09, height - .09, .028), (height - .09, height, .045)):
                cx, cz = sorted((x + ux * p, x + ux * q)), sorted((z + uz * p, z + uz * q))
                box(mesh, cx[0] - abs(uz) * d, cx[1] + abs(uz) * d, y + lo, y + hi, cz[0] - abs(ux) * d, cz[1] + abs(ux) * d, MARBLE, INFERRED)


def raised_floor(mesh, lod):
    """Raised place for the altar. The plan gives its outline, the report its marble; the height of one step is a guess."""
    c = MOUTH + MW
    box(mesh, BEMA_X, c, 0, BEMA, -BEMA_Z, BEMA_Z, MARBLE, INFERRED)
    r = APSE_R - .15 - .8
    shape(mesh, [(c + r * math.cos(t), r * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, (14, 8)[lod])], BEMA, MARBLE, INFERRED)
    if not lod:
        slabs(mesh, BEMA_X + .02, c, -BEMA_Z + .02, BEMA_Z - .02, BEMA + .004)
    x, z = BEMA_X + .12, BEMA_Z - .12
    screen(mesh, (((x, -z), (x, -.7)), ((x, .7), (x, z)), ((x, -z), (MOUTH - .8, -z)), ((x, z), (MOUTH - .8, z))), BEMA, .9, lod)
    table(mesh, 18.3, 0, BEMA, ALTAR, lod)


def chapel(mesh, lod):
    e, half, back = HYPOTHETICAL, (CH_OUT - OUT_Z) / 2, .4
    low = [around(x, .5, 2.3, 3.1, rise=.25, evidence=e) for x in (10, 14, 18)]
    layers(mesh, north(-CH_OUT), CH_W, OUT_E, 0, CH_LOW, WALL, STONE, (), low, STANDS_CH, lod)
    solid(mesh, west(CH_W), -CH_OUT, -OUT_Z, 0, CH_LOW, CH_IN - CH_W, STONE, (), .3, e, lod=lod, cap=False)
    solid(mesh, east(OUT_E), -CH_OUT, -OUT_Z, 0, CH_LOW, back, STONE, (), STANDS_E, e, lod=lod, cap=False)
    gable_end(mesh, CH_W, -1, -CH_MID, half, CH_LOW, CH_RIDGE - .05, CH_IN - CH_W, STONE, e, PLASTER)
    gable_end(mesh, OUT_E, 1, -CH_MID, half, CH_LOW, CH_RIDGE - .05, back, STONE, e, PLASTER)
    gable_end(mesh, CH_MOUTH + .35, 1, -CH_MID, half, CH_LOW, CH_RIDGE - .05, .365, PLASTER, e)
    gable_roof(mesh, CH_W - .3, OUT_E + .3, -CH_MID, half, CH_LOW, CH_RIDGE, lod, out=.02)
    for x in () if lod else np.linspace(CH_IN + 1.2, CH_MOUTH - 1.2, 6):
        box(mesh, x - .08, x + .08, CH_LOW - .20, CH_LOW - .02, -CH_OUT + WALL, -OUT_Z, TIMBER, e)
    n0 = -CH_OUT + WALL
    layers(mesh, north(n0), CH_IN, OUT_E - back, 0, CH_LOW, .02, PLASTER, (), low, STANDS_CH, lod, sure=INFERRED)
    coat(mesh, north(-OUT_Z - .02), CH_IN, OUT_E - back, CH_LOW, [DOOR], STANDS_N, lod, .015)
    coat(mesh, west(CH_IN), n0, -OUT_Z, CH_LOW, (), .3, lod)
    # End wall: the apse between two cupboards, each with three shelves.
    z = -(CH_MID - .38)
    x, deep = CH_MOUTH, 1.0
    nooks = [(n0 + .04, n0 + .92), (-OUT_Z - .96, -OUT_Z - .08)]
    ways = [hole(a, b, .2, 2.45, evidence=INFERRED) for a, b in nooks]     # low sill as in the photo of January 2026
    for a, b, high in ((nooks[0][1] + .02, z - CH_R - .02, 1.1), (z + CH_R + .02, nooks[1][0] - .02, 1.2)):      # heights read in the photo
        solid(mesh, west(x), a, b, 0, high, .33, STONE, (), high, e, lod=lod, ends=True)
    coat(mesh, west(x - .015), n0, -OUT_Z, CH_LOW, [hole(z - CH_R, z + CH_R, 0, 2.2 + CH_R, CH_R), *ways], 1.1, lod, .365)
    for (a, b), way in zip(nooks, ways):
        x1 = x + deep
        west(x1).quad(mesh, ((a, .2, 0), (b, .2, 0), (b, 2.45, 0), (a, 2.45, 0)), PLASTER, INFERRED)
        mesh.quad((x + .35, .2, a), (x1, .2, a), (x1, 2.45, a), (x + .35, 2.45, a), PLASTER, INFERRED)
        mesh.quad((x1, .2, b), (x + .35, .2, b), (x + .35, 2.45, b), (x1, 2.45, b), PLASTER, INFERRED)
        mesh.quad((x + .35, 2.45, a), (x1, 2.45, a), (x1, 2.45, b), (x + .35, 2.45, b), PLASTER, INFERRED)
        mesh.quad((x + .35, .2, b), (x1, .2, b), (x1, .2, a), (x + .35, .2, a), PLASTER, INFERRED)
        # Shelves are thick slabs of the same banded sandstone. The two lower ones lie in place in the southern cupboard; the third is only counted in the report.
        for y, e2 in (.62, INFERRED), (1.14, INFERRED), (1.70, HYPOTHETICAL):
            box(mesh, x + .10, x1 - .01, y, y + .08, a - .01, b + .01, BENCH, e2)
    hollow(mesh, x + .35, z, CH_R, 2.2, .9, OUT_E - back, lod)
    for a, b in ((nooks[0][1] + .02, z - CH_R - .02), (z + CH_R + .02, nooks[1][0] - .02)):      # solid between the apse and the cupboards
        box(mesh, x + .35, OUT_E - back, 0, .9, a, b, STONE, MEASURED)
    table(mesh, 20.2, z, 0, ALTAR, lod, (.3, .5))
    box(mesh, DOOR['a'] - .1, DOOR['b'] + .1, 0, .2, -OUT_Z - .52, -OUT_Z - .02, BENCH, MEASURED)
    font(mesh, lod)


def font(mesh, lod):
    """The first font: a basin in the shape of a cross, let into the rock in an eight-sided pit, with a built rim."""
    x, z, deep, rim = FONT, FONT_Z, .6, .3
    a, b, t = .445, .46, .16                            # half length along x and z, half width of an arm
    cross = [(a, -t), (a, t), (t, t), (t, b), (-t, b), (-t, t), (-a, t), (-a, -t), (-t, -t), (-t, -b), (t, -b), (t, -t)]
    ring8 = [(.72 * math.cos(math.pi / 8 + math.pi / 4 * k), .72 * math.sin(math.pi / 8 + math.pi / 4 * k)) for k in range(8)]
    p = [(x + u, z + v) for u, v in cross]
    for (ax, az), (bx, bz) in zip(p, p[1:] + p[:1]):    # inside of the basin
        for y0, y1, known in ((rim - deep, 0, MEASURED), (0, rim, INFERRED)):
            mesh.quad((ax, y0, az), (bx, y0, bz), (bx, y1, bz), (ax, y1, az), PLASTER, known)
    for u0, u1, v0, v1 in ((-a, a, -t, t), (-t, t, t, b), (-t, t, -b, -t)):
        floor(mesh, x + u0, x + u1, z + v0, z + v1, rim - deep, PLASTER, MEASURED)
    o = [(x + u, z + v) for u, v in ring8]
    for (ax, az), (bx, bz) in zip(o, o[1:] + o[:1]):    # outside of the rim
        mesh.quad((bx, 0, bz), (ax, 0, az), (ax, rim, az), (bx, rim, bz), STONE, INFERRED)
    # top of the rim: between the eight sides and the cross
    out = lambda ang: .72 * math.cos(math.pi / 8) / math.cos((ang + math.pi / 8) % (math.pi / 4) - math.pi / 8)
    angles = sorted({*(math.atan2(v, u) % (2 * math.pi) for u, v in cross), *(math.pi / 8 + math.pi / 4 * k for k in range(8)), 0.0})
    def inner(ang):
        c, s = abs(math.cos(ang)), abs(math.sin(ang))
        best = 0
        for hu, hv in ((a, t), (t, b)):
            best = max(best, min(hu / c if c > 1e-9 else 9, hv / s if s > 1e-9 else 9))
        return best
    for p0, p1 in zip(angles, angles[1:] + [2 * math.pi]):
        q = [(x + f(g) * math.cos(g), rim, z + f(g) * math.sin(g)) for f, g in ((inner, p0 + 1e-7), (out, p0), (out, p1), (inner, p1 - 1e-7))]
        mesh.quad(*q[::-1], PLASTER, INFERRED)


def floors(mesh, lod):
    floor(mesh, OUT_W - .1, OUT_E - .3, -OUT_Z + .02, IN_Z + .1, 0, MARBLE2, MEASURED)
    x, z, a, b, t = FONT, FONT_Z, .445, .46, .16         # the floor of the chapel leaves the cross of the font open
    x0, x1, z0, z1 = CH_IN - .1, OUT_E - .3, -CH_OUT + .5, -OUT_Z + .02
    for u0, u1, v0, v1 in ((x0, x - a, z0, z1), (x + a, x1, z0, z1), (x - a, x + a, z0, z - b), (x - a, x + a, z + b, z1),
                           (x - a, x - t, z - b, z - t), (x - a, x - t, z + t, z + b), (x + t, x + a, z - b, z - t), (x + t, x + a, z + t, z + b)):
        floor(mesh, u0, u1, v0, v1, 0, MARBLE2, MEASURED)
    if lod:
        return
    slabs(mesh, .05, BEMA_X, -ROW + .3, ROW - .3, .004)
    for s0, s1 in ((-IN_Z + .47, -ROW - .3), (ROW + .3, IN_Z - .47)):
        slabs(mesh, .05, MOUTH - .05, s0, s1, .004)
    slabs(mesh, CH_IN + .03, CH_MOUTH + .3, -CH_OUT + WALL + .02, -OUT_Z - .03, .004, free=((x - .47, x + .47, z - .47, z + .47), (DOOR['a'] - .1, DOOR['b'] + .1, -OUT_Z - .52, -OUT_Z)))


def build(lod):
    mesh = Mesh()
    church(mesh, lod)
    chapel(mesh, lod)
    floors(mesh, lod)
    # Skirt round the outline of both buildings; a side between them would show inside the chapel.
    footing(mesh, ((south(OUT_Z), OUT_W, OUT_E), (east(OUT_E), -CH_OUT, OUT_Z), (north(-CH_OUT), CH_W, OUT_E), (west(CH_W), -CH_OUT, -OUT_Z),
                   (north(-OUT_Z), OUT_W, CH_W), (west(OUT_W), -OUT_Z, OUT_Z)), STONE)
    ground(mesh, (OUT_W, OUT_E, -CH_OUT, OUT_Z), (-22, 42, -34, 28), -.05, GROUND)
    place(mesh, (17.65, 0, -10.2), 90)
    return finish(mesh, lod, ROUGHNESS, limit=(2.0, 4), light=205)


def check(v, n, c, f):
    assert abs(v[c[:, 3] >= HYPOTHETICAL][:, 1].max() - RIDGE) < .2
    real = v[c[:, 3] == MEASURED]
    assert abs(real[:, 0].min() - (10.2 - CH_OUT)) < .05 and abs(real[:, 0].max() - (10.2 + OUT_Z)) < .05


if __name__ == '__main__':
    save(OUT, build, check, 'Monastery church on Jabal Harun', Path(__file__).name)
