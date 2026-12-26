"""Build assets/ar/mafraq-umm-al-jimal-west-church/model.glb: the West Church of Umm al-Jimal.

Plan and sections are Butler's (1913). Heights were measured on five visitors' photographs and
the two photographs he published, all located together with the plan. Shown with the two towers
and the porch, which are later than the church. See docs/ar/RECONSTRUCTION_EVIDENCE.md.
Usage: python tools/ar/build_mafraq_umm_al_jimal_west_church.py
"""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import math

import numpy as np

from build_great_temple import Mesh, shade, write_glb
from build_mafraq_umm_al_jimal_barracks import CONTEXT, HYPOTHETICAL, INFERRED, MEASURED, PLATFORM, Face
from solids import patch

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'mafraq-umm-al-jimal-west-church'

# Frame: middle pier of the standing row of arches, on its south face, at floor level.
# +X is the visitor's right (east, towards the apse), +Z points at the visitor (south).
# --- Butler's plan: 34.95 x 16.1 m here; 35.60 x 16.30 m is also published. ---
WEST, WEST_IN, EAST, EAST_IN = -13.53, -12.64, 17.45, 16.58
SOUTH, SOUTH_IN, NORTH, NORTH_IN = 3.49, 2.62, -12.61, -11.72
ROW = .91                                       # thickness of the two rows of arches
NORTH_ROW = -8.63                               # north face of the north row
CHANCEL, CHANCEL_IN = 11.40, 12.12              # wall with the great arch in front of the apse
ARCHES = ((-11.44, -6.30), (-5.72, -.52), (0, 5.15), (5.55, 11.13))      # at the foot of the arches, above the caps
PIERS = ((-6.32, -5.46), (-.53, .25), (5.03, 5.76))                    # the pillars under them are wider
AXIS = NORTH_ROW / 2
TOWER = -18.15
SOUTH_TOWER, NORTH_TOWER = (-.67, SOUTH), (NORTH, -7.63)
APSE_X, APSE_R = 13.29, 3.35
# --- Measured on the photographs. ---
CAP, CROWN, RISE = 1.90, 4.67, 2.35
CORBEL = (5.25, 5.50)
SILL, HEAD = 6.60, 7.90
WINDOWS = ((-8.87, 1.1, SILL), (-3.35, 1.1, SILL), (2.60, 1.2, 6.80), (8.34, 1.1, SILL))   # the two in the middle still show
EAVE = 8.86                                     # the highest piece of the south row reaches it
MOULDING = (3.62, 3.80)
WEST_AISLE = 6.93
TOWER_STANDS = 6.40
# --- From Butler's section, scaled to the measured heights. ---
AISLE_TOP, RIDGE, SLOPE = 6.35, 10.60, .34
CHANCEL_CROWN, APSE_FLOOR, APSE_SPRING = 5.47, .40, 2.40
TERRACE = 6.02
# --- Not known. ---
TOWER_TOP, PORCH_TOP = 10.80, 5.80

ASHLAR = (103, 97, 90)
ROUGH = (90, 85, 79)
UPPER = (97, 91, 85)                              # the wall above the aisle roofs: smaller, rougher stones
TRIM = (117, 110, 101)
DARK = (44, 40, 38)
SLABS = (95, 90, 84)
TILES = (158, 92, 64)
TIMBER = (104, 76, 52)
VAULT = (124, 112, 102)
FLOOR = (176, 160, 136)
WHITE, RED, OCHRE, BLUE = (222, 211, 186), (150, 72, 56), (200, 156, 88), (86, 96, 104)
PAVING = (170, 150, 124)
STEPS = (112, 106, 99)
FITTINGS = (132, 124, 114)
IRON = (58, 53, 49)
CUT = (72, 68, 63)                               # sunk ground round the crosses, always in shadow
DOOR = (TIMBER, IRON)                             # wood is a guess; only the openings are known
JOINTS = {ASHLAR: (74, 69, 64), ROUGH: (62, 58, 54)}
ROUGHNESS = {ASHLAR: .60, UPPER: .70, ROUGH: .74, TRIM: .58, JOINTS[ASHLAR]: .9, JOINTS[ROUGH]: .9, DARK: .95, SLABS: .95, TILES: .85, TIMBER: .8, VAULT: .9, FLOOR: .6,
             WHITE: .5, RED: .5, OCHRE: .5, BLUE: .5, PAVING: .97, STEPS: .62, FITTINGS: .55, IRON: .6, CUT: .9}

