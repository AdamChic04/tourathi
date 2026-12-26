"""Build assets/ar/madaba-umm-ar-rasas-st-stephen/model.glb: the church of St Stephen at Umm ar-Rasas in the 8th century.

Plan: measured from the excavators' plan with its scale bar (Piccirillo and Attiyat 1986). Heights of the remains: worked out from
one free photograph. Everything above about 3 m is lost. Numbers and sources: docs/ar/research/amman-umm-ar-rasas-st-stephen.md
Usage: python tools/ar/build_madaba_umm_ar_rasas_st_stephen.py
"""
from pathlib import Path
import math

import numpy as np

from basilica import nave_roof, screen, side, slope, table
from church import (CONTEXT, HYPOTHETICAL, INFERRED, JOINTS, MEASURED, PLATFORM, TILES, TIMBER, Mesh, apse, arcade, around, box, east, finish, floor, gable_end, ground,
                    hole, north, place, save, skirt, solid, south, west)

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'madaba-umm-ar-rasas-st-stephen'

# +X runs along the nave towards the apse, +Z is south; 0 is the inner face of the west wall on the middle line.
PIERS, ROW, PIER = (6.25, 12.0), 3.24, .66
OUT_W, MOUTH, OUT_E = -1.0, 17.15, 20.9
NORTH, SOUTH = (6.45, .75), (6.70, .85)                 # outside of the aisle walls and their thickness
HALF_W, APSE_R = .80, 2.6
STEP, SCREEN, LIFT, EDGE = 13.1, 13.7, .36, -2.9        # the raised part covers the nave and the south aisle
# Tops of the aisle walls that still stand, (x, height). Read from two photographs of 2013 (route C 2812 and D 2813), partly through the glass
# of the walkways. North wall west of x = 8.7: its top is in no picture, so only the 1 m that the excavators give as least height is called standing.
STANDS_N = ((OUT_W, 1.0), (8.7, 1.0), (9.2, 1.5), (9.6, 2.0), (11.0, 2.15), (11.5, 2.0), (12.2, 1.75), (13.0, 1.65), (14.0, 1.3), (15.0, 1.2), (16.0, 1.4),
            (17.0, 1.5), (18.0, 1.6), (OUT_E, 1.75))
STANDS_S = ((OUT_W, 1.5), (5.0, 1.5), (6.9, 1.45), (7.4, 1.15), (8.2, 1.15), (8.9, 1.25), (10.0, 1.4), (10.8, 1.1), (11.8, 1.35), (13.0, 1.4), (14.0, 1.5), (15.0, 1.85),
            (16.0, 2.05), (17.0, 2.3), (18.0, 2.45), (OUT_E, 2.55))
SPRING = 2.55                                           # from the twin churches in the fort: round arches on square piers
# --- Not known: chosen so that the parts above fit together. ---
LOW, HIGH, NAVE, RIDGE, APSE_SPRING = 4.7, 6.4, 8.3, 10.3, 3.3

STONE, PLASTER, PIERS_STONE = (214, 194, 162), (232, 224, 206), (220, 200, 166)
PAVING, SLAB = (190, 176, 148), (206, 196, 176)
WHITE, RED, BLACK, BLUE, OCHRE = (226, 216, 194), (160, 84, 68), (78, 72, 74), (110, 124, 142), (200, 158, 96)
GROUND = (188, 168, 130)
JOINTS[STONE] = (172, 150, 118)
JOINTS[PIERS_STONE] = (178, 156, 122)
ROUGHNESS = {STONE: .84, PLASTER: .74, PIERS_STONE: .8, PAVING: .8, SLAB: .55, WHITE: .5, RED: .5, BLACK: .5, BLUE: .5, OCHRE: .5, GROUND: .96, TILES: .85, TIMBER: .8,
             JOINTS[STONE]: .9, JOINTS[PIERS_STONE]: .9}
INNER = ROW + PIER / 2


