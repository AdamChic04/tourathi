"""Build assets/ar/mafraq-umm-al-jimal-cathedral/model.glb: the church called the Cathedral at Umm al-Jimal, about AD 557.

Plan: Howard Butler 1913, ill. 158, with his printed sizes. Heights of what stands: measured in six photographs
of November 2025 that were solved together against that plan.
Numbers and sources: docs/ar/research/mafraq-umm-al-jimal-cathedral.md
Usage: python tools/ar/build_mafraq_umm_al_jimal_cathedral.py
"""
from pathlib import Path

import numpy as np

from basilica import nave_roof, screen, table
from church import (HYPOTHETICAL, INFERRED, MEASURED, TILES, TIMBER, Mesh, apse, around, box, carpet, column, east, finish, floor, gable_end, ground,
                    hole, north, place, save, solid, south, west)

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'mafraq-umm-al-jimal-cathedral'

# +X runs along the nave towards the apse, +Z is south; 0 is on the outer face of the west wall in the middle of the plan, at the floor of the nave.
FRONT, CROSS, CROSS_T, BACK, BACK_T = 1.5, 24.2, .9, 30.4, .85       # west wall (two walls built against each other), wall with the apse, straight east wall
NORTH, NORTH_IN, SOUTH, SOUTH_IN = -8.7, -8.0, 8.1, 7.35
DOORS = ((-7.02, -5.85), (-1.02, .44), (5.09, 6.24))
LINTELS = (2.25, 2.27, 2.37)
# Over both side doors the outer wall has lost its lintel. North: a hollow, closed by a dark slab. South: open to the top; behind it one sees
# the slab between the two walls (from inside it also hangs below the inner lintel) and a row of stones on it.
HOLLOW, SLAB_N, SLAB_S, ON_SLAB = (-7.0, -5.57, 2.25, 2.7), (-7.3, -5.55, 2.7, 2.94), (5.07, 6.26, 1.9, 2.4), (4.95, 6.24, 2.41, 2.7)
ROW_N, ROW_S, WALL = -3.85, 3.4, .78                                 # middle lines of the two rows of pillars
PILLARS = (7.65, 13.17, 18.83)                                       # west faces; .82 long
LONG, WIDE, CAP = .82, .76, 2.03
MIDDLES = {(-1, 0): -3.6, (1, 0): 3.28, (-1, 2): -4.3, (1, 2): 3.27}      # measured middles of the pillars that stand; they are not quite in line
STUMPS = {(-1, 0): 1.0, (1, 0): 1.04, (-1, 2): .9, (1, 2): 1.1}       # height of the pillars today; the others are only on the plan
MOUTH = (-3.55, 3.30)                                                # 6.85 wide
APSE_X, APSE_Z, APSE_R, APSE_STANDS = 26.35, -.13, 3.12, 2.95
STEPS = ((20.91, -4.19, 4.22, .17), (21.24, -3.85, 3.88, .46))
PORCH, PORCH_N, PORCH_S, PORCH_CAP = -2.35, (NORTH, -7.05), (6.5, 8.7), 2.6
START, START_N = ((6.14, 3.9), (6.5, 3.92)), -6.66                                   # first stones of the last arch, seen in the photograph; how deep they are is not
COLUMNS = (-4.6, -1.7, 1.1, 3.95)
CORBEL = (5.1, 5.3)                                                  # stones that stick out at the top of the north-west corner
SMALL = (21.6, -14.1)                                                # corner of the small building on the north side
# --- Not known: chosen like the West Church of the same town, or so that the parts fit together. ---
CROWN, AISLE, NAVE, RIDGE, PORCH_TOP, SMALL_TOP = 4.45, 5.55, 8.6, 10.3, 4.9, 3.4
INNER, MIDDLE = (ROW_S - ROW_N) / 2 + WALL / 2, (ROW_N + ROW_S) / 2

ASHLAR, ROUGH, TRIM, SLABS, WEDGE = (103, 97, 90), (90, 85, 79), (117, 110, 101), (95, 90, 84), (109, 102, 94)
WHITE, RED, OCHRE, BLUE, FLOOR, EARTH = (222, 211, 186), (150, 72, 56), (200, 156, 88), (86, 96, 104), (176, 160, 136), (150, 132, 108)
MARBLE = (218, 213, 203)
SEAM = (64, 59, 54)                                                  # dark line between two wedge stones
LICHEN = (131, 122, 110)                                             # today's skin of some stones on the west side
ROUGHNESS = {ASHLAR: .6, LICHEN: .85, ROUGH: .74, TRIM: .58, SLABS: .95, WEDGE: .62, SEAM: .9, MARBLE: .45, WHITE: .5, RED: .5, OCHRE: .5, BLUE: .5, FLOOR: .7, EARTH: .97, TILES: .85, TIMBER: .8}
H = HYPOTHETICAL

