"""Build assets/ar/amman-temple-of-hercules/model.glb: the Great Temple of Amman.

Plan and form follow C. Kanellopoulos's reconstruction for the ACOR restoration project;
sizes come from H. C. Butler's survey, the ACOR publications and visitors' photographs.
Each constant says which. See docs/ar/RECONSTRUCTION_EVIDENCE.md.
Usage: python tools/ar/build_amman_hercules.py
"""
import math
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from build_great_temple import Mesh, shade, write_glb
from solids import prism, round_capital, slab

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'amman-temple-of-hercules'
MEASURED, INFERRED, HYPOTHETICAL, PLATFORM, CONTEXT = 255, 170, 85, 40, 0

# Frame: middle of the front row of columns, on the podium floor. +X is the visitor's right (north).
# --- Measured on 59 visitors' photographs. ---
# One unit of the photo model is a shaft diameter; 1.445 m comes from Butler's column spacing (5.15 and 4.75 m),
# Russell's drawing (scale bar) and ACOR's 13.5 m column. The podium then measures 43.1 x 27 m; ACOR gives 43 x 27 m.
INNER, OUTER = 2.61, 7.32                   # the four front columns: a wider gap in the middle
ROW_Z = (0.0, -4.75, -9.75)                 # front row, side columns, half-columns on the ends of the room's walls
COLUMN_H = 13.38                            # with base and capital
SHAFT_R0, SHAFT_R1 = .735, .65
PODIUM_X, PODIUM_FRONT, PODIUM_BACK = 13.0, 1.30, -41.75        # wall faces
PODIUM_COURSES = (0, -.42, -.84, -3.12, -3.95)                  # top course, cap, wall, base moulding
CUSHION, PLINTH, MOULDING, CAPITAL_H = (2.50, .45), (2.10, .27), .46, 1.58      # also Butler: 2.45/.44, 2.12/.27, 1.55 m
ARCHITRAVE_H = 1.0                          # Butler; 1.05 m on the photographs
# --- From the excavators' drawings; fragments were found but the full height is worked out. ---
CORNER = OUTER + (OUTER - INNER)            # lost first and sixth columns (Kanellopoulos): same spacing again
FRIEZE_H, CORNICE_H, SLOPE = 1.75, .60, .348                    # Russell 1991, read from the scale bar
CELLA_X, WALL, CELLA_Z0, CELLA_Z1 = 8.02, 1.4, -9.75, -34.5     # walls behind the half-columns; length read from the drawing
STEP_W, STEP_L, STEPS = 17.5, 8.0, 20                           # plan on the site's information board
# --- Not known. ---
DOOR_W, DOOR_H, DOOR_Z = 4.0, 8.6, -12.8

COLUMN_X = (-CORNER, -OUTER, -INNER, INNER, OUTER, CORNER)
SHAFT_H = COLUMN_H - CUSHION[1] - PLINTH[1] - MOULDING - CAPITAL_H
GROUND = PODIUM_COURSES[-1]
TOP = COLUMN_H + ARCHITRAVE_H + FRIEZE_H + CORNICE_H
# Joints between the drums, above the podium: read from Russell's drawing (columns 1 and 3 of the four he drew).
DRUMS = (3.25, 5.34, 7.24, 8.93, 10.42)
# Joints of the seven standing columns, measured in the solved photograph of the simulation; missing drums above follow DRUMS.
JOINTS = {(1, 0): (4.09, 6.22), (2, 0): (3.53,), (3, 0): (3.91, 6.15, 7.94, 9.82), (4, 0): (3.14, 5.30, 7.10, 8.82, 10.23),
          (4, 1): (3.17, 5.23, 7.31, 8.94), (4, 2): (2.12, 2.87, 3.83)}
# Drums that are clearly paler than the others today: (column, row) -> numbers from below.
PALE = {(4, 0): (0, 5), (4, 1): (1,)}
# (column, row) -> height up to which the shaft is real today
STANDING = {(1, 0): 7.65, (2, 0): 5.1, (3, 0): COLUMN_H, (4, 0): COLUMN_H, (1, 1): 2.95, (4, 1): 11.4, (4, 2): 4.75}

