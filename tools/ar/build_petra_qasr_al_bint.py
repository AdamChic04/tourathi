"""Build assets/ar/petra-qasr-al-bint/model.glb: the temple called Qasr al-Bint in Petra.

Sizes were measured on visitors' photographs and scaled by the published width of the temple;
the plan follows the site's information board and published surveys. Each constant says which.
See docs/ar/RECONSTRUCTION_EVIDENCE.md.
Usage: python tools/ar/build_petra_qasr_al_bint.py
"""
import math
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from build_great_temple import Mesh, shade, write_glb
from church import roof_face
from nabataean import BUST
from relief import carve
from solids import prism, round_capital, slab, square_pier

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'petra-qasr-al-bint'
MEASURED, INFERRED, HYPOTHETICAL, PLATFORM, CONTEXT = 255, 170, 85, 40, 0

# Frame: middle of the front, in the plane of the two corner piers, on the porch floor.
# +X is the visitor's right (west), +Z points at the visitor (north).
# --- Measured on 63 visitors' photographs; scale from the published 27.90 m width. ---
HALF = 13.95                                # outer face of the side walls
INNER_X = 12.6                              # inner face
DOOR_Z, DOOR_WALL = -9.55, 2.3              # front of the wall with the door; thickness from the plan
BACK = -27.3                                # published length 27.62 m
COLUMN_X = (-8.57, -3.55, 3.20, 8.25)
COLUMN_Z = -.85
STUMP = (1.5, 2.1, .85, 3.35)               # height of the four broken columns today
PIER_W, PIER_D = 1.6, 1.75                  # corner piers
CAPITAL_Y = 12.5                            # moulding along the wall at the foot of the capitals
TAENIA, FRIEZE, DENTIL, CORNICE, ATTIC = 14.92, 15.28, 16.35, 17.72, 18.45      # on the standing east wall
OVERHANG = 1.2
TRIGLYPH = .68
SIDE_TRIGLYPHS = (-.40, -2.10, -3.80, -5.50, -7.20, -8.93, -10.57, -12.21, -13.99, -15.68, -17.37, -19.06, -20.75, -22.44, -23.95, -25.45, -26.95)
EAST_SECTIONS = ((-14.4, -9.3), (-22.4, -17.1))     # where the frieze and cornice still stand
EAST_TOP, WEST_TOP, BACK_TOP = 12.35, 11.8, 9.0     # what still stands of the walls elsewhere
EAST_BLOCK = (-9.3, -5.7, 14.90)                    # this piece of the east wall stands higher, up to the frieze
WEST_LINE = ((0, 11.8), (-12.2, 11.8), (-13.0, 11.4), (-20.7, 10.7), (-23.6, 9.1), (BACK, 9.0))     # top of the west wall: z and height
# What stands of the wall with the door, read off the photo of the simulation through its solved camera (+-0.1 m): x and height.
# The front half of the wall is broken away round the relieving arch; the arch itself stands in the back half.
SPLIT = -1.25
FRONT_BREAK = (((-2.45, 11.2), (-3.76, 11.3), (-3.91, 12.1), (-4.16, 13.15), (-4.54, 14.9)), ((2.45, 11.35), (3.23, 11.33), (3.93, 11.94), (3.96, 13.26), (4.1, 14.07), (4.3, 14.9)))
RAGGED = (((-12.96, 16.1), (-12.04, 17.4), (-10.84, 17.15), (-9.67, 17.35), (-8.51, 17.55), (-7.89, 17.1), (-6.59, 16.5), (-5.84, 16.4), (-4.72, 15.45)),
          ((5.0, 16.0), (5.14, 16.3), (6.28, 16.6), (7.23, 16.25), (8.12, 16.35), (8.27, 17.0), (9.45, 16.9), (10.04, 16.25), (10.95, 16.05), (12.1, 15.45)))
RING_TOP = ((-4.72, 15.4), (-3.63, 14.95), (-2.2, 14.75), (0, 14.7), (1.95, 14.8), (4.9, 14.95))
HOLES = tuple(-11.78 + 1.36 * i for i in range(5)) + (-4.98, -3.6, -2.2, -.8, .6, 2.0, 3.4, 4.8) + tuple(6.62 + 1.31 * i for i in range(4)) + (11.85,)     # beam holes; those over the arch are lost, and at the last one the wall is solid today
SANCTUARY_TOP = 12.25                               # left side wall of the middle bay, seen through the arch
SLABS = ((9.45, 12.85, -2.2), (10.4, 13.9, -2.4), (10.6, 13.9, -2.55), (12.6, 13.9, -2.78), (12.33, 13.95, -3.05), (-.47, 5.0, -3.85), (3.6, 5.55, -3.65), (4.55, 5.66, -3.42))    # marble still on the stairs: x from, to, height
STRINGS = ((8.20, .14, .10), (6.10, .34, .22), (5.10, .16, .12), (2.75, .14, .10))   # ledges on the side walls: bottom, height, projection
DOOR_HALF, JAMB_TOP = 2.45, 11.3
ARCH_R, ARCH_Y = 2.91, 11.42                # relieving arch over the door, fitted to 14 points of its edge (+-2 pixels, 0.05 m)
STAIR = (4.08, 10.33, 19)                   # start, foot, steps
PODIUM, GROUND = -1.45, -4.55               # the published section gives 1.5 m and 3.0 m
# --- From the plan on the site's information board. ---
PODIUM_X, PODIUM_BACK, STAIR_X = 16.4, -30.3, 15.9
UPPER_STEPS = (-1.95, .05, 8)
SMALL_X, SMALL_Z = 15.95, tuple(-2.0 - 1.857 * i for i in range(16))
SMALL_BACK = tuple(-15.95 + 1.876 * i for i in range(1, 17))
# --- From the published section or worked out from what stands. ---
CAPITAL_TOP = 14.04
CORE_R = .65                                # the worn stumps measure 1.3 m across
SHAFT_R = .74                               # with its stucco, an estimate; one publication gives drums of 2.00 m, which the stumps do not show
SKIN = .025                                 # stucco in front of the stone that stands
# Inner hall and sanctuary, from the plan on the information board, +-0.2 m (its columns give 44.5 pixels a metre).
CELLA_BACK, CHAMBER_BACK, INNER_BACK = -19.07, -24.78, -26.1
OPENING, ROOM, NICHE_X, NICHE_Z = (4.53, 10.84), (3.87, 10.93), (2.53, 2.10), (-22.84, -26.33)
ROOM_COLUMNS, ROOM_COLUMN_R, ROOM_Z = (6.43, 9.02), .42, -19.6
DAIS = 1.40                                 # published height of the middle platform
WINDOW = (-22.3, -21.0, 7.45, 9.60)         # in the east wall: z and height, read off a photograph with the known corners, +-0.3 m
SMALL_H = 5.0
CEILING = 15.25                             # row of beam holes over the door wall
# --- Not known. ---
GABLE, ROOF = .20, .18
DOOR_H = 10.2
UPPER_FLOOR, ROOM_TOP = 6.1, 11.0           # floor and top of the upper side rooms; only their two storeys are published

