"""Build assets/ar/jerash-church-of-st-theodore/model.glb: the church of the martyr Theodore in Gerasa, AD 494-496.

Plan: published excavation plan, scaled with the published distance of 4.38 m between the columns.
Columns, doors and what stands of the walls: measured in an openly licensed photograph once its camera was known.
Everything above the capitals is a guess, except that arch stones were found.
Numbers and sources: docs/ar/research/jerash-church-of-st-theodore.md
Usage: python tools/ar/build_jerash_church_of_st_theodore.py
"""
import math
from pathlib import Path

import numpy as np

from basilica import footing, nave_roof, screen, slope
from build_mafraq_umm_al_jimal_barracks import Face
from church import (CONTEXT, HYPOTHETICAL, INFERRED, JOINTS, MEASURED, PLATFORM, TILES, TIMBER, Mesh, arcade, around, box, east, finish, floor, gable_end, grid, hole,
                    north, place, revetment, round_steps, save, shape, shed_roof, solid, south, west)
from solids import round_capital, slab

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'jerash-church-of-st-theodore'

# +X runs along the nave towards the apse, +Z is south; 0 is the outside of the west wall on the middle line of the nave.
ROW, FIRST, STEP = 5.08, 4.67, 4.38
XS = [FIRST + STEP * i for i in range(7)]
# Height of the shafts with their bases and of the tops of the capitals, from west to east, as they stand.
NORTH = ((6.71, 7.62), (6.50, 7.54), (6.74, 7.80), (6.90, 7.81), (6.91, 7.81), (6.52, 7.46), (6.60, 7.60))
SOUTH = ((6.67, 7.67), (6.62, 7.60), (6.75, 7.66), (6.81, 7.74), (6.81, 7.72), (6.68, 7.71), (6.68, 7.68))
R0, R1 = .455, .43
WEST_T, MOUTH, OUT_E = .75, 33.8, 35.97                 # west wall; west end of the piers before the apse; outside of the east wall
N_OUT, S_OUT, WALL = 10.57, 10.85, .97
APSE_R, CENTRE, CORNER, FLAT = 4.65, 36.65, (40.2, 5.87), (42.16, 2.4)      # inside radius and its centre; corners of the outside
COURT = -5.0                                            # the Fountain Court behind the apse lies more than 5 m lower
IMPOST, THICK = 7.9, .8
CROWN = IMPOST + 1.74                                   # half-round arches
LOW, HIGH, NAVE, RIDGE, SPRING = 7.8, 10.1, 12.4, 14.6, 6.6      # not known
INNER = ROW + THICK / 2

STONE, DRUM, PLASTER = (200, 170, 134), (206, 180, 146), (232, 222, 204)
PAVE, PINK, WHITE, MARBLE = (204, 190, 168), (190, 146, 126), (222, 214, 200), (226, 224, 220)
GROUND = (168, 158, 124)
CAPITAL = (205, 180, 146)       # the capitals are darker today than the shafts
DRUM_JOINT, SLAB, SLAB_EDGE = (151, 125, 97), (218, 212, 202), (206, 198, 186)
GREY, GOLD = (176, 172, 166), (196, 160, 92)
FACING = 2.4                    # "revetted": the passage beside the church "like" the basilica (Kraeling); height and slabs are not known
JOINTS[STONE] = (150, 124, 96)
ROUGHNESS = {STONE: .9, DRUM: .85, CAPITAL: .88, PLASTER: .75, PAVE: .6, PINK: .6, WHITE: .6, MARBLE: .35, DRUM_JOINT: .95, SLAB: .45, SLAB_EDGE: .5, GREY: .6, GOLD: .5, GROUND: .96, TILES: .85, TIMBER: .8, JOINTS[STONE]: .93}