STONE = (232, 214, 184)
PATCH = (240, 230, 212)                     # the pale drums
SHAFTS = (231, 213, 183)                    # like STONE, but built of drums: no rows of blocks
STEP = (233, 215, 185)
GROOVE = (150, 132, 106)                    # deep joints and the sunk ground of the bead rows
LETTERS = (120, 102, 78)
CARVED = (240, 226, 200)
WALLING = (226, 206, 174)
TILE = (178, 108, 74)
WOOD = (104, 70, 44)
PAVING = (206, 188, 160)
ROUGHNESS = {PATCH: .85, STONE: .85, SHAFTS: .85, STEP: .9, GROOVE: .95, LETTERS: .95, CARVED: .8, WALLING: .9, TILE: .85, WOOD: .7, PAVING: .95}


def column(mesh, x, z, lod, tops, drums=DRUMS, pale=()):
    """Column on Butler's unusual base: a rounded cushion block under the plinth. tops: list of (height, evidence)."""
    w, h = CUSHION
    profile = [(math.sin(t) * h / 2 + h / 2, w / 2 - .22 * (1 - math.cos(t)) ) for t in np.linspace(-math.pi / 2, math.pi / 2, (9, 5)[lod])]
    level = tops[0][1]
    for s in range(4):                              # the cushion bulges on all four sides
        turn = lambda a, b: ((x + a, z + b), (x + b, z - a), (x - a, z - b), (x - b, z + a))[s]
        for (y0, r0), (y1, r1) in zip(profile, profile[1:]):
            a, b, c, d = turn(-r0, r0), turn(r0, r0), turn(r1, r1), turn(-r1, r1)
            mesh.quad((a[0], y0, a[1]), (b[0], y0, b[1]), (c[0], y1, c[1]), (d[0], y1, d[1]), STONE, level)
    r = profile[-1][1]
    mesh.quad((x - r, h, z + r), (x + r, h, z + r), (x + r, h, z - r), (x - r, h, z - r), STONE, level)
    p = PLINTH[0] / 2
    slab(mesh, (x, z), p, p, h, h + PLINTH[1], 0, STONE, level)
    y = h + PLINTH[1]
    mesh.lathe(x, z, [(y + MOULDING * t, SHAFT_R0 * s) for t, s in ((0, 1.2), (.1, 1.27), (.24, 1.27), (.33, 1.19), (.38, 1.1), (.55, 1.05),
               (.62, 1.1), (.78, 1.14), (.9, 1.08), (1, 1.0))], STONE, level, (28, 14)[lod])
    y += MOULDING
    size = lambda q: SHAFT_R0 - (SHAFT_R0 - SHAFT_R1) * ((q - y) / SHAFT_H) ** 1.5
    low, first = y, y
    for high, level in tops:
        high = min(high, y + SHAFT_H)
        if high <= low + .01:
            continue
        cuts = [low, *(d for d in drums if low + .3 < d < high - .3), high] if not lod else [low, high]
        for a, b in zip(cuts, cuts[1:]):
            color = PATCH if level == MEASURED and sum(first + .3 < d < b - .01 for d in drums) in pale and not lod else SHAFTS
            edge = lambda q: .012 if not lod and q in drums else 0      # the drums meet in a fine sunk joint
            mesh.lathe(x, z, [(a + edge(a), size(a)), ((a + b) / 2, size((a + b) / 2)), (b - edge(b), size(b))], color, level, (28, 14)[lod])
            if edge(b):
                mesh.lathe(x, z, [(b - .012, size(b) - .010), (b + .012, size(b) - .010)], GROOVE, level, 28)
        if level == MEASURED and high < y + SHAFT_H - .01:      # the broken shaft is solid: seen from above in the check view
            n = (28, 14)[lod]
            rim = [(x + size(high) * math.cos(2 * math.pi * k / n), high - .002, z - size(high) * math.sin(2 * math.pi * k / n)) for k in range(n)]
            mesh.add([(x, high - .002, z), *rim], [(0, 1, 0)] * (n + 1), [(0, k + 1, (k + 1) % n + 1) for k in range(n)], SHAFTS, level)
        low = high
    y += SHAFT_H
    round_capital(mesh, x, z, y, y + CAPITAL_H, SHAFT_R1, lod, CARVED, tops[-1][1])
    # Every capital was cut in two blocks. Their joint, at about .47 of the height just above the real leaves, is not drawn: the leaves of
    # round_capital reach higher and cut it into short dark slits.


