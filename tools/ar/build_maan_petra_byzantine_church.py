"""Build assets/ar/maan-petra-byzantine-church/model.glb: the Petra Church as it was in the 6th century, with three apses.

Plan: Fiema and others 2001, fig. 4a, with the published inside size. Heights: axonometric views by C. Kanellopoulos in the same book.
Numbers and sources: docs/ar/research/maan-petra-byzantine-church.md
Usage: python tools/ar/build_maan_petra_byzantine_church.py
"""
import math
from pathlib import Path

import numpy as np

from basilica import footing, nave_roof, slope, table
from church import (HYPOTHETICAL, INFERRED, JOINTS, MEASURED, TILES, TIMBER, Mesh, arcade, around, box, braid, disc, east, finish, floor, gable_end, grid, ground, hole, north,
                    place, ring, save, shape, shed_roof, solid, south, west)
from solids import ionic_capital, leaf, round_capital, slab

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'maan-petra-byzantine-church'

# +X runs along the nave towards the apse, +Z is south; 0 is the inner face of the west wall on the middle line.
NORTH_ROW, SOUTH_ROW = (2.57, 5.23, 7.79, 10.45, 13.07, 15.87, 18.22, 20.83), (2.66, 5.38, 7.90, 10.66, 13.20, 16.05, 18.33, 20.94)
# Drums still standing, read in two photos solved together. .40: only the foot is certain. Capitals and drums set on spacers in modern times are not counted.
NORTH_UP, SOUTH_UP = (.40, 1.07, .62, .80, .85, .70, 1.76, .40), (.40, .40, 1.63, 1.16, 1.25, .88, 2.09, 2.18)
SHIFT = {(3.78, 16.05): .085}                                   # sixth column of the south row stands further out than drawn, in both photos
MOULDED, ROUGH = {(-3.97, 5.23), (-3.97, 7.79)}, {(-3.97, 10.45), (3.78, 7.90), (3.78, 10.66), (3.78, 13.20)}   # what the photos show at the foot
# Broken top of the two long walls as it is seen in the photos: (distance from the west wall, height). Both doors have lost their lintel.
NORTH_TOP = ((-.85, 2.9), (4.85, 2.9), (4.86, 2.5), (5.10, 2.5), (5.11, 2.0), (6.07, 2.0), (6.08, 2.3), (6.4, 2.3), (6.41, 2.64), (15.85, 2.64), (15.86, 2.0), (16.92, 2.0), (16.93, 2.64), (23.4, 2.64))
SOUTH_TOP = ((-.85, 2.83), (12.3, 2.83), (23.4, 2.88))
ROW_N, ROW_S, R, COLUMN = -3.97, 3.78, .285, 5.5               # shafts are .27 to .30 thick in both photos; the plan's .65 m is the foot
IN_Z, MOUTH, OUT_W, OUT_E = 7.675, 23.21, -.85, 27.1
OUT_N, OUT_S = 8.34, 8.56
CROWN, LOW, HIGH, NAVE, RIDGE = 6.5, 7.6, 10.2, 12.6, 15.2      # read off the axonometric views, good to about 0.5 m
APSE_R, SPRING, SIDE = 2.67, 5.4, ((-6.03, 1.27), (5.76, 1.33))
EAST_BLOCK = 9.9
WEST_UP = 1.5
BEMA, STEPS = .60, ((17.31, .21), (17.60, .45), (17.87, .60))
STEP_END, BROKEN = 3.36, -2.95                                  # south end of the steps; north of BROKEN only their core is left
THICK, INNER = .56, 4.25

STONE, PLASTER, DRUM = (212, 162, 130), (250, 228, 202), (240, 212, 186)
MARBLE, PAVING, SEAT, STEP = (240, 212, 188), (232, 200, 174), (236, 206, 176), (226, 196, 168)
CREAM, DARK, RED, GREY, SAND = MOSAIC = ((216, 196, 164), (104, 74, 62), (184, 118, 90), (134, 116, 104), (226, 210, 180))
FIELD = (168, 134, 116)                                         # the mosaics as they look from a distance today
WHITE, SLATE, PURPLE, ROSE = OPUS = ((228, 220, 206), (112, 104, 102), (120, 78, 84), (190, 126, 104))
GOLD, BLUE = (196, 160, 84), (58, 74, 112)
GROUND = (200, 164, 136)
JOINTS[STONE] = (160, 116, 94)
ROUGHNESS = {STONE: .88, PLASTER: .74, DRUM: .82, MARBLE: .4, PAVING: .5, SEAT: .75, STEP: .6, FIELD: .75, GOLD: .35, BLUE: .35, GROUND: .96, TILES: .85, TIMBER: .8,
             JOINTS[STONE]: .92, **{c: .7 for c in MOSAIC}, **{c: .4 for c in OPUS}}

# The capitals were reused pieces of several kinds. Scroll, leaf and calyx capitals lie on the stumps today; which one stood where is open.
KINDS = {ROW_N: ('ionic', 'leaves', 'horned', 'corinthian', 'plain', 'leaves', 'leaves', 'horned'),
         ROW_S: ('horned', 'plain', 'corinthian', 'horned', 'ionic', 'leaves', 'corinthian', 'leaves')}


