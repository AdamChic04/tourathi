"""Build assets/ar/mafraq-qasr-burqu/model.glb: the desert tower and its enclosure about AD 700.

Plan: S. Helms 1991, read off with its scale bar and north arrow (27.9 units to the metre). Rows of stone and lost heights: H. Gaube 1974.
What stands today was measured on a photograph of 2014 laid on that plan. Not published.
Upper tower walls: air photograph of 1932 (Matson Collection, public domain).
Numbers and sources: docs/ar/research/mafraq-qasr-burqu.md
Usage: python tools/ar/build_mafraq_qasr_burqu.py
"""
from pathlib import Path

import numpy as np

from church import HYPOTHETICAL, INFERRED, MEASURED, Mesh, around, finish, ground, hole, save, solid
from plan import Face, Plan, edges, oval, roof

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'mafraq-qasr-burqu'

# 0 is the south-east corner of the tower at today's ground. The visitor stands in the south-east and looks north-west.
at = Plan(27.9, (541, 695), 310)
TOWER = [(277, 425), (499, 392), (541, 695), (318, 727)]
# The photograph shows 17 or 18 rows of stone below the band. Gaube counts 20, so two or three rows, about 0.8 metres, are buried.
BURIED = .8
TOP, BAND = 13.0 - BURIED, 5.42
# Top of what stands, for each side: (metres along the side, height above today's ground). The south and east sides are measured on the
# photograph. The north side is measured on its inner face; the west side is a line between its two ends. Rubble hides the foot of the breach.
SOUTH = ((0, 9.9), (.5, 9.75), (.6, 9.1), (.71, 8.75), (.73, 8.15), (1.0, 7.95), (1.07, 7.45), (1.1, 7.13), (4.49, 7.13), (4.5, 6.58),
         (6.37, 6.58), (6.4, 6.33), (8.2, 6.33))
EAST = ((0, 9.9), (.77, 9.63), (.84, 9.35), (1.32, 9.3), (1.35, 8.97), (1.69, 8.95), (1.72, 8.42), (1.73, 8.22), (2.0, 8.2), (2.01, 7.9), (2.3, 7.9), (2.33, 6.88), (2.86, 6.55), (2.89, 5.13),
        (3.45, 4.45), (3.79, 3.74), (3.85, 2.5), (6.3, 2.2), (6.95, 3.1), (6.98, 4.4), (7.0, 5.3), (11.0, 5.44))      # from the south corner
# Where the stones of the tower come out of the ground or the rubble, read off the same photograph. Nobody can see what lies below this line,
# so it is inferred. The west and north feet are not in the picture; there it runs on to the next corner that is.
SOUTH_FOOT = ((0, -.06), (.7, -.25), (2.2, -.3), (3.4, -.39), (5.45, -.49), (7, -.29), (8.2, -.13))
EAST_FOOT = ((0, -.06), (.25, .07), (.32, .47), (.74, 1.0), (1.1, 1.28), (2.1, 1.43), (3.0, 1.64), (3.9, 2.04), (6.65, 2.08), (8.1, 1.7), (9.35, 1.24), (11.0, .45))
INSIDE_FOOT = (4.6, 2.6, 2.6, 4.6)      # rubble inside: north, east, south, west wall. The south wall is seen in 'Qasr Burqu keep interior.jpg'
RANGES = {      # outline, doors to the courtyard: side, metres along it, width, height
    'room 2': ([(735, 90), (827, 44), (875, 158), (765, 172)], ((3, 1.0, .8, 1.6),)),
    'rooms 3 and 5': ([(765, 172), (875, 158), (945, 335), (1003, 493), (915, 530)], ((4, 3.6, .9, 1.7), (4, 9.6, .9, 1.7))),
    'room 7': ([(1003, 493), (1165, 785), (1036, 805), (915, 530)], ((2, 6.2, 1.0, 1.8),)),
    'rooms 9 and 10': ([(1036, 805), (1086, 900), (682, 1093), (663, 985)], ((3, 3.8, 1.1, 1.8), (3, 9.6, 1.1, 1.8)))}