DOORS = ((-7.43, 1.65, 2.8), (.28, 2.7, 3.74), (7.55, 1.27, 3.1))      # west: middle, width, height
FRONT = ((-10.6, 3.1), (-8.9, 3.15), (-8.85, 3.61), (-5.45, 3.63), (-5.4, 3.45), (-2.3, 3.48), (-2.2, 4.27), (2.7, 4.29), (2.75, 3.9), (9.9, 3.92), (9.95, 3.0), (10.9, 3.0))
NORTH_TOP = ((0, 3.05), (2.5, 2.85), (2.6, 2.15), (5.35, 2.15), (6.5, 1.35), (14, 1.3), (24, 1.2), (36, 1.0))
SOUTH_TOP = ((0, 3.0), (8.6, 2.5), (10.2, 2.1), (15.1, 2.15), (15.2, 1.75), (20.3, 1.4), (24, 1.8), (26.3, 1.55), (36, 1.4))
# Doors in the side walls: the plan gives place and width, nothing gives the height.
NORTH_WAYS, SOUTH_WAYS = ((5.4, 6.5), (13.25, 14.4), (24.1, 25.8)), ((1.35, 2.5), (6.7, 7.8), (13.15, 15.0), (23.5, 25.4))
EAST_WAYS = ((-8.3, -7.0), (7.0, 8.3))
SIDE_DOOR = 2.6


def capital(mesh, x, z, neck, top, r, lod, evidence, reach, broken=None):
    """Corinthian capital whose corners reach only as far as those of the real ones (reach: share of the full width at the top).
    broken: height up to which it still stands."""
    own = Mesh()
    round_capital(own, 0, 0, neck, top, r, lod, CAPITAL, evidence)
    for v, n, c, f in zip(own.v, own.n, own.c, own.f):
        t = np.clip((v[:, 1] - neck) / (top - neck), 0, 1)
        s = 1 - (1 - reach) * t * t * (3 - 2 * t)
        level = evidence if broken is None else MEASURED if v[:, 1].max() <= broken else INFERRED
        mesh.add(np.c_[x + v[:, 0] * s, v[:, 1], z + v[:, 2] * s], n, f - f.min(), c[:, :3], level)


def column(mesh, x, z, neck, top, lod):
    slab(mesh, (x, z), R0 * 1.36, R0 * 1.36, 0, .16, 0, DRUM, MEASURED)
    sides = (28, 12)[lod]
    base = [(.16, 1.32), (.21, 1.36), (.26, 1.32), (.29, 1.2), (.33, 1.17), (.36, 1.22), (.40, 1.22), (.43, 1.08), (.47, 1.0)]
    mesh.lathe(x, z, [(y, R0 * s) for y, s in (base if not lod else base[::2])], DRUM, MEASURED, sides)
    n = (6, 2)[lod]
    mesh.lathe(x, z, [(y, R0 + (R1 - R0) * ((y - .47) / (neck - .55)) ** 1.5) for y in np.linspace(.47, neck - .08, n)], DRUM, MEASURED, sides)
    mesh.lathe(x, z, [(neck - .08, R1), (neck - .07, R1 * 1.07), (neck - .01, R1 * 1.07), (neck, R1)], DRUM, MEASURED, sides)
    if not lod:                                         # "composed each of three or four drums"
        for k in (1, 2, 3):
            y = .47 + (neck - .55) * k / 4 + .11 * (-1) ** k
            r = R0 + (R1 - R0) * ((y - .47) / (neck - .55)) ** 1.5 + .003
            mesh.lathe(x, z, [(y - .006, r), (y + .006, r)], DRUM_JOINT, MEASURED, sides)
    if lod:                                             # plain bell from far away
        mesh.lathe(x, z, [(neck, R1), (neck + .5 * (top - neck), R1 * 1.12), (neck + .86 * (top - neck), R1 * 1.2)], CAPITAL, MEASURED, sides)
        slab(mesh, (x, z), R1 * 1.1, R1 * 1.1, neck + .86 * (top - neck), top, 0, CAPITAL, MEASURED)
    else:
        capital(mesh, x, z, neck, top, R1 * .94, 0, MEASURED, .74)
    slab(mesh, (x, z), R1 * 1.28, R1 * 1.28, top, IMPOST, 0, STONE, HYPOTHETICAL)       # evens out the different heights


