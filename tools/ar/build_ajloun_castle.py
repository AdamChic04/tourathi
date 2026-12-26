"""Build assets/ar/ajloun-castle/model.glb: Ajloun Castle after its enlargement of 1214-15.

Plan and lost tops: C. N. Johns, Medieval 'Ajlun I, QDAP 1 (1932), pls XXI and XXIII. The corner points below were read off
the plan (PLAN units, 19.13 to the metre) and are turned here so that the entrance front faces the visitor.
What stands today, and where the stonework meets the rock, was measured on three photographs laid on that plan. Not published.
Numbers and sources: docs/ar/research/ajloun-castle-ayyubid-phases.md
Usage: python tools/ar/build_ajloun_castle.py
"""
from pathlib import Path
import math

import numpy as np

from build_mafraq_umm_al_jimal_barracks import Face
from church import HYPOTHETICAL, INFERRED, MEASURED, PLATFORM, Mesh, around, finish, hole, save, solid
import plan
from fort import battlement

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'ajloun-castle'

# 0 is the left front corner of the gate tower (Johns no. 7) at the height of the gate sill.
UNIT, ZERO = 19.13, np.array([612.0, 1410.0])
ALONG = np.array([1455 - 612, 1278 - 1410.0])
ALONG /= np.linalg.norm(ALONG)


def at(p):
    d = (np.asarray(p, float) - ZERO) / UNIT
    return float(d @ ALONG), float(d @ np.array([-ALONG[1], ALONG[0]]))


# Johns gives heights above his level I. The photographs put that level about 4.6 metres above the gate sill, not on it: his height of
# the south tower and his height of the split tower, each counted from the rock, both lead there.
LEVEL = 4.6
# Left front corner of the gate tower: on photographs 26 and 2 it stands 0.3 metres further out than on the plan, which is read to 0.3 metres.
CORNER = (612.9, 1415.7)
# Where no photograph shows the foot of a wall, it follows the rock, which climbs to the west: Johns has it about 8 metres above the
# sill under towers 3 and 4. Rock at the corners, for the sides that are hidden: a guess between those two.
CORNERS = {(25, 650): .7, (212, 628): 3.8, (236, 888): 3.4, (492, 862): 4.5, (513, 995): 2.4, (835, 1352): 3.3, CORNER: 2.9, (780, 1140): 7.8, (558, 1190): 7.0,
           (1455, 1278): 1.0, (1293, 1310): 2.2, (1262, 1155): 4.2, (1420, 1122): 4.2, (830, 1302): 5.5, (765, 1140): 7.8, (1285, 1255): 5.0, (1335, 1143): 6.5,
           (230, 890): 3.0, (440, 850): 5.0, (543, 862): 6.5, (697, 820): 8.0}
WEST = 8.2


def back(p, q, share, depth):
    """Point on the way from p to q, set back into the building by some metres."""
    p, q = np.array(p, float), np.array(q, float)
    d = q - p
    n = np.array([-d[1], d[0]]) / np.linalg.norm(d)
    return tuple(p + d * share + n * depth * UNIT)


# The wall between the south tower and the gate tower stands back by about half a metre beside the gate tower (seen on photograph 26).
P, Q = (558, 1190), (513, 995)
RECESS = [back(P, Q, 0, .5), back(P, Q, .43, .5), back(P, Q, .43, 0)]
# Outline (clockwise on the plan), foot, roof, height that stands today on the sides no photograph shows (a guess), evidence above that.
# Roofs are 2.3 metres below the tops of the battlements. Tower 8 is raised 1.3 metres more: its highest corner still stands at 26.
TOWERS = {
    7: ([(558, 1190), (780, 1140), (835, 1352), CORNER], 2.5, 18.4 + LEVEL, 14.5, HYPOTHETICAL),
    8: ([(1262, 1155), (1420, 1122), (1455, 1278), (1293, 1310)], 1.0, 19.7 + LEVEL, 16.0, INFERRED),
    13: ([(25, 650), (212, 628), (236, 888), (492, 862), (513, 995), (75, 1045)], .2, 20.1 + LEVEL, 14.0, INFERRED),
    1: ([(487, 683), (640, 630), (697, 820), (543, 862)], 2.0, 21.6 + LEVEL, 15.0, INFERRED),
    2: ([(490, 60), (675, 47), (690, 240), (505, 250)], 0, 24.0 + LEVEL, 5.0, HYPOTHETICAL),
    3: ([(908, 95), (1094, 95), (1088, 275), (908, 275)], 3.6, 25.4 + LEVEL, 8.0, HYPOTHETICAL),
    4: ([(1077, 655), (1285, 652), (1290, 868), (1077, 865)], 3.6, 25.4 + LEVEL, 9.0, HYPOTHETICAL)}