# Rooms 1, 4, 8 and 12 were built later (Gaube) and are left out; where room 8 stood, only the corner of the outer wall is shown.
APSE = [(948, 333), (985, 323), (1030, 330), (1060, 358), (1064, 395), (1045, 425), (1003, 446)]
ROUND = ((607, 1047), 82, 87)
WALLS = ([(556, 1112), (265, 1172), (62, 350), (250, 240), (462, 172)], [(508, 153), (735, 90)], [(1165, 785), (1195, 847), (1086, 900)])
# What is left of the outer wall at most, for each leg: the photograph shows open water above these heights. The first leg is not in the
# picture and keeps its guess, so it does not count as measured.
UNSEEN = 1.4
LEFT = ((UNSEEN, 0.0, .2, .3), (((0, 0), (1.0, .1), (1.8, .5), (3.3, 1.05), (4.7, 1.35), (9, 1.4)),), (.1, .1))
# --- Guesses: no heights are published for the rooms and the outer wall. ---
ROOM, PARAPET, OUTER, OVAL = 3.0, 1.0, 3.6, 4.6
FOOT, STANDS = .1, 2.0       # the line of the rooms on the ground is measured; that they stand about head-high is only seen in photographs
STAIR = (4.7, 9.5, .85)      # on the court side of rooms 3 and 5, between the two doors: start, end, width. Attested by Gaube, size not recorded
BASIN = [(432, 835), (430, 900), (447, 940), (442, 985), (478, 1035), (520, 1050), (560, 1030), (585, 990), (590, 940), (618, 900), (610, 860), (585, 832)]
PICTURE = 27.9 / 32.3        # BASIN was read on an enlarged copy of the plan

BASALT, ROUGH, ROOF, EARTH, DARK = (122, 110, 100), (108, 99, 91), (128, 116, 104), (176, 148, 116), (34, 30, 28)
UPPER, BANDS, OUTWARD, BANK = (123, 111, 101), (134, 122, 111), (109, 100, 92), (152, 128, 100)      # rows above the band; the band; outer wall
SEAM, FALLEN, FIELD = (70, 62, 56), (118, 106, 96), (130, 120, 104)     # joints between the stones of the band; fallen blocks in the tower; field stones of the outer wall
ROUGHNESS = {BASALT: .86, ROUGH: .9, ROOF: .96, EARTH: .97, DARK: .95, UPPER: .86, BANDS: .86, OUTWARD: .9, BANK: .98, SEAM: .95, FALLEN: .9, FIELD: .92}


class Below:
    """Takes the triangles of a roof and draws them as the ceiling under it."""

    def __init__(self, mesh, thick=.25):
        self.mesh, self.thick = mesh, thick

    def triangle(self, a, b, c, color, evidence):
        self.mesh.triangle(*((q[0], q[1] - self.thick, q[2]) for q in (a, c, b)), color, evidence)


def covered(mesh, points, y):
    for m in (mesh, Below(mesh)):
        roof(m, points, y, ROOF, HYPOTHETICAL)


def door(mesh, face, u, w, h, evidence, lintel=BASALT):
    face.quad(mesh, ((u, 0, -.75), (u + w, 0, -.75), (u + w, h, -.75), (u, h, -.75)), DARK, evidence)
    face.quad(mesh, ((u + w, 0, -.77), (u, 0, -.77), (u, h, -.77), (u + w, h, -.77)), DARK, evidence)
    face.box(mesh, u - .35, u + w + .35, h, h + .42, -.1, .05, lintel, evidence)