def bands(mesh, x0, x1, z0, z1, y, steps, evidence):
    """Beam of rectangular bands: (bottom, top, how far it projects, colour)."""
    for low, high, grow, color in steps:
        mesh.box((x0 - grow, y + low, z0 - grow), (x1 + grow, y + high, z1 + grow), color, evidence)


# Three bands with bead rows between them, as on the raised block; heights from Tarawneh's photograph of it.
ARCHITRAVE = ((0, .17, 0, STONE), (.17, .245, -.005, GROOVE), (.245, .47, .04, STONE), (.47, .55, .035, GROOVE), (.55, .84, .08, STONE), (.84, .92, .14, CARVED), (.92, 1.0, .22, CARVED))
BEADS = ((.2075, .034, .0), (.51, .036, .04))       # height of the middle, half height, how far the band stands out
FRIEZE = ((0, .64, .03, CARVED), (.64, .655, .015, GROOVE), (.655, FRIEZE_H, .03, CARVED))      # two courses, as Russell drew
CORNICE = ((0, .12, .10, CARVED), (.12, .30, .22, STONE), (.30, .44, .55, STONE), (.44, CORNICE_H, .68, CARVED))


def dentils(mesh, x0, x1, z0, z1, y, evidence):
    for a, b, fixed, along in ((x0, x1, z1 + .22, 0), (z0, z1, x0 - .22, 1), (z0, z1, x1 + .22, 2)):
        count = round((b - a) / .42)
        for i in range(count):
            c = a + (b - a) * (i + .5) / count
            if along == 0:
                mesh.box((c - .11, y + .13, fixed), (c + .11, y + .29, fixed + .13), CARVED, evidence)
            elif along == 1:
                mesh.box((fixed - .13, y + .13, c - .11), (fixed, y + .29, c + .11), CARVED, evidence)
            else:
                mesh.box((fixed, y + .13, c - .11), (fixed + .13, y + .29, c + .11), CARVED, evidence)


def beads(mesh, x0, x1, y, high, front, evidence):
    """Row of long beads with two small discs between them, facing the visitor."""
    count = round((x1 - x0) / .26)
    for i in range(count):
        c = x0 + (x1 - x0) * (i + .5) / count
        for u, w, sides in ((-.03, .078, 8), (.080, .012, 4), (.112, .012, 4)):
            rim = [(c + u + w * math.cos(t), y + high * math.sin(t), front) for t in np.linspace(0, 2 * math.pi, sides, endpoint=False)]
            out = [((p[0] - c - u) * 4, (p[1] - y) * 8, .5) for p in rim]
            mesh.add([*rim, (c + u, y, front + .030)], [*out, (0, 0, 1)], [(k, (k + 1) % sides, sides) for k in range(sides)], CARVED, evidence)


def beads_side(mesh, x, z0, z1, y, high, side, evidence):
    count = round((z1 - z0) / .26)
    for i in range(count):
        c = z0 + (z1 - z0) * (i + .5) / count
        rim = [(x, y + high * math.sin(t), c - side * .085 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 6, endpoint=False)]
        mesh.add([*rim, (x + side * .030, y, c)], [(side * .5, (p[1] - y) * 8, (p[2] - c) * 4) for p in rim] + [(side, 0, 0)], [(k, (k + 1) % 6, 6) for k in range(6)], CARVED, evidence)


def _bow(cx, cy, rx, ry, a0, a1, n):
    return [(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n + 1)]


