"""Build assets/ar/maan-petra-temple-winged-lions/model.glb: the Temple of the Winged Lions in Petra, 1st century AD.

Plan: Q. Dasouqi in Corbett and Green, ADAJ 61, fig. 2. Columns inside: drawing for S. Twaissi, 2014. Front: reconstruction by
C. Kanellopoulos, scaled drawing. Numbers: docs/ar/research/maan-petra-temple-winged-lions.md
Usage: python tools/ar/build_maan_petra_temple_winged_lions.py
"""
import math
from pathlib import Path

import numpy as np

from church import CONTEXT, HYPOTHETICAL, INFERRED, JOINTS, MEASURED, Mesh, box, east, finish, floor, hole, north, save, solid, south, west
from solids import leaf, prism, round_capital, slab, square_pier, sweep

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'maan-petra-temple-winged-lions'

# 0 is the middle of the doorway, on the outer line of the front wall and the floor of the hall.
# +X to the right of a visitor who looks in (east), +Z towards the visitor (south).
HALF, DEEP = 8.69, -17.1
WEST_IN, EAST_IN, NORTH_IN, SOUTH_IN = -7.85, 8.0, -16.25, -1.5
R, TALL = .355, 5.80
PODIUM = (-3.5, 3.6, -14.25, -8.5, 1.33)
SLOT = (-.4, .55, -11.65)
STAIRS = ((-3.05, -2.1), (2.15, 3.1))
# x, z, height that still stands above the floor of the hall
FREE = ((-5.48, -13.70, 3.36), (-5.40, -11.20, 2.0), (-5.40, -8.74, 3.24), (-5.58, -6.33, 2.35), (-5.52, -3.78, 1.0),
        (5.62, -13.73, 2.97), (5.56, -11.25, 1.5), (5.67, -8.87, 2.67), (5.66, -6.34, 1.5), (5.70, -3.89, 1.0))
LIONS = ((-3.52, -14.16, 3.0), (-1.39, -14.23, 2.0), (1.39, -14.30, 2.0), (3.62, -14.26, 2.99), (-3.51, -12.33, 3.02), (-3.52, -10.53, 3.0),
         (-3.46, -8.74, 3.32), (3.59, -12.42, 2.0), (3.59, -10.61, 2.0), (3.63, -8.76, 3.21), (-1.52, -8.75, 1.64), (1.61, -8.80, 2.36))
ENGAGED = (*((WEST_IN + .1, z, 2.6) for z in (-13.63, -11.25, -8.77, -6.26)), (WEST_IN + .1, -3.80, 1.0), (WEST_IN + .1, -15.9, 2.6), (WEST_IN + .1, -1.6, 1.0),
           *((x, NORTH_IN - .1, 2.4) for x in (-5.52, -3.11, -.98, 1.0, 3.16, 5.49)), (EAST_IN - .05, -15.95, 2.4), (EAST_IN - .05, -13.73, 2.4), (EAST_IN - .05, -11.25, 2.1),
           (EAST_IN - .05, -8.83, 2.0), (EAST_IN - .05, -6.33, 1.8), (EAST_IN - .05, -3.93, 1.4), (EAST_IN - .05, -1.6, .6),
           *((x, SOUTH_IN - .05, .5) for x in (-5.54, 5.68)))
DOOR, DOOR_HIGH = 2.2, 11.39
# Porch: two great columns between the ends of the side walls.
PORCH, EDGE, LOW = 8.65, 9.0, -4.0        # front of the beam, front of the platform, ground below it
GREAT, GREAT_R, GREAT_TALL, ANTA = 2.80, .75, 13.73, (8.02, 1.53)
BEAM, FRIEZE, CORNICE, APEX = 14.90, 16.23, 16.78, 19.36
W_STANDS, E_STANDS = ((DEEP, 3.4), (-4.5, 3.3), (-3.5, 1.4), (0, 1.2)), ((DEEP, 2.5), (-7.5, 2.2), (-4, 2.0), (-1, 1.2), (0, .6))
S_STANDS = ((-HALF, 1.2), (-DOOR, .4), (DOOR, .4), (HALF, .6))