WINGS = {
    'curtain': ([(712, 935), (1077, 868), (1242, 868), (1335, 1143), (1285, 1255), (835, 1352), (830, 1302), (765, 1140)], 3.3, 19.0, 5.0, INFERRED),
    'keep': ([(675, 75), (908, 98), (908, 275), (1060, 278), (1160, 655), (1077, 655), (1077, 865), (712, 935), (697, 820), (640, 630), (605, 600), (560, 250), (690, 240)],
             3.0, 23.0, 9.0, INFERRED),
    'outer': ([(160, 73), (355, 60), (440, 850), (230, 890)], .5, 9.4 + LEVEL, 5.0, HYPOTHETICAL),
    'inner': ([(355, 60), (490, 50), (560, 660), (487, 683), (543, 862), (440, 850)], .5, 6.4 + LEVEL, 3.0, HYPOTHETICAL),
    'ward': ([(543, 862), (697, 820), (765, 1140), *RECESS, (513, 995), (492, 862)], 1.8, 21.0, 5.0, INFERRED)}
# Measured on the photographs, for each side they show: where the stonework meets the rock, the top of what stands, openings
# (left, right, sill, head). All (metres from the left end as seen from outside, height). Good to about half a metre.
# The split tower 8 was read on two photographs that differ by .9 metre along its left side; the edge lies between them, closer to photograph 26.
def broken(*line, row=.66):
    """Broken edge that goes up or down stone by stone: a steep line becomes steps as high as a row."""
    out = [line[0]]
    for (a, y), (b, z) in zip(line, line[1:]):
        n = round(abs(z - y) / row) if b - a > .05 and abs(z - y) > 1.2 * (b - a) else 0
        for k in range(n):
            u, v = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
            t = y + (z - y) * (k + 1) / n
            out += [(u + .006, t), (v, t)] if z < y else [(v - .006, y + (z - y) * k / n), (v, t)]
        if not n:
            out.append((b, z))
    return tuple(out)


SEEN = {
    (13, 4): (((0, -2.4), (6.5, -2.4), (11.6, -1.7), (16.1, -.6), (19.5, .3), (23.0, 1.6)),
              ((0, 21.3), (.7, 21.5), (13.3, 21.6), (14.3, 22.6), (16.5, 23.4), (18.5, 24.6), (20.0, 25.0), (22.0, 24.8), (23.04, 24.4)), ((7.54, 7.69, 13.3, 14.6), (15.33, 15.47, 13.2, 14.6), (15.11, 15.25, 7.2, 8.5), (6.64, 7.80, 7.2, 8.4))),
    (13, 5): (((0, .7), (18.5, .2), (20.8, -2.4)), ((0, 24.3), (.4, 24.6), (12.2, 24.4), (14.5, 23.5), (17.4, 23.2), (18.6, 22.2), (20.81, 21.1)), ((8.8, 9.35, 20.5, 21.9), (7.2, 7.34, 6.9, 7.85))),
    (7, 2): (((0, 2.9), (12.0, 3.3)), ((0, 19.0), (4.2, 19.2), (4.9, 18.8), (5.4, 18.4), (6.0, 18.5), (6.8, 19.5), (7.6, 19.9), (12.05, 19.9)), ((5.4, 6.6, 11.4, 12.6), (5.55, 5.75, 5.1, 6.4))),
    (7, 3): (((0, 2.5), (12.15, 2.9)), ((0, 19.7), (.9, 19.8), (1.0, 20.2), (2.0, 20.3), (2.4, 20.8), (4.2, 20.7), (5.0, 19.9), (5.7, 18.4), (8.6, 18.4), (8.8, 18.7), (10.9, 18.8), (12.15, 19.0)), ((5.7, 6.8, 12.3, 13.4),)),
    (8, 2): (((0, 2.2), (8.6, 1.0)), broken((0, 10.8), (2.85, 11.1), (3.0, 12.0), (3.75, 17.6), (4.6, 23.9), (8.6, 24.1)), ()),
    (8, 3): (((0, 3.3), (8.3, 2.2)), broken((0, 25.1), (1.3, 25.1), (1.8, 23.9), (2.4, 22.4), (2.45, 21.9), (3.6, 21.7), (3.65, 21.0), (4.4, 20.6), (4.45, 19.7), (5.2, 19.4), (5.22, 15.5), (5.65, 13.8), (5.95, 12.1), (6.3, 10.8), (8.3, 10.7)), ()),
    (4, 2): (((0, 8.2), (11.1, 8.2)), ((0, 28.0), (4.2, 28.0), (6.0, 24.0), (7.1, 22.9), (8.5, 19.8), (11.1, 19.8)), ()),
    ('curtain', 4): (((0, 3.7), (9.7, 4.2), (15.2, 4.0), (24.1, 3.3)), ((0, 9.8), (24.1, 10.3)), ((6.4, 6.6, 6.6, 7.7), (13.25, 13.45, 6.6, 7.7), (21.1, 21.3, 6.6, 7.6))),
    ('keep', 6): (((0, 8.2), (19.4, 8.2)), ((0, 23.4), (13.0, 23.4), (14.5, 24.7), (19.4, 24.7)), ()),
    ('ward', 5): (((0, 1.8), (6.0, 2.1)), ((0, 21.6), (3.0, 21.4), (4.3, 21.1), (4.7, 21.5), (5.4, 21.4), (5.96, 20.9)), ((2.41, 3.05, 17.75, 18.9), (3.09, 3.23, 14.95, 16.35), (1.94, 2.08, 12.15, 13.25), (.47, .61, 7.1, 8.1))),
    ('ward', 4): (((0, 2.1), (.5, 2.1)), ((0, 20.9), (.5, 20.9)), ()),
    ('ward', 3): (((0, 2.1), (4.46, 2.4)), ((0, 20.9), (.85, 20.8), (1.1, 19.9), (2.0, 19.8), (2.4, 19.5), (4.46, 19.4)), ((2.45, 2.59, 14.7, 15.4),))}
