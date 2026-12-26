"""Build assets/ar/amman-darat-al-funun-church/model.glb: the church in the garden of Darat al Funun, late 6th to early 7th century.

Plan: measured from the excavators' plan with its scale bar (Bikai, Sha'er and Fitzgerald 1994) and their stated sizes. Column heights and
thicknesses: measured in two photographs of 2005 and 2013 solved together (columns within 2 pixels). The cross-shaped roof follows their idea; its heights are guesses.
Numbers and sources: docs/ar/research/amman-darat-al-funun-church.md
Usage: python tools/ar/build_amman_darat_al_funun_church.py
"""
import math
from pathlib import Path

import numpy as np

from basilica import footing, screen, slope
from church import (HYPOTHETICAL, INFERRED, MEASURED, TILES, TIMBER, Mesh, apse, arcade, around, box, column, disc, east, finish, floor, grid, ground, hole, north,
                    place, ring, roof_face, save, shape, shed_roof, solid, south, west)
from solids import leaf, round_capital, slab

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'amman-darat-al-funun-church'

# +X runs along the nave towards the apse, +Z is south; 0 is the inner face of the west wall, half-way between the rows of columns.
WEST_PAIR, MIDDLE_PAIR, EAST_PAIR = 4.35, 8.35, 15.3
ROW, SHAFT, COLUMN = 3.41, .36, 5.5
NORTH, SOUTH, SOUTH_OUT = -6.4, 6.5, 7.8                # rock face in the north, wall in the south
SOUTH_W, SOUTH_W_OUT = 5.9, 7.2                         # the same wall west of the south room, from two photographs
OUT_W, OUT_E, IN_E = -.9, 23.5, 22.65
ARM_W, ARM_E, ARM_S, ARM_N = 7.8, 15.8, 11.1, -9.0      # the arms of the cross: south room, and the mouth of the cave in the north
WALLS = .55                                             # height of the walls today, from the photograph of 2013
SCREEN, APSE_X, APSE_R = 14.77, 18.85, 2.9
MOUTH = (9.9, 14.5)                                     # west side of the cave's mouth from the photograph of 2013, east side from the plan
PORCH_X, PORCH_ZS = -4.2, (-2.55, -.15, 2.85, 5.3)
# --- Not known: chosen so that the parts above fit together. ---
LOW, HIGH, NAVE, RIDGE, SPRING = 5.3, 7.3, 9.2, 11.3, 4.4
PORCH_COLUMN, PORCH_LOW, PORCH_HIGH = 3.0, 4.35, 5.2
THICK = .72

STONE, PLASTER, CAP = (212, 192, 158), (232, 222, 202), (228, 214, 188)
RUBBLE, MOSS, WORN = (198, 180, 148), (180, 164, 136), (196, 196, 190)       # the low walls as they stand, their dark tops, and the step of the altar platform today
PINK, TAN, DUSK, PALE, GREY = (206, 184, 172), (210, 172, 134), (190, 176, 152), (204, 190, 160), (178, 176, 172)      # the reused columns differ
MARBLE, MARBLE2, REDDISH, PAVING = (226, 226, 222), (196, 204, 208), (204, 172, 160), (200, 188, 164)
WHITE, RED, YELLOW, BLUE, GREEN, DEEP = (230, 222, 202), (166, 86, 72), (208, 170, 100), (96, 116, 136), (104, 124, 112), (50, 78, 84)
CAVE, GROUND = (120, 104, 86), (184, 164, 128)
ROUGHNESS = {STONE: .82, RUBBLE: .92, MOSS: .95, WORN: .6, PLASTER: .74, PINK: .6, TAN: .6, DUSK: .62, PALE: .6, GREY: .55, CAP: .65, MARBLE: .32, MARBLE2: .32, REDDISH: .32, PAVING: .8, WHITE: .5, RED: .5,
             YELLOW: .5, BLUE: .5, GREEN: .5, DEEP: .5, CAVE: .95, GROUND: .96, TILES: .85, TIMBER: .8}
INNER = ROW + THICK / 2
MID, HALF = (ARM_W + ARM_E) / 2, (ARM_E - ARM_W) / 2
# Each column from west to east: radius, height that really stands, top of its carved head today, colour of the shaft.
# The head on the middle column in the south was put there in modern times and sits lower than the others.
COLUMNS = {-1: ((.34, 1.63, None, PINK), (.365, 2.4, None, PINK), (.25, COLUMN, COLUMN, PALE)),
           1: ((.32, 3.0, None, DUSK), (.335, 4.38, 5.03, PINK), (.335, COLUMN, COLUMN, PINK))}
FOOT, HEAD = .55, .9
BREAK = {(1, 0): (.6, .8, .16)}                      # the front right column is broken at a slant: down towards the south-east, over this height
BASE_ONLY = {(-1, 0)}                                # only the base of the north-western column is clear in the photograph; bushes hide the shaft
CORNER = (18.62, 3.59, .23, 1.26, 3.11)              # grey column at the south corner of the apse: x, z, radius, foot, broken top