def capital(mesh, x, z, y0, y1, r, lod, kind):
    e, sides, h = HYPOTHETICAL, (24, 12)[lod], y1 - y0
    if kind == 'ionic':
        ionic_capital(mesh, x, z, y0, y1, r, lod, DRUM, e)
        return
    if kind == 'corinthian':
        round_capital(mesh, x, z, y0, y1, r, lod, DRUM, e)
        return
    bell = [(0, 1.0), (0, 1.12), (.07, 1.12), (.08, .98), (.45, 1.05), (.7, 1.28), (.8, 1.5)]
    mesh.lathe(x, z, [(y0 + h * t, r * q) for t, q in bell], DRUM, e, sides)
    if kind == 'leaves' and not lod:                    # a row of plain upright leaves
        for k in range(14):
            a = 2 * math.pi * k / 14
            out = np.array([math.cos(a), 0, math.sin(a)])
            leaf(mesh, np.array([x, y0 + .16 * h, z]) + out * r * 1.0, out, np.array([-out[2], 0, out[0]]), r * .38, .56 * h, r * .42, 4, DRUM, e)
    if kind == 'horned':                                # Nabataean: blocks at the corners and a boss on each side
        for q in range(4):
            a = math.pi / 4 + q * math.pi / 2
            c, d = math.cos(a), math.sin(a)
            ends = [np.array([x + c * r * t, y0 + h * y, z + d * r * t]) for t, y in ((1.02, .42), (1.82, .80))]
            wide = np.array([-d, 0, c]) * r * .30
            low, high = [ends[0] - wide, ends[0] + wide], [ends[1] - wide, ends[1] + wide]
            up = np.array([0, h * .10, 0])
            mesh.quad(low[1], low[0], high[0], high[1], DRUM, e)
            mesh.quad(high[1], high[0], high[0] + up, high[1] + up, DRUM, e)
            for m, k in ((0, 1), (1, -1)):
                side = [low[m], np.array([x + c * r, y0 + h * .90, z + d * r]) + wide * (1 if m else -1), high[m] + up, high[m]]
                mesh.quad(*side[::k], DRUM, e)
            b = q * math.pi / 2
            box(mesh, *sorted((x + math.cos(b) * r * 1.0 - abs(math.sin(b)) * r * .2, x + math.cos(b) * r * 1.52 + abs(math.sin(b)) * r * .2)), y0 + .62 * h, y0 + .84 * h,
                *sorted((z + math.sin(b) * r * 1.0 - abs(math.cos(b)) * r * .2, z + math.sin(b) * r * 1.52 + abs(math.cos(b)) * r * .2)), DRUM, e)
    slab(mesh, (x, z), r * 1.6, r * 1.6, y0 + h * .8, y1, 0, DRUM, e)


def post(mesh, x, z, stands, lod, kind, foot):
    """Column on a low round base. foot: 'moulded' where the rolls are still seen, 'rough' where a worn block is left, None for a bare shaft."""
    sides, top = (28, 12)[lod], COLUMN - .72
    size = lambda y: R * (1 - .10 * (y / COLUMN) ** 1.6)
    base = [(0, R * 1.36), (.09, R * 1.36), (.12, R * 1.30), (.16, R * 1.17), (.20, R * 1.17), (.23, R * 1.25), (.30, R * 1.24), (.36, size(.36))]
    mesh.lathe(x, z, base, DRUM, MEASURED if foot == 'moulded' else INFERRED, sides)
    if foot != 'moulded':                               # what is really there, inside the rebuilt base
        core = [(0, .355), (.10, .345), (.15, .305), (.24, size(.24)), (.36, size(.36))] if foot == 'rough' else [(0, size(0)), (.36, size(.36))]
        mesh.lathe(x, z, core, DRUM, MEASURED, sides)
    seen = stands > .40                                 # .40: no photo shows how high it stands
    for a, b, e in ((.36, stands, MEASURED if seen else INFERRED), (stands, top, INFERRED)):
        mesh.lathe(x, z, [(y, size(y)) for y in np.linspace(a, b, (5, 2)[lod])], DRUM, e, sides)
    fan = np.linspace(0, 2 * math.pi, sides + 1)        # broken top of the stump, closed
    end = stands if seen else .36
    for a, b in zip(fan, fan[1:]):
        rim = lambda t: (x + size(end) * math.cos(t), end, z + size(end) * math.sin(t))
        mesh.triangle(rim(a), (x, end, z), rim(b), DRUM, MEASURED)
    capital(mesh, x, z, top, COLUMN, size(top), lod, kind)


def layers(mesh, face, u0, u1, base, top, thick, color, ways, windows, stands, lod, inside=True):
    """Wall with a row of arched windows. The rows below and above the windows stay whole, so that their stones are drawn in full."""
    low, high = min(w['y0'] for w in windows) - .08, max(w['y1'] for w in windows) + .08
    solid(mesh, face, u0, u1, base, low, thick, color, ways, stands, HYPOTHETICAL, lod=lod, cap=False, inside=inside)
    solid(mesh, face, u0, u1, low, high, thick, color, windows, None, HYPOTHETICAL, lod=lod, cap=False, inside=inside)
    solid(mesh, face, u0, u1, high, top, thick, color, (), None, HYPOTHETICAL, lod=lod, cap=False, inside=inside)


def aisle(mesh, lod, s, x0, x1, end, outer, thick, stands, ways, windows):
    """Outer wall of an aisle, plastered inside, and its roof, which ends at the higher block of the apses. end: where the roof stops."""
    e = HYPOTHETICAL
    face, inside = (south(outer), south(outer - thick)) if s > 0 else (north(-outer), north(thick - outer))
    layers(mesh, face, x0, x1, 0, LOW, thick, STONE, ways, windows, stands, lod)
    a, b = sorted((s * (outer - thick), s * outer))      # the end at the west wall, or the wall looks hollow when the guesses are hidden
    y = float(np.interp(x0, *zip(*stands)))
    west(x0 + .02).quad(mesh, ((a, 0, 0), (b, 0, 0), (b, y, 0), (a, y, 0)), STONE, MEASURED)
    for w in ways:
        box(mesh, w['a'], w['b'], -.05, .034, *sorted((s * (outer + .03), s * (outer - thick))), STONE, MEASURED)
    solid(mesh, inside, x0 - OUT_W + .02, MOUTH, 0, LOW, .02, PLASTER, [*ways, *windows], None, INFERRED, lod=lod, cap=False)
    shed_roof(mesh, x0 - .2, end, (HIGH, s * INNER), (LOW, s * (outer + .1)), lod)
    if not lod:
        wall = outer - thick
        low, high = LOW - .30, slope(wall, INNER, outer, HIGH, LOW)
        for x in np.linspace(1.2, end - .9, 9):         # sloping rafters under the boards
            a, b = (s * (INNER - .02), HIGH - .16), (s * wall, high - .02)
            for u, w, sign in ((x - .08, x + .08, 1),):
                p = [(u, a[1] - .2, a[0]), (w, a[1] - .2, a[0]), (w, b[1] - .2, b[0]), (u, b[1] - .2, b[0])]
                q = [(k[0], k[1] + .2, k[2]) for k in p]
                if s < 0:
                    p, q = p[::-1], q[::-1]
                mesh.quad(*p, TIMBER, e)
                mesh.quad(p[1], q[1], q[2], p[2], TIMBER, e) if s > 0 else mesh.quad(p[2], q[2], q[3], p[3], TIMBER, e)
                mesh.quad(p[3], q[3], q[0], p[0], TIMBER, e) if s > 0 else mesh.quad(p[0], q[0], q[1], p[1], TIMBER, e)