# Greek capitals of the second century as lines in a box of height 1: width, strokes. Round sigma, epsilon and omega as Russell drew them.
GREEK = {
    'Α': (.75, [[(0, 0), (.375, 1), (.75, 0)], [(.14, .36), (.61, .36)]]), 'Β': (.55, [[(0, 0), (0, 1)], _bow(0, .76, .45, .24, 90, -90, 5), _bow(0, .26, .55, .26, 90, -90, 5)]),
    'Γ': (.55, [[(0, 0), (0, 1), (.55, 1)]]), 'Ε': (.65, [_bow(.42, .5, .42, .5, 55, 305, 8), [(0, .5), (.55, .5)]]), 'Η': (.7, [[(0, 0), (0, 1)], [(.7, 0), (.7, 1)], [(0, .5), (.7, .5)]]),
    'Θ': (.9, [_bow(.45, .5, .45, .5, 0, 360, 12), [(.15, .5), (.75, .5)]]), 'Ι': (.04, [[(.02, 0), (.02, 1)]]), 'Κ': (.6, [[(0, 0), (0, 1)], [(.6, 1), (0, .45)], [(.18, .6), (.6, 0)]]),
    'Λ': (.75, [[(0, 0), (.375, 1), (.75, 0)]]), 'Μ': (.95, [[(0, 0), (.14, 1), (.475, .2), (.81, 1), (.95, 0)]]), 'Ν': (.7, [[(0, 0), (0, 1), (.7, 0), (.7, 1)]]),
    'Ο': (.9, [_bow(.45, .5, .45, .5, 0, 360, 12)]), 'Π': (.75, [[(0, 0), (0, 1), (.75, 1), (.75, 0)]]), 'Ρ': (.55, [[(0, 0), (0, 1)], _bow(0, .74, .55, .26, 90, -90, 6)]),
    'C': (.65, [_bow(.45, .5, .45, .5, 55, 305, 8)]), 'Τ': (.7, [[(0, 1), (.7, 1)], [(.35, 0), (.35, 1)]]), 'Υ': (.7, [[(0, 1), (.35, .5), (.7, 1)], [(.35, 0), (.35, .5)]]),
    'Χ': (.7, [[(0, 0), (.7, 1)], [(0, 1), (.7, 0)]]), 'Ω': (1.0, [_bow(.27, .4, .27, .4, 130, 360, 7), _bow(.73, .4, .27, .4, 180, 410, 7)])}


def inscription(mesh, words, x0, x1, y, tall, front):
    """One line of letters spread evenly from x0 to x1. words: (letters, evidence)."""
    widths = [GREEK[a][0] * tall for word, _ in words for a in word]
    gap = (x1 - x0 - sum(widths)) / (len(widths) - 1)
    assert .02 < gap < .12, gap
    x = x0
    for word, evidence in words:
        for a in word:
            width, strokes = GREEK[a]
            for line in strokes:
                for p, q in zip(line, line[1:]):
                    p, q = (np.array([x + c[0] * tall, y + c[1] * tall]) for c in (p, q))
                    d = (q - p) / np.linalg.norm(q - p) * .009
                    s = np.array([-d[1], d[0]])
                    p, q = p - d * .6, q + d * .6
                    mesh.quad(*((*k, front) for k in (p - s, q - s, q + s, p + s)), LETTERS, evidence)
            x += width * tall + gap