def pillar(mesh, x, z, r, stands, top, color, lod, slant=None, base_only=False):
    """A reused Roman column. Its missing part and head are worked out from the two that stand complete."""
    sides, real = (24, 12)[lod], MEASURED
    w = .45 if r > .3 else .36
    slab(mesh, (x, z), w, w, 0, .2, 0, CAP, real), slab(mesh, (x, z), w + .012, w + .012, .2, .31, 0, CAP, real)
    mesh.lathe(x, z, [(.31, w - .01), (.35, w), (.39, w - .02), (.41, r * 1.15), (.45, r * 1.12), (.47, r * 1.2), (.51, r * 1.2), (.53, r * 1.08), (.55, r * 1.08), (.565, r)], CAP, real, sides)
    neck, head = (stands, COLUMN) if top and top < COLUMN else (COLUMN - HEAD, COLUMN)
    size = lambda y: r * (1 - .06 * ((y - FOOT) / (neck - FOOT)) ** 1.6)
    broken = neck if top else stands
    if base_only:
        mesh.lathe(x, z, [(.565, r), (.567, .01)], CAP, real, sides)
        broken = .565
    drop = slant[2] if slant else 0
    for a, b, e in ((.565, broken - drop, real), (broken - drop, neck, INFERRED)):
        if b - a > .02:
            inner = .006 if slant and e == INFERRED else 0                          # the rebuilt part starts inside the slanted stump
            mesh.lathe(x, z, [(y, size(y) - inner) for y in np.linspace(a, b, (5, 2)[lod])], color, e, sides)
    if slant:
        t = np.linspace(0, 2 * np.pi, sides + 1)
        lean = np.clip((np.cos(t) * slant[0] - np.sin(t) * slant[1] + .35) / 1.35, 0, 1) ** 1.4
        q = size(broken)
        at = lambda k, y: (x + q * math.cos(t[k]), y, z - q * math.sin(t[k]))
        for k in range(sides):
            low, a, b = broken - drop, broken - drop * lean[k], broken - drop * lean[k + 1]
            mesh.quad(at(k, low), at(k + 1, low), at(k + 1, b), at(k, a), color, real)
            mesh.triangle((x, broken - .05 * drop, z), at(k, a), at(k + 1, b), color, real)
    elif not top and not base_only:
        mesh.lathe(x, z, [(broken, size(broken)), (broken + .002, .01)], color, real, sides)
    if top and top < COLUMN:                                                       # worn head whose corners are gone; its old outline is worked out
        q = size(neck)
        mesh.lathe(x, z, [(neck, q * 1.04), (neck + .04, q * 1.06), (neck + .06, q * .9), (neck + .35, q * .94), (top - .1, q * 1.06), (top, q * .98), (top + .002, .01)], CAP, real, sides)
        for tier in range(2 if not lod else 0):
            for j in range(8):
                t = 2 * math.pi * (j + tier / 2) / 8
                out = np.array([math.cos(t), 0, math.sin(t)])
                leaf(mesh, np.array([x, neck + .05 + .24 * tier, z]) + out * q * .92, out, np.array([-out[2], 0, out[0]]), q * .62, .28, q * .2, 5, CAP, real, .25)
        round_capital(mesh, x, z, neck, COLUMN, q * 1.06, lod, CAP, INFERRED, lobes=.3 if not lod else 0)
    else:
        round_capital(mesh, x, z, neck, COLUMN, size(neck), lod, CAP, real if top else INFERRED, lobes=.3 if not lod else 0)


