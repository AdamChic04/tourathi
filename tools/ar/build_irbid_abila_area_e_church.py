"""Build assets/ar/irbid-abila-area-e-church/model.glb: the church with five aisles in Area E at Abila (Quwaylibah).

Plan: R. Smith, ADAJ 59, fig. 1. Its scale was settled on a satellite image and with published sizes: 27.6 px per metre
on the copy that is 1500 px wide. Heights and places of the columns: measured in one photograph of July 2026
and checked with a second one, taken from another hill (they agree to about 0.1 m).
Numbers and sources: docs/ar/research/irbid-abila-area-e-church.md
Usage: python tools/ar/build_irbid_abila_area_e_church.py
"""
import math
from pathlib import Path

import numpy as np

from basilica import screen, table
from church import (HYPOTHETICAL, INFERRED, JOINTS, MEASURED, TILES, TIMBER, Mesh, apse, around, box, column, cover, east, finish, floor, gable_end, gable_roof, grille, ground,
                    hole, north, place, revetment, save, shape, shed_roof, solid, south, turned, west)

from solids import scroll, slab

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'irbid-abila-area-e-church'

# +X runs along the nave towards the east apse, +Z is south; 0 is on the outer face of the west wall in the middle of the nave, at the floor.
WEST_T, NORTH, NORTH_T, SOUTH, SOUTH_T, BACK, BACK_T = .98, -13.04, 1.04, 12.75, .98, 27.9, 1.3
DOORS = ((-10.85, 1.2), (-6.0, 1.5), (-.1, 2.9), (6.45, 1.7), (10.5, 1.5))        # middle and width of the five west doors
SIDE_DOOR = (2.7, 1.6)                                                          # door in the south wall
INNER_ROW, OUTER_ROW, WALL = 4.35, 8.6, .8                                      # middle lines of the rows, thickness of the wall on them
# Columns: east, south, height today, stone (b basalt, w white), capital on top. NI1 also has a small capital (top at 3.92), which is left out;
# the top of NI2 is hidden in the photograph, so only the part that can be seen counts.
COLUMNS = {
    'NO1': (3.53, -8.60, 5.01, 'b', True), 'NO2': (6.14, -8.62, 5.24, 'b', False), 'NO3': (8.74, -8.57, 5.30, 'b', False),
    'NO4': (11.52, -8.53, 5.27, 'b', True), 'NO5': (13.92, -8.53, 5.27, 'b', False),
    'NI1': (3.56, -4.41, 3.40, 'w', False), 'NI2': (6.60, -4.33, 3.50, 'w', False), 'NI3': (8.89, -4.34, 5.12, 'b', False),
    'NI4': (11.52, -4.32, 4.95, 'b', False), 'NI5': (14.75, -4.13, 5.24, 'b', True), 'NI6': (18.60, -4.28, 5.52, 'b', True),
    'NI7': (26.31, -4.53, 5.40, 'b', True),
    'SI1': (3.57, 4.33, 5.88, 'b', True), 'SI2': (6.23, 4.33, 5.68, 'b', False), 'SI3': (8.81, 4.33, 5.88, 'b', True),
    'SI4': (11.40, 4.42, 5.34, 'b', False), 'SI5': (14.73, 4.60, 5.21, 'b', False), 'SI6': (18.61, 4.49, 5.78, 'b', True),
    'SI7': (26.34, 4.13, 5.73, 'b', True),
    'SO1': (3.61, 8.65, 5.07, 'b', False), 'SO2': (6.26, 8.64, 5.70, 'b', True), 'SO3': (8.91, 8.66, 5.51, 'b', True),
    'SO4': (11.56, 8.55, 4.91, 'b', False), 'SO5': (14.41, 8.65, 5.34, 'b', True),
    'NX1': (17.73, -9.51, 3.28, 'w', False), 'SX1': (18.04, 9.54, 3.18, 'w', False),
}
RADIUS, SLIM, SCREEN_R = .36, .30, .21
# A bank of earth covers the feet of these columns, up to this height: what is below is worked out, not seen. Lower value of the two photographs;
# the feet of SI1 to SI3, hidden in the first one, can be seen in the second one and stand on the floor.
COVERED = {'SO1': 1.02, 'SO2': .69, 'SO3': .42, 'SO4': .37}
APSE_E = (27.6, -.2, 3.13, 1.15, .9)                                            # x, z, radius, wall, greatest height today
# Top of the standing wall of that apse, read on the photograph to about .1 metre: up to this many degrees from the east towards the south, height.
APSE_RIM = ((-62, .9), (-34, .82), (-12, .88), (4, .66), (30, .5), (51, .42), (66, .62), (91, .78))
APSE_FOOT = -.9                                                                 # the ground outside lies lower there
APSE_N, APSE_S = (22.35, 3.67, .58, .7), (22.6, 3.73, .60, 1.9)                 # middle along the wall, radius, wall, height today
STEPS = ((19.93, -5.0, 5.14, .25), (20.9, -4.2, 4.2, .5))                       # platform of the altar: west edge, north, south, height
SILL = (17.3, 18.4)                                                             # strip of stone under the screens of the side arms
SCREEN_BASE = (25.1, 25.8, 7.9, 11.3)                                           # base 3.4 m long in the south arm
PORTICO = (-5.0, (-6.7, -4.17, -1.6, 1.96, 4.42, 7.35, 9.86), 5.3)              # row of columns in front of the west wall
# --- Not known: chosen so that the parts fit together. ---
SPRING_IN, SPRING_OUT, HIGH, LOW, ARM, ARM_RIDGE, NAVE, RIDGE = 6.0, 5.75, 9.6, 7.6, 9.8, 11.5, 11.9, 14.1
INNER, SPRING_APSE, SPRING_SIDE = INNER_ROW + WALL / 2, 6.0, 5.0
CROSS = 18.66                                                                   # line between the aisles and the side arms

