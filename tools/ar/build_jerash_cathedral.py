"""Build assets/ar/jerash-cathedral/model.glb: the cathedral of Gerasa, first half of the 5th century, before its later chapels.

Plan: published excavation plan. Columns, west wall and doors: measured in openly licensed photographs once their cameras were known.
All heights above the capitals are guesses.
Numbers and sources: docs/ar/research/jerash-cathedral.md
Usage: python tools/ar/build_jerash_cathedral.py
"""
import math
from pathlib import Path

import numpy as np

from basilica import footing, nave_roof, slope
from church import (HYPOTHETICAL, INFERRED, JOINTS, MEASURED, TILES, TIMBER, Mesh, apse, arcade, around, box, east, finish, floor, gable_end, grille, ground, hole, north,
                    place, revetment, save, shape, shed_roof, solid, south, west)
from solids import round_capital, slab

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'jerash-cathedral'

# +X runs along the nave towards the apse, +Z is south; 0 is the outside of the west wall on the middle line of the nave.
ROW, XS = 5.5, [3.93 + 2.8 * i for i in range(12)]
NECK, TOP = 4.6, 5.35                                   # shaft with base, top of the capital
# South columns 2 to 5, counted from the west, still stand; the fifth is shorter. (shaft, capital top)
STANDING = {1: (4.52, 5.27), 2: (4.61, 5.26), 3: (4.63, 5.40), 4: (2.83, 2.83)}
R0, R1 = .345, .295
WEST_T, WALL = 1.06, 1.08
N_OUT, S_OUT = 11.25, 11.25
MOUTH, CHORD_T, OUT_E, BACK = 36.3, 1.4, 41.9, 1.5      # wall with the apse, its thickness, outside and thickness of the east wall
APSE_R = 3.4
IMPOST, THICK = 5.55, .7
CROWN = IMPOST + 1.05
LOW, HIGH, NAVE, RIDGE, SPRING = 5.8, 7.9, 10.2, 12.4, 5.2         # not known
INNER = ROW + THICK / 2

STONE, DRUM, PLASTER = (198, 170, 136), (210, 178, 132), (232, 222, 204)
PINK, PAVE, MARBLE, GROUND = (206, 172, 150), (206, 192, 168), (226, 224, 220), (190, 166, 116)
JOINTS[STONE] = (148, 122, 94)
CAPITAL = (209, 178, 132)       # the capitals are darker today than the shafts
SLAB, SLAB2, SLAB_EDGE = (218, 212, 202), (208, 192, 180), (206, 198, 186)
FLAG, FLAG2, GAP = (205, 191, 167), (198, 184, 160), (150, 118, 100)
WOOD, IRON = (108, 76, 50), (70, 62, 56)
FACING = 2.2                    # the paving stops short of the walls "perhaps to allow for a border below the revetment"; everything else about it is a guess
ROUGHNESS = {STONE: .9, DRUM: .85, CAPITAL: .88, PLASTER: .75, PINK: .6, PAVE: .65, MARBLE: .35, GROUND: .96, TILES: .85, TIMBER: .8, JOINTS[STONE]: .93,
             SLAB: .45, SLAB2: .45, SLAB_EDGE: .5, FLAG: .65, FLAG2: .65, WOOD: .75, IRON: .6}

# Doors: places and widths from the plan (inner side of the north-west door from the photo: 0.35 m further out), heights not known. The rough south door at 3.8 to 5 m came later, with the chapel, and is left out. (from, to)
WEST_WAYS = ((-8.5, -7.1, 2.5), (-1.2, 1.59, 3.6), (7.4, 8.75, 2.5))
NORTH_WAYS, SOUTH_WAYS = ((12.75, 13.86), (24.3, 25.6), (32.7, 33.4)), ((12.8, 14.1), (24.3, 25.9))
# "Originally four doors" on the north side: the fourth led into the chamber at the end of the aisle; only that is told, not where exactly.
ROOM_DOOR = (38.6, 39.6)
ROOMS = ((-8.9, -7.8), (7.9, 8.75))
FRONT = ((-20, 0), (-8.01, 0), (-8, 1.88), (1.55, 1.88), (1.56, 1.36), (2.3, 1.36), (2.31, 1.86), (8, 1.86), (8.01, 0), (20, 0))     # what stands of the west wall
# Its ends beyond the side doors are hidden by drums and a bush in the photograph; two columns seen behind it show that it is low beside the north door. (from, to, height)
ENDS = ((-11.25, -9.7, 1.86), (-9.7, -8.5, .85), (8.75, 11.25, 1.86))
LOWER = .9                                              # other walls: "lower courses" according to the excavators