# Below the front left corner of the gate a tongue of masonry fills a gap in the rock.
GATE_LEFT = ((0, -1.75), (.44, -1.75), (.45, -.46), (3.24, -.29), (4.1, -.6), (5.3, -.5)), ((0, 9.7), (1.0, 9.3), (1.8, 7.6), (3.1, 6.4), (5.3, 5.9))
WAY_LEFT = (((0, 2.43), (.9, 2.55), (3.7, 2.46), (5.7, 2.29), (7.25, 1.8), (7.4, .93), (11.25, .38), (11.55, -.25), (12.45, -.32), (12.46, -1.78), (13.85, -1.75)),
            ((0, 7.7), (1.0, 8.65), (2.7, 9.3), (4.35, 9.45), (5.65, 8.85), (8.2, 9.05), (11.9, 9.17), (12.8, 9.6), (13.85, 9.6)),
            ((1.85, 1.99, 5.05, 6.3), (3.7, 4.9, 4.6, 6.55), (7.48, 7.62, 4.0, 5.15), (10.63, 10.77, 2.35, 3.4)))
GATE_FRONT = ((0, 5.7), (3.4, 6.2), (3.5, 7.3), (5.1, 7.3), (5.6, 6.9))        # photograph 33, about 0.3 metres
WAY = [(473.5, 1096.5), (558, 1190), (612, 1345), (497, 1360)]
GATE = [(497, 1360), (612, 1345), (620, 1445), (514, 1460)]
PARAPET, MERLON = 1.1, 1.2
GATE_TOP, WAY_TOP, GALLERY = 10.0, 9.8, 10.6
BOSSED = {(13, 4), (13, 5), (7, 2), (7, 3), (8, 2), (8, 3), ('ward', 5), ('ward', 4), ('ward', 3), ('curtain', 4)}     # sides that visitors see from the forecourt

WALL = (204, 170, 124)                          # behind the rough blocks: their smooth margins
BLOCKS = (202, 168, 122), (194, 162, 118), (182, 158, 124), (170, 158, 134)        # the last one: weathered grey, most of it near the broken tops
STONE, PALE, ROOF, ROCK, DARK = (206, 172, 126), (218, 190, 150), (190, 166, 128), (184, 166, 138), (62, 50, 40)
WOOD, IRON = (104, 76, 50), (66, 60, 56)
CORE = (186, 164, 132)                          # broken ends and tops: smaller, weathered stones
ROUGHNESS = {STONE: .92, PALE: .88, ROOF: .96, ROCK: .97, DARK: .95, WOOD: .85, IRON: .6, WALL: .9, CORE: .95, **{b: .95 for b in BLOCKS}}


def edges(points):
    return plan.edges([at(p) for p in points])


def roof(mesh, points, y, evidence):
    plan.roof(mesh, [at(p) for p in points], y, ROOF, evidence)


class Footed(Face):
    """Side of a wall that ends on sloping rock: nothing reaches below the line."""

    def __init__(self, face, run, line):
        super().__init__(face.o, face.a, face.n)
        self.line = tuple((run - u, y) for u, y in line[::-1])
        self.cuts = tuple(u for u, _ in self.line if .02 < u < run - .02)        # walls are cut where the line bends

    def quad(self, mesh, corners, color, evidence):
        low = [float(np.interp(u, *zip(*self.line))) for u, _, _ in corners]
        if any(y > l + .004 for (_, y, _), l in zip(corners, low)):
            super().quad(mesh, [(u, max(y, l), d) for (u, y, d), l in zip(corners, low)], color, evidence)