class Footed(Face):
    """A wall face on which nothing below its foot line counts as seen, and whose rows of stone change at a level."""

    def __init__(self, face, foot, change=None, above=None):
        super().__init__(face.o, face.a, face.n)
        self.foot, self.change, self.above = foot, change, above

    def quad(self, mesh, corners, color, evidence):
        foot = lambda u: float(np.interp(u, *zip(*self.foot)))
        us = [q[0] for q in corners]
        parts = [([tuple(map(float, q)) for q in corners], evidence)]
        if evidence == MEASURED and any(q[1] < foot(q[0]) - .001 for q in corners):
            parts = []
            cuts = [min(us), *(u for u, _ in self.foot if min(us) + .01 < u < max(us) - .01), max(us)]
            for a, b in zip(cuts, cuts[1:]) if max(us) > min(us) else ((us[0], us[0]),):
                piece = part_of(part_of(corners, lambda q: q[0] - a), lambda q: b - q[0]) if b > a else corners
                p, m = foot(a), (foot(b) - foot(a)) / max(b - a, 1e-9)
                over = lambda q: q[1] - p - m * (q[0] - a)
                parts += [(part_of(piece, over), MEASURED), (part_of(piece, lambda q: -over(q)), INFERRED)]
        if self.change is not None and color == BASALT:
            parts = [(part_of(q, lambda c, s=s: s * (c[1] - self.change)), e, k) for q, e in parts for s, k in ((-1, BASALT), (1, self.above))]
        else:
            parts = [(q, e, color) for q, e in parts]
        for q, e, k in parts:
            if len(q) == 4:
                super().quad(mesh, q, k, e)
            elif len(q) > 2:
                w = [self.o + self.a * u + np.array([0, y, 0]) + self.n * d for u, y, d in (q[::-1] if self.flip else q)]
                for a, b in zip(w[1:], w[2:]):
                    mesh.triangle(w[0], a, b, k, e)


def part_of(corners, side):
    """The part of a flat piece where side() is positive."""
    out = []
    for a, b in zip(corners, [*corners[1:], corners[0]] if len(corners) else ()):
        p, q = side(a), side(b)
        if p >= 0:
            out.append(tuple(a))
        if p * q < -1e-12:
            out.append(tuple(np.add(a, np.subtract(b, a) * p / (p - q))))
    size = np.ptp(np.array(out), axis=0) if len(out) > 2 else np.zeros(3)
    return out if np.sort(size)[1] > .001 else []


def band(mesh, face, run, left, lod):
    """Row 21 stands out about 5 cm: 2 to 3 pixels at the left edge of the photograph. left: (from, to) of the part that still stands."""
    cuts = [0.0]
    while not lod and cuts[-1] < run - .75:
        cuts.append(cuts[-1] + .34 + .26 * (len(cuts) * .618 % 1))
    cuts.append(run)
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        sure, out = MEASURED if left[0] <= (a + b) / 2 <= left[1] else INFERRED, .05 - .008 * (i * .382 % 1)
        face.box(mesh, a, b, BAND, BAND + .3, -.02, out, BANDS, sure)          # the stones touch; a gap would show the sunny wall behind it
        if i and not lod:
            face.quad(mesh, ((a - .006, BAND, .0515), (a + .006, BAND, .0515), (a + .006, BAND + .3, .0515), (a - .006, BAND + .3, .0515)), SEAM, sure)


def broken_top(mesh, face, run, line, thick):
    """The stones on which the lost upper part stood: seen when only the standing wall is shown. Corners and the rubble in the breach are left out."""
    for (a, y), (b, z) in zip(line, line[1:]):
        if max(a, b) < thick or min(a, b) > run - thick or min(y, z) < 2.6:
            continue
        a, b = max(a, thick), min(b, run - thick)
        y, z = (y, z) if a == b else (float(np.interp(u, *zip(*line))) for u in (a + 1e-6, b - 1e-6))
        face.quad(mesh, ((a, y, 0), (b, z, 0), (b, z, -thick), (a, y, -thick)), BASALT, MEASURED)


BALL = np.array([(0, 1, .618), (0, 1, -.618), (0, -1, .618), (0, -1, -.618), (1, .618, 0), (1, -.618, 0), (-1, .618, 0), (-1, -.618, 0), (.618, 0, 1), (-.618, 0, 1), (.618, 0, -1), (-.618, 0, -1)]) / 1.1756
BALL_FACES = [(i, j, k) for i in range(12) for j in range(i + 1, 12) for k in range(j + 1, 12) if all(np.linalg.norm(BALL[a] - BALL[b]) < 1.1 for a, b in ((i, j), (j, k), (i, k)))]