def west_wall(mesh, lod):
    """Three doors below, three windows in the gable; as wide together as the middle door, so that the rows of stone run through."""
    e, thick = HYPOTHETICAL, -OUT_W
    doors = [around(z, w, 0, h) for z, w, h in ((-5.9, 1.25, 2.4), (-.04, 2.54, 3.4), (5.84, 1.35, 2.4))]
    lights = [around(z, .5, 10.9, 12.3 if z == -.04 else 12.0, evidence=e) for z in (-1.06, -.04, .98)]
    for w in doors:
        box(mesh, OUT_W - .03, 0, -.05, .034, w['a'], w['b'], STONE, MEASURED)
    fall = lambda outer: lambda z: slope(z, INNER, outer, HIGH, LOW)
    for a, b, top, ways in ((-INNER, INNER, NAVE, [doors[1], *lights]), (-OUT_N, -INNER, fall(OUT_N), doors[:1]), (INNER, OUT_S, fall(OUT_S), doors[2:])):
        # That it stands is certain; 1.5 m is an old estimate that no photo confirms.
        solid(mesh, west(OUT_W), a, b, 0, top, thick, STONE, ways, WEST_UP, e, lod=lod, inside=False, sure=INFERRED)
        solid(mesh, east(0), a, b, 0, WEST_UP, .01, STONE, [w for w in ways if w['y0'] == 0], WEST_UP, e, lod=lod, cap=False, inside=False, sure=INFERRED)
        cuts = [a, *(v for w in ways if w['y0'] == 0 for v in (w['a'], w['b'])), b]
        for p, q in zip(cuts[::2], cuts[1::2]):         # its top, inside the wall when the guesses are shown
            floor(mesh, OUT_W + .003, -.003, p, q, WEST_UP, STONE, INFERRED)
        solid(mesh, west(0), max(a, -IN_Z), min(b, IN_Z), 0, top, .02, PLASTER, ways, None, INFERRED, lod=lod, cap=False)
    gable_end(mesh, OUT_W, -1, 0, INNER, NAVE, RIDGE - .15, thick, STONE, e, PLASTER)


def halls(mesh, lod):
    e = HYPOTHETICAL
    lights = [around(x, .7, 10.55, 11.8, rise=.35, evidence=e) for x in (1.6, 4.2, 6.8, 9.4, 12.0, 14.6, 17.2, 19.8)]
    for z, xs, up in ((ROW_N, NORTH_ROW, NORTH_UP), (ROW_S, SOUTH_ROW, SOUTH_UP)):
        for x, h, kind in zip(xs, up, KINDS[z]):
            post(mesh, x, z + SHIFT.get((z, x), 0), h, lod, kind, 'moulded' if (z, x) in MOULDED else 'rough' if (z, x) in ROUGH else None)
        arcade(mesh, .15, MOUTH, xs, z, THICK, COLUMN, CROWN, NAVE, R, lod, PLASTER, None, e, lights)
        layers(mesh, south(INNER + .02) if z > 0 else north(-INNER - .02), OUT_W - .01, MOUTH + .45, HIGH - .35, NAVE, INNER + .018 - abs(z) - THICK / 2, STONE, (), lights, None, lod, inside=False)
        box(mesh, 0, .22, 0, WEST_UP, z - .3, z + .3, STONE, INFERRED)
        box(mesh, 0, .235, 0, COLUMN, z - .315, z + .315, PLASTER, INFERRED)
        solid(mesh, west(0), z - .28, z + .28, COLUMN, NAVE, .15, PLASTER, (), None, e, lod=lod, cap=False)
        box(mesh, MOUTH - .2, MOUTH, 0, 1.8 if z > 0 else 2.0, z - .34, z + .34, STONE, MEASURED)
        box(mesh, MOUTH - .215, MOUTH, .0, COLUMN, z - .355, z + .355, PLASTER, INFERRED)
    nave_roof(mesh, lod, OUT_W, MOUTH + .4, INNER, 4.0, NAVE, RIDGE, 7)
    west_wall(mesh, lod)
    small = [around(x, .6, 5.4, 6.5, rise=.3, evidence=e) for x in (3, 7.5, 12, 16.5, 21)]
    ways = [hole(5.13, 6.05, 0, 2.2), hole(15.92, 16.86, 0, 2.2)]
    aisle(mesh, lod, 1, OUT_W, MOUTH, MOUTH + .03, OUT_S, OUT_S - IN_Z, SOUTH_TOP, (), small)
    box(mesh, 13.4, 23.2, 2.8, 3.12, 8.0, OUT_S - .08, STONE, MEASURED)      # rough core of the south wall, higher than its face
    aisle(mesh, lod, -1, OUT_W, MOUTH, MOUTH + .03, OUT_N, OUT_N - IN_Z, NORTH_TOP, ways, small)


def rubble(mesh, a, b):
    """Broken masonry behind the face of an apse, from the edge a-b up to the east wall in three rough steps. Seen when the guessed parts are hidden."""
    line = lambda p: [(p[0] + min(.8 * k, (OUT_E - .6 - p[0]) * k / 3), p[1] + (EAST_TOP - p[1]) * k / 3) for k in range(4)] + [(OUT_E - .55, EAST_TOP)]
    p, q = line(a), line(b)
    for k in range(4):
        (ax, ay), (bx, by), (cx, cy), (dx, dy) = p[k], q[k], p[k + 1], q[k + 1]
        mesh.quad((ax, ay, a[2]), (bx, by, b[2]), (dx, by, b[2]), (cx, ay, a[2]), STONE, MEASURED)
        if k < 3:
            mesh.quad((cx, ay, a[2]), (dx, by, b[2]), (dx, dy, b[2]), (cx, cy, a[2]), STONE, MEASURED)


