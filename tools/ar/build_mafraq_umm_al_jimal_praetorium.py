"""Build assets/ar/mafraq-umm-al-jimal-praetorium/model.glb: the building Butler called the Praetorium of Umm al-Jimal.

Plan: H. C. Butler 1913 and B. de Vries / I. Arce. Heights of the south front: measured in photographs of 2025.
Numbers and sources: docs/ar/research/mafraq-umm-al-jimal-praetorium.md
Usage: python tools/ar/build_mafraq_umm_al_jimal_praetorium.py
"""
import math
from pathlib import Path

import numpy as np

from build_zarqa_hammam_as_sarah import barrel
from church import HYPOTHETICAL, INFERRED, MEASURED, TIMBER, Face, Mesh, box, column, finish, floor, gable_end, gable_roof, ground, hole, save, solid
from qaa import paving
from solids import ionic_capital

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'mafraq-umm-al-jimal-praetorium'

# 0 is the middle of the main door on the outer face of the south wall, at the sill of the passage door to the east of it.
# The visitor stands in the courtyard and looks north: +X is east (his right), +Z is south, +Y up.
WEST, EAST, STUB, NORTH = -15.0, 13.2, 14.35, -15.0
HALL = (-14.25, -4.85)                                                                # inside of the two-storey hall
ATRIUM = (-4.1, 4.1)
WALL, SOUTH_IN, MID_S, MID_N, NORTH_IN = .8, -.8, -8.5, -9.2, -14.2
BASE, LOW, EAVE, RIDGE = -.45, 6.25, 9.1, 11.3                                        # LOW: top of the one-storey part
SLAB, UPPER = 5.0, 5.9                                                                # flat roof; floor of the upper storey
ROOMS = ((-14.25, -9.45), (-8.7, -3.05), (-2.35, 1.95), (2.75, 7.9))                  # rooms along the north side
X_ROOM = (8.75, 11.85)
CROSS = (8.48, -4.45, 1.61, 1.46)                                                     # middle of the cross-shaped room; half openings in x and z
CROSS_X, CROSS_Z = (4.9, 12.1), (-7.95, -.8)
DOORS = {'main': (-.67, .66, -.05, 2.40), 'hall': (-5.96, -5.03, -.15, 1.78), 'passage': (4.97, 5.86, 0, 1.95)}
WINDOWS = {'west': (-3.34, -2.66, 2.26, 3.27), 'east': (2.15, 2.83, 2.26, 3.27), 'cross': (7.9, 9.04, 2.34, 3.56)}
ROW1, ROW2 = (3.4, 4.82), (6.95, 7.95)
HALL_WINDOWS = ((-13.05, -12.34), (-10.17, -9.46), (-7.3, -6.59))
COLUMNS_X, COLUMNS_Z, ARCHITRAVE = (-1.5, 1.42), (-6.1, -3.35), (4.05, 4.47)
# Outlines stone by stone, from the photograph of 5 November 2025.
HALL_STANDS = ((-15, -.2), (-9.46, -.2), (-8.45, 2.6), (-8.44, 6.08), (-7.83, 6.1), (-7.82, 6.39), (-7.51, 6.47), (-6.24, 6.6), (-6.23, 6.97), (-6.14, 6.98), (-6.13, 7.84), (-5.98, 7.85), (-5.97, 8.48), (-5.62, 8.5), (-5.61, 8.76), (-5.15, 8.8), (-5.14, 9.08), (-4.1, 9.1))
LOW_STANDS = ((-4.1, 5.04), (-2.97, 5.04), (-2.65, 4.9), (.9, 4.97), (.91, 4.22), (2.52, 4.28), (5.66, 4.36), (6.74, 4.45), (6.75, 4.74), (7.5, 4.76), (7.72, 4.86), (7.73, 5.14), (8.62, 5.14), (8.63, 4.77), (9.24, 4.75), (9.25, 4.51), (10.2, 4.5), (10.21, 4.86), (10.6, 5.0), (10.79, 5.3), (11.96, 5.45), (11.97, 6.13), (12.26, 6.15), (12.27, 6.71), (12.6, 6.8), (13.95, 6.83), (13.96, 6.31), (14.35, 6.3))
# Long stones at the east end of the south wall that once tied it to the next house: from, to, how far they reach.
# Lower end of the hanging stair, from the same photograph: left and right edge of each step, its top and its lower edge at the right.
STEPS = ((10.57, 10.92, 4.16, 3.97), (10.88, 11.23, 3.97, 3.65), (11.16, 11.55, 3.63, 3.39), (11.48, 11.82, 3.38, 3.15), (11.74, 12.12, 3.14, 2.91), (12.02, 12.42, 2.89, 2.64),
         (12.42, 12.94, 2.65, 2.40), (12.80, 13.22, 2.40, 2.11), (13.13, 13.59, 2.12, 1.87), (13.47, 13.87, 1.86, 1.61), (13.67, 14.18, 1.61, 1.35), (14.09, 14.51, 1.35, 1.08))