def under(mesh, face):
    """The rock below a wall. The app does not draw it, but it hides what stands behind it, as the real rock does."""
    plain = Face(face.o, face.a, face.n)
    for (a, y), (b, z) in zip(face.line, face.line[1:]):
        if b - a > .02:
            plain.quad(mesh, ((a, -7, -.1), (b, -7, -.1), (b, z + .03, -.1), (a, y + .03, -.1)), ROCK, PLATFORM)


def turned(run, line):
    """Outlines run from right to left as seen from outside; the measurements from left to right."""
    return tuple((min(run, max(0, run - u)), y) for u, y in line[::-1])


def turned_free(run, line):
    """The same for lines that reach past the ends of a side."""
    return tuple((run - u, y) for u, y in line[::-1])


def bossed(mesh, face, run, foot, top, stands, rest, holes, seed, course, length, out=0.0, clear=()):
    """Rough blocks with a smooth margin (Johns p. 28), one low cushion each. Rows and sizes are like the real ones, not copies of them.
    About one in ten is dressed flat. foot, stands: lines or heights; clear: places that stay smooth (from, to, low, high)."""
    line = lambda l: (lambda u: float(np.interp(u, *zip(*l)))) if isinstance(l, tuple) else (lambda u: l)
    foot, stands = line(foot), line(stands)
    rng = np.random.default_rng(seed)
    low = min(foot(u) for u in np.linspace(0, run, 60))
    rows = max(1, round((top - low) / course))
    step = (top - low) / rows
    levels = low + step * (np.arange(rows + 1) + np.r_[0, rng.uniform(-.07, .07, rows - 1), 0])       # rows are 0.6 to 0.75 metres high (Johns p. 28)
    turn = np.array([face.a, (0, 1, 0), face.n], float)
    m, slant = .03, .09

    def stone(a, b, y0, y1, proud):
        d = rng.uniform(.05, .12) * proud if rng.random() > .1 else .02
        k = min(slant, (b - a) * .3)
        q = [(a + m, y0 + m, 0), (b - m, y0 + m, 0), (b - m, y1 - m, 0), (a + m, y1 - m, 0),
             (a + m + k, y0 + m + slant, d), (b - m - k, y0 + m + slant, d), (b - m - k, y1 - m - slant, d), (a + m + k, y1 - m - slant, d)]
        s = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        n = [(x * .8, y * .8, .5) for x, y in s] + [(x * .22, y * .22, 1) for x, y in s]
        f = [(4, 5, 6), (4, 6, 7)] + [t for j in range(4) for t in ((j, (j + 1) % 4, (j + 1) % 4 + 4), (j, (j + 1) % 4 + 4, j + 4))]
        f = [t[::-1] for t in f] if np.linalg.det(turn) < 0 else f
        points = np.asarray(face.o, float) + np.array(q) @ turn + np.asarray(face.n, float) * out
        level = MEASURED if y1 <= min(stands(a), stands(b)) + .1 else rest
        grey = .06 + .36 * min(1, max(0, 1 - (min(stands(a), stands(b)) - y1) / 5)) if level == MEASURED else 0
        tone = 3 if rng.random() < grey else rng.choice(3, p=(.5, .35, .15))
        mesh.add(points, np.array(n) @ turn, f, BLOCKS[tone], level)

    for i in range(rows):
        y0, y1, proud = levels[i], levels[i + 1], rng.uniform(.8, 1.25)
        gaps = [(h['a'] - .06, h['b'] + .06) for h in holes if h['y0'] < y1 and h['y1'] > y0] + [(a, b) for a, b, c, d in clear if c < y1 and d > y0]
        u, left = 0.0, []
        while u < run - .25 or left:
            if left:                            # the lost half of a stone that was cut at the broken edge
                (a, b), left = left[0], left[1:]
                stone(a, b, y0, y1, proud)
                continue
            v = u + length * (rng.uniform(.65, 1.05) if rng.random() < .65 else rng.uniform(1.05, 2.0))
            v = run if run - v < .45 else v
            a, b = u, v
            for g, h in gaps:
                if a < h and b > g:
                    a, b = (h, b) if g - a < b - h else (a, g)
            u = v
            if b - a < .3 or max(foot(a), foot(b)) > y0 + .1:
                continue
            us = np.linspace(a, b, 21)
            there = np.array([stands(t) >= y1 - .1 for t in us])
            if there.any() and not there.all() and (there[0] != there[-1]):
                cut = float(us[there].max() if there[0] else us[there].min())
                if min(cut - a, b - cut) > .3:
                    left = [(cut, b)]
                    b = cut
            stone(a, b, y0, y1, proud)