def nave(mesh, lod):
    h = PIER / 2
    lights = [around(x, .8, 6.75, 7.75, rise=.4) for x in (1.9, 5.0, 8.1, 11.2, 14.3)]
    for s in (-1, 1):
        for x0, x1, stands in ((0, HALF_W, 1.9), *((x - h, x + h, ((.3 if s < 0 else .5) if x > 10 else (0 if s < 0 else .1))) for x in PIERS)):
            if stands:                                  # the north-west pier is gone: only its pit is left in the floor
                box(mesh, x0, x1, 0, stands, s * ROW - h, s * ROW + h, PIERS_STONE, MEASURED)
            box(mesh, x0, x1, stands, SPRING - .24, s * ROW - h, s * ROW + h, PIERS_STONE, INFERRED)
            for y0, y1, o in ((SPRING - .24, SPRING - .12, .05), (SPRING - .12, SPRING, .10)):      # the churches in the fort have simple sloping heads
                box(mesh, x0 - o * (x0 > 0), x1 + o, y0, y1, s * ROW - h - o, s * ROW + h + o, PIERS_STONE, INFERRED)
        arcade(mesh, HALF_W, MOUTH, PIERS, s * ROW, PIER, SPRING, SPRING + 2.5, NAVE - .10, h / 1.05, lod, PLASTER, None, HYPOTHETICAL, lights)
        box(mesh, 0, HALF_W, SPRING, NAVE - .10, s * ROW - h, s * ROW + h, PLASTER, HYPOTHETICAL)       # wall above the half pier at the west end
        solid(mesh, (south if s > 0 else north)(s * (INNER + .02)), OUT_W, OUT_E, HIGH - .2, NAVE - .10, .018, STONE, lights, None, HYPOTHETICAL, ends=True, lod=lod, inside=False, cap=False, courses=.45)
    nave_roof(mesh, lod, OUT_W, OUT_E, INNER, ROW, NAVE, RIDGE)


def west_front(mesh, lod, windows):
    """West wall. Its north end is open: the plan of 1986 marks an entrance over the whole width of the aisle, and a photograph shows it."""
    e, x, thick = HYPOTHETICAL, OUT_W, 1.0
    door = around(-.35, .93, 0, 2.1, evidence=MEASURED)
    way = around(-(INNER + 5.7) / 2, 5.7 - INNER, 0, 2.6, rise=.6, evidence=INFERRED)
    for w in (door, way):
        box(mesh, x - .03, x + thick, -.05, .034, w['a'], w['b'], STONE, MEASURED)
    gable_end(mesh, x, -1, 0, INNER, NAVE, RIDGE - .15, thick, STONE, e, PLASTER)
    for a, b, top, holes, stands in ((-INNER, INNER, NAVE, [door, *windows], 1.9), (-NORTH[0], -INNER, lambda z: slope(z, INNER, NORTH[0], HIGH, LOW), [way], 1.0),
                                     (INNER, SOUTH[0], lambda z: slope(z, INNER, SOUTH[0], HIGH, LOW), [], 1.5)):
        solid(mesh, west(x), a, b, 0, top, thick, STONE, holes, stands, e, lod=lod, courses=.45)
        solid(mesh, west(x + thick), a, b, 0, top, .02, PLASTER, holes, None, INFERRED, lod=lod, cap=False)


def shell(mesh, lod):
    e = HYPOTHETICAL
    high = [around(z, .8, 5.9, 7.4, rise=.4, evidence=e) for z in (-1.4, 1.4)]
    west_front(mesh, lod, high)
    lights = lambda skip: [around(x, .6, 2.9, 3.8, rise=.3, evidence=e) for x in (3.2, 6.2, 9.2, 13.5, 16) if x not in skip]
    side(mesh, lod, 1, OUT_W, OUT_E, *SOUTH, INNER, HIGH, LOW, STONE, STANDS_S, [hole(10.8, 11.8, 0, 2.1), hole(7.4, 8.2, 0, 2.1)], lights(()), lining=PLASTER)
    side(mesh, lod, -1, OUT_W, OUT_E, *NORTH, INNER, HIGH, LOW, STONE, STANDS_N, (), lights(()), lining=PLASTER)
    east_end(mesh, lod)