STONE, CARVED, PLAIN = (224, 189, 165), (234, 200, 176), (216, 180, 154)
PAVING, SAND = (220, 188, 164), (214, 182, 158)
JOINTS[STONE] = (178, 142, 118)
ROUGHNESS = {STONE: .84, CARVED: .8, PLAIN: .86, PAVING: .88, SAND: .97, JOINTS[STONE]: .92}


def shaft(mesh, x, z, y0, y1, r, lod, stands, foot):
    """Round shaft on a moulded foot; the drums up to `stands` are there today."""
    n = (24, 12)[lod]
    slab(mesh, (x, z), r * 1.42, r * 1.42, y0, y0 + foot * .35, 0, CARVED, MEASURED if stands else INFERRED)
    e = MEASURED if stands else INFERRED
    mesh.lathe(x, z, [(y0 + foot * t, r * s) for t, s in ((.35, 1.36), (.5, 1.4), (.62, 1.3), (.7, 1.16), (.8, 1.22), (.92, 1.16), (1, 1))], CARVED, e, n)
    cuts = ((y0 + foot, y0 + stands, MEASURED), (y0 + stands, y1, INFERRED)) if stands else ((y0 + foot, y1, INFERRED),)
    for a, b, level in cuts:
        mesh.lathe(x, z, [(y, r) for y in np.linspace(a, b, (3, 2)[lod])], CARVED, level, n)


def lion_capital(mesh, x, z, y0, y1, r, lod):
    """Leaf capital with a winged lion at each corner. The lions are plain shapes: head, chest and two wings."""
    h, n = y1 - y0, (24, 12)[lod]
    mesh.lathe(x, z, [(y0, r * 1.06), (y0 + .06 * h, r * 1.1), (y0 + .1 * h, r), (y0 + .46 * h, r * 1.05), (y0 + .5 * h, r * 1.18), (y0 + .56 * h, r * 1.12), (y0 + .86 * h, r * 1.42)], CARVED, INFERRED, n)
    for j in range(12):
        a = 2 * math.pi * j / 12
        out = np.array([math.cos(a), 0, math.sin(a)])
        leaf(mesh, np.array([x, y0 + .08 * h, z]) + out * r * 1.02, out, np.array([-out[2], 0, out[0]]), r * .5, .36 * h, .16 * r, (3, 2)[lod], CARVED, INFERRED)
    for q in range(4):
        a = math.pi / 4 + q * math.pi / 2
        out = np.array([math.cos(a), 0, math.sin(a)])
        at = lambda d: (x + d * math.cos(a), z + d * math.sin(a))
        mesh.lathe(*at(r * 1.28), [(y0 + h * t, r * s) for t, s in ((.46, .06), (.52, .2), (.62, .24), (.70, .15))], CARVED, INFERRED, (10, 6)[lod])
        mesh.lathe(*at(r * 1.52), [(y0 + h * t, r * s) for t, s in ((.60, .04), (.64, .17), (.72, .22), (.80, .17), (.85, .04))], CARVED, INFERRED, (10, 6)[lod])
        for s in (-1, 1):                       # wings along the two faces of the capital
            side = np.array([math.cos(a + s * math.pi / 4), 0, math.sin(a + s * math.pi / 4)])
            back = np.array([math.cos(a + s * math.pi * .75), 0, math.sin(a + s * math.pi * .75)])
            leaf(mesh, np.array([x, y0 + .52 * h, z]) + out * r * 1.18 + back * r * .25, side, back, r * .5, .34 * h, .3 * r, (3, 2)[lod], CARVED, INFERRED)
    slab(mesh, (x, z), r * 1.5, r * 1.5, y0 + .86 * h, y1, 0, CARVED, INFERRED)