def standing(mesh, face, run, line, color, free, thick=2.0):
    """Broken top, back and free ends (left, right) of a wall that stands today, hidden while the rebuilt part is shown. Johns gives 2 to 3 metres of thickness."""
    line = [(min(max(u, .01), run - .01), y - .01) for u, y in line]
    for (a, y), (b, z) in zip(line, line[1:]):
        if b - a > .01:
            face.quad(mesh, ((a, y, -.01), (b, z, -.01), (b, z, -thick), (a, y, -thick)), color, MEASURED)
            face.quad(mesh, ((b, -9, -thick), (a, -9, -thick), (a, y, -thick), (b, z, -thick)), color, MEASURED)
        elif abs(z - y) > .05:                  # a step in the top
            q = ((a, y, -.01), (a, y, -thick), (a, z, -thick), (a, z, -.01))
            face.quad(mesh, q[::-1], color, MEASURED)      # looks away from the wall whether the top steps up or down
    for (u, y), side, open_ in ((line[0], 1, free[0]), (line[-1], -1, free[1])):
        u += side * .12
        q = ((u, -9, 0), (u, -9, -thick), (u, y, -thick), (u, y, 0))
        if open_:
            face.quad(mesh, q[::-1] if side > 0 else q, color, MEASURED)


def shell(mesh, face, u, y, r, evidence):
    """Half-round niche head carved like a shell, above an arrow slit."""
    n = 10
    p = [(u + r * math.cos(math.pi * i / n), y + r * math.sin(math.pi * i / n), (.07, .03)[i % 2]) for i in range(n + 1)]
    for a, b in zip(p, p[1:]):
        face.quad(mesh, ((u, y, .02), a, b, (u, y, .02)), PALE, evidence)
        face.quad(mesh, ((a[0], a[1], 0), (a[0] * 1.0 + .12 * (a[0] - u), a[1] + .12 * (a[1] - y), 0), (b[0] + .12 * (b[0] - u), b[1] + .12 * (b[1] - y), 0), b)[::1], PALE, evidence)


def openings(kind, run, foot, top):
    """Arrow slits, and the larger windows that were added later. Their places are only partly known."""
    e = HYPOTHETICAL
    slit = lambda u, y: around(u, .14, y, y + 1.3, evidence=e)
    out = []
    if kind in TOWERS and run > 7:
        out += [slit(run / 2, foot + 2.5), around(run / 2, .9, foot + 7, foot + 8.2, evidence=e)]
        if top > 17:
            out += [slit(run * .3, top - 5), slit(run * .7, top - 5)]
    elif run > 12:
        out += [slit(u, max(1.6, foot + 2.4)) for u in np.arange(4, run - 2, 5.2)]
    return [h for h in out if h['y1'] < top - .5]


def block(mesh, kind, spec, lod):
    points, foot, top, stands, rest = spec
    for i, (face, run) in enumerate(edges(points)):
        ends = [CORNERS.get(q, WEST) for q in (points[i], points[(i + 1) % len(points)])]
        base, high, holes = min(ends), stands, openings(kind, run, max(ends), top)
        if (kind, i) in SEEN:
            line, tops, seen = SEEN[kind, i]
            face, base, high = Footed(face, run, line), min(y for _, y in line), turned(run, tops)
            holes = [hole(run - b, run - a, y0, y1, evidence=MEASURED) for a, b, y0, y1 in seen]
        else:
            face = Footed(face, run, ((0, ends[1]), (run, ends[0])))
        under(mesh, face)
        rough = (kind, i) in BOSSED and not lod
        solid(mesh, face, 0, run, base, top, 1.4, WALL if rough else STONE, holes, high, rest, cuts=face.cuts, lod=lod, inside=False, cap=False)
        if (kind, i) in SEEN:
            standing(mesh, face, run, high, CORE, [(kind, (i + k) % len(points)) not in SEEN for k in (-1, 1)], 2.0)
        if rough:
            smooth = {(13, 4): ((7.1, 8.3, 14.6, 15.5), (6.6, 8.9, 8.45, 9.7)), (13, 5): ((6.7, 7.8, 7.8, 8.8), (15.1, 16.1, 7.9, 8.9))}.get((kind, i), ())
            smooth = [(run - b, run - a, c, d) for a, b, c, d in smooth]
            bossed(mesh, face, run, turned(run, SEEN[kind, i][0]), top, high, rest, holes, 50 + 7 * i + len(str(kind)) + int(top), .66, .93, clear=smooth)
            if (kind, i) == (13, 4):
                shell(mesh, face, run - 7.7, 14.85, .48, MEASURED)
                # A smooth long stone half-way up, over the window: where Johns (p. 27, fig. 8) has the inscription of 1214-15. That it is this stone is our reading.
                face.box(mesh, run - 8.75, run - 7.0, 8.8, 9.5, 0, .05, PALE, INFERRED, True)
                for a, b, c, d in ((8.75, 7.0, 9.42, 9.5), (8.75, 7.0, 8.8, 8.88), (8.75, 8.67, 8.8, 9.5), (7.08, 7.0, 8.8, 9.5)):
                    face.box(mesh, run - a, run - b, c, d, .05, .075, PALE, INFERRED, True)
            if (kind, i) == (13, 5):
                for u, y in ((7.25, 8.05), (15.6, 8.15)):
                    shell(mesh, face, run - u, y, .42, MEASURED)
        for h in holes:
            d = -.1 if h['b'] - h['a'] < .3 else -.5              # arrow slits are cut slanting: they look black from the side too
            face.quad(mesh, ((h['a'], h['y0'], d), (h['b'], h['y0'], d), (h['b'], h['y1'], d), (h['a'], h['y1'], d)), DARK, h['evidence'] or rest)
        solid(mesh, face, 0, run, top, top + PARAPET, .6, STONE, (), None, rest, ends=True, lod=lod)
        battlement(mesh, face, 0, run, top + PARAPET, MERLON, 2.4, .6, .6, STONE, rest)
    roof(mesh, points, top, rest)