def east_end(mesh, lod):
    """Apse inside a straight wall, with a room on each side. Heights still standing are read from the photograph of 2013."""
    e, wall, back, r = HYPOTHETICAL, .5, .6, APSE_R
    solid(mesh, west(MOUTH), -INNER, INNER, 0, NAVE - .1, wall, PLASTER, [hole(-r, r, 0, APSE_SPRING + r, r)], 2.25, e, lod=lod, cap=False)
    solid(mesh, east(OUT_E), -INNER, INNER, 0, NAVE, back, STONE, (), 1.5, e, lod=lod, cap=False, courses=.45)
    gable_end(mesh, OUT_E, 1, 0, INNER, NAVE, RIDGE - .05, back, STONE, e)
    apse(mesh, MOUTH + wall, 0, r, .3, 0, LIFT, APSE_SPRING, lod, PLASTER, PLASTER, 3.2, rest=e, shell=False)
    # Plaster beads: the edge of the stone behind the plaster shines through as a dark hairline at both corners of the mouth, and where the wall
    # meets the round of the apse. A bead 1.5 mm in front of the corners and a narrow rim at the round cover it.
    o, x = .0015, MOUTH + wall + .002
    for t in (-1, 1):
        z = t * (r - o)
        (south if t < 0 else north)(z).quad(mesh, ((MOUTH - o, 0, 0), (x, 0, 0), (x, APSE_SPRING, 0), (MOUTH - o, APSE_SPRING, 0)), PLASTER, INFERRED)
        for front, p, q in ((MOUTH - o, z, t * (r + .03)), (x, t * (r - .010), t * (r + .03))):
            p, q = sorted((p, q))
            west(front).quad(mesh, ((p, 0, 0), (q, 0, 0), (q, APSE_SPRING, 0), (p, APSE_SPRING, 0)), PLASTER, INFERRED)
    n = (48, 24)[lod]
    for i in range(n):
        k = [(q * math.cos(t), APSE_SPRING + q * math.sin(t), 0) for q, t in ((r - .014, math.pi * i / n), (r + .03, math.pi * i / n), (r + .03, math.pi * (i + 1) / n), (r - .014, math.pi * (i + 1) / n))]
        west(x).quad(mesh, k, PLASTER, e)
    # Stones that still stand higher beside the mouth of the apse, set back a little; hidden inside the rebuilt wall.
    for z0, z1, y in ((-3.1, -2.608, 2.92), (2.608, 3.1, 3.05), (2.608, 2.9, 3.3)):
        box(mesh, MOUTH + .03, MOUTH + wall + .012, 2.2, y, z0, z1, STONE, MEASURED)
    # The arch of the south room still stands; of the north doorway only the threshold and the inner side are left.
    arch = around(4.40, 1.6, 0, 2.7, rise=.8, evidence=MEASURED)
    for s, far, door, mouth, rear in ((-1, NORTH[0], around(-4.42, 2.0, 0, 2.7, rise=.8), 1.55, ((-NORTH[0], 1.9), (-5.7, 2.0), (-INNER, 2.45))),
                                      (1, SOUTH[0], arch, ((INNER, 2.25), (3.6, 2.4), (4.0, 3.1), (4.7, 3.1), (5.2, 2.7), (SOUTH[0], 2.4)), 1.4)):
        a, b = sorted((s * INNER, s * far))
        top = lambda q, far=far: slope(q, INNER, far, HIGH, LOW)
        solid(mesh, west(MOUTH), a, b, 0, top, wall, PLASTER, [door], mouth, e, lod=lod, cap=False)
        solid(mesh, east(OUT_E), a, b, 0, top, back, STONE, (), rear, e, lod=lod, cap=False, courses=.45)
        box(mesh, MOUTH + wall, OUT_E - back, 0, NAVE - .10, *sorted((s * (INNER - .3), s * INNER)), PLASTER, INFERRED)


def bare_stone(mesh):
    """Walls that stand are bare stone. Their lost plaster becomes a skin of its own, worked out, 12 mm in front of the stone."""
    start = 0
    for v, n, c, f in list(zip(mesh.v, mesh.n, mesh.c, mesh.f)):
        first, start = start, start + len(v)
        if len(c) and (c[:, 3] == MEASURED).all() and (c[:, :3] == PLASTER).all():
            mesh.add(v.copy(), n, f - first, PLASTER, INFERRED)
            v -= n * .012
            c[:, :3] = STONE


