"""Build assets/ar/madaba-mount-nebo-basilica/model.glb: the Memorial of Moses on Mount Nebo, about AD 600.

Plan, floors, columns and the height of every broken shaft are from the excavators' plan as printed by D. Bianchi,
A Shrine to Moses (2021), fig. 14 (CC BY 4.0). One column still has its full height. Nothing is known of the
walls above the columns. Numbers and sources: docs/ar/research/madaba-mount-nebo-basilica.md
Usage: python tools/ar/build_madaba_mount_nebo_basilica.py
"""
from pathlib import Path
import math

import numpy as np

from church import (HYPOTHETICAL, INFERRED, JOINTS, MEASURED, TILES, TIMBER, Mesh, apse, arcade, around, box, column, disc, east, finish, floor,
                    gable_end, gable_roof, grid, ground, hole, north, place, ring, save, shape, shed_roof, skirt, solid, south, turned, west)

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'madaba-mount-nebo-basilica'

# +X is east, measured from the inside of the west wall; +Z is south, measured from the middle of the nave.
NORTH_ROW = (2.3, 4.9, 7.6, 10.2, 12.8, 15.5, 18.1, 20.9)
SOUTH_ROW = (2.3, 4.9, 7.5, 10.2, 12.8, 15.4, 18.2, 20.8)
NORTH_TOPS = (4.67, 2.22, 2.10, 2.46, 1.79, 2.55, 1.77, 2.18)          # west to east, above the west door sill
SOUTH_TOPS = (1.81, 2.14, 2.28, 2.09, 2.31, 2.23, 1.83, 2.25)
ROW, SHAFT, COLUMN = 3.38, .30, 4.70
HALL, WALL, WEST_WALL = 6.65, .90, .87
PIER_W, PIER_E = 23.3, 24.8                     # walls between the aisles and the sanctuary
SIDE_APSE = (28.3, 3.20)                        # middle and radius of the north and south recesses
APSE = (31.6, -.20, 3.10)
APSE_TOPS = (2.90, 3.32, 1.02)                  # broken top of the wall: north and middle, then the south end from this angle on (plan: 2.96 to 3.40)
TREAD = .28                                     # clergy steps, from the broken ends in the photograph
CORNER = 31.57                                  # columns in the corners of the apse
PULPIT = (20.77, 2.30, .56)                     # six-sided base found south of the altar steps
FONT = (23.87, 10.68, .68)
SANCTUARY, SCREEN = .40, 22.9
NORTH_OUT, SOUTH_OUT = -15.5, 14.5
CHAPEL_E, HALL_E = 27.0, 24.6
PORCH = ((-4.8, -7.1), (-4.8, -1.66), (-4.8, 1.86), (-4.8, 7.3))
# --- Not known: chosen so that the parts above fit together. ---
AISLE_LOW, AISLE_HIGH, NAVE_TOP, RIDGE = 5.30, 6.70, 9.00, 11.10
BLOCK, SIDE_SPRING, APSE_SPRING, ROOMS = 7.20, 3.50, 4.30, 3.60
THICK = .60

STONE, WARM = (212, 192, 152), (222, 206, 172)
PLASTER, GOLD = (230, 220, 198), (208, 178, 112)
MARBLE = (226, 224, 218)
WHITE, BLACK, RED, OCHRE, BLUE = (228, 216, 190), (74, 72, 74), (166, 84, 66), (206, 164, 98), (102, 116, 126)
SLABS = (196, 184, 160)
PAVING = (190, 172, 142)
JOINTS[STONE] = (172, 152, 114)
ROUGHNESS = {STONE: .72, WARM: .68, PLASTER: .74, GOLD: .45, MARBLE: .36, WHITE: .5, BLACK: .5, RED: .5, OCHRE: .5, BLUE: .5, SLABS: .55, PAVING: .95,
             TILES: .85, TIMBER: .8, JOINTS[STONE]: .9}


def rows(mesh, lod):
    windows = [around(x, .8, 7.2, 8.4, rise=.4) for x in (3.6, 8.9, 14.2, 19.5)]
    for z, xs, tops in ((-ROW, NORTH_ROW, NORTH_TOPS), (ROW, SOUTH_ROW, SOUTH_TOPS)):
        for x, top in zip(xs, tops):
            column(mesh, x, z, 0, COLUMN, SHAFT, lod, WARM, MEASURED, cap=STONE, stands=top + .05, base=.40, capital=.72, style='corinthian', known=INFERRED)
        arcade(mesh, 0, PIER_W, xs, z, THICK, COLUMN, COLUMN + 1.0, NAVE_TOP, SHAFT, lod, PLASTER, None, HYPOTHETICAL, windows)
        # Sanctuary: the wall goes on, with one great arch in front of the recess on each side.
        solid(mesh, south(z + THICK / 2), PIER_W, APSE[0] + .4, 0, NAVE_TOP, THICK, PLASTER,
              [hole(SIDE_APSE[0] - SIDE_APSE[1], SIDE_APSE[0] + SIDE_APSE[1], 0, SIDE_SPRING + SIDE_APSE[1], SIDE_APSE[1])], .8, HYPOTHETICAL, lod=lod)