STUCCO = (236, 222, 196)
CARVED = (243, 232, 210)
WALLING = (229, 211, 182)
STONE = (218, 188, 156)
MARBLE = (238, 234, 226)
TILE = (180, 112, 80)
WOOD = (106, 72, 46)
PAVING = (204, 170, 140)
WHITE = (232, 226, 212)                     # local white stone of the floor and the foot of the inner walls
RISER, VEINED = (170, 142, 116), (212, 206, 196)  # foot of the steps, stone and marble
ROUGHNESS = {RISER: .95, VEINED: .5, STUCCO: .8, CARVED: .75, WALLING: .85, STONE: .92, MARBLE: .45, TILE: .85, WOOD: .7, PAVING: .95, WHITE: .6}


class Face:
    """One outer side of the building: u runs along it, d comes out of it."""

    def __init__(self, origin, along, out):
        self.o, self.a, self.n = (np.asarray(v, float) for v in (origin, along, out))

    def box(self, mesh, u0, u1, y0, y1, d0, d1, color, evidence):
        p, q = self.o + self.a * u0 + self.n * d0, self.o + self.a * u1 + self.n * d1
        lo, hi = np.minimum(p, q), np.maximum(p, q)
        mesh.box((lo[0], y0, lo[2]), (hi[0], y1, hi[2]), color, evidence)

    def bar(self, mesh, u0, u1, y0, y1, d0, d1, color, evidence):
        """Small box without the back that touches the wall."""
        at = lambda u, y, d: self.o + self.a * u + np.array([0, y, 0]) + self.n * d
        flip = np.cross(self.a, [0, 1, 0]) @ self.n < 0
        for q in (((u0, y0, d1), (u1, y0, d1), (u1, y1, d1), (u0, y1, d1)), ((u1, y0, d1), (u1, y0, d0), (u1, y1, d0), (u1, y1, d1)),
                  ((u0, y0, d0), (u0, y0, d1), (u0, y1, d1), (u0, y1, d0)), ((u0, y0, d0), (u1, y0, d0), (u1, y0, d1), (u0, y0, d1))):
            q = [at(*c) for c in q]
            mesh.quad(*(q[::-1] if flip else q), color, evidence)

    def boss(self, mesh, u, y, r, d0, d1, sides, color, evidence):
        """Low rounded knob: a cone with smooth shading."""
        flip = np.cross(self.a, [0, 1, 0]) @ self.n < 0
        turn = [2 * math.pi * k / sides for k in range(sides)]
        at = lambda a, q, e: self.o + self.a * (u + q * math.cos(a)) + np.array([0, y + q * math.sin(a), 0]) + self.n * e
        lean = lambda a: self.n + (self.a * math.cos(a) + np.array([0, math.sin(a), 0])) * .8
        faces = [(0, k + 1, (k + 1) % sides + 1) for k in range(sides)]
        mesh.add([at(0, 0, d1)] + [at(a, r, d0) for a in turn], [self.n] + [lean(a) for a in turn], [f[::-1] for f in faces] if flip else faces, color, evidence)

    def ring(self, mesh, u, y, r0, r1, d, sides, turn, color, evidence, base=0.0):
        """Raised band around a point: 4 sides give a square, 8 an octagon."""
        at = lambda a, r, e: self.o + self.a * (u + r * math.cos(a)) + np.array([0, y + r * math.sin(a), 0]) + self.n * e
        flip = np.cross(self.a, [0, 1, 0]) @ self.n < 0
        for i in range(sides):
            a, b = (turn + 2 * math.pi * k / sides for k in (i, i + 1))
            quads = [(at(a, r1, d), at(b, r1, d), at(b, r0, d), at(a, r0, d)),
                     (at(a, r1, base), at(b, r1, base), at(b, r1, d), at(a, r1, d))]
            if r0 > .01:
                quads.append((at(a, r0, d), at(b, r0, d), at(b, r0, base), at(a, r0, base)))
            for q in quads:
                mesh.quad(*(q[::-1] if flip else q), color, evidence)


def pane(mesh, face, u0, u1, y0, y1, d, color, evidence, hole=None):
    """Thin skin on a wall, seen from outside, with one square opening if wanted."""
    flip = np.cross(face.a, [0, 1, 0]) @ face.n < 0
    cells = [(u0, u1, y0, y1)]
    if hole and u0 < hole[0] and hole[1] < u1 and y0 < hole[3] and hole[2] < y1:
        a, b, c, e = hole[0], hole[1], max(y0, hole[2]), min(y1, hole[3])
        cells = [(u0, a, y0, y1), (b, u1, y0, y1)] + [q for q in ((a, b, y0, c), (a, b, e, y1)) if q[3] - q[2] > .01]
    for a, b, c, e in cells:
        q = [face.o + face.a * u + np.array([0, y, 0]) + face.n * d for u, y in ((a, c), (b, c), (b, e), (a, e))]
        mesh.quad(*(q[::-1] if flip else q), color, evidence)


FRONT = Face((0, 0, 0), (1, 0, 0), (0, 0, 1))
EAST = Face((-HALF, 0, 0), (0, 0, 1), (-1, 0, 0))       # u is z
WEST = Face((HALF, 0, 0), (0, 0, -1), (1, 0, 0))        # u is -z
REAR = Face((0, 0, BACK), (-1, 0, 0), (0, 0, -1))
EAST_IN = Face((-INNER_X, 0, 0), (0, 0, -1), (1, 0, 0))  # insides: u is -z
WEST_IN = Face((INNER_X, 0, 0), (0, 0, 1), (-1, 0, 0))   # u is z