def hall(mesh, lod):
    e = HYPOTHETICAL
    top = CORNICE
    solid(mesh, west(-HALF), DEEP, 0, 0, top, WEST_IN + HALF, STONE, (), W_STANDS, e, lod=lod, courses=.62)
    solid(mesh, east(HALF), DEEP, 0, 0, top, HALF - EAST_IN, STONE, (), E_STANDS, e, lod=lod, courses=.62)
    solid(mesh, north(DEEP), -HALF + .15, HALF - .15, 0, top, NORTH_IN - DEEP, STONE, (), ((-HALF, 3.4), (0, 3.0), (HALF, 2.5)), e, lod=lod, courses=.62)
    solid(mesh, south(0), -HALF + .15, HALF - .15, 0, top, -SOUTH_IN, STONE, [hole(-DOOR, DOOR, 0, DOOR_HIGH, evidence=INFERRED)], S_STANDS, e, lod=lod, courses=.62)
    for x, z, stands in (*FREE, *ENGAGED):          # the ones against the walls are half hidden, so they stay coarse
        rough = 1 if lod or (x, z, stands) in ENGAGED else 0
        shaft(mesh, x, z, 0, TALL - .73, R, rough, stands, .25)
        if lod:                                     # seen from far away: only the outline of the capital
            mesh.lathe(x, z, [(TALL - .73, R * 1.08), (TALL - .4, R * 1.15), (TALL - .1, R * 1.45)], CARVED, INFERRED, 8)
            slab(mesh, (x, z), R * 1.5, R * 1.5, TALL - .1, TALL, 0, CARVED, INFERRED)
        else:
            round_capital(mesh, x, z, TALL - .73, TALL, R, rough, CARVED, INFERRED)
    for x, z, stands in LIONS:
        shaft(mesh, x, z, 0, TALL - .73, R, lod, stands, .25)
        lion_capital(mesh, x, z, TALL - .73, TALL, R, lod)
    # Beams over the rows, only so that the columns carry something.
    y0, y1, w = TALL, TALL + .55, .33
    for a, b, c, d in ((-5.5 - w, -5.5 + w, NORTH_IN, SOUTH_IN), (5.64 - w, 5.64 + w, NORTH_IN, SOUTH_IN), (-3.5 - w, -3.5 + w, -14.25 - w, -8.75 + w), (3.6 - w, 3.6 + w, -14.25 - w, -8.75 + w),
                       (-3.5 + w, 3.6 - w, -14.25 - w, -14.25 + w), (-3.5 + w, 3.6 - w, -8.78 - w, -8.78 + w)):
        box(mesh, a, b, y0, y1, c, d, STONE, e)
        box(mesh, a - .07, b + .07, y1, y1 + .14, c - .02, d + .02, CARVED, e)
    x0, x1, z0, z1, h = PODIUM
    (a0, a1), (b0, b1), back = *STAIRS, z1 - 1.25
    for a, b, c, d in ((x0, SLOT[0], z0, back), (SLOT[1], x1, z0, back), (SLOT[0], SLOT[1], SLOT[2], back), (x0, a0, back, z1), (a1, b0, back, z1), (b1, x1, back, z1)):
        box(mesh, a, b, 0, h - .16, c, d, STONE, MEASURED)
        box(mesh, a, b, h - .16, h, c, d, CARVED, MEASURED)
    for a, b in STAIRS:
        for k in range(5):
            box(mesh, a, b, 0, h * (k + 1) / 6, z1 - 1.25 * (k + 1) / 5, z1 - 1.25 * k / 5, PLAIN, MEASURED)
    for i in range(6):
        for j in range(6):
            u0, u1 = WEST_IN + (EAST_IN - WEST_IN) * i / 6, WEST_IN + (EAST_IN - WEST_IN) * (i + 1) / 6
            floor(mesh, u0, u1, DEEP * (j + 1) / 6, DEEP * j / 6, 0, PAVING, MEASURED)