GAP = (6.32, 6.76, .51, 1.01)                                                          # a stone is missing beside the passage door
RUBBLE = (9.255, 10.205, 4.49, 5.0)                                                    # stones and earth on the wall left of the stair, rising towards the back
TEETH = ((5.8, 6.31, 14.60), (4.98, 5.42, 14.72), (4.58, 4.98, 14.47), (4.16, 4.58, 14.72), (3.74, 4.16, 14.53), (3.27, 3.74, 14.82), (2.7, 3.27, 14.60), (2.32, 2.7, 14.79), (1.84, 2.32, 14.63), (1.6, 1.84, 14.79), (.3, 1.6, 14.52))
NORTH_STANDS = ((-15, 6.0), (-14.3, 6.0), (-13.8, 5.2), (-12.8, 4.4), (-12.6, 4.0), (-10.7, 3.9), (-10.1, 4.5), (-9.4, 5.2), (-8.6, 5.5), (-8, 5.0), (-7.6, 4.6), (-3, 4.45),
                (-2.8, 5.2), (3.0, 5.2), (3.1, 4.6), (6, 4.8), (9.7, 5.0), (10.6, 4.6), (11.6, 5.4), (13.2, 5.4))
EAST_STANDS = ((-15, 5.4), (-11, 5.9), (-8.5, 5.8), (-5.7, 5.15), (-4, 5.5), (-3.1, 5.9), (0, 6.0))

STONE, LIGHT, PLASTER, ROOFING = (124, 111, 100), (139, 126, 114), (206, 194, 172), (134, 126, 116)
BLOCKS, BLOCKS_TOP = (122, 110, 99), 2.653                                            # the lowest five rows of the front: stones half a metre high; a line where the drawn rows of both kinds meet
PAVING, EARTH, WOOD = (138, 128, 116), (186, 164, 138), TIMBER
TILES, DARK = (152, 106, 82), (52, 47, 44)
STUCCO = (226, 218, 202)                                                              # white stucco of the capitals
ROUGHNESS = {STONE: .88, BLOCKS: .88, LIGHT: .85, PLASTER: .7, ROOFING: .92, PAVING: .9, EARTH: .97, WOOD: .82, TILES: .85, DARK: .95, STUCCO: .6}

ahead = lambda z: Face((0, 0, z), (1, 0, 0), (0, 0, 1))                               # towards the visitor
behind = lambda z: Face((0, 0, z), (1, 0, 0), (0, 0, -1))
right = lambda x: Face((x, 0, 0), (0, 0, 1), (1, 0, 0))
left = lambda x: Face((x, 0, 0), (0, 0, 1), (-1, 0, 0))
opening = lambda a, b, y0, y1, evidence=MEASURED: hole(a, b, y0, y1, evidence=evidence)


def wall(mesh, face, a, b, top, thick, lod, holes=(), stands=None, rest=INFERRED, base=-.05, color=STONE, **more):
    solid(mesh, face, a, b, base, top, thick, color, holes, stands, rest, lod=lod, **more)


def lining(mesh, face, a, b, top, color, holes, recesses, lod, depth=.35):
    """Skin on the inside of a wall, with openings through it and closed recesses in it. The wall behind has no inner face where there are recesses."""
    solid(mesh, face, a, b, 0, top, .02, color, [*holes, *(hole(*q, evidence=INFERRED) for q in recesses)], None, INFERRED, lod=lod, inside=False, cap=False)
    for u, v, y0, y1 in recesses:
        for q in (((u, y0, -depth), (v, y0, -depth), (v, y1, -depth), (u, y1, -depth)), ((u, y0, 0), (u, y0, -depth), (u, y1, -depth), (u, y1, 0)),
                  ((v, y0, -depth), (v, y0, 0), (v, y1, 0), (v, y1, -depth)), ((u, y1, -depth), (v, y1, -depth), (v, y1, 0), (u, y1, 0)), ((u, y0, 0), (v, y0, 0), (v, y0, -depth), (u, y0, -depth))):
            face.quad(mesh, q, color, INFERRED)