def hollow(mesh, x, z, r, spring, stands, lod):
    """Half-round end: bare stone as far as it stands, plaster over it, and a half dome. stands: (angle from north to south, height)."""
    up = lambda a: float(np.interp(math.degrees(a), *zip(*stands)))
    n = (24, 10)[lod]
    angle = np.linspace(-math.pi / 2, math.pi / 2, n + 1)
    at = lambda a, q, y: (x + q * math.cos(a), y, z + q * math.sin(a))
    for a, b in zip(angle, angle[1:]):
        for q, ya, yb, color, known in ((r + .02, up(a), up(b), STONE, MEASURED), (r, spring, spring, PLASTER, INFERRED)):
            mesh.quad(at(a, q, 0), at(b, q, 0), at(b, q, yb), at(a, q, ya), color, known)
        rubble(mesh, at(a, r + .02, up(a)), at(b, r + .02, up(b)))
    for a, side in ((angle[0], 1), (angle[-1], -1)):    # joins it to the wall in front
        p, y = z + (r + .02) * math.sin(a), up(a)
        q = ((x - .04, 0, p), (x, 0, p), (x, y, p), (x - .04, y, p))
        mesh.quad(*(q if side > 0 else q[::-1]), STONE, MEASURED)
    rise = np.linspace(0, math.pi / 2, (12, 5)[lod])
    dome = lambda lo, hi, color, q: grid(
        mesh, [[(x + q * math.cos(t) * math.cos(a), spring + q * math.sin(t), z + q * math.cos(t) * math.sin(a)) for t in rise if lo <= t <= hi] for a in angle[::-1]],
        [[(-math.cos(t) * math.cos(a), -math.sin(t), -math.cos(t) * math.sin(a)) for t in rise if lo <= t <= hi] for a in angle[::-1]], color, HYPOTHETICAL)
    return dome, rise, angle, at


# Masonry of the east end as both photos show it: height of the wall round the mouths of the apses from north (-) to south (+), of the three
# half-round walls from their north to their south end, and of the outer wall.
PIERS = ((-OUT_N, 2.64), (-7.32, 2.35), (-4.74, 2.35), (-2.69, 2.0), (2.69, 1.8), (4.41, 2.1), (7.11, 2.9), (OUT_S, 2.9))
APSES = {0: ((-90, 2.0), (-60, 1.5), (-25, 1.6), (-10, 2.0), (30, 2.3), (65, 2.4), (90, 1.8)), -1: ((-90, 2.35), (90, 2.35)), 1: ((-90, 2.1), (-60, 2.9), (90, 2.9))}
EAST_TOP = 3.4


def inner_cut(a, b, outer):
    """Where the slope of the aisle roof meets the flat top of the block behind it."""
    z = INNER + (HIGH - .13 + .3 - EAST_BLOCK) * (outer - INNER) / (HIGH - LOW)
    return z if b > 0 else -z