def porch(mesh, lod):
    e = HYPOTHETICAL
    for s in (-1, 1):
        face = (west, east)[s > 0](s * HALF)
        solid(mesh, face, 0, PORCH - ANTA[1], 0, FRIEZE, 1.2, STONE, (), None, e, lod=lod, courses=.62)
        solid(mesh, face, 0, EDGE, LOW, -.02, 1.3, STONE, (), -1.9, INFERRED, lod=lod, courses=.5)
        square_pier(mesh, s * ANTA[0], PORCH, ANTA[1], ANTA[1], 0, GREAT_TALL, lod, STONE, CARVED, INFERRED)
        x, z = s * GREAT, PORCH - .77
        shaft(mesh, x, z, 0, GREAT_TALL - 1.64, GREAT_R, lod, 0, .65)
        round_capital(mesh, x, z, GREAT_TALL - 1.64, GREAT_TALL, GREAT_R * .97, lod, CARVED, INFERRED)
        for i in range(0 if lod else 24):       # flutes on the upper part of the shaft
            a = 2 * math.pi * i / 24
            q = lambda t, r, y: (x + r * math.cos(t), y, z + r * math.sin(t))
            k, r0, r1 = .045, GREAT_R - .01, GREAT_R + .025
            for t0, t1, p, w in ((a - k, a, r0, r1), (a, a + k, r1, r0)):
                mesh.quad(q(t0, p, 4.4), q(t0, p, GREAT_TALL - 1.7), q(t1, w, GREAT_TALL - 1.7), q(t1, w, 4.4), CARVED, INFERRED)
        # Pilasters of the door frame.
        square_pier(mesh, s * (DOOR + .55), .32, 1.1, .32, 0, DOOR_HIGH, lod, STONE, CARVED, INFERRED)
    face = south(0)
    w = DOOR + 1.2
    face.box(mesh, -w, w, DOOR_HIGH, DOOR_HIGH + .8, 0, .30, STONE, INFERRED)
    face.box(mesh, -w, w, DOOR_HIGH + .8, DOOR_HIGH + 1.75, 0, .24, STONE, INFERRED)
    face.box(mesh, -w - .2, w + .2, DOOR_HIGH + 1.75, DOOR_HIGH + 2.1, 0, .5, CARVED, INFERRED)
    for i in range(5):                          # grooved blocks with round shields between them
        c = -2.88 + 1.44 * i
        for j in range(3):
            face.box(mesh, c - .29 + .2 * j, c - .11 + .2 * j, DOOR_HIGH + .8, DOOR_HIGH + 1.75, .24, .31, CARVED, INFERRED)
        if i < 4:
            n = (20, 10)[lod]
            prism(mesh, [(.4 * math.cos(2 * math.pi * k / n), .4 * math.sin(2 * math.pi * k / n)) for k in range(n)], (c + .72, DOOR_HIGH + 1.275, .24), (1, 0, 0), (0, 0, 1), 0, .08, CARVED, INFERRED)
    # Beam, frieze and cornice over the front; the building keeps the same height all round.
    inner = PORCH - ANTA[1]
    path = [(-HALF, DEEP), (-HALF, PORCH), (HALF, PORCH), (HALF, DEEP)]
    for p, level in ((path[1:3], INFERRED), (path[:2], e), (path[2:], e)):
        if level == INFERRED:
            sweep(mesh, p, [(0, GREAT_TALL), (0, BEAM - .25), (.10, BEAM - .1), (.10, BEAM), (0, BEAM + .02), (0, FRIEZE)], STONE, level, caps=False)
        sweep(mesh, p, [(0, FRIEZE), (.06, FRIEZE + .02), (.10, FRIEZE + .15), (.32, FRIEZE + .22), (.55, FRIEZE + .36), (.62, CORNICE), (0, CORNICE)], CARVED, level, caps=False)
    for i in range(0 if lod else 72):
        c = -HALF + .12 + (2 * HALF - .24) * i / 71
        south(PORCH).box(mesh, c - .07, c + .07, FRIEZE + .03, FRIEZE + .16, .08, .2, CARVED, INFERRED)
    for i in range(10):
        a, b = -HALF + 2 * HALF * i / 10, -HALF + 2 * HALF * (i + 1) / 10
        mesh.quad((a, GREAT_TALL, inner), (b, GREAT_TALL, inner), (b, GREAT_TALL, PORCH), (a, GREAT_TALL, PORCH), STONE, INFERRED)
        mesh.quad((b, GREAT_TALL, inner), (a, GREAT_TALL, inner), (a, FRIEZE, inner), (b, FRIEZE, inner), STONE, INFERRED)
        for j in range(4):
            floor(mesh, a, b, EDGE * j / 4, EDGE * (j + 1) / 4, 0, PAVING, INFERRED)
    gable(mesh, HALF, PORCH, lod)
    solid(mesh, south(EDGE), -HALF + .01, HALF - .01, LOW, -.02, 2.2, STONE, (), -1.9, INFERRED, lod=lod, courses=.5)