def stone(mesh, middle, size, dice, color, evidence, inside=lambda q: q):
    """A loose stone with flat, broken sides. inside() pushes its corners back to where they are hidden by the rebuilt wall."""
    turn = np.linalg.qr(dice.normal(size=(3, 3)))[0]
    q = (BALL * dice.uniform(.78, 1.1, (12, 1)) * size * dice.uniform((.8, .6, .6), (1.25, .95, 1))) @ turn
    q = np.array([inside(k) for k in q + middle])
    middle = q.mean(0)
    for i, j, k in BALL_FACES:
        n = np.cross(q[j] - q[i], q[k] - q[i])
        if np.linalg.norm(n) > 1e-6:
            mesh.triangle(*((q[i], q[j], q[k]) if n @ (q[i] - middle) > 0 else (q[i], q[k], q[j])), color, evidence)


def sheet(mesh, points, up, color, evidence):
    """Rough surface under the loose stones, so that nobody sees between them."""
    for a, b in zip(points, points[1:]):
        for quad in zip(a, a[1:], b[1:], b):
            for t in ((quad[0], quad[1], quad[2]), (quad[0], quad[2], quad[3])):
                n = np.cross(np.subtract(t[1], t[0]), np.subtract(t[2], t[0]))
                if np.linalg.norm(n) > 1e-6:
                    mesh.triangle(*(t if n @ up > 0 else (t[0], t[2], t[1])), color, evidence)


def rubble(mesh, points, lod):
    """Fallen blocks that fill the tower today and come out through the breach. They lie inside the walls, so they are only seen when the
    rebuilt parts are hidden. Where the heap meets the walls was read off the photographs; the single stones only show what kind of heap it is."""
    dice = np.random.default_rng(3)
    corner = [np.array((x, 0, z)) for x, z in (points[2], points[1], points[3], points[0])]        # south-east, north-east, south-west, north-west
    put = lambda u, w, y: (1 - w / 8) * ((1 - u / 11) * corner[0] + u / 11 * corner[1]) + w / 8 * ((1 - u / 11) * corner[2] + u / 11 * corner[3]) + np.array((0, y, 0))
    top = lambda u: float(np.interp(u, *zip(*EAST)))
    foot = lambda u: float(np.interp(u, *zip(*EAST_FOOT)))
    a, b = 3.9, 6.9                                                 # the breach

    def height(u, w):
        if w < 1.0:
            return top(u) + .06
        near = [(u - .95, INSIDE_FOOT[2]), (10.05 - u, INSIDE_FOOT[0]), (7.05 - w, INSIDE_FOOT[3]), (w - .9, min(top(u), INSIDE_FOOT[1]) if a < u < b else INSIDE_FOOT[1])]
        k = [1 / (max(d, 0) + .12) ** 1.6 for d, _ in near]
        return sum(p * y for p, (_, y) in zip(k, near)) / sum(k) + .03
    step = (.5, 1.1)[lod]
    us, ws = np.linspace(.93, 10.07, round(9.2 / step)), np.linspace(.9, 7.07, round(6.2 / step))
    rough = lambda: dice.uniform(-.07, .07)
    sheet(mesh, [[put(u, w, height(u, max(w, 1.0)) + rough()) for w in ws] for u in us], (0, 1, 0), FALLEN, MEASURED)
    sheet(mesh, [[put(u, w, top(u) + .02 + rough()) for w in (.1, .5, 1.0)] for u in np.linspace(a, b, (9, 4)[lod])], (0, 1, 0), FALLEN, MEASURED)
    out = np.cross(corner[1] - corner[0], (0, 1, 0))
    out = out if out @ (corner[0] - corner[2]) > 0 else -out
    sheet(mesh, [[put(u, .42, foot(u) + .1 - (foot(u) + .12) * t) for t in (1, .5, 0)] for u in np.linspace(.3, 10.95, (24, 10)[lod])], out, FALLEN, MEASURED)
    if lod:
        return
    away = lambda least, most: lambda q: q + inward * (np.clip((q - corner[0]) @ inward, least, most) - (q - corner[0]) @ inward)
    inward = -out / np.linalg.norm(out)
    for u in np.arange(1.1, 10, .42):                               # on top of the heap, inside
        for w in np.arange(1.15, 6.95, .42):
            u_, w_ = np.clip(u + dice.uniform(-.17, .17), 1.15, 9.85), np.clip(w + dice.uniform(-.17, .17), 1.15, 6.85)
            stone(mesh, put(u_, w_, height(u_, w_) + dice.uniform(-.06, .08)), dice.uniform(.17, .29), dice, FALLEN, MEASURED)
    for u in np.arange(a, b, .3):                                   # on the broken wall in the breach
        for w in (.3, .72):
            stone(mesh, put(u + dice.uniform(-.1, .1), w, top(u) + dice.uniform(-.02, .1)), dice.uniform(.15, .26), dice, FALLEN, MEASURED, away(.03, 1.6))
    for u in np.arange(.45, 10.9, .3):                             # in front, below the line where the wall comes out of the heap
        for y in np.arange(.05, foot(u) + .1, .27):
            stone(mesh, put(np.clip(u + dice.uniform(-.1, .1), .4, 10.8), .34 + dice.uniform(-.08, .05), min(y + dice.uniform(-.08, .08), foot(u) + .02)), dice.uniform(.19, .29), dice, FALLEN, MEASURED, away(.03, .9))