def dedication(mesh):
    """The Greek inscription in the edition IGLS XXI 2, no. 18: letters read on the stones are inferred, letters filled in by the editors
    hypothetical; the long gap in the second line stays empty. The breaks between the blocks follow Russell's drawing: the raised block
    begins with ΗΛΙΟΥ and ΟΥ, the block left of it with ΟΥ."""
    face = SHAFT_R1 + .03 + .007
    top, low = face + .08, face + .04
    I, H = INFERRED, HYPOTHETICAL
    a, b = -INNER - .02, INNER + .05
    y1, y2 = COLUMN_H + .625, COLUMN_H + .295
    inscription(mesh, [('ΥΠΕΡCΩΤΗΡΙΑC', H), ('ΤΩΝΚΥΡ', I), ('ΙΩΝΗΜΩΝΑΥΤΟΚΡΑΤΟΡΩΝΜΑΡΚ', H)], a - 6.55, a - .06, y1, .14, top)
    inscription(mesh, [('ΟΥΑΥΡΗΛΙΟΥΑΝ', I), ('Τ', H), ('ΩΝΕΙ', I), ('Ν', H), ('ΟΥΑΥΓ', I), ('ΟΥCΤΟΥΚΑΙΛΑΥΡ', H)], a + .05, b - .06, y1, .14, top)
    # Eta, lambda, iota and omicron can still be seen on the raised block in a photograph; the rest of it is worn.
    inscription(mesh, [('ΗΛΙΟ', MEASURED), ('ΥΟΥΗΡΟΥΜΕΘΩΝΕΧΑΡΙCΑΤΟ', I)], b + .04, b + 4.40, y1, .14, top)
    inscription(mesh, [('ΤΟΙΕΡ', I), ('ΟΝ', H)], -6.62, -5.50, y2, .125, low)
    inscription(mesh, [('ΝΕΠΙΓΕΜΙΝ', I), ('ΙΟΥΜΑΡΚΙΑΝΟΥΠΡΕCΒΕΥΤ', H)], a + .30, b - .06, y2, .125, low)
    inscription(mesh, [('ΟΥCΕΒΑCΤΩΝΑΝΤΙCΤΡΑΤΗΓΟΥ', I)], b + .04, b + 4.0, y2, .125, low)


def porch(mesh, lod):
    for row, z in enumerate(ROW_Z):
        for i, x in enumerate(COLUMN_X):
            if row and i in (2, 3):
                continue                            # the middle of the porch was open
            top = STANDING.get((i, row))
            tops = [(COLUMN_H, INFERRED)] if top is None else [(top, MEASURED), (COLUMN_H, INFERRED)][:1 + (top < COLUMN_H)]
            real = JOINTS.get((i, row), ())
            column(mesh, x, z, lod, tops, (*real, *(d for d in DRUMS if top is None or d > top)), PALE.get((i, row), ()))


def entablature(mesh, lod):
    x0, x1 = COLUMN_X[0], COLUMN_X[-1]
    half = SHAFT_R1 + .03
    back = CELLA_Z0 - SHAFT_R1
    y = COLUMN_H
    split = (INNER + .05, OUTER - .04)              # ends of the block on the photographs
    # The block that was put back is real; the rest repeats it.
    for a, b, level in ((x0 - half, split[0], INFERRED), (split[0], split[1], MEASURED), (split[1], x1 + half, INFERRED)):
        for low, high, grow, color in ARCHITRAVE:
            g0, g1 = grow * (a < x0), grow * (b > x1)
            # The projecting top moulding of the raised block is broken away today.
            mesh.box((a - g0, y + low, -half - grow), (b + g1, y + high, half + grow), color, level if grow < .1 else INFERRED)
        if not lod:
            for mid, high, out in BEADS:
                beads(mesh, a, b, y + mid, high, half + out, level)
    for x in (-OUTER, -INNER - .02, *split):        # joints between the blocks
        for low, high, grow, _ in ARCHITRAVE[:5:2]:
            z = half + grow + .005
            mesh.quad((x - .008, y + low, z), (x + .008, y + low, z), (x + .008, y + high, z), (x - .008, y + high, z), GROOVE, INFERRED)
    dedication(mesh)
    if not lod:
        for mid, high, out in BEADS:
            beads_side(mesh, x0 - half - out, back, half, y + mid, high, -1, INFERRED)
            beads_side(mesh, x1 + half + out, back, half, y + mid, high, 1, INFERRED)
    for s in (x0, x1):
        bands(mesh, s - half, s + half, back, -half - .16, y, ARCHITRAVE, INFERRED)
    y += ARCHITRAVE_H
    for steps, level in ((FRIEZE, INFERRED), (CORNICE, INFERRED)):
        for a0, a1, z0, z1 in ((x0 - half, x1 + half, -half, half), (x0 - half, x0 + half, back, -half), (x1 - half, x1 + half, back, -half)):
            bands(mesh, a0, a1, z0, z1, y, steps, level)
        if steps is CORNICE:
            dentils(mesh, x0 - half, x1 + half, back, half, y, level)
        y += steps[-1][1]
    for a, b in ((x0 + half, -CELLA_X + .1), (CELLA_X - .1, x1 - half)):     # the beam turns back to the wall of the room
        for low, steps in ((COLUMN_H, ARCHITRAVE), (COLUMN_H + ARCHITRAVE_H, FRIEZE), (COLUMN_H + ARCHITRAVE_H + FRIEZE_H, CORNICE)):
            bands(mesh, a, b, back + .004, back + 2 * half, low, [(p + .002, q - .002, g, c) for p, q, g, c in steps], INFERRED)
    # Ceiling of the porch.
    mesh.box((x0 + half, COLUMN_H + 1.0, back), (x1 - half, COLUMN_H + 1.15, -half), WOOD, HYPOTHETICAL)
    mesh.box((WALL - CELLA_X, COLUMN_H + 1.0, DOOR_Z), (CELLA_X - WALL, COLUMN_H + 1.15, back), WOOD, HYPOTHETICAL)