STONE, BASALT, WHITE, DARK, MARBLE, PLASTER, EARTH = (204, 184, 148), (74, 73, 71), (214, 204, 182), (62, 61, 60), (206, 200, 188), (214, 202, 176), (170, 148, 112)
LIME = (226, 222, 212)                          # plaster on the outside of the north wall
SLAB, SECOND, EDGE = (214, 214, 212), (205, 206, 206), (196, 196, 195)          # marble on the walls
GRANITE, RED_GRANITE = (150, 147, 144), (164, 138, 126)
TESSERAE, LETTERS = (226, 220, 204), (58, 56, 54)
GREY = (207, 204, 198)                          # the two slim shafts are greyer than the white columns of the nave
SEAM, IRON = (160, 155, 145), (70, 64, 60)
JOINTS.update({STONE: (158, 140, 108)})
ROUGHNESS = {GREY: .6, STONE: .78, BASALT: .68, WHITE: .6, DARK: .68, MARBLE: .4, PLASTER: .85, EARTH: .97, LIME: .8, SLAB: .36, SECOND: .36, EDGE: .36, GRANITE: .42, RED_GRANITE: .42, TESSERAE: .6, LETTERS: .6, SEAM: .8, IRON: .6,
             TILES: .85, TIMBER: .8, JOINTS[STONE]: .9}
H = HYPOTHETICAL


def face_windows(mesh, start, x, z, middles):
    """The upright sides of the windows of an apse, added since start, are turned towards the middle of their opening."""
    for i in range(start, len(mesh.v)):
        c, n = mesh.v[i].mean(0), mesh.n[i][0]
        a = math.atan2(c[2] - z, c[0] - x)
        along = np.array([-math.sin(a), 0, math.cos(a)])
        if len(mesh.v[i]) == 4 and abs(n @ along) > .9:
            m = min(middles, key=lambda m: abs(m - a))
            if (n @ along) * (m - a) < 0:
                mesh.n[i], mesh.f[i] = -mesh.n[i], mesh.f[i][:, ::-1]


def lining(mesh, face, u0, u1, top, holes, lod):
    """Plaster on the inside of a wall. face: the surface that is seen."""
    d = .005                                    # a little back from the edges of the openings
    holes = [dict(h, a=h['a'] - d, b=h['b'] + d, y0=h['y0'] - (d if h['y0'] else 0), y1=h['y1'] + d) for h in holes]
    solid(mesh, face, u0, u1, 0, top, .02, PLASTER, holes, None, H, lod=lod, cap=False, inside=False)


def marble(mesh, face, u0, u1, y0, y1, colors, evidence, holes, wide, lod):
    """Marble slabs on a wall, closed at the sides of the openings."""
    revetment(mesh, face, u0, u1, y0, y1, colors, evidence, holes, wide, lod=lod)
    d = .05
    for u, side in [(u0, -1), (u1, 1), *((h['a'], 1) for h in holes), *((h['b'], -1) for h in holes)]:
        if u0 - .01 < u < u1 + .01:
            q = ((u, y0, d), (u, y0, 0), (u, y1, 0), (u, y1, d))
            face.quad(mesh, q if side > 0 else q[::-1], colors[2], evidence)


def closed(mesh, face, u, side, high, thick):
    """End of a wall as it stands today. side: 1 at its left end, -1 at its right end."""
    q = ((u + side * .004, 0, 0), (u + side * .004, 0, -thick), (u + side * .004, high, -thick), (u + side * .004, high, 0))
    face.quad(mesh, q if side > 0 else q[::-1], STONE, MEASURED)


