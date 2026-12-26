"""Build assets/ar/petra-qasr-al-bint/model.glb: the temple called Qasr al-Bint in Petra.

Sizes were measured on visitors' photographs and scaled by the published width of the temple;
the plan follows the site's information board and published surveys. Each constant says which.
See docs/ar/RECONSTRUCTION_EVIDENCE.md.
Usage: python tools/ar/build_petra_qasr_al_bint.py
"""
import math
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from build_great_temple import Mesh, shade, write_glb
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
EAST_SECTIONS = ((-14.4, -8.6), (-22.4, -17.1))     # where the frieze and cornice still stand
EAST_TOP, WEST_TOP, BACK_TOP = 12.35, 11.8, 9.0     # what still stands of the walls elsewhere
STRINGS = ((8.20, .14, .10), (6.10, .34, .22), (5.10, .16, .12), (2.75, .14, .10))   # ledges on the side walls: bottom, height, projection
DOOR_HALF, JAMB_TOP = 2.45, 11.3
ARCH_R, ARCH_Y = 2.65, 11.2                 # relieving arch over the door
STAIR = (4.08, 10.33, 19)                   # start, foot, steps
PODIUM, GROUND = -1.45, -4.55               # the published section gives 1.5 m and 3.0 m
# --- From the plan on the site's information board. ---
PODIUM_X, PODIUM_BACK, STAIR_X = 16.4, -30.3, 15.9
UPPER_STEPS = (-1.95, .05, 8)
SMALL_X, SMALL_Z = 15.95, tuple(-2.0 - 1.857 * i for i in range(16))
SMALL_BACK = tuple(-15.95 + 1.876 * i for i in range(1, 17))
# --- From the published section or worked out from what stands. ---
CAPITAL_TOP = 14.04
SHAFT_R = .74                               # eroded cores measure 1.3 m across; the stucco is lost
SMALL_H = 5.0
CEILING = 15.25                             # row of beam holes over the door wall
# --- Not known. ---
GABLE, ROOF = .20, .18
DOOR_H = 10.2

STUCCO = (236, 222, 196)
CARVED = (243, 232, 210)
WALLING = (229, 211, 182)
STONE = (218, 188, 156)
MARBLE = (238, 234, 226)
TILE = (180, 112, 80)
WOOD = (106, 72, 46)
PAVING = (204, 170, 140)
ROUGHNESS = {STUCCO: .8, CARVED: .75, WALLING: .85, STONE: .92, MARBLE: .45, TILE: .85, WOOD: .7, PAVING: .95}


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


FRONT = Face((0, 0, 0), (1, 0, 0), (0, 0, 1))
EAST = Face((-HALF, 0, 0), (0, 0, 1), (-1, 0, 0))       # u is z
WEST = Face((HALF, 0, 0), (0, 0, -1), (1, 0, 0))        # u is -z
REAR = Face((0, 0, BACK), (-1, 0, 0), (0, 0, -1))


def column(mesh, x, stump, lod):
    """Column on a high plinth; the steps of the porch run between the plinths."""
    turn = (28, 14)[lod]
    slab(mesh, (x, COLUMN_Z), 1.0, 1.0, PODIUM, -.55, 0, STUCCO, MEASURED)
    mesh.lathe(x, COLUMN_Z, [(-.55 + .85 * t, SHAFT_R * s) for t, s in ((0, 1.32), (.1, 1.36), (.28, 1.36), (.38, 1.28), (.44, 1.16), (.58, 1.12),
               (.66, 1.2), (.82, 1.2), (.92, 1.08), (1, 1))], STUCCO, MEASURED, turn)
    size = lambda y: SHAFT_R - .09 * (y / CAPITAL_Y) ** 1.5
    for a, b, level in ((.3, stump, MEASURED), (stump, CAPITAL_Y, INFERRED)):
        mesh.lathe(x, COLUMN_Z, [(y, size(y)) for y in np.linspace(a, b, (7, 3)[lod])], STUCCO, level, turn)
    round_capital(mesh, x, COLUMN_Z, CAPITAL_Y, CAPITAL_TOP, size(CAPITAL_Y), lod, CARVED, INFERRED)