# What stands today: (place along the wall, height). Stretches that no photograph lets us measure are estimated and marked as inferred.
WEST_LINE = ((NORTH, 3.65), (-7.8, 3.7), (-7.77, 4.96), (-7.12, 4.96), (-7.11, 4.75), (-6.68, 4.75), (-6.67, 4.62), (-4.94, 4.66), (-4.93, 4.4), (-4.36, 4.36), (-4.35, 4.05), (-3.84, 3.93), (-3.83, 3.74),
             (-2.94, 3.74), (-2.93, 3.38), (-2.15, 3.38), (-2.14, 3.18), (-1.5, 3.13), (-1.49, 2.97), (-1.02, 2.97), (-1.01, 2.69), (.91, 2.69), (.92, 3.22), (1.33, 3.25), (1.34, 3.56), (2.65, 3.6),
             (2.66, 3.83), (4.0, 3.83), (4.01, 3.56), (4.46, 3.56), (4.47, 3.17), (4.63, 3.17), (4.64, 2.94), (4.97, 2.94), (4.98, 2.37), (6.23, 2.37), (6.24, 2.6), (6.3, 2.9), (6.7, 3.3), (7.1, 3.6), (SOUTH, 3.7))
LEAF = .75                                                            # the west wall is two walls built against each other
# The inner one is lower: from outside nothing of it shows over the steps of the outer one. Its height is only estimated.
WEST_INNER = ((NORTH, 3.2), (-7.0, 3.9), (-5.2, 3.9), (-3.6, 3.0), (-2.4, 2.67), (4.6, 2.67), (4.9, 2.7), (6.24, 2.7), (7.1, 3.0), (SOUTH, 3.0))
PALE = ((-7.77, -7.02, 4.25, 4.62), (-5.94, -5.47, 4.37, 4.65), (-4.57, -4.07, 3.4, 3.71), (-4.08, -3.48, 3.4, 3.74), (-3.48, -2.93, 3.4, 3.74), (-5.42, -4.81, 3.03, 3.41),
        (-4.81, -4.22, 3.03, 3.38), (-4.22, -3.56, 3.03, 3.39), (-3.02, -2.16, 3.04, 3.38), (-5.66, -5.07, 2.59, 3.03), (-5.06, -4.39, 2.59, 3.03), (-4.39, -3.85, 2.57, 3.03),
        (-2.2, -1.38, 2.41, 2.8), (-1.37, -0.98, 2.41, 2.78), (-5.26, -4.68, 2.27, 2.59), (-1.75, -0.97, 1.83, 2.42), (-5.58, -5.03, 1.94, 2.27), (-5.87, -5.56, 1.94, 2.27),
        (-4.34, -3.81, 1.83, 2.22), (-3.06, -2.52, 1.82, 2.22), (-2.53, -2.07, 1.83, 2.24), (-5.86, -5.24, 1.51, 1.93), (-5.25, -4.77, 1.52, 1.93), (-2.16, -1.76, 1.43, 1.83),
        (-1.75, -1.36, 1.43, 1.83), (-1.37, -0.97, 1.43, 1.85), (-5.55, -5.12, 1.17, 1.51), (-4.34, -3.55, 1.16, 1.52), (-3.12, -2.39, 1.16, 1.51), (-1.87, -0.98, 1.0, 1.43),
        (-7.33, -6.78, 1.94, 2.25), (0.44, 0.84, 1.51, 1.9), (0.86, 1.5, 1.53, 1.9), (0.44, 1.31, 0.98, 1.52), (1.3, 1.91, 2.34, 2.75), (1.7, 2.21, 2.76, 3.12),
        (2.26, 2.8, 2.74, 3.14), (2.81, 3.47, 2.74, 3.15), (3.49, 3.91, 2.76, 3.15), (3.93, 4.63, 2.75, 3.17), (1.78, 2.41, 3.14, 3.54), (2.44, 3.08, 3.14, 3.52),
        (3.1, 3.66, 3.16, 3.54), (3.68, 4.46, 3.16, 3.56), (3.64, 4.11, 2.37, 2.73), (3.21, 3.93, 1.94, 2.36), (3.05, 3.63, 1.53, 1.92), (3.65, 4.27, 1.53, 1.92),
        (4.31, 5.06, 1.69, 2.12), (4.1, 4.57, 1.18, 1.68), (4.59, 5.06, 1.17, 1.67))             # stones of the west front covered by pale lichen: from, to, bottom, top