def sanctuary(mesh, lod):
    e, w = HYPOTHETICAL, .35
    c = MOUTH + w
    arches = [hole(-APSE_R, APSE_R, 0, SPRING + APSE_R, APSE_R), *(hole(z - r, z + r, 0, 3.5 + r, r) for z, r in SIDE)]
    # The wall round the mouths of the apses: stone as far as it stands, plaster in front of it and above.
    for a, b in ((-INNER, -APSE_R - .02), (APSE_R + .02, INNER)):
        solid(mesh, west(MOUTH), a, b, 0, 2.9, w - .02, STONE, (), PIERS, e, lod=lod, ends=True)
    solid(mesh, west(MOUTH - .015), -INNER, INNER, 0, NAVE, w + .015, PLASTER, arches[:1], None, e, lod=lod, cap=False)
    for (a, b), h in zip(((-OUT_N, -INNER), (INNER, OUT_S)), arches[1:]):
        for u0, u1 in ((a, h['a'] - .02), (h['b'] + .02, b)):
            solid(mesh, west(MOUTH), u0, u1, 0, 2.9, w - .02, STONE, (), PIERS, e, lod=lod, ends=True)
        inner, outer = min(abs(a), abs(b)), max(abs(a), abs(b))
        solid(mesh, west(MOUTH - .015), max(a, -IN_Z), min(b, IN_Z), 0, lambda z, outer=outer: slope(z, inner, outer, HIGH, LOW), w + .015, PLASTER, [h], None, e, lod=lod, cap=False)
        solid(mesh, west(MOUTH), a, b, 6.4, lambda z, outer=outer: max(EAST_BLOCK, slope(z, inner, outer, HIGH, LOW) + .3), w, STONE, (), None, e, lod=lod, cuts=[inner_cut(a, b, outer)])
    gable_end(mesh, MOUTH + .44, 1, 0, INNER, NAVE, RIDGE - .05, .44, STONE, e, lining=PLASTER)
    solid(mesh, east(MOUTH + .44), -INNER, INNER, EAST_BLOCK - .2, NAVE + .05, .06, STONE, (), None, e, lod=lod, cap=False, inside=False)
    dome, rise, angle, at = hollow(mesh, c, 0, APSE_R, SPRING, APSES[0], lod)
    dome(0, 2, GOLD, APSE_R)
    for a, b in zip(angle, angle[1:]):                  # band of blue glass with gold squares under the half dome
        for y0, y1, color in ((SPRING - .62, SPRING - .55, RED), (SPRING - .55, SPRING - .07, BLUE), (SPRING - .07, SPRING, RED)):
            mesh.quad(at(a, APSE_R - .012, y0), at(b, APSE_R - .012, y0), at(b, APSE_R - .012, y1), at(a, APSE_R - .012, y1), color, e)
        if not lod:
            m, d, y = (a + b) / 2, (b - a) * .26, SPRING - .31
            mesh.quad(at(m, APSE_R - .02, y - .11), at(m + d, APSE_R - .02, y), at(m, APSE_R - .02, y + .11), at(m - d, APSE_R - .02, y), GOLD, e)
    for z, r in SIDE:
        dome, *_ = hollow(mesh, c, z, r, 3.5, APSES[1 if z > 0 else -1], lod)
        dome(0, 2, PLASTER, r)
    # One block of masonry holds the three apses.
    solid(mesh, east(OUT_E), -OUT_N, OUT_S, 0, EAST_BLOCK, .6, STONE, (), EAST_TOP, e, lod=lod)
    for face, y in ((south(OUT_S), 2.9), (north(-OUT_N), 2.64)):
        steps = [(MOUTH, y)]                            # broken in the same steps as the rubble behind it
        for k in (1, 2, 3):
            steps += [(c - .03 + .8 * k, steps[-1][1]), (c - .029 + .8 * k, y + (EAST_TOP - y) * k / 3)]
        solid(mesh, face, MOUTH, OUT_E, 0, EAST_BLOCK, .6, STONE, (), (*steps, (OUT_E, EAST_TOP)), e, lod=lod)
    top = lambda u: float(np.interp(u, *zip(*PIERS)))
    for a, b in ((-OUT_N + .02, -7.31), (-4.75, -2.68), (2.68, 4.42), (7.10, OUT_S - .02)):         # rubble between the apses, so that nothing is hollow
        rubble(mesh, (c - .03, top(a), a), (c - .03, top(b), b))
    for i in range(6):
        a, b = -OUT_N + (OUT_N + OUT_S) * i / 6, -OUT_N + (OUT_N + OUT_S) * (i + 1) / 6
        box(mesh, MOUTH + .3, OUT_E - .5, EAST_BLOCK - .6, EAST_BLOCK - .4, a, b, STONE, e)
    # Raised floor with three steps, and its two wings in the aisles.
    n0, s0 = ROW_N + .3, ROW_S - .3
    for (x, y), end in zip(STEPS, (17.60, 17.87, 18.32)):
        box(mesh, x, end, 0, y, n0, BROKEN, STEP, INFERRED)
        for i in range(4):
            box(mesh, x, end, 0, y, BROKEN + (STEP_END - BROKEN) * i / 4, BROKEN + (STEP_END - BROKEN) * (i + 1) / 4, STEP, MEASURED)
    box(mesh, 17.40, 18.33, 0, .20, n0 + .04, BROKEN + .01, STONE, MEASURED)     # core of the broken end
    box(mesh, 17.90, 18.33, 0, .58, n0 + .04, BROKEN + .01, STONE, MEASURED)
    for i in range(4):
        box(mesh, 18.32, MOUTH + w + .02, 0, BEMA, n0 + (s0 - n0) * i / 4, n0 + (s0 - n0) * (i + 1) / 4, STEP, MEASURED)
    box(mesh, 18.3, 22.0, 0, BEMA, -4.55, n0, STEP, MEASURED)
    box(mesh, 18.0, 22.0, 0, BEMA, s0, 4.45, STEP, MEASURED)
    # Steps and seats for the clergy: the south half was found, the north half is its mirror image.
    n = (24, 12)[lod]
    back = APSE_R
    a = np.linspace(-np.pi / 2, np.pi / 2, n + 1)
    at = lambda q, t, y: (c + q * np.cos(t), y, q * np.sin(t))
    for p, q in zip(a, a[1:]):
        known = MEASURED if (p + q) / 2 > 0 else INFERRED
        for r0, r1, y0, y1 in ((1.10, 1.37, BEMA, 1.32), (1.37, back, 1.32, 1.59)):
            mesh.quad(at(r0, p, y0), at(r0, q, y0), at(r0, q, y1), at(r0, p, y1), SEAT, known)
            mesh.quad(at(r0, p, y1), at(r0, q, y1), at(r1, q, y1), at(r1, p, y1), SEAT, known)
    for r0, r1, y1 in ((1.10, 1.37, 1.32), (1.37, back, 1.59)):      # ends of the seats, and the north side of the half that was found
        mesh.quad((c - .004, BEMA, r0), (c - .004, BEMA, r1), (c - .004, y1, r1), (c - .004, y1, r0), SEAT, MEASURED)
        mesh.quad((c - .004, BEMA, -r1), (c - .004, BEMA, -r0), (c - .004, y1, -r0), (c - .004, y1, -r1), SEAT, INFERRED)
        mesh.quad((c + r1, BEMA, .001), (c + r0, BEMA, .001), (c + r0, y1, .001), (c + r1, y1, .001), SEAT, MEASURED)
    for x, y, half in ((22.7, .85, 1.9), (23.35, 1.03, 1.08)):
        for lo, hi, known in ((-half, 0, INFERRED), (0, half, MEASURED)):
            box(mesh, x, c + .55, BEMA, y, lo, hi, STEP, known)
    box(mesh, c + 1.75, c + back - .05, 1.59, 1.98, -.42, .42, SEAT, e)
    box(mesh, c + 2.35, c + back - .02, 1.98, 2.75, -.42, .42, SEAT, e)
    table(mesh, 20.9, 0, BEMA, MARBLE, lod)
    x = 17.98
    screen(mesh, (((x, n0 + .1), (x, -.75)), ((x, .75), (x, s0 - .1)), ((x, n0 + .1), (22.0, n0 + .1)), ((x, s0 - .1), (22.0, s0 - .1))), BEMA, .95, lod)
    pulpit(mesh, 16.37, -3.05, lod)