def gallery(mesh, face, a, b, centres, standing, line, lod):
    """Gallery on stone brackets for throwing things on attackers. a, b: ends on the face; standing: brackets that are still there; line: what stands of it, or nothing."""
    for u in centres:
        e = MEASURED if u in standing else INFERRED
        for j in range(3):
            face.box(mesh, u - .22, u + .22, 5.3 + .28 * j, 5.58 + .28 * j, 0, .26 * (j + 1), PALE, e)
    top = lambda u: float(np.interp(u, *zip(*line))) if line else 0.0
    marks = sorted({a, b, *(u for u, _ in line or () if a < u < b)})
    face.quad(mesh, ((a, 6.14, 0), (a, 6.14, .82), (b, 6.14, .82), (b, 6.14, 0))[::-1], DARK, INFERRED)
    for p, q in zip(marks, marks[1:]):
        u, v = max(6.14, min(GALLERY, top(p + 1e-6))), max(6.14, min(GALLERY, top(q - 1e-6)))
        if max(u, v) > 6.2:
            face.quad(mesh, ((p, 6.14, .82), (q, 6.14, .82), (q, v, .82), (p, u, .82)), PALE, MEASURED)
            face.quad(mesh, ((p, u, .82), (q, v, .82), (q, v, 0), (p, u, 0)), PALE, MEASURED)
            face.quad(mesh, ((q, 6.14, 0), (p, 6.14, 0), (p, u, 0), (q, v, 0)), PALE, MEASURED)       # its back, where the wall behind it has fallen
        if min(u, v) < GALLERY - .05:
            face.quad(mesh, ((p, u, .82), (q, v, .82), (q, GALLERY, .82), (p, GALLERY, .82)), PALE, INFERRED)
        face.quad(mesh, ((p, GALLERY, .82), (q, GALLERY, .82), (q, GALLERY, 0), (p, GALLERY, 0)), PALE, INFERRED)
    for u, turn in ((a, 1), (b, -1)):
        t = max(6.14, min(GALLERY, top(u)))
        for low, up, e in ((6.14, t, MEASURED), (t, GALLERY, INFERRED)):
            if up - low > .02:
                q = ((u, low, 0), (u, low, .82), (u, up, .82), (u, up, 0))
                face.quad(mesh, q[::turn], PALE, e)