def capital(mesh, x, z, neck, top, r, lod, evidence, reach, color):
    """Corinthian capital whose corners reach only as far as those of the real ones (reach: share of the full width at the top)."""
    own = Mesh()
    round_capital(own, 0, 0, neck, top, r, lod, color, evidence)
    for v, n, c, f in zip(own.v, own.n, own.c, own.f):
        t = np.clip((v[:, 1] - neck) / (top - neck), 0, 1)
        s = 1 - (1 - reach) * t * t * (3 - 2 * t)
        mesh.add(np.c_[x + v[:, 0] * s, v[:, 1], z + v[:, 2] * s], n, f - f.min(), c[:, :3], evidence)


def column(mesh, x, z, lod, real=None):
    """real: heights of the shaft and of the capital top that are there today."""
    sides, (neck, top) = (24 if real else 16, 12)[lod], real if real and real[0] > 4 else (NECK, TOP)
    e = MEASURED if real else INFERRED
    slab(mesh, (x, z), R0 * 1.36, R0 * 1.36, 0, .13, 0, DRUM, e)
    base = [(.13, 1.32), (.17, 1.36), (.21, 1.32), (.24, 1.2), (.27, 1.17), (.30, 1.22), (.33, 1.22), (.36, 1.08), (.40, 1.0)]
    if not real and not lod:                            # one ring less where nothing stands
        base[5:7] = [(.315, 1.23)]
    mesh.lathe(x, z, [(y, R0 * s) for y, s in (base if not lod else base[::2])], DRUM, e, sides)
    size = lambda y: R0 + (R1 - R0) * ((y - .4) / (neck - .47)) ** 1.5
    cut = real[0] if real and real[0] < neck else None
    for a, b, level in ((.4, cut, MEASURED), (cut, neck - .07, INFERRED)) if cut else ((.4, neck - .07, e),):
        mesh.lathe(x, z, [(y, size(y)) for y in np.linspace(a, b, (5 if real else 3, 2)[lod])], DRUM, level, sides)
    if cut:
        e = INFERRED
    mesh.lathe(x, z, [(neck - .07, R1), (neck - .06, R1 * 1.07), (neck - .01, R1 * 1.07), (neck, R1)], DRUM, e, sides)
    color = CAPITAL if e == MEASURED else DRUM           # dark only where the weathered one still stands
    if lod:
        mesh.lathe(x, z, [(neck, R1), (neck + .5 * (top - neck), R1 * 1.12), (neck + .86 * (top - neck), R1 * 1.4)], color, e, sides)
        slab(mesh, (x, z), R1 * 1.41, R1 * 1.41, neck + .86 * (top - neck), top, 0, color, e)
    else:
        capital(mesh, x, z, neck, top, R1 * .98, 0, e, .9, color)
    slab(mesh, (x, z), R1 * 1.25, R1 * 1.25, top, IMPOST, 0, STONE, HYPOTHETICAL)


def rows(mesh, lod):
    e = HYPOTHETICAL
    lights = [around(XS[0] + 2.8 * (i + .5), .9, 8.4, 9.7, rise=.45) for i in range(0, 12, 2)]
    for s in (-1, 1):
        z = s * ROW
        for i, x in enumerate(XS):
            column(mesh, x, z, lod, STANDING.get(i) if s > 0 else None)
        arcade(mesh, WEST_T, MOUTH - .5, XS, z, THICK, IMPOST, CROWN, CROWN + .3, R1, lod, PLASTER, None, e)
        solid(mesh, south(z + THICK / 2), 0, OUT_E, CROWN + .3, NAVE, THICK, PLASTER, lights, None, e, lod=lod, cap=False)
        for h in lights:
            grille(mesh, south(z + THICK / 2), h, THICK, IRON, e, gap=.24, lod=lod)
        box(mesh, MOUTH - .5, MOUTH + .02, 0, LOWER, z - THICK / 2, z + THICK / 2, STONE, INFERRED)     # half pier, only at the east end
        box(mesh, MOUTH - .5, MOUTH + .02, LOWER, CROWN + .3, z - THICK / 2, z + THICK / 2, PLASTER, e)
        box(mesh, MOUTH, OUT_E - .3, LOWER, CROWN + .3, z - THICK / 2, z + THICK / 2, PLASTER, e)
        floor(mesh, WEST_T, 33.9, z - .42, z + .42, .006, STONE, INFERRED)