def pediment(mesh):
    half, reach = COLUMN_X[-1] + SHAFT_R1 + .03, COLUMN_X[-1] + SHAFT_R1 + .71
    face = SHAFT_R1 + .03
    peak = TOP + SLOPE * reach
    prism(mesh, [(-half, TOP - .02), (half, TOP - .02), (0, TOP + SLOPE * half)], (0, 0, 0), (1, 0, 0), (0, 0, 1), -.5, face - .25, STONE, HYPOTHETICAL)
    for s in (-1, 1):
        for low, high, grow, color in ((-.02, .12, .10, CARVED), (.12, .30, .22, CARVED), (.30, .44, .55, CARVED), (.44, .62, .68, CARVED)):
            prism(mesh, [(s * reach, TOP + low), (0, peak + low), (0, peak + high), (s * reach, TOP + high)], (0, 0, 0), (1, 0, 0), (0, 0, 1),
                  -.5, face + grow, color, HYPOTHETICAL)
        for i in range(30):                         # tooth row, drawn by Russell on the slopes too
            c = reach * (i + .7) / 31
            y = lambda u: TOP + SLOPE * (reach - u)
            prism(mesh, [(s * (c - .11), y(c - .11) + .13), (s * (c + .11), y(c + .11) + .13), (s * (c + .11), y(c + .11) + .29), (s * (c - .11), y(c - .11) + .29)],
                  (0, 0, 0), (1, 0, 0), (0, 0, 1), face + .20, face + .35, CARVED, HYPOTHETICAL)


def roof(mesh):
    """One gable: as wide as the porch in front, as wide as the inner room behind it."""
    reach, line = COLUMN_X[-1] + SHAFT_R1 + .71, lambda x: TOP + .50 + SLOPE * (COLUMN_X[-1] + SHAFT_R1 + .71 - abs(x))
    narrow = CELLA_X + .55
    for s in (-1, 1):
        for wide, z0, z1 in ((reach, CELLA_Z0 - .5, -.4), (narrow, CELLA_Z1 - .7, CELLA_Z0 - .5)):
            prism(mesh, [(s * wide, line(wide)), (0, line(0)), (0, line(0) + .14), (s * wide, line(wide) + .14)], (0, 0, 0), (1, 0, 0), (0, 0, 1), z0, z1, TILE, HYPOTHETICAL)
            count = round((z1 - z0) / .6)
            for i in range(count):                  # cover tiles
                z = z0 + (z1 - z0) * (i + .5) / count
                prism(mesh, [(s * wide, line(wide) + .13), (0, line(0) + .13), (0, line(0) + .24), (s * wide, line(wide) + .24)], (0, 0, z), (1, 0, 0), (0, 0, 1), -.08, .08, TILE, HYPOTHETICAL)
    # The wide roof of the porch ends in a wall above the side beams; the narrow roof goes on behind it.
    half = COLUMN_X[-1] + SHAFT_R1 + .03
    prism(mesh, [(-half, TOP - .02), (half, TOP - .02), (half, line(half) - .01), (0, line(0) - .01), (-half, line(half) - .01)], (0, 0, CELLA_Z0 - .5), (1, 0, 0), (0, 0, 1), .02, .42, WALLING, HYPOTHETICAL)