def wider(h):
    """Hole of the plaster, a finger wider than the one in the wall behind it."""
    return {**h, 'a': h['a'] - .012, 'b': h['b'] + .012, 'y1': h['y1'] + .012}


def halls(mesh, lod):
    doors = [around(0, 1.6, 0, 2.7), around(-5.0, 1.0, 0, 2.2), around(5.0, .8, 0, 2.2)]
    front = [*doors, around(0, 1.3, 6.4, 8.2, rise=.65, evidence=HYPOTHETICAL)]
    inner = ROW + THICK / 2
    solid(mesh, west(-WEST_WALL), -inner, inner, 0, NAVE_TOP, WEST_WALL, STONE, [d for d in front if abs(d['a']) < 2], .5, HYPOTHETICAL, lod=lod, courses=.52, ends=True)
    gable_end(mesh, -WEST_WALL, -1, 0, inner, NAVE_TOP, RIDGE - .05, WEST_WALL, STONE, HYPOTHETICAL, PLASTER)
    solid(mesh, west(.015), -inner, inner, 0, NAVE_TOP, .015, PLASTER, [wider(d) for d in front if abs(d['a']) < 2], None, INFERRED, lod=lod, cap=False)
    for z0, z1, d in ((-HALL - WALL, -inner, doors[1]), (inner, HALL + WALL, doors[2])):
        slope = lambda z: AISLE_HIGH - (abs(z) - inner) * (AISLE_HIGH - AISLE_LOW) / (HALL + WALL - inner) - .1
        solid(mesh, west(-WEST_WALL), z0, z1, 0, slope, WEST_WALL, STONE, [d], .5, HYPOTHETICAL, lod=lod, courses=.52, ends=True)
        solid(mesh, west(.015), z0, z1, 0, slope, .015, PLASTER, [wider(d)], None, INFERRED, lod=lod, cap=False)
    for face, stands in ((south(HALL + WALL), 1.6), (north(-HALL - WALL), .9)):
        solid(mesh, face, 0, PIER_W, 0, AISLE_LOW, WALL, PLASTER, (), stands, HYPOTHETICAL, lod=lod, cap=False)
        side = 1 if face.n[2] > 0 else -1
        rise = (AISLE_HIGH - AISLE_LOW) / (HALL + WALL + .1 - inner)
        shed_roof(mesh, -WEST_WALL - .2, PIER_E - .4, (AISLE_HIGH + .15 * rise, side * (inner - .15)), (AISLE_LOW, side * (HALL + WALL + .1)), lod)
        for x in np.linspace(1.0, 22.0, 9):
            box(mesh, x - .08, x + .08, 4.95, 5.12, side * inner, side * HALL, TIMBER, HYPOTHETICAL)


def bare_stone(mesh):
    """Walls that stand are bare stone today. Their lost plaster becomes a thin skin of its own, worked out, 12 mm in front of the stone."""
    start = 0
    for v, n, c, f in list(zip(mesh.v, mesh.n, mesh.c, mesh.f)):
        first, start = start, start + len(v)
        if len(c) and (c[:, 3] == MEASURED).all() and (c[:, :3] == PLASTER).all():
            mesh.add(v.copy(), n, f - first, PLASTER, INFERRED)
            v -= n * .012
            c[:, :3] = STONE