def hood(mesh, face, a, b, y, evidence):
    """Slanting stone over a window, on small brackets."""
    face.box(mesh, a, b, y, y + .12, 0, .42, LIGHT, evidence)
    face.box(mesh, a + .1, b - .1, y - .12, y, 0, .2, LIGHT, evidence)


def rims(mesh, face, holes, depth, stands=None, color=STONE):
    """Thin edges round openings on the far side of a wall, where the ends of its inner sheet would show from the front."""
    t = .007
    for h in holes:
        a, b, y0, y1 = h['a'], h['b'], h['y0'], h['y1']
        e = h['evidence'] or INFERRED
        for q in ((a - .02, b + .02, y1 - t, y1 + .02), (a - .02, a + t, y0, y1), (b - t, b + .02, y0, y1)):
            face.box(mesh, *q, -depth - .008, -depth + .05, color, e, True)


def outside(mesh, lod):
    front = ahead(0)
    real, lost = [opening(a, b, *ROW1, INFERRED) for a, b in HALL_WINDOWS[:2]], [opening(a, b, *ROW2, INFERRED) for a, b in HALL_WINDOWS]
    wall(mesh, front, WEST, ATRIUM[0], EAVE, WALL, lod, [*real, opening(*HALL_WINDOWS[2], *ROW1), *lost, opening(*DOORS['hall'])], HALL_STANDS, base=BASE, ends=True)
    rims(mesh, front, [*real, opening(*HALL_WINDOWS[2], *ROW1), *lost, opening(*DOORS['hall'])], WALL)
    for a, b in HALL_WINDOWS:
        hood(mesh, front, a - .45, b + .4, 5.15, MEASURED if a > -8 else INFERRED), hood(mesh, front, a - .45, b + .4, 8.25, INFERRED)
    ways = [opening(*DOORS[k]) for k in ('main', 'passage')] + [opening(*WINDOWS[k]) for k in WINDOWS] + [opening(*GAP)]
    # The east end stands higher than the flat roof behind it: a parapet, or the start of the next house.
    wall(mesh, front, ATRIUM[0], STUB, lambda u: max(LOW, float(np.interp(u, *zip(*LOW_STANDS)))), WALL, lod, ways, LOW_STANDS, base=BASE, ends=True)
    a, b, y0, y1 = GAP                                                                # rubble behind the missing stone; the stone itself is a guess
    box(mesh, a - .01, b + .01, y0 - .01, y1 + .01, -WALL - .003, -.32, STONE, MEASURED), box(mesh, a + .004, b - .004, y0 + .004, y1 - .004, -.3, -.004, STONE, HYPOTHETICAL)
    a, b, y0, y1 = RUBBLE                                                             # inside the thickness of the wall, so the rebuilt wall hides it
    zs, us = np.linspace(-.03, -WALL + .02, 5), np.linspace(a, b, 8)
    rise = [[y0 + (y1 - y0) * k / 4 + (.05 * math.sin(5 * i + 3 * k) if 0 < k else 0) for i in range(8)] for k in range(5)]
    for k in range(4):
        for i in range(7):
            mesh.quad((us[i], rise[k][i], zs[k]), (us[i + 1], rise[k][i + 1], zs[k]), (us[i + 1], rise[k + 1][i + 1], zs[k + 1]), (us[i], rise[k + 1][i], zs[k + 1]), EARTH, MEASURED)
    behind(zs[4]).quad(mesh, ((b, y0, 0), (a, y0, 0), (a, y1 - .05, 0), (b, y1 - .05, 0)), EARTH, MEASURED)
    for y0, y1, x in TEETH:
        box(mesh, STUB - .02, x, y0 + .004, y1 - .004, -WALL + .01, -.01, STONE, MEASURED)
    rims(mesh, front, [ways[1], ways[4]], WALL), rims(mesh, front, ways[:1] + ways[2:4], WALL + .02)
    # Long lintel blocks, flush with the wall as in the photographs, and the slots that keep the load off them.
    for a, b, y0, y1 in ((-1.15, 1.15, 2.40, 2.86), (-1.0, 1.0, 3.75, 4.27), (-6.35, -4.62, 1.78, 2.13), (4.62, 6.22, 1.95, 2.24), (7.5, 9.45, 3.56, 3.88)):
        front.box(mesh, a, b, y0, y1, 0, .012, LIGHT, MEASURED)
    front.quad(mesh, ((5.0, 2.25, .008), (5.83, 2.25, .008), (5.83, 2.33, .008), (5.0, 2.33, .008)), DARK, MEASURED)
    for a, b, y, _ in DOORS.values():                                                 # sills; the floor inside begins behind them
        box(mesh, a, b, BASE, y + .005, -WALL, -.02, LIGHT, MEASURED), box(mesh, a, b, y, .005, -WALL - .02, -WALL + .25, LIGHT, INFERRED)
    # West end of the hall, east wall and north wall.
    three = [opening(c - .35, c + .35, *row, INFERRED) for c in (-6.75, -4.7, -2.62) for row in (ROW1, ROW2)]
    wall(mesh, left(WEST), MID_N, 0, EAVE, .75, lod, three, 1.5, base=BASE, sure=INFERRED, ends=True), wall(mesh, left(WEST), NORTH, MID_N, LOW, .75, lod, (), 4.4, base=BASE, sure=INFERRED)
    for c in (-6.75, -4.7, -2.62):
        hood(mesh, left(WEST), c - .8, c + .8, 5.15, INFERRED), hood(mesh, left(WEST), c - .8, c + .8, 8.25, INFERRED)
    slits = [opening(-6.8, -6.45, 1.0, 1.4), opening(-4.6, -4.3, 3.05, 3.35), opening(-1.95, -1.6, 1.0, 1.4), opening(-10.6, -10.2, 3.5, 4.0)]
    wall(mesh, right(EAST), MID_N, -WALL, LOW, EAST - CROSS_X[1], lod, slits[:3], EAST_STANDS, base=BASE)
    wall(mesh, right(EAST), NORTH, MID_N, LOW, EAST - CROSS_X[1], lod, slits[3:], EAST_STANDS, base=BASE, inside=False)
    # Six cupboards in the wall of the north-east room, after Butler's plan; their height is not recorded.
    lining(mesh, left(CROSS_X[1]), NORTH_IN, MID_N, SLAB, STONE, slits[3:], [(z, z + .55, .8, 1.6) for z in np.arange(-14.0, -9.6, .82)], lod, .4)
    windows = [opening(a, b, 2.88, 3.77) for a, b in ((-6.27, -5.63), (-.52, .12), (5.4, 5.98))] + [opening(11.4, 11.75, 3.3, 3.75)]
    wall(mesh, behind(NORTH), WEST, EAST, LOW, WALL, lod, windows, NORTH_STANDS, base=BASE)
    rims(mesh, behind(NORTH), windows, WALL), rims(mesh, left(WEST), three, .75)