def columns(mesh, lod):
    lights = [around(x, .6, 7.7, 8.6, rise=.3) for x in (1.6, 4.35, 6.6)]
    for s in (-1, 1):
        for i, (x, k) in enumerate(zip((WEST_PAIR, MIDDLE_PAIR, EAST_PAIR), COLUMNS[s])):
            pillar(mesh, x, s * ROW, *k, lod, BREAK.get((s, i)), (s, i) in BASE_ONLY)
        # Two arches in the west, one wide arch where the cross opens to the side, one small arch to the pier of the apse.
        arcade(mesh, .5, MIDDLE_PAIR - SHAFT, (WEST_PAIR,), s * ROW, THICK, COLUMN, COLUMN + 1.55, NAVE, SHAFT, lod, PLASTER, None, HYPOTHETICAL, lights)
        for x in (MIDDLE_PAIR, EAST_PAIR):
            solid(mesh, south(s * ROW + THICK / 2), x - SHAFT - .004, x + SHAFT + .004, COLUMN, NAVE, THICK, PLASTER, (), None, HYPOTHETICAL, lod=lod, cap=False, ends=True)
        solid(mesh, south(s * ROW + THICK / 2), MIDDLE_PAIR + SHAFT, EAST_PAIR - SHAFT, COLUMN, NAVE, THICK, PLASTER,
              [hole(MIDDLE_PAIR + SHAFT, EAST_PAIR - SHAFT, COLUMN, 8.4, rise=2.9)], None, HYPOTHETICAL, lod=lod, cap=False)
        solid(mesh, south(s * ROW + THICK / 2), EAST_PAIR + SHAFT, APSE_X - .75, COLUMN, NAVE, THICK, PLASTER,
              [hole(EAST_PAIR + SHAFT, APSE_X - .76, COLUMN, COLUMN + 1.1, rise=1.1)], None, HYPOTHETICAL, lod=lod, cap=False)
        box(mesh, 0, .5, 0, COLUMN, s * ROW - .5, s * ROW + .5, PLASTER, INFERRED)
        solid(mesh, west(0), *sorted((s * ROW - .36, s * ROW + .36)), COLUMN, NAVE, .5, PLASTER, (), None, HYPOTHETICAL, lod=lod, cap=False)
        out = (south if s > 0 else north)(s * (INNER + .02))                          # the part above the roofs of the aisles is stone outside
        for a, b, ways in ((-.02, ARM_W, lights), (ARM_E, IN_E + .02, ())):
            solid(mesh, out, a, b, HIGH - .2, NAVE, .02, STONE, ways, None, HYPOTHETICAL, lod=lod, cap=False, inside=False, ends=True)
        # Column at the corner of the apse. In the south a grey shaft stands there on a block of rough stones.
        x, z, r, foot, broken = CORNER
        sides, real = (20, 10)[lod], MEASURED if s > 0 else INFERRED
        box(mesh, x - .4, x + .4, .1, foot, s * z - .4, s * z + .4, STONE, real)
        mesh.lathe(x, s * z, [(foot, r + .05), (foot + .06, r + .05), (foot + .08, r), (broken, r)], GREY, real, sides)
        mesh.lathe(x, s * z, [(broken, r), (SPRING - .5, r * .93)], GREY, INFERRED, sides)
        mesh.lathe(x, s * z, [(SPRING - .5, r), (SPRING - .3, r * 1.2), (SPRING - .15, r * 1.6)], CAP, HYPOTHETICAL, sides)
        box(mesh, APSE_X - .75, APSE_X, SPRING - .15, SPRING, *sorted((s * APSE_R, s * INNER)), CAP, HYPOTHETICAL)
    x, z = EAST_PAIR, ROW                                                          # the lower drum of the south-eastern column is orange brown
    mesh.lathe(x, z, [(FOOT, .338), (3.3, .331), (3.3, .32)], TAN, MEASURED, (24, 12)[lod])


def tiled(mesh, points, lod):
    """Roof face with closed edges all round."""
    roof_face(mesh, points, lod)
    p = np.asarray(points, float)
    n = np.cross(p[1] - p[0], p[2] - p[0])
    n *= .12 / np.linalg.norm(n)
    for a, b in list(zip(p, np.roll(p, -1, 0)))[1:]:
        if np.linalg.norm(b - a) > .05:
            mesh.quad(a - n, b - n, b, a, TIMBER, HYPOTHETICAL)


def gable(mesh, face, a, b, thick, windows, lod):
    """End wall of an arm of the cross, up to the ridge."""
    middle = (a + b) / 2
    top = lambda u: RIDGE - .08 - abs(u - middle) * (RIDGE - NAVE) / ((b - a) / 2)
    for u0, u1 in ((a, middle), (middle, b)):
        solid(mesh, face, u0, u1, NAVE - .01, top, thick, STONE, (), None, HYPOTHETICAL, lod=lod)


def lining(mesh, face, a, b, y0, top, holes, lod):
    """Plaster on the inner side of a wall. Its openings are a little larger, so that its edge does not stand out."""
    holes = [h | dict(a=h['a'] - .012, b=h['b'] + .012, y1=h['y1'] + .012) for h in holes]
    solid(mesh, face, a, b, y0, top, .02, PLASTER, holes, None, HYPOTHETICAL, lod=lod, cap=False, inside=False, ends=True)