def estimated(mesh, start):
    """Everything added since start stands today, but its height is only estimated: inferred, not measured."""
    for c in mesh.c[start:]:
        c[:, 3] = np.where(c[:, 3] == MEASURED, INFERRED, c[:, 3])


def covered(mesh, start, height):
    """Everything added since start is only inferred below this height. Triangles that cross it are cut."""
    pieces = [(mesh.v[i], mesh.n[i], mesh.c[i], mesh.f[i]) for i in range(start, len(mesh.v))]
    del mesh.v[start:], mesh.n[start:], mesh.c[start:], mesh.f[start:]
    mesh.count = first = sum(len(v) for v in mesh.v)
    for v, n, c, f in pieces:
        v, n, c, f = (np.asarray(k) for k in (v, n, c, f))
        f = f - first
        first += len(v)
        if v[:, 1].min() >= height or c[0, 3] < MEASURED:
            mesh.add(v, n, f, c[0, :3], c[0, 3])
            continue
        if v[:, 1].max() <= height:
            mesh.add(v, n, f, c[0, :3], INFERRED)
            continue
        for sign, level in ((1, INFERRED), (-1, MEASURED)):
            pv, pn, pf = [], [], []
            for t in f:
                poly = []
                for a, b in zip(t, np.roll(t, -1)):
                    da, db = sign * (height - v[a, 1]), sign * (height - v[b, 1])
                    if da >= 0:
                        poly.append((v[a], n[a]))
                    if da * db < 0:
                        k = da / (da - db)
                        poly.append((v[a] + (v[b] - v[a]) * k, n[a] + (n[b] - n[a]) * k))
                if len(poly) > 2:
                    m = len(pv)
                    pv += [q[0] for q in poly]
                    pn += [q[1] / np.linalg.norm(q[1]) for q in poly]
                    pf += [(m, m + i, m + i + 1) for i in range(1, len(poly) - 1)]
            if pf:
                mesh.add(pv, pn, pf, c[0, :3], level)


def lowered(mesh, start, x, z, rim):
    """Cuts the standing wall of an apse, added since start, down to a rim that is not level. Every upright strip keeps one height, like a stone."""
    steps = {}
    for i in range(start, len(mesh.v)):
        v, c = mesh.v[i], mesh.c[i]
        if c[0, 3] != MEASURED or len(v) != 4:
            continue
        d = np.hypot(v[:, 0] - x, v[:, 2] - z)
        a = math.degrees(math.atan2(v[:, 2].mean() - z, v[:, 0].mean() - x))
        top = next(y for end, y in rim if a < end)
        if np.ptp(v[:, 1]) < .001:
            if v[0, 1] > APSE_FOOT + .5:        # top of the wall
                turn = np.degrees(np.arctan2(v[:, 2] - z, v[:, 0] - x))
                steps[round(float(turn.min()), 2)] = (round(float(turn.max()), 2), top, d.min(), d.max())
                v[:, 1] = top
        elif v[:, 1].min() >= top - .001:       # all of it above the rim
            c[:, 3] = HYPOTHETICAL
        elif v[:, 1].max() > top > v[:, 1].min():
            high = v.copy()
            high[:, 1] = np.maximum(v[:, 1], top)
            v[:, 1] = np.minimum(v[:, 1], top)
            mesh.add(high, mesh.n[i], mesh.f[i] - mesh.f[i].min(), c[0, :3], HYPOTHETICAL)
    at = lambda a, r, y: (x + r * math.cos(math.radians(a)), y, z + r * math.sin(math.radians(a)))
    for a in steps:                             # side of a stone that stands higher than the next one
        b, y, r0, r1 = steps[a]
        after = min(steps, key=lambda k: abs(k - b))
        if abs(after - b) < .1 and abs(steps[after][1] - y) > .01:
            lo, hi = sorted((steps[after][1], y))
            q = (at(b, r0, lo), at(b, r1, lo), at(b, r1, hi), at(b, r0, hi))
            mesh.quad(*(q if steps[after][1] < y else q[::-1]), STONE, MEASURED)


def without(mesh, part, color):
    """Add part to mesh, except the surfaces of one colour."""
    first = 0
    for v, n, c, f in zip(part.v, part.n, part.c, part.f):
        if tuple(np.asarray(c)[0][:3].astype(int)) != tuple(color):
            mesh.v.append(v), mesh.n.append(n), mesh.c.append(c), mesh.f.append(f - first + mesh.count)
            mesh.count += len(v)
        first += len(v)