def copings(mesh):
    """Insides of the parapets above the flat roofs, and flat stones that close the tops of the walls."""
    left(CROSS_X[1]).quad(mesh, ((NORTH, SLAB - .1, 0), (MID_N, SLAB - .1, 0), (MID_N, LOW, 0), (NORTH, LOW, 0)), STONE, INFERRED)
    # Corner stones, where the ends of the inner sheets would show.
    for x0, x1, z0, z1, y0, y1, e in ((WEST - .006, WEST + .3, -.3, -.004, BASE, EAVE, INFERRED), (WEST - .006, WEST + .3, NORTH + .004, NORTH + .3, BASE, LOW - .02, INFERRED),
                                      (EAST - .3, EAST + .006, NORTH + .004, NORTH + .3, BASE, 5.4, MEASURED), (EAST - .3, EAST + .006, NORTH + .004, NORTH + .3, 5.4, LOW - .02, INFERRED)):
        box(mesh, x0, x1, y0, y1, z0, z1, STONE, e)
    y, o = LOW + .006, .006
    for a, b, c, d in ((ATRIUM[0], 11.96, -WALL, 0), (WEST, EAST, NORTH, NORTH + WALL), (CROSS_X[1], EAST, NORTH + WALL, -WALL), (ATRIUM[0], CROSS_X[0], MID_N, MID_S), (ATRIUM[1], CROSS_X[0], MID_S, -WALL),
                       (WEST, WEST + .75, NORTH + WALL, MID_N)):
        box(mesh, a - o, b + o, LOW - .02, y, c - o, d + o, STONE, INFERRED)