NORTH_LINE = ((0, 3.65), (1.5, 3.7), (1.52, 5.1), (3.5, 5.3), (5.0, 4.95), (6.0, 4.8), (14.0, 2.6), (20.8, 2.35), (24.2, 2.5), (BACK, 2.0))
NORTH_PARTS = ((0, 6.0, True), (6.0, 20.8, False), (20.8, 24.2, True), (24.2, BACK, False))                       # from, to, measured
SOUTH_LINE = ((0, 3.7), (1.7, 3.16), (4.6, 2.9), (6.1, 2.33), (6.8, 2.03), (8.0, 1.76), (BACK, 1.8))
SOUTH_PARTS = ((0, 8.0, True), (8.0, BACK, False))
CROSS_LINE = ((NORTH_IN, 3.0), (-7.5, 3.7), (-5.08, 3.8), (-4.27, 3.45), (-3.55, 3.16), (MOUTH[0], 3.1), (MOUTH[1], 2.9), (3.95, 3.2), (SOUTH_IN, 3.14))
EAST_LINE = ((NORTH, 2.0), (-4.4, 2.0), (-3.6, 2.9), (3.4, 2.9), (4.4, 2.0), (SOUTH, 1.8))                         # all estimated, like the small building
SMALL_NORTH = ((SMALL[0], 1.8), (27.5, 1.8), (28.4, 2.4), (29.2, 2.7), (BACK, 3.0))
SMALL_EAST = ((SMALL[1], 3.0), (-12.9, 2.8), (-11.6, 2.4), (-10.6, 2.05), (NORTH, 2.0))


# The two ends of the porch, from the photograph of 5 November 2025: the front of the wall and its rear edge, .68 m behind.
# The rear is set no higher than the photograph allows: where it is hidden behind the front it may be lower.
PORCH_LINES = (((NORTH, 3.8), (-7.8, 3.82), (-7.49, 3.84), (-7.34, 3.73), (-7.33, 3.64), (-7.05, 3.6)),
               ((6.5, 3.9), (6.82, 3.92), (6.83, 4.12), (7.2, 4.14), (7.35, 4.28), (7.5, 4.4), (7.78, 4.48), (7.79, 4.68), (8.58, 4.71), (8.59, 4.44), (8.7, 4.44)))
PORCH_REAR = (((NORTH, 3.78), (-7.83, 3.78), (-7.57, 3.7), (-7.3, 3.62), (-7.05, 3.5)),
              ((6.5, 3.7), (6.82, 3.92), (7.1, 4.02), (7.2, 4.1), (7.5, 4.28), (7.8, 4.45), (8.2, 4.64), (8.58, 4.69), (8.59, 4.42), (8.7, 4.42)))
CAPS = ((NORTH, -7.05), (7.6, 6.5))                                   # moulded caps of the inner pilasters: outer end, inner corner


def tops(mesh, face, u0, u1, line, thick, gaps=(), color=ROUGH, rear=None):
    """Upper side of what stands today, so that the walls do not look hollow when the rest is hidden. rear: line of the far edge, when it differs."""
    line = line if isinstance(line, tuple) else ((u0, line), (u1, line))
    rear = rear or line
    at = lambda u, line=line: float(np.interp(u, *zip(*line))) - .004
    marks = sorted({u0, u1, *[u for u, _ in line + rear if u0 < u < u1], *[u for g in gaps for u in g if u0 < u < u1]})
    for a, b in zip(marks, marks[1:]):
        if b - a > .005 and not any(g[0] < (a + b) / 2 < g[1] for g in gaps):
            face.quad(mesh, ((a, at(a), -.01), (b, at(b), -.01), (b, at(b, rear), .01 - thick), (a, at(a, rear), .01 - thick)), color, MEASURED)


def moulding(mesh, end, corner, foot, top, out, depth):
    """Cap of a porch pilaster: a flat band over a hollow, along the front and round the inner corner."""
    side = 1 if corner > end else -1                                  # direction from the outer end to the inner corner
    shape = ((.0, foot), (out * .3, foot + .04), (out, foot + .16), (out, top), (0, top))
    for (d, y), (e, h) in zip(shape, shape[1:]):
        front = [(PORCH - d, y, end), (PORCH - d, y, corner + side * d), (PORCH - e, h, corner + side * e), (PORCH - e, h, end)]
        turn = [(PORCH - d, y, corner + side * d), (PORCH + depth, y, corner + side * d), (PORCH + depth, h, corner + side * e), (PORCH - e, h, corner + side * e)]
        for q in (front, turn):
            mesh.quad(*(q if side > 0 else q[::-1]), TRIM, MEASURED)
    for x, z in ((None, end), (PORCH + depth, None)):                 # its two ends
        q = [(PORCH - d, y, end) if x is None else (x, y, corner + side * d) for d, y in shape]
        for i in range(1, len(q) - 1):
            t = (q[0], q[i], q[i + 1])
            n = np.cross(np.subtract(t[1], t[0]), np.subtract(t[2], t[0]))
            mesh.triangle(*(t if (n[2] * -side if x is None else n[0]) > 0 else t[::-1]), TRIM, MEASURED)


def coping(mesh, x0, x1, z0, z1, y, evidence=H):
    """Closes the top of a wall over the ends of its two sides."""
    box(mesh, x0, x1, y - .02, y + .006, z0 - .006, z1 + .006, ROUGH, evidence)