def half_round(mesh, x, z, r, y, lod, paving, evidence):
    """Floor of an apse."""
    a = np.linspace(-math.pi / 2, math.pi / 2, (21, 11)[lod])
    p = lambda t, q, h: (x + q * math.cos(t), h, z + q * math.sin(t))
    for s, t in zip(a, a[1:]):
        mesh.triangle((x, y, z), p(t, r, y), p(s, r, y), paving, evidence)


def pillar(mesh, x, z, top, r, lod, color, cap, level, style, stands=None):
    """Column of the church. level: evidence of its capital. The Ionic ones are compact: about .95 m wide on the photograph, 1.3 times the shaft."""
    k = dict(cap=cap, stands=stands, base=.32, capital=.50)
    if style != 'ionic':
        return column(mesh, x, z, 0, top, r, lod, color, MEASURED, style=style, **k)
    part, away = Mesh(), 99                     # the shared capital is wider, so it is taken off and drawn here
    column(part, x, z, 0, top, r, lod, color, MEASURED, style='basket', known=away, **k)
    first = 0
    for v, n, c, f in zip(part.v, part.n, part.c, part.f):
        if c[0, 3] != away:
            mesh.add(v, n, f - first, c[0, :3], c[0, 3])
        first += len(v)
    h, y, q = .50, top - .50, r * .9
    mesh.lathe(x, z, [(y, q), (y + .12 * h, q * 1.08), (y + .18 * h, q), (y + .45 * h, q * 1.14), (y + .6 * h, q * 1.18)], cap, level, (24, 12)[lod])
    for s in (-1, 1):
        scroll(mesh, (x + s * q * 1.0, y + .46 * h, z), (0, 0, 1), .30 * h, q * 1.9, lod, cap, level)
    slab(mesh, (x, z), q * 1.30, q * 1.02, y + .62 * h, y + .84 * h, 0, cap, level)
    slab(mesh, (x, z), q * 1.44, q * 1.2, y + .84 * h, top, 0, cap, level)


def bare(mesh):
    """What stands today is bare stone; its plaster is a guess and lies over it as a thin coat."""
    for i in range(len(mesh.v)):
        v, n, c, f = mesh.v[i], mesh.n[i], mesh.c[i], mesh.f[i]
        if tuple(c[0, :3]) == PLASTER and c[0, 3] > H:
            mesh.add(v + n * .005, n, f - f.min(), PLASTER, H)
            c[:, :3] = STONE


def rows(mesh, lod):
    for name, (x, z, tall, stone, capital) in COLUMNS.items():
        color, cap = (BASALT, DARK) if stone == 'b' else (WHITE, WHITE)
        if name[1] == 'X':                      # slim columns of the screens in front of the side arms
            column(mesh, x, z, 0, 3.9, SCREEN_R, lod, GREY, MEASURED, cap=GREY, stands=tall, base=.2, capital=.35, style='smooth')
            continue
        spring, r = SPRING_IN if name[1] == 'I' else SPRING_OUT, RADIUS if stone == 'b' else SLIM
        style = 'ionic' if stone == 'b' else 'smooth'
        if name in ('NI7', 'SI7'):              # these two were half columns on a pier that ends the row
            box(mesh, x, BACK - BACK_T, 0, tall, z - .38, z + .38, BASALT, INFERRED)
        start = len(mesh.v)
        if capital:                             # complete; a block fills what is missing up to the arches
            pillar(mesh, x, z, tall, r, lod, color, cap, MEASURED, style)
            if spring - tall > .03:
                box(mesh, x - .42, x + .42, tall, spring, z - .42, z + .42, STONE, H)
        else:
            pillar(mesh, x, z, spring, r, lod, color, cap, INFERRED, style, tall)
        if name in COVERED:
            covered(mesh, start, COVERED[name])
    for side in 'NS':
        for row, line, spring in (('O', OUTER_ROW, SPRING_OUT), ('I', INNER_ROW, SPRING_IN)):
            z = line if side == 'S' else -line
            xs = [COLUMNS[k][0] for k in COLUMNS if k[:2] == side + row]
            ends = [WEST_T + .4, *[x + d for x in xs for d in (-.4, .4)]]
            if row == 'O':
                ends.append(CROSS - .45)
                box(mesh, CROSS - .45, CROSS + .45, 0, spring, z - .4, z + .4, STONE, H)     # pier where the row meets the side arm
            box(mesh, WEST_T, WEST_T + .4, 0, 1.0, z - .35, z + .35, STONE, INFERRED)            # half pillar on the west wall, on the plan
            box(mesh, WEST_T, WEST_T + .4, 1.0, spring, z - .35, z + .35, STONE, H)
            pairs = [(a, b) for a, b in zip(ends[::2], ends[1::2]) if b - a > .3]
            arches = [hole(a, b, spring, spring + (b - a) / 2, rise=(b - a) / 2) for a, b in pairs]
            if row == 'O':
                top = HIGH - (OUTER_ROW - INNER) * (HIGH - LOW) / (abs(NORTH) - INNER) - .32
                solid(mesh, south(z + WALL / 2), WEST_T, CROSS, spring, top, WALL, STONE, arches, None, H, lod=lod, cap=False)
            else:
                lights = [around((a + b) / 2, .9, 10.0, 11.2, rise=.45) for a, b in pairs if b < CROSS]
                solid(mesh, south(z + WALL / 2), WEST_T, BACK - BACK_T, spring, NAVE, WALL, STONE, [*arches, *lights], None, H, lod=lod, cap=False)


