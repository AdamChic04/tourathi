"""Build assets/ar/irbid-gadara-octagonal-church/model.glb: the octagonal church of Gadara (Umm Qais).

Every column base was read off the excavators' plan, which is drawn on a 2 m grid (ADAJ 24, 1980, p. 159).
Column heights were measured on a visitor's photograph. Nothing is known about the walls above 2.4 m,
the arches, the windows or the slope of the roofs. Numbers and sources: docs/ar/research/irbid-gadara-octagonal-church.md
Usage: python tools/ar/build_irbid_gadara_octagonal_church.py
"""
from pathlib import Path
import math

import numpy as np

from church import (HYPOTHETICAL, INFERRED, JOINTS, MEASURED, Face, Mesh, around, east, finish, grille, ground, hole, north, revetment, roof_face, save, shape,
                    skirt, solid, south, turned, west, TILES, TIMBER)
from solids import round_column, slab

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'irbid-gadara-octagonal-church'

# Origin: middle of the ring of columns, on the church floor. +X east, +Z south (towards the visitor).
RING = ((-4.99, -1.91), (-2.06, -4.92), (1.94, -4.97), (4.93, -2.19), (4.95, 1.85), (2.11, 4.94), (-2.10, 4.70), (-5.05, 1.85))   # B1 to B8
BROKEN = {6: 2.9, 7: 3.55}                      # B7 and B8 stand to these heights; place and height worked out from two photographs
PORCH = ((-16.5, -11.5), (-16.35, -8.3), (-16.5, -5.32), (-16.5, -2.2), (-16.55, 1.68), (-16.2, 4.9), (-16.2, 7.9), (-16.2, 11.2))   # B11 to B18; B12, B13 and B15 as they stand today
STUMPS = {5: 1.0, 6: 1.0}
SHAFT, CAPITAL_TOP, PORCH_TOP, PLINTH = .30, 5.91, 5.53, .15
HALF, THICK = 11.60, .88
DOOR = (-.53, 1.78)                             # between the basalt jambs of the west door, as they stand in the photograph (z)
# West wall today, from the photograph: basalt from z to z, height; pale: jambs of the later, narrower door.
STANDING = ((-1.24, -.53, 2.0, 0), (-.53, .05, 2.10, 1), (1.25, 1.95, 2.0, 1), (1.95, 2.80, 1.95, 0), (2.80, 5.17, 1.30, 0), (5.17, 6.75, .78, 0))
ROW = .39                                       # only one row of blocks stands, the inner one; the outer half of the wall (THICK) is worked out
LOW = .45                                       # one row of blocks is all that is left of the south and north walls; the excavators still saw 2 to 2.4 m at the eastern corners
REST = .60                                      # height to which the round back walls of the eastern recesses still show
APSE, APSE_AT = 3.00, 8.0                       # radius, and distance of its centre from both axes
PILLAR = (7.46, -.2, .225, 2.03)                # the single pale shaft with a cross
# --- Not known: chosen so that the parts above fit together. ---
WALL_TOP, SLOPE, DRUM, PEAK = 7.40, .42, 12.60, 15.30
SPRING = 3.30
DRUM_THICK = .62

RECORDED = 2.70                                 # six courses of the west wall lay in order: two of basalt, four of limestone

BASALT, SILLS, LIMESTONE = (86, 82, 80), (87, 83, 81), (214, 200, 172)          # SILLS: basalt in rows, not columns
PLASTER = (226, 214, 190)
YELLOW, RED, WHITE, SLATE = (206, 184, 140), (178, 122, 98), (226, 216, 196), (98, 102, 110)       # stone tiles of the floor
BROWN, STRIP, PAVED = (150, 116, 88), (204, 202, 194), (208, 194, 168)
MARBLE, VEINED, GREYISH = (222, 220, 214), (208, 206, 202), (190, 190, 188)
GOLD, BLUE = (196, 160, 84), (60, 84, 112)      # loose glass tesserae were found; where they belonged is not known
CUT, GROUT = (120, 112, 98), (150, 138, 118)
IRON = (70, 64, 60)
PAVING = (188, 172, 146)
JAMB = (206, 186, 152)                          # yellowish blocks of the later door
CROSSED = (202, 199, 190)                       # the single pale shaft with a cross
JOINTS[LIMESTONE] = (176, 162, 136)
ROUGHNESS = {JAMB: .8, CROSSED: .7, BASALT: .55, SILLS: .55, LIMESTONE: .72, PLASTER: .74, YELLOW: .5, RED: .5, WHITE: .5, SLATE: .5, BROWN: .5, STRIP: .5, PAVED: .6, MARBLE: .38, VEINED: .38,
             GREYISH: .38, GOLD: .35, BLUE: .35, CUT: .9, GROUT: .9, IRON: .6, PAVING: .95, TILES: .85, TIMBER: .8, JOINTS[LIMESTONE]: .9}
D = math.sqrt(.5)
CHORD = 11.31                                   # line of the slanting walls, measured from the middle