# What stands today or stood on Butler's photographs of 1905: (position along the wall, height).
# Outlines of what stands today, stone by stone, from the photograph of 5 November 2025; the north side and the north tower from older ones.
ROW_STANDS = ((-12.64, 6.45), (-8.9, 6.4), (-8.89, 6.49), (-8.01, 6.49), (-8.0, 6.94), (-7.43, 6.94), (-7.42, 7.22), (-7.12, 7.22), (-7.11, 7.62), (-6.4, 7.62), (-6.39, 7.88), (-6.29, 7.88), (-6.28, 7.68), (-5.95, 7.68), (-5.94, 7.49), (-4.75, 7.49), (-4.74, 7.81), (-4.55, 7.81), (-4.54, 8.36), (-4.43, 8.36), (-4.42, 8.85), (-3.16, 8.85), (-3.15, 8.67), (-2.66, 8.67), (-2.65, 8.43), (-2.28, 8.43), (-2.27, 8.22), (-1.41, 8.22), (-1.4, 8.39), (-0.92, 8.39), (-0.91, 7.88), (-0.1, 7.88), (-0.09, 7.51), (1.97, 7.51), (1.98, 7.88), (2.11, 7.88), (2.12, 8.08), (2.82, 8.08), (2.83, 8.38), (3.22, 8.38), (3.23, 8.01), (3.3, 8.01), (3.31, 7.65), (3.54, 7.65), (3.55, 7.34), (3.63, 7.34), (3.64, 6.98), (5.07, 6.98), (5.08, 7.05), (5.81, 7.05), (5.82, 7.31), (5.96, 7.31), (5.97, 7.65), (6.23, 7.65), (6.24, 7.89), (6.85, 7.89), (6.86, 8.08), (7.09, 8.08), (7.1, 7.88), (7.52, 7.88), (7.53, 7.61), (7.7, 7.61), (7.72, 5.5), (8.2, 5.5), (8.21, 5.12), (11.4, 5.1))
AISLE_STANDS = ((-12.64, .25), (10.54, .25), (10.55, 1.9), (10.85, 1.95), (10.86, 5.42), (11.44, 5.46), (11.45, 5.68), (11.74, 5.87), (12.75, 5.88), (12.76, 6.2), (13.26, 6.2), (13.3, 5.97), (13.95, 5.95), (14.02, 5.6), (17.45, 5.65))
NORTH_STANDS = ((-13.53, .5), (9.8, .5), (9.9, 5.4), (17.45, 5.6))
WEST_STANDS = ((-8.63, 3.9), (-8.06, 3.9), (-8.05, 6.6), (-7.9, 6.6), (-6.73, 7.06), (-6.72, 7.28), (-6.35, 7.33), (-6.34, 8.01), (-5.91, 8.05), (-5.9, 8.46), (-5.22, 8.47), (-5.21, 8.68), (-4.67, 8.7), (-4.66, 9.06), (-3.14, 9.21), (-3.13, 9.53), (-2.41, 9.48), (-2.4, 9.2), (-.88, 9.15), (-.65, 8.9), (0, 8.78))
# The north-west corner stood in 1905 (Butler, ill. 164) and has fallen: in 2025 a modern house is seen there through the second arch.
# Through the first arch the wall is seen up to z = -9.0; from there to -10.9 a pillar hides it.
CORNER_STANDS = ((-12.61, .5), (-8.96, .5), (-8.95, 3.9), (-8.63, 3.9))
SIDE_STANDS = ((0, 6.85), (1.0, 6.92), (2.48, 6.93), (2.49, 6.58), (3.49, 6.53))
EAST_STANDS = ((-12.61, 5.28), (-12.5, 5.3), (-12.49, 5.6), (-4.31, 5.6), (-3.35, 5.67), (-3.34, 6.12), (-.14, 6.13), (-.13, 5.99), (1.23, 5.98), (1.24, 5.77), (1.91, 5.77), (1.92, 5.67), (3.49, 5.67))
SOUTH_TOWER_STANDS = ((-18.15, 1.9), (-17.05, 1.95), (-15.93, 2.15), (-15.57, 2.6), (-14.78, 2.9), (-14.6, 3.5), (-14.45, 4.2), (-14.44, 6.5), (-13.53, 6.53))
NORTH_TOWER_STANDS = ((-12.61, 1.9), (-11.5, 2.2), (-10.3, 2.6), (-9.6, 3.3), (-8.9, 4.1), (-8.4, 4.9), (-7.63, 4.8))
PORCH_STANDS = ((-7.63, 3.0), (-6.1, 1.0), (-2.1, 2.0), (-.67, 3.3))


def hole(a, b, y0, y1, rise=0.0, leaf=False, evidence=None, shape='oval'):
    """shape of an arch: oval, flat (part of a large circle, rise below half the width) or pointed (rise above it)."""
    return dict(a=a, b=b, y0=y0, y1=y1, rise=rise, leaf=leaf, evidence=evidence, shape=shape)


def around(u, width, y0, y1, **more):
    return hole(u - width / 2, u + width / 2, y0, y1, **more)


def head(h, u):
    """Height of the top of an opening."""
    c, w = (h['a'] + h['b']) / 2, (h['b'] - h['a']) / 2
    r, t = h['rise'], min(w, abs(u - c))
    if r and h['shape'] == 'flat':
        R = (w * w + r * r) / (2 * r)
        return h['y1'] - R + math.sqrt(R * R - t * t)
    if r and h['shape'] == 'pointed':
        R = (w * w + r * r) / (2 * w)
        return h['y1'] - r + math.sqrt(max(0.0, R * R - (t + R - w) ** 2))
    return h['y1'] - r + r * math.sqrt(max(0.0, 1 - (t / w) ** 2))


def joints(mesh, face, p, q, base, step, free, evidence, color):
    """Fine lines between the stones. The rows are real in height; the length of each stone is not."""
    half, d = .008, .004
    for k in range(1, 40):
        y = base + step * k
        if free(p + .011, y) and free(q - .011, y) and free((p + q) / 2, y):
            face.quad(mesh, ((p, y - half, d), (q, y - half, d), (q, y + half, d), (p, y + half, d)), color, evidence(y))
        length = .62 + .23 * ((k * 5) % 4) / 3
        for i in range(math.ceil((p - .31 * (k % 3)) / length), math.floor((q - .31 * (k % 3)) / length) + 1):
            u = i * length + .31 * (k % 3) + .07 * ((i * 7 + k * 3) % 5 - 2)
            if p < u < q and all(free(u, t) for t in (y - step + .02, y - step / 2, y - .02)):
                face.quad(mesh, ((u - half, y - step, d), (u + half, y - step, d), (u + half, y, d), (u - half, y, d)), color, evidence(y))