def sanctuary(mesh, lod):
    x0, x1, z1 = PIER_E - .7, APSE[0] + .9, HALL + 1.25
    inner = ROW + THICK / 2
    for side in (1, -1):
        floor(mesh, PIER_W - 1.5, x1, *sorted((side * inner, side * z1)), -.012, WHITE, HYPOTHETICAL)      # under the doors and corners
        face = south(z1) if side > 0 else north(-z1)
        solid(mesh, face, x0, x1, 0, BLOCK, .75, STONE, (), 2.6 if side > 0 else 1.0, HYPOTHETICAL, lod=lod, courses=.52, inside=False, cap=False)
        z = sorted((side * inner, side * z1))
        rise = lambda q: BLOCK + (z1 - abs(q)) * .26
        solid(mesh, east(x1), *z, 0, rise, .75, STONE, (), 2.6 if side > 0 else 1.0, HYPOTHETICAL, lod=lod, courses=.52, inside=False, cap=False)
        solid(mesh, west(PIER_W), *z, 0, rise, 1.4, PLASTER, (), 1.0, HYPOTHETICAL, lod=lod, inside=False, cap=False)
        part = Mesh()
        apse(part, 0, 0, SIDE_APSE[1] + .015, .4, 0, 0, SIDE_SPRING, lod, PLASTER, PLASTER, 1.0, rest=HYPOTHETICAL, shell=False)
        turned(mesh, part, -90 * side, (SIDE_APSE[0], 0, side * (ROW + THICK / 2 - .02)))
        # Over the aisle roof the outer wall goes on to the wall between aisle and sanctuary, so that the roof covers that wall as well.
        solid(mesh, face, PIER_W, x0, AISLE_LOW - .6, BLOCK, .75, STONE, (), None, HYPOTHETICAL, lod=lod, courses=.52, inside=False, cap=False)
        shed_roof(mesh, PIER_W - .2, x1 + .2, (rise(inner), side * inner), (BLOCK, side * (z1 + .25)), lod)
    x, z, r = APSE
    windows = [(a, .10, 3.3, 4.2) for a in (-.45, 0, .45)] if not lod else []
    low, high, turn = APSE_TOPS
    for stands, south_end in ((low, False), (high, True)):      # the same apse twice, of each only its part
        part = Mesh()
        apse(part, x + .4, z, r, .85, 0, SANCTUARY, APSE_SPRING, lod, STONE, PLASTER, stands, rest=HYPOTHETICAL, windows=windows)
        mine = lambda q: (math.atan2(q[2] - z, q[0] - x - .4) > turn) == south_end
        base = 0
        for v, n, c, f in zip(part.v, part.n, part.c, part.f):
            f = [t for t in np.asarray(f) - base if mine(v[t].mean(0))]
            base += len(v)
            if f:
                mesh.v.append(v), mesh.n.append(n), mesh.c.append(c), mesh.f.append(np.array(f) + mesh.count)
                mesh.count += len(v)
    solid(mesh, west(x + .4), -inner, inner, 0, NAVE_TOP, .5, PLASTER, [hole(z - r, z + r, 0, APSE_SPRING + r, r)], 1.0, HYPOTHETICAL, lod=lod, cap=False)
    gable_end(mesh, x + .9, 1, 0, inner, NAVE_TOP, RIDGE - .05, .5, STONE, HYPOTHETICAL)
    # Gold and glass cubes were found loose in the apse; that they covered the half dome is a guess.
    turn, rise = np.linspace(math.pi / 2, -math.pi / 2, (33, 13)[lod]), np.linspace(.02, math.pi / 2, (9, 5)[lod])
    way = [[(math.cos(t) * math.cos(a), math.sin(t), math.cos(t) * math.sin(a)) for t in rise] for a in turn]
    grid(mesh, [[(x + .4 + (r - .02) * i, APSE_SPRING + (r - .02) * j, z + (r - .02) * k) for i, j, k in q] for q in way], [[(-i, -j, -k) for i, j, k in q] for q in way], GOLD, HYPOTHETICAL)
    for w in (-3.59, 3.23):                     # the two columns in the corners of the apse
        column(mesh, CORNER, w, SANCTUARY, 4.3, .24, 1, WARM, MEASURED, cap=STONE, stands=1.9, base=.32, capital=.6, style='corinthian', known=INFERRED)
    # Only broken ends stand today, left and right; width and height of the steps are read from photographs.
    # Five steps for the clergy, 1.27 m high altogether.
    n = (24, 12)[lod]
    for k in range(5):
        r0, y0, y1 = r - TREAD * (5 - k), SANCTUARY + 1.27 * k / 5, SANCTUARY + 1.27 * (k + 1) / 5
        p = [(x + .4 + r0 * math.cos(a), z + r0 * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, n + 1)]
        r1 = r0 + (TREAD if k < 4 else TREAD + .06)       # the last one runs into the wall
        q = [(x + .4 + r1 * math.cos(a), z + r1 * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, n + 1)]
        p, q = [(x - .7, p[0][1]), *p, (x - .7, p[-1][1])], [(x - .7, q[0][1]), *q, (x - .7, q[-1][1])]
        for i in range(len(p) - 1):
            (ax, az), (bx, bz), (cx, cz), (dx, dz) = p[i], p[i + 1], q[i + 1], q[i]
            mesh.quad((ax, y0, az), (ax, y1, az), (bx, y1, bz), (bx, y0, bz), STONE, INFERRED)
            mesh.quad((ax, y1, az), (dx, y1, dz), (cx, y1, cz), (bx, y1, bz), STONE, INFERRED)
        for (ax, az), (bx, bz), s in ((p[0], q[0], 1), (p[-1], q[-1], -1)):
            k4 = [(ax, SANCTUARY, az), (ax, y1, az), (bx, y1, bz), (bx, SANCTUARY, bz)]
            mesh.quad(*(k4 if s < 0 else k4[::-1]), STONE, INFERRED)
    # Low marble screen on two steps, and a plain altar table.
    edge = ROW - THICK / 2
    for i, lift in enumerate((SANCTUARY / 2, SANCTUARY)):
        box(mesh, SCREEN - .30 + .30 * i, PIER_E, 0, lift, -edge, edge, SLABS, INFERRED)
    for side in (1, -1):
        for a, b in ((.55, 1.75), (1.93, 3.0)):
            box(mesh, SCREEN + .12, SCREEN + .20, SANCTUARY, SANCTUARY + .92, side * a, side * b, MARBLE, INFERRED)
        for a in (.46, 1.84, 3.04):
            box(mesh, SCREEN + .07, SCREEN + .25, SANCTUARY, SANCTUARY + 1.05, side * a - .09, side * a + .09, MARBLE, INFERRED)
    for dx in (-.42, .42):
        for dz in (-.7, .7):
            mesh.lathe(27.6 + dx, z + dz, [(SANCTUARY, .07), (SANCTUARY + .9, .07)], MARBLE, HYPOTHETICAL, (12, 6)[lod])
    box(mesh, 27.05, 28.15, SANCTUARY + .9, SANCTUARY + 1.0, z - .85, z + .85, MARBLE, HYPOTHETICAL)