def shell(mesh, lod):
    e = HYPOTHETICAL
    k = dict(lod=lod)
    door = around(1.3, 2.3, 0, 3.5)          # its sides are found as high as the wall stands
    high = around(0, 1.0, 6.3, 8.0, rise=.5, evidence=e)
    solid(mesh, west(OUT_W), -INNER, INNER, 0, NAVE, .9, STONE, [door, high], WALLS, e, ends=True, **k)
    box(mesh, OUT_W - .03, 0, -.05, .034, door['a'], door['b'], STONE, MEASURED)
    gable(mesh, west(OUT_W), -INNER, INNER, .9, (), lod)
    for a, b, out in ((NORTH - .5, -INNER, -NORTH + .5), (INNER, SOUTH_W_OUT, SOUTH_W_OUT)):
        solid(mesh, west(OUT_W), a, b, 0, lambda z, out=out: slope(z, INNER, out, HIGH, LOW), .9, STONE, (), WALLS, e, ends=True, **k)
    small = lambda *xs: [around(x, .55, 3.0, 4.0, rise=.27, evidence=e) for x in xs]
    lining(mesh, east(.02), -INNER, INNER, 0, NAVE, [door, high], lod)
    lining(mesh, east(.02), INNER, SOUTH_W, 0, lambda z: slope(z, INNER, SOUTH_W_OUT, HIGH, LOW), (), lod)
    lining(mesh, north(SOUTH_W - .02), 0, ARM_W, 0, LOW - .1, small(2.2, 5.4), lod)
    lining(mesh, north(SOUTH - .02), ARM_E, APSE_X, 0, LOW - .1, (), lod)
    lining(mesh, north(SOUTH - .02), APSE_X, IN_E, 0, LOW - .1, small(20.6), lod)
    lining(mesh, north(ARM_S - .52), ARM_W + .95, ARM_E - .95, 0, NAVE, [around(11.75, 1.55, 0, 2.5), around(MID, 1.0, 5.9, 7.6, rise=.5)], lod)
    # South side: aisle, room that forms the arm of the cross, and the sacristy.
    solid(mesh, south(SOUTH_W_OUT), OUT_W, ARM_W, 0, LOW, 1.3, STONE, small(2.2, 5.4), WALLS, e, **k)
    solid(mesh, south(SOUTH_W_OUT), ARM_W, ARM_W + .3, 0, WALLS, 1.3, STONE, (), WALLS, e, ends=True, **k)       # its end today
    solid(mesh, south(SOUTH_OUT), ARM_E, OUT_E, 0, LOW, 1.3, STONE, small(20.6), WALLS, e, **k)
    way = around(11.75, 1.55, 0, 2.5)
    solid(mesh, south(ARM_S), ARM_W, ARM_E, 0, NAVE, .5, STONE, [way, around(MID, 1.0, 5.9, 7.6, rise=.5, evidence=e)], WALLS, e, **k)
    box(mesh, way['a'], way['b'], -.05, .034, ARM_S - .5, ARM_S + .03, STONE, MEASURED)
    gable(mesh, south(ARM_S), ARM_W, ARM_E, .5, (), lod)
    for face, wall in ((west(ARM_W), SOUTH_W), (east(ARM_E), SOUTH)):
        for a, b in ((INNER, ARM_S), (ARM_N, -INNER)):
            inside = (INNER, wall) if a > 0 else (NORTH, -INNER)
            way = around(sum(inside) / 2, 2.0, 0, 4.4, evidence=e)
            left = face.n[0] < 0
            stands, joint = WALLS if a > 0 and not left else None, LOW - .35
            out = (SOUTH_W_OUT if wall == SOUTH_W else SOUTH_OUT) if a > 0 else -NORTH + .5
            solid(mesh, face, *inside, 0, joint, .95, PLASTER, [way], None, e, ends=True, **k)
            solid(mesh, face, *inside, joint, NAVE, .95, STONE, (), None, e, ends=True, **k)
            solid(mesh, face, *((wall, b) if a > 0 else (a, NORTH)), 0, NAVE, .95, STONE, (), stands, e, **k)
            lining(mesh, west(ARM_W - .004) if left else east(ARM_E + .004), *inside, joint - .03, lambda z, out=out: slope(z, INNER, out, HIGH, LOW), (), lod)
            z0, z1 = sorted(math.copysign(k, a) for k in (INNER - .015, INNER + .01))
            box(mesh, *((ARM_W - .02, ARM_W + .97) if left else (ARM_E - .97, ARM_E + .02)), joint - .02, NAVE, z0, z1, PLASTER, e)        # plaster on the end of the wall
            behind = east(ARM_W + .97) if left else west(ARM_E - .97)
            lining(mesh, behind, *((INNER, ARM_S - .5) if a > 0 else (NORTH, -INNER)), 0, NAVE, [way], lod)
    # North side: the rock closes the aisle; the arm of the cross ends at the mouth of the cave.
    solid(mesh, north(NORTH - .5), OUT_W, ARM_W, 0, LOW, .5, STONE, (), None, e, **k)
    solid(mesh, north(NORTH - .5), ARM_E, OUT_E, 0, LOW, .5, STONE, (), None, e, **k)
    mouth = hole(*MOUTH, 0, 2.7, rise=.8, evidence=INFERRED)
    solid(mesh, north(ARM_N), ARM_W, ARM_E, 0, NAVE, .5, STONE, [mouth, around(MID, 1.0, 5.9, 7.6, rise=.5, evidence=e)], None, e, **k)
    gable(mesh, north(ARM_N), ARM_W, ARM_E, .5, (), lod)
    for outs, s in (((SOUTH_W_OUT, SOUTH_OUT), 1), ((-NORTH + .5, -NORTH + .5), -1)):
        for x0, x1, out in ((OUT_W - .2, ARM_W, outs[0]), (ARM_E, OUT_E + .2, outs[1])):
            shed_roof(mesh, x0, x1, (HIGH, s * INNER), (LOW, s * (out + .1)), lod)