def gate(mesh, lod):
    rough = not lod
    for i, (face, run) in enumerate(edges(GATE)):
        # The front (2) runs from right to left as the visitor sees it.
        door = [hole(run - 4.1, run - 2.0, 0, 3.7, rise=1.5, leaf=(WOOD, IRON), evidence=MEASURED)] if i == 2 else []
        base, stands = -.4, 6.0
        if i < 2:                                   # hidden sides, on rising rock
            face = Footed(face, run, ((0, (.1, -.4)[i]), (run, .1)))
        if i == 2:
            face, base, stands = Footed(face, run, ((0, -1.75), (.44, -1.75), (.45, -.5), (run, -.5))), -1.75, turned(run, GATE_FRONT)
        slit = []
        if i == 3:
            face, base, stands = Footed(face, run, GATE_LEFT[0]), min(y for _, y in GATE_LEFT[0]), turned(run, GATE_LEFT[1])
            slit = [hole(run - .64, run - .5, 1.25, 2.6, evidence=MEASURED)]
        under(mesh, face)
        solid(mesh, face, 0, run, base, GATE_TOP, 1.0, WALL if rough and i == 3 else PALE, door + slit, stands, INFERRED, cuts=getattr(face, 'cuts', ()), lod=lod)
        for h in slit:
            face.quad(mesh, ((h['a'], h['y0'], -.1), (h['b'], h['y0'], -.1), (h['b'], h['y1'], -.1), (h['a'], h['y1'], -.1)), DARK, MEASURED)
        battlement(mesh, face, 0, run, GATE_TOP, 1.0, 1.2, .5, .5, PALE, HYPOTHETICAL)
        plain = Face(face.o, face.a, face.n)
        if i == 3:
            # Five openings here and four over the arch: Johns counts nine. The four brackets on the left stand, with the wall above them.
            line = ((-.95, 10.4), (-.4, 10.4), (.7, 10.05), (1.47, 8.55), (2.1, 7.4), (2.9, 6.7), (3.8, 6.2), (6.2, 6.14))
            own = [-.34, .55, 1.44, 2.33, 3.6, 4.9]
            gallery(mesh, plain, -.82, run + .95, [run - u for u in own], [run - u for u in own[:4]], turned_free(run, line), lod)
            face.quad(mesh, ((run - .06, 6.7, .825), (run + .06, 6.7, .825), (run + .06, 7.2, .825), (run - .06, 7.2, .825)), DARK, MEASURED)
            if rough:
                bossed(mesh, face, run, turned(run, GATE_LEFT[0]), 5.25, 5.9, INFERRED, slit, 91, .47, .72)
                bossed(mesh, plain, run + .9, 6.2, GALLERY, turned_free(run, line), INFERRED, (), 92, .47, .72, out=.82, clear=((run - .3, run + .3, 6.5, 7.4),))
        if i == 2:
            own = [run - .28, run - 1.54, run - 2.8, run - 4.06, .28]
            gallery(mesh, plain, 0, run, own, own[3:], None, lod)
            for u in (run - 1.5, run - 4.1):
                face.quad(mesh, ((u - .06, 7.4, .825), (u + .06, 7.4, .825), (u + .06, 8.1, .825), (u - .06, 8.1, .825)), DARK, HYPOTHETICAL)
            face.quad(mesh, ((run - 4.1, .01, -3), (run - 4.1, .01, 0), (run - 2.0, .01, 0), (run - 2.0, .01, -3)), ROOF, INFERRED)
    roof(mesh, GATE, GATE_TOP - 1.1, INFERRED)
    for i, (face, run) in enumerate(edges(WAY)):
        base, stands, holes = -.4, 4.5, []
        if i < 3:
            face = Footed(face, run, ((0, 4.5), (run, 4.5 if i else 2.6)) if i < 2 else ((0, 1.6), (run, 4.5)))
        if i == 3:
            face, base, stands = Footed(face, run, WAY_LEFT[0]), -1.78, turned(run, WAY_LEFT[1])
            holes = [hole(run - b, run - a, y0, y1, evidence=MEASURED) for a, b, y0, y1 in WAY_LEFT[2]]
        under(mesh, face)
        solid(mesh, face, 0, run, base, WAY_TOP, 1.0, WALL if rough and i == 3 else PALE, holes, stands, INFERRED, cuts=getattr(face, 'cuts', ()), lod=lod, inside=False)
        if i == 3:
            standing(mesh, face, run, stands, CORE, (True, False))
        for h in holes:
            face.quad(mesh, ((h['a'], h['y0'], -.1), (h['b'], h['y0'], -.1), (h['b'], h['y1'], -.1), (h['a'], h['y1'], -.1)), DARK, MEASURED)
        if holes and rough:
            bossed(mesh, face, run, turned(run, WAY_LEFT[0]), WAY_TOP, stands, INFERRED, holes, 93, .47, .72)
        Face(face.o - face.n, face.a, face.n).quad(mesh, ((run, WAY_TOP - .9, 0), (0, WAY_TOP - .9, 0), (0, WAY_TOP, 0), (run, WAY_TOP, 0)), PALE, INFERRED)
        battlement(mesh, face, 0, run, WAY_TOP, 1.0, 1.4, .5, .5, PALE, HYPOTHETICAL)
    roof(mesh, WAY, WAY_TOP - .9, INFERRED)