def step(mesh, a, b, y, foot, evidence, out=.72):
    """One stone of the hanging stair: its underside is cut off at a slant. a: rear edge, b: front edge; foot: lower edge of the front."""
    heel = y - .07
    mesh.quad((a, heel, out), (b, foot, out), (b, y, out), (a, y, out), STONE, evidence)
    for (x0, y0), (x1, y1) in (((a, y), (b, y)), ((b, y), (b, foot)), ((b, foot), (a, heel)), ((a, heel), (a, y))):
        mesh.quad((x0, y0, out), (x1, y1, out), (x1, y1, 0), (x0, y0, 0), STONE, evidence)


def stairs(mesh):
    """Steps held only by the wall: one flight stands, the second up to the roof is Butler's."""
    for a, b, y, foot in STEPS:
        step(mesh, a, b, y, foot, MEASURED)
    box(mesh, 9.5, 10.6, 4.24, 4.43, 0, .72, STONE, INFERRED)
    for i in range(8):
        x, y = 9.53 - .3 * i, 4.65 + .224 * i
        step(mesh, x - .36, x, y, y - .24, INFERRED)
    for i in range(5):
        box(mesh, 14.40 + .275 * i, 15.58, BASE, 1.08 - .27 * i, -.05, .72, STONE, INFERRED)


def large_stones(mesh):
    """The lowest five rows of the front are of larger stones (photograph): cuts its outer sheet at their top and gives the lower part its own colour."""
    def half(p, side):
        out = []
        for a, b in zip(p, np.roll(p, -1, 0)):
            da, db = side * (a[1] - BLOCKS_TOP), side * (b[1] - BLOCKS_TOP)
            if da >= 0:
                out.append(a)
            if da * db < 0:
                out.append(a + (b - a) * da / (da - db))
        return out

    parts = [(v, n, c, f - (sum(map(len, mesh.v[:k])))) for k, (v, n, c, f) in enumerate(zip(mesh.v, mesh.n, mesh.c, mesh.f))]
    mesh.v, mesh.n, mesh.c, mesh.f, mesh.count = [], [], [], [], 0
    for v, n, c, f in parts:
        if tuple(c[0][:3].astype(int)) != STONE or n[0][2] < .9 or np.abs(v[:, 2]).max() > .015 or v[:, 1].min() >= BLOCKS_TOP:
            mesh.add(v, n, f, c[:, :3], c[0][3])
            continue
        assert (c[:, 3] == c[0][3]).all()
        for t in f:
            for side, color in ((-1, BLOCKS), (1, STONE)):
                q = half(v[t], side)
                if len(q) > 2:
                    mesh.add(q, np.tile(n[0], (len(q), 1)), [(0, i, i + 1) for i in range(1, len(q) - 1)], color, c[0][3])