def east_end(mesh, lod):
    e = HYPOTHETICAL
    solid(mesh, west(APSE_X - .75), -INNER, INNER, SPRING, NAVE, .75, PLASTER, [hole(-APSE_R, APSE_R, SPRING, SPRING + APSE_R, APSE_R)], None, e, lod=lod, cap=False)
    for a, b in ((-INNER, -APSE_R), (APSE_R, INNER)):
        solid(mesh, west(APSE_X), a, b, 0, SPRING, .1, PLASTER, (), None, e, lod=lod, cap=False, inside=False)
    apse(mesh, APSE_X - .03, 0, APSE_R + .04, .3, 0, .15, SPRING, lod, PLASTER, PLASTER, .4, rest=e, shell=False)
    solid(mesh, east(OUT_E), -INNER, INNER, 0, NAVE, .85, STONE, (), .4, e, lod=lod, ends=True)
    gable(mesh, east(OUT_E), -INNER, INNER, .85, (), lod)
    for a, b, out in ((NORTH - .5, -INNER, -NORTH + .5), (INNER, SOUTH_OUT, SOUTH_OUT)):
        solid(mesh, east(OUT_E), a, b, 0, lambda z, out=out: slope(z, INNER, out, HIGH, LOW), .85, STONE, (), .4, e, lod=lod, ends=True)
    solid(mesh, west(18.85), INNER, SOUTH, 0, LOW, .75, PLASTER, [around(4.6, .9, 0, 2.2)], .4, e, lod=lod, cap=False)       # sacristy
    box(mesh, 18.85, IN_E, 0, LOW, INNER - .3, INNER, PLASTER, INFERRED)
    # Steps and screen across the whole width, tied to the eastern columns.
    box(mesh, SCREEN, APSE_X + .1, 0, .15, NORTH, SOUTH, WORN, MEASURED)
    lines = ((NORTH + .1, -ROW - .45), (-ROW + .45, -.6), (.6, ROW - .45), (ROW + .45, SOUTH - .1))
    screen(mesh, [((EAST_PAIR, a), (EAST_PAIR, b)) for a, b in lines], .15, .9, MARBLE, INFERRED, lod)
    for a, b in lines:                                                          # raised frame on the slabs
        n = max(1, round((b - a) / 1.3))
        for i in range(n if not lod else 0):
            u, v = a + (b - a) * i / n + .14, a + (b - a) * (i + 1) / n - .14
            for z0, z1, y0, y1 in ((u, v, .25, .32), (u, v, .90, .97), (u, u + .07, .32, .90), (v - .07, v, .32, .90)):
                box(mesh, EAST_PAIR - .055, EAST_PAIR - .03, y0, y1, z0, z1, MARBLE, HYPOTHETICAL)
    box(mesh, 13.75, 14.65, 0, .2, -4.8, -4.0, MARBLE, INFERRED)                # the empty square in the mosaic may be the place of the pulpit
    box(mesh, 13.75, 14.65, .2, 1.15, -4.8, -4.72, MARBLE, HYPOTHETICAL)
    box(mesh, 13.75, 13.83, .2, 1.15, -4.72, -4.0, MARBLE, HYPOTHETICAL)


def roofs(mesh, lod):
    """Two ridges of the same height that cross over the middle."""
    hx, hz, n, s, w, e = HALF + .2, INNER + .2, ARM_N - .25, ARM_S + .25, OUT_W - .25, OUT_E + .25
    y = NAVE - .06
    c = (MID, RIDGE, 0)
    for face in (
            [(w, y, hz), (MID - hx, y, hz), c, (w, RIDGE, 0)], [(MID - hx, y, -hz), (w, y, -hz), (w, RIDGE, 0), c],
            [(MID + hx, y, hz), (e, y, hz), (e, RIDGE, 0), c], [(e, y, -hz), (MID + hx, y, -hz), c, (e, RIDGE, 0)],
            [(MID - hx, y, hz), (MID - hx, y, s), (MID, RIDGE, s), c], [(MID + hx, y, s), (MID + hx, y, hz), c, (MID, RIDGE, s)],
            [(MID - hx, y, n), (MID - hx, y, -hz), c, (MID, RIDGE, n)], [(MID + hx, y, -hz), (MID + hx, y, n), (MID, RIDGE, n), c]):
        tiled(mesh, face, lod)
    for x in () if lod else (1.5, 4.35, 17.3, 20.3):
        box(mesh, x - .1, x + .1, NAVE - .12, NAVE + .1, -ROW, ROW, TIMBER, HYPOTHETICAL)