def rims(mesh, face, holes, depth, evidence, lod):
    """Narrow band round openings on the far side of a wall, where the ends of its inner sheet would show from the front."""
    d, t = -depth + .012, .008
    for h in holes:
        a, b, y0, y1 = h['a'], h['b'], h['y0'], h['y1']
        c, w, foot = (a + b) / 2, (b - a) / 2, y1 - h['rise']
        n = (12, 6)[lod] if h['rise'] else 1
        g = [np.pi * i / n for i in range(n + 1)]
        ring = [(a, y0), *([(c - w * np.cos(k), foot + h['rise'] * np.sin(k)) for k in g] if h['rise'] else [(a, y1), (b, y1)]), (b, y0)]
        away = lambda q: (q[0] + (t if q[0] < c - .01 else -t if q[0] > c + .01 else 0), q[1] - (t if q[1] > foot + .01 or not h['rise'] and q[1] == y1 else 0))
        for p, q in zip(ring, ring[1:]):
            if abs(p[0] - q[0]) + abs(p[1] - q[1]) > 1e-6:
                face.quad(mesh, ((*p, d), (*q, d), (*away(q), d), (*away(p), d)), ASHLAR, evidence)


def estimated(mesh, start):
    """Everything added since start stands today, but its height is only estimated: inferred, not measured."""
    for c in mesh.c[start:]:
        c[:, 3] = np.where(c[:, 3] == MEASURED, INFERRED, c[:, 3])


def slabs(mesh, x0, x1, z0, z1, y, thick, lod, along=True):
    """Flat stone roof of long slabs."""
    box(mesh, x0, x1, y, y + thick, z0, z1, SLABS, H)


def wedges(mesh, face, a, b, foot, crown, rise, long, lod, evidence, off=.012, deep=0.0):
    """Wedge stones of an arch from a to b, every second one a little darker, with the lines between them on the face and, as far as deep, on the underside."""
    c, w, n = (a + b) / 2, (b - a) / 2, (13, 7)[lod]
    at = lambda k, q: (c - (w + q) * np.cos(k), crown - rise + (rise + q) * np.sin(k), off)
    for i in range(n):
        for j in range(m := (2, 1)[lod]):
            s, t = np.pi * (i + j / m) / n, np.pi * (i + (j + 1) / m) / n
            face.quad(mesh, (at(s, 0), at(t, 0), at(t, long), at(s, long)), (TRIM, WEDGE)[i % 2], evidence)
    if not lod:
        half = .0075 / w
        edge = lambda k, q, d: (*at(k, q)[:2], d)
        for i in range(1, n):
            k = np.pi * i / n
            face.quad(mesh, [edge(k + e, q, off + .003) for e, q in ((-half, 0), (half, 0), (half * w / (w + long), long), (-half * w / (w + long), long))], SEAM, evidence)
            if deep:
                face.quad(mesh, [edge(k + e, -.003, d) for e, d in ((-half, -deep), (half, -deep), (half, off), (-half, off))], SEAM, evidence)


def rows(mesh, lod):
    for side, z in ((-1, ROW_N), (1, ROW_S)):
        z0, z1 = z - WIDE / 2, z + WIDE / 2
        for i, x in enumerate(PILLARS):
            stump, m = STUMPS.get((side, i)), MIDDLES.get((side, i), z)
            z0, z1 = m - WIDE / 2, m + WIDE / 2
            if stump:
                box(mesh, x, x + LONG, 0, stump, z0, z1, ASHLAR, MEASURED)
            box(mesh, x, x + LONG, stump or 0, CAP - .16, z0, z1, ASHLAR, INFERRED), box(mesh, x - .07, x + LONG + .07, CAP - .16, CAP, z0 - .07, z1 + .07, TRIM, INFERRED)
        z0, z1 = z - WIDE / 2, z + WIDE / 2
        # Half pillars at both ends stand to their capitals.
        for x0, x1 in ((FRONT, 2.8), (23.98, CROSS)):
            box(mesh, x0, x1, 0, CAP - .16, z0, z1, ASHLAR, MEASURED), box(mesh, x0 - (.0 if x0 == FRONT else .07), x1 + (.07 if x0 == FRONT else 0), CAP - .16, CAP, z0 - .05, z1 + .05, TRIM, MEASURED)
        starts, ends = (2.8, *[x + LONG for x in PILLARS]), (*PILLARS, 23.98)
        arches = [hole(a, b, CAP, CROWN if b - a > 4.5 else CROWN - .2, rise=min((b - a) / 2, CROWN - CAP)) for a, b in zip(starts, ends)]
        lights = [around((a + b) / 2, .7, 6.5, 7.7, rise=.35) for a, b in zip(starts, ends)]
        for low, high, holes in ((CAP, CORBEL[1], arches), (CORBEL[1], NAVE, lights)):        # two pieces, so that the light of the aisle does not climb up the outside
            solid(mesh, south(z + WALL / 2), FRONT - .05, CROSS + .05, low, high, WALL, ASHLAR, holes, None, H, lod=lod, cap=False)
        for h in arches:                                         # seen from the nave and from the aisle
            for face in (south(z + WALL / 2), north(z - WALL / 2)):
                wedges(mesh, face, h['a'], h['b'], CAP, h['y1'], h['rise'], .42, lod, H, deep=WALL / 2)