def pier_panels(mesh, lod):
    """Stucco panels on the corner piers: square, octagon and circle in turn, as on the east pier."""
    pitch = (CAPITAL_Y - .15 - 4.1) / 6
    for s in (-1, 1):
        side = EAST if s < 0 else WEST
        for face, u in ((FRONT, s * (HALF - PIER_W / 2)), (side, -PIER_D / 2 if s < 0 else PIER_D / 2)):
            for i in range(6):
                y = 4.1 + pitch * (i + .5)
                level = MEASURED if i < 3 and s < 0 else INFERRED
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
    """Beam, Doric frieze and deep cornice, as they survive on the east wall."""
    steps = ((CAPITAL_TOP, 14.42, 0, STUCCO), (14.42, TAENIA, .05, STUCCO), (TAENIA, 15.06, .12, CARVED), (15.06, FRIEZE, .20, CARVED), (FRIEZE, DENTIL, .03, STUCCO),
             (DENTIL, 16.48, .12, CARVED), (16.48, 16.72, .20, STUCCO), (16.72, 16.92, .48, CARVED), (16.92, 17.20, .74, CARVED), (17.20, 17.46, 1.0, CARVED), (17.46, CORNICE, OVERHANG, CARVED))
    for a, b, level in spans(length, standing):
        for y0, y1, grow, color in steps:
            g0, g1 = grow * (a == length[0]), grow * (b == length[1])
            face.box(mesh, a - g0, b + g1, y0, y1, -.9, grow, color, level)
        count = round((b - a) / .34)
        for i in range(count if lod == 0 else 0):           # teeth under the cornice
            u = a + (b - a) * (i + .5) / count
            face.bar(mesh, u - .09, u + .09, 16.48, 16.70, .19, .36, CARVED, level)
    real = lambda u: MEASURED if any(a <= u <= b for a, b in standing) else INFERRED
    w = TRIGLYPH / 2
    for u in triglyphs:
        level = real(u)
        for k in (-1, 0, 1):                                # three bars
            face.bar(mesh, u + k * .23 - .075, u + k * .23 + .075, FRIEZE, DENTIL - .08, .02, .13, CARVED, level)
        face.bar(mesh, u - w, u + w, FRIEZE, DENTIL, .02, .07, STUCCO, level)
        for k in range(6 if lod == 0 else 0):               # drops
            face.bar(mesh, u - w + .06 + k * .112 - .03, u - w + .06 + k * .112 + .03, TAENIA - .10, TAENIA, .05, .16, CARVED, level)
    for i, (a, b) in enumerate(zip(triglyphs, triglyphs[1:])):
        u, y, level = (a + b) / 2, (FRIEZE + DENTIL) / 2, real((a + b) / 2)
        turn = (16, 8)[lod]
        face.ring(mesh, u, y, .34, .47, .12, turn, 0, CARVED, level, .02)
        if i % 2:                                           # rosette
            for k in range(8 if lod == 0 else 0):
                t = 2 * math.pi * k / 8
                face.boss(mesh, u + .20 * math.cos(t), y + .20 * math.sin(t), .09, .03, .10, 6, CARVED, level)
            face.boss(mesh, u, y, (.12, .28)[lod], .03, .13, 6, CARVED, level)
        else:                                               # round frame; the bust it held was cut away
            face.boss(mesh, u, y, .30, .035, .07, 8, STUCCO, level)


def top(mesh, lod):
    front = tuple(np.linspace(-HALF + .40, HALF - .40, 17))
    entablature(mesh, FRONT, (-HALF, HALF), front, (), lod)
    entablature(mesh, EAST, (BACK, -.9), SIDE_TRIGLYPHS[::-1], EAST_SECTIONS, lod)
    entablature(mesh, WEST, (.9, -BACK), tuple(-z for z in SIDE_TRIGLYPHS), (), lod)
    entablature(mesh, REAR, (-HALF + .9, HALF - .9), front[1:-1], (), 1)
    # Low wall above the cornice. Its first courses survive on the east side.
    for a, b, level in spans((BACK, -1.2), ((-13.6, -9.6), (-22.0, -18.0))):
        EAST.box(mesh, a, b, CORNICE, ATTIC, -.9, .02, STUCCO, level)
    WEST.box(mesh, 1.2, -BACK, CORNICE, ATTIC, -.9, .02, STUCCO, INFERRED)
    for z in (-1.2, BACK + .9):
        mesh.box((-HALF + .9, CORNICE, z - .9), (HALF - .9, ATTIC, z), STUCCO, INFERRED)