def slope(z):
    return HIGH - (abs(z) - INNER) * (HIGH - LOW) / (abs(NORTH) - INNER) - .13


def shell(mesh, lod):
    k = dict(lod=lod, cap=False, courses=.6)
    # West wall: the doors are on the plan, but how high it stands could only be estimated.
    start = len(mesh.c)
    ways = [around(z, w, 0, 4.2 if w > 2 else 2.6) for z, w in DOORS]
    for a, b, top in ((NORTH, -INNER, slope), (-INNER, INNER, NAVE), (INNER, SOUTH, slope)):
        mine = [w for w in ways if a < (w['a'] + w['b']) / 2 < b]
        lights = [around(z, 1.0, 7.6, 9.4, rise=.5) for z in (-2.2, 2.2)] if top is NAVE else []
        solid(mesh, west(0), a, b, 0, top, WEST_T, STONE, mine + lights, 1.0, H, ends=top is NAVE, **k)
        lining(mesh, east(WEST_T + .02), max(a, NORTH + NORTH_T), min(b, SOUTH - SOUTH_T), top, mine + lights, lod)
        for h in lights:
            grille(mesh, west(0), h, WEST_T, IRON, H, gap=.19, lod=lod)
    for w in ways:
        box(mesh, 0, WEST_T, -.05, .03, w['a'], w['b'], STONE, INFERRED)
    estimated(mesh, start)
    gable_end(mesh, 0, -1, 0, INNER, NAVE, RIDGE - .15, WEST_T, STONE, H, PLASTER)
    # Marble on the west front: found north of the northernmost door, held by metal clamps; elsewhere it is assumed. Height not known.
    colors, edge = (SLAB, SECOND, EDGE), ways[0]['a']
    marble(mesh, west(0), NORTH, edge, 0, 2.6, colors, INFERRED, ways, .8, lod=lod)
    marble(mesh, west(0), edge, SOUTH, 0, 2.6, colors, H, ways, .8, lod=lod)
    for w in ways:                              # plain moulded frames; wooden doors are recorded (their timber was salvaged), their form is not, so none is drawn
        for a, b in ((w['a'] - .28, w['a']), (w['b'], w['b'] + .28)):
            west(0).box(mesh, a, b, 0, w['y1'], 0, .09, STONE, H)
        west(0).box(mesh, w['a'] - .28, w['b'] + .28, w['y1'], w['y1'] + .3, 0, .09, STONE, H)
        west(0).box(mesh, w['a'] - .36, w['b'] + .36, w['y1'] + .3, w['y1'] + .4, 0, .16, STONE, H)
    # Hooks for marble were found on the inside as well.
    for w in ways:
        for a, b, y0, y1 in ((w['a'] - .14, w['a'] + .004, 0, w['y1'] + .14), (w['b'] - .004, w['b'] + .14, 0, w['y1'] + .14), (w['a'], w['b'], w['y1'] - .004, w['y1'] + .14)):
            east(WEST_T).box(mesh, a, b, y0, y1, 0, .10, STONE, H, True)
    marble(mesh, east(WEST_T + .02), NORTH + NORTH_T, SOUTH - SOUTH_T, 0, 2.2, colors, INFERRED, ways, .8, lod=lod)
    # North wall: published as about 2 m high with six courses.
    line, end = ((0, 2.0), (16.4, 2.0), (17.7, 1.0)), CROSS - .45
    lights = [around(x, .9, 3.6, 4.8, rise=.45, evidence=H) for x in (3.4, 8.0, 12.6)]
    solid(mesh, north(NORTH), 0, end, 0, slope(NORTH), NORTH_T, STONE, lights, line, H, lod=lod, cap=False)
    skin = north(NORTH)                         # white plaster was found on its outside; today the bare blocks show
    skin.o = skin.o + skin.n * .012
    solid(mesh, skin, 0, end, 0, slope(NORTH), .012, LIME, lights, line, H, lod=lod, cap=False, inside=False, sure=INFERRED)
    lining(mesh, south(NORTH + NORTH_T - .02), WEST_T, end, slope(NORTH), lights, lod)
    marble(mesh, south(NORTH + NORTH_T - .02), WEST_T, end, 0, 2.2, colors, INFERRED, (), .8, lod=lod)
    for h in lights:
        grille(mesh, north(NORTH), h, NORTH_T, IRON, H, gap=.19, lod=lod)
    closed(mesh, north(NORTH), 0, 1, 2.0, NORTH_T), closed(mesh, north(NORTH), end, -1, 1.0, NORTH_T)
    # South wall: hidden behind fallen stones in the photograph; its shadow on the satellite image gives less than 1 m.
    start = len(mesh.c)
    way = around(*SIDE_DOOR, 0, 2.4)
    lights = [around(x, .9, 3.6, 4.8, rise=.45, evidence=H) for x in (6.4, 10.6, 14.8)]
    solid(mesh, south(SOUTH), 0, end, 0, slope(SOUTH), SOUTH_T, STONE, [way, *lights], .7, H, **k)
    lining(mesh, north(SOUTH - SOUTH_T + .02), WEST_T, end, slope(SOUTH), [way, *lights], lod)
    marble(mesh, north(SOUTH - SOUTH_T + .02), WEST_T, end, 0, 2.2, colors, INFERRED, [way], .8, lod=lod)
    for h in lights:
        grille(mesh, south(SOUTH), h, SOUTH_T, IRON, H, gap=.19, lod=lod)
    box(mesh, way['a'], way['b'], -.05, .03, SOUTH - SOUTH_T, SOUTH, STONE, INFERRED)
    estimated(mesh, start)
    # East wall with the mouth of the apse.
    x, z, r, *_ = APSE_E
    line = ((NORTH, .65), (z - r, .65), (z + r, .9), (11.6, .9), (SOUTH, .6))
    for a, b, top in ((NORTH, -INNER, ARM), (-INNER, INNER, NAVE), (INNER, SOUTH, ARM)):
        solid(mesh, east(BACK), a, b, 0, top, BACK_T, STONE, [hole(z - r, z + r, 0, SPRING_APSE + r, rise=r)] if top == NAVE else [], line, H, ends=top == NAVE, **k)
        lining(mesh, west(BACK - BACK_T - .02), max(a, NORTH + NORTH_T), min(b, SOUTH - SOUTH_T), top, [hole(z - r, z + r, 0, SPRING_APSE + r, rise=r)] if top == NAVE else [], lod)
    closed(mesh, east(BACK), NORTH, 1, .65, BACK_T), closed(mesh, east(BACK), SOUTH, -1, .6, BACK_T)
    gable_end(mesh, BACK, 1, 0, INNER, NAVE, RIDGE - .15, BACK_T, STONE, H, PLASTER)