def screen(mesh, runs, y, height, lod, gap=1.3):
    """Low marble screen: posts with knobs, slabs in raised frames with a cross or a lozenge. The carving is an example."""
    for (ax, az), (bx, bz) in runs:
        long = math.hypot(bx - ax, bz - az)
        n = max(1, round(long / gap))
        ux, uz = (bx - ax) / long, (bz - az) / long
        for i in range(n + 1):
            x, z = ax + (bx - ax) * i / n, az + (bz - az) * i / n
            box(mesh, x - .08, x + .08, y, y + height + .06, z - .08, z + .08, MARBLE, INFERRED)
            if not lod:
                mesh.lathe(x, z, [(y + height + .06, .05), (y + height + .09, .035), (y + height + .13, .06), (y + height + .19, .055), (y + height + .22, .0)], MARBLE, HYPOTHETICAL, 10)
            if i == n:
                break
            for lo, hi, d, known in ((0, .10, .05, INFERRED), (.10, height - .10, .03, INFERRED), (height - .10, height, .05, INFERRED)):
                p, q = .08, long / n - .08
                cx, cz, dx, dz = sorted((x + ux * p, x + ux * q)), sorted((z + uz * p, z + uz * q)), abs(uz) * d, abs(ux) * d
                box(mesh, cx[0] - dx, cx[1] + dx, y + lo, y + hi, cz[0] - dz, cz[1] + dz, MARBLE, known)
            if lod:
                continue
            m, h = long / n / 2, y + height / 2
            for side in (-1, 1):
                at = lambda u, v, d=.036: (x + ux * (m + u) + side * uz * d, h + v, z + uz * (m + u) - side * ux * d)
                figures = [[(-.03, -.24), (.03, -.24), (.03, .24), (-.03, .24)], [(-.20, .03), (.20, .03), (.20, .09), (-.20, .09)]] if i % 2 else \
                    [[(-.30, 0), (0, -.26), (0, -.20), (-.23, 0)], [(0, -.26), (.30, 0), (.23, 0), (0, -.20)], [(.30, 0), (0, .26), (0, .20), (.23, 0)], [(0, .26), (-.30, 0), (-.23, 0), (0, .20)]]
                for f in figures:
                    mesh.quad(*[at(*k) for k in f[::side]], WHITE, HYPOTHETICAL)


def pulpit(mesh, x, z, lod):
    """Six-sided stand for reading, on small columns."""
    ring = lambda r: [(x + r * math.cos(math.pi / 3 * k), z + r * math.sin(math.pi / 3 * k)) for k in range(6)]
    for r, y0, y1 in ((.72, 0, .22), (.72, 1.95, 2.15)):
        p = ring(r)
        for (ax, az), (bx, bz) in zip(p, p[1:] + p[:1]):
            mesh.quad((bx, y0, bz), (ax, y0, az), (ax, y1, az), (bx, y1, bz), MARBLE, INFERRED)
            mesh.triangle((ax, y1, az), (x, y1, z), (bx, y1, bz), MARBLE, INFERRED)
            mesh.triangle((bx, y0, bz), (x, y0, z), (ax, y0, az), MARBLE, INFERRED)
    for ax, az in ring(.55):
        mesh.lathe(ax, az, [(.22, .1), (.3, .1), (.34, .07), (1.8, .065), (1.86, .1), (1.95, .1)], MARBLE, INFERRED, (10, 6)[lod])
    p, q = ring(.68), ring(.60)
    for i in range(6):
        if i in (0, 5):                                 # open towards the bridge from the raised floor
            continue
        (ax, az), (bx, bz), (cx, cz), (dx, dz) = p[i], p[(i + 1) % 6], q[i], q[(i + 1) % 6]
        mesh.quad((bx, 2.15, bz), (ax, 2.15, az), (ax, 3.15, az), (bx, 3.15, bz), MARBLE, INFERRED)
        mesh.quad((cx, 2.15, cz), (dx, 2.15, dz), (dx, 3.15, dz), (cx, 3.15, cz), MARBLE, INFERRED)
        mesh.quad((ax, 3.15, az), (cx, 3.15, cz), (dx, 3.15, dz), (bx, 3.15, bz), MARBLE, INFERRED)
        if i == 1:
            mesh.quad((ax, 2.15, az), (cx, 2.15, cz), (cx, 3.15, cz), (ax, 3.15, az), MARBLE, INFERRED)
        if i == 4:
            mesh.quad((dx, 2.15, dz), (bx, 2.15, bz), (bx, 3.15, bz), (dx, 3.15, dz), MARBLE, INFERRED)


def star(mesh, x, z, w, y, tones, known):
    """Square of cut marble: a middle square, light corners and dark points between them, as the remains by the west door show it."""
    light, dark, middle = tones
    t = w / 3
    floor(mesh, x + .012, x + w - .012, z + .012, z + w - .012, y, light, known)
    a, b, c, d = x + t, x + 2 * t, z + t, z + 2 * t
    shape(mesh, [(a, c), (b, c), (b, d), (a, d)], y + .003, middle, known)
    m, n = x + w / 2, z + w / 2
    for p in ([(a, z + .012), (a, c), (m, c)], [(b, z + .012), (b, c), (m, c)], [(a, z + w - .012), (a, d), (m, d)], [(b, z + w - .012), (b, d), (m, d)],
              [(x + .012, c), (a, c), (a, n)], [(x + .012, d), (a, d), (a, n)], [(x + w - .012, c), (b, c), (b, n)], [(x + w - .012, d), (b, d), (b, n)]):
        shape(mesh, p, y + .003, dark, known)


def marble_floor(mesh, x0, x1, z0, z1, y, nx, nz, lod, first=0):
    """Floor of cut marble in framed fields. Only traces survive: the kind of work is certain, the drawing of most fields is an example."""
    floor(mesh, x0, x1, z0, z1, y, WHITE, INFERRED)
    w, d, g = (x1 - x0) / nx, (z1 - z0) / nz, .16
    for i in range(nx):
        for j in range(nz):
            a, b, c, f = x0 + w * i + g / 2, x0 + w * (i + 1) - g / 2, z0 + d * j + g / 2, z0 + d * (j + 1) - g / 2
            kind, tone = (i + j + first) % 3, (PURPLE, SLATE, ROSE)[(i + 2 * j) % 3]
            known = INFERRED if kind == 0 and first + i == 0 else HYPOTHETICAL
            floor(mesh, a, b, c, f, y + .003, (SLATE, ROSE, PURPLE)[kind], HYPOTHETICAL)
            a, b, c, f = a + .05, b - .05, c + .05, f - .05
            floor(mesh, a, b, c, f, y + .006, WHITE, HYPOTHETICAL)
            if lod:
                disc(mesh, (a + b) / 2, (c + f) / 2, min(b - a, f - c) * .36, y + .010, tone, HYPOTHETICAL, 4 if kind != 1 else 12)
                continue
            p, q = max(1, round((b - a) / .95)), max(1, round((f - c) / .95))
            u, v = (b - a) / p, (f - c) / q
            if kind == 0:
                k = min(u, v)
                for r in range(p):
                    for t in range(q):
                        star(mesh, a + u * r + (u - k) / 2, c + v * t + (v - k) / 2, k, y + .009, (WHITE, SLATE, tone), known)
            elif kind == 1:                             # one large disc with four small ones
                m, o, r = (a + b) / 2, (c + f) / 2, min(b - a, f - c) / 2
                ring(mesh, m, o, r * .80, r * .92, y + .009, SLATE, HYPOTHETICAL, 32)
                disc(mesh, m, o, r * .72, y + .009, tone, HYPOTHETICAL, 32)
                for s in (-1, 1):
                    for t in (-1, 1):
                        disc(mesh, m + s * ((b - a) / 2 - r * .17), o + t * ((f - c) / 2 - r * .17), r * .13, y + .010, PURPLE, HYPOTHETICAL, 14)
            else:                                       # lozenges
                p, q = 2 * p, 2 * q
                u, v = (b - a) / p, (f - c) / q
                for r in range(p):
                    for t in range(q):
                        m, o = a + u * (r + .5), c + v * (t + .5)
                        shape(mesh, [(m - u / 2, o), (m, o + v / 2), (m + u / 2, o), (m, o - v / 2)], y + .009, (tone, SLATE)[(r + t) % 2], HYPOTHETICAL)