def column(mesh, x, stump, lod):
    """Column on a high plinth; the steps of the porch run between the plinths. The stone core stands, its stucco is lost."""
    turn = (26, 14)[lod]
    slab(mesh, (x, COLUMN_Z), .97, .97, PODIUM, -.58, 0, STONE, MEASURED)
    mesh.lathe(x, COLUMN_Z, [(-.58, CORE_R * 1.25), (-.1, CORE_R * 1.25), (.1, CORE_R), (stump - .01, CORE_R), (stump, 0)], STONE, MEASURED, turn)
    slab(mesh, (x, COLUMN_Z), 1.0, 1.0, PODIUM, -.55, 0, STUCCO, INFERRED)
    mesh.lathe(x, COLUMN_Z, [(-.55 + .85 * t, SHAFT_R * s) for t, s in ((0, 1.32), (.1, 1.36), (.28, 1.36), (.38, 1.28), (.44, 1.16), (.58, 1.12),
               (.66, 1.2), (.82, 1.2), (.92, 1.08), (1, 1))], STUCCO, INFERRED, turn)
    size = lambda y: SHAFT_R - .09 * (y / CAPITAL_Y) ** 1.5
    mesh.lathe(x, COLUMN_Z, [(y, size(y)) for y in np.linspace(.3, CAPITAL_Y, (8, 4)[lod])], STUCCO, INFERRED, turn)
    round_capital(mesh, x, COLUMN_Z, CAPITAL_Y, CAPITAL_TOP, size(CAPITAL_Y), lod, CARVED, INFERRED)


def pier_panels(mesh, lod):
    """Stucco panels on the corner piers: square, octagon and circle in turn, as on the east pier."""
    pitch = (CAPITAL_Y - .15 - 4.1) / 6
    for s in (-1, 1):
        side = EAST if s < 0 else WEST
        for face, u in ((FRONT, s * (HALF - PIER_W / 2)), (side, -PIER_D / 2 if s < 0 else PIER_D / 2)):
            for i in range(6):
                y = 4.1 + pitch * (i + .5)
                if i < 3 and s < 0:                                    # these three still stand out from the stone, dark with age
                    for r0, r1, n, t in ((.72, .90, 4, math.pi / 4), *(((.38, .52, 4, math.pi / 4),), ((.33, .45, 8, math.pi / 8),), ((.32, .43, 16, 0),))[i]):
                        face.ring(mesh, u, y, r0 + .01, r1 - .01, .04, n, t, STONE, MEASURED)
                level = INFERRED
                face.ring(mesh, u, y, .72, .90, .05, 4, math.pi / 4, CARVED, level)
                if i % 3 == 1:
                    face.ring(mesh, u, y, .33, .45, .05, 8, math.pi / 8, CARVED, level)
                elif i % 3 == 2:
                    face.ring(mesh, u, y, .32, .43, .05, (24, 12)[lod], 0, CARVED, level)
                else:
                    face.ring(mesh, u, y, .38, .52, .05, 4, math.pi / 4, CARVED, level)
                face.boss(mesh, u, y, .15, .005, .05, (10, 6)[lod], CARVED, level)


def spans(length, standing):
    """Split a wall into parts that stand and parts that are restored."""
    at, out = length[0], []
    for a, b in sorted(standing):
        out += [(at, a, INFERRED), (a, b, MEASURED)]
        at = b
    return [s for s in out + [(at, length[1], INFERRED)] if s[1] - s[0] > .01]


def entablature(mesh, face, length, triglyphs, standing, lod):
    """Beam, Doric frieze and deep cornice, as they survive on the east wall: the stone that stands and the stucco over all of it."""
    if standing:
        cornice(mesh, face, length, triglyphs, standing, lod, True)
        face = Face(face.o + face.n * .02, face.a, face.n)
    cornice(mesh, face, length, triglyphs, (), lod, False)


def cornice(mesh, face, length, triglyphs, standing, lod, only):
    """only: draw just the parts that stand, in the colour of the worn stone."""
    steps = ((CAPITAL_TOP, 14.42, 0, STUCCO), (14.42, TAENIA, .05, STUCCO), (TAENIA, 15.06, .12, CARVED), (15.06, FRIEZE, .20, CARVED), (FRIEZE, DENTIL, .03, STUCCO),
             (DENTIL, 16.48, .12, CARVED), (16.48, 16.72, .20, STUCCO), (16.72, 16.92, .48, CARVED), (16.92, 17.20, .74, CARVED), (17.20, 17.46, 1.0, CARVED), (17.46, CORNICE, OVERHANG, CARVED))
    stucco, carved = (STONE, STONE) if only else (STUCCO, CARVED)
    for a, b, level in spans(length, standing):
        if only and level != MEASURED:
            continue
        for y0, y1, grow, color in steps:
            g0, g1 = grow * (a == length[0]), grow * (b == length[1])
            face.box(mesh, a - g0, b + g1, y0 + .01 * only, y1 - .01 * only, -.88 if only else -.9, grow, STONE if only else color, level)
        count = round((b - a) / .34)
        for i in range(count if lod == 0 else 0):           # teeth under the cornice
            u = a + (b - a) * (i + .5) / count
            face.bar(mesh, u - .09, u + .09, 16.48, 16.70, .19, .36, carved, level)
    real = lambda u: MEASURED if any(a <= u <= b for a, b in standing) else INFERRED
    w = TRIGLYPH / 2
    for u in triglyphs:
        level = real(u)
        if only and level != MEASURED:
            continue
        for k in (-1, 0, 1):                                # three bars
            face.bar(mesh, u + k * .23 - .075, u + k * .23 + .075, FRIEZE, DENTIL - .08, .02, .13, carved, level)
        face.bar(mesh, u - w, u + w, FRIEZE, DENTIL, .02, .07, stucco, level)
        for k in range(6 if lod == 0 else 0):               # drops
            face.bar(mesh, u - w + .06 + k * .112 - .03, u - w + .06 + k * .112 + .03, TAENIA - .10, TAENIA, .05, .16, carved, level)
    for i, (a, b) in enumerate(zip(triglyphs, triglyphs[1:])):
        u, y, level = (a + b) / 2, (FRIEZE + DENTIL) / 2, real((a + b) / 2)
        if only and level != MEASURED:
            continue
        turn = (16, 8)[lod]
        face.ring(mesh, u, y, .34, .47, .12, turn, 0, carved, level, .02)
        if i % 2:                                           # rosette
            for k in range(8 if lod == 0 else 0):
                t = 2 * math.pi * k / 8
                face.boss(mesh, u + .20 * math.cos(t), y + .20 * math.sin(t), .09, .03, .10, 6, carved, level)
            face.boss(mesh, u, y, (.12, .28)[lod], .03, .13, 6, carved, level)
        else:                                               # round frame; the bust it held was cut away, whom it showed is unknown
            face.boss(mesh, u, y, .30, .035, .07, 8, stucco, level)
            if lod == 0 and not only:
                carve(mesh, SimpleNamespace(o=face.o + face.n * .03, a=face.a, n=face.n), u - .24, y - .29, .48, BUST, .07, CARVED, HYPOTHETICAL)