def between(a, b, ways):
    """The pieces of a wall from a to b that lie between its doors."""
    at = [a, *(v for w in sorted(ways) for v in w[:2]), b]
    return list(zip(at[::2], at[1::2]))


def facing(mesh, face, u0, u1, holes, lod):
    revetment(mesh, face, u0, u1, 0, FACING, (SLAB, SLAB2, SLAB_EDGE), HYPOTHETICAL, holes, off=.05, lod=lod)
    for h in holes:                                     # edging of the doors
        for p, q in ((h['a'] - .07, h['a'] + .004), (h['b'] - .004, h['b'] + .07)):
            if p >= u0 and q <= u1:
                face.box(mesh, p, q, 0, max(FACING, h['y1']), -.035, .10, SLAB_EDGE, HYPOTHETICAL, True)


def front(mesh, lod):
    e = HYPOTHETICAL
    ways = [hole(a, b, 0, h) for a, b, h in WEST_WAYS]
    light = around(0, 1.5, 7.6, 9.4, rise=.75)
    for face, thick, color, stands, courses in ((west(0), WEST_T, STONE, FRONT, .47), (west(WEST_T), .02, PLASTER, None, 0)):
        for a, b, top in ((-N_OUT, -INNER, lambda z: slope(z, INNER, N_OUT, HIGH, LOW)), (-INNER, INNER, NAVE), (INNER, S_OUT, lambda z: slope(z, INNER, S_OUT, HIGH, LOW))):
            here = [w for w in ways if a < (w['a'] + w['b']) / 2 < b] + ([light] if a == -INNER else [])
            solid(mesh, face, a, b, 0, top, thick, color, here, stands, e, lod=lod, cap=callable(top), courses=courses)
    grille(mesh, west(0), light, WEST_T, IRON, e, gap=.24, lod=lod)
    for a, b in ((-N_OUT + WALL, -INNER), (-INNER, INNER), (INNER, S_OUT - WALL)):
        facing(mesh, east(WEST_T), a, b, [w for w in ways if a < (w['a'] + w['b']) / 2 < b], lod)
    for a, b, h in WEST_WAYS:
        box(mesh, -.03, WEST_T + .03, -.1, .02, a, b, STONE, MEASURED if a < 0 < b else INFERRED)
    for a, b, h in ENDS:
        solid(mesh, west(-.003), a, b, 0, h, WEST_T, STONE, (), None, INFERRED, lod=lod)
    for a, b in between(-N_OUT, S_OUT, WEST_WAYS)[1:-1]:       # top of the ruin, inside the wall when the guesses are shown
        for p, q in ((a, 2.3), (2.3, b)) if a < 2.3 < b else ((a, b),):
            floor(mesh, .01, WEST_T - .01, p, q, float(np.interp((p + q) / 2, *zip(*FRONT))), STONE, MEASURED)
    mesh.quad((WEST_T - .01, 1.36, 2.3), (.01, 1.36, 2.3), (.01, 1.86, 2.3), (WEST_T - .01, 1.86, 2.3), STONE, MEASURED)
    gable_end(mesh, 0, -1, 0, INNER, NAVE, RIDGE - .05, WEST_T, STONE, e)


def benches(mesh, s, wall, ways, lod):
    """A row of square sockets near the edge of the aisle paving, "where the legs of benches may have stood"."""
    e = HYPOTHETICAL
    for a, b in between(WEST_T + .3, MOUTH - .4, ways):
        a, b = a + .25, b - .25
        z0, z1 = sorted((s * (wall - .10), s * (wall - .52)))
        box(mesh, a, b, .40, .46, z0, z1, WOOD, e)
        n = max(1, round((b - a) / 1.4))
        for x in np.linspace(a + .06, b - .06, n + 1):
            for z in (z0 + .05, z1 - .05) if not lod else ((z0 + z1) / 2,):
                box(mesh, x - .05, x + .05, 0, .40, z - .05, z + .05, WOOD, e)