def cella(mesh, lod):
    """The closed room. Its outline is from the restoration drawing; height, door and pilaster details are assumed."""
    line = TOP + .50 + SLOPE * (COLUMN_X[-1] + SHAFT_R1 + .71 - CELLA_X)
    x, z0, z1 = CELLA_X, CELLA_Z0, CELLA_Z1
    crown = line - .1
    for s in (-1, 1):
        a, b = sorted((s * x, s * (x - WALL)))
        mesh.box((a, 0, z1), (b, crown, z0), WALLING, INFERRED)
        for z in (z0 - .75, z1 + .75):              # corner pilasters
            slab(mesh, (s * (x + .02), z), .16, .78, 0, crown - 1.0, 0, CARVED, INFERRED)
            slab(mesh, (s * (x + .02), z), .26, .92, crown - 2.4, crown - 1.0, 0, CARVED, HYPOTHETICAL)
        c, d = sorted((s * (x - .3), s * (x + .22)))
        mesh.box((c, crown - 1.0, z1 - .22), (d, crown - .45, z0 + .1), STONE, HYPOTHETICAL)
        c, d = sorted((s * (x - .3), s * (x + .50)))
        mesh.box((c, crown - .45, z1 - .5), (d, crown + .05, z0 + .1), CARVED, HYPOTHETICAL)
    mesh.box((-x, 0, z1), (x, crown, z1 + WALL), WALLING, INFERRED)
    prism(mesh, [(-x, crown), (x, crown), (0, crown + SLOPE * x)], (0, 0, z1), (1, 0, 0), (0, 0, 1), 0, WALL, WALLING, HYPOTHETICAL)
    for s in (-1, 1):                               # rear gable with the same mouldings as the sides
        reach = x + .55
        low = crown + SLOPE * (x - reach)
        for y0, y1, grow, color in ((-.42, -.12, .22, STONE), (-.12, .16, .36, CARVED), (.16, .44, .50, CARVED)):
            prism(mesh, [(s * reach, low + y0), (0, crown + SLOPE * x + y0), (0, crown + SLOPE * x + y1), (s * reach, low + y1)], (0, 0, z1), (1, 0, 0), (0, 0, 1), -grow, .3, color, HYPOTHETICAL)
    mesh.box((-x + .3, crown - 1.0, z1 - .22), (x - .3, crown - .45, z1), STONE, HYPOTHETICAL)
    mesh.box((-x + .3, crown - .45, z1 - .5), (x - .3, crown + .05, z1), CARVED, HYPOTHETICAL)
    # Front wall with the door.
    d = DOOR_W / 2
    for a, b in ((-x + WALL, -d), (d, x - WALL)):
        mesh.box((a, 0, DOOR_Z - 1), (b, COLUMN_H + 1.0, DOOR_Z), WALLING, HYPOTHETICAL)
    mesh.box((-d, DOOR_H, DOOR_Z - 1), (d, COLUMN_H + 1.0, DOOR_Z), WALLING, HYPOTHETICAL)
    for a, b, y0, y1 in ((-d - .45, -d, 0, DOOR_H + .45), (d, d + .45, 0, DOOR_H + .45), (-d - .45, d + .45, DOOR_H, DOOR_H + .45)):
        mesh.box((a, y0, DOOR_Z - .1), (b, y1, DOOR_Z + .14), CARVED, HYPOTHETICAL)
    mesh.box((-d - .7, DOOR_H + .45, DOOR_Z - .1), (d + .7, DOOR_H + .85, DOOR_Z + .4), CARVED, HYPOTHETICAL)
    mesh.box((-.1, 0, DOOR_Z - .60), (.1, DOOR_H, DOOR_Z - .55), WOOD, HYPOTHETICAL)     # strip behind the gap between the leaves
    for s in (-1, 1):
        a, b = sorted((s * .004, s * d))
        mesh.box((a, 0, DOOR_Z - .55), (b, DOOR_H, DOOR_Z - .45), WOOD, HYPOTHETICAL)
        for y in (.5, 3.2, 5.9):
            mesh.box((a + .25, y, DOOR_Z - .46), (b - .25, y + 2.3, DOOR_Z - .40), WOOD, HYPOTHETICAL)