def inside(mesh, lod):
    # East wall of the hall with the triple door; above it the gable.
    doors = [opening(-8.03, -7.05, 0, 2.05, INFERRED), opening(-5.55, -4.05, 0, 2.6, INFERRED), opening(-2.75, -1.77, 0, 2.05, INFERRED)]
    upper = [opening(-5.1, -4.2, UPPER, 7.75, HYPOTHETICAL), opening(-7.0, -6.35, 6.75, 7.75, HYPOTHETICAL), opening(-2.95, -2.3, 6.75, 7.75, HYPOTHETICAL)]
    tall = ((MID_N, -1), (-4.0, -1), (-3.99, 5.6), (-3.73, 5.62), (-3.72, 6.0), (-2.9, 6.05), (-2.89, 6.7), (-2.6, 6.9), (-2.5, 8.9), (-2.4, 9.1), (-WALL, 9.1))
    wall(mesh, right(ATRIUM[0]), MID_N, -WALL, EAVE, .75, lod, doors + upper, tall)      # the corner beside the front stands to its full height
    right(ATRIUM[0]).box(mesh, -7.05, -2.2, 8.15, 8.3, 0, .42, LIGHT, HYPOTHETICAL)
    for z0, z1 in ((-6.85, -6.0), (-3.6, -2.95)):                                     # flat pilasters between the doors
        box(mesh, ATRIUM[0], ATRIUM[0] + .12, 0, 3.95, z0 + .15, z1 - .1, PLASTER, INFERRED)
    middle = MID_N / 2
    half = -middle
    for x, out in ((ATRIUM[0], 1), (WEST, -1)):
        gable_end(mesh, x, out, middle, half, EAVE, RIDGE, .75, STONE, INFERRED if out > 0 else HYPOTHETICAL)
        for radius, d, color in ((.72, .02, LIGHT), (.52, .035, DARK)):
            t = np.linspace(0, 2 * math.pi, (25, 13)[lod])
            for a, b in zip(t, t[1:]):
                p = [(x + out * d, 9.95, middle), (x + out * d, 9.95 + radius * math.sin(a), middle - out * radius * math.cos(a)), (x + out * d, 9.95 + radius * math.sin(b), middle - out * radius * math.cos(b))]
                q = np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0]))
                p = p if q[0] * out > 0 else [p[0], p[2], p[1]]
                mesh.triangle(*p, color, INFERRED if out > 0 else HYPOTHETICAL)
    gable_roof(mesh, WEST - .12, ATRIUM[0] + .12, middle, half, EAVE, RIDGE, lod, HYPOTHETICAL, color=TILES)
    # Wall between the hall, the atrium and the rooms on the north side.
    north_doors = [opening(-13.0, -12.1, 0, 2.05, INFERRED)]
    wall(mesh, behind(MID_N), WEST + .75, ATRIUM[0], EAVE, -MID_N + MID_S, lod, north_doors, 2.6, sure=INFERRED)
    back = [opening(-3.95, -3.05, 0, 2.05, INFERRED), opening(-.1, .95, 0, 2.05, INFERRED), opening(2.9, 3.85, 0, 2.05, INFERRED), opening(.1, .75, 2.8, 3.6, INFERRED)]
    beside = [opening(-5.0, -4.05, 0, 2.1, INFERRED), opening(-4.85, -4.2, 2.7, 3.5, INFERRED)]
    wall(mesh, ahead(MID_S), ATRIUM[0], CROSS_X[0], LOW, -MID_N + MID_S, lod, back, ends=True)
    wall(mesh, left(ATRIUM[1]), MID_S, -WALL, LOW, .75, lod, beside)
    # Court: hard plaster on smooth walls (Butler); two niches under the windows; two flat pilasters opposite the columns.
    under = [(a - .06, b + .06, .75, 1.75) for a, b, *_ in (WINDOWS['west'], WINDOWS['east'])]
    lining(mesh, behind(-WALL - .02), *ATRIUM, SLAB + .28, PLASTER, [hole(*(DOORS['main'] if k == 'main' else WINDOWS[k]), evidence=INFERRED) for k in ('main', 'west', 'east')], under, lod)
    lining(mesh, ahead(MID_S + .02), *ATRIUM, SLAB + .28, PLASTER, back, (), lod)
    lining(mesh, left(ATRIUM[1] - .02), MID_S, -WALL, SLAB + .28, PLASTER, beside, (), lod)
    lining(mesh, right(ATRIUM[0] + .02), MID_S, -WALL, SLAB + .28, PLASTER, doors, (), lod)
    for z in COLUMNS_Z:
        box(mesh, ATRIUM[1] - .12, ATRIUM[1], 0, 3.95, z - .2, z + .2, PLASTER, INFERRED)
    for a, b, c, d in ((ATRIUM[1], CROSS_X[0], -5.0, -4.05), *((-4.85, -4.1, q['a'], q['b']) for q in doors), *((q['a'], q['b'], MID_N, MID_S) for q in back[:3] + north_doors)):
        floor(mesh, a, b, c, d, .004, PAVING, INFERRED)                                # thresholds
    for a, b in ((-9.45, -8.7), (-3.05, -2.35), (1.95, 2.75), (7.9, 8.75)):
        wall(mesh, right(b), NORTH + WALL, MID_N, SLAB + .25, b - a, lod, (), None, cap=False)
    # Arches in the hall and in the rooms, floors and flat roofs of stone slabs.
    for a, b in ((-11.55, -10.7), (-8.65, -7.8)):
        h = hole(-7.75, -1.6, -.04, 5.05, rise=3.02, evidence=INFERRED)
        wall(mesh, right(b), MID_S, -WALL, 5.25, b - a, lod, [h], None, cap=False)
        for z in (-7.75, -1.6):
            s = 1 if z < -4 else -1
            box(mesh, a - .08, b + .08, 1.82, 2.03, z - s * .7, z + s * .1, LIGHT, INFERRED)
    for y, e in ((5.25, HYPOTHETICAL), (UPPER, HYPOTHETICAL)):
        floor(mesh, *HALL, MID_S, -WALL, y, PAVING, e)
    mesh.quad((HALL[0], 5.25, MID_S), (HALL[1], 5.25, MID_S), (HALL[1], 5.25, -WALL), (HALL[0], 5.25, -WALL), ROOFING, HYPOTHETICAL)
    for i, (a, b) in enumerate(ROOMS):
        m, r = (a + b) / 2, min((b - a) / 2 - .6, 2.3)
        h = hole(m - r, m + r, -.04, 2.2 + r, rise=r, evidence=INFERRED)
        wall(mesh, ahead(-11.4), a, b, SLAB - .3, .75, lod, [h], None, cap=False)
    for a, b, c, d in ((WEST + .7, ATRIUM[0], NORTH + .7, MID_N + .02), (ATRIUM[0], EAST - .7, NORTH + .7, MID_N + .02), (CROSS_X[0], EAST - .7, MID_N, CROSS_Z[0]), (4.8, EAST - .7, CROSS_Z[0], -WALL + .02)):
        if c > -9.3 and c < -7:                                                       # leave the square in the middle of the cross open for its own cover
            x, z, hx, hz = CROSS
            for q in ((a, x - hx, c, d), (x + hx, b, c, d), (x - hx, x + hx, c, z - hz), (x - hx, x + hx, z + hz, d)):
                if q[3] > q[2]:
                    floor(mesh, *q, SLAB + .3, ROOFING, HYPOTHETICAL)
        else:
            floor(mesh, a, b, c, d, SLAB + .3, ROOFING, HYPOTHETICAL)
            mesh.quad((a, SLAB, c), (b, SLAB, c), (b, SLAB, d), (a, SLAB, d), ROOFING, HYPOTHETICAL)
    paving(mesh, HALL[0], HALL[1], MID_S, -WALL, 0, PAVING, INFERRED), paving(mesh, *ATRIUM, MID_S, -WALL, 0, PAVING, INFERRED)
    paving(mesh, 4.83, CROSS_X[1], CROSS_Z[0] - 1.25, -WALL, 0, PAVING, INFERRED), paving(mesh, WEST + .75, 12.1, NORTH_IN, MID_N, 0, PAVING, INFERRED)