def rows(mesh, lod):
    lights = [around(FIRST + STEP * (i - .5), 1.0, 10.6, 11.9, rise=.5) for i in range(8)]
    for s, heights in ((-1, NORTH), (1, SOUTH)):
        for x, (neck, top) in zip(XS, heights):
            column(mesh, x, s * ROW, neck, top, lod)
        z = s * ROW
        arcade(mesh, 1.9, MOUTH, XS, z, THICK, IMPOST, CROWN, CROWN + .35, R1, lod, PLASTER, None, INFERRED)
        solid(mesh, south(z + THICK / 2), 0, OUT_E, CROWN + .35, NAVE, THICK, PLASTER, lights, None, HYPOTHETICAL, lod=lod, cap=False)
        # One arch stone still carried mosaic: a plain gold band stands for pictures nobody knows.
        points = [1.9 - R1 * 1.05, *XS, MOUTH + R1 * 1.05]
        for p, q in zip(points, points[1:]):
            c, r = (p + q) / 2, (q - p) / 2 - R1 * 1.05
            t = np.linspace(0, math.pi, (17, 9)[lod])
            for face in (south(z + THICK / 2), north(z - THICK / 2)):
                for i, j in zip(t, t[1:]):
                    at = lambda k, g: (c + (r + g) * math.cos(k), IMPOST + (CROWN - IMPOST) * (r + g) / r * math.sin(k), .012)
                    face.quad(mesh, (at(j, .05), at(i, .05), at(i, .30), at(j, .30)), GOLD, HYPOTHETICAL)
        a, b = z - THICK / 2, z + THICK / 2
        # Half piers at both ends. Only the south-east one still stands, with a carved block on it.
        for x0, x1, up in ((WEST_T - .05, 1.9, .6), (MOUTH, 35.09, 1.7)):
            box(mesh, x0, x1, 0, up, a, b, STONE, MEASURED)
            box(mesh, x0, x1, up, CROWN + .35, a, b, PLASTER, HYPOTHETICAL)


def frame(mesh, z, w, h, lod):
    """Moulded frame round a west door, reused from an older building. The left post is broken today."""
    for k, (r0, r1, out) in enumerate(((0, .22, .03), (.22, .46, .06), (.46, .62, .11))):
        a, b = z - w / 2, z + w / 2
        box(mesh, -out, .02, 0, h + r1, b + r0, b + r1, STONE, MEASURED)
        box(mesh, -out, .02, 0, h + r1, a - r1, a - r0, STONE, INFERRED)
        box(mesh, -out, .02, h + r0, h + r1, a - r0, b + r0, STONE, MEASURED)


def jambs(mesh, face, h):
    """Moulded frame round a side or east door: nine of the twelve doors had one, "all except those which opened into inner adjoining rooms"."""
    a, b, y = h['a'], h['b'], h['y1']
    for r0, r1, out in ((0, .14, .03), (.14, .30, .06), (.30, .40, .10)):
        for p, q in ((a - r1, a - r0), (b + r0, b + r1)):
            face.box(mesh, p, q, 0, y + r1, 0, out, STONE, INFERRED)
        face.box(mesh, a - r0, b + r0, y + r0, y + r1, 0, out, STONE, INFERRED)


def facing(mesh, face, u0, u1, holes, lod):
    revetment(mesh, face, u0, u1, 0, FACING, (SLAB, SLAB, SLAB_EDGE), INFERRED, holes, off=.05, lod=lod)
    for h in holes:                                         # edging round the doors, which also closes the slit behind the slabs
        for p, q in ((h['a'] - .07, h['a'] + .004), (h['b'] - .004, h['b'] + .07)):
            if p >= u0 and q <= u1:
                face.box(mesh, p, q, 0, max(FACING, h['y1']), -.035, .10, SLAB_EDGE, INFERRED, True)