def heap(mesh, face, run, line, lod, half=.8):
    """What is left of the outer wall: a low heap of field stones. It lies inside the rebuilt wall and is seen when that is hidden."""
    dice = np.random.default_rng(round(run * 100))
    high = lambda u: float(np.interp(u, *zip(*line))) if isinstance(line, tuple) else line
    put = lambda u, y, d: face.o + face.a * u + np.array((0, y, 0)) + face.n * d
    us = np.linspace(.05, run - .05, max(3, round(run / (.45, 1.2)[lod])))
    end = lambda u: min(1.0, .25 + 1.6 * min(u, run - u))           # both ends run out
    rows = [[put(u, y * high(u) * end(u) - .05, d) for y, d in ((-.2, -.2), (.7, -.26), (.85 + dice.uniform(-.08, .08), -half / 2), (.7, -half + .26), (-.2, -half + .2))] for u in us]
    for k, up in enumerate((face.n, (0, 1, 0), (0, 1, 0), -face.n)):
        sheet(mesh, [r[k:k + 2] for r in rows], np.asarray(up, float), FIELD, MEASURED)
    if lod:
        return

    def inside(q):
        d = (q - face.o) @ face.n
        u = (q - face.o) @ face.a
        return q + face.n * (np.clip(d, -half + .02, -.02) - d) + face.a * (np.clip(u, .02, run - .02) - u)
    for u in np.arange(.12, run - .05, .27):
        tall = high(u) * end(u)
        spots = [(tall - .06, -half * f) for f in (.33, .67)] + [(y, d) for y in np.arange(.06, tall - .15, .25) for d in (-.2, -half + .2)]
        for y, d in spots:
            stone(mesh, put(u + dice.uniform(-.1, .1), y + dice.uniform(-.06, .05), d), dice.uniform(.13, .22), dice, FIELD, MEASURED, inside)


def sides(points):
    """edges() with, for both ends of every wall, how far its inner side stays behind the corner per metre of thickness."""
    p = [np.array(q, float) for q in points]
    back = []
    for a, b, c in zip(p[-1:] + p, p, p[1:] + p[:1]):
        d, e = (b - a) / np.linalg.norm(b - a), (c - b) / np.linalg.norm(c - b)
        back.append(float(np.tan(np.arctan2(d[0] * e[1] - d[1] * e[0], d @ e) / 2)))
    for i, (face, run) in enumerate(edges(points)):
        yield face, run, (back[i], back[(i + 1) % len(back)])


def two_sided(mesh, face, u0, u1, run, trim, base, top, thick, color, holes, stands, rest, lod, cap=True, inside=0.0):
    """Part of a wall between two corners (0 and run). Its inner side ends where the next walls begin, so that nothing of it shows
    outside at a corner that is not square, or beside a corner that stands higher than the rest. inside: height of the rubble there."""
    solid(mesh, face, u0, u1, base, top, thick, color, holes, stands, rest, lod=lod, inside=False, cap=cap)
    a, b = trim[0] * thick if u0 == 0 else u0, run - trim[1] * thick if u1 == run else u1
    if b > a:
        back = Face(face.o + face.a * run - face.n * thick, -face.a, -face.n)
        back = Footed(back, ((0, inside), (run, inside)), getattr(face, 'change', None), getattr(face, 'above', None))
        solid(mesh, back, run - b, run - a, base, top, thick, color, [hole(run - h['b'], run - h['a'], h['y0'], h['y1'], evidence=h['evidence']) for h in holes],
              tuple((run - u, y) for u, y in stands[::-1]) if isinstance(stands, tuple) else stands, rest, lod=lod, inside=False, cap=False)