def top(mesh, lod):
    front = tuple(np.linspace(-HALF + .40, HALF - .40, 17))
    entablature(mesh, FRONT, (-HALF, HALF), front, (), lod)
    entablature(mesh, EAST, (BACK, -.9), SIDE_TRIGLYPHS[::-1], EAST_SECTIONS, lod)
    entablature(mesh, WEST, (.9, -BACK), tuple(-z for z in SIDE_TRIGLYPHS), (), lod)
    entablature(mesh, REAR, (-HALF + .9, HALF - .9), front[1:-1], (), 1)
    # Low wall above the cornice. Its first courses survive on the east side.
    EAST.box(mesh, BACK, -1.2, 18.05, ATTIC, -.9, .02, STUCCO, INFERRED)
    for a, b, level in spans((BACK, -1.2), ((-13.6, -10.1), (-22.0, -18.0))):
        if level == MEASURED:
            EAST.box(mesh, a, b, CORNICE, 18.03, -.88, 0, STONE, level)
    EAST.box(mesh, BACK, -1.2, CORNICE, 18.05, -.9, .02, STUCCO, INFERRED)
    EAST.box(mesh, EAST_BLOCK[0], EAST_BLOCK[1], CAPITAL_TOP, EAST_BLOCK[2], -.88, -.02, STONE, MEASURED)
    WEST.box(mesh, 1.2, -BACK, CORNICE, ATTIC, -.9, .02, STUCCO, INFERRED)
    for z in (-1.2, BACK + .9):
        mesh.box((-HALF + .9, CORNICE, z - .9), (HALF - .9, ATTIC, z), STUCCO, INFERRED)


def verge(mesh, low, high, out):
    """Closes the edge of a roof that runs up the slope, 0.12 m thick. out: +1 towards the visitor."""
    a, b = np.array(low, float), np.array(high, float)
    n = np.cross(b - a, (0, 0, 1.0))
    n *= (.14 if n[1] > 0 else -.14) / np.linalg.norm(n)
    q = [a - n, b - n, b, a]
    q = q if np.cross(q[1] - q[0], q[2] - q[0])[2] * out > 0 else q[::-1]
    mesh.quad(*q, TILE, HYPOTHETICAL)


def gable(mesh, lod):
    """Low gable over the porch and the roof behind it. Neither was found."""
    reach = HALF + OVERHANG
    prism(mesh, [(-HALF, CORNICE - .02), (HALF, CORNICE - .02), (0, CORNICE + GABLE * HALF)], (0, 0, 0), (1, 0, 0), (0, 0, 1), -1.1, 0, STUCCO, HYPOTHETICAL)
    peak = CORNICE + GABLE * reach
    for s in (-1, 1):
        for low, high, grow in ((0, .20, .30), (.20, .42, .75), (.42, .66, OVERHANG)):
            prism(mesh, [(s * reach, CORNICE + low), (0, peak + low), (0, peak + high), (s * reach, CORNICE + high)], (0, 0, 0), (1, 0, 0), (0, 0, 1), -1.15, grow, CARVED, HYPOTHETICAL)
    wide, front, back = HALF - .9, -1.12, BACK + .55
    eave, ridge = ATTIC - .1, ATTIC - .1 + ROOF * wide
    for s in (-1, 1):
        edge = [(s * wide, eave, front), (s * wide, eave, back), (0, ridge, back), (0, ridge, front)]
        roof_face(mesh, edge if s > 0 else [edge[1], edge[0], edge[3], edge[2]], lod, HYPOTHETICAL, TILE, WOOD)
        verge(mesh, edge[0], edge[3], 1)
        verge(mesh, edge[1], edge[2], -1)
    mesh.box((-.14, ridge - .05, back), (.14, ridge + .12, front), TILE, HYPOTHETICAL)
    prism(mesh, [(-wide, CORNICE), (wide, CORNICE), (wide, eave - .1), (0, ridge - .1), (-wide, eave - .1)], (0, 0, 0), (1, 0, 0), (0, 0, 1), back + .02, back + .4, STUCCO, HYPOTHETICAL)