def atrium(mesh, lod):
    """Four columns round an open middle; the roof slopes inwards from the walls."""
    lo, hi = ARCHITRAVE
    for x in COLUMNS_X:
        for z in COLUMNS_Z:
            column(mesh, x, z, 0, lo - .3, .22, lod, LIGHT, INFERRED, stands=0, rest=INFERRED, base=.5, capital=.08, square=1.0)
            ionic_capital(mesh, x, z, lo - .3, lo, .2, lod, STUCCO, INFERRED)            # basalt core with scrolls of white stucco (Butler, ill. 141 B and C)
    for x in COLUMNS_X:
        box(mesh, x - .22, x + .22, lo, hi, COLUMNS_Z[0] - .22, COLUMNS_Z[1] + .22, LIGHT, INFERRED)
    for z in COLUMNS_Z:
        box(mesh, COLUMNS_X[0] + .22, COLUMNS_X[1] - .22, lo, hi, z - .22, z + .22, LIGHT, INFERRED)
    a, b, c, d = COLUMNS_X[0] + .3, COLUMNS_X[1] - .3, COLUMNS_Z[0] + .3, COLUMNS_Z[1] - .3
    outer, inner = ((ATRIUM[0], MID_S), (ATRIUM[1], MID_S), (ATRIUM[1], -WALL), (ATRIUM[0], -WALL)), ((a, c), (b, c), (b, d), (a, d))
    for i in range(4):
        p, q, r, s = outer[i], outer[(i + 1) % 4], inner[(i + 1) % 4], inner[i]
        for lift, flip, color in ((.1, False, TILES), (0, True, WOOD)):
            v = [(p[0], 5.3 + lift, p[1]), (q[0], 5.3 + lift, q[1]), (r[0], 4.5 + lift, r[1]), (s[0], 4.5 + lift, s[1])]
            n = np.cross(np.subtract(v[1], v[0]), np.subtract(v[3], v[0]))
            v = v if (n[1] > 0) != flip else v[::-1]
            mesh.quad(*v, color, HYPOTHETICAL)
        v = [(s[0], 4.5, s[1]), (r[0], 4.5, r[1]), (r[0], 4.6, r[1]), (s[0], 4.6, s[1])]
        mx, mz = (a + b) / 2, (c + d) / 2
        mesh.quad(*v, WOOD, HYPOTHETICAL), mesh.quad(*[(x + .03 * np.sign(x - mx), y, z + .03 * np.sign(z - mz)) for x, y, z in v[::-1]], WOOD, HYPOTHETICAL)
    # Narrow walk of stone slabs from the top of the south wall to the door of the upper storey.
    box(mesh, ATRIUM[0], ATRIUM[0] + .85, UPPER - .2, UPPER, -7.1, -WALL, LIGHT, INFERRED)