def tower(mesh, lod):
    points = [at(p) for p in TOWER]
    long = float(np.hypot(*np.subtract(points[2], points[1])))
    remains = [((0, 5.7), (8.2, 5.44)), tuple((long - u, y) for u, y in EAST[::-1]), SOUTH, ((0, 6.33), (11, 5.7))]
    feet = [((0, 0), (8.2, .45)), tuple((long - u, y) for u, y in EAST_FOOT[::-1]), SOUTH_FOOT, ((0, -.13), (11, 0))]
    bands = [(9, 9), (long - 2.86, long), (0, 9), (0, 12)]                    # still in place: not on the north, on the east only south of the breach
    for i, (face, run, trim) in enumerate(sides(points)):
        face = Footed(face, feet[i], BAND + .15, UPPER)
        way = [hole(5.6, 6.4, 0, 1.35, evidence=INFERRED)] if i == 3 else []        # place on the plan, height not recorded
        two_sided(mesh, face, 0, run, run, trim, -.9, TOP, .95, BASALT, way, remains[i], INFERRED, lod, inside=INSIDE_FOOT[i])
        broken_top(mesh, face, run, remains[i], .95)
        if way:
            door(mesh, face, 5.6, .8, 1.35, INFERRED, BASALT)
        band(mesh, face, run, bands[i], lod)
    list(edges(points))[2][0].box(mesh, .012, .6, 6.6, 9.1, -.6, -.012, BASALT, MEASURED)                  # core of the tall corner that still stands
    covered(mesh, points, TOP - 1.0)
    rubble(mesh, points, lod)


def wall(mesh, face, run, trim, high, base, ways, lod, gap=None):
    """Wall of a room: foot measured, up to about head height inferred, above it a guess. gap: opening in the parapet for the stair."""
    face = Footed(face, ((0, 0), (run, 0)))
    two_sided(mesh, face, 0, run, run, trim, base, STANDS, .8, ROUGH, ways, FOOT, INFERRED, lod, cap=False)
    for a, b in ((0, gap[0]), (gap[1], run)) if gap else ((0, run),):
        two_sided(mesh, face, a, b, run, trim, STANDS, high, .8, ROUGH, (), None, HYPOTHETICAL, lod)
        for u in gap or ():                                # ends of the parapet beside the stair
            if u in (a, b):
                q = ((u, high - PARAPET, 0), (u, high - PARAPET, -.8), (u, high, -.8), (u, high, 0))
                face.quad(mesh, q if u == b else q[::-1], ROUGH, HYPOTHETICAL)
    if gap:
        two_sided(mesh, face, *gap, run, trim, STANDS, high - PARAPET, .8, ROUGH, (), None, HYPOTHETICAL, lod)


def block(mesh, points, doors, lod, high=ROOM + PARAPET, base=-.6, stair=None):
    for i, (face, run, trim) in enumerate(sides(points)):
        ways = [d for d in doors if d[0] == i]
        up = stair if stair and ways else None
        wall(mesh, face, run, trim, high, base, [hole(u, u + w, 0, h, evidence=INFERRED) for _, u, w, h in ways], lod, (up[1] - .75, up[1] + .1) if up else None)
        for _, u, w, h in ways:
            door(mesh, face, u, w, h, INFERRED)
        if up:
            n = (15, 8)[lod]
            for k in range(n):
                a = up[0] + (up[1] - up[0]) * k / n
                face.box(mesh, a, up[1], ROOM * k / n - (.6 if not k else 0), ROOM * (k + 1) / n, -.02, up[2], ROUGH, INFERRED)
    covered(mesh, points, high - PARAPET)