def sides(mesh, lod):
    e = HYPOTHETICAL
    lights = [around(x, .8, 3.9, 5.0, rise=.4) for x in (8, 16.5, 22, 30)]
    for s, out, ways in ((-1, N_OUT, NORTH_WAYS), (1, S_OUT, SOUTH_WAYS)):
        face, inside = (south(out), south(out - WALL)) if s > 0 else (north(-out), north(WALL - out))
        gaps = [hole(a, b, 0, 2.3, leaf=(WOOD, IRON), evidence=e) for a, b in ways]
        room = [hole(*ROOM_DOOR, 0, 2.2, leaf=(WOOD, IRON), evidence=e)] if s < 0 else []
        solid(mesh, face, 0, OUT_E, 0, LOW, WALL, STONE, [*gaps, *room, *lights], None, e, lod=lod, cap=False, courses=.8)
        for h in lights:
            grille(mesh, face, h, WALL, IRON, e, gap=.24, lod=lod)
        for h in [*gaps, *room]:                        # sills, so that the floor reaches the leaves
            box(mesh, h['a'], h['b'], -.1, .02, *sorted((s * (out + .02), s * (out - WALL - .02))), STONE, INFERRED)
        for a, b in between(0, OUT_E, [*ways, ROOM_DOOR] if s < 0 else ways):
            solid(mesh, face, a, b, 0, LOWER, WALL, STONE, (), None, INFERRED, lod=lod)
        bare = [hole(a, b, 0, 2.3) for a, b in ways]
        solid(mesh, inside, WEST_T, MOUTH, 0, LOW, .02, PLASTER, [*bare, *lights], None, e, lod=lod, cap=False)
        room_face = north(out - WALL) if s > 0 else south(WALL - out)
        facing(mesh, room_face, WEST_T, MOUTH, bare, lod)
        benches(mesh, s, out - WALL, ways, lod)
        shed_roof(mesh, -.2, OUT_E + .2, (HIGH, s * INNER), (LOW, s * (out + .1)), lod)
        for x in () if lod else np.linspace(1.4, 35, 9):
            box(mesh, x - .08, x + .08, LOW - .22, LOW - .05, *sorted((s * INNER, s * (out - WALL))), TIMBER, e)
    nave_roof(mesh, lod, 0, OUT_E, INNER, ROW, NAVE, RIDGE)


def sanctuary(mesh, lod):
    """Round apse hidden inside a straight east wall, with a small room on each side."""
    e = HYPOTHETICAL
    solid(mesh, west(MOUTH), -INNER, INNER, .16, NAVE, CHORD_T / 2, PLASTER, [hole(-APSE_R, APSE_R, .16, SPRING + APSE_R, APSE_R)], None, e, lod=lod, cap=False)
    solid(mesh, east(OUT_E), -INNER, INNER, 0, NAVE, BACK, STONE, (), None, e, lod=lod, cap=False, courses=.8)
    gable_end(mesh, OUT_E, 1, 0, INNER, NAVE, RIDGE - .05, BACK, STONE, e)
    apse(mesh, MOUTH + .6, 0, APSE_R, .3, 0, .32, SPRING, lod, PLASTER, PLASTER, None, rest=e, shell=False)
    n = (20, 10)[lod]                                   # floor of the apse, one more step up
    a = np.linspace(-math.pi / 2, math.pi / 2, n + 1)
    x0 = MOUTH + .6
    for p, q in zip(a, a[1:]):
        f = lambda t, y: (x0 + APSE_R * math.cos(t), y, APSE_R * math.sin(t))
        mesh.triangle((x0, .32, 0), f(q, .32), f(p, .32), PAVE, INFERRED)
    box(mesh, MOUTH, x0, 0, .32, -APSE_R, APSE_R, PAVE, INFERRED)
    for r0, r1, y0, y1 in ((APSE_R - .84, APSE_R - .42, .32, .72), (APSE_R - .42, APSE_R - .01, .32, 1.12)):     # seats: "hardly any trace"
        for p, q in zip(a, a[1:]):
            f = lambda t, r, y: (x0 + r * math.cos(t), y, r * math.sin(t))
            mesh.quad(f(p, r0, y0), f(q, r0, y0), f(q, r0, y1), f(p, r0, y1), MARBLE, e)
            mesh.quad(f(p, r0, y1), f(q, r0, y1), f(q, r1, y1), f(p, r1, y1), MARBLE, e)
        for z in (-1, 1):
            q = [(x0, y0, z * r0), (x0, y0, z * r1), (x0, y1, z * r1), (x0, y1, z * r0)]
            mesh.quad(*(q if z > 0 else q[::-1]), MARBLE, e)
    for s, out in ((-1, N_OUT), (1, S_OUT)):
        a, b = sorted((s * INNER, s * out))
        top = lambda z, out=out: slope(z, INNER, out, HIGH, LOW)
        way = [hole(p, q, 0, 2.2) for p, q in ROOMS if p * s > 0]
        solid(mesh, west(MOUTH), a, b, 0, top, CHORD_T, PLASTER, way, None, e, lod=lod, cap=False)
        solid(mesh, east(OUT_E), a, b, 0, top, BACK, STONE, (), None, e, lod=lod, courses=.8)
    solid(mesh, east(OUT_E + .003), -N_OUT, S_OUT, 0, LOWER, BACK, STONE, (), None, INFERRED, lod=lod)