def side_rooms(mesh, lod):
    """Baptistery and chapel on the south, older baptistery hall on the north. Only their outlines are shown."""
    a = HALL + WALL
    for out, end, face, zs in ((NORTH_OUT, HALL_E, north, (NORTH_OUT, -a)), (SOUTH_OUT, CHAPEL_E, south, (a, SOUTH_OUT))):
        side = 1 if out > 0 else -1
        solid(mesh, face(out), -WEST_WALL, end, 0, ROOMS, .8, STONE, [around(x, .6, 2.1, 3.0, evidence=HYPOTHETICAL) for x in (4, 11, 18)], .8, HYPOTHETICAL, lod=lod, courses=.52, cap=False)
        top = lambda z: ROOMS + (abs(out) - abs(z)) * (AISLE_LOW - .35 - ROOMS) / (abs(out) - a) - .1
        solid(mesh, west(-WEST_WALL), *zs, 0, top, .8, STONE, (), .6, HYPOTHETICAL, lod=lod, courses=.52, cap=False)
        solid(mesh, east(end), *zs, 0, top, .8, STONE, (), .8, HYPOTHETICAL, lod=lod, courses=.52, cap=False)
        shed_roof(mesh, -WEST_WALL - .2, end + .2, (AISLE_LOW - .32, side * a), (ROOMS, side * (abs(out) + .3)), lod)
        floor(mesh, 0, end - .8, *sorted((side * a, side * (abs(out) - .8))), .0, WHITE, HYPOTHETICAL)
    # Baptistery of 597: font, two round inscriptions and the net of squares are drawn in the plan.
    x, z, r = FONT
    solid(mesh, west(14.4), a, SOUTH_OUT - .8, 0, lambda q: top(q) - .02, .6, PLASTER, [around(9.9, 1.1, 0, 2.0)], .5, HYPOTHETICAL, lod=lod, cap=False)
    mesh.lathe(x, z, [(0, r), (.62, r)], STONE, INFERRED, (32, 16)[lod])
    ring(mesh, x, z, r - .18, r, .62, STONE, INFERRED, (32, 16)[lod])
    t = np.linspace(0, 2 * math.pi, (33, 17)[lod])
    for p, q in zip(t, t[1:]):
        k = [(x + (r - .18) * math.cos(i), y, z + (r - .18) * math.sin(i)) for i, y in ((p, .12), (q, .12), (q, .62), (p, .62))]
        mesh.quad(*k, STONE, INFERRED)
    disc(mesh, x, z, r - .18, .12, SLABS, INFERRED, 16)
    for u, w in ((23.4, 9.55), (23.3, 11.7)):
        disc(mesh, u, w, .34, .004, BLACK, INFERRED, 20)
        disc(mesh, u, w, .29, .008, WHITE, INFERRED, 20)
        for k in range(0 if lod else 5):
            q = .04 * (5 - abs(k - 2))
            strip(mesh, [(u + .2 - .1 * k, w - q), (u + .2 - .1 * k, w + q)], .02, .012, RED, INFERRED)
    for i in range(8):
        for j in range(8):
            u, w = 16.5 + .43 * i, 8.97 + .47 * j
            disc(mesh, u, w, .19, .004, BLACK, INFERRED, 4, math.pi / 4)
            disc(mesh, u, w, .13, .008, (RED, BLUE)[(i + j) % 2], INFERRED, 4, math.pi / 4)