def round_steps(r, lod):
    """Pieces of a half circle: finer for large arches, so that none strays more than 3 mm (at most 36 pieces)."""
    n = min(36, max(16, math.ceil(math.pi / (2 * math.acos(1 - .003 / max(r, .05))))))
    n += n % 2
    return (n, max(8, n // 2 - n // 2 % 2))[lod]


def planks(mesh, face, h, thick, wood, iron, evidence, lod):
    """Closed wooden door of upright planks with two iron bands and a ring; it follows an arched head. leaf=(wood, iron) in hole()."""
    d, n = -thick * .5, max(2, round((h['b'] - h['a']) / .2))
    if lod:
        n = 1 if not h['rise'] else 4
    fine = (3, 2)[lod] if h['rise'] else 1
    step = (h['b'] - h['a']) / n / fine
    for i in range(n * fine):
        a, b = h['a'] + step * i, h['a'] + step * (i + 1)
        y, z, w = h['y0'], head(h, a + 1e-6), d + (.008 if i // fine % 2 and not lod else 0)
        t = head(h, b - 1e-6)
        face.quad(mesh, ((a, y, w), (b, y, w), (b, t, w), (a, z, w)), wood, evidence)
        face.quad(mesh, ((b, y, d - .05), (a, y, d - .05), (a, z, d - .05), (b, t, d - .05)), wood, evidence)
        if not lod and i % fine == 0 and i:                 # the edge that stands out
            q = ((a, y, d), (a, y, d + .008), (a, z, d + .008), (a, z, d))
            face.quad(mesh, q if i // fine % 2 == 0 else q[::-1], wood, evidence)
    if not lod:
        tall = head(h, h['a'] + .01) - h['y0']
        for t in (.16, .84):
            face.box(mesh, h['a'] + .02, h['b'] - .02, h['y0'] + tall * t - .035, h['y0'] + tall * t + .035, d + .008, d + .022, iron, evidence)
        c = (h['a'] + h['b']) / 2
        face.box(mesh, c + .06, c + .12, h['y0'] + min(1.05, tall * .5), h['y0'] + min(1.05, tall * .5) + .1, d + .008, d + .044, iron, evidence)


def grille(mesh, face, h, thick, color, evidence, bar=.02, gap=.14, lod=0):
    """Crossed bars in a window, half way into the wall. A guess unless one was found."""
    if lod:
        return
    d = -thick * .5
    for u in np.arange(h['a'] + gap, h['b'] - gap * .4, gap):
        face.box(mesh, u - bar / 2, u + bar / 2, h['y0'], min(head(h, u - bar), head(h, u + bar)), d - bar / 2, d + bar / 2, color, evidence, True)
    for y in np.arange(h['y0'] + gap, h['y1'] - gap * .4, gap):
        inside = [u for u in np.linspace(h['a'], h['b'], 41) if head(h, u) >= y + bar / 2]
        if inside:
            face.box(mesh, inside[0], inside[-1], y - bar / 2, y + bar / 2, d - bar / 2 - .004, d + bar / 2 + .004, color, evidence, True)


def solid(mesh, face, u0, u1, base, top, thick, color, holes=(), stands=None, rest=INFERRED, cuts=(), ends=False, lod=0, inside=True, cap=True, courses=0.0, sure=MEASURED):
    """Free-standing wall with both sides and openings right through it. top and stands may slope.
    courses: height of the rows of stone whose joints are drawn on the outside.
    sure: evidence of the part below stands; not MEASURED when that height is itself an estimate."""
    high = top if callable(top) else lambda u: top
    line = (lambda u: float(np.interp(u, *zip(*stands)))) if isinstance(stands, tuple) else (lambda u: -9.0 if stands is None else stands)
    marks = {u0, u1, *cuts} | {h[k] for h in holes for k in 'ab'}
    if isinstance(stands, tuple):
        marks |= {s[0] for s in stands}
    for h in holes:
        if h['rise']:
            c, w = (h['a'] + h['b']) / 2, (h['b'] - h['a']) / 2
            n = round_steps(w, lod)
            marks |= {c - w * math.cos(math.pi * i / n) for i in range(1, n)}
            if stands is not None:                  # where the broken edge crosses the arch
                us = np.linspace(h['a'] + 1e-4, h['b'] - 1e-4, 81)
                gap = np.array([line(u) - head(h, u) for u in us])
                for i in np.flatnonzero(gap[1:] * gap[:-1] < 0):
                    marks.add(float(us[i] + (us[i + 1] - us[i]) * gap[i] / (gap[i] - gap[i + 1])))
    marks = sorted(m for m in marks if u0 - 1e-6 <= m <= u1 + 1e-6)
    o = .002                                    # pieces overlap: where they only touch, light shows through as dots

    def sheet(p, q, low, up, evidence):
        c, e = up(q), up(p)
        a, b = min(low(p), e), min(low(q), c)
        if max(c - b, e - a) < .004:
            return
        front = [(p - o, a - o, 0), (q + o, b - o, 0), (q + o, c + o, 0), (p - o, e + o, 0)]
        turn = 0 if c - b > e - a else 3
        face.quad(mesh, front[turn:] + front[:turn], color, evidence)
        if inside:
            back = [(q + o, b - o, -thick), (p - o, a - o, -thick), (p - o, e + o, -thick), (q + o, c + o, -thick)]
            turn = 0 if e - a > c - b else 3
            face.quad(mesh, back[turn:] + back[:turn], color, evidence)

    for a, b in zip(marks, marks[1:]):
        if b - a < 1e-6:
            continue
        for i in range(count := max(1, math.ceil((b - a) / 1.6))):
            p, q = a + (b - a) * i / count, a + (b - a) * (i + 1) / count
            m = (p + q) / 2
            here = sorted((h for h in holes if h['a'] < m < h['b']), key=lambda h: h['y0'])
            floor = lambda u: base
            spans = []
            for h in here:
                spans.append((floor, lambda u, h=h: h['y0']))
                floor = lambda u, h=h: head(h, u)
            spans.append((floor, high))
            for low, up in spans:
                sheet(p, q, low, lambda u, up=up: min(up(u), max(line(u), base)), sure)
                sheet(p, q, lambda u, low=low: max(low(u), min(line(u), high(u))), up, rest)
                # Where the wall is broken off today: its top, hidden inside while the rebuilt part is shown.
                y, z = line(p), line(q)
                if inside and rest != sure and low(m) < line(m) < min(up(m), high(m)) - .02 and min(y, z) > base and y < high(p) and z < high(q):
                    face.quad(mesh, ((p, y, -.003), (q, z, -.003), (q, z, .003 - thick), (p, y, .003 - thick)), color, sure)
            if courses and not lod:
                joints(mesh, face, p, q, base, courses, lambda u, y: y < high(u) - .05 and not any(h['a'] - .01 < u < h['b'] + .01 and h['y0'] - .02 < y < head(h, u) + .02 for h in holes),
                       lambda y: sure if y < line(m) else rest, JOINTS[color])
            for h in here:
                e = h['evidence'] or (sure if line(m) >= h['y1'] - .15 else rest)
                y, z = head(h, p), head(h, q)
                face.quad(mesh, ((p, y, 0), (p, y, -thick), (q, z, -thick), (q, z, 0)), color, e)
                if h['y0'] > base:
                    face.quad(mesh, ((p, h['y0'], -thick), (p, h['y0'], 0), (q, h['y0'], 0), (q, h['y0'], -thick)), color, e)
            if cap:
                face.quad(mesh, ((p, high(p + 1e-6), 0), (q, high(q - 1e-6), 0), (q, high(q - 1e-6), -thick), (p, high(p + 1e-6), -thick)), color, sure if line(m) >= high(m) - .01 else rest)
    for h in holes:
        for u, y, side in ((h['a'], head(h, h['a']), 1), (h['b'], head(h, h['b']), -1)):
            for low, up, e in ((h['y0'], min(y, max(line(u), h['y0'])), sure), (max(h['y0'], min(line(u), y)), y, rest)):
                if up - low > .01:
                    q = ((u, low, 0), (u, low, -thick), (u, up, -thick), (u, up, 0))
                    face.quad(mesh, q if side > 0 else q[::-1], color, h['evidence'] or e)
        if h['leaf']:
            planks(mesh, face, h, thick, *(h['leaf'] if isinstance(h['leaf'], tuple) else (DARK, DARK)), INFERRED, lod)
    if ends:
        for u, side in ((u0, -1), (u1, 1)):
            y = high(u + 1e-6 * -side)
            for low, up, e in ((base, min(y, max(line(u), base)), sure), (max(base, min(line(u), y)), y, rest)):
                if up - low > .01:
                    q = ((u, low, 0), (u, low, -thick), (u, up, -thick), (u, up, 0))
                    face.quad(mesh, q if side > 0 else q[::-1], color, e)
            if courses and not lod:
                edge = Face(face.o + face.a * u, face.n, face.a * side)
                joints(mesh, edge, -thick, 0, base, courses, lambda _, t: t < y - .05, lambda t: sure if t < line(u) else rest, JOINTS[color])


SOUTH_ROW = Face((0, 0, 0), (1, 0, 0), (0, 0, 1))
NORTH_ROW_FACE = Face((0, 0, NORTH_ROW), (1, 0, 0), (0, 0, -1))
SOUTH_SIDE = Face((0, 0, SOUTH), (1, 0, 0), (0, 0, 1))
NORTH_SIDE = Face((0, 0, NORTH), (1, 0, 0), (0, 0, -1))
WEST_FRONT = Face((WEST, 0, 0), (0, 0, 1), (-1, 0, 0))
EAST_END = Face((EAST, 0, 0), (0, 0, 1), (1, 0, 0))
CHANCEL_WALL = Face((CHANCEL, 0, 0), (0, 0, 1), (-1, 0, 0))


def gable(z):
    return EAVE + SLOPE * min(-z, z - NORTH_ROW)


def cross(mesh, face, u, y, d, evidence, r=.15):
    """Raised cross inside a raised ring, cut from the same stone."""
    n, h = 14, .022
    at = lambda q, g: (u + q * math.cos(g), y + q * math.sin(g))
    for i in range(n):
        s, t = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        a, b_, c, e = at(r, s), at(r, t), at(r * .80, t), at(r * .80, s)
        face.quad(mesh, ((*e, d + .004), (*c, d + .004), (*at(0, t), d + .004), (*at(0, s), d + .004)), CUT, evidence)
        face.quad(mesh, ((*a, d + h), (*b_, d + h), (*c, d + h), (*e, d + h)), FITTINGS, evidence)
        face.quad(mesh, ((*a, d), (*b_, d), (*b_, d + h), (*a, d + h)), TRIM, evidence)
        face.quad(mesh, ((*c, d), (*e, d), (*e, d + h), (*c, d + h)), TRIM, evidence)
    w = r * .13
    for along, up in ((w, r * .82), (r * .82, w)):
        face.box(mesh, u - along, u + along, y - up, y + up, d, d + h, FITTINGS, evidence)


def frame(mesh, face, u, width, top, evidence, y0=0.0, proud=.035):
    """Lintel and side posts of a door, a little proud of the wall."""
    face.box(mesh, u - width / 2 - .26, u + width / 2 + .26, top, top + .36, 0, proud, TRIM, evidence)
    for s in (-1, 1):
        a, c = sorted((u + s * width / 2, u + s * (width / 2 + .24)))
        face.box(mesh, a, c, y0, top, 0, proud, TRIM, evidence)


def rows(mesh, lod):
    """Two rows of four arches with the windows of the nave above them. The south row still stands."""
    for face, stands in ((SOUTH_ROW, ROW_STANDS), (NORTH_ROW_FACE, None)):
        known = MEASURED if stands else INFERRED
        arches = [hole(a, b, 0, CROWN, RISE) for a, b in ARCHES]
        solid(mesh, face, WEST_IN, CHANCEL, 0, CORBEL[1], ROW, ASHLAR, arches, stands, lod=lod, cap=False)
        solid(mesh, face, WEST_IN, CHANCEL, CORBEL[1], EAVE, ROW, UPPER, [around(u, w, y, HEAD) for u, w, y in WINDOWS], stands, lod=lod)
        edges = [(WEST_IN, ARCHES[0][0]), *PIERS, (ARCHES[-1][1], CHANCEL)]
        for a, b in PIERS:                                # wider than the foot of the arches, which stand back on the cap
            lo, hi = face.o + face.a * a + face.n * .02, face.o + face.a * b - face.n * (ROW + .02)
            p, q = np.minimum(lo, hi), np.maximum(lo, hi)
            mesh.box((p[0], 0, p[2]), (q[0], CAP - .24, q[2]), ASHLAR, known)
        for k, (a, b) in enumerate(edges):
            left, right = (.11 if k else 0), (.11 if k < 4 else 0)
            for y0, y1, d in ((CAP - .24, CAP - .13, .06), (CAP - .13, CAP, .13)):
                lo = face.o + face.a * (a - left * d / .13) + face.n * d
                hi = face.o + face.a * (b + right * d / .13) - face.n * (ROW + d)
                p, q = np.minimum(lo, hi), np.maximum(lo, hi)
                mesh.box((p[0], y0, p[2]), (q[0], y1, q[2]), TRIM, known)
        for a, b in ARCHES:
            # Ring of long wedge stones, almost flush with the wall.
            c, w = (a + b) / 2, (b - a) / 2
            n = (18, 9)[lod]
            for d in (.012, -ROW - .012):
                for i in range(n):
                    s, t = math.pi * i / n, math.pi * (i + 1) / n
                    at = lambda r, g: (c - (w + r) * math.cos(g), CROWN - RISE + (RISE + r) * math.sin(g), d)
                    q = [at(0, s), at(0, t), at(.42, t), at(.42, s)]
                    face.quad(mesh, q if d > 0 else q[::-1], TRIM, known)
            for u, out in ((a, 1), (b, -1)):
                jamb = Face(face.o + face.a * u, face.n, face.a * out)
                # Butler saw them on some arches only; the one he shows is in the last arch before the apse, on the side towards the door.
                cross(mesh, jamb, -ROW / 2, CAP + .28, 0, MEASURED if stands and u == ARCHES[3][1] else INFERRED)
        # Course of slabs that carried the stone roof of the aisle.
        step = (.55, 2.2)[lod]
        n = round((CHANCEL - WEST_IN) / step)
        for i in range(n):
            a = WEST_IN + (CHANCEL - WEST_IN) * i / n
            face.box(mesh, a + .012, a + (CHANCEL - WEST_IN) / n - .012, *CORBEL, 0, .34 + .03 * ((i * 7) % 3), SLABS, known if a < 8.2 else INFERRED)
        face.box(mesh, WEST - .12, CHANCEL_IN + .12, EAVE - .20, EAVE, 0, .16, TRIM, INFERRED, True)


def coping(mesh, face, u0, u1, y, thick, color, evidence):
    """Closes the top of a wall; lies on the edges of its two sides."""
    for a, b in zip(np.linspace(u0, u1, 9), np.linspace(u0, u1, 9)[1:]):
        face.box(mesh, a, b, y - .02, y + .006, -thick - .006, .006, color, evidence, True)


def aisles(mesh, lod):
    panes = lambda us: [around(u, .73, 2.28, 3.13) for u in us]
    south = panes((8.13, 4.66, .97, -5.10, -8.00)) + [hole(-2.62, -1.47, 0, 2.05, leaf=DOOR), around(-2.04, .45, 3.16, 3.75), around(14.15, .28, 3.77, 4.20)]
    solid(mesh, SOUTH_SIDE, WEST_IN, EAST_IN, 0, AISLE_TOP, SOUTH - SOUTH_IN, ASHLAR, south, AISLE_STANDS, lod=lod)
    north = panes((8.13, 4.64, 1.07, -5.04, -7.95)) + [hole(-2.60, -1.45, 0, 2.05, leaf=DOOR), around(-2.02, .45, 3.16, 3.75), around(15.03, .36, 3.75, 4.22)]
    solid(mesh, NORTH_SIDE, WEST_IN, EAST_IN, 0, AISLE_TOP, NORTH_IN - NORTH, ASHLAR, north, NORTH_STANDS, lod=lod)
    coping(mesh, SOUTH_SIDE, WEST_IN, EAST, AISLE_TOP, SOUTH - SOUTH_IN, ASHLAR, INFERRED)
    coping(mesh, NORTH_SIDE, WEST_IN, EAST, AISLE_TOP, NORTH_IN - NORTH, ASHLAR, INFERRED)
    frame(mesh, SOUTH_SIDE, -2.045, 1.15, 2.05, INFERRED)                 # photographed in 1905, fallen since
    frame(mesh, NORTH_SIDE, -2.025, 1.15, 2.05, INFERRED)
    n = (42, 11)[lod]
    for z0, z1, inner in ((-.05, SOUTH_IN + .05, SOUTH_IN), (NORTH_IN - .05, NORTH_ROW + .05, NORTH_IN)):
        for i in range(n):
            a = WEST_IN + (CHANCEL - WEST_IN) * i / n
            b = a + (CHANCEL - WEST_IN) / n
            mesh.box((a + .006, CORBEL[1], z0), (b - .006, CORBEL[1] + .25, z1), SLABS, INFERRED)
        lo, hi = (inner - .36, inner) if inner > 0 else (inner, inner + .36)
        mesh.box((WEST_IN, CORBEL[0], lo), (CHANCEL, CORBEL[1], hi), SLABS, INFERRED)


def west_front(mesh, lod):
    door = around(AXIS, 1.48, 0, 2.45, leaf=DOOR)
    window = around(-4.25, 1.24, SILL, 8.20, rise=.62)
    thick = WEST_IN - WEST
    solid(mesh, WEST_FRONT, NORTH_ROW, 0, 0, gable, thick, ASHLAR, [door, window], WEST_STANDS, cuts=(AXIS,), ends=True, lod=lod)
    solid(mesh, WEST_FRONT, 0, SOUTH, 0, WEST_AISLE, thick, ASHLAR, (), SIDE_STANDS, ends=True, lod=lod)
    solid(mesh, WEST_FRONT, NORTH, NORTH_ROW, 0, WEST_AISLE, thick, ASHLAR, (), CORNER_STANDS, ends=True, lod=lod)
    for y0, y1, d in ((MOULDING[0], MOULDING[0] + .08, .07), (MOULDING[0] + .08, MOULDING[1], .15)):
        WEST_FRONT.box(mesh, -8.95, SOUTH, y0, y1, 0, d, TRIM, MEASURED)
        WEST_FRONT.box(mesh, NORTH - d, -8.95, y0, y1, 0, d, TRIM, INFERRED)        # on Butler's photograph of 1905, fallen since
    WEST_FRONT.box(mesh, AXIS - 1.02, AXIS + 1.02, 2.45, 2.85, 0, .06, TRIM, MEASURED)
    for s in (-1, 1):
        a, b = sorted((AXIS + s * .74, AXIS + s * 1.0))
        WEST_FRONT.box(mesh, a, b, 0, 2.45, 0, .05, TRIM, MEASURED)
    n = (14, 7)[lod]
    for i in range(n):
        s, t = math.pi * i / n, math.pi * (i + 1) / n
        at = lambda r, g: (-4.25 - r * math.cos(g), 7.58 + r * math.sin(g), .015)
        WEST_FRONT.quad(mesh, (at(.62, s), at(.62, t), at(1.0, t), at(1.0, s)), TRIM, MEASURED)


def east_end(mesh, lod):
    """Apse between two side rooms, all inside one straight wall."""
    solid(mesh, EAST_END, NORTH, SOUTH, 0, AISLE_TOP, EAST - EAST_IN, ASHLAR, [around(2.20, .66, 3.13, 4.30), around(1.17, .62, 1.0, 1.71), around(-10.12, .96, 0, 1.89)], EAST_STANDS, lod=lod, ends=True)
    coping(mesh, EAST_END, NORTH_IN, SOUTH_IN, AISLE_TOP, EAST - EAST_IN, ASHLAR, INFERRED)
    great = around(AXIS, 6.20, 0, CHANCEL_CROWN, rise=3.05)
    solid(mesh, CHANCEL_WALL, NORTH_ROW, 0, 0, gable, CHANCEL_IN - CHANCEL, ASHLAR, [great, around(AXIS, 1.05, SILL, 8.10, rise=.525)], 5.4, cuts=(AXIS,), ends=True, lod=lod)
    solid(mesh, CHANCEL_WALL, 0, SOUTH_IN, 0, AISLE_TOP - .3, CHANCEL_IN - CHANCEL, ASHLAR, [around(1.30, .90, 0, 1.30, leaf=DOOR)], 5.4)
    solid(mesh, CHANCEL_WALL, NORTH_IN, NORTH_ROW, 0, AISLE_TOP - .3, CHANCEL_IN - CHANCEL, ASHLAR, [around(-10.10, .90, 0, 1.85, leaf=DOOR)], 5.4)
    for z, top in ((1.30, 1.30), (-10.10, 1.85)):                          # de Vries saw crosses on the doorways beside the apse
        frame(mesh, CHANCEL_WALL, z, .90, top, INFERRED)
        cross(mesh, CHANCEL_WALL, z, top + .18, .035, INFERRED, .12)
    n = (20, 10)[lod]
    for i in range(n):
        s, t = math.pi * i / n, math.pi * (i + 1) / n
        at = lambda r, g: (AXIS - (3.1 + r) * math.cos(g), CHANCEL_CROWN - 3.05 + (3.05 + r) * math.sin(g), .012)
        CHANCEL_WALL.quad(mesh, (at(0, s), at(0, t), at(.44, t), at(.44, s)), TRIM, INFERRED)
    # Apse: straight part, half cylinder, half dome of light volcanic concrete.
    sides = (24, 12)[lod]
    path = [(CHANCEL_IN, AXIS - APSE_R, 0, 1)] + [(APSE_X + APSE_R * math.sin(a), AXIS - APSE_R * math.cos(a), -math.sin(a), math.cos(a)) for a in np.linspace(0, math.pi, sides + 1)] + [(CHANCEL_IN, AXIS + APSE_R, 0, -1)]
    patch(mesh, [[(x, y, z) for y in (0, APSE_SPRING)] for x, z, _, _ in path], [[(a, 0, b)] * 2 for _, _, a, b in path], ASHLAR, MEASURED)
    rings = np.linspace(0, math.pi / 2, (9, 5)[lod])
    dome, normal = [], []
    for x, z, a, b in path:
        cx = min(x, APSE_X) if x < APSE_X else APSE_X
        dome.append([(cx + (x - cx) * math.cos(t), APSE_SPRING + APSE_R * math.sin(t), AXIS + (z - AXIS) * math.cos(t)) for t in rings])
        normal.append([(a * math.cos(t), -math.sin(t), b * math.cos(t)) for t in rings])
    patch(mesh, dome, normal, VAULT, INFERRED)
    # Three steps, raised floor and a stone bench along the curve.
    for k in range(3):
        mesh.box((CHANCEL + .24 * k - .3, 0, AXIS - 3.1), (EAST_IN, APSE_FLOOR * (k + 1) / 3, AXIS + 3.1), STEPS, INFERRED)
    bench = [(APSE_X + r * math.sin(a), AXIS - r * math.cos(a)) for r, line in ((APSE_R - .42, np.linspace(0, math.pi, sides + 1)), (APSE_R, np.linspace(math.pi, 0, sides + 1))) for a in line]
    for (ax, az), (bx, bz) in zip(bench[:sides], bench[1:sides + 1]):
        mesh.quad((ax, APSE_FLOOR, az), (ax, .85, az), (bx, .85, bz), (bx, APSE_FLOOR, bz), TRIM, INFERRED)
    outer = bench[sides + 1:][::-1]
    for i in range(sides):
        (ax, az), (bx, bz), (cx, cz), (dx, dz) = bench[i], bench[i + 1], outer[i + 1], outer[i]
        mesh.quad((ax, .85, az), (dx, .85, dz), (cx, .85, cz), (bx, .85, bz), TRIM, INFERRED)
    mesh.box((CHANCEL_IN - .02, TERRACE - .16, NORTH_IN - .02), (EAST_IN + .02, TERRACE, SOUTH_IN + .02), SLABS, INFERRED)


def nave_roof(mesh, lod):
    """A piece of the gable gives the slope. How the roof was covered is not known."""
    x0, x1, half = WEST - .15, CHANCEL_IN + .15, -NORTH_ROW / 2 + .42
    low = RIDGE - .36 * half
    for side in (1, -1):
        a, b = np.array([0, low, AXIS + side * half]), np.array([0, RIDGE, AXIS])
        run = b - a
        up = np.array([0, half, side * .36 * half])
        up /= np.linalg.norm(up)
        put = lambda x, t, h: tuple(np.array([x, 0, 0]) + a + run * t + up * h)
        left, right = (x0, x1) if side > 0 else (x1, x0)
        mesh.quad(put(left, 0, 0), put(right, 0, 0), put(right, 1, 0), put(left, 1, 0), TILES, HYPOTHETICAL)
        mesh.quad(put(right, 0, -.12), put(left, 0, -.12), put(left, 1, -.12), put(right, 1, -.12), TIMBER, HYPOTHETICAL)
        mesh.quad(put(left, 0, -.12), put(right, 0, -.12), put(right, 0, 0), put(left, 0, 0), TILES, HYPOTHETICAL)
        for x, s in ((left, 1), (right, -1)):
            q = (put(x, 0, -.12), put(x, 0, 0), put(x, 1, 0), put(x, 1, -.12))
            mesh.quad(*(q if s > 0 else q[::-1]), TILES, HYPOTHETICAL)
        count = (50, 0)[lod]
        for i in range(count):
            c = x0 + .25 + (x1 - x0 - .5) * i / (count - 1)
            p, q = (c - .07, c + .07) if side > 0 else (c + .07, c - .07)
            mesh.quad(put(p, 0, 0), put(c, 0, .07), put(c, 1, .07), put(p, 1, 0), TILES, HYPOTHETICAL)
            mesh.quad(put(c, 0, .07), put(q, 0, 0), put(q, 1, 0), put(c, 1, .07), TILES, HYPOTHETICAL)
            mesh.quad(put(p, 0, -.01), put(q, 0, -.01), put(c + (q - c) * .1, 0, .066), put(c - (c - p) * .1, 0, .066), TILES, HYPOTHETICAL)     # closed at the eaves
    mesh.box((x0, RIDGE - .04, AXIS - .13), (x1, RIDGE + .09, AXIS + .13), TILES, HYPOTHETICAL)
    for x in np.linspace(WEST_IN + 1.9, CHANCEL - 1.9, 8):
        mesh.box((x - .11, EAVE - .06, NORTH_ROW + .3), (x + .11, EAVE + .18, -.3), TIMBER, HYPOTHETICAL)


def towers(mesh, lod):
    """Later than the church and of rougher stone. Their height is a guess."""
    for (z0, z1), stands in ((SOUTH_TOWER, 1.9), (NORTH_TOWER, NORTH_TOWER_STANDS)):
        front = Face((TOWER, 0, 0), (0, 0, 1), (-1, 0, 0))
        mid = (z0 + z1) / 2
        slit = lambda u: [around(u, .36, 8.3, 9.3)]
        near = SOUTH_TOWER_STANDS if z1 > 0 else 4.8
        solid(mesh, front, z0, z1, 0, TOWER_STANDS, .70, ROUGH, (), stands, lod=lod, cap=False)
        outer, inner = (z1, z0) if z1 > 0 else (z0, z1)
        for z, out, h in ((outer, 1 if z1 > 0 else -1, near if z1 > 0 else 1.9), (inner, -1 if z1 > 0 else 1, near)):
            side = Face((0, 0, z), (1, 0, 0), (0, 0, out))
            low = [around(-15.2, .20, 5.0, 5.4)] if z == SOUTH else []
            solid(mesh, side, TOWER, WEST, 0, TOWER_STANDS, .70, ROUGH, low, h, cap=False, lod=lod)
            solid(mesh, side, TOWER, WEST, TOWER_STANDS, TOWER_TOP, .70, ROUGH, slit((TOWER + WEST) / 2), None, HYPOTHETICAL, lod=lod)
        solid(mesh, front, z0, z1, TOWER_STANDS, TOWER_TOP, .70, ROUGH, slit(mid), None, HYPOTHETICAL, lod=lod)
        solid(mesh, Face((WEST, 0, 0), (0, 0, 1), (1, 0, 0)), z0, z1, TOWER_STANDS, TOWER_TOP, .70, ROUGH, (), None, HYPOTHETICAL, lod=lod)
        mesh.box((TOWER + .1, TOWER_TOP - .75, z0 + .1), (WEST - .1, TOWER_TOP - .5, z1 - .1), SLABS, HYPOTHETICAL)
        mesh.box((TOWER - .07, TOWER_TOP - .22, z0 - .07), (WEST + .07, TOWER_TOP - .06, z0 + .02), SLABS, HYPOTHETICAL)
        mesh.box((TOWER - .07, TOWER_TOP - .22, z1 - .02), (WEST + .07, TOWER_TOP - .06, z1 + .07), SLABS, HYPOTHETICAL)
        mesh.box((TOWER - .07, TOWER_TOP - .22, z0 + .02), (TOWER + .02, TOWER_TOP - .06, z1 - .02), SLABS, HYPOTHETICAL)
        mesh.box((WEST - .02, TOWER_TOP - .22, z0 + .02), (WEST + .07, TOWER_TOP - .06, z1 - .02), SLABS, HYPOTHETICAL)
    # Porch between the towers, open to the west under an arch.
    front = Face((TOWER, 0, 0), (0, 0, 1), (-1, 0, 0))
    solid(mesh, front, NORTH_TOWER[1], SOUTH_TOWER[0], 0, PORCH_TOP, .70, ROUGH, [hole(-6.05, -2.08, 0, 4.20, 1.98)], PORCH_STANDS, HYPOTHETICAL, lod=lod)
    mesh.box((TOWER + .1, 5.10, NORTH_TOWER[1] - .02), (WEST, 5.35, SOUTH_TOWER[0] + .02), SLABS, HYPOTHETICAL)


def floor(mesh, lod):
    mesh.quad((WEST_IN, 0, SOUTH_IN), (CHANCEL, 0, SOUTH_IN), (CHANCEL, 0, NORTH_IN), (WEST_IN, 0, NORTH_IN), FLOOR, INFERRED)
    for a, b, c, d in ((TOWER, WEST, NORTH_TOWER[1], SOUTH_TOWER[0]), (WEST, WEST_IN, AXIS - .74, AXIS + .74), (-2.62, -1.47, SOUTH_IN, SOUTH), (-2.60, -1.45, NORTH, NORTH_IN)):
        mesh.quad((a, 0, d), (b, 0, d), (b, 0, c), (a, 0, c), SLABS, INFERRED)      # porch and doorsteps
    for c, d in ((-.02, SOUTH_IN), (NORTH_IN, NORTH_ROW + .02)):                      # the rooms beside the apse
        mesh.quad((CHANCEL, 0, d), (EAST_IN, 0, d), (EAST_IN, 0, c), (CHANCEL, 0, c), FLOOR, INFERRED)
    # The nave had a mosaic of geometric patterns in bright colours. The pattern here is only an example.
    from basilica import screen, table
    from church import carpet
    carpet(mesh, WEST_IN + .45, CHANCEL - .75, NORTH_ROW + ROW + .35, -ROW - .35, .003, (WHITE, BLUE, RED, OCHRE, RED), 9, 3, HYPOTHETICAL,
           border=.55, pattern=None if lod else 'octagons', size=.78)
    # Low screen and altar: usual in churches of this kind, nothing of them was reported here.
    x = CHANCEL + .33
    screen(mesh, (((x, AXIS - 3.02), (x, AXIS - .55)), ((x, AXIS + .55), (x, AXIS + 3.02))), APSE_FLOOR, .85, FITTINGS, HYPOTHETICAL, lod)
    table(mesh, 13.6, AXIS, APSE_FLOOR, FITTINGS, lod)


def footing(mesh):
    """The walls go on below today's ground, so that nothing behind them shows under their edge."""
    front = Face((TOWER, 0, 0), (0, 0, 1), (-1, 0, 0))
    for face, u0, u1 in ((SOUTH_SIDE, TOWER, EAST), (NORTH_SIDE, TOWER, EAST), (EAST_END, NORTH, SOUTH), (front, NORTH, SOUTH)):
        cuts = np.linspace(u0, u1, 13)
        for a, b in zip(cuts, cuts[1:]):
            face.quad(mesh, ((a, -1.2, -.02), (b, -1.2, -.02), (b, .03, -.02), (a, .03, -.02)), ROUGH, PLATFORM)


def ground(mesh):
    """Shown only in the 3D viewer: at the site the real ground is there."""
    x0, x1, z0, z1, y = -34, 32, -24, 30, -.04
    for a, b, c, d in ((x0, x1, SOUTH, z1), (x0, x1, z0, NORTH), (x0, TOWER, NORTH, SOUTH), (EAST, x1, NORTH, SOUTH)):
        nx, nz = max(1, round((b - a) / 8)), max(1, round((d - c) / 8))
        xs, zs = np.linspace(a, b, nx + 1), np.linspace(c, d, nz + 1)
        for p, q in zip(xs, xs[1:]):
            for r, s in zip(zs, zs[1:]):
                mesh.quad((p, y, s), (q, y, s), (q, y, r), (p, y, r), PAVING, CONTEXT)


def build(lod):
    mesh = Mesh()
    rows(mesh, lod)
    aisles(mesh, lod)
    west_front(mesh, lod)
    east_end(mesh, lod)
    nave_roof(mesh, lod)
    towers(mesh, lod)
    floor(mesh, lod)
    footing(mesh)
    ground(mesh)
    return shade(mesh, (1.2, 3.2)[lod], ROUGHNESS)


def check(v, n, c, f):
    assert np.isfinite(v).all() and f.max() < len(v)
    tri = v[f]
    face = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    flipped = (np.einsum('ij,ij->i', face, n[f].mean(1)) < 0) & (np.linalg.norm(face, axis=1) > 1e-7)
    assert flipped.mean() < .002, f'{flipped.sum()} triangles face the wrong way'
    # What stands must stay where it was measured: the piers, their caps and the right-hand corner.
    known = v[c[:, 3] == MEASURED]
    pier = known[(abs(known[:, 0]) < .8) & (abs(known[:, 2] + .45) < .6) & (known[:, 1] < CAP + .001)]
    assert abs(pier[:, 1].max() - CAP) < .01 and abs(pier[pier[:, 1] < .01][:, 0].min() + .53) < .02
    corner = known[known[:, 0] > 16]
    assert abs(known[:, 0].max() - EAST) < .02 and abs(corner[:, 2].max() - SOUTH) < .02
    assert abs(v[c[:, 3] >= HYPOTHETICAL][:, 1].max() - TOWER_TOP) < .02


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(2) as pool:
        lods = list(pool.map(build, (0, 1)))
    for item in lods:
        check(*item[:4])
    write_glb(OUT / 'model.glb', lods, {
        'license': 'Original geometry for TouRathi, from published measurements and openly licensed photographs',
        'evidence': 'COLOR_0 alpha: 255 measured, 170 inferred, 85 hypothetical, 40 surviving platform, 0 viewer-only ground',
        'detail': 'TEXCOORD_0: x ambient occlusion, y roughness'}, 'The West Church, Umm al-Jimal', 'build_mafraq_umm_al_jimal_west_church.py')
    print('model.glb', (OUT / 'model.glb').stat().st_size, 'bytes; triangles', [len(x[3]) for x in lods], 'vertices', [len(x[0]) for x in lods])