def cross(mesh, lod):
    """Cross-shaped room: four short vaults stand, and the square between them is open to the sky today."""
    x, z, hx, hz = CROSS
    foot, crown = 3.05, 4.66
    x0, x1, z0, z1 = *CROSS_X, *CROSS_Z
    for a, b in ((x0, x - hx), (x + hx, x1)):
        barrel(mesh, 'x', z, hz, foot, crown, a, b, lod, STONE, MEASURED, inside=True)
    for a, b in ((z0, z - hz), (z + hz, z1)):
        barrel(mesh, 'z', x, hx, foot, crown, a, b, lod, STONE, MEASURED, inside=True)
    # Solid corners between the arms; the passage runs behind the western pair.
    for a, b, c, d in ((x0 + 1.1, x - hx, z0 - .7, z - hz), (x + hx, x1 + .02, z0 - .7, z - hz), (x0 + 1.1, x - hx, z + hz, z1 + .02), (x + hx, x1 + .02, z + hz, z1 + .02)):
        for f, u0, u1 in ((ahead(d), a, b), (behind(c), a, b), (right(b), c, d), (left(a), c, d)):
            solid(mesh, f, u0, u1, 0, SLAB, .02, STONE, (), None, MEASURED, lod=lod, inside=False, cap=False)
    solid(mesh, ahead(z0), x - hx, x + hx, 0, SLAB, .7, STONE, (), None, MEASURED, lod=lod, cap=False)
    # Walls above the four arches, and the moulded edge round the square.
    for f, c, h, u0, u1 in ((ahead(z - hz), x, hx, x - hx, x + hx), (behind(z + hz), x, hx, x - hx, x + hx), (right(x - hx), z, hz, z - hz, z + hz), (left(x + hx), z, hz, z - hz, z + hz)):
        rise = crown - foot
        solid(mesh, f, u0, u1, foot, SLAB + .3, .25, STONE, [hole(c - h + .001, c + h - .001, foot, crown, rise=min(rise, h), evidence=MEASURED)], None, MEASURED, lod=lod, cap=False)
    for k, (y, out) in enumerate(((SLAB, .12), (SLAB + .14, .24))):
        for a, b, c, d in ((x - hx, x + hx, z - hz, z - hz + out), (x - hx, x + hx, z + hz - out, z + hz), (x - hx, x - hx + out, z - hz, z + hz), (x + hx - out, x + hx, z - hz, z + hz)):
            box(mesh, a, b, y, y + .16, c, d, LIGHT, MEASURED)
    y = SLAB + .3
    box(mesh, x - hx - .2, x + hx + .2, y, y + .22, z - hz - .2, z + hz + .2, ROOFING, HYPOTHETICAL)


def build(lod):
    mesh = Mesh()
    outside(mesh, lod), large_stones(mesh), copings(mesh), stairs(mesh), inside(mesh, lod), atrium(mesh, lod), cross(mesh, lod)
    ground(mesh, (WEST + .1, EAST - .1, NORTH + .1, -.1), (-34, 32, -30, 20), -.3, EARTH)
    return finish(mesh, lod, ROUGHNESS, limit=(1.5, 4.0))


def check(v, n, c, f):
    real = v[c[:, 3] == MEASURED]
    for x in (DOORS['main'][0], DOORS['main'][1], *DOORS['passage'][:2], *WINDOWS['cross'][:2], STUB):
        assert (np.hypot(real[:, 0] - x, real[:, 2]) < .05).any(), x


if __name__ == '__main__':
    save(OUT, build, check, 'Praetorium of Umm al-Jimal', Path(__file__).name)