def cap_evidence(mesh, start, height, level):
    """From this height up, everything added since start is at most this well known. Surfaces that cross the line are cut in two."""
    pieces = [(mesh.v[i], mesh.n[i], mesh.c[i], mesh.f[i]) for i in range(start, len(mesh.v))]
    first = len(mesh.v) and sum(len(v) for v in mesh.v[:start])
    del mesh.v[start:], mesh.n[start:], mesh.c[start:], mesh.f[start:]
    mesh.count = first
    for v, n, c, f in pieces:
        base, color, e = mesh.count, c[0, :3], c[0, 3]
        y = v[:, 1]
        if tuple(color) == JOINTS[LIMESTONE] or y.max() <= height + 1e-6 or y.min() >= height - 1e-6 or len(v) != 4:
            mesh.add(v, n, f - f.min(), color, e if (y.min() + y.max()) / 2 < height else min(e, level))
            continue
        for sign, grade in ((1, e), (-1, min(e, level))):
            out = []
            for p, q in zip(v, np.roll(v, -1, 0)):
                a, b = sign * (height - p[1]), sign * (height - q[1])
                if a >= 0:
                    out.append(p)
                if a * b < 0:
                    out.append(p + (q - p) * a / (a - b))
            if len(out) > 2:
                mesh.add(out, [n[0]] * len(out), [(0, i, i + 1) for i in range(1, len(out) - 1)], color, grade)


def under_roof(m):
    """Height of the lower roof, where m is the larger distance from the two axes."""
    return WALL_TOP + (HALF - m) * SLOPE