def rock(mesh):
    """Rock and ditch, seen only in the 3D viewer: at the site the real ones are there."""
    hull = [(20, 640, 1.0), (215, 860, 3.3), (150, 60, 8.5), (680, 38, 8.5), (1100, 85, 8.5), (1215, 640, 8.5), (1300, 640, 8.5), (1440, 1110, 4.5), (1470, 1290, 1.3), (1295, 1322, 2.5),
            (1060, 1306, 4.4), (850, 1360, 3.6), (650, 1412, 1.0), (625, 1465, -.1), (505, 1475, -.1), (470, 1100, 2.8), (505, 1010, 2.4), (290, 1035, -1.4), (70, 1060, -2.1)]
    p, top = np.array([at(q[:2]) for q in hull]), np.array([q[2] for q in hull])
    c = p.mean(0)
    fine = 4
    def ring(out):
        d = p - c
        q = p + d / np.linalg.norm(d, axis=1, keepdims=True) * out
        return np.array([q[i] + (q[(i + 1) % len(q)] - q[i]) * k / fine for i in range(len(q)) for k in range(fine)])
    many = lambda y: np.array([y[i] + (y[(i + 1) % len(y)] - y[i]) * k / fine for i in range(len(y)) for k in range(fine)])
    flat = lambda y: np.full(len(p), float(y))      # ditch about 7 metres and forecourt about 2.6 metres below the gate sill, from the photographs
    rng = np.random.default_rng(4)
    steps = [(-1.0, top), (.8, top - 1.5), (2.8, top * .45 - 4.0), (5, flat(-7)), (12, flat(-7.4)), (19, flat(-7.5)), (21, flat(-2.6)), (34, flat(-3.0)), (60, flat(-3.5))]
    rows = []
    for k, (o, y) in enumerate(steps):
        y, q = many(y), ring(o)
        if 0 < k < len(steps) - 1:
            y = y + rng.uniform(-.25, .25, len(y))
            q = q + rng.uniform(-.3, .3, q.shape)
        rows.append(np.c_[q[:, 0], y, q[:, 1]])
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            for t in ((a[i], a[j], b[j]), (a[i], b[j], b[i])):
                mesh.triangle(*(t if np.cross(t[1] - t[0], t[2] - t[0])[1] > 0 else t[::-1]), ROCK, 0)


def apron(mesh):
    """Rock right under the walls, along the lines where they meet it, so that nothing hangs in the air in the 3D viewer."""
    sides = [(Face(f.o, f.a, f.n), run, turned(run, SEEN[k, i][0])) for k in (7, 8, 13, 'curtain') for i, (f, run) in enumerate(edges((TOWERS.get(k) or WINGS[k])[0])) if (k, i) in SEEN]
    g, w = list(edges(GATE)), list(edges(WAY))
    sides += [(g[3][0], g[3][1], turned(g[3][1], GATE_LEFT[0])), (w[3][0], w[3][1], turned(w[3][1], WAY_LEFT[0])), (g[2][0], g[2][1], ((0, -.5), (g[2][1], -.5)))]
    rng = np.random.default_rng(5)
    for face, run, line in sides:
        us = sorted({*np.linspace(0, run, max(2, round(run / 1.2))).round(3), *(u for u, _ in line)})
        us = [us[0] - .5, *us, us[-1] + .5]
        rows = []
        for d, down in ((-.5, -.12), (.05, .02), (.7, .9), (1.8, 2.6), (3.2, 5.5)):
            rows.append([(u, max(-7.2, float(np.interp(u, *zip(*line))) - down - (rng.uniform(0, .35) if d > .1 else 0)), d + (rng.uniform(-.15, .15) if d > .1 else 0)) for u in us])
        for a, b in zip(rows, rows[1:]):
            for i in range(len(us) - 1):
                for t in ((b[i], b[i + 1], a[i + 1]), (b[i], a[i + 1], a[i])):
                    q = [np.asarray(face.o, float) + np.asarray(face.a, float) * u + np.array([0, y, 0]) + np.asarray(face.n, float) * d for u, y, d in t]
                    mesh.triangle(*q, ROCK, 0)


def taper(v):
    """The far end of the south tower leans in: its outline is about 0.9 metres further in at the top than at the foot (photographs 26 and 3)."""
    x, y, z = v.T
    share = np.clip((-23.2 - z) / 20.8, 0, 1) * np.clip((-14.5 - x) / 9.5, 0, 1)
    v = v.copy()
    v[:, 0] += (share * (-.35 + .9 * np.clip(y / 24, 0, 1.2))).astype(v.dtype)
    return v


def build(lod):
    mesh = Mesh()
    for kind, spec in {**WINGS, **TOWERS}.items():
        block(mesh, kind, spec, lod)
    gate(mesh, lod)
    rock(mesh)
    apron(mesh)
    v, *rest = finish(mesh, lod, ROUGHNESS, limit=(3.2, 8), light=110)
    return (taper(v), *rest)


def check(v, n, c, f):
    real = v[c[:, 3] == MEASURED]
    for p in (CORNER, (835, 1352), (1455, 1278), (75, 1045)):
        x, z = at(p)
        assert np.hypot(real[:, 0] - x, real[:, 2] - z).min() < .03, p
    assert abs(v[c[:, 3] >= HYPOTHETICAL][:, 1].max() - 32.3) < .02
    # Nothing that stands today may reach above the rebuilt tops.
    for kind, i in SEEN:
        spec = TOWERS.get(kind) or WINGS[kind]
        assert max(y for _, y in SEEN[kind, i][1]) < spec[2] + PARAPET + MERLON, (kind, i)


if __name__ == '__main__':
    print({k: tuple(round(a, 2) for a in at(p)) for k, p in {'south tower': (75, 1045), 'gate tower right': (835, 1352), 'tower 8': (1455, 1278), 'gate': (514, 1460)}.items()})
    save(OUT, build, check, 'Ajloun Castle', Path(__file__).name)