def sanctuary_floor(mesh, lod):
    south = SOUTH[0] - SOUTH[1]
    box(mesh, STEP, STEP + .32, 0, LIFT / 2, EDGE, south, PIERS_STONE, MEASURED)
    first = len(mesh.v)
    box(mesh, STEP + .32, 20.3, 0, LIFT, EDGE, south, PIERS_STONE, MEASURED)
    for n, c in zip(mesh.n[first:], mesh.c[first:]):    # its top is the real mosaic, which must stay in view; the underside is never seen
        c[abs(n[:, 1]) > .9, 3] = CONTEXT
        c[n[:, 1] > .9, :3] = WHITE
    runs = [((SCREEN, EDGE + .1), (SCREEN, -.5)), ((SCREEN, .5), (SCREEN, south - .1)), ((SCREEN, EDGE + .1), (MOUTH - .1, EDGE + .1))]
    screen(mesh, runs, LIFT, .88, SLAB, INFERRED, lod)
    table(mesh, 17.0, 0, LIFT, SLAB, lod, (.3, .45))
    for x in (16.2, 17.8):                              # four posts of a canopy stood in holes round the altar
        for z in (-.85, .85):
            mesh.lathe(x, z, [(LIFT, .07), (LIFT + 2.1, .06)], SLAB, HYPOTHETICAL, (12, 6)[lod])
    for z in (-.85, .85):
        box(mesh, 16.1, 17.9, LIFT + 2.1, LIFT + 2.26, z - .1, z + .1, SLAB, HYPOTHETICAL)
    for x in (16.2, 17.8):
        box(mesh, x - .1, x + .1, LIFT + 2.1, LIFT + 2.26, -.75, .75, SLAB, HYPOTHETICAL)
    peak = (17.0, LIFT + 2.95, 0)                        # low four-sided roof; its shape is a guess like the rest
    ring = [(16.05, LIFT + 2.26, -1.0), (17.95, LIFT + 2.26, -1.0), (17.95, LIFT + 2.26, 1.0), (16.05, LIFT + 2.26, 1.0)]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        mesh.triangle(b, a, peak, SLAB, HYPOTHETICAL)
    mesh.quad(*ring, SLAB, HYPOTHETICAL)
    # Pulpit: the six-sided foot was found, the rest is a guess.
    six = lambda r, y: [(12.1 + r * np.cos(t), y, 2.2 + r * np.sin(t)) for t in np.arange(6) * np.pi / 3]

    def drum(r, y0, y1, evidence, hollow=None, color=SLAB):
        lo, hi = six(r, y0), six(r, y1)
        for i in range(6):
            j = (i + 1) % 6
            mesh.quad(lo[i], hi[i], hi[j], lo[j], color, evidence)
            mesh.triangle(six(r, y0)[i], six(r, y0)[j], (12.1, y0, 2.2), color, evidence)
            if hollow is None:
                mesh.triangle(hi[j], hi[i], (12.1, y1, 2.2), color, evidence)
                continue
            top, foot = six(r - .09, y1), six(r - .09, hollow)
            mesh.quad(hi[i], top[i], top[j], hi[j], color, evidence)
            mesh.quad(foot[j], top[j], top[i], foot[i], color, evidence)
            mesh.triangle(foot[j], foot[i], (12.1, hollow, 2.2), color, evidence)

    drum(.575, 0, .24, MEASURED, color=PIERS_STONE)
    for x, _, z in six(.47, 0):
        mesh.lathe(x, z, [(.24, .05), (1.2, .05)], SLAB, HYPOTHETICAL, 6)
    drum(.575, 1.2, 1.95, HYPOTHETICAL, 1.32)


# Letters as strokes in a box 4 wide and 6 high; the round ones are drawn with corners, as in many mosaics.
STROKES = {'Α': '00-26 26-40 12-32', 'Β': '00-06 06-35 35-03 03-41 41-00', 'Γ': '00-06 06-36', 'Δ': '00-26 26-40 00-40', 'Ε': '36-15 15-11 11-30 13-33', 'Ζ': '06-46 46-00 00-40',
           'Η': '00-06 40-46 03-43', 'Θ': '15-11 11-20 20-41 41-45 45-26 26-15 13-43', 'Ι': '20-26', 'Κ': '00-06 03-46 03-40', 'Λ': '00-26 26-40', 'Μ': '00-06 06-22 22-46 46-40',
           'Ν': '00-06 06-40 40-46', 'Ξ': '06-46 13-33 00-40', 'Ο': '15-11 11-20 20-41 41-45 45-26 26-15', 'Π': '00-06 06-46 46-40', 'Ρ': '00-06 06-35 35-03', 'C': '36-15 15-11 11-30',
           'Τ': '20-26 06-46', 'Υ': '20-23 23-06 23-46', 'Φ': '20-26 25-04 04-22 22-44 44-25', 'Χ': '00-46 06-40', 'Ψ': '20-26 06-03 03-43 43-46', 'Ω': '06-01 01-10 10-24 24-30 30-41 41-46'}