def ring(mesh, lod):
    for i, (x, z) in enumerate(RING):
        turn = math.atan2(z, x)
        slab(mesh, (x, z), .44, .44, 0, PLINTH, turn, BASALT, INFERRED if i in BROKEN else MEASURED)
        if i in BROKEN:                         # a plain shaft on a block: base mouldings and the rest are completed
            mesh.lathe(x, z, [(.0, SHAFT - .012), (BROKEN[i], SHAFT - .02), (BROKEN[i] + .001, 0)], BASALT, MEASURED, (24, 12)[lod])
        round_column(mesh, x, z, PLINTH, CAPITAL_TOP, SHAFT, lod, BASALT, INFERRED if i in BROKEN else MEASURED, turn)
    for (ax, az), (bx, bz), i in zip(RING, RING[1:] + RING[:1], range(8)):
        length = math.hypot(bx - ax, bz - az)
        along = np.array([bx - ax, 0, bz - az]) / length
        out = np.array([along[2], 0, -along[0]])
        if out @ np.array([ax + bx, 0, az + bz]) < 0:
            out = -out
        face = Face(np.array([ax, 0, az]) + out * DRUM_THICK / 2, along, out)
        half = length / 2 - SHAFT * 1.2
        light = around(length / 2, .95, 10.75, 12.0, rise=.47)
        grille(mesh, face, light, DRUM_THICK, IRON, HYPOTHETICAL, gap=.19, lod=lod)
        solid(mesh, face, -.13, length + .13, CAPITAL_TOP, DRUM - .16, DRUM_THICK, PLASTER,
              [hole(length / 2 - half, length / 2 + half, CAPITAL_TOP, CAPITAL_TOP + half, half), light], None, HYPOTHETICAL, lod=lod, cap=False, ends=True)
    # Upper roof: eight faces up to a point, as the excavators propose from the many roof tiles.
    corner = [(5.98 * math.cos(math.radians(22.5 + 45 * i)), 5.98 * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
    for (ax, az), (bx, bz) in zip(corner, corner[1:] + corner[:1]):
        roof_face(mesh, [(bx, DRUM - .05, bz), (ax, DRUM - .05, az), (0, PEAK, 0)], lod)


def outer_walls(mesh, lod):
    start = len(mesh.v)
    windows = lambda: [around(u, .9, 4.3, 5.9, rise=.45, evidence=HYPOTHETICAL) for u in (-3.6, 0, 3.6)]
    door = hole(*DOOR, 0, 3.50, evidence=HYPOTHETICAL)
    back = hole(-.4 - .875, -.4 + .875, 0, 2.70, evidence=HYPOTHETICAL)
    for face, stands, holes in ((south(HALF), LOW, windows()), (north(-HALF), ((-HALF, .02), (6.0, .02), (6.01, LOW), (HALF, LOW)), windows()),
                                (east(HALF), None, [back, *windows()]), (west(-HALF), None, [door])):      # today a grassy slope covers the east wall
        for a, b in ((-HALF, -5.3), (-5.3, 5.3), (5.3, HALF)):                  # behind the recesses the wall is hollowed out
            middle = a < 0 < b
            solid(mesh, face, a, b, 0, WALL_TOP - .16, THICK if middle else .55, LIMESTONE, holes if middle else (), stands, lod=lod, cap=False, inside=middle or stands is not None)
        if stands is not None:                  # ends of the low standing pieces, hidden while the rebuilt walls are shown
            for u, side, near, deep in ((-HALF, -1, 0, .55), (-5.3, -1, .55, THICK), (5.3, 1, .55, THICK), (HALF, 1, 0, .55)) if face.n[2] > 0 else ((6.0, -1, 0, .55), (HALF, 1, 0, .55)):
                q = ((u, 0, -near), (u, 0, -deep), (u, LOW, -deep), (u, LOW, -near))
                face.quad(mesh, q if side > 0 else q[::-1], LIMESTONE, MEASURED)
        for h in holes:
            if h['y0'] > 0:
                grille(mesh, face, h, THICK, IRON, HYPOTHETICAL, gap=.19, lod=lod)
            else:                               # threshold
                face.box(mesh, h['a'], h['b'], -.45 if face.n[0] < 0 else -.1, .02, -THICK, .06, SILLS, INFERRED, True)
        # Two rows of basalt at the foot, as in the piece of west wall that was found lying in order.
        gaps = [(h['a'], h['b']) for h in holes if h['y0'] == 0]
        edges = [-HALF, *(e for g in gaps for e in g), HALF]
        for a, b in zip(edges[::2], edges[1::2]):
            for y in (0, .45):
                face.box(mesh, a, b, y, y + .45, 0, .03, SILLS, INFERRED)
        for a, b in gaps:                       # basalt door frames
            top = 3.50 if face.n[0] < 0 else 2.70
            for u0, u1 in ((a - .28, a), (b, b + .28)):
                face.box(mesh, u0, u1, 0, top, 0, .05, SILLS, INFERRED)
            face.box(mesh, a - .28, b + .28, top, top + .40, 0, .06, SILLS, INFERRED)
        face.box(mesh, -HALF - .05, HALF + .05, WALL_TOP - .44, WALL_TOP - .18, 0, .12, LIMESTONE, HYPOTHETICAL)
    cap_evidence(mesh, start, RECORDED, HYPOTHETICAL)
    for a, b, high, pale in STANDING:
        if pale:
            mesh.box((-HALF + THICK - .06 - ROW, 0, a), (-HALF + THICK - .06, high, b), JAMB, MEASURED)
            mesh.box((-HALF + .10, 0, a), (-HALF + THICK - .06 - ROW, high, b), JAMB, INFERRED)
        else:
            # The rebuilt marble (3 cm thick) covers the inner face; the last 30 cm reach behind the south-west recess and end before its curve.
            for p, q, deep in ((a, min(b, 6.6), THICK + .012), (max(a, 6.6), b, THICK - .11)):
                if q > p:
                    mesh.box((-HALF + THICK - ROW, 0, p), (-HALF + deep, high, q), SILLS, MEASURED)
                    mesh.box((-HALF - .055, 0, p), (-HALF + THICK - ROW, high, q), SILLS, INFERRED)
    mesh.box((-HALF + .10, 2.0, 1.25), (-HALF + THICK - .06, 2.10, 1.78), JAMB, INFERRED)
    mesh.box((-HALF + .10, 2.10, DOOR[0]), (-HALF + THICK - .06, 2.48, DOOR[1]), SILLS, INFERRED)            # its lintel lies on the jambs today, pushed out of place
    mesh.box((-HALF + .16, 2.48, DOOR[0]), (-HALF + THICK - .12, 3.50, DOOR[1]), LIMESTONE, HYPOTHETICAL)
    # Inside: marble facing pieces and countless glass tesserae were found loose; their place on the walls is not known.
    inner, end = HALF - THICK, 5.30            # just past the corner with the slanting walls
    lights = [around(u, .9, 4.3, 5.9, rise=.45, evidence=HYPOTHETICAL) for u in (-3.6, 0, 3.6)]
    for face, holes in ((Face((0, 0, inner), (1, 0, 0), (0, 0, -1)), lights), (Face((0, 0, -inner), (1, 0, 0), (0, 0, 1)), lights),
                        (Face((inner, 0, 0), (0, 0, 1), (-1, 0, 0)), [back, *lights]), (Face((-inner, 0, 0), (0, 0, 1), (1, 0, 0)), [door])):
        face = Face(face.o + face.n * .004, face.a, face.n)
        solid(mesh, face, -end, end, 2.0, under_roof(inner) - .16, .02, PLASTER, [{**h, 'y0': max(h['y0'], 2.0)} for h in holes if h['y1'] > 2.0], None, HYPOTHETICAL, lod=lod,
              cap=False, inside=False)
        revetment(mesh, face, -end, end, 0, 2.02, (MARBLE, VEINED, GREYISH), HYPOTHETICAL, [h for h in holes if h['y0'] == 0], lod=lod)


def corner_room(lod, found, k):
    """Slanting wall with a round recess. Built at the origin: the recess goes towards +X, +Z is to the right of someone looking into it."""
    part = Mesh()
    rest, n = INFERRED, (24, 10)[lod]
    top = lambda u: under_roof(APSE_AT + abs(u) * D) - .16
    mouth = hole(-APSE, APSE, 0, SPRING + APSE, APSE)
    start = len(part.v)
    solid(part, west(0), -3.90, 3.90, LOW if found else 0, top, .02, PLASTER, [{**mouth, 'y0': LOW if found else 0}], None, INFERRED, lod=lod, cap=False, inside=False)
    if found:                                   # what is left of the two wall ends beside the recess
        for a, b in ((-3.86, -APSE), (APSE, 3.86)):
            solid(part, west(0), a, b, 0, LOW, .50, LIMESTONE, (), None, MEASURED, lod=lod, ends=True)
    cap_evidence(part, start, 1.0, HYPOTHETICAL)
    for v, c in zip(part.v[start:], part.c[start:]):                          # beside the low round wall the edge of the opening is stone, not plaster
        if v[:, 1].max() < 1.01 and (np.abs(np.abs(v[:, 2]) - APSE) < .001).all():
            c[:, :3] = LIMESTONE
    for a, b in ((-3.90, -APSE), (APSE, 3.90)):
        revetment(part, Face((-.002, 0, 0), (0, 0, 1), (-1, 0, 0)), a, b, 0, 2.02, (MARBLE, VEINED, GREYISH), HYPOTHETICAL, lod=lod)
    angle = np.linspace(-math.pi / 2, math.pi / 2, n + 1)
    at = lambda a, y: (APSE * math.cos(a), y, APSE * math.sin(a))
    around_ = lambda a: (-math.cos(a), 0, -math.sin(a))
    for a, b in zip(angle, angle[1:]):
        if found:                               # back and top of the standing piece, hidden inside the rebuilt corner
            p, q = ((3.45 * math.cos(k), 3.45 * math.sin(k)) for k in (a, b))
            part.quad((q[0], 0, q[1]), (p[0], 0, p[1]), (p[0], REST, p[1]), (q[0], REST, q[1]), LIMESTONE, MEASURED)
            part.quad(at(a, REST), at(b, REST), (q[0], REST, q[1]), (p[0], REST, p[1]), LIMESTONE, MEASURED)
        for y0, y1, e, color in ((0, REST, MEASURED if found else rest, LIMESTONE), (REST, 1.0, rest, LIMESTONE), (1.0, SPRING - .55, HYPOTHETICAL, PLASTER), (SPRING - .55, SPRING - .47, HYPOTHETICAL, BLUE),
                                 (SPRING - .47, SPRING - .08, HYPOTHETICAL, GOLD), (SPRING - .08, SPRING, HYPOTHETICAL, BLUE)):
            part.add([at(a, y0), at(b, y0), at(b, y1), at(a, y1)], [around_(a), around_(b), around_(b), around_(a)], [(0, 1, 2), (0, 2, 3)], color, e)
    rise = np.linspace(0, math.pi / 2, (10, 5)[lod])
    dome = lambda a, t: (APSE * math.cos(t) * math.cos(a), SPRING + APSE * math.sin(t), APSE * math.cos(t) * math.sin(a))
    for a, b in zip(angle, angle[1:]):
        for s, t in zip(rise, rise[1:]):
            p = [dome(a, s), dome(b, s), dome(b, t), dome(a, t)]
            part.add(p, [np.array([0, SPRING, 0]) - q for q in p], [(0, 1, 2), (0, 2, 3)], PLASTER, HYPOTHETICAL)
    if found:
        recess(part, lod, k == 0)
    return part


def recess(part, lod, southern):
    """What stood in the two eastern recesses. Origin: middle of the opening, +X into the recess."""
    box = lambda x, z, w, d, y0, y1, color, e: slab(part, (x, z), w / 2, d / 2, y0, y1, 0, color, e)
    box(-.52, 0, .46, 6.3, 0, .05, LIMESTONE, MEASURED)                       # step
    if southern:
        box(-.15, 0, .28, 6.0, 0, .30, LIMESTONE, INFERRED)                   # sill with slots for the screens
        for a, b in zip(np.linspace(-2.9, 2.9, 6), np.linspace(-2.9, 2.9, 6)[1:]):
            if abs(a + b) > .1:                                               # way in: its place is not known
                box(-.15, (a + b) / 2, .08, b - a - .14, .30, 1.25, MARBLE, INFERRED)
        for z in np.linspace(-2.9, 2.9, 6):
            box(-.15, z, .15, .15, .30, 1.35, MARBLE, INFERRED)
        part.lathe(2.55, 0, [(.0, .20), (.08, .20), (.081, .16), (.66, .16), (.661, .20), (.74, .20), (.741, 0)], BASALT, INFERRED, 6)
    else:
        for a, b, e in ((-3.0, -.45, INFERRED), (.45, 3.0, INFERRED)):        # row of blocks, part of a partition
            box(-.17, (a + b) / 2, .30, b - a, .05, .69, LIMESTONE, e)
        box(2.35, 0, .59, 1.12, 0, .59, BASALT, INFERRED)                     # reliquary in the shape of a sarcophagus
        box(2.35, 0, .66, 1.20, .59, .70, BASALT, HYPOTHETICAL)
        for w, h, y in ((.05, .36, .30), (.24, .05, .36)):                    # part of a plaster cross was left on its front
            box(2.05, 0, .02, w, y - h / 2, y + h / 2, PLASTER, INFERRED)
        for z, w, long in ((-.42, .52, 1.72), (.42, .60, 1.74)):              # cover slabs of two graves; how they lay is not published
            box(1.0, z, long, w, 0, .012, LIMESTONE, INFERRED)


def lower_roof(mesh, lod):
    """Four lean-to roofs over the walkway and the corner rooms."""
    out, inner = HALF + .35, 5.12            # the roof runs into the wall above the ring
    y = lambda d: WALL_TOP + .02 + (HALF - d) * SLOPE
    for k in range(4):
        part = Mesh()
        roof_face(part, [(-out, y(out), out), (out, y(out), out), (inner, y(inner), inner), (-inner, y(inner), inner)], lod)
        tip = inner / (1 + math.tan(math.radians(22.5)))      # where the ring's slanting sides cut the ridge
        near = inner * math.tan(math.radians(22.5))
        for s in (1, -1):
            q = [(near * s, y(inner), inner), (inner * s, y(inner), inner), (inner * .7071 * s, y(inner * .7071), inner * .7071)]
            roof_face(part, q if s > 0 else q[::-1], lod, ribs=False)
        turned(mesh, part, 90 * k)
    assert tip > 0


def porch(mesh, lod):
    for i, (x, z) in enumerate(PORCH):
        slab(mesh, (x, z), .44, .44, 0, .20, 0, BASALT, MEASURED)
        round_column(mesh, x, z, .20, PORCH_TOP, SHAFT, lod, BASALT, MEASURED, 0, (STUMPS[i], INFERRED) if i in STUMPS else None)
    mesh.box((-16.85, -.45, -14.2), (-15.98, .05, 9.5), SILLS, MEASURED)      # the row of blocks that carries the columns
    mesh.box((-16.85, -.45, 9.5), (-15.98, .05, 11.7), SILLS, INFERRED)
    mesh.quad((-15.98, -.45, HALF), (-HALF, -.45, HALF), (-HALF, -.45, -HALF), (-15.98, -.45, -HALF), LIMESTONE, INFERRED)
    mesh.box((-HALF - .03, -.45, -HALF), (-HALF + .1, .0, HALF), SILLS, INFERRED)   # foot of the west wall below the church floor
    mesh.box((-12.15, -.45, -2.2), (-HALF, -.22, 1.6), LIMESTONE, HYPOTHETICAL)
    mesh.box((-16.62, PORCH_TOP, -12.0), (-16.06, 6.05, 11.75), TIMBER, HYPOTHETICAL)
    roof_face(mesh, [(-17.0, 6.02, -HALF - .5), (-17.0, 6.02, HALF + .4), (-HALF, 7.28, HALF + .4), (-HALF, 7.28, -HALF - .5)], lod)
    for z, way in ((HALF + .4, 1), (-HALF - .5, -1)):                          # ends of the roof
        q = [(-17.0, 5.89, z), (-HALF, 7.15, z), (-HALF, 7.28, z), (-17.0, 6.02, z)]
        mesh.quad(*q[::way], TIMBER, HYPOTHETICAL)
    mesh.quad((-HALF, 7.15, HALF + .4), (-HALF, 7.15, -HALF - .5), (-HALF, 7.28, -HALF - .5), (-HALF, 7.28, HALF + .4), TIMBER, HYPOTHETICAL)


def fittings(mesh, lod):
    """Small stepped apse, pale pillar, low walls and stone screens."""
    # Half-round structure of masonry that bulges to the east, open to the west. Levels on the plan along its open side: 51, 31, 0, 30, 54 cm.
    n = (24, 10)[lod]
    x0, z0, deep = 4.62, -.17, 2.62 / 1.75
    angle = np.linspace(-math.pi / 2, math.pi / 2, n + 1)
    at = lambda a, r, y: (x0 + r * deep * math.cos(a), y, z0 + r * math.sin(a))
    for a, b in zip(angle, angle[1:]):
        for inner, outer, low, high, color, e in ((0, .32, 0, .012, STRIP, INFERRED), (.32, .92, 0, .30, MARBLE, INFERRED), (.92, 1.75, .30, .54, MARBLE, INFERRED)):
            top = [at(a, inner, high), at(b, inner, high), at(b, outer, high), at(a, outer, high)]
            mesh.quad(*top, color, e) if inner else mesh.triangle(top[0], top[2], top[3], color, e)
            if inner:
                mesh.quad(at(a, inner, low), at(b, inner, low), at(b, inner, high), at(a, inner, high), color, e)
        for low, high, e in ((0, .25, MEASURED), (.25, .54, INFERRED)):       # only rough blocks of its lowest row lie there now
            mesh.quad(at(b, 1.75, low), at(a, 1.75, low), at(a, 1.75, high), at(b, 1.75, high), LIMESTONE, e)
    for s in (-1, 1):
        for r0, r1, high in ((.32, .92, .30), (.92, 1.75, .54)):
            k = [(x0, 0, z0 + s * r0), (x0, 0, z0 + s * r1), (x0, high, z0 + s * r1), (x0, high, z0 + s * r0)]
            mesh.quad(*(k if s > 0 else k[::-1]), MARBLE, INFERRED)
    x, z, r, h = PILLAR
    mesh.lathe(x, z, [(0, r), (h - .03, r * .97), (h, r * .90), (h + .001, 0)], CROSSED, MEASURED, (24, 12)[lod])
    face = Face((x + r + .004, 0, z), (0, 0, 1), (1, 0, 0))                    # the cross is cut into the stone; on which side is not published
    face.box(mesh, -.015, .015, 1.36, 1.66, -.03, 0, CUT, INFERRED)
    face.box(mesh, -.09, .09, 1.53, 1.56, -.03, 0, CUT, INFERRED)
    for i in range(8):
        (ax, az), (bx, bz) = RING[i], RING[(i + 1) % 8]
        length, turn = math.hypot(bx - ax, bz - az), math.atan2(bz - az, bx - ax)
        put = lambda s0, s1, off, wide, y0, y1, color, e: slab(mesh, (ax + (bx - ax) * (s0 + s1) / 2 / length + math.sin(turn) * off, az + (bz - az) * (s0 + s1) / 2 / length - math.cos(turn) * off),
                                                              (s1 - s0) / 2, wide / 2, y0, y1, turn, color, e)
        if i != 3:                              # row of basalt stones .80 m wide and .04 m high; lost between B6 and B1
            put(.2, length - .2, 0, .80, -.02, .04, SILLS, MEASURED if i in (0, 1, 2, 4) else INFERRED)
        if i in (2, 4):                         # low walls
            put(.55, length - .55, .36, .94, .0, .20, LIMESTONE, MEASURED)
            put(.55, length - .55, .36, .94, .20, .90, LIMESTONE, HYPOTHETICAL)
        elif i != 3:                            # marble screens in the grooves of the bases
            gap = .255 if i == 1 else 0         # way in from the north, 0.51 m wide
            for s0, s1 in ((.38, length / 2 - gap), (length / 2 + gap, length - .38)):
                put(s0, s1 - .07, 0, .08, .04, 1.0, MARBLE, INFERRED)
                if not lod:
                    put(s0 + .12, s1 - .19, 0, .104, .20, .88, VEINED, HYPOTHETICAL)
            for s in ((length / 2 - gap - .07, length / 2 + gap + .07) if gap else (length / 2,)):
                put(s - .08, s + .08, 0, .16, .04, 1.10, MARBLE, INFERRED)


# --- Floor: fields of stone tiles, read off the excavators' plan. ---

def clip(points, *lines):
    """Keeps the part of a convex outline where a*x + b*z <= c for every line."""
    for a, b, c in lines:
        out = []
        for p, q in zip(points, points[1:] + points[:1]):
            s, t = c - a * p[0] - b * p[1], c - a * q[0] - b * q[1]
            if s >= 0:
                out.append(p)
            if s * t < 0:
                k = s / (s - t)
                out.append((p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k))
        points = out
        if len(points) < 3:
            return []
    return points


def lines_of(outline):
    """The edges of a convex outline, for clip()."""
    p = np.asarray(outline, float)
    c = p.mean(0)
    out = []
    for a, b in zip(p, np.roll(p, -1, 0)):
        n = np.array([b[1] - a[1], a[0] - b[0]])
        if np.linalg.norm(n) < 1e-6:
            continue
        n = n if n @ (c - a) < 0 else -n
        out.append((n[0], n[1], n @ a))
    return out


def tiles(mesh, outline, pattern, colors, turn, found=INFERRED, seen=None, scale=1.0):
    """Fills a convex field with a pattern. turn: direction of the rows in degrees. found: evidence, or MEASURED where seen(x, z) says so."""
    if len(outline) < 3:
        return
    edge = lines_of(outline)
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    p = np.asarray(outline, float)
    o = p.mean(0)
    q = (p - o) @ np.array([[c, -s], [s, c]])
    size = {'cubes': .28, 'octagons': .27, 'net': .24, 'spots': .27, 'slabs': .52, 'grid': .21, 'paved': .85}[pattern] * scale
    level = lambda x, z: MEASURED if seen and seen(x, z) else found

    def put(local, color, lift):
        w = [(o[0] + a * c - b * s, o[1] + a * s + b * c) for a, b in local]
        w = clip(w, *edge)
        if len(w) > 2:
            m = np.mean(w, 0)
            shape(mesh, w, lift, color, level(*m))
    rect = lambda a, b, w, d: [(a, b), (a + w, b), (a + w, b + d), (a, b + d)]
    one, two, three = colors
    shape(mesh, outline, .003, three if pattern == 'net' else GROUT, found)
    if pattern == 'cubes':                      # box pattern: one square and two slanting faces
        a, b, e = np.array([size, 0]), np.array([.06, .19]) * scale, np.array([0, size])
        u, v = a + b, b + e
        reach = int(max(np.ptp(q[:, 0]), np.ptp(q[:, 1])) / size) + 2
        for i in range(-reach, reach):
            for j in range(-reach, reach):
                r = u * i + v * j
                if not (q[:, 0].min() - .6 * scale < r[0] < q[:, 0].max() + .1 and q[:, 1].min() - .8 * scale < r[1] < q[:, 1].max() + .1):
                    continue
                put([r + b, r + b + a, r + b + a + e, r + b + e], one, .006)
                put([r, r + a, r + a + b, r + b], two, .006)
                put([r, r + b, r + b + e, r + e], three, .006)
        return
    for i in range(math.floor(q[:, 0].min() / size) - 1, math.ceil(q[:, 0].max() / size) + 1):
        for j in range(math.floor(q[:, 1].min() / size) - 1, math.ceil(q[:, 1].max() / size) + 1):
            x, z, g = i * size, j * size, .006
            if pattern == 'octagons':
                k, h, m = size * .28, size / 2, size / 2 - .004
                put([(x + h + m * a, z + h + m * b) for a, b in ((-.44, -1), (.44, -1), (1, -.44), (1, .44), (.44, 1), (-.44, 1), (-1, .44), (-1, -.44))], one, .006)
                put([(x - k + g, z), (x, z - k + g), (x + k - g, z), (x, z + k - g)], two, .006)
            elif pattern == 'net':              # squares between narrow strips with little squares at the crossings
                k = size * .74
                put(rect(x, z, k, k), one, .006)
                put(rect(x + k + g, z + k + g, size - k - 2 * g, size - k - 2 * g), two, .006)
            elif pattern == 'spots':            # squares, every other one with a smaller square set on its point
                put(rect(x, z, size - g, size - g), one, .006)
                if (i + j) % 2:
                    m = size / 2
                    put([(x + m, z + .01), (x + size - .016, z + m), (x + m, z + size - .016), (x + .01, z + m)], two if i % 2 else three, .0085)
            elif pattern == 'slabs':            # larger squares framed by oblong slabs
                k = size * .62
                put(rect(x, z, k, k), one, .006)
                put(rect(x + k + g, z, size - k - 2 * g, k), three, .006)
                put(rect(x, z + k + g, k, size - k - 2 * g), three, .006)
                put(rect(x + k + g, z + k + g, size - k - 2 * g, size - k - 2 * g), two, .006)
            elif pattern == 'grid':
                put(rect(x, z, size - g, size - g), (one, two)[(i + j) % 2], .006)
            elif pattern == 'paved':
                h = size * .62
                put(rect(x + (j % 2) * size / 2, j * h, size - .012, h - .012), (one, two, three)[(i * 2 + j * 5) % 3], .006)


def inside(*polygons):
    """Is a point in one of the areas where tiles are drawn on the plan? Convex outlines (x, z)."""
    edges = [lines_of(p) for p in polygons]
    return lambda x, z: any(all(a * x + b * z <= c for a, b, c in e) for e in edges)


def on_plan(*points):
    """Pixels of the plan (width 1964) in metres, fitted on eight column bases to 0.07 m."""
    return [(.00023 * x + .0174438 * y - 19.0742, -.0173907 * x + .0001688 * y + 15.4716) for x, y in points]


# Areas where the plan shows the tiles still lying.
LYING = {
    'west octagons': inside(on_plan((1015, 480), (1190, 480), (1190, 600), (1060, 730), (1020, 730)), on_plan((580, 560), (625, 510), (745, 520), (765, 610), (760, 720), (690, 720), (600, 620))),
    'west middle': inside(on_plan((845, 495), (985, 495), (985, 545), (845, 545)), on_plan((945, 540), (990, 540), (990, 760), (925, 670)), on_plan((865, 670), (900, 670), (925, 760), (890, 760))),
    'north-west': inside(on_plan((1210, 725), (1290, 610), (1370, 725), (1330, 850)), on_plan((1240, 890), (1330, 890), (1330, 945), (1240, 945)), on_plan((1365, 780), (1520, 780), (1500, 900), (1380, 910))),
    'south-west': inside(on_plan((625, 700), (700, 700), (700, 770), (640, 770)), on_plan((365, 780), (400, 780), (400, 910), (365, 910))),
    'north flank': inside(on_plan((1255, 1240), (1300, 1200), (1440, 1190), (1465, 1390), (1420, 1405))),
    'south flank': inside(on_plan((300, 1290), (420, 1225), (580, 1225), (390, 1430), (330, 1380))),
    'north inner': inside(on_plan((1045, 1385), (1070, 1385), (1255, 1590), (1180, 1670), (1050, 1470)), on_plan((1050, 1600), (1200, 1620), (1200, 1670), (1050, 1670))),
    'south inner': inside(on_plan((590, 1600), (640, 1530), (700, 1460), (800, 1470), (800, 1650), (640, 1660))),
    'cubes': inside(on_plan((1222, 1238), (1412, 1419), (1267, 1564), (1086, 1388)), on_plan((560, 1267), (640, 1330), (690, 1470), (640, 1480), (540, 1480), (560, 1590), (399, 1449))),
    'behind': inside(on_plan((810, 1520), (905, 1520), (905, 1670), (810, 1670)), on_plan((930, 1520), (1010, 1520), (1035, 1600), (1020, 1670), (930, 1670))),
    'south': inside(on_plan((465, 850), (500, 850), (500, 940), (465, 940)), on_plan((385, 980), (590, 1000), (590, 1215), (365, 1215))),
    'ring': inside(on_plan((1075, 1190), (1105, 1190), (1105, 1240), (1075, 1240)), on_plan((760, 1265), (795, 1265), (795, 1320), (760, 1320))),
    'south recess': inside(on_plan((310, 1510), (430, 1580), (530, 1690), (420, 1690), (300, 1600))),
    'north recess': inside(on_plan((1270, 1630), (1340, 1590), (1440, 1640), (1420, 1665), (1300, 1665))),
}


def floor(mesh, lod):
    """Fields of tiles between pale strips. Measured where the plan shows them lying, completed elsewhere from the matching field."""
    limit = HALF - THICK - .02
    room = [(-limit, -limit), (limit, -limit), (limit, limit), (-limit, limit)]
    shape(mesh, room, 0, PAVED, INFERRED)
    lay = lambda *a: tiles(mesh, *a, scale=(1.0, 2.6)[lod])                    # the simple version has the same patterns with larger tiles
    warm, cube, net, spot = (YELLOW, RED, WHITE), (WHITE, YELLOW, RED), (WHITE, RED, YELLOW), (WHITE, YELLOW, RED)
    for sx in (-1, 1):
        for sz in (-1, 1):
            e, t = (sx * D, sz * D), (sx * D, -sz * D)                         # outwards along the diagonal; towards the east-west axis
            out = lambda k: (*e, k)
            beyond = lambda k: (-e[0], -e[1], -k)
            less, more = lambda k: (*t, k), lambda k: (-t[0], -t[1], -k)
            turn = -45 * sx * sz
            tip = 10.52
            panel = clip(room, out(tip), beyond(6.02), less(1.72), more(-1.92))
            if sx > 0:
                lay(panel, 'cubes', cube, 0, INFERRED, LYING['cubes'])
            else:
                lay(panel, 'spots', spot, 0, INFERRED, LYING['north-west' if sz < 0 else 'south-west'])
            inner = clip(room, out(tip), more(1.98), (0, -sz, -2.08), (-sx, 0, -7.45 if sx > 0 else -5.75))
            outer = clip(room, out(tip), less(-2.18), (-sx, 0, -2.12), (0, -sz, -5.75), (0, sz, 10.55))
            if sx < 0:
                lay(inner, 'octagons', warm, 0, INFERRED, LYING['west octagons'])
                lay(outer, 'slabs', net, 0, INFERRED, LYING['north-west' if sz < 0 else 'south-west'])
            elif sz < 0:
                lay(inner, 'net', net, 45, INFERRED, LYING['north inner'])
                lay(outer, 'octagons', warm, 45, INFERRED, LYING['north flank'])
            else:
                lay(inner, 'octagons', warm, 45, INFERRED, LYING['south inner'])
                lay(outer, 'net', net, 45, INFERRED, LYING['south flank'])
            for a, b in ((-2.18, -1.92), (1.72, 1.98)):
                shape(mesh, clip(room, out(tip), beyond(6.02), less(b), more(a)), .006, STRIP, MEASURED if sx > 0 else INFERRED)
            shape(mesh, clip(room, out(6.02), beyond(5.78), less(1.98), more(-2.18)), .006, STRIP, MEASURED if sx > 0 else INFERRED)
    rect = lambda x0, x1, z0, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    lay(rect(7.80, 10.35, -2.06, -.42), 'spots', spot, 45, INFERRED, LYING['behind'])
    lay(rect(7.80, 10.35, -.15, 1.70), 'spots', spot, 45, INFERRED, LYING['behind'])
    for r in (rect(7.80, 10.35, -.40, -.17), rect(7.80, 10.35, 1.72, 1.98), rect(10.37, 10.60, -2.06, 1.98)):
        shape(mesh, r, .006, STRIP, MEASURED)
    lay(rect(-10.45, -5.85, -1.80, 1.80), 'spots', spot, 45, INFERRED, LYING['west middle'])
    for z in (-1.94, 1.94):
        shape(mesh, rect(-10.45, -5.85, z - .12, z + .12), .006, STRIP, INFERRED)
    lay(rect(-2.0, 2.0, 5.75, 10.5), 'slabs', net, 0, INFERRED, LYING['south'])
    # Round panel on the north side: rings of tapering tiles, 4 m across.
    cx, cz = -.15, -8.10
    lay(rect(-2.0, 1.95, -10.2, -6.0), 'slabs', net, 0, INFERRED)
    shape(mesh, [(cx + 2.06 * math.cos(k), cz + 2.06 * math.sin(k)) for k in np.linspace(0, 2 * math.pi, 48, endpoint=False)], .010, PAVED, INFERRED)
    radii = (.44, .55, .66, .76, .94, 1.15, 1.35, 1.56, 1.80, 2.02)
    for i, (r0, r1) in enumerate(zip(radii, radii[1:])):
        for k in range(0, 32, 1 + lod):
            a, b = 2 * math.pi * (k + .04) / 32, 2 * math.pi * (k + .96 + lod) / 32
            m = math.degrees((a + b) / 2)                                      # 0 is east; the plan shows gaps to the west and south-east
            lost = (150 < m < 215 or 45 < m < 85 or i == 8 and 85 <= m < 150) if i > 3 else 20 < m < 130
            shape(mesh, [(cx + r * math.cos(k_), cz + r * math.sin(k_)) for k_, r in ((a, r0 + .008), (a, r1 - .008), (b, r1 - .008), (b, r0 + .008))],
                  .013, (WHITE, YELLOW, RED)[(i + (k % 2 if i in (2, 5, 7) else 0)) % 3], INFERRED if lost else MEASURED)
    shape(mesh, [(cx + .42 * math.cos(k), cz + .42 * math.sin(k)) for k in np.linspace(0, 2 * math.pi, 24, endpoint=False)], .013, YELLOW, HYPOTHETICAL)
    # Inside the ring: plain paving in the west, squares and oblong tiles in the east.
    ring_ = [(x * .915, z * .915) for x, z in ((-4.93, -2.04), (-2.04, -4.93), (2.04, -4.93), (4.93, -2.04), (4.93, 2.04), (2.04, 4.93), (-2.04, 4.93), (-4.93, 2.04))]
    lay(clip(ring_, (1, 0, 0)), 'paved', (PAVED, WHITE, YELLOW), 0, INFERRED)
    lay(clip(ring_, (-1, 0, 0)), 'slabs', net, 0, INFERRED, LYING['ring'])
    shape(mesh, rect(2.10, 3.72, -.43, .09), .016, STRIP, INFERRED)            # over the grave on the axis
    for z in (-.60, .26):                                                      # the two rows of stones that line it
        shape(mesh, rect(2.05, 3.77, z - .13, z + .13), .012, LIMESTONE, MEASURED)
    for sz in (-1, 1):                          # western recesses: completed by symmetry, their paving is not known
        c = np.array([-D, sz * D]) * CHORD
        shape(mesh, [(c[0] - 3.01 * math.cos(k), c[1] + 3.01 * math.sin(k)) for k in np.linspace(-math.pi / 2, math.pi / 2, 25) + sz * math.pi / 4], .002, PAVED, INFERRED)
    for sz, colors, name in ((1, (WHITE, BROWN, WHITE), 'south recess'), (-1, (YELLOW, RED, SLATE), 'north recess')):
        c = np.array([D, sz * D]) * CHORD
        half = [(c[0] + 2.96 * math.cos(k), c[1] + 2.96 * math.sin(k)) for k in np.linspace(-math.pi / 2, math.pi / 2, 17) + sz * math.pi / 4]
        shape(mesh, half, .002, PAVED, INFERRED)
        lay(half, 'grid' if sz > 0 else 'spots', colors, 0, INFERRED, LYING[name])


def build(lod):
    mesh = Mesh()
    ring(mesh, lod)
    outer_walls(mesh, lod)
    for k in range(4):                          # the two eastern recesses were found; the western ones are completed by symmetry
        angle = 45 + 90 * k
        part = corner_room(lod, k in (0, 3), 0 if k == 3 else 1)
        a = math.radians(angle)
        turned(mesh, part, angle, (APSE_AT * math.sqrt(2) * math.cos(a), 0, -APSE_AT * math.sqrt(2) * math.sin(a)))
    lower_roof(mesh, lod)
    porch(mesh, lod)
    fittings(mesh, lod)
    floor(mesh, lod)
    skirt(mesh, -HALF, HALF, -HALF, HALF, BASALT)
    ground(mesh, (-16.9, HALF, -HALF, HALF), (-34, 30, -30, 32), -.05, PAVING)
    return finish(mesh, lod, ROUGHNESS, (1.9, 3.4))


def check(v, n, c, f):
    real = v[c[:, 3] == MEASURED]
    for i, (x, z) in enumerate(RING):
        shaft = real[(np.hypot(real[:, 0] - x, real[:, 2] - z) < .40) & (real[:, 1] > .6) & (real[:, 1] < 5.0)]
        assert abs((shaft[:, 0].max() + shaft[:, 0].min()) / 2 - x) < .01 and abs((shaft[:, 2].max() + shaft[:, 2].min()) / 2 - z) < .01
    assert abs(v[c[:, 3] >= HYPOTHETICAL][:, 1].max() - PEAK) < .1


if __name__ == '__main__':
    save(OUT, build, check, 'Octagonal church of Gadara', Path(__file__).name)