def porch(mesh, lod):
    e = HYPOTHETICAL
    z0, z1 = PORCH_ZS[0] - .8, SOUTH_W_OUT
    for z in PORCH_ZS:
        column(mesh, PORCH_X, z, 0, PORCH_COLUMN, .27, lod, PALE, INFERRED, cap=CAP, base=.3, capital=.5)
    points = [z0 - .1, *PORCH_ZS, z1 + .1]
    arches = [hole(a + .27, b - .27, PORCH_COLUMN, PORCH_COLUMN + min((b - a) / 2 - .27, 1.0), rise=min((b - a) / 2 - .27, 1.0)) for a, b in zip(points, points[1:]) if b - a > 1.2]
    solid(mesh, west(PORCH_X - .27), z0, z1, PORCH_COLUMN, PORCH_LOW, .54, STONE, arches, None, e, lod=lod, ends=True)
    x, y = PORCH_X - .55, PORCH_LOW - .05
    tiled(mesh, [(x, y, z0 - .15), (x, y, z1 + .15), (OUT_W, PORCH_HIGH, z1 + .15), (OUT_W, PORCH_HIGH, z0 - .15)], lod)
    floor(mesh, PORCH_X - .5, OUT_W, z0, z1, .003, PAVING, MEASURED)
    white_floor(mesh, PORCH_X + .5, OUT_W - .15, z0 + .3, z1 - .3, lod, (BLUE, RED, YELLOW))


def flower(mesh, x, z, r, y, color, evidence, turn=0.0):
    """Small flower with four petals in the shape of a cross."""
    for k in range(4):
        t = turn + k * math.pi / 2
        a, b = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
        c = np.array([x, z])
        shape(mesh, [tuple(c + a * .15 * r), tuple(c + a * .65 * r + b * .32 * r), tuple(c + a * r), tuple(c + a * .65 * r - b * .32 * r)], y, color, evidence)


def white_floor(mesh, x0, x1, z0, z1, lod, border=None):
    """White mosaic of large cubes with small red, yellow or blue flowers, as the pieces in the aisle and the porch show. Their number is an example."""
    if border:                                  # lines of blue, red and yellow round the field
        for i, color in enumerate((WHITE, *border, WHITE)):
            floor(mesh, x0 + .07 * i, x1 - .07 * i, z0 + .07 * i, z1 - .07 * i, .003 + .002 * i, color, INFERRED)
        x0, x1, z0, z1 = x0 + .35, x1 - .35, z0 + .35, z1 - .35
    else:
        floor(mesh, x0, x1, z0, z1, .004, WHITE, INFERRED)
    size = (.42, 1.3)[lod]
    nx, nz = max(1, round((x1 - x0) / size)), max(1, round((z1 - z0) / size))
    for i in range(nx):
        for j in range(nz):
            flower(mesh, x0 + (x1 - x0) * (i + .5) / nx, z0 + (z1 - z0) * (j + .5) / nz, (.075, .16)[lod], .0135, (RED, YELLOW, BLUE)[(i + 2 * j) % 3], INFERRED, math.pi / 4 * (i % 2))


def south_room(mesh, x0, x1, z0, z1, lod):
    """Fine mosaic of the south room: lines of white, blue, red, yellow and white, then leaf scrolls on dark greenish blue with white cross-shaped flowers,
    as the piece in its corner shows. What filled the middle is not known."""
    for i, (inset, color) in enumerate(((0, WHITE), (.12, BLUE), (.18, RED), (.24, YELLOW), (.30, WHITE), (.36, DEEP))):
        floor(mesh, x0 + inset, x1 - inset, z0 + inset, z1 - inset, .003 + .0015 * i, color, INFERRED)
    wide = .62
    a, b, c, d = x0 + .36, x1 - .36, z0 + .36, z1 - .36
    for i, (inset, color) in enumerate(((wide, YELLOW), (wide + .06, WHITE))):
        floor(mesh, a + inset, b - inset, c + inset, d - inset, .012 + .002 * i, color, HYPOTHETICAL)
    nx, nz = round((b - a - wide) / .6), round((d - c - wide) / .6)
    path = [(a + wide / 2 + (b - a - wide) * i / nx, c + wide / 2) for i in range(nx)] + [(b - wide / 2, c + wide / 2 + (d - c - wide) * i / nz) for i in range(nz)]
    path += [(b - wide / 2 - (b - a - wide) * i / nx, d - wide / 2) for i in range(nx)] + [(a + wide / 2, d - wide / 2 - (d - c - wide) * i / nz) for i in range(nz)]
    for k, (x, z) in enumerate(path):
        nxt = path[(k + 1) % len(path)]
        way = math.atan2(nxt[1] - z, nxt[0] - x)
        turn = 1 if k % 2 else -1
        first = way + turn * .5 * math.pi
        ring(mesh, x, z, .195, .235, .0125, GREEN, INFERRED, (16, 6)[lod], *sorted((first, first + turn * 1.65 * math.pi)))
        if lod:
            continue
        ring(mesh, x, z, .172, .195, .0125, YELLOW, INFERRED, 16, *sorted((first, first + turn * 1.65 * math.pi)))
        for j in range(7):                                                      # leaves along the stem
            t = first + turn * (j + .5) / 7 * 1.65 * math.pi
            e = np.array([math.cos(t), math.sin(t)])
            v = np.array([-e[1], e[0]]) * turn
            p = np.array([x, z])
            shape(mesh, [tuple(p + e * .232 - v * .05), tuple(p + e * .29 - v * .005), tuple(p + e * .232 + v * .045)], .0127, (YELLOW, RED)[j % 2], INFERRED)
            shape(mesh, [tuple(p + e * .173 - v * .035), tuple(p + e * .125 + v * .02), tuple(p + e * .173 + v * .035)], .0127, (GREEN, BLUE)[j % 2], INFERRED)
        flower(mesh, x, z, .10, .013, WHITE if k % 3 == 0 else (RED, YELLOW)[k % 2], INFERRED if k % 3 == 0 else HYPOTHETICAL, math.pi / 4)
    u, v, w, q = a + wide + .06, b - wide - .06, c + wide + .06, d - wide - .06
    nx, nz = max(1, round((v - u) / (.5, 1.2)[lod])), max(1, round((q - w) / (.5, 1.2)[lod]))
    for i in range(nx):
        for j in range(nz):
            flower(mesh, u + (v - u) * (i + .5) / nx, w + (q - w) * (j + .5) / nz, .11, .0155, (RED, BLUE)[(i + j) % 2], HYPOTHETICAL)