def porch(mesh, lod):
    for x, z in PORCH:
        column(mesh, x, z, -.1, 3.7, .26, lod, WARM, MEASURED, cap=STONE, stands=.35, base=.38, capital=.55, rest=HYPOTHETICAL)
    box(mesh, -5.05, -4.55, 3.7, 4.05, -7.6, 7.8, TIMBER, HYPOTHETICAL)
    part = Mesh()
    shed_roof(part, -7.9, 8.1, (4.95, 0), (4.0, 4.5), lod)
    turned(mesh, part, -90, (-WEST_WALL, 0, .1))
    floor(mesh, -5.4, -WEST_WALL, -7.9, 8.1, -.06, SLABS, MEASURED)


def foot(mesh):
    """The outer walls reach down to the ground outside, 0.14 m below the floors."""
    out, a = HALL + WALL, -WEST_WALL
    for face, u0, u1 in ((west(a), NORTH_OUT, SOUTH_OUT), (north(NORTH_OUT), a, HALL_E), (south(SOUTH_OUT), a, CHAPEL_E),
                         (east(HALL_E), NORTH_OUT, -out), (east(CHAPEL_E), out, SOUTH_OUT)):
        face.quad(mesh, ((u0, -.14, 0), (u1, -.14, 0), (u1, 0, 0), (u0, 0, 0)), STONE, INFERRED)


def strip(mesh, line, w, y, color, evidence):
    """Narrow band of stones along a line of (x, z) points."""
    p = np.asarray(line, float)
    for a, b in zip(p, p[1:]):
        d = (b - a) / np.hypot(*(b - a)) * w / 2
        n = np.array([-d[1], d[0]])
        shape(mesh, [a + n, b + n, b - n, a - n], y, color, evidence)