def shell(mesh, lod):
    k = dict(lod=lod)
    n, s = MIDDLE - INNER, MIDDLE + INNER
    doors = [hole(a, b, 0, h) for (a, b), h in zip(DOORS, LINTELS)]
    lights = [around(MIDDLE + d, .75, 6.3, 7.6, rise=.37, evidence=H) for d in (-1.5, 1.5)]
    for x, line, sure in ((0, WEST_LINE, MEASURED), (LEAF, WEST_INNER, INFERRED)):
        face, start = west(x), len(mesh.c)
        solid(mesh, face, n, s, 0, NAVE, LEAF, ASHLAR, [doors[1], *lights], line, H, ends=True, sure=sure, **k)
        solid(mesh, face, NORTH + .003, n, 0, AISLE, LEAF, ASHLAR, [doors[0]] if x else [doors[0], hole(*HOLLOW)], line, H, sure=sure, **k)
        solid(mesh, face, s, SOUTH - .003, 0, AISLE, LEAF, ASHLAR, [doors[2]], line, H, sure=sure, **k)
        tops(mesh, face, NORTH, SOUTH, line, LEAF, () if x else ((4.98, 6.23),), ASHLAR)
        if x:
            estimated(mesh, start)
    gable_end(mesh, 0, -1, MIDDLE, INNER, NAVE, RIDGE - .05, FRONT, ASHLAR, H)
    box(mesh, -.03, LEAF - .01, HOLLOW[2], HOLLOW[3] + .01, HOLLOW[0] + .004, HOLLOW[1] - .004, TRIM, H), box(mesh, -.03, LEAF - .01, *SLAB_N[2:], *SLAB_N[:2], TRIM, MEASURED)
    box(mesh, LEAF - .012, 1.1, *SLAB_S[2:], *SLAB_S[:2], TRIM, MEASURED), box(mesh, LEAF - .012, LEAF + .3, *ON_SLAB[2:], *ON_SLAB[:2], ASHLAR, MEASURED)
    for (a, b), h in zip(DOORS, LINTELS):
        if a != DOORS[0][0]:
            box(mesh, -.03, .3, h, h + .4, a - .25, b + .3, TRIM, MEASURED if a == DOORS[1][0] else H)
        box(mesh, -.02, FRONT, -.06, .05, a, b, TRIM, MEASURED)
        box(mesh, 1.0, FRONT + .02, h - .12, h + .05, a - .2, b + .25, TRIM, MEASURED)                       # lintels of the inner wall lie a little lower
    rims(mesh, west(0), doors, FRONT, INFERRED, lod), rims(mesh, west(0), lights, FRONT, H, lod)
    for a, b, y0, y1 in PALE:                                                          # as today; the rest of the front is bare basalt
        west(0).box(mesh, a + .008, b - .008, y0 + .008, y1 - .008, 0, .008, LICHEN, MEASURED)
    for a, b, c, d in ((0, BACK, NORTH, NORTH_IN), (0, BACK, SOUTH_IN, SOUTH), (0, FRONT, NORTH, n), (0, FRONT, s, SOUTH), (BACK - BACK_T, BACK, NORTH, n), (BACK - BACK_T, BACK, s, SOUTH)):
        coping(mesh, a, b, c, d, AISLE)
    # Side walls; the north one has the door to the small building.
    lights = [around(x, .4, 3.4, 4.3, evidence=H) for x in (5.2, 10.9, 16.4)]
    for face, line, parts, thick, holes in ((north(NORTH), NORTH_LINE, NORTH_PARTS, NORTH_IN - NORTH, [hole(22.45, 23.25, .38, 2.17), *lights]),
                                            (south(SOUTH), SOUTH_LINE, SOUTH_PARTS, SOUTH - SOUTH_IN, lights)):
        for a, b, measured in parts:
            start = len(mesh.c)
            solid(mesh, face, a, b, 0, AISLE, thick, ROUGH, [h for h in holes if a < h['a'] and h['b'] < b], line, H, **k)
            tops(mesh, face, a, b, line, thick)
            if not measured:
                estimated(mesh, start)
    # Flat stone roofs over the aisles, on rows of stones that stick out from the walls.
    for z0, z1, out in ((NORTH_IN, n, -1), (s, SOUTH_IN, 1)):
        a, b = (z0, z0 + .4) if out < 0 else (z1 - .4, z1)
        real = 3.6 if out < 0 else FRONT
        if out < 0:
            box(mesh, FRONT, real, *CORBEL, a, b, SLABS, INFERRED)
        box(mesh, real, CROSS, *CORBEL, a, b, SLABS, H)
        a, b = (z1 - .35, z1) if out < 0 else (z0, z0 + .35)
        box(mesh, FRONT, CROSS, *CORBEL, a, b, SLABS, H)
        slabs(mesh, FRONT - .02, BACK - .3, z0 - .3 if out < 0 else z0, z1 if out < 0 else z1 + .3, CORBEL[1], .24, lod)
    part = Mesh()
    nave_roof(part, lod, 0, BACK, INNER, INNER - WALL, NAVE, RIDGE)
    for v, nn, c, f in zip(part.v, part.n, part.c, part.f):
        v[:, 2] += MIDDLE
        mesh.v.append(v), mesh.n.append(nn), mesh.c.append(c), mesh.f.append(f + mesh.count)
    mesh.count += part.count