def floors(mesh, lod):
    f = lambda *a, c: floor(mesh, *a, c, INFERRED)
    f(OUT_W + .02, OUT_E - .3, NORTH - .1, SOUTH + .1, 0, c=PAVING)
    f(11.75 - .78, 11.75 + .78, ARM_S - .5, ARM_S + .3, .002, c=PAVING)
    f(ARM_W, ARM_E, SOUTH, ARM_S - .02, 0, c=PAVING)
    f(ARM_W, ARM_E, ARM_N + .02, NORTH, 0, c=PAVING)
    n = lambda a, b: (a, b)[lod]
    if not lod:                                 # marble in the nave: pieces of coloured slabs were found, some cut for a diagonal pattern; this layout is an example
        g = lambda *a, c: floor(mesh, *a, c, HYPOTHETICAL)
        for i, x in enumerate(np.arange(.05, 10.9, .98)):
            for j, z in enumerate(np.linspace(-ROW + .6, ROW - .6, 6)[:-1]):
                g(x, x + .96, z, z + 1.10, .006, c=(MARBLE, MARBLE2, MARBLE, REDDISH, MARBLE2, MARBLE, MARBLE2)[(3 * i + 5 * j + i * j) % 7])
        x0, x1, z0, z1, w = 11.0, SCREEN - .15, -ROW + .6, ROW - .6, .45
        g(x0, x1, z0, z1, .004, c=MARBLE)
        for i in range(8):
            for j in range(12):
                x, z = x0 + (x1 - x0) * (i + .5) / 8, z0 + (z1 - z0) * (j + .5) / 12
                d, e = (x1 - x0) / 16 - .008, (z1 - z0) / 24 - .008
                shape(mesh, [(x - d, z), (x, z + e), (x + d, z), (x, z - e)], .007, (MARBLE2, REDDISH)[(i + j) % 2], HYPOTHETICAL)
    white_floor(mesh, .15, ARM_W - .1, NORTH + .1, -ROW - .6, lod)
    white_floor(mesh, .15, ARM_W - .1, ROW + .6, SOUTH_W - .1, lod)
    x, z = ARM_W + 1.6, NORTH + .55                                               # small Greek cross in the mosaic south of the cave
    white_floor(mesh, ARM_W + 1.1, ARM_E - 1.1, NORTH + .1, -ROW - .6, lod)
    for a, b in ((.17, .045), (.045, .17)):
        floor(mesh, x - a, x + a, z - b, z + b, .013, RED, INFERRED)
    south_room(mesh, ARM_W + 1.1, ARM_E - 1.1, SOUTH + .3, ARM_S - .7, lod)
    # Oval basin for baptism, cut into the floor of the north aisle.
    t = np.linspace(0, 2 * np.pi, n(28, 14) + 1)
    at = lambda k, r, y: (3.4 + .4 * r * np.cos(k), y, -4.95 + .75 * r * np.sin(k))
    for a, b in zip(t, t[1:]):
        mesh.quad(at(a, 1.12, .036), at(a, 1, .036), at(b, 1, .036), at(b, 1.12, .036), MARBLE, MEASURED)
        mesh.triangle((3.4, .034, -4.95), at(b, 1, .034), at(a, 1, .034), CAVE, MEASURED)