def east_apse(mesh, lod):
    x, z, r, thick, stands = APSE_E
    lights = [(a, .13, 3.4, 5.2) for a in (-.6, 0, .6)]
    start = len(mesh.v)
    apse(mesh, x, z, r, thick, APSE_FOOT, STEPS[1][3], SPRING_APSE, lod, STONE, PLASTER, stands, rest=H, windows=lights)
    face_windows(mesh, start, x, z, [w[0] for w in lights])
    lowered(mesh, start, x, z, APSE_RIM)
    half_round(mesh, x, z, r, STEPS[1][3], lod, MARBLE, INFERRED)
    for x0, z0, z1, y in STEPS:                 # raised floor of the altar with two steps
        box(mesh, x0, BACK - BACK_T, 0, y - .012, z0, z1, STONE, MEASURED)      # the rough edge shows; its marble is gone
        box(mesh, x0 - .012, BACK - BACK_T, 0, y, z0 - .012, z1 + .012, MARBLE, INFERRED)
    box(mesh, BACK - BACK_T, x, 0, STEPS[1][3], z - r, z + r, MARBLE, INFERRED)
    y = STEPS[1][3]
    x0 = STEPS[1][0] + .12
    screen(mesh, (((x0, -4.05), (x0, -.7)), ((x0, .7), (x0, 4.05))), y, .95, MARBLE, H, lod)
    table(mesh, 25.2, z, y, MARBLE, lod)