def podium(mesh):
    """The outer face. Its core and parts of its walls and mouldings survive."""
    inner, end = STEP_W / 2, PODIUM_FRONT + STEP_L
    y = PODIUM_COURSES
    for y0, y1, grow, color in ((y[4], y[4] + .38, .42, STONE), (y[4] + .38, y[3] - .12, .24, CARVED), (y[3] - .12, y[3], .10, CARVED), (y[3], y[2], 0, WALLING),
                                (y[2], y[2] + .16, .12, CARVED), (y[2] + .16, y[1], .40, CARVED), (y[1], y[0], .05, STONE)):
        mesh.box((-PODIUM_X - grow, y0, PODIUM_BACK - grow), (PODIUM_X + grow, y1, PODIUM_FRONT), color, INFERRED)
        for s in (-1, 1):                           # side walls of the steps
            a, b = sorted((s * (inner - grow * .3), s * (PODIUM_X + grow)))
            mesh.box((a, y0, PODIUM_FRONT - .02), (b, y1, end + grow), color, INFERRED)
    for i in range(STEPS):
        h = -GROUND / (STEPS + 1)
        y0, y1, z = GROUND + h * i, GROUND + h * (i + 1), end - STEP_L * i / STEPS
        mesh.quad((-inner, y0, z), (inner, y0, z), (inner, y1, z), (-inner, y1, z), STEP, INFERRED)
        mesh.quad((-inner, y0, z + .004), (inner, y0, z + .004), (inner, y0 + .014, z + .004), (-inner, y0 + .014, z + .004), GROOVE, INFERRED)
        mesh.quad((-inner, y1, z), (inner, y1, z), (inner, y1, z - STEP_L / STEPS - .02), (-inner, y1, z - STEP_L / STEPS - .02), STEP, INFERRED)


def ground(mesh):
    """Shown only in the 3D viewer: at the site the real ground is there."""
    mesh.quad((-26, GROUND, 24), (26, GROUND, 24), (26, GROUND, -48), (-26, GROUND, -48), PAVING, CONTEXT)


def build(lod):
    mesh = Mesh()
    porch(mesh, lod)
    entablature(mesh, lod)
    pediment(mesh)
    roof(mesh)
    cella(mesh, lod)
    podium(mesh)
    ground(mesh)
    return shade(mesh, (2.8, 4.0)[lod], ROUGHNESS)


def check(v, n, c, f):
    assert np.isfinite(v).all() and f.max() < len(v)
    tri = v[f]
    face = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    flipped = (np.einsum('ij,ij->i', face, n[f].mean(1)) < 0) & (np.linalg.norm(face, axis=1) > 1e-7)
    assert flipped.mean() < .002, f'{flipped.sum()} triangles face the wrong way'
    # What stands today must stay where it was measured.
    solid = v[c[:, 3] == MEASURED]
    for (i, row), top in STANDING.items():
        near = solid[(np.abs(solid[:, 0] - COLUMN_X[i]) < 1.3) & (np.abs(solid[:, 2] - ROW_Z[row]) < 1.3) & (solid[:, 1] < COLUMN_H - .01)]
        assert abs(near[:, 0].mean() - COLUMN_X[i]) < .06 and abs(near[:, 1].max() - min(top, COLUMN_H)) < .3


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(2) as pool:
        lods = list(pool.map(build, (0, 1)))
    for item in lods:
        check(*item[:4])
    write_glb(OUT / 'model.glb', lods, {
        'license': 'Original geometry for TouRathi, from published measurements and openly licensed photographs',
        'evidence': 'COLOR_0 alpha: 255 measured, 170 inferred, 85 hypothetical, 40 surviving platform, 0 viewer-only ground',
        'detail': 'TEXCOORD_0: x ambient occlusion, y roughness'}, 'Great Temple of Amman', 'build_amman_hercules.py')
    print('model.glb', (OUT / 'model.glb').stat().st_size, 'bytes; triangles', [len(x[3]) for x in lods], 'vertices', [len(x[0]) for x in lods])