def basin(mesh, lod):
    """Old water basin at the foot of the tower: a low bank round a hollow. The outline is on the plan, the height is not."""
    p = [np.array(at((x * PICTURE, y * PICTURE))) for x, y in BASIN]
    wall = list(edges([at(q) for q in TOWER]))[2][0]
    o, along = wall.o[[0, 2]], wall.a[[0, 2]]
    foot = lambda q: o + along * ((q - o) @ along) - .05 * wall.n[[0, 2]]
    p = [foot(p[0]), *p, foot(p[-1])]                       # both ends run up against the wall
    ways = [(b - a) / np.hypot(*(b - a)) for a, b in zip(p, p[1:])]
    middle = sum(p) / len(p)
    out = []
    for i, q in enumerate(p):
        d = along * np.sign((q - middle) @ along) if i in (0, len(p) - 1) else ways[i - 1] + ways[i]
        d = d if i in (0, len(p) - 1) else np.array([d[1], -d[0]]) / np.hypot(*d)
        out.append(d if d @ (q - middle) > 0 else -d)
    rows = [[(q[0] + d[0] * w, y, q[1] + d[1] * w) for q, d in zip(p, out)] for w, y in ((-.1, -.45), (.12, .1), (.3, .2), (.55, .16), (1.15, -.45))]
    for a, b in zip(rows, rows[1:]):
        for quad in zip(a, a[1:], b[1:], b):
            n = np.cross(np.subtract(quad[1], quad[0]), np.subtract(quad[2], quad[0]))
            mesh.quad(*(quad if n[1] > 0 else quad[::-1]), BANK, INFERRED)


def build(lod):
    mesh = Mesh()
    tower(mesh, lod)
    for name, (points, doors) in RANGES.items():
        block(mesh, [at(p) for p in points], doors, lod, stair=STAIR if name == 'rooms 3 and 5' else None)
    block(mesh, [at(p) for p in APSE], (), lod)
    n = (24, 14)[lod]
    ring = [at(p) for p in oval(*ROUND, n, 0, 360)]
    for face, run, trim in sides(ring):
        wall(mesh, face, run, trim, OVAL, -.6, (), lod)
    covered(mesh, ring, OVAL - PARAPET)
    # Door of the round room with a cross cut into its lintel, on its north side.
    north = list(edges([at((590, 959)), at((624, 959))], closed=False))[0][0]
    north.box(mesh, 0, 1.0, 0, FOOT, 0, .04, DARK, MEASURED), north.box(mesh, 0, 1.0, FOOT, 1.5, 0, .04, DARK, INFERRED)
    north.box(mesh, -.3, 1.3, 1.5, 1.92, 0, .12, BASALT, INFERRED)
    for a, b, c, d in ((.46, .54, 1.58, 1.88), (.36, .64, 1.70, 1.77)):
        north.box(mesh, a, b, c, d, .12, .135, DARK, INFERRED)
    for path, left in zip(WALLS, LEFT):
        for (face, run), stands in zip(edges([at(p) for p in path], closed=False), left):
            seen = stands != UNSEEN
            solid(mesh, face, -.02, run + .02, -.6, OUTER, .8, OUTWARD, (), None if seen else stands, HYPOTHETICAL, ends=True, lod=lod, sure=INFERRED)
            if seen:
                heap(mesh, face, run, stands, lod)
    basin(mesh, lod)
    x, z = zip(*(at(p) for p in ((62, 350), (827, 44), (1195, 847), (265, 1172))))
    ground(mesh, (-2, 2, -2, 2), (min(x) - 14, max(x) + 14, min(z) - 14, max(z) + 24), -.05, EARTH)
    return finish(mesh, lod, ROUGHNESS, limit=(2.4, 6))


def check(v, n, c, f):
    real = v[c[:, 3] == MEASURED]
    for p in TOWER[1:]:
        x, z = at(p)
        assert np.hypot(real[:, 0] - x, real[:, 2] - z).min() < .03
    assert abs(v[c[:, 3] >= HYPOTHETICAL][:, 1].max() - TOP) < .02
    # Nothing real stands higher than the broken corner.
    assert abs(real[:, 1].max() - SOUTH[0][1]) < .02


if __name__ == '__main__':
    for name, p in {'SW': TOWER[3], 'NE': TOWER[1], 'NW': TOWER[0], 'room 8': (1195, 847), 'round room': ROUND[0], 'room 7 door': (955, 650), 'apse': (1010, 385)}.items():
        print(name, [round(a, 2) for a in at(p)])
    save(OUT, build, check, 'Qasr Burqu', Path(__file__).name)