def oval(x, z, a, b, turn=0.0, n=10):
    c, s = math.cos(turn), math.sin(turn)
    return [(x + a * math.cos(t) * c - b * math.sin(t) * s, z + a * math.cos(t) * s + b * math.sin(t) * c) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def bar(ax, ay, bx, by, w0, w1):
    n = np.array([ay - by, bx - ax]) / max(1e-6, math.hypot(bx - ax, by - ay))
    return [(ax + n[0] * w0, ay + n[1] * w0), (bx + n[0] * w1, by + n[1] * w1), (bx - n[0] * w1, by - n[1] * w1), (ax - n[0] * w0, ay - n[1] * w0)]


def beast(neck, tall, body=.17, ears=False, mane=False):
    """Animal in side view, looking right, inside a circle of radius 1. neck: length, tall: height of the back."""
    hx, hy = .42 + neck * .45, tall + neck
    legs = [bar(k, tall - .05, k + s, -.62, .07, .045) for k, s in ((-.42, -.06), (-.28, .06), (.24, -.05), (.38, .06))]
    figure = [oval(0, tall, .50, body), *legs, bar(.36, tall + .05, hx, hy, .11, .07), oval(hx + .10, hy + .02, .17, .085, -.35, 8), bar(-.48, tall + .08, -.68, tall - .30, .03, .02)]
    if ears:
        figure += [bar(hx, hy + .05, hx - .06, hy + .22, .03, .01), bar(hx + .06, hy + .05, hx + .04, hy + .22, .03, .01)]
    return figure + ([oval(.42, tall + .12, .20, .22, 0, 8)] if mane else [])


FIGURES = {
    'horse': beast(.34, .02, ears=True), 'lion': beast(.16, -.06, mane=True), 'bull': beast(.14, 0, .23, ears=True), 'camel': beast(.42, .06) + [oval(-.05, .24, .18, .13, 0, 8)],
    'giraffe': beast(.62, -.06, .14, ears=True), 'elephant': [oval(-.08, .05, .48, .30), oval(.42, .20, .20, .18), bar(.56, .12, .66, -.45, .06, .03), *(bar(k, -.1, k, -.62, .10, .09) for k in (-.40, -.20, .10, .26))],
    'bird': [oval(0, 0, .40, .20, .35), bar(-.30, -.10, -.72, -.32, .05, .12), bar(.28, .16, .40, .50, .07, .05), oval(.44, .56, .10, .08, 0, 7), bar(.52, .55, .68, .50, .03, .005), bar(.02, -.16, .04, -.60, .025, .02), bar(.14, -.12, .18, -.60, .025, .02)],
    'fish': [oval(.05, 0, .50, .20), bar(-.36, 0, -.70, 0, .05, .20), bar(.05, .15, -.10, .34, .10, .03)],
    'basket': [bar(0, -.50, 0, .05, .24, .42), *(oval(k, .16, .15, .15, 0, 8) for k in (-.27, 0, .27)), *(oval(k, .36, .14, .14, 0, 8) for k in (-.13, .14))],
    'person': [bar(0, -.62, 0, .28, .30, .20), oval(0, .50, .15, .17), bar(-.16, .22, -.48, -.10, .06, .045), bar(.16, .22, .50, .30, .06, .045), bar(-.10, -.60, -.10, -.76, .06, .05), bar(.10, -.60, .10, -.76, .06, .05)],
    'vase': [bar(0, -.70, 0, -.55, .26, .10), oval(0, -.18, .40, .40), bar(0, .15, 0, .45, .16, .30), bar(-.30, 0, -.42, .35, .04, .04), bar(.30, 0, .42, .35, .04, .04)]}


def figure(mesh, name, x, z, size, y, up, color, mirror=False, known=HYPOTHETICAL):
    """Flat outline of an animal, a person or a vessel. up: 'n' or 'e', the side of the church its head points to."""
    for k, part in enumerate(FIGURES[name]):
        p = [((-a if mirror else a) * size, b * size) for a, b in part]
        shape(mesh, [(x + a, z - b) if up == 'n' else (x + b, z + a) for a, b in p], y + .0004 * k, color, known)


def band(mesh, x0, x1, z0, z1, y, width, lod):
    """Border of the aisle floors: twisted strands between dark and light lines."""
    floor(mesh, x0, x1, z0, z1, y, DARK, INFERRED)
    floor(mesh, x0 + .04, x1 - .04, z0 + .04, z1 - .04, y + .002, CREAM, INFERRED)
    if not lod:
        braid(mesh, x0 + .07, x1 - .07, z0 + .07, z1 - .07, y + .004, width - .16, (DARK, CREAM, GREY), INFERRED)
    floor(mesh, x0 + width - .06, x1 - width + .06, z0 + width - .06, z1 - width + .06, y + .007, RED, INFERRED)
    floor(mesh, x0 + width, x1 - width, z0 + width, z1 - width, y + .009, FIELD, INFERRED)


def aisle_floors(mesh, lod):
    """North: a vine that grows from a vase at the west end and frames three rows of pictures. South: three columns, the seasons and other figures in the middle one.
    The scheme is known; the figures here are simplified and their order is an example."""
    y, x0, x1, b = .006, .25, 18.2, .42
    animals = ('horse', 'bird', 'camel', 'lion', 'basket', 'bull', 'bird', 'giraffe', 'person', 'elephant', 'bird', 'horse', 'basket', 'lion', 'person', 'camel', 'bird')
    for z0, z1, north_side in ((-IN_Z + .06, ROW_N - .46, True), (ROW_S + .46, IN_Z - .06, False)):
        band(mesh, x0, x1, z0, z1, y, b, lod)
        a0, c0, wide = x0 + b, z0 + b, (z1 - z0 - 2 * b) / 3
        n = round((x1 - x0 - 2 * b) / wide)
        long = (x1 - x0 - 2 * b) / n
        r = min(long, wide) / 2
        for i in range(n):
            for j in range(3):
                x, z, k = a0 + long * (i + .5), c0 + wide * (j + .5), i * 3 + j
                color = (DARK, GREY, RED)[(i + 2 * j) % 3]
                if not north_side and j == 1:           # figures in square frames
                    floor(mesh, x - r * .96, x + r * .96, z - r * .96, z + r * .96, y + .011, DARK, INFERRED)
                    floor(mesh, x - r * .88, x + r * .88, z - r * .88, z + r * .88, y + .013, CREAM, INFERRED)
                    if not lod:
                        figure(mesh, 'person', x, z, r * .92, y + .016, 'e', (RED, GREY, DARK)[i % 3], i % 2 == 1)
                        shape(mesh, [(x + b2 * r * .92, z + a2 * r * .92) for a2, b2 in oval(0, .50, .10, .12)], y + .022, SAND, HYPOTHETICAL)
                    continue
                if lod:
                    disc(mesh, x, z, r * .97, y + .011, CREAM, INFERRED, 8)
                    continue
                ring(mesh, x, z, r * .88, r * .99, y + .011, DARK, INFERRED, 18)
                disc(mesh, x, z, r * .88, y + .011, CREAM, INFERRED, 18)
                name = 'vase' if north_side and (i, j) == (0, 1) else animals[(k * 5 + i) % len(animals)] if north_side else ('bird', 'horse', 'fish', 'lion', 'fish', 'bird', 'bull')[(k + i) % 7]
                figure(mesh, name, x, z, r * .92, y + .014, 'n' if north_side else 'e', color, (i + j) % 2 == 1)
                if i and j and north_side:              # grapes between the circles
                    for u, v in ((0, 0), (.05, .05), (-.05, .05), (0, .10)):
                        disc(mesh, x - long / 2 + u, z - wide / 2 + v - .04, .034, y + .012, DARK, INFERRED, 5)
    # The two half-round floors of the side apses and the early floor with animals in front of the southern one.
    c = MOUTH + .35
    for z, r in SIDE:
        for q, color, lift in ((r - .02, DARK, 0), (r - .10, CREAM, .002), (r - .22, RED, .004), (r - .27, FIELD, .006)):
            k = [(c + q * math.cos(t), z + q * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, (18, 8)[lod])]
            shape(mesh, k, y + lift, color, INFERRED)
        if not lod:
            figure(mesh, 'vase', c + r * .42, z, r * .34, y + .010, 'e', CREAM)
    x0, x1, z0, z1 = 22.08, 23.14, ROW_S + .46, IN_Z - .06
    band(mesh, x0, x1, z0, z1, y, .16, 1)
    if not lod:
        for k, name in enumerate(('bird', 'bull', 'lion')):
            figure(mesh, name, (x0 + x1) / 2, z0 + (z1 - z0) * (k + .5) / 3, .40, y + .012, 'e', (CREAM, SAND, CREAM)[k])


def floors(mesh, lod):
    cut = [OUT_W, 0, 6, 12, MOUTH + 1, OUT_E - .7]             # to the back of the apses
    for a, b in zip(cut, cut[1:]):
        floor(mesh, a, b, ROW_N - .42, ROW_S + .42, 0, PAVING, MEASURED)
        for z0, z1 in ((-OUT_N + .1, ROW_N - .42), (ROW_S + .42, OUT_S - .1)):
            floor(mesh, a, b, z0, z1, 0, FIELD if a >= 0 else PAVING, MEASURED)
    aisle_floors(mesh, lod)
    marble_floor(mesh, .1, 17.28, ROW_N + .52, ROW_S - .52, .005, 7, 3, lod)
    marble_floor(mesh, 18.1, 22.65, ROW_N + .42, ROW_S - .42, BEMA + .004, 2, 3, lod, 1)


def build(lod):
    mesh = Mesh()
    halls(mesh, lod)
    sanctuary(mesh, lod)
    floors(mesh, lod)
    footing(mesh, ((south(OUT_S), OUT_W, OUT_E), (east(OUT_E), -OUT_N, OUT_S), (north(-OUT_N), OUT_W, OUT_E), (west(OUT_W), -OUT_N, OUT_S)), STONE)
    ground(mesh, (OUT_W, OUT_E, -OUT_N, OUT_S), (-24, 46, -30, 30), -.05, GROUND)
    place(mesh, (0, 0, 0), 90)
    return finish(mesh, lod, ROUGHNESS, limit=(2.2, 4.5), light=240)


def check(v, n, c, f):
    assert abs(v[c[:, 3] >= HYPOTHETICAL][:, 1].max() - RIDGE) < .2
    real = v[c[:, 3] == MEASURED]
    for z, xs in ((ROW_N, NORTH_ROW), (ROW_S, SOUTH_ROW)):
        for x in [x for x, h in zip(xs, NORTH_UP if z < 0 else SOUTH_UP) if h > .8 and x < 18]:
            at = z + SHIFT.get((z, x), 0)
            near = real[(np.hypot(real[:, 0] - at, real[:, 2] + x) < R * 1.1) & (real[:, 1] > .45)]
            assert abs((near[:, 0].max() + near[:, 0].min()) / 2 - at) < .02, (x, z)


if __name__ == '__main__':
    save(OUT, build, check, 'Byzantine church, Petra', Path(__file__).name)