# Order and names: Piccirillo and Attiyat 1986, p. 348. From the altar towards the door; the Greek spelling follows their transcription.
WEST_BANK = ('ΑΓΙΑ ΠΩΛΙC', 'ΝΕΑΠΟΛΗC', 'CΕΒΑCΤΙC', 'ΚΕCΑΡΙΑ', 'ΔΙΟCΠΟΛΙC', 'ΕΛΕΥΘΕΡΟΠΟΛΙC', 'ΑCΚΑΛΟΝ', 'ΓΑΖΑ')
EAST_BANK = ('ΚΑCΤΡΟΝ ΜΕΦΑΑ', None, 'ΦΙΛΑΔΕΛΦΙΑ', 'ΜΙΔΑΒΑ', 'ΕCΒΟΥΝΤΑ', 'ΒΕΛΕΜΟΥΝΤΑ', 'ΑΡΕΟΠΟΛΙC', 'ΧΑΡΑΧΜΟΥΒΑ')
# Places of the ten towns as seen in photographs of 2013 (C 2812, 2756, 2797, 2799, 2800); Thenesos takes the one place whose name could not be read.
DELTA = ('ΤΑΜΙΑΘΙC', 'ΠΑΝΑΥ', 'ΠΙΛΟΥCΙΝ', 'ΨΕΥΔΟCΤΟΜΟΝ', 'ΑΝΤΙΝΑΥ', 'ΚΥΝΩΠΟΛΙC', 'ΗΡΑΚΛΙΟΝ', 'ΘΕΝΕCΟC', 'ΚΑCΙΝ', 'ΑΛΕΞΑΝΔΡΙΑ')
FIELD = (.25, 11.5, -2.8, 2.8)


def shape(mesh, points, y, color, evidence):
    """Small flat figure on the floor, drawn as a fan from its first point; every triangle looks up."""
    p = np.asarray(points, float)
    turn = lambda i: (p[i][0] - p[0][0]) * (p[i + 1][1] - p[0][1]) - (p[i + 1][0] - p[0][0]) * (p[i][1] - p[0][1])
    fan = [(0, i, i + 1) if turn(i) < 0 else (0, i + 1, i) for i in range(1, len(p) - 1) if abs(turn(i)) > 1e-7]
    mesh.add(np.c_[p[:, 0], np.full(len(p), y), p[:, 1]], np.tile((0, 1.0, 0), (len(p), 1)), fan, color, evidence)