def cave(mesh):
    """Dark inside of the cave, for the 3D viewer only: at the site the real cave is there."""
    a, b, z0, z1, h = *MOUTH, ARM_N + .01, -15.0, 2.7
    q = lambda *p: mesh.quad(*p, CAVE, 0)
    q((a, 0, z0), (b, 0, z0), (b, 0, z1), (a, 0, z1))
    q((a, 0, z1), (b, 0, z1), (b, h, z1), (a, h, z1))
    q((a, h, z1), (b, h, z1), (b, h, z0), (a, h, z0))
    q((a, 0, z0), (a, 0, z1), (a, h, z1), (a, h, z0))
    q((b, 0, z1), (b, 0, z0), (b, h, z0), (b, h, z1))


def as_found(part, lod):
    """The low walls that stand today are of rough stones of all sizes, dark and uneven on top (photograph of 2013)."""
    mesh, base, tops = Mesh(), 0, []
    for v, n, c, f in zip(part.v, part.n, part.c, part.f):
        f, base = f - base, base + len(v)
        if (c[:, 3] == MEASURED).all() and (c[:, :3] == STONE).all() and v[:, 1].max() > .1:
            if len(v) == 4 and (n[:, 1] > .9).all():
                (x0, y, z0), (x1, _, z1) = v.min(0), v.max(0)
                tops.append([x0, x1, z0, z1, y])
                continue
            c[:, :3] = RUBBLE
        mesh.v.append(v), mesh.n.append(n), mesh.c.append(c), mesh.f.append(f + mesh.count)
        mesh.count += len(v)
    whole = []                                      # the strips of one wall joined again
    for low in (0, 2):
        for t in sorted(tops, key=lambda t: (round(t[4], 3), round(t[2 - low], 3), round(t[3 - low], 3), t[low])):
            last = whole[-1] if whole else None
            if last and abs(last[4] - t[4]) < .001 and abs(last[2 - low] - t[2 - low]) + abs(last[3 - low] - t[3 - low]) < .002 and abs(last[low + 1] - t[low]) < .002:
                last[low + 1] = t[low + 1]
            else:
                whole.append(list(t))
        tops, whole = (whole, []) if low == 0 else (tops, whole)
    rough = np.random.default_rng(5)
    for x0, x1, z0, z1, y in whole:
        if lod:
            floor(mesh, x0, x1, z0, z1, y, MOSS, MEASURED)
            continue
        xs, zs = (np.linspace(a, b, max(2, round((b - a) / .2)) + 1) for a, b in ((x0 - .006, x1 + .006), (z0 - .006, z1 + .006)))
        q = np.array([[(x, y, z) for z in zs] for x in xs])
        q[1:-1, 1:-1, 1] += rough.uniform(-.05, .035, (len(xs) - 2, len(zs) - 2))
        q[1:-1, 1:-1, ::2] += rough.uniform(-.05, .05, (len(xs) - 2, len(zs) - 2, 2))
        k = np.cross(np.gradient(q, axis=0), np.gradient(q, axis=1))
        k *= np.where(k[..., 1:2] < 0, -1, 1) / np.linalg.norm(k, axis=2, keepdims=True)
        grid(mesh, q, k, MOSS, MEASURED)
    return mesh


def build(lod):
    mesh = Mesh()
    columns(mesh, lod)
    shell(mesh, lod)
    east_end(mesh, lod)
    roofs(mesh, lod)
    porch(mesh, lod)
    floors(mesh, lod)
    mesh = as_found(mesh, lod)
    cave(mesh)
    n = NORTH - .5
    footing(mesh, ((south(SOUTH_W_OUT), OUT_W, ARM_W), (south(SOUTH_OUT), ARM_E, OUT_E), (west(ARM_W), SOUTH_W_OUT, ARM_S), (east(ARM_E), SOUTH_OUT, ARM_S),
                   (south(ARM_S), ARM_W, ARM_E), (north(n), OUT_W, ARM_W), (north(n), ARM_E, OUT_E), (west(ARM_W), ARM_N, n), (east(ARM_E), ARM_N, n),
                   (west(OUT_W), n, SOUTH_W_OUT), (east(OUT_E), n, SOUTH_OUT)), STONE)
    ground(mesh, (PORCH_X, OUT_E, NORTH - .5, SOUTH_OUT), (-24, 44, -30, 32), -.05, GROUND)
    place(mesh, (MIDDLE_PAIR, 0, 0), 90)
    return finish(mesh, lod, ROUGHNESS, limit=(2.0, 4), light=225)


def check(v, n, c, f):
    real = v[(c[:, 3] == MEASURED) & (v[:, 1] > .3) & (v[:, 1] < 4.7)]
    for x in (-ROW, ROW):                       # the marked columns, after the turn
        for z in (0, MIDDLE_PAIR - EAST_PAIR):
            shaft = real[np.hypot(real[:, 0] - x, real[:, 2] - z) < .5]
            assert len(shaft) and abs((shaft[:, 0].max() + shaft[:, 0].min()) / 2 - x) < .01
    assert abs(v[c[:, 3] >= HYPOTHETICAL][:, 1].max() - RIDGE) < .25


if __name__ == '__main__':
    save(OUT, build, check, 'Byzantine church of Darat al Funun', Path(__file__).name)