def gable(mesh, half, z, lod):
    """Low triangular gable with a projecting edge, and the roof behind it."""
    k = (APEX - .55 - CORNICE) / half
    prism(mesh, [(-half, CORNICE), (half, CORNICE), (0, CORNICE + k * half)], (0, 0, z), (1, 0, 0), (0, 0, 1), -1.0, 0, STONE, INFERRED)
    prism(mesh, [(-half, CORNICE), (half, CORNICE), (0, CORNICE + k * half)], (0, 0, DEEP), (1, 0, 0), (0, 0, 1), 0, .8, STONE, HYPOTHETICAL)
    n, wide = 6, half + .9
    line = lambda x, h: CORNICE + k * (half - x) + h
    for s in (1, -1):
        for i in range(n):
            p, q = wide * i / n, wide * (i + 1) / n
            for h0, h1, out in ((-.02, .2, .25), (.2, .34, .5), (.34, .55, .68)):
                prism(mesh, [(s * p, line(p, h0)), (s * q, line(q, h0)), (s * q, line(q, h1)), (s * p, line(p, h1))], (0, 0, z), (1, 0, 0), (0, 0, 1), -.8, out, CARVED, INFERRED)
            for j in range(6):
                a, b = DEEP - .4 + (z - .75 - DEEP + .4) * j / 6, DEEP - .4 + (z - .75 - DEEP + .4) * (j + 1) / 6
                up = [(s * p, line(p, .34), b), (s * q, line(q, .34), b), (s * q, line(q, .34), a), (s * p, line(p, .34), a)]
                down = [(x, y - .3, t) for x, y, t in up][::-1]
                for quad in (up, down):
                    mesh.quad(*(quad if s > 0 else quad[::-1]), PLAIN, HYPOTHETICAL)
    x, y = wide, line(wide, .34)
    for s in (1, -1):
        for j in range(6):
            a, b = DEEP - .4 + (z - .75 - DEEP + .4) * j / 6, DEEP - .4 + (z - .75 - DEEP + .4) * (j + 1) / 6
            quad = [(s * x, y - .3, b), (s * x, y - .3, a), (s * x, y, a), (s * x, y, b)]
            mesh.quad(*(quad if s > 0 else quad[::-1]), PLAIN, HYPOTHETICAL)


def surroundings(mesh):
    """Seen only in the 3D viewer: level beside the hall, falling to the lower ground in front of the porch."""
    level = lambda z: float(np.interp(z, (-2, EDGE), (-.3, LOW)))
    zs = (-30, -24, DEEP, -9, -2, 3.5, EDGE, 17, 25)
    xs = (-26, -17, -HALF, 0, HALF, 17, 26)
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(zs, zs[1:]):
            if a >= -HALF and b <= HALF and c >= DEEP and d <= EDGE:
                continue
            mesh.quad((a, level(d), d), (b, level(d), d), (b, level(c), c), (a, level(c), c), SAND, CONTEXT)
    for face, u0, u1 in ((north(DEEP), -HALF, HALF), (east(HALF), DEEP, 0), (west(-HALF), DEEP, 0)):
        for i in range(6):
            a, b = u0 + (u1 - u0) * i / 6, u0 + (u1 - u0) * (i + 1) / 6
            face.quad(mesh, ((a, -1.2, -.01), (b, -1.2, -.01), (b, .01, -.01), (a, .01, -.01)), STONE, 40)


def build(lod):
    mesh = Mesh()
    hall(mesh, lod)
    porch(mesh, lod)
    surroundings(mesh)
    return finish(mesh, lod, ROUGHNESS, limit=(2.6, 6), light=215)


def check(v, n, c, f):
    real = v[c[:, 3] == MEASURED]
    for x, z, stands in (*FREE, *LIONS):
        near = real[(np.hypot(real[:, 0] - x, real[:, 2] - z) < R * 1.1) & (real[:, 1] > max(.3, 1.35 if abs(x) < 4 else .3))]
        if len(near):
            assert abs((near[:, 0].max() + near[:, 0].min()) / 2 - x) < .05 and near[:, 1].max() < 3.5, (x, z)
    assert abs(v[c[:, 3] >= HYPOTHETICAL][:, 1].max() - APEX) < .05


if __name__ == '__main__':
    save(OUT, build, check, 'Temple of the Winged Lions, Petra', Path(__file__).name)