def panels(mesh, runs, y, lod):
    """Screen of posts and framed slabs, the usual kind of the time. Only its foundations were found."""
    e = HYPOTHETICAL
    for (ax, az), (bx, bz) in runs:
        long, across = max(abs(bx - ax), abs(bz - az)), ax == bx
        n = max(1, round(long / 1.05))
        at = lambda t: (ax + (bx - ax) * t / n, az + (bz - az) * t / n)
        put = lambda t0, t1, g, y0, y1, d: box(mesh, *((at(0)[0] - d, at(0)[0] + d) if across else (at(t0)[0] + g, at(t1)[0] - g)), y + y0, y + y1,
                                               *((at(t0)[1] + g, at(t1)[1] - g) if across else (at(0)[1] - d, at(0)[1] + d)), MARBLE, e)
        for i in range(n + 1):
            px, pz = at(i)
            box(mesh, px - .08, px + .08, y, y + 1.08, pz - .08, pz + .08, MARBLE, e)
            if not lod:
                mesh.lathe(px, pz, [(y + 1.08, .05), (y + 1.12, .045), (y + 1.17, .07), (y + 1.22, .055), (y + 1.25, .0)], MARBLE, e, 10)
        for i in range(n):
            put(i, i + 1, .07, 0, .96, .03)
            if not lod:                                 # raised frame
                w = long / n
                for y0, y1 in ((0, .09), (.87, .98)):
                    put(i, i + 1, .07, y0, y1, .05)
                for g0, g1 in ((.08, .16), (w - .16, w - .08)):
                    put(i + g0 / w, i + g1 / w, 0, .09, .87, .045)


def ambo(mesh, lod, x, z, y):
    """Pulpit "just south of the central entrance to the chancel, approached directly from it". The nave paving was left where it stood; its form is a guess."""
    r, e = .72, HYPOTHETICAL
    eight = lambda r: [(x + r * math.cos(t), z + r * math.sin(t)) for t in np.arange(8) * math.pi / 4 + math.pi / 8]

    def block(r, y0, y1, level):
        p = eight(r)
        for a, b in zip(p, p[1:] + p[:1]):
            mesh.quad((b[0], y0, b[1]), (a[0], y0, a[1]), (a[0], y1, a[1]), (b[0], y1, b[1]), MARBLE, level)
        shape(mesh, p, y1, MARBLE, level)
        mesh.add(np.array([(a, y0, b) for a, b in p]), np.tile((0, -1.0, 0), (8, 1)), [(0, i, i + 1) for i in range(1, 7)], MARBLE, level)
    block(r + .12, 0, .20, INFERRED)
    for a, b in eight(r - .10)[::2 if lod else 1]:
        mesh.lathe(a, b, [(.20, .09), (.26, .09), (.29, .065), (1.12, .06), (1.18, .09), (1.24, .10)], MARBLE, e, (10, 6)[lod])
    block(r, 1.24, 1.42, e)
    p = eight(r)
    for i, (a, b) in enumerate(zip(p, p[1:] + p[:1])):
        if i != 7:                                      # open towards the steps in the east
            n = np.array([(a[0] + b[0]) / 2 - x, (a[1] + b[1]) / 2 - z])
            n /= np.linalg.norm(n)
            slab(mesh, ((a[0] + b[0]) / 2 - n[0] * .04, (a[1] + b[1]) / 2 - n[1] * .04), math.dist(a, b) / 2, .04, 1.42, 2.25, -math.atan2(n[0], n[1]), MARBLE, e)
    n, x1 = 5, x + r + .27 * 5                          # from the raised floor of the chancel
    for k in range(n):
        y1 = y + (1.42 - y) * (k + 1) / n
        box(mesh, x + r * .9, x1 - .27 * k, y + (1.42 - y) * k / n if k else 0, y1, z - .32, z + .32, MARBLE, e)