def gable(mesh):
    """Low gable over the porch and the roof behind it. Neither was found."""
    reach = HALF + OVERHANG
    prism(mesh, [(-HALF, CORNICE - .02), (HALF, CORNICE - .02), (0, CORNICE + GABLE * HALF)], (0, 0, 0), (1, 0, 0), (0, 0, 1), -1.1, 0, STUCCO, HYPOTHETICAL)
    peak = CORNICE + GABLE * reach
    for s in (-1, 1):
        for low, high, grow in ((0, .20, .30), (.20, .42, .75), (.42, .66, OVERHANG)):
            prism(mesh, [(s * reach, CORNICE + low), (0, peak + low), (0, peak + high), (s * reach, CORNICE + high)], (0, 0, 0), (1, 0, 0), (0, 0, 1), -1.15, grow, CARVED, HYPOTHETICAL)
        line = lambda x: ATTIC - .25 + ROOF * (HALF - .9 - abs(x))
        wide = HALF - .9
        prism(mesh, [(s * wide, line(wide)), (0, line(0)), (0, line(0) + .14), (s * wide, line(wide) + .14)], (0, 0, 0), (1, 0, 0), (0, 0, 1), BACK + .9, -2.1, TILE, HYPOTHETICAL)
        count = 22
        for i in range(count):
            z = BACK + .9 + (-3.0 - BACK) * (i + .5) / count
            prism(mesh, [(s * wide, line(wide) + .13), (0, line(0) + .13), (0, line(0) + .23), (s * wide, line(wide) + .23)], (0, 0, z), (1, 0, 0), (0, 0, 1), -.12, .12, TILE, HYPOTHETICAL)


def walls(mesh, lod):
    for face, sign, stands in ((EAST, 1, EAST_TOP), (WEST, -1, WEST_TOP)):
        a, b = sorted((sign * BACK, -sign * .1))
        thick = HALF - INNER_X
        face.box(mesh, a, b, PODIUM, stands, -thick, 0, WALLING, MEASURED)
        parts = spans((a, b), EAST_SECTIONS) if face is EAST else [(a, b, INFERRED)]
        for u0, u1, level in parts:
            face.box(mesh, u0, u1, stands, CAPITAL_TOP + .02, -thick, 0, WALLING, level)
        c, d = sorted((sign * (BACK + 1.7), -sign * (PIER_D + .05)))
        for y, h, grow in STRINGS:
            face.box(mesh, c, d, y, y + h, 0, grow, CARVED, MEASURED if face is EAST else INFERRED)
        face.box(mesh, c, d, CAPITAL_Y - .12, CAPITAL_Y + .04, 0, .08, CARVED, MEASURED if face is EAST else INFERRED)
        count = 11
        for i in range(count):                              # sunk panels along the foot of the wall
            u0, u1 = c + (d - c) * (i + .16) / count, c + (d - c) * (i + .84) / count
            for p, q, y0, y1 in ((u0 - .18, u0, .9, 2.55), (u1, u1 + .18, .9, 2.55), (u0, u1, 2.35, 2.55), (u0, u1, .9, 1.1)):
                face.box(mesh, p, q, y0, y1, 0, .07, CARVED, (MEASURED if face is EAST and i < 7 else INFERRED))
        # Corner pier at the back.
        e, f = sorted((sign * (BACK - .02), sign * (BACK + 1.6)))
        face.box(mesh, e, f, PODIUM, stands, 0, .06, STUCCO, MEASURED if face is EAST else INFERRED)
        face.box(mesh, e, f, stands, CAPITAL_TOP, 0, .06, STUCCO, INFERRED)
        face.box(mesh, e, f, CAPITAL_Y, CAPITAL_TOP - .1, .05, .20, CARVED, INFERRED)
    REAR.box(mesh, -INNER_X, INNER_X, PODIUM, BACK_TOP, -1.2, 0, WALLING, MEASURED)
    REAR.box(mesh, -INNER_X, INNER_X, BACK_TOP, CAPITAL_TOP + .02, -1.2, 0, WALLING, INFERRED)