def ring(mesh, r0, r1, y0, y1, lod, color, evidence):
    """Curved bench along the wall of the apse."""
    t = np.linspace(-np.pi / 2, np.pi / 2, (17, 9)[lod])
    at = lambda k, r, h: (APSE_X + r * np.cos(k), h, APSE_Z + r * np.sin(k))
    for p, q in zip(t, t[1:]):
        mesh.quad(at(p, r0, y0), at(q, r0, y0), at(q, r0, y1), at(p, r0, y1), color, evidence)
        mesh.quad(at(p, r1, y1), at(p, r0, y1), at(q, r0, y1), at(q, r1, y1), color, evidence)


def east_end(mesh, lod):
    n, s = MIDDLE - INNER, MIDDLE + INNER
    k = dict(lod=lod)
    mouth, radius, spring = CROSS + CROSS_T, (MOUTH[1] - MOUTH[0]) / 2, 2.12
    arch = hole(*MOUTH, 0, spring + radius, radius)
    doors = (hole(-6.21, -5.49, .6, 2.05), hole(5.12, 5.93, .31, 1.89))
    solid(mesh, west(CROSS), n, s, 0, NAVE, CROSS_T, ASHLAR, [arch], CROSS_LINE, H, **k)
    solid(mesh, west(CROSS), NORTH_IN, n, 0, AISLE - .1, CROSS_T, ROUGH, [doors[0]], CROSS_LINE, H, **k)
    solid(mesh, west(CROSS), s, SOUTH_IN, 0, AISLE - .1, CROSS_T, ROUGH, [doors[1]], CROSS_LINE, H, **k)
    tops(mesh, west(CROSS), NORTH_IN, SOUTH_IN, CROSS_LINE, CROSS_T, (MOUTH,))
    wedges(mesh, west(CROSS), *MOUTH, spring, spring + radius, radius, .5, lod, H, deep=CROSS_T)
    for z, d in ((MOUTH[0], 1), (MOUTH[1], -1)):                                      # moulding where the great arch began
        box(mesh, CROSS - .06, CROSS + .8, spring - .2, spring, z - .3 * d, z + .16 * d, TRIM, MEASURED)
    # Apse: straight for a short way, then round, built into a straight east wall.
    low, dome = STEPS[1][3], 3.2
    apse(mesh, APSE_X, APSE_Z, APSE_R, .5, 0, low, dome, lod, ROUGH, ASHLAR, APSE_STANDS, rest=H, shell=False)
    for z, face in ((APSE_Z - APSE_R, south), (APSE_Z + APSE_R, north)):
        face(z).quad(mesh, ((mouth, low, 0), (APSE_X, low, 0), (APSE_X, APSE_STANDS, 0), (mouth, APSE_STANDS, 0)), ASHLAR, MEASURED)
        face(z).quad(mesh, ((mouth, APSE_STANDS, 0), (APSE_X, APSE_STANDS, 0), (APSE_X, dome, 0), (mouth, dome, 0)), ASHLAR, H)
    t = np.linspace(0, np.pi, (13, 7)[lod])                                           # short vault over the straight part
    p = [(dome + APSE_R * np.sin(a), APSE_Z - APSE_R * np.cos(a)) for a in t]
    for (y0, z0), (y1, z1) in zip(p, p[1:]):
        mesh.quad((mouth, y0, z0), (APSE_X, y0, z0), (APSE_X, y1, z1), (mouth, y1, z1), ASHLAR, H)
    for d in (-1, 1):                                                                 # the mouth is .3 m wider on each side than the apse behind it: the step between them
        z = APSE_Z + d * APSE_R
        q = lambda r, y0, y1: [(mouth, y0, z), (mouth, y0, z + d * r), (mouth, y1, z + d * r), (mouth, y1, z)]
        for y0, y1, e in ((0, APSE_STANDS, MEASURED), (APSE_STANDS, dome, H)):
            mesh.quad(*(q(.35, y0, y1) if d > 0 else q(.35, y0, y1)[::-1]), ASHLAR, e)
        for (y0, z0), (y1, z1) in zip(p[:4], p[1:4]):                                 # and on round the foot of the vault
            u = [(mouth, y0, APSE_Z + d * abs(z0 - APSE_Z)), (mouth, y0, z + d * .35), (mouth, y1, z + d * .35), (mouth, y1, APSE_Z + d * abs(z1 - APSE_Z))]
            mesh.quad(*(u if d > 0 else u[::-1]), ASHLAR, H)
    a = np.linspace(-np.pi / 2, np.pi / 2, (17, 9)[lod])
    rim = lambda k, r: (min(APSE_X + r * np.cos(k), BACK - .1), APSE_STANDS, APSE_Z + r * np.sin(k))
    for p, q in zip(a, a[1:]):
        mesh.quad(rim(p, APSE_R + .8), rim(p, APSE_R), rim(q, APSE_R), rim(q, APSE_R + .8), ROUGH, MEASURED)
    for z0, z1 in ((APSE_Z - APSE_R - .8, APSE_Z - APSE_R), (APSE_Z + APSE_R, APSE_Z + APSE_R + .8)):
        floor(mesh, mouth, APSE_X, z0, z1, APSE_STANDS, ROUGH, MEASURED)
        face, z = (north, z0) if z0 < APSE_Z - APSE_R - .1 else (south, z1)
        face(z).quad(mesh, ((mouth, 0, 0), (BACK - BACK_T, 0, 0), (BACK - BACK_T, 2.0, 0), (mouth, 2.0, 0)), ROUGH, MEASURED)      # side towards the small room
        face(z).quad(mesh, ((mouth, 2.0, 0), (BACK - BACK_T, 2.0, 0), (BACK - BACK_T, AISLE, 0), (mouth, AISLE, 0)), ROUGH, H)
    start = len(mesh.c)
    solid(mesh, east(BACK), n, s, 0, NAVE, BACK_T, ROUGH, (), EAST_LINE, H, ends=True, **k)
    gable_end(mesh, BACK, 1, MIDDLE, INNER, NAVE, RIDGE - .05, BACK_T, ROUGH, H)
    for u0, u1 in ((NORTH, n), (s, SOUTH)):
        solid(mesh, east(BACK), u0 + (.003 if u0 == NORTH else 0), u1 - (.003 if u1 == SOUTH else 0), 0, AISLE, BACK_T, ROUGH, (), EAST_LINE, H, **k)
    tops(mesh, east(BACK), NORTH, SOUTH, EAST_LINE, BACK_T)
    estimated(mesh, start)
    solid(mesh, north(n), CROSS - .05, BACK, AISLE, NAVE, .6, ROUGH, (), None, H, **k), solid(mesh, south(s), CROSS - .05, BACK, AISLE, NAVE, .6, ROUGH, (), None, H, **k)
    # Two steps up to the altar area, the place of the screen, benches and seat of the clergy.
    for x, z0, z1, y in STEPS:
        box(mesh, x, CROSS + .02, 0, y, z0, z1, TRIM, MEASURED)
    box(mesh, CROSS, APSE_X, 0, low, MOUTH[0] - .02, MOUTH[1] + .02, FLOOR, INFERRED)
    for p, q in zip(a, a[1:]):
        mesh.triangle((APSE_X, low, APSE_Z), (APSE_X + APSE_R * np.cos(q), low, APSE_Z + APSE_R * np.sin(q)), (APSE_X + APSE_R * np.cos(p), low, APSE_Z + APSE_R * np.sin(p)), FLOOR, INFERRED)
    ring(mesh, 2.5, APSE_R + .02, low, 1.02, lod, ASHLAR, MEASURED), ring(mesh, 1.95, 2.52, low, .65, lod, ASHLAR, MEASURED)
    box(mesh, APSE_X + 2.0, APSE_X + 3.0, low, 1.3, APSE_Z - .75, APSE_Z + .7, ASHLAR, MEASURED)
    x = STEPS[1][0] + .22
    screen(mesh, [((x, STEPS[1][1] + .15), (x, -.8)), ((x, .75), (x, STEPS[1][2] - .15))], low, .95, MARBLE, INFERRED, lod)
    table(mesh, 24.6, APSE_Z, low, MARBLE, lod)