def walls(mesh, lod):
    """The stone that stands, and in front of it the stucco that covered it."""
    thick = HALF - INNER_X
    for face, inner, sign, stands in ((EAST, EAST_IN, 1, EAST_TOP), (WEST, WEST_IN, -1, WEST_TOP)):
        a, b = sorted((sign * BACK, -sign * .1))
        hole = WINDOW if face is EAST else None
        # Stone core. The window goes right through the east wall.
        cells = [(a, b, PODIUM, stands)]
        if hole:
            cells = [(a, hole[0], PODIUM, stands), (hole[1], b, PODIUM, stands), (hole[0], hole[1], PODIUM, hole[2]), (hole[0], hole[1], hole[3], stands)]
        if face is WEST:
            line = [(-.1, 11.8), *WEST_LINE[1:]]
            prism(mesh, [(-.1, PODIUM), (BACK, PODIUM), *line[::-1]], (0, 0, 0), (0, 0, 1), (1, 0, 0), INNER_X, HALF, STONE, MEASURED)
            prism(mesh, [*line, (BACK, CAPITAL_TOP + .02), (-.1, CAPITAL_TOP + .02)], (0, 0, 0), (0, 0, 1), (1, 0, 0), INNER_X, HALF, WALLING, INFERRED)
        else:
            for u0, u1, y0, y1 in cells:
                face.box(mesh, u0, u1, y0, y1, -thick, 0, STONE, MEASURED)
            for u0, u1, level in spans((a, b), (*EAST_SECTIONS, EAST_BLOCK[:2])):
                face.box(mesh, u0, u1, stands, CAPITAL_TOP + .02, -thick, 0, STONE if level == MEASURED else WALLING, level)
        pane(mesh, face, a, b, PODIUM, CAPITAL_TOP, SKIN, WALLING, INFERRED, hole)
        flip = (lambda h: (-h[1], -h[0], h[2], h[3])) if hole else None
        pane(mesh, inner, *sorted((-a, -b)), 0, CEILING, SKIN, WALLING, INFERRED, flip(hole) if hole else None)
        c, d = sorted((sign * (BACK + 1.7), -sign * (PIER_D + .05)))
        for y, h, grow in STRINGS[1:]:
            face.box(mesh, c, d, y, y + h, 0, grow, CARVED, MEASURED if face is EAST else INFERRED)
        # Slot of a wooden beam that was built into the wall against earthquakes; the stucco hid it.
        pane(mesh, face, c, d, STRINGS[0][0], STRINGS[0][0] + .10, .012, WOOD, MEASURED, hole)
        face.box(mesh, c, d, CAPITAL_Y - .12, CAPITAL_Y + .04, 0, .08, CARVED, MEASURED if face is EAST else INFERRED)
        count = 11
        for i in range(count):                              # sunk panels along the foot of the wall
            u0, u1 = c + (d - c) * (i + .16) / count, c + (d - c) * (i + .84) / count
            for p, q, y0, y1 in ((u0 - .18, u0, .9, 2.55), (u1, u1 + .18, .9, 2.55), (u0, u1, 2.35, 2.55), (u0, u1, .9, 1.1)):
                face.bar(mesh, p, q, y0, y1, 0, .07, CARVED, (MEASURED if face is EAST and i < 7 else INFERRED))
        # Corner pier at the back.
        e, f = sorted((sign * (BACK - .02), sign * (BACK + 1.6)))
        face.box(mesh, e, f, PODIUM, stands, 0, .06, STONE, MEASURED if face is EAST else INFERRED)
        pane(mesh, face, e, f, PODIUM, CAPITAL_TOP, .06 + SKIN, STUCCO, INFERRED)
        face.box(mesh, e, f, stands, CAPITAL_TOP, 0, .06, STUCCO, INFERRED)
        face.box(mesh, e, f, CAPITAL_Y, CAPITAL_TOP - .1, .05, .20, CARVED, INFERRED)
    REAR.box(mesh, -INNER_X, INNER_X, PODIUM, BACK_TOP, -1.2, 0, STONE, MEASURED)
    REAR.box(mesh, -INNER_X, INNER_X, BACK_TOP, CAPITAL_TOP + .02, -1.2, 0, WALLING, INFERRED)
    pane(mesh, REAR, -HALF, HALF, PODIUM, CAPITAL_TOP, SKIN, WALLING, INFERRED)
    for y, h, grow in STRINGS[1:3]:                         # both ledges go on round the back
        REAR.box(mesh, -HALF, HALF, y, y + h, 0, grow, CARVED, MEASURED)
    pane(mesh, REAR, -HALF, HALF, STRINGS[0][0], STRINGS[0][0] + .10, .012, WOOD, MEASURED)
    for s in (-1, 1):
        u0, u1 = sorted((s * (HALF - 1.6), s * HALF))
        REAR.box(mesh, u0, u1, PODIUM, CAPITAL_TOP, 0, .06, STUCCO, INFERRED)
        REAR.box(mesh, u0, u1, CAPITAL_Y, CAPITAL_TOP - .1, .05, .20, CARVED, INFERRED)