def line(mesh, a, b, wide, y, color):
    """Straight stroke on the floor; a, b: (x, z)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = (b - a) / np.linalg.norm(b - a) * wide / 2
    n = np.array([-d[1], d[0]])
    a, b = a - d, b + d
    shape(mesh, [a - n, b - n, b + n, a + n], y, color, CONTEXT)


def write(mesh, text, x, z, wide, tall, y, color):
    """Name read from the west. x: foot of the letters, z: middle of the line."""
    cell = min(wide / len(text), tall * .85)
    z -= cell * len(text) / 2
    for k, letter in enumerate(text):
        for stroke in STROKES.get(letter, '').split():
            p, q = stroke.split('-')
            at = lambda t: (x + int(t[1]) / 6 * tall, z + cell * (k + .12 + int(t[0]) / 4 * .76))
            line(mesh, at(p), at(q), tall * .13, y, color)


def town(mesh, x0, x1, z0, z1, name, y, seed, lod):
    """Simple town picture: wall with towers, gabled houses, a gate and the name. The real ones are richer."""
    pick = np.random.default_rng(seed)
    X, Z = x1 - x0, z1 - z0
    p = lambda v, u: (x0 + v * X, z0 + u * Z)
    block = lambda u0, u1, v0, v1, color, lift: shape(mesh, [p(v0, u0), p(v0, u1), p(v1, u1), p(v1, u0)], y + lift, color, CONTEXT)
    shape(mesh, [(x0, z0), (x0, z1), (x1, z1), (x1, z0)], y, WHITE, CONTEXT)
    at = .10
    while at < .84:                                     # houses behind the wall
        w, h = pick.uniform(.17, .26), pick.uniform(.50, .60)
        w = min(w, .92 - at)
        block(at, at + w, .30, h, OCHRE, .004)
        shape(mesh, [p(h, at - .01), p(h, at + w + .01), p(h + .13, at + w / 2)], y + .004, RED, CONTEXT)
        if not lod:
            block(at + w * .35, at + w * .65, h - .13, h - .04, BLACK, .008)
        at += w + .03
    block(.06, .94, .08, .32, BLUE, .008)
    if not lod:
        for v in (.16, .24):
            block(.06, .94, v - .006, v + .006, WHITE, .012)
    for u in (.02, .84):
        block(u, u + .14, .08, .46, OCHRE, .012)
    block(.43, .57, .08, .25, BLACK, .016)
    if name and not lod:
        write(mesh, name, x0 + .80 * X, (z0 + z1) / 2, Z * .94, min(.15 * X, .13), y + .008, BLACK)


def frame(mesh, x0, x1, z0, z1, wide, y, color):
    for a, b, c, d in ((x0, x1, z0, z0 + wide), (x0, x1, z1 - wide, z1), (x0, x0 + wide, z0 + wide, z1 - wide), (x1 - wide, x1, z0 + wide, z1 - wide)):
        floor(mesh, a, b, c, d, y, color, CONTEXT)


def waves(mesh, x0, x1, z0, z1, wide, y, lod):
    """Running wave: one curl after the other between two thin lines."""
    if lod:
        return frame(mesh, x0, x1, z0, z1, wide * .5, y, OCHRE)
    frame(mesh, x0, x1, z0, z1, wide * .12, y, BLACK)
    frame(mesh, x0 + wide * .88, x1 - wide * .88, z0 + wide * .88, z1 - wide * .88, wide * .12, y, BLACK)
    curl = ((0, .15), (1.15, .15), (.62, .32), (.58, .62), (.82, .74), (.98, .58), (.92, .84), (.55, .88), (.22, .62), (.12, .30))
    corners = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    for (ax, az), (bx, bz) in zip(corners, corners[1:] + corners[:1]):
        long = math.hypot(bx - ax, bz - az)
        d = np.array([(bx - ax) / long, (bz - az) / long])
        n = np.array([-d[1], d[0]])
        count = round((long - 2 * wide) / (wide * 1.05))
        step = (long - 2 * wide) / count
        for i in range(count):
            pts = [np.array([ax, az]) + d * (wide + step * (i + u)) + n * wide * (.1 + .8 * v) for u, v in curl]
            for part in ((0, 1, 2, 9), (9, 2, 3, 8), (8, 3, 4, 7), (4, 5, 6, 7)):
                shape(mesh, [pts[k] for k in part], y, OCHRE, CONTEXT)


def circle(mesh, x, z, r, wide, y, color, n):
    a = np.linspace(0, 2 * math.pi, n + 1)
    for p, q in zip(a, a[1:]):
        shape(mesh, [(x + k * math.cos(t), z + k * math.sin(t)) for k, t in ((r, p), (r, q), (r - wide, q), (r - wide, p))], y, color, CONTEXT)


def leaf(mesh, x, z, size, turn, y, color):
    shape(mesh, [(x + size * k * math.cos(turn + t), z + size * k * math.sin(turn + t)) for k, t in ((1, 0), (.6, .8), (.45, 2.2), (.45, -2.2), (.6, -.8))], y, color, CONTEXT)


def river(mesh, x0, x1, z0, z1, lod):
    """Dark water with fish, two boats a side and ten towns of the Nile delta."""
    w, y, pick = .78, .004, np.random.default_rng(5)
    for a, b, c, d in ((x0, x1, z0, z0 + w), (x0, x1, z1 - w, z1), (x0, x0 + w, z0 + w, z1 - w), (x1 - w, x1, z0 + w, z1 - w)):
        floor(mesh, a, b, c, d, y, BLACK, CONTEXT)
    long, across = x1 - x0, z1 - z0
    spots = [(x1 - w / 2, z0 + across * k) for k in (.09, .5, .91)] + [(x0 + long * k, z) for k in (.62, .33) for z in (z0 + w / 2, z1 - w / 2)] + [(x0 + w / 2, z0 + across * k) for k in (.09, .5, .91)]
    for k, ((x, z), name) in enumerate(zip(spots, DELTA)):
        town(mesh, x - .33, x + .33, z - .37, z + .37, name, y + .004, 40 + k, lod)
    if lod:
        return
    free = lambda x, z: all(abs(x - a) > .55 or abs(z - b) > .58 for a, b in spots)
    for side in (z0 + w / 2, z1 - w / 2):
        for x in np.arange(x0 + .3, x1 - .2, .30):
            z = side + pick.uniform(-.22, .22)
            if free(x, z):
                t, size, color = pick.uniform(0, 6.28), pick.uniform(.10, .15), (WHITE, OCHRE, RED)[pick.integers(3)]
                at = lambda u, v: (x + size * (u * math.cos(t) - v * math.sin(t)), z + size * (u * math.sin(t) + v * math.cos(t)))
                shape(mesh, [at(-1, 0), at(-.3, -.38), at(.4, -.3), at(.75, 0), at(.4, .3), at(-.3, .38)], y + .004, color, CONTEXT)
                shape(mesh, [at(.6, 0), at(1.1, -.35), at(1.1, .35)], y + .004, color, CONTEXT)
        for k in (.18, .78):                            # boat with a mast; the people in it are blotted out in the original
            x = x0 + long * k
            shape(mesh, [(x - .12, side), (x - .06, side - .30), (x + .08, side - .36), (x + .02, side), (x + .08, side + .36), (x - .06, side + .30)], y + .008, OCHRE, CONTEXT)
    for x in (x0 + w / 2, x1 - w / 2):
        for z in np.arange(z0 + 1.0, z1 - .9, .30):
            if free(x, z):
                leaf(mesh, x + pick.uniform(-.2, .2), z, .12, pick.uniform(0, 6), y + .004, (WHITE, OCHRE, BLUE)[pick.integers(3)])


def floors(mesh, lod):
    """Only for the 3D viewer: the real mosaics are still there, so AR leaves them in view and lets shadows fall on them.
    Layout and names after Piccirillo and Attiyat 1986, pp. 346-348, and a photograph of 2013; every figure is a simple sign."""
    north, south = -(NORTH[0] - NORTH[1]), SOUTH[0] - SOUTH[1]
    n = (20, 8)[lod]
    y = .004
    floor(mesh, OUT_W - .1, 20.3, north - .1, SOUTH[0], 0, WHITE, CONTEXT)
    x0, x1, z0, z1 = FIELD
    waves(mesh, x0 + .1, x1 - .1, z0 + .1, z1 - .1, .19, y, lod)
    for a, b, c, d in ((x0, x1, z0, z0 + .1), (x0, x1, z1 - .1, z1), (x0, x0 + .1, z0 + .1, z1 - .1), (x1 - .1, x1, z0 + .1, z1 - .1)):
        floor(mesh, a, b, c, d, .012, BLACK, PLATFORM)     # outer line of the real border, which visitors aim at
    river(mesh, x0 + .30, x1 - .30, z0 + .30, z1 - .30, lod)
    m = .30 + .78
    waves(mesh, x0 + m, x1 - m, z0 + m, z1 - m, .16, y + .004, lod)
    # Vine scrolls: four rows of circles. Hunters, workers and animals in them are blotted out in the original and left out here.
    m += .20
    cols, wide = 4, (z1 - z0 - 2 * m) / 4
    count = round((x1 - x0 - 2 * m) / wide)
    pick = np.random.default_rng(2)
    for i in range(count):
        for j in range(cols):
            x, z = x0 + m + (x1 - x0 - 2 * m) * (i + .5) / count, z0 + m + wide * (j + .5)
            circle(mesh, x, z, wide * .47, .028, y, BLACK, n)
            if lod:
                continue
            for k in range(3):
                t = pick.uniform(0, 6.28)
                leaf(mesh, x + wide * .30 * math.cos(t), z + wide * .30 * math.sin(t), .07, t, y, (BLUE, RED, OCHRE)[k])
            for u, v in ((0, 0), (.05, -.03), (.05, .03), (.10, 0), (.10, -.055), (.10, .055)):       # bunch of grapes
                shape(mesh, [(x + u - .05 + .022 * math.cos(q), z + v + .022 * math.sin(q)) for q in np.arange(6) * math.pi / 3], y, RED if (i + j) % 2 else BLUE, CONTEXT)
    # Towns between the piers: eight on the north, seven on the south, the first of them with room for two.
    slots = [(6.68 + 1.24 * k, 6.68 + 1.24 * k + 1.16) for k in (3, 2, 1, 0)] + [(.95 + 1.24 * k, .95 + 1.24 * k + 1.16) for k in (3, 2, 1, 0)]
    for s, names in ((-1, WEST_BANK), (1, EAST_BANK)):
        for k, ((a, b), name) in enumerate(zip(slots, names)):
            if name:
                a = slots[k + 1][0] if s > 0 and k == 0 else a
                town(mesh, a, b, *sorted((s * 2.88, s * 3.62)), name, y, 10 + k + 20 * (s > 0), lod)
    # Side aisles and raised area: plain grids and circles in place of the richer originals.
    for a, b, c, d, rounds in ((.9, MOUTH - .1, north + .12, -3.80, False), (.9, STEP - .1, 3.80, south - .12, True)):
        frame(mesh, a, b, c, d, .05, y, BLACK)
        nx, step = round((b - a - .2) / .9), (d - c - .2) / 2
        for i in range(nx):
            for j in range(2):
                x, z = a + .1 + (b - a - .2) * (i + .5) / nx, c + .1 + step * (j + .5)
                if rounds:
                    circle(mesh, x, z, step * .48, .035, y, BLACK, n)
                else:
                    shape(mesh, [(x - step * .47, z), (x, z - step * .47), (x + step * .47, z), (x, z + step * .47)], y, BLACK, CONTEXT)
                    shape(mesh, [(x - step * .40, z), (x, z - step * .40), (x + step * .40, z), (x, z + step * .40)], y + .004, WHITE, CONTEXT)
                leaf(mesh, x, z, .13, 0, y + .008, (RED, BLUE)[(i + j) % 2])
    top = LIFT + .004
    for a, b, c, d in ((SCREEN + .25, MOUTH - .1, EDGE + .35, 2.7), (SCREEN + .25, MOUTH - .1, ROW + .1, south - .15)):
        floor(mesh, a, b, c, d, top, WHITE, CONTEXT)
        frame(mesh, a + .05, b - .05, c + .05, d - .05, .10, top + .004, RED)
        nx, nz = round((b - a - .4) / .62), round((d - c - .4) / .62)
        for i in range(nx):
            for j in range(nz):
                x, z = a + .2 + (b - a - .4) * (i + .5) / nx, c + .2 + (d - c - .4) * (j + .5) / nz
                if (i + j) % 2:
                    circle(mesh, x, z, .29, .03, top + .004, BLACK, n)
                else:
                    shape(mesh, [(x - .28, z), (x, z - .28), (x + .28, z), (x, z + .28)], top + .004, BLUE, CONTEXT)
                    shape(mesh, [(x - .20, z), (x, z - .20), (x + .20, z), (x, z + .20)], top + .008, WHITE, CONTEXT)
    # In front of the step: the founders among fruit trees, and the long inscription. Its text is told in the note, not copied.
    if lod:
        return
    for k in range(9):
        z = -2.55 + k * .5
        line(mesh, (11.72, z), (12.0, z), .03, y, BLACK)
        for t in np.arange(6) * math.pi / 3:
            leaf(mesh, 12.12 + .09 * math.cos(t), z + .09 * math.sin(t), .07, t, y + .004, (BLUE, OCHRE)[k % 2])
    pick = np.random.default_rng(9)
    for row in range(4):
        z = -2.75
        while z < 2.7:
            if pick.random() < .88 and not (row < 1 and 1.5 < z < 2.7):
                a, b = (12.60 + row * .115, z), (12.60 + row * .115 + .07, z + pick.uniform(-.03, .03))
                line(mesh, a, b, .014, y, BLACK)
            z += .055


def build(lod):
    mesh = Mesh()
    nave(mesh, lod)
    shell(mesh, lod)
    sanctuary_floor(mesh, lod)
    floors(mesh, lod)
    bare_stone(mesh)
    skirt(mesh, OUT_W, OUT_E, -NORTH[0], SOUTH[0], STONE)
    ground(mesh, (OUT_W, OUT_E, -NORTH[0], SOUTH[0]), (-20, 40, -26, 26), -.05, GROUND)
    place(mesh, (11.5, 0, 0), 90)
    return finish(mesh, lod, ROUGHNESS, limit=(2.0, 4), light=205)


def check(v, n, c, f):
    real = v[(c[:, 3] == MEASURED) & (v[:, 1] > .4)]
    for x in (-APSE_R, APSE_R):                         # both sides of the apse mouth, after the turn
        assert np.any((abs(real[:, 0] - x) < .02) & (abs(real[:, 2] - (11.5 - MOUTH)) < .02))
    assert abs(v[c[:, 3] >= HYPOTHETICAL][:, 1].max() - RIDGE) < .2


if __name__ == '__main__':
    save(OUT, build, check, 'Church of St Stephen, Umm ar-Rasas', Path(__file__).name)