def front(mesh, lod):
    e = HYPOTHETICAL
    ways = [around(z, w, 0, h, evidence=MEASURED) for z, w, h in DOORS]
    light = around(0, 1.6, 9.6, 11.6, rise=.8, evidence=e)
    for face, thick, color, stands, rest, courses in ((west(0), WEST_T, STONE, FRONT, e, .52), (west(WEST_T), .02, PLASTER, None, e, 0)):
        for a, b, top in ((-N_OUT, -INNER, lambda z: slope(z, INNER, N_OUT, HIGH, LOW)), (-INNER, INNER, NAVE), (INNER, S_OUT, lambda z: slope(z, INNER, S_OUT, HIGH, LOW))):
            here = [w for w in ways if a < (w['a'] + w['b']) / 2 < b] + ([light] if a == -INNER else [])
            solid(mesh, face, a, b, 0, top, thick, color, here, stands, rest, lod=lod, cap=False, courses=courses)
    for a, b in ((-N_OUT + WALL, -INNER), (-INNER, INNER), (INNER, S_OUT - WALL)):
        facing(mesh, east(WEST_T), a, b, [w for w in ways if a < (w['a'] + w['b']) / 2 < b], lod)
    for z, w, h in DOORS:
        frame(mesh, z, w, h, lod)
        box(mesh, -.05, WEST_T, -.12, .02, z - w / 2, z + w / 2, STONE, MEASURED)
    gable_end(mesh, 0, -1, 0, INNER, NAVE, RIDGE - .05, WEST_T, STONE, e)


def sides(mesh, lod):
    e = HYPOTHETICAL
    lights = [around(FIRST + STEP * (i - .5), .8, 5.2, 6.4, rise=.4) for i in range(1, 8)]
    for s, out, stands, ways in ((-1, N_OUT, NORTH_TOP, NORTH_WAYS), (1, S_OUT, SOUTH_TOP, SOUTH_WAYS)):
        face, inside = (south(out), south(out - WALL)) if s > 0 else (north(-out), north(WALL - out))
        # Openings are as wide as on the plan; the evidence of their sides follows the height of the wall.
        gaps = [hole(a, b, 0, SIDE_DOOR) for a, b in ways]
        solid(mesh, face, 0, OUT_E, 0, LOW, WALL, STONE, [*gaps, *lights], stands, e, lod=lod, cap=False, courses=.8)
        solid(mesh, inside, WEST_T, 35.04, 0, LOW, .02, PLASTER, [*gaps, *lights], None, e, lod=lod, cap=False)
        facing(mesh, north(out - WALL) if s > 0 else south(WALL - out), WEST_T, 35.04, gaps, lod)
        for g in gaps:
            if g['a'] > 13:
                jambs(mesh, face, g)
            box(mesh, g['a'], g['b'], -.12, .02, *sorted((s * (out + .02), s * (out - WALL - .02))), STONE, INFERRED)
        shed_roof(mesh, -.2, OUT_E + .2, (HIGH, s * INNER), (LOW, s * (out + .1)), lod)
        for x in () if lod else np.linspace(1.4, 34.5, 9):
            box(mesh, x - .08, x + .08, LOW - .22, LOW - .05, *sorted((s * INNER, s * (out - WALL))), TIMBER, e)
        a, b = sorted((s * INNER, s * out))
        way = [hole(p, q, 0, SIDE_DOOR) for p, q in EAST_WAYS if p * s > 0]
        top = lambda z, out=out: slope(z, INNER, out, HIGH, LOW)
        solid(mesh, east(OUT_E), a, b, 0, top, .93, STONE, way, 1.0, e, lod=lod, cap=False, courses=.8)
        for g in way:
            jambs(mesh, west(35.0), g)
            box(mesh, 35.0, OUT_E + .02, -.12, .02, g['a'], g['b'], STONE, INFERRED)
        solid(mesh, west(35.02), a, b, 0, top, .02, PLASTER, way, None, e, lod=lod, cap=False)
        solid(mesh, east(OUT_E), a, b, COURT, 0, .93, STONE, (), None, MEASURED, lod=lod, cap=False, inside=False, courses=.8, ends=True)
    nave_roof(mesh, lod, 0, OUT_E, INNER, ROW, NAVE, RIDGE)