def porch(mesh, lod):
    k = dict(lod=lod)
    for (z0, z1), stand, back, inner, cap in zip((PORCH_N, PORCH_S), PORCH_LINES, PORCH_REAR, (NORTH_IN, SOUTH_IN), CAPS):
        depth = .68                                                               # short wall at the front end, which carried the last arch
        for face, u0, u1, line in ((west(PORCH), z0 + .003, z1 - .003, stand), (east(PORCH + depth), z0 + .003, z1 - .003, back),
                                   (north(z0), PORCH, PORCH + depth, ((PORCH, stand[0][1]), (PORCH + depth, back[0][1]))), (south(z1), PORCH, PORCH + depth, ((PORCH, stand[-1][1]), (PORCH + depth, back[-1][1])))):
            solid(mesh, face, u0, u1, 0, PORCH_TOP, .3, ASHLAR, (), line, H, inside=False, **k)
        tops(mesh, west(PORCH), z0, z1, stand, depth, (), ASHLAR, back)
        moulding(mesh, *cap, PORCH_CAP - .3, PORCH_CAP, .12, depth)
        a, b = (z0, inner) if z0 < 0 else (inner, z1)
        rear = 3.6                                                                # these walls behind it are lower
        solid(mesh, north(a), PORCH + depth, 0, 0, PORCH_TOP, .3, ROUGH, (), rear, H, ends=True, **k), solid(mesh, south(b), PORCH + depth, 0, 0, PORCH_TOP, .3, ROUGH, (), rear, H, ends=True, **k)
        tops(mesh, north(a), PORCH + depth, 0, rear, b - a)
    x = PORCH + .34
    for z in COLUMNS:
        column(mesh, x, z, 0, PORCH_CAP, .25, lod, ASHLAR, INFERRED, cap=TRIM, base=.32, capital=.42, square=1.35)
    ends = [PORCH_N[1], *[z + d for z in COLUMNS for d in (-.27, .27)], PORCH_S[0]]
    arches = [hole(a, b, PORCH_CAP, PORCH_CAP + (b - a) / 2, rise=(b - a) / 2) for a, b in zip(ends[::2], ends[1::2])]
    rims(mesh, west(PORCH), arches, .6, H, lod)
    solid(mesh, west(PORCH), PORCH_N[1], START_N, PORCH_CAP, PORCH_TOP, .6, ASHLAR, arches, 3.56, H, sure=INFERRED, **k)
    solid(mesh, west(PORCH), START_N, START[0][0], PORCH_CAP, PORCH_TOP, .6, ASHLAR, arches, None, H, **k)
    solid(mesh, west(PORCH), START[0][0], PORCH_S[0], PORCH_CAP, PORCH_TOP, .6, ASHLAR, arches, START, H, sure=INFERRED, **k)
    u, last = START[0][0], arches[-1]                                             # broken end of the stones that still stand
    low = PORCH_CAP + float(np.sqrt(last['rise'] ** 2 - (u - (last['a'] + last['b']) / 2) ** 2))
    west(PORCH).quad(mesh, ((u, low, -.6), (u, low, 0), (u, START[0][1], 0), (u, START[0][1], -.6)), ASHLAR, INFERRED)
    for h in arches:
        wedges(mesh, west(PORCH), h['a'], h['b'], PORCH_CAP, h['y1'], h['rise'], .34, lod, H, deep=.6)
    slabs(mesh, PORCH - .1, -.02, PORCH_N[0], PORCH_S[1], PORCH_TOP, .22, lod, along=False)
    floor(mesh, PORCH, 0, PORCH_N[0], PORCH_S[1], 0, SLABS, INFERRED)