def along(mesh, a, b, y, unit, draw):
    """Repeats a motif from a to b. draw(at, i): at(u, v) with u 0..1 along the line and v in metres across it."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = max(1, round(np.hypot(*(b - a)) / unit))
    d = (b - a) / n
    side = np.array([-d[1], d[0]]) / np.hypot(*d)
    for i in range(n):
        draw(lambda u, v, i=i: a + d * (i + u) + side * v, i)


def key(mesh, a, b, wide, y, evidence, lod):
    """Double Greek key band: two running angular lines, red and dark, that cross each other. Simplified from the plan."""
    h = wide * .30
    if not lod:
        along(mesh, a, b, y, .44, lambda at, i: strip(mesh, [at(0, -h), at(0, h), at(.5, h), at(.5, -h), at(1, -h)], .045, y + .004, BLACK, evidence))
        along(mesh, a, b, y, .44, lambda at, i: strip(mesh, [at(.25, -h * .55), at(.25, h * .55), at(.75, h * .55), at(.75, -h * .55), at(1.25 if i >= 0 else 1, -h * .55)], .04, y + .006, RED, evidence))
    else:
        along(mesh, a, b, y, 3.0, lambda at, i: strip(mesh, [at(0, 0), at(1, 0)], h, y + .004, RED, evidence))
    for s in (-1, 1):
        along(mesh, a, b, y, 3.0, lambda at, i, s=s: strip(mesh, [at(0, s * wide * .46), at(1, s * wide * .46)], .03, y + .004, BLACK, evidence))


def vine(mesh, a, b, y, evidence, lod):
    """Wavy stem with a leaf in every bend."""
    def draw(at, i):
        t = np.linspace(0, 1, (9, 4)[lod])
        strip(mesh, [at(u, .13 * math.sin(2 * math.pi * u)) for u in t], .025, y + .004, BLACK, evidence)
        for u, v, c in ((.25, -.04, RED), (.75, .04, BLUE)):
            s = -1 if v < 0 else 1
            shape(mesh, [at(u, v + s * .10), at(u + .12, v), at(u, v - s * .09), at(u - .12, v)], y + .004, c, evidence)
    along(mesh, a, b, y, .72, draw)


def cells(mesh, x0, x1, z0, z1, nx, nz, y, kind, evidence, lod):
    """The fields of the aisles, with as many figures as the plan shows."""
    w, d = (x1 - x0) / nx, (z1 - z0) / nz
    r = min(w, d) / 2
    for i in range(nx):
        for j in range(nz):
            c = x0 + w * (i + .5)
            e = z0 + d * (j + .5)
            hue = (RED, BLUE)[(i + j // 2) % 2]
            at = lambda u, v: (c + u * r, e + v * r)
            if kind == 'keys':                              # framed squares in turn with rings
                if (i + j) % 2:
                    disc(mesh, c, e, r * 1.3, y + .004, BLACK, evidence, 4, math.pi / 4)
                    disc(mesh, c, e, r * 1.12, y + .007, WHITE, evidence, 4, math.pi / 4)
                    if lod:
                        disc(mesh, c, e, r * .5, y + .010, hue, evidence, 4, math.pi / 4)
                        continue
                    for half, lift, tone in ((.86, .010, hue), (.62, .012, WHITE), (.42, .014, BLACK)):
                        disc(mesh, c, e, r * half, y + lift, tone, evidence, 4, math.pi / 4)
                else:
                    disc(mesh, c, e, r * .95, y + .004, BLACK, evidence, (16, 8)[lod])
                    disc(mesh, c, e, r * .80, y + .007, WHITE, evidence, (16, 8)[lod])
                    disc(mesh, c, e, r * .48, y + .010, hue, evidence, (10, 6)[lod])
            elif kind == 'net':                             # crossing lines, a bud in every lozenge
                strip(mesh, [at(-w / 2 / r, 0), at(0, d / 2 / r), at(w / 2 / r, 0), at(0, -d / 2 / r), at(-w / 2 / r, 0)], .028, y + .004, BLACK, evidence)
                disc(mesh, c, e, r * .16, y + .004, hue, evidence, 4)
            elif kind == 'lobes':                           # flowers of four round lobes over crossing lines
                for q in range(4):
                    k = (math.cos(math.pi / 4 + q * math.pi / 2) * .48, math.sin(math.pi / 4 + q * math.pi / 2) * .48)
                    ring(mesh, *at(*k), r * .38, r * .46, y + .004, BLACK, evidence, (12, 6)[lod])
                strip(mesh, [at(-1, -1), at(1, 1)], .025, y + .004, BLACK, evidence)
                strip(mesh, [at(-1, 1), at(1, -1)], .025, y + .0045, BLACK, evidence)
                disc(mesh, c, e, r * .16, y + .008, hue, evidence, 6)
            else:                                           # small crosses
                for t in (math.pi / 4, 3 * math.pi / 4):
                    strip(mesh, [at(-math.cos(t) * .7, -math.sin(t) * .7), at(math.cos(t) * .7, math.sin(t) * .7)], r * .3, y + .004 + .0005 * (t > 1), hue, evidence)


def between(mesh, x0, x1, z, kind, lod):
    """Framed panel between two columns, in yellow, red and dark stones."""
    q, e = .39, INFERRED
    for k, c in ((0, RED), (.04, OCHRE), (.10, BLACK), (.13, WHITE)):
        floor(mesh, x0 + k, x1 - k, z - q + k, z + q - k, .008 + .02 * k, c, e)
    a, b, m, h = x0 + .15, x1 - .15, (x0 + x1) / 2, q - .15
    if kind == 'diamond':
        for s, c in ((1, BLACK), (.88, OCHRE), (.62, RED), (.48, WHITE)):
            shape(mesh, [(m - (b - a) / 2 * s, z), (m, z + h * s), (m + (b - a) / 2 * s, z), (m, z - h * s)], .0165 - .004 * s, c, e)
        disc(mesh, m, z, .07, .0155, BLACK, e, 10)
    elif kind == 'rings':
        cells(mesh, a, b, z - h, z + h, 4, 2, .010, 'keys', e, 1)
    elif kind == 'net':
        cells(mesh, a, b, z - h, z + h, 5, 3, .010, 'net', e, lod)
    elif kind == 'grid':
        for i in range(7):
            u = a + (b - a) * i / 6
            strip(mesh, [(u, z - h), (u, z + h)], .03, .013, (BLACK, RED)[i % 2], e)
        for i in range(4):
            w = z - h + 2 * h * i / 3
            strip(mesh, [(a, w), (b, w)], .03, .0135, (RED, BLACK)[i % 2], e)
    else:                                                   # petals round small squares
        cells(mesh, a, b, z - h, z + h, 5, 2, .010, 'crosses', e, lod)


def aisles(mesh, lod):
    """Mosaics of the two aisles after the excavators' plan (fig. 14): vine, Greek key, then fields of different patterns.
    The plan is black and white; the colours follow visitors' photographs."""
    e, g = INFERRED, HYPOTHETICAL
    south_, north_ = (3.98, 5.42, 5.74, 6.26), (3.96, 5.57, 5.87, 6.37)
    for s, (a, b, k, v) in ((1, south_), (-1, north_)):
        floor(mesh, 0, 23.0, *sorted((s * 2.95, s * HALL)), .004, WHITE, e)
        z = sorted((s * a, s * b))
        end = 21.86 if s > 0 else 19.4
        key(mesh, (.88, s * k), (end, s * k), .46, .006, e, lod)
        key(mesh, (.88, s * a), (.88, s * (k - .2)), .46, .006, e if s < 0 else g, lod)
        vine(mesh, (.3, s * v), (22.6 if s > 0 else 19.4, s * v), .006, e, lod)
        vine(mesh, (.32, s * a), (.32, s * (v - .25)), .006, e, lod)
        if s > 0:
            key(mesh, (21.86, a), (21.86, k - .2), .46, .006, e, lod)
            vine(mesh, (22.5, a), (22.5, v - .25), .006, e, lod)
            cells(mesh, 7.7, 15.2, *z, 21, 4, .006, 'keys', e, lod)
            cells(mesh, 15.2, 21.5, *z, 12, 3, .006, 'net', e, lod)
            cells(mesh, 6.3, 7.0, *z, 3, 6, .006, 'crosses', e, lod)
            cells(mesh, 1.2, 6.3, *z, 21, 6, .006, 'crosses', g, 1) if not lod else None     # lost
            for x, c in ((7.05, BLACK), (7.65, BLACK)):                     # Greek inscription of seven lines, shown as lines only
                strip(mesh, [(x, a), (x, b)], .03, .010, c, e)
            for i in range(0 if lod else 7):
                strip(mesh, [(7.14 + .07 * i, a + .08), (7.14 + .07 * i, b - .08)], .022, .010, BLUE, e)
        else:
            cells(mesh, 9.0, 15.2, *z, 15, 4, .006, 'keys', e, lod)
            cells(mesh, 15.3, 19.2, *z, 5, 2, .006, 'lobes', e, lod)
            cells(mesh, 1.2, 2.5, *z, 3, 3, .006, 'crosses', e, lod)
            cells(mesh, 2.5, 9.0, *z, 15, 3, .006, 'crosses', g, 1) if not lod else None     # lost
        strip(mesh, [(1.12, s * (b + .06)), (end - .2, s * (b + .06))], .03, .010, BLACK, e)
        strip(mesh, [(15.2, s * a), (15.2, s * b)], .03, .0105, BLACK, e)
    for xs, z, kinds in ((SOUTH_ROW, ROW, (None, 'diamond', 'grid', 'petals', 'rings', 'diamond', 'diamond')), (NORTH_ROW, -ROW, (None, None, 'net', 'petals', 'rings', 'diamond', 'rings'))):
        for p, q, kind in zip(xs, xs[1:], kinds):
            if kind:
                between(mesh, p + .62, q - .62, z, kind, lod)