def apse(mesh, lod):
    e, stands, n = HYPOTHETICAL, 1.3, round_steps(APSE_R, lod)      # as many pieces as the arch in front
    # Arch wall across the nave, flush with the east wall.
    solid(mesh, west(35.04), -INNER, INNER, 0, NAVE, .93, PLASTER, [hole(-APSE_R, APSE_R, 0, SPRING + APSE_R, APSE_R)], None, e, lod=lod, cap=False)
    for s in (-1, 1):                           # smooth sides of the arch, over the edges of the wall
        z, p = s * (APSE_R - .002), [(35.0395, 0), (35.99, 0), (35.99, SPRING), (35.0395, SPRING)]
        mesh.quad(*[(x, y, z) for x, y in (p if s < 0 else p[::-1])], PLASTER, e)
    gable_end(mesh, OUT_E, 1, 0, INNER, NAVE, RIDGE - .05, .93, STONE, e)
    # Inside: straight for a short way, then half-round, with a half dome.
    a = np.linspace(-math.pi / 2, math.pi / 2, n + 1)
    line = [(OUT_E - .30, -APSE_R)] + [(CENTRE + APSE_R * math.cos(t), APSE_R * math.sin(t)) for t in a] + [(OUT_E - .30, APSE_R)]
    for (x0, z0), (x1, z1) in zip(line, line[1:]):
        for y0, y1, level in ((0, stands, INFERRED), (stands, SPRING, e)):      # the plaster is gone
            mesh.quad((x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0), PLASTER, level)
    # Bare stone behind the lost plaster, and the top of the broken wall out to its three flat outer sides.
    ray = lambda t: min(d for d in ((CORNER[1] - .003) / max(abs(math.sin(t)), 1e-9),
                                    (CORNER[0] - CENTRE + (CORNER[1] - .003) * (FLAT[0] - CORNER[0]) / (CORNER[1] - FLAT[1])) / max(math.cos(t) + abs(math.sin(t)) * (FLAT[0] - CORNER[0]) / (CORNER[1] - FLAT[1]), 1e-9),
                                    (FLAT[0] - .003 - CENTRE) / max(math.cos(t), 1e-9)))
    turns = sorted({*a, *(s * math.atan2(z, x - CENTRE) for x, z in (CORNER, FLAT) for s in (-1, 1))})
    wall = [((OUT_E - .30, -APSE_R - .02), (OUT_E - .30, .003 - CORNER[1]))] + [tuple((CENTRE + r * math.cos(t), r * math.sin(t)) for r in (APSE_R + .02, ray(t))) for t in turns] + [((OUT_E - .30, APSE_R + .02), (OUT_E - .30, CORNER[1] - .003))]
    for ((x0, z0), (p0, q0)), ((x1, z1), (p1, q1)) in zip(wall, wall[1:]):
        mesh.quad((x0, 0, z0), (x1, 0, z1), (x1, stands, z1), (x0, stands, z0), STONE, MEASURED)
        mesh.quad((x0, stands, z0), (x1, stands, z1), (p1, stands, q1), (p0, stands, q0), STONE, MEASURED)
    # Marble facing, and seats round the wall: both had disappeared; that they were there is stated.
    ring_ = lambda r: [(OUT_E, -r)] + [(CENTRE + r * math.cos(t), r * math.sin(t)) for t in a] + [(OUT_E, r)]
    def band(r0, y0, r1, y1, color, level):
        for (p, q), (g, h) in zip(zip(ring_(r0), ring_(r0)[1:]), zip(ring_(r1), ring_(r1)[1:])):
            mesh.quad((p[0], y0, p[1]), (q[0], y0, q[1]), (h[0], y1, h[1]), (g[0], y1, g[1]), color, level)
    r = APSE_R - .04
    band(r, 0, r, FACING, SLAB, INFERRED)
    band(r - .04, FACING - .12, r - .04, FACING, SLAB_EDGE, INFERRED)
    band(r - .04, FACING, r, FACING, SLAB_EDGE, INFERRED)
    for k in range(3):
        r0, y0 = r - .38 * (3 - k), .17 + .38 * k
        band(r0, y0, r0, y0 + .38, MARBLE, e)
        band(r0, y0 + .38, r0 + .38, y0 + .38, MARBLE, e)
        for z in (-1, 1):                                       # ends of the seats
            q = [(OUT_E, y0, z * r0), (OUT_E, y0, z * (r0 + .38)), (OUT_E, y0 + .38, z * (r0 + .38)), (OUT_E, y0 + .38, z * r0)]
            mesh.quad(*(q if z > 0 else q[::-1]), MARBLE, e)
    rise = np.linspace(0, math.pi / 2, n // 2 + 1)              # its edge has the same points as the arch in front, so nothing shines through
    points = [[(CENTRE + APSE_R * math.cos(t) * math.cos(q), SPRING + APSE_R * math.sin(t), APSE_R * math.cos(t) * math.sin(q)) for t in rise] for q in a[::-1]]
    normals = [[(-math.cos(t) * math.cos(q), -math.sin(t), -math.cos(t) * math.sin(q)) for t in rise] for q in a[::-1]]
    grid(mesh, points, normals, PLASTER, e)
    vault = [math.pi * i / n for i in range(n + 1)]     # barrel between the arch wall and the half dome
    for p, q in zip(vault, vault[1:]):
        f = lambda x, t: (x, SPRING + APSE_R * math.sin(t), APSE_R * math.cos(t))
        mesh.quad(f(CENTRE, p), f(OUT_E, p), f(OUT_E, q), f(CENTRE, q), PLASTER, e)
    # Outside: three flat sides on high foundations in the lower court.
    corners = [(OUT_E, -CORNER[1]), (CORNER[0], -CORNER[1]), (FLAT[0], -FLAT[1]), (FLAT[0], FLAT[1]), (CORNER[0], CORNER[1]), (OUT_E, CORNER[1])]
    eave, peak = 9.2, 12.18                                 # just above the half dome
    for (x0, z0), (x1, z1) in zip(corners, corners[1:]):
        length = math.hypot(x1 - x0, z1 - z0)
        along = np.array([x1 - x0, 0, z1 - z0]) / length
        face = Face((x1, 0, z1), tuple(-along), (along[2], 0, -along[0]))
        solid(mesh, face, 0, length, COURT, eave, .5, STONE, (), stands, e, lod=lod, cap=False, inside=False, courses=.52)
        out = lambda x, z: ((x - OUT_E) * 1.04 + OUT_E, eave - .05, z * 1.04)
        mesh.triangle(out(x1, z1), out(x0, z0), (OUT_E, peak, 0), TILES, e)
        mesh.quad(out(x0, z0), out(x1, z1), (x1, eave - .05, z1), (x0, eave - .05, z0), TIMBER, e)      # under the overhang


def chancel(mesh, lod):
    """One step up, over rather more than one bay and a half. Screen, altar and canopy stood on sockets that were found."""
    y, x0, half = .17, 27.0, 4.1
    box(mesh, x0, MOUTH, 0, y, -half, half, PAVE, INFERRED)
    box(mesh, MOUTH, OUT_E, 0, y, -APSE_R, APSE_R, PAVE, INFERRED)
    centre = (OUT_E, y, 0)
    a = np.linspace(-math.pi / 2, math.pi / 2, (24, 12)[lod] + 1)
    edge = [(OUT_E, y, -APSE_R)] + [(CENTRE + APSE_R * math.cos(t), y, APSE_R * math.sin(t)) for t in a] + [(OUT_E, y, APSE_R)]
    for p, q in zip(edge, edge[1:]):
        mesh.triangle(centre, q, p, PAVE, INFERRED)
    screen(mesh, (((x0 + .1, -half + .1), (x0 + .1, -.9)), ((x0 + .1, .9), (x0 + .1, half - .1)), ((x0 + .1, -half + .1), (MOUTH, -half + .1)), ((x0 + .1, half - .1), (MOUTH, half - .1))),
           y, 1.0, MARBLE, HYPOTHETICAL, lod)
    x, w = 35.35, .78
    for dx in (-w, w):
        for dz in (-w, w):
            mesh.lathe(x + dx, dz, [(y, .13), (y + .12, .13), (y + .14, .1), (y + 2.5, .09), (y + 2.55, .13), (y + 2.7, .16)], MARBLE, HYPOTHETICAL, (12, 6)[lod])
    box(mesh, x - w - .17, x + w + .17, y + 2.7, y + 2.95, -w - .17, w + .17, MARBLE, HYPOTHETICAL)
    p = [(x - w - .17, y + 2.95, -w - .17), (x + w + .17, y + 2.95, -w - .17), (x + w + .17, y + 2.95, w + .17), (x - w - .17, y + 2.95, w + .17)]
    for i in range(4):
        mesh.triangle(p[(i + 1) % 4], p[i], (x, y + 4.0, 0), MARBLE, HYPOTHETICAL)
    box(mesh, x - .35, x + .35, y, y + .95, -.5, .5, MARBLE, HYPOTHETICAL)


def ambo(mesh, lod):
    """Pulpit "just south of the central and only entrance to the chancel". Its form is that of others of the time."""
    x, z, r, e = 25.7, 2.0, .72, HYPOTHETICAL
    eight = lambda r: [(x + r * math.cos(t), z + r * math.sin(t)) for t in np.arange(8) * math.pi / 4 + math.pi / 8]
    def block(r, y0, y1, color, level):
        p = eight(r)
        for a, b in zip(p, p[1:] + p[:1]):
            mesh.quad((b[0], y0, b[1]), (a[0], y0, a[1]), (a[0], y1, a[1]), (b[0], y1, b[1]), color, level)
        shape(mesh, p, y1, color, level)
        mesh.add(np.array([(a, y0, b) for a, b in p]), np.tile((0, -1.0, 0), (8, 1)), [(0, i, i + 1) for i in range(1, 7)], color, level)
    block(r + .12, 0, .20, MARBLE, INFERRED)
    for a, b in eight(r - .10)[::2 if lod else 1]:
        mesh.lathe(a, b, [(.20, .09), (.26, .09), (.29, .065), (1.12, .06), (1.18, .09), (1.24, .10)], MARBLE, e, (10, 6)[lod])
    block(r, 1.24, 1.42, MARBLE, e)
    p = eight(r)
    for i, (a, b) in enumerate(zip(p, p[1:] + p[:1])):
        if i != 3:                                              # open towards the steps in the west
            n = np.array([(a[0] + b[0]) / 2 - x, 0, (a[1] + b[1]) / 2 - z])
            n /= np.linalg.norm(n)
            at = np.array([b[0] - a[0], 0, b[1] - a[1]])
            slab(mesh, ((a[0] + b[0]) / 2 - n[0] * .04, (a[1] + b[1]) / 2 - n[2] * .04), np.linalg.norm(at) / 2, .04, 1.42, 2.25, -math.atan2(n[0], n[2]), MARBLE, e)
    for k in range(6):
        box(mesh, x - r - .27 * (6 - k), x - r * .9, .236 * k, .236 * (k + 1), z - .32, z + .32, MARBLE, e)


def floors(mesh, lod):
    floor(mesh, WEST_T - .1, 35.04, -N_OUT + WALL, S_OUT - WALL, 0, PAVE, INFERRED)
    # Coloured slabs in patterns were found; this pattern, eight-sided slabs with small red squares, is only an example.
    x0, x1, z0, z1, size = 1.1, 24.8, -4.2, 4.2, .70
    floor(mesh, x0 - .25, x1 + .25, z0 - .25, z1 + .25, .004, GREY, HYPOTHETICAL)
    if lod:
        return
    nx, nz = round((x1 - x0) / size), round((z1 - z0) / size)
    w, d = (x1 - x0) / nx, (z1 - z0) / nz
    for i in range(nx):
        for j in range(nz):
            x, z, k, g = x0 + w * (i + .5), z0 + d * (j + .5), .5 - .29, .008
            shape(mesh, [(x + w * u - g * np.sign(u) * (abs(u) == .5), z + d * v - g * np.sign(v) * (abs(v) == .5)) for u, v in ((.5, k), (k, .5), (-k, .5), (-.5, k), (-.5, -k), (-k, -.5), (k, -.5), (.5, -k))], .010,
                  WHITE if (i + j) % 2 else SLAB_EDGE, HYPOTHETICAL)
            if i and j:
                c, e, h = x - w / 2, z - d / 2, .29 * w - .012
                shape(mesh, [(c + h, e), (c, e + h), (c - h, e), (c, e - h)], .010, PINK, HYPOTHETICAL)


def surroundings(mesh, lod):
    """Real columns of the west court, between visitor and church. The app never draws them on site, but they hide what is behind."""
    for z in (-11.0, -7.2, -3.8, 0, 3.4, 6.7, 10.2, 13.2):
        mesh.lathe(-4.54, z, [(-.1, .4), (4.5, .36)], DRUM, PLATFORM, (12, 8)[lod])
    # Low walls of the chapel north of the church, read from the photograph: (z, x, height) from piece to piece.
    for line in (((-10.95, 8.63, 1.35), (-11.75, 9.95, 1.3), (-14.45, 11.08, .9), (-16.86, 11.1, .88), (-20.3, 11.16, .8)), ((-16.2, 1.72, .8), (-16.4, .1, 1.6)),
                 ((-18.3, -.98, 1.75), (-14.35, -1.17, 1.45)), ((-12.2, -.95, .95), (-9.1, -1.2, 1.0))):
        for (za, xa, ha), (zb, xb, hb) in zip(line, line[1:]):
            length = math.hypot(xb - xa, zb - za)
            slab(mesh, ((xa + xb) / 2, (za + zb) / 2), length / 2 + .1, .25, -.6, (ha + hb) / 2, math.atan2(zb - za, xb - xa), STONE, PLATFORM)
    x0, x1, z0, z1 = -14, 56, -26, 26
    for c, d in ((-34, -N_OUT), (S_OUT, 22)):                  # the terrace beside the church hides the foundations behind it
        floor(mesh, 8, OUT_E - .01, c, d, -.09, GROUND, PLATFORM)
    tiles = [((x0, 0), (z0, z1)), ((0, OUT_E), (z0, -N_OUT)), ((0, OUT_E), (S_OUT, z1))]
    for (a, b), (c, d) in tiles:
        floor(mesh, a, b, c, d, -.06, GROUND, CONTEXT)
    floor(mesh, OUT_E, x1, z0, z1, COURT, PAVE, CONTEXT)
    for c, d in ((z0, -N_OUT), (S_OUT, z1)):
        mesh.quad((OUT_E, COURT, d), (OUT_E, COURT, c), (OUT_E, -.06, c), (OUT_E, -.06, d), GROUND, CONTEXT)


def build(lod):
    mesh = Mesh()
    rows(mesh, lod)
    front(mesh, lod)
    sides(mesh, lod)
    apse(mesh, lod)
    chancel(mesh, lod)
    ambo(mesh, lod)
    floors(mesh, lod)
    surroundings(mesh, lod)
    footing(mesh, ((south(S_OUT), 0, OUT_E), (north(-N_OUT), 0, OUT_E), (west(0), -N_OUT, S_OUT)), STONE)
    place(mesh, (FIRST, 0, 0), 90)
    return finish(mesh, lod, ROUGHNESS, limit=(3, 5), light=200)


def check(v, n, c, f):
    church = c[:, 3] >= HYPOTHETICAL
    assert abs(v[church][:, 1].max() - RIDGE) < .2
    real = v[c[:, 3] == MEASURED]
    assert abs(real[:, 0].min() + N_OUT) < .05 and abs(real[:, 0].max() - S_OUT) < .05
    assert abs(real[:, 2].max() - real[:, 2].min() - 42.2) < .4       # published length: 42 m


if __name__ == '__main__':
    save(OUT, build, check, 'Church of St Theodore, Jerash', Path(__file__).name)