def small_building(mesh, lod):
    """Room on the north side, beside the altar area. The panel at the site calls it the room for baptism."""
    x, z = SMALL
    k = dict(lod=lod)
    start = len(mesh.c)
    solid(mesh, west(x), z, NORTH, 0, SMALL_TOP, .7, ROUGH, (), 1.8, H, **k), solid(mesh, north(z), x, BACK, 0, SMALL_TOP, .7, ROUGH, (), SMALL_NORTH, H, **k)
    solid(mesh, east(BACK), z, NORTH, 0, SMALL_TOP, .8, ROUGH, (), SMALL_EAST, H, **k)
    tops(mesh, west(x), z, NORTH, 1.8, .7), tops(mesh, north(z), x + .7, BACK, SMALL_NORTH, .7), tops(mesh, east(BACK), z + .7, NORTH, SMALL_EAST, .8)
    estimated(mesh, start)
    slabs(mesh, x - .1, BACK + .1, z - .1, NORTH, SMALL_TOP, .22, lod)
    floor(mesh, x + .7, BACK - .8, z + .7, NORTH, 0, FLOOR, INFERRED)


def floors(mesh, lod):
    floor(mesh, FRONT, BACK - BACK_T, NORTH_IN, SOUTH_IN, 0, FLOOR, INFERRED)         # its level is measured at the doors; what covered it outside the mosaic is not known
    carpet(mesh, 3.1, 20.5, ROW_N + .65, ROW_S - .65, .004, (WHITE, BLUE, RED, OCHRE, RED), (13, 6)[lod], (4, 2)[lod], H, border=.5, pattern=None if lod else 'roundels', size=.82)


def build(lod):
    mesh = Mesh()
    rows(mesh, lod), shell(mesh, lod), east_end(mesh, lod), porch(mesh, lod), small_building(mesh, lod), floors(mesh, lod)
    ground(mesh, (PORCH, BACK, SMALL[1], PORCH_S[1]), (-24, 48, -34, 30), -.06, EARTH)
    place(mesh, (0, 0, 0), 90)
    return finish(mesh, lod, ROUGHNESS, limit=(2.0, 4))


def check(v, n, c, f):
    real = v[(c[:, 3] == MEASURED) & (v[:, 1] < 2.6)]
    for x, z in ((DOORS[0][1], 0), (DOORS[1][0], 0), (DOORS[2][0], 0), (PORCH_S[1], -PORCH)):
        assert (np.hypot(real[:, 0] - x, real[:, 2] - z) < .02).any(), (x, z)


if __name__ == '__main__':
    save(OUT, build, check, 'Cathedral, Umm al-Jimal', Path(__file__).name)