def floors(mesh, lod):
    floor(mesh, -WEST_WALL, PIER_E, -HALL, HALL, 0, SLABS, HYPOTHETICAL)
    # Nave: mosaic, almost all of it lost. The Greek key was found at both ends of the altar side.
    floor(mesh, 0, 22.3, -2.95, 2.95, .004, WHITE, HYPOTHETICAL)
    key(mesh, (21.75, -2.9), (21.75, 2.9), .53, .006, INFERRED, lod)
    for z in (-2.6, 2.6):
        key(mesh, (.5, z), (21.4, z), .53, .006, HYPOTHETICAL, lod)
    key(mesh, (.5, -2.3), (.5, 2.3), .53, .006, HYPOTHETICAL, lod)
    floor(mesh, PIER_E - .1, APSE[0] + .5, -ROW, ROW, SANCTUARY, WHITE, INFERRED)
    floor(mesh, APSE[0] + .5, APSE[0] + 2.15, -2.0, 1.6, SANCTUARY, WHITE, INFERRED)
    y = SANCTUARY + .004
    for x0, x1, z0, z1 in ((25.15, 25.9, 1.25, 2.2), (25.95, 26.7, 1.25, 2.2), (25.85, 26.7, -2.46, -1.6)):      # panels with rings
        floor(mesh, x0, x1, z0, z1, y, BLACK, INFERRED)
        floor(mesh, x0 + .05, x1 - .05, z0 + .05, z1 - .05, y + .004, WHITE, INFERRED)
        for r, c in ((.33, BLACK), (.28, OCHRE), (.18, WHITE), (.1, RED)):
            disc(mesh, (x0 + x1) / 2, (z0 + z1) / 2, r, y + .012 - .012 * r, c, INFERRED, (20, 10)[lod])
    for x0, x1, z0, z1 in ((24.85, 25.1, 1.5, 2.6), (24.85, 25.75, -2.95, -1.6)):                                   # inscriptions
        floor(mesh, x0, x1, z0, z1, y, BLACK, INFERRED)
        floor(mesh, x0 + .03, x1 - .03, z0 + .03, z1 - .03, y + .004, WHITE, INFERRED)
        n = round((x1 - x0) / .12)
        for i in range(0 if lod else n):
            u = x0 + (x1 - x0) * (i + .5) / n
            strip(mesh, [(u, z0 + .1), (u, z1 - .1)], .03, y + .008, RED, INFERRED)
    for side in (1, -1):
        floor(mesh, SIDE_APSE[0] - 3.2, SIDE_APSE[0] + 3.2, *sorted((side * ROW, side * HALL)), .05, SLABS, HYPOTHETICAL)
    aisles(mesh, lod)