def chancel(mesh, lod):
    """From the fourth column before the apse on, one step up. The screen stood on foundations that were found."""
    x0, half, y = 26.1, ROW - .45, .16
    box(mesh, x0, MOUTH, 0, y, -half, half, PAVE, INFERRED)
    x, h = x0 + .1, half - .1
    panels(mesh, (((x, -h), (x, -.9)), ((x, .9), (x, 1.62)), ((x, 2.38), (x, h)), ((x, -h), (XS[-1], -h)), ((x, h), (XS[-1], h))), y, lod)
    ambo(mesh, lod, 24.75, 2.0, y)
    x = 34.6
    box(mesh, x - .35, x + .35, y, y + .95, -.55, .55, MARBLE, HYPOTHETICAL)


def floors(mesh, lod):
    """The aisles kept their heavy pink slabs. The floor of the nave is lost."""
    floor(mesh, WEST_T - .05, 26.1, -ROW + .4, ROW - .4, 0, PAVE, INFERRED)
    if not lod:                                         # "has disappeared almost entirely": its slabs are an example
        x0, x1, z0, z1 = WEST_T + .04, 26.06, -ROW + .44, ROW - .44
        floor(mesh, x0, x1, z0, z1, .004, GAP, HYPOTHETICAL)
        nz, rng = 16, np.random.default_rng(38)
        for j in range(nz):
            a, c = x0, z0 + (z1 - z0) * j / nz
            while a < x1 - .02:
                b = a + rng.uniform(.7, 1.15)
                b = x1 if x1 - b < .4 else b
                floor(mesh, a + .006, b - .006, c + .006, c + (z1 - z0) / nz - .006, .009, (FLAG, FLAG2)[rng.integers(2)], HYPOTHETICAL)
                a = b
    floor(mesh, MOUTH - .02, OUT_E - BACK + .1, -N_OUT + WALL, S_OUT - WALL, -.004, PAVE, INFERRED)
    for s, out in ((-1, N_OUT), (1, S_OUT)):
        a, b = sorted((s * (ROW - .4), s * (out - WALL)))
        floor(mesh, WEST_T - .05, MOUTH, a, b, 0, PINK, INFERRED)
        if not lod:                                     # joints between the slabs: example
            for k, x in enumerate(np.arange(1.9, 35.8, 1.1)):
                floor(mesh, x - .01, x + .01, a + .05, b - .05, .003, GAP, INFERRED)


def build(lod):
    mesh = Mesh()
    rows(mesh, lod)
    front(mesh, lod)
    sides(mesh, lod)
    sanctuary(mesh, lod)
    chancel(mesh, lod)
    floors(mesh, lod)
    footing(mesh, ((south(S_OUT), 0, OUT_E), (north(-N_OUT), 0, OUT_E), (west(0), -N_OUT, S_OUT), (east(OUT_E), -N_OUT, S_OUT)), STONE)
    ground(mesh, (0, OUT_E, -N_OUT, S_OUT), (-14, 54, -24, 24), -.06, GROUND)
    place(mesh, (WEST_T, 0, 0), -90)
    return finish(mesh, lod, ROUGHNESS, limit=(3, 5), light=200)


ROUGHNESS[GAP] = .8


def check(v, n, c, f):
    assert abs(v[c[:, 3] >= HYPOTHETICAL][:, 1].max() - RIDGE) < .2
    church = v[c[:, 3] >= INFERRED]
    assert abs(church[:, 0].max() - church[:, 0].min() - 22.5) < .1 and abs(church[:, 2].max() - church[:, 2].min() - 42) < .3   # published: 22.40 by 42.2 m


if __name__ == '__main__':
    save(OUT, build, check, 'Cathedral of Gerasa', Path(__file__).name)