def arm(lod, middle, r, thick, stands, near, far, edges, known):
    """One side arm of the church, built as if its apse looked along +X. middle: place of the apse on +Z;
    near, far: inner and outer face of the end wall; edges: the ends of that wall on Z; known: its height could be measured."""
    mesh, (a, b) = Mesh(), sorted(edges)
    c, half, wall = (a + b) / 2, (b - a) / 2, far - near
    solid(mesh, east(far), a, b, 0, ARM, wall, STONE, [hole(middle - r, middle + r, 0, SPRING_SIDE + r, rise=r)], .7, H, lod=lod, cap=False, courses=.6, ends=True)
    gable_end(mesh, far, 1, c, half, ARM, ARM_RIDGE - .15, wall, STONE, H, PLASTER)
    shell_ = Mesh()
    apse(shell_, near + .02, middle, r, thick, 0, 0, SPRING_SIDE, lod, STONE, PLASTER, stands, rest=H, windows=[(0, .12, 3.0, 4.6)])
    face_windows(shell_, 0, near + .02, middle, [0])
    without(mesh, shell_, TILES)                # its usual flat roof would cut through the half dome
    half_round(mesh, near + .02, middle, r, .012, lod, TESSERAE, INFERRED)
    floor(mesh, near - .3, near + .02, middle - r, middle + r, .012, TESSERAE, INFERRED)
    if known:                                   # Greek inscription along the wall, black on white; a third to a half is left. Only strokes: the text is not published here
        rng, u = np.random.default_rng(3), -1.35
        q = lambda t, h: (near + .02 + h * math.cos(t), middle + h * math.sin(t))
        while u < 1.35 and not lod:
            if not (-.75 < u < -.35 or .1 < u < .5 or .95 < u < 1.1):               # four pieces with gaps between them
                w = rng.uniform(.018, .03)
                for a0, a1, h0, h1 in ((0, .006, 0, 1), (w, w + .006, 0, 1), (0, w, *((.45, .55), (0, .1), (.9, 1))[rng.integers(3)]))[rng.integers(2):]:
                    shape(mesh, [q(u + a, r - .42 + .2 * h) for a, h in ((a0, h0), (a0, h1), (a1, h1), (a1, h0))], .016, LETTERS, INFERRED)
            u += .05
        for h in (r - .5, r - .14):
            for a0, a1 in zip(np.linspace(-1.5, 1.5, 21), np.linspace(-1.5, 1.5, 21)[1:]):
                shape(mesh, [q(a0, h), q(a0, h + .03), q(a1, h + .03), q(a1, h)], .015, LETTERS, H)
    # Foundation of a screen straight across the mouth of the apse, with a way in at its western end.
    side = -1 if known else 1
    box(mesh, near - .3, near, 0, .05, middle - r, middle + r, STONE, INFERRED)
    z0, z1 = sorted((middle + side * (r - 1.1), middle - side * (r - .1)))
    screen(mesh, (((near - .15, z0), (near - .15, z1)),), .05, .95, MARBLE, H, lod)
    lining(mesh, west(near - .02), a, b, ARM, [hole(middle - r, middle + r, 0, SPRING_SIDE + r, rise=r)], lod)
    if not known:                               # its height was published in 2004; in 2026 fallen stones hide it
        estimated(mesh, 0)
    a, eave, peak = np.linspace(-math.pi / 2, math.pi / 2, (21, 11)[lod]), SPRING_SIDE + r * .55 + .03, ARM - .15       # a steeper roof, clear of the half dome
    p = lambda t: (near + .02 + (r + thick + .2) * math.cos(t), eave, middle + (r + thick + .2) * math.sin(t))
    for u, w in zip(a, a[1:]):
        mesh.triangle(p(w), p(u), (near + .02, peak, middle), TILES, H)
    head, count = np.array((near + .02, peak, middle)), (18, 8)[lod]
    for i in range(count):                      # rows of cover tiles on the flat faces of the cone; every second one ends half way
        j, t = divmod((i + .5) * (len(a) - 1) / count, 1)
        foot = (1 - t) * np.array(p(a[int(j)])) + t * np.array(p(a[int(j) + 1]))
        turn = a[int(j)] + t * (a[1] - a[0])
        across = np.array((-math.sin(turn), 0, math.cos(turn)))
        up = np.cross(head - foot, across)
        cover(mesh, foot, foot + (head - foot) * (.93 if i % 2 else .55), across, up * np.sign(up[1]) / np.linalg.norm(up), TILES, H, lod)
    gable_roof(mesh, INNER - .1, far + .3, c, half, ARM, ARM_RIDGE, lod)
    return mesh