def pulpit(mesh, lod):
    """Raised place for the reader. Its six-sided base with corner posts was found; the upper part and the steps are a guess."""
    x, z, r = PULPIT
    corner = [(x + r * math.cos(t), z + r * math.sin(t)) for t in np.arange(6) * math.pi / 3 + math.pi / 6]
    for y0, y1, k, e in ((0, .16, 1.0, INFERRED), (1.12, 1.24, 1.0, HYPOTHETICAL)):
        ring_ = [(x + (a - x) * k, z + (b - z) * k) for a, b in corner]
        for (a, b), (c, d) in zip(ring_, ring_[1:] + ring_[:1]):
            mesh.quad((c, y0, d), (a, y0, b), (a, y1, b), (c, y1, d), MARBLE, e)
        shape(mesh, ring_, y1, MARBLE, e)
        mesh.add([(a, y0, b) for a, b in ring_], [(0, -1, 0)] * 6, [(0, i, i + 1) for i in range(1, 5)], MARBLE, e)
    for i, (a, b) in enumerate(corner):
        a, b = x + (a - x) * .84, z + (b - z) * .84
        mesh.lathe(a, b, [(.16, .075), (.24, .06), (1.02, .055), (1.12, .08)], MARBLE, HYPOTHETICAL, (12, 6)[lod])
        mesh.lathe(a, b, [(1.24, .055), (2.12, .055), (2.12, 0)], MARBLE, HYPOTHETICAL, (12, 6)[lod])
        c, d = corner[(i + 1) % 6]
        c, d = x + (c - x) * .84, z + (d - z) * .84
        if (a + c) / 2 - x < r * .6:            # open towards the altar
            for p, q in (((a, b), (c, d)), ((c, d), (a, b))):
                out = np.array([p[1] - q[1], 0, q[0] - p[0]])
                out = out / np.linalg.norm(out) * .03
                k = [np.array([p[0], 1.24, p[1]]), np.array([q[0], 1.24, q[1]]), np.array([q[0], 2.08, q[1]]), np.array([p[0], 2.08, p[1]])]
                mesh.quad(*[tuple(v + out) for v in k], MARBLE, HYPOTHETICAL)
            strip_top = [(a, b), (c, d)]
            strip(mesh, strip_top, .06, 2.08, MARBLE, HYPOTHETICAL)
    for k in range(4):                          # steps from the raised floor
        box(mesh, x + .42 + .28 * k, x + .70 + .28 * k, 0, 1.12 - .18 * (k + 1), z - .3, z + .3, MARBLE, HYPOTHETICAL)


def build(lod):
    mesh = Mesh()
    rows(mesh, lod)
    halls(mesh, lod)
    sanctuary(mesh, lod)
    side_rooms(mesh, lod)
    porch(mesh, lod)
    foot(mesh)
    floors(mesh, lod)
    pulpit(mesh, lod)
    gable_roof(mesh, -WEST_WALL - .3, APSE[0] + 1.2, 0, ROW + THICK / 2, NAVE_TOP, RIDGE, lod, beams=(11, 6)[lod])
    skirt(mesh, -WEST_WALL, CHAPEL_E, NORTH_OUT, SOUTH_OUT, STONE)
    ground(mesh, (-5.4, 27, NORTH_OUT, SOUTH_OUT), (-24, 48, -32, 32), -.12, PAVING)
    bare_stone(mesh)
    place(mesh, (2.3, 0, 0), 90)
    return finish(mesh, lod, ROUGHNESS, limit=(4, 5), light=205)


def check(v, n, c, f):
    real = v[c[:, 3] == MEASURED]
    for x, z in ((-ROW, 0), (ROW, 0), (-ROW, -18.6), (ROW, -18.5)):
        shaft = real[(np.hypot(real[:, 0] - x, real[:, 2] - z) < .32) & (real[:, 1] > .6)]
        assert abs((shaft[:, 0].max() + shaft[:, 0].min()) / 2 - x) < .01 and abs((shaft[:, 2].max() + shaft[:, 2].min()) / 2 - z) < .01
    assert abs(v[c[:, 3] >= HYPOTHETICAL][:, 1].max() - RIDGE) < .2


if __name__ == '__main__':
    save(OUT, build, check, 'Memorial of Moses, Mount Nebo', Path(__file__).name)