def sanctuary(mesh, lod):
    """Hall and three-part sanctuary: a raised middle bay between side rooms on two floors. The plan is known, the heights are not."""
    face = Face((0, 0, CELLA_BACK), (1, 0, 0), (0, 0, 1))
    wall = lambda x0, x1, y0, y1, z0, z1, color=WALLING, level=INFERRED: mesh.box((min(x0, x1), y0, z0), (max(x0, x1), y1, z1), color, level)
    hall = DOOR_Z - DOOR_WALL
    mesh.quad((-INNER_X, .0, hall), (INNER_X, 0, hall), (INNER_X, 0, INNER_BACK), (-INNER_X, 0, INNER_BACK), WHITE, INFERRED)
    mesh.quad((-DOOR_HALF, .004, DOOR_Z), (DOOR_HALF, .004, DOOR_Z), (DOOR_HALF, .004, hall), (-DOOR_HALF, .004, hall), WHITE, INFERRED)
    mesh.box((-INNER_X, CEILING + .45, INNER_BACK), (INNER_X, CEILING + .6, hall), WOOD, HYPOTHETICAL)
    for x in HOLES:
        mesh.box((x - .22, CEILING, INNER_BACK), (x + .22, CEILING + .46, hall), WOOD, HYPOTHETICAL)
    # White slabs along the foot of the walls, 0.80 m high.
    for inner in (EAST_IN, WEST_IN):
        inner.box(mesh, *sorted((-hall, -CELLA_BACK) if inner is EAST_IN else (hall, CELLA_BACK)), 0, .8, 0, .05, WHITE, INFERRED)
    back = Face((0, 0, hall), (-1, 0, 0), (0, 0, -1))
    for s in (-1, 1):
        back.box(mesh, *sorted((s * DOOR_HALF, s * INNER_X)), 0, .8, 0, .05, WHITE, INFERRED)
        # Wall between the middle bay and the room, side wall of the room and the front between them.
        wall(s * OPENING[0], s * NICHE_X[0], 0, CEILING, NICHE_Z[0], CELLA_BACK)
        wall(s * ROOM[0], s * NICHE_X[1], 0, CEILING, INNER_BACK, NICHE_Z[0])
        wall(s * OPENING[1], s * INNER_X, 0, CEILING, CHAMBER_BACK, CELLA_BACK)
        wall(s * ROOM[0], s * INNER_X, 0, CEILING, INNER_BACK, CHAMBER_BACK)
        face.box(mesh, *sorted((s * NICHE_X[0], s * OPENING[0])), 0, .8, 0, .05, WHITE, INFERRED)
        face.box(mesh, *sorted((s * OPENING[1], s * INNER_X)), 0, .8, 0, .05, WHITE, INFERRED)
        low, high = sorted((s * OPENING[0], s * OPENING[1]))
        for y0, y1, z0, z1, grow, color in ((UPPER_FLOOR - .75, UPPER_FLOOR, CHAMBER_BACK, CELLA_BACK - .1, 0, WALLING), (UPPER_FLOOR - .14, UPPER_FLOOR, CELLA_BACK - .1, CELLA_BACK + .14, 0, CARVED),
                                            (ROOM_TOP, ROOM_TOP + .6, ROOM_Z - .5, CELLA_BACK - .1, 0, CARVED), (ROOM_TOP + .6, CEILING, ROOM_Z - .4, CELLA_BACK - .15, 0, WALLING)):
            mesh.box((low, y0, z0), (high, y1, z1), color, HYPOTHETICAL)
        for x in ROOM_COLUMNS:
            for foot, top in ((0, UPPER_FLOOR - .75), (UPPER_FLOOR, ROOM_TOP)):
                level = INFERRED if foot == 0 else HYPOTHETICAL
                slab(mesh, (s * x, ROOM_Z), .55, .55, foot, foot + .16, 0, CARVED, level)
                mesh.lathe(s * x, ROOM_Z, [(foot + y, ROOM_COLUMN_R * k) for y, k in ((.16, 1.28), (.28, 1.28), (.36, 1.08), (.44, 1.0))] + [(top - .75, ROOM_COLUMN_R * .86)], STUCCO, level, (18, 9)[lod])
                round_capital(mesh, s * x, ROOM_Z, top - .75, top, ROOM_COLUMN_R * .86, lod, CARVED, HYPOTHETICAL)
        # Steps up to the platform on both sides of its front.
        for i in range(5 if lod == 0 else 1):
            h = DAIS * (i + 1) / 6 if lod == 0 else DAIS / 2
            wall(s * 1.75, s * NICHE_X[0], 0, h, -20.0 - .3, -20.0 + .28 * (4 - i) if lod == 0 else -19.4, WHITE, INFERRED)
    wall(-NICHE_X[0], NICHE_X[0], 0, DAIS, INNER_BACK, -20.0, WHITE, INFERRED)
    prism(mesh, [(CELLA_BACK - .02, 0), (CELLA_BACK - .02, SANCTUARY_TOP), (INNER_BACK, SANCTUARY_TOP), (INNER_BACK, 0)], (0, 0, 0), (0, 0, 1), (1, 0, 0), -OPENING[0] + .02, -NICHE_X[0] - .02, STONE, MEASURED)
    mesh.box((-NICHE_X[1], 0, INNER_BACK - .02), (NICHE_X[1], CEILING, INNER_BACK + .1), WALLING, INFERRED)
    for x in (-NICHE_X[1], -.72, .72, NICHE_X[1]):         # flat pilasters round the middle bay
        mesh.box((x - .2, DAIS, INNER_BACK + .1), (x + .2, 8.6, INNER_BACK + .22), CARVED, HYPOTHETICAL)
    mesh.box((-NICHE_X[1], 8.6, INNER_BACK + .1), (NICHE_X[1], 9.2, INNER_BACK + .4), CARVED, HYPOTHETICAL)


def broken_top(mesh, x0, x1, base, line, holes, z0, z1, lod):
    """Uneven top of a wall that still stands, with a row of round-headed holes that go right through it."""
    top = lambda x: float(np.interp(x, [q[0] for q in line], [q[1] for q in line]))
    turn = np.linspace(0, math.pi, (9, 5)[lod])
    marks = {x0, x1, *(q[0] for q in line if x0 < q[0] < x1), *(h - .45 * math.cos(t) for h in holes for t in turn)}
    marks = sorted(marks)
    quad = lambda *q: mesh.quad(*q, STONE, MEASURED)
    for a, b in zip(marks, marks[1:]):
        if b - a < 1e-6:
            continue
        hole = next((h for h in holes if abs((a + b) / 2 - h) < .45), None)
        under = lambda x: base if hole is None else 15.2 + math.sqrt(max(0, .45 ** 2 - (x - hole) ** 2))
        p, q, u, v = under(a), under(b), top(a), top(b)
        quad((a, p, z1), (b, q, z1), (b, v, z1), (a, u, z1))
        quad((b, q, z0), (a, p, z0), (a, u, z0), (b, v, z0))
        quad((a, u, z1), (b, v, z1), (b, v, z0), (a, u, z0))
        if hole is not None:
            quad((a, p, z0), (b, q, z0), (b, q, z1), (a, p, z1))
    for x, n in ((x0, -1), (x1, 1)):
        q = [(x, base, z0), (x, base, z1), (x, top(x), z1), (x, top(x), z0)]
        quad(*(q if n < 0 else q[::-1]))
    for h in holes:
        for x, n in ((h - .45, 1), (h + .45, -1)):
            q = [(x, base, z0), (x, base, z1), (x, 15.2, z1), (x, 15.2, z0)]
            quad(*(q if n < 0 else q[::-1]))