def arms(mesh, lod):
    start = CROSS - .45
    m, r, t, s = APSE_N
    turned(mesh, arm(lod, m, r, t, s, -NORTH - NORTH_T, -NORTH, (start, BACK), True), 90)
    m, r, t, s = APSE_S
    turned(mesh, arm(lod, -m, r, t, s, SOUTH - SOUTH_T, SOUTH, (-start, -BACK), False), -90)
    for s, k in ((-1, 'NX1'), (1, 'SX1')):
        # Great arch between the aisles and the arm: from the outer wall to the column at the corner of the nave.
        a, b = sorted((s * (INNER_ROW - .4), NORTH if s < 0 else SOUTH))
        u, w = sorted((s * (INNER_ROW + .4), s * 11.6))
        solid(mesh, west(start), a, b, SPRING_IN, ARM, .9, STONE, [hole(u, w, SPRING_IN, SPRING_IN + 2.2, rise=2.2)], None, H, lod=lod, cap=False)
        box(mesh, start, start + .9, 0, SPRING_IN, *sorted((s * 11.6, s * 12.0)), STONE, H)
        # Screen: strip of stone, slim column, beam and low slabs.
        z0, z1 = sorted((s * (INNER_ROW + .4), s * 11.75))
        box(mesh, *SILL, 0, .06, z0, z1, STONE, MEASURED)
        x, z = COLUMNS[k][:2]
        box(mesh, x - .2, x + .2, 3.9, 4.2, z0, z1, MARBLE, H)
        screen(mesh, (((x, z0 + .2), (x, z - .9)), ((x, z + .9), (x, z1 - .2))), .06, .95, MARBLE, H, lod)
    x0, x1, z0, z1 = SCREEN_BASE
    box(mesh, x0, x1, 0, .12, z0, z1, STONE, INFERRED)


def portico(mesh, lod):
    """Covered walk in front of the doors. Four of its columns stand; the photograph hides their feet, so they are only inferred."""
    x, zs, tall = PORTICO
    for z in zs:
        # Marble and granite shafts used again, with Corinthian capitals; in which order is not known.
        column(mesh, x, z, 0, tall, .29, lod, (WHITE, GRANITE, WHITE, RED_GRANITE)[zs.index(z) % 4], INFERRED, cap=WHITE, base=.3, capital=.6, style='corinthian')
    box(mesh, x - .3, x + .3, tall, tall + .4, zs[0] - .5, zs[-1] + .5, STONE, H)
    part = Mesh()                               # its roof slopes down to the west, below the windows of the nave
    shed_roof(part, zs[0] - .7, zs[-1] + .7, (6.9, 0), (tall + .42, 5.45), lod)
    turned(mesh, part, -90)
    floor(mesh, x - .4, 0, zs[0] - .6, zs[-1] + .6, 0, MARBLE, INFERRED)


def roofs(mesh, lod):
    gable_roof(mesh, -.3, BACK + .3, 0, INNER, NAVE, RIDGE, lod)
    for s, out in ((-1, NORTH), (1, SOUTH)):
        shed_roof(mesh, -.2, CROSS - .45, (HIGH, s * INNER), (LOW, out + s * .1), lod)
    for x in () if lod else np.linspace(2.2, 25.8, 11):
        box(mesh, x - .1, x + .1, NAVE - .12, NAVE + .1, -INNER_ROW, INNER_ROW, TIMBER, H)


def build(lod):
    mesh = Mesh()
    rows(mesh, lod), shell(mesh, lod), east_apse(mesh, lod), arms(mesh, lod), portico(mesh, lod), roofs(mesh, lod)
    bare(mesh)
    x0, x1, z0, z1 = WEST_T, BACK - BACK_T, NORTH + NORTH_T - .06, SOUTH - SOUTH_T + .06
    if lod:
        floor(mesh, x0, x1, z0, z1, 0, MARBLE, INFERRED)
    else:                                       # large rectangular slabs; about ten square metres are left in the south-west corner
        floor(mesh, x0, x1, z0, z1, -.004, SEAM, INFERRED)
        xs, zs = np.linspace(x0, x1, 17), np.linspace(z0, z1, 26)
        for i, (a, b) in enumerate(zip(xs, xs[1:])):
            for c, d in zip(zs, zs[1:]):
                floor(mesh, a, b - .008, c, d - .008, 0, MARBLE, INFERRED)   # the slabs left in the south-west corner lie under earth in the photograph
    ground(mesh, (PORTICO[0] - .4, 32, -16.4, 16.5), (-24, 48, -36, 36), -.06, EARTH)
    place(mesh, (0, 0, 0), 90)
    return finish(mesh, lod, ROUGHNESS, limit=(2.8, 6))


def check(v, n, c, f):
    real = v[(c[:, 3] == MEASURED) & (v[:, 1] > .3)]
    for k in ('NO1', 'NI2', 'SI1', 'SO1'):
        x, z = COLUMNS[k][:2]
        assert (np.hypot(real[:, 0] - z, real[:, 2] + x) < .4).any(), k


if __name__ == '__main__':
    save(OUT, build, check, 'Five-aisled church, Area E, Abila', Path(__file__).name)