def door_wall(mesh, lod):
    z0, z1 = DOOR_Z - DOOR_WALL, DOOR_Z
    turn = np.linspace(0, math.pi, (17, 9)[lod])
    for s in (-1, 1):
        # Up to the row of beam holes the wall stands on both sides of the arch.
        a, b = sorted((s * 4.8, s * INNER_X))
        mesh.box((a, 0, z0), (b, CEILING - .02, z1), WALLING, MEASURED)
        shape = [(s * DOOR_HALF, 0), (s * 4.8, 0), (s * 4.8, 14.3), (0, 14.3)] + [(s * ARCH_R * math.sin(t), ARCH_Y + ARCH_R * math.cos(t)) for t in turn[:len(turn) // 2 + 1]] + [(s * DOOR_HALF, ARCH_Y)]
        prism(mesh, shape, (0, 0, DOOR_Z), (1, 0, 0), (0, 0, 1), -DOOR_WALL, 0, WALLING, MEASURED)
        a, b = sorted((s * (DOOR_HALF - .02), s * (DOOR_HALF + .55)))
        mesh.box((a, 0, z1 - .2), (b, DOOR_H + .55, z1 + .12), CARVED, HYPOTHETICAL)
        a, b = sorted((s * .02, s * DOOR_HALF))
        mesh.box((a, 0, z1 - .75), (b, DOOR_H, z1 - .62), WOOD, HYPOTHETICAL)
        for y in (.5, 3.7, 6.9):
            mesh.box((a + .3, y, z1 - .63), (b - .3, y + 2.7, z1 - .55), WOOD, HYPOTHETICAL)
    mesh.box((-4.8, 14.3, z0), (4.8, CEILING - .02, z1), WALLING, INFERRED)
    mesh.box((-INNER_X, CEILING - .03, z0), (INNER_X, CEILING + .6, z1), WALLING, INFERRED)       # the wall between the beam ends
    # The lintel and the filling under the arch are gone.
    mesh.box((-DOOR_HALF, DOOR_H, z1 - .5), (DOOR_HALF, DOOR_H + .55, z1 + .12), CARVED, HYPOTHETICAL)
    mesh.box((-DOOR_HALF - .85, DOOR_H + .55, z1 - .1), (DOOR_HALF + .85, DOOR_H + 1.0, z1 + .42), CARVED, HYPOTHETICAL)
    mesh.box((-ARCH_R - .1, DOOR_H + .5, z1 - .45), (ARCH_R + .1, ARCH_Y + ARCH_R + .1, z1 - .05), STUCCO, HYPOTHETICAL)     # its edges are inside the wall
    # Ceiling on beams; the holes for the beams survive.
    mesh.box((-INNER_X, CEILING + .45, DOOR_Z - .1), (INNER_X, CEILING + .6, -.88), WOOD, INFERRED)
    for i in range(16):
        x = -INNER_X + 2 * INNER_X * (i + .5) / 16
        mesh.box((x - .22, CEILING, DOOR_Z - .1), (x + .22, CEILING + .46, -.88), WOOD, INFERRED)


def porch(mesh, lod):
    for x, stump in zip(COLUMN_X, STUMP):
        column(mesh, x, stump, lod)
    # Corner piers: they stand to about 12 m, only the capitals are lost.
    for s, stands in ((-1, EAST_TOP), (1, WEST_TOP)):
        x = s * (HALF - PIER_W / 2)
        square_pier(mesh, x, 0, PIER_W, PIER_D, PODIUM, CAPITAL_TOP, lod, STUCCO, CARVED, INFERRED)
        slab(mesh, (x, -PIER_D / 2), PIER_W / 2 + .012, PIER_D / 2 + .012, PODIUM, stands, 0, STUCCO, MEASURED)
    pier_panels(mesh, lod)
    z0, z1, steps = UPPER_STEPS
    mesh.box((-INNER_X, PODIUM, DOOR_Z), (INNER_X, 0, z0), PAVING, MEASURED)
    for i in range(steps):
        mesh.box((-INNER_X + .3, PODIUM, z0 - .02), (INNER_X - .3, PODIUM - PODIUM * (i + 1) / steps - .004 * (i == steps - 1), z1 - (z1 - z0) * i / steps), MARBLE, INFERRED)


def podium(mesh):
    """Platform and the wide stairs. The stone core of the stairs survives; the marble is lost except for a few slabs."""
    for y0, y1, grow, color in ((GROUND, GROUND + .4, .35, STONE), (GROUND + .4, PODIUM - .4, 0, WALLING), (PODIUM - .4, PODIUM - .01, .22, CARVED)):
        mesh.box((-PODIUM_X - grow, y0, PODIUM_BACK - grow), (PODIUM_X + grow, y1, STAIR[0]), color, INFERRED)
    z0, z1, steps = STAIR
    h = (PODIUM - GROUND) / steps
    for i in range(steps):
        mesh.box((-STAIR_X, GROUND, z0 - .02), (STAIR_X, GROUND + h * (i + 1) - .012, z1 - (z1 - z0) * i / steps), MARBLE, MEASURED)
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
        mesh.lathe(x, z, [(PODIUM + y, r * k) for y, k in ((.1, 1.34), (.2, 1.3), (.27, 1.05), (SMALL_H - .62, .88), (SMALL_H - .5, 1.0), (SMALL_H - .2, 1.2), (SMALL_H - .1, 1.4))], STUCCO, INFERRED, sides)
        slab(mesh, (x, z), .38, .38, PODIUM + SMALL_H - .1, top_y + .02, 0, CARVED, INFERRED)
    for y0, y1, grow, color in ((0, .42, .27, STUCCO), (.42, .52, .34, CARVED), (.52, .85, .28, STUCCO), (.85, 1.05, .55, CARVED)):
        for s in (-1, 1):
            a, b = sorted((s * (SMALL_X - grow), s * (SMALL_X + grow)))
            mesh.box((a, top_y + y0, z_back - grow), (b, top_y + y1, SMALL_Z[0] + grow), color, HYPOTHETICAL)
        mesh.box((-SMALL_X + grow, top_y + y0, z_back - grow), (SMALL_X - grow, top_y + y1, z_back + grow), color, HYPOTHETICAL)
    low, high = top_y + 1.05, STRINGS[1][0]
    for s in (-1, 1):
        prism(mesh, [(s * (SMALL_X + .5), low), (s * HALF, high - .12), (s * HALF, high), (s * (SMALL_X + .5), low + .12)], (0, 0, 0), (1, 0, 0), (0, 0, 1), z_back - .4, SMALL_Z[0] + .5, TILE, HYPOTHETICAL)
    prism(mesh, [(z_back - .5, low), (BACK, high - .12), (BACK, high), (z_back - .5, low + .12)], (0, 0, 0), (0, 0, 1), (1, 0, 0), -HALF, HALF, TILE, HYPOTHETICAL)


def ground(mesh):
    """Shown only in the 3D viewer: at the site the real ground is there."""
    mesh.quad((-30, GROUND, 28), (30, GROUND, 28), (30, GROUND, -40), (-30, GROUND, -40), PAVING, CONTEXT)


def build(lod):
    mesh = Mesh()
    porch(mesh, lod)
    walls(mesh, lod)
    door_wall(mesh, lod)
    top(mesh, lod)
    gable(mesh)
    podium(mesh)
    colonnade(mesh, lod)
    ground(mesh)
    return shade(mesh, (3.2, 7.0)[lod], ROUGHNESS)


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