def door_wall(mesh, lod):
    z0, z1 = DOOR_Z - DOOR_WALL, DOOR_Z
    turn = np.linspace(0, math.pi, (25, 13)[lod])
    stone = lambda shape, d0, d1: prism(mesh, shape, (0, 0, DOOR_Z), (1, 0, 0), (0, 0, 1), d0, d1, STONE, MEASURED)
    stone([(ARCH_R * math.cos(t), ARCH_Y + ARCH_R * math.sin(t)) for t in turn] + [(-ARCH_R, 11.2), (-4.9, 11.2), *RING_TOP, (4.9, 11.2), (ARCH_R, 11.2)], -DOOR_WALL, SPLIT)
    for s, edge, line in zip((-1, 1), FRONT_BREAK, RAGGED):
        stone([(s * DOOR_HALF, 0), (s * INNER_X, 0), (s * INNER_X, 14.9), *edge[::-1]], SPLIT, 0)
        for shape in ([(s * DOOR_HALF, 0), (s * INNER_X, 0), (s * INNER_X, 11.2), (s * DOOR_HALF, 11.2)], [(s * 4.9, 11.2), (s * INNER_X, 11.2), (s * INNER_X, 14.9), (s * 4.9, 14.9)]):
            stone(shape, -DOOR_WALL, SPLIT)
        # Above it the holes for the ceiling beams, each under its own small arch, and the broken top of the wall.
        x0, x1 = (-INNER_X, -4.75) if s < 0 else (5.0, INNER_X)
        broken_top(mesh, x0, x1, 14.9, line, [h for h in HOLES[:-1] if x0 + .5 < h < x1 - .5], z0, z1, lod)
        for z, along, out in ((z1, 1, 1), (z0, -1, -1)):   # its stucco, on both sides
            side = Face((0, 0, z), (along, 0, 0), (0, 0, out))
            pane(mesh, side, *sorted((s * along * DOOR_HALF, s * along * INNER_X)), 0, CEILING - .02, SKIN, WALLING, INFERRED)
        a, b = sorted((s * (DOOR_HALF - .02), s * (DOOR_HALF + .55)))
        mesh.box((a, 0, z1 - .2), (b, DOOR_H + .55, z1 + .12), CARVED, HYPOTHETICAL)
        x = s * (DOOR_HALF - .015)                          # stucco on the sides of the opening
        q = [(x, 0, z1 - .2), (x, 0, z0 - SKIN), (x, DOOR_H + .5, z0 - SKIN), (x, DOOR_H + .5, z1 - .2)]
        mesh.quad(*(q if s < 0 else q[::-1]), WALLING, INFERRED)
        # The two leaves stand open, so that the sanctuary can be seen.
        a, b = sorted((s * (DOOR_HALF - .16), s * (DOOR_HALF - .03)))
        mesh.box((a, .01, z1 - .55 - DOOR_HALF), (b, DOOR_H, z1 - .55), WOOD, HYPOTHETICAL)
        a, b = sorted((s * (DOOR_HALF - .24), s * (DOOR_HALF - .15)))
        for y in (.5, 3.7, 6.9):
            mesh.box((a, y, z1 - .25 - DOOR_HALF), (b, y + 2.7, z1 - .85), WOOD, HYPOTHETICAL)
    mesh.box((-INNER_X, CEILING - .03, z0 - SKIN), (INNER_X, CEILING + .6, z1 + SKIN), WALLING, INFERRED)       # the wall between the beam ends
    # The lintel and the filling under the arch are gone.
    mesh.box((-DOOR_HALF, DOOR_H, z1 - .5), (DOOR_HALF, DOOR_H + .55, z1 + .12), CARVED, HYPOTHETICAL)
    mesh.box((-DOOR_HALF - .85, DOOR_H + .55, z1 - .1), (DOOR_HALF + .85, DOOR_H + 1.0, z1 + .42), CARVED, HYPOTHETICAL)
    mesh.box((-DOOR_HALF - .01, DOOR_H + .5, z0 + .01), (DOOR_HALF + .01, DOOR_H + .55, z1 - .4), STUCCO, HYPOTHETICAL)
    mesh.box((-4.7, DOOR_H + .5, z1 - .45), (4.7, CEILING, z1 - .05), STUCCO, HYPOTHETICAL)     # its edges are inside the wall
    for along, z in ((1, z1), (-1, z0)):
        pane(mesh, Face((0, 0, z), (along, 0, 0), (0, 0, along)), -DOOR_HALF, DOOR_HALF, DOOR_H + .5, CEILING - .02, SKIN, WALLING, HYPOTHETICAL)
    # Ceiling on beams; the holes for the beams survive.
    mesh.box((-INNER_X, CEILING + .45, DOOR_Z - .1), (INNER_X, CEILING + .6, -.88), WOOD, INFERRED)
    for x in HOLES:
        mesh.box((x - .22, CEILING, DOOR_Z - .1), (x + .22, CEILING + .46, -.88), WOOD, INFERRED)


def porch(mesh, lod):
    for x, stump in zip(COLUMN_X, STUMP):
        column(mesh, x, stump, lod)
    # Corner piers: they stand to about 12 m, only the capitals are lost.
    for s, stands in ((-1, EAST_TOP), (1, WEST_TOP)):
        x = s * (HALF - PIER_W / 2)
        square_pier(mesh, x, 0, PIER_W, PIER_D, PODIUM, CAPITAL_TOP, lod, STUCCO, CARVED, INFERRED)
        slab(mesh, (x, -PIER_D / 2), PIER_W / 2 - .012, PIER_D / 2 - .012, PODIUM, stands, 0, STONE, MEASURED)
    pier_panels(mesh, lod)
    z0, z1, steps = UPPER_STEPS
    mesh.box((-INNER_X, PODIUM, DOOR_Z), (INNER_X, 0, z0), PAVING, MEASURED)
    flight(mesh, INNER_X - .3, PODIUM, -.004, z0, z1, steps, MARBLE, INFERRED)


def flight(mesh, half, low, high, z0, z1, steps, color, evidence, lift=0.0, riser=None):
    """Stairs without the parts nobody sees: a tread and a riser for every step, and both ends."""
    h, run = (high - low) / steps, (z1 - z0) / steps
    for i in range(steps):
        y0, y1, z = low + h * i + (lift if i else 0), low + h * (i + 1) + lift, z1 - run * i + lift
        foot = y0 + .28 * (y1 - y0) if riser else y0         # dark line at the foot of each step: dust and shade
        if riser:
            mesh.quad((-half, y0, z), (half, y0, z), (half, foot, z), (-half, foot, z), riser, evidence)
        mesh.quad((-half, foot, z), (half, foot, z), (half, y1, z), (-half, y1, z), color, evidence)
        back = z - run - (.12 if i == steps - 1 else 0)
        mesh.quad((-half, y1, z), (half, y1, z), (half, y1, back), (-half, y1, back), color, evidence)
        for s in (-1, 1):
            q = [(s * half, low, z - run), (s * half, low, z), (s * half, y1, z), (s * half, y1, z - run)]
            mesh.quad(*(q if s < 0 else q[::-1]), color, evidence)


def podium(mesh):
    """Platform and the wide stairs. The stone core of the stairs survives; the marble is lost except for a few slabs."""
    for y0, y1, grow, color in ((GROUND, GROUND + .4, .35, STONE), (GROUND + .4, PODIUM - .4, 0, WALLING), (PODIUM - .4, PODIUM - .01, .22, CARVED)):
        mesh.box((-PODIUM_X - grow, y0, PODIUM_BACK - grow), (PODIUM_X + grow, y1, STAIR[0]), color, INFERRED)
    z0, z1, steps = STAIR
    flight(mesh, STAIR_X, GROUND, PODIUM - .05, z0 - .04, z1 - .04, steps, STONE, MEASURED, riser=RISER)
    flight(mesh, STAIR_X, GROUND, PODIUM - .05, z0 - .04, z1 - .04, steps, MARBLE, INFERRED, .04, VEINED)
    h, run = (PODIUM - .05 - GROUND) / steps, (z1 - z0) / steps
    for a, b, y in SLABS:
        i = round((y - GROUND) / h) - 1
        front = z1 - .04 - run * i + .046
        mesh.box((a, GROUND + h * (i + .28) + .046, front - run), (b, GROUND + h * (i + 1) + .046, front), MARBLE, MEASURED)
    for s in (-1, 1):
        a, b = sorted((s * STAIR_X, s * PODIUM_X))
        prism(mesh, [(z0 - .02, GROUND), (z1 + .3, GROUND), (z1 + .3, GROUND + .4), (z0 + .3, PODIUM + .1), (z0 - .02, PODIUM + .1)], (0, 0, 0), (0, 0, 1), (1, 0, 0), a, b, STONE, INFERRED)


def colonnade(mesh, lod):
    """Covered walk on three sides. Its footings were excavated; the roof is assumed to meet the heavy ledge on the wall."""
    top_y, z_back = PODIUM + SMALL_H, SMALL_Z[-1]
    places = [(s * SMALL_X, z) for s in (-1, 1) for z in SMALL_Z] + [(x, z_back) for x in SMALL_BACK]
    for x, z in places:
        r, sides = .26, (12, 8)[lod]
        slab(mesh, (x, z), .36, .36, PODIUM - .02, PODIUM + .1, 0, STUCCO, INFERRED)
        mesh.lathe(x, z, [(PODIUM + y, r * k) for y, k in ((.1, 1.34), (.2, 1.3), (.27, 1.05), (SMALL_H - .62, .88), (SMALL_H - .5, 1.0), (SMALL_H - .2, 1.2), (SMALL_H - .1, 1.4)) if not lod or y != .2], STUCCO, INFERRED, sides)
        slab(mesh, (x, z), .38, .38, PODIUM + SMALL_H - .1, top_y + .02, 0, CARVED, INFERRED)
    for y0, y1, grow, color in ((0, .42, .27, STUCCO), (.42, .52, .34, CARVED), (.52, .85, .28, STUCCO), (.85, 1.05, .55, CARVED)):
        for s in (-1, 1):
            a, b = sorted((s * (SMALL_X - grow), s * (SMALL_X + grow)))
            mesh.box((a, top_y + y0, z_back - grow), (b, top_y + y1, SMALL_Z[0] + grow), color, HYPOTHETICAL)
        mesh.box((-SMALL_X + grow, top_y + y0, z_back - grow), (SMALL_X - grow, top_y + y1, z_back + grow), color, HYPOTHETICAL)
    low, high = top_y + 1.05, STRINGS[1][0]
    out, back, front = SMALL_X + .55, z_back - .55, SMALL_Z[0] + .5
    for s in (-1, 1):                                       # hipped at the back corners
        p = [(s * out, low, front), (s * out, low, back), (s * HALF, high, BACK), (s * HALF, high, front)]
        roof_face(mesh, p if s > 0 else [p[1], p[0], p[3], p[2]], lod, HYPOTHETICAL, TILE, WOOD)
        verge(mesh, (s * out, low, front), (s * HALF, high, front), 1)
        p = [(s * out, low - .1, front - .02), (s * HALF, low - .1, front - .02), (s * HALF, high - .1, front - .02)]
        mesh.triangle(*(p if s < 0 else p[::-1]), STUCCO, HYPOTHETICAL)
    roof_face(mesh, [(out, low, back), (-out, low, back), (-HALF, high, BACK), (HALF, high, BACK)], lod, HYPOTHETICAL, TILE, WOOD)


def ground(mesh):
    """Shown only in the 3D viewer: at the site the real ground is there."""
    mesh.quad((-30, GROUND, 28), (30, GROUND, 28), (30, GROUND, -40), (-30, GROUND, -40), PAVING, CONTEXT)


def build(lod):
    mesh = Mesh()
    porch(mesh, lod)
    walls(mesh, lod)
    door_wall(mesh, lod)
    top(mesh, lod)
    gable(mesh, lod)
    sanctuary(mesh, lod)
    podium(mesh)
    colonnade(mesh, lod)
    ground(mesh)
    return shade(mesh, (3.6, 8.0)[lod], ROUGHNESS)


def check(v, n, c, f):
    assert np.isfinite(v).all() and f.max() < len(v)
    tri = v[f]
    face = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    flipped = (np.einsum('ij,ij->i', face, n[f].mean(1)) < 0) & (np.linalg.norm(face, axis=1) > 1e-7)
    assert flipped.mean() < .002, f'{flipped.sum()} triangles face the wrong way'
    # What stands today must stay where it was measured.
    solid = v[c[:, 3] == MEASURED]
    for x, stump in zip(COLUMN_X, STUMP):
        near = solid[(np.abs(solid[:, 0] - x) < 1.05) & (np.abs(solid[:, 2] - COLUMN_Z) < .8) & (solid[:, 1] > .3)]
        assert abs(near[:, 0].mean() - x) < .06 and abs(near[:, 1].max() - stump) < .05


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(2) as pool:
        lods = list(pool.map(build, (0, 1)))
    for item in lods:
        check(*item[:4])
    write_glb(OUT / 'model.glb', lods, {
        'license': 'Original geometry for TouRathi, from published measurements and openly licensed photographs',
        'evidence': 'COLOR_0 alpha: 255 measured, 170 inferred, 85 hypothetical, 40 surviving platform, 0 viewer-only ground',
        'detail': 'TEXCOORD_0: x ambient occlusion, y roughness'}, 'Qasr al-Bint, Petra', 'build_petra_qasr_al_bint.py')
    print('model.glb', (OUT / 'model.glb').stat().st_size, 'bytes; triangles', [len(x[3]) for x in lods], 'vertices', [len(x[0]) for x in lods])
