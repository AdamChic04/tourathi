"""Build the evidence-tagged reconstruction of the Great Temple, Petra.

Every vertex carries an evidence level in COLOR_0 alpha, so the app can hide
guesswork:   255 measured   170 inferred   85 hypothetical
             40 surviving platform (never drawn in AR, but hides what stands behind it)
             0 viewer-only ground
TEXCOORD_0 is not a texture position: x is baked ambient occlusion (how much sky a
point sees) and y is the roughness of the material.

Local frame (metres): origin = midpoint of the four porch columns at stylobate
level, +X = right as seen by a visitor facing the porch (west), +Y = up,
+Z = out of the porch towards the visitor (north).

Sources for every number are listed in docs/ar/RECONSTRUCTION_EVIDENCE.md.
Usage: python tools/ar/build_great_temple.py   (needs numpy only)
"""
import json
import math
import struct
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'petra-great-temple'
MEASURED, INFERRED, HYPOTHETICAL, PLATFORM, CONTEXT = 255, 170, 85, 40, 0

# Published by the Brown University excavations. Plan: M. S. Joukowsky, SHAJ 10 (2009), figs. 10 and 12 (scale bars), pp. 296-303.
COLUMN_X = (-8.56, -3.53, 3.53, 8.56)   # Nadine, Pia, Martha, Artie: 5.03 / 7.06 / 5.03 m
COLUMN_RADIUS = 0.75                    # diameter 1.5 m
COLUMN_HEIGHT = 15.0                    # "approximately", from the fallen drums
STUMP = 2.33                            # re-erected drums: 907.956 +- 0.10 on average, stylobate 905.626
STUMPS = (2.48, STUMP, STUMP, STUMP)    # the first one is higher in the matched photo; the other three agree within 0.07 m
RED_PLASTER = 3.76                      # flat coloured plaster above the Attic base
ANTA_X = 12.96                          # 4.40 m beyond the east column; west by symmetry
TEMPLE_LENGTH = 42.5
STYLOBATE_WIDTH = 28.0
FORECOURT_DROP = 1.61                   # 905.626 - 904.016 m
PRONAOS_FLOOR = -.28                    # 905.346
INNER_FLOOR = -.10                      # corridors and orchestra 905.526
UPPER_FLOOR = 4.86                      # platforms behind the seats 910.486
TOTAL_HEIGHT = 19.0                     # hypothetical minimum, with entablature and pediment
# Read off fig. 12, about +-0.15 m.
STYLOBATE_EDGE, STYLOBATE_BACK, GAP = 1.07, -1.15, 2.5       # two stretches of floor blocks with the steps between them
PRONAOS_X, PRONAOS_Z = 3.60, -8.80      # the two columns of the first temple
PRONAOS_STANDS = 3.05                   # not published; measured in the matched photo, +-0.15 m
INNER_X, INNER_FRONT = 8.75, -7.74      # inner antae, 6.5 m behind the back edge of the stylobate
SIDE_X, SIDE_Z = 8.80, [-12.22 - 3.51 * k for k in range(7)]
REAR_Z, REAR_X = -37.4, (-4.905, -1.635, 1.635, 4.905)       # 3.27 m apart
WALL = .62                              # half the thickness of the outer walls
BACK = STYLOBATE_EDGE - TEMPLE_LENGTH
DOORS = (-4.3, -14.0, -24.7, -35.3)     # middle of the doors in the side walls, 2.10 m wide
REAR_DOORS = (-11.0, 0.0, 11.0)
ORCHESTRA_Z, ORCHESTRA_R = -15.9, 3.215
ANTA_STANDS = {-1: 2.12, 1: 3.52}       # Pierre (east) 907.746, Patricia (west) 909.146
# Heights that still stand. Published: west corridor 909.016 and 6 m in the south-west, east corridor 910.066. The front of both walls, up to z -19.8 in the
# east, was measured in the matched photo, +-0.3 m; low where nothing is given and nothing is seen.
WEST_STANDS = ((BACK, 6.0), (-33.0, 6.0), (-32.9, 3.39), (-6.0, 3.39), (-5.99, -9.0), (1.1, -9.0))
EAST_STANDS = ((BACK, 4.44), (-30.0, 4.44), (-29.9, 1.0), (-19.81, 1.0), (-19.8, 5.36), (-15.1, 5.06), (-15.09, 0.0), (-12.91, 0.0),
               (-12.9, 4.2), (-12.3, 4.2), (-12.29, 5.38), (-9.0, 5.26), (-6.0, 4.9), (-5.99, -9.0), (1.1, -9.0))

# Not published; proportions chosen to fit the measured parts.
BASE_HEIGHT = 0.75
BASE_RADIUS = 1.02
CAPITAL_HEIGHT = 1.75
REAR_STANDS = 7.0                       # worked out from a photograph from the south, +-0.4 m; the report gives up to 8.45 m
REAR_WEST_STANDS = 8.45                 # the published greatest height; the matched photo gives 8.6 for the westernmost back column
EAST_THIRD_STANDS = 5.03                # third side column in the east, and the later wall beside it: matched photo, +-0.3 m
EAST_LATER_WALL = (-21.2, -18.1, 4.1)
SIDE_RADIUS = 0.60                      # 1.10 to 1.20 m thick
DOOR_HEIGHT = 3.6

RED = (158, 62, 44)
WHITE = (236, 226, 206)
LIMESTONE = (240, 233, 217)
SANDSTONE = (206, 160, 122)
PLASTER = (232, 216, 188)
GOLD = (214, 172, 92)
GROUND = (196, 158, 126)
# Wall painting of the west corridor, by the published Munsell numbers 10R 3/6, 10YR 7/8, 5G 6/1 and 2.5YR 5/4. The blue cornices have no number.
WALL_RED, YELLOW, GREY_GREEN, STRIPE, BLUE = (117, 52, 42), (219, 167, 71), (142, 154, 146), (160, 112, 92), (58, 98, 150)
PURPLE, PALE, RED_STONE = (120, 82, 80), (214, 198, 176), (164, 100, 80)       # sandstone paving slabs
DRUM = (206, 161, 123)                  # the same stone as SANDSTONE, without joints of blocks
SEAT = (208, 190, 166)                  # white sandstone of the seats
TILE, TIMBER = (152, 110, 86), (108, 80, 56)
ROUGHNESS = {RED: .55, WHITE: .60, PLASTER: .72, LIMESTONE: .78, GOLD: .50, SANDSTONE: .92, GROUND: .97, WALL_RED: .6, YELLOW: .6, GREY_GREEN: .6,
             STRIPE: .6, BLUE: .55, PURPLE: .85, PALE: .85, RED_STONE: .85, SEAT: .85, DRUM: .92, TILE: .9, TIMBER: .85}


class Mesh:
    def __init__(self):
        self.v, self.n, self.c, self.f, self.count = [], [], [], [], 0

    def add(self, verts, normals, faces, color, evidence):
        verts = np.asarray(verts, float)
        normals = np.asarray(normals, float)
        normals = normals / np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-9)
        color = np.asarray(color)
        if color.ndim == 1:
            color = np.tile(color, (len(verts), 1))
        self.v.append(verts)
        self.n.append(normals)
        self.c.append(np.c_[color, np.full(len(verts), evidence)])
        self.f.append(np.asarray(faces, int).reshape(-1, 3) + self.count)
        self.count += len(verts)

    def quad(self, a, b, c, d, color, evidence):
        """Counter-clockwise when seen from outside."""
        p = np.array([a, b, c, d], float)
        n = np.cross(p[1] - p[0], p[2] - p[0])
        self.add(p, np.tile(n, (4, 1)), [(0, 1, 2), (0, 2, 3)], color, evidence)

    def triangle(self, a, b, c, color, evidence):
        p = np.array([a, b, c], float)
        n = np.cross(p[1] - p[0], p[2] - p[0])
        self.add(p, np.tile(n, (3, 1)), [(0, 1, 2)], color, evidence)

    def box(self, lo, hi, color, evidence):
        (x0, y0, z0), (x1, y1, z1) = lo, hi
        self.quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), color, evidence)
        self.quad((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0), color, evidence)
        self.quad((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1), color, evidence)
        self.quad((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0), color, evidence)
        self.quad((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0), color, evidence)
        self.quad((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), color, evidence)

    def lathe(self, cx, cz, profile, color, evidence, sides, flutes=0, depth=0.0):
        """Surface of revolution. profile: (y, radius) from bottom to top."""
        angle = np.linspace(0, 2 * math.pi, sides, endpoint=False)
        wave = 0.5 + 0.5 * np.cos(flutes * angle)
        verts, normals = [], []
        for i, (y, r) in enumerate(profile):
            rr = r * (1 - depth * wave) if flutes else np.full(sides, r)
            slope = r * depth * flutes * 0.5 * np.sin(flutes * angle) if flutes else np.zeros(sides)
            before, after = profile[max(i - 1, 0)], profile[min(i + 1, len(profile) - 1)]
            rise = after[0] - before[0]
            tilt = -(after[1] - before[1]) / rise if abs(rise) > 1e-6 else 0
            for a, q, s in zip(angle, rr, slope):
                verts.append((cx + q * math.cos(a), y, cz + q * math.sin(a)))
                normals.append((q * math.cos(a) + s * math.sin(a), tilt * q,
                                q * math.sin(a) - s * math.cos(a)))
        faces = []
        for i in range(len(profile) - 1):
            for j in range(sides):
                a, b = i * sides + j, i * sides + (j + 1) % sides
                faces += [(a, a + sides, b), (b, a + sides, b + sides)]
        self.add(verts, normals, faces, color, evidence)


def acanthus(mesh, base, out, side, width, height, lean, lod):
    """One carved leaf: it stands off the stone, its tip hangs over and is closed on top."""
    line = ((0, 0, .8), (.22, .10, .98), (.36, .16, .74), (.52, .25, 1), (.64, .36, .72), (.76, .60, .92), (.88, .92, .60), (.97, 1, .52), (1.02, .72, .40), (1.0, .05, .30))
    line = line[::3] if lod else line
    up = np.array([0, 1.0, 0])
    v = np.array([base + up * t * height + out * (d * lean + k * width * .10) + side * e * w * width / 2 for t, d, w in line for e, k in ((-1, -.6), (0, 1), (1, -.6))])
    f = np.array([q for k in range(len(line) - 1) for e in (0, 1) for q in ((3 * k + e, 3 * k + e + 1, 3 * k + e + 3), (3 * k + e + 1, 3 * k + e + 4, 3 * k + e + 3))])
    if np.cross(v[1] - v[0], v[3] - v[0]) @ out < 0:
        f = f[:, ::-1]
    n = np.zeros_like(v)
    for q in f:
        n[q] += np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]])
    mesh.add(v, n, f, LIMESTONE, INFERRED)


def capital(mesh, x, z, y0, y1, r, lod):
    """The published capital: a lower drum with bushy acanthus in two rows, an upper drum with fluted stems, vines, fruit
    and four large scrolls at the corners. The arrangement of the vines and the fruit is simplified."""
    from solids import abacus, scroll, tube
    h, sides = y1 - y0, (32, 14)[lod]
    mesh.lathe(x, z, [(y0 - .002, r * .9), (y0, r * 1.06), (y0 + .05 * h, r * 1.10), (y0 + .07 * h, r * .96), (y0 + .5 * h, r * 1.0), (y0 + .51 * h, r * 1.05), (y0 + .55 * h, r * 1.02),
                      (y0 + .75 * h, r * 1.10), (y0 + .87 * h, r * 1.30)], LIMESTONE, INFERRED, sides)
    ray = lambda a: (np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)]))
    for tier, (low, tall, lean, wide) in enumerate(((.07, .30, .30, .80), (.24, .32, .42, .80))):
        for j in range(8):
            out, side = ray(2 * math.pi * (j + tier / 2) / 8)
            acanthus(mesh, np.array([x, y0 + low * h, z]) + out * r * .97, out, side, r * wide, tall * h, lean * r, lod)
    for q in range(4):
        out, side = ray(math.pi / 4 + q * math.pi / 2)
        k = .105 * h
        scroll(mesh, np.array([x, y0 + .87 * h - k, z]) + out * r * 1.56, side, k, r * .34, lod, LIMESTONE, INFERRED)
        if lod:
            continue
        acanthus(mesh, np.array([x, y0 + .50 * h, z]) + out * r * 1.02, out, side, r * .50, .27 * h, r * .42, 0)        # stalk that carries the scroll
        front, along = ray(q * math.pi / 2)
        for s in (-1, 1):                       # fluted stems, and a vine that runs from each of them to the fruit in the middle
            foot = np.array([x, y0 + .52 * h, z]) + front * r * 1.0 + along * s * r * .42
            tube(mesh, [foot, foot + front * r * .10 + [0, .12 * h, 0], foot + front * r * .20 + along * s * r * .10 + [0, .22 * h, 0]], [.05, .045, .07], 6, LIMESTONE, INFERRED)
            tube(mesh, [foot + front * r * .12 + [0, .12 * h, 0] + along * -s * r * t + front * r * .10 * t + np.array([0, .10 * h * math.sin(4.2 * t), 0]) for t in np.linspace(0, .40, 6)],
                 .022, 5, LIMESTONE, INFERRED)
        c = np.array([x, y0 + .70 * h, z]) + front * r * 1.14                                   # pomegranate or pine cone
        mesh.lathe(c[0], c[2], [(c[1] - .13, .02), (c[1] - .10, .09), (c[1], .135), (c[1] + .09, .10), (c[1] + .12, .045), (c[1] + .17, .07), (c[1] + .175, .01)],
                   LIMESTONE, INFERRED, 10, *((8, .12) if q % 2 else (0, 0)))
    abacus(mesh, x, z, r * 1.55, y0 + .87 * h, y1, 0, lod, LIMESTONE, INFERRED)


def column(mesh, x, z, lod, stands, floor=0.0, r0=COLUMN_RADIUS, low=RED, split=BASE_HEIGHT + RED_PLASTER, known=COLUMN_HEIGHT, near=True):
    """stands: height above 0 of the bare drums that are there today. known: height up to which the column is more than a guess."""
    fine, coarse = lod == 0 and near, lod == 1 and not near
    sides, smooth = (96, 32) if fine else (12, 12) if coarse else (48, 24)
    k = r0 / COLUMN_RADIUS
    base, cap = BASE_HEIGHT * k, CAPITAL_HEIGHT * k
    top = COLUMN_HEIGHT - cap
    # White limestone Attic base: attested type, estimated profile.
    b = BASE_RADIUS * k
    mesh.lathe(x, z, [(floor + y * k, q * k if q < .85 and q > .7 else b * q) for i, (y, q) in enumerate(((0.0, 1), (0.05, 1.02), (0.14, 1.035), (0.23, 1.02), (0.28, 1), (0.30, .93), (0.38, .87),
                      (0.46, .89), (0.48, .93), (0.55, .945), (0.63, .92), (0.66, .80), (BASE_HEIGHT, COLUMN_RADIUS))) if fine or i in (0, 2, 4, 6, 8, 10, 12)], LIMESTONE, INFERRED, smooth)

    def radius(y):
        return r0 * (1 - 0.13 * max(0, (y - floor - base) / (top - floor - base)) ** 1.6)     # taper is not published

    mesh.lathe(x, z, [(floor, r0), (stands, radius(stands))], DRUM, MEASURED, smooth)
    q = radius(stands)
    mesh.add([(x, stands, z)] + [(x + q * math.cos(a), stands, z + q * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 17)],
             [(0, 1, 0)] * 18, [(0, i + 1, i) for i in range(1, 17)], DRUM, MEASURED)
    # Flat coloured plaster below, ridged white plaster above it. The diameter is that of the drums, so the plaster is a little wider.
    mesh.lathe(x, z, [(y, radius(y) + .015) for y in np.linspace(floor + base, split, 3)], low, INFERRED, smooth)
    mesh.lathe(x, z, [(split, radius(split) * 1.012 + .015), (split + .06, radius(split) * 1.012 + .015)], WHITE, INFERRED, smooth)
    for y0, y1, e in ((split + .06, min(known, top), INFERRED), (min(known, top), top, HYPOTHETICAL)):
        if y1 - y0 > .01:
            mesh.lathe(x, z, [(y, radius(y) * (1 if near else 1.06) + .015) for y in np.linspace(y0, y1, 5 if fine else 2 if coarse else 4)], WHITE, e, sides, flutes=0 if coarse else 24, depth=0.055)
    q = radius(top)
    if coarse:
        mesh.lathe(x, z, [(top - .002, q * .9), (top, q * 1.06), (top + cap * .3, q * 1.3), (top + cap * .5, q * 1.1), (top + cap * .87, q * 1.6)], LIMESTONE, INFERRED, 12)
        blocks(mesh, x - q * 1.5, x + q * 1.5, top + cap * .87, COLUMN_HEIGHT, z - q * 1.5, z + q * 1.5, LIMESTONE, INFERRED)
    else:
        capital(mesh, x, z, top, COLUMN_HEIGHT, q, 0 if fine else 1)


def blocks(mesh, x0, x1, y0, y1, z0, z1, color, evidence):
    mesh.box((min(x0, x1), y0, min(z0, z1)), (max(x0, x1), y1, max(z0, z1)), color, evidence)


def outer_walls(mesh, lod):
    """Side and rear walls: bare stone as high as it stands, with a skin of plaster in front that shows the finished wall."""
    from build_mafraq_umm_al_jimal_west_church import around, solid
    from build_mafraq_umm_al_jimal_barracks import Face
    low = min(PRONAOS_FLOOR, 0)
    ways, rough = ([around(z, 2.10 + g, low, DOOR_HEIGHT + g / 2, evidence=HYPOTHETICAL) for z in DOORS] for g in (0, .08))
    for s, stands in ((1, WEST_STANDS), (-1, EAST_STANDS)):
        x = s * (ANTA_X + WALL)
        outside, inside = Face((x, 0, 0), (0, 0, 1), (s, 0, 0)), Face((x - s * 2 * WALL, 0, 0), (0, 0, 1), (-s, 0, 0))
        solid(mesh, outside, BACK, -.6, low, COLUMN_HEIGHT, 2 * WALL, SANDSTONE, rough, stands, HYPOTHETICAL, lod=lod)
        tops(mesh, outside, stands, rough)
        for face, thick in ((outside, 2 * WALL + .03), (inside, .02)):
            face.o = face.o + face.n * .02
            frames(mesh, face, ways, low, lod)
            solid(mesh, face, BACK, -.6, low, COLUMN_HEIGHT, thick, PLASTER, ways, 6.0, HYPOTHETICAL, lod=lod, inside=False, cap=False, sure=INFERRED)
        painting(mesh, inside, ways, BACK + 1.3, -1.0, INNER_FLOOR, lod)
        # End of the wall in the line of the columns. Only its place is known, from marks on the floor blocks.
        from solids import square_pier
        square_pier(mesh, s * ANTA_X, .92, 2 * WALL + .06, 1.6, 0, COLUMN_HEIGHT, lod, PLASTER, LIMESTONE, HYPOTHETICAL)
        blocks(mesh, s * ANTA_X - WALL - .045, s * ANTA_X + WALL + .045, .69, 4.4, -.70, .935, PLASTER, INFERRED)
    back = Face((0, 0, BACK), (1, 0, 0), (0, 0, -1))
    ways, rough = ([around(x, 2.10 + g, low, DOOR_HEIGHT + g / 2, evidence=HYPOTHETICAL) for x in REAR_DOORS] for g in (0, .08))
    e = ANTA_X + WALL
    solid(mesh, back, -e, e, low, COLUMN_HEIGHT, 2 * WALL, SANDSTONE, rough, ((-e, 4.44), (-2, 4.44), (0, 6.0), (e, 6.0)), HYPOTHETICAL, lod=lod)
    tops(mesh, back, ((-e, 4.44), (-2, 4.44), (0, 6.0), (e, 6.0)), rough)
    for z, n in ((BACK - .02, -1), (BACK + 2 * WALL + .02, 1)):
        face = Face((0, 0, z), (1, 0, 0), (0, 0, n))
        frames(mesh, face, ways, low, lod)
        solid(mesh, face, -e, e, low, COLUMN_HEIGHT, 2 * WALL + .03 if n < 0 else .02, PLASTER, ways, 6.0, HYPOTHETICAL, lod=lod, inside=False, cap=False, sure=INFERRED)


def tops(mesh, face, stands, ways):
    """Upper side of the standing part, seen when the restored part is hidden."""
    for (a, y0), (b, y1) in zip(stands, stands[1:]):
        cuts = sorted({a, b, *(w[k] for w in ways for k in 'ab' if a < w[k] < b)})
        at = lambda u: y0 + (y1 - y0) * (u - a) / (b - a)
        for p, q in zip(cuts, cuts[1:]):
            m = (p + q) / 2
            if min(y0, y1) > 0 and not any(w['a'] < m < w['b'] and w['y1'] > at(m) for w in ways):
                face.quad(mesh, ((p, at(p), 0), (q, at(q), 0), (q, at(q), -2 * WALL), (p, at(p), -2 * WALL)), SANDSTONE, MEASURED)


def frames(mesh, face, ways, y, lod):
    """Plain limestone frame round each door; limestone thresholds were found."""
    for w in () if lod else ways:
        for a, b, y0, y1, d in ((w['a'] - .24, w['a'], y, w['y1'], .06), (w['b'], w['b'] + .24, y, w['y1'], .06), (w['a'] - .24, w['b'] + .24, w['y1'], w['y1'] + .28, .06),
                                (w['a'] - .32, w['b'] + .32, w['y1'] + .28, w['y1'] + .40, .16)):
            face.box(mesh, a, b, y0, y1, 0, d, LIMESTONE, HYPOTHETICAL)


def painting(mesh, face, ways, u0, u1, y, lod):
    """Red and yellow panels in dark frames under a blue cornice. The colours were found on the corridor walls; the design is not clear, so its order is a guess."""
    d, top = .012, y + 3.6
    free = [u0] + [q for w in sorted(ways, key=lambda w: w['a']) for q in (w['a'] - .36, w['b'] + .36)] + [u1]
    for a, b in zip(free[::2], free[1::2]):
        if b - a < 1:
            continue
        sheet = lambda p, q, low, high, color, deep: face.quad(mesh, ((p, low, deep), (q, low, deep), (q, high, deep), (p, high, deep)), color, HYPOTHETICAL)
        sheet(a, b, y, y + .55, GREY_GREEN, d)
        sheet(a, b, y + .55, y + .63, STRIPE, d)
        n = max(1, round((b - a) / 1.7))
        for i in range(n):
            p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            m = p + (q - p) * .68
            for g, h, color in ((p + .06, m - .06, WALL_RED), (m + .06, q - .06, YELLOW)):
                sheet(g, h, y + .75, top - .35, STRIPE, d)
                sheet(g + .05, h - .05, y + .80, top - .40, color, 2 * d)
        face.box(mesh, a, b, top - .22, top - .10, 0, .05, BLUE, HYPOTHETICAL)
        face.box(mesh, a, b, top - .10, top, 0, .11, WHITE, HYPOTHETICAL)


def inner_temple(mesh, lod):
    """The first temple inside the later one: two front columns between square wall ends, eight supports on each side, six at the back."""
    from solids import square_pier
    for s in (-1, 1):
        column(mesh, s * PRONAOS_X, PRONAOS_Z, lod, PRONAOS_STANDS, PRONAOS_FLOOR)
        x = s * INNER_X
        blocks(mesh, x - .93, x + .93, PRONAOS_FLOOR, ANTA_STANDS[s], INNER_FRONT - .05, INNER_FRONT - 2.0, SANDSTONE, MEASURED)
        square_pier(mesh, x, INNER_FRONT, 1.92, 2.05, PRONAOS_FLOOR, COLUMN_HEIGHT, lod, PLASTER, LIMESTONE, INFERRED)
        blocks(mesh, s * (SIDE_X - .6), s * (SIDE_X + .6), PRONAOS_FLOOR, 1.0, INNER_FRONT - 2.0, SIDE_Z[0], SANDSTONE, MEASURED)
        blocks(mesh, s * (SIDE_X - .59), s * (SIDE_X + .59), 1.0, COLUMN_HEIGHT, INNER_FRONT - 2.0, SIDE_Z[0], PLASTER, HYPOTHETICAL)
        for i, z in enumerate(SIDE_Z):
            column(mesh, s * SIDE_X, z, lod, EAST_THIRD_STANDS if (s, i) == (-1, 2) else .75, INNER_FLOOR, SIDE_RADIUS, (RED, YELLOW)[i % 2], 5.0, 8.45, near=False)
        # Later walls between these columns carried the seats and the platforms behind them.
        blocks(mesh, s * (SIDE_X - .42), s * (SIDE_X + .42), INNER_FLOOR, 1.0, SIDE_Z[0], REAR_Z, SANDSTONE, MEASURED)
        z0, z1, high = EAST_LATER_WALL
        for a, b, y0, y1, e in ((SIDE_Z[0], REAR_Z, 1.0, UPPER_FLOOR, INFERRED),) if s > 0 else (
                (SIDE_Z[0], z1, 1.0, UPPER_FLOOR, INFERRED), (z1, z0, 1.0, high, MEASURED), (z1, z0, high, UPPER_FLOOR, INFERRED), (z0, REAR_Z, 1.0, UPPER_FLOOR, INFERRED)):
            blocks(mesh, s * (SIDE_X - .42), s * (SIDE_X + .42), y0, y1, a, b, SANDSTONE, e)
        heart(mesh, s * SIDE_X, REAR_Z, s, lod, 7.6 if s > 0 else 6.86)
    for x in REAR_X:
        column(mesh, x, REAR_Z, lod, REAR_WEST_STANDS if x == REAR_X[3] else REAR_STANDS, INNER_FLOOR, SIDE_RADIUS, YELLOW if abs(x) < 3 else RED, 5.0, 8.45, near=False)
    blocks(mesh, -SIDE_X, SIDE_X, INNER_FLOOR, 1.0, REAR_Z - .4, REAR_Z + .4, SANDSTONE, MEASURED)
    blocks(mesh, -SIDE_X, SIDE_X, 1.0, UPPER_FLOOR, REAR_Z - .4, REAR_Z + .4, SANDSTONE, INFERRED)
    beam = (COLUMN_HEIGHT, COLUMN_HEIGHT + .7)
    blocks(mesh, -SIDE_X - .6, SIDE_X + .6, *beam, PRONAOS_Z - .6, PRONAOS_Z + .6, PLASTER, HYPOTHETICAL)
    blocks(mesh, -SIDE_X - .6, SIDE_X + .6, *beam, REAR_Z - .6, REAR_Z + .6, PLASTER, HYPOTHETICAL)
    for s in (-1, 1):
        blocks(mesh, s * (SIDE_X - .6), s * (SIDE_X + .6), *beam, PRONAOS_Z - .6, REAR_Z + .6, PLASTER, HYPOTHETICAL)


def heart(mesh, x, z, s, lod, stands):
    """Corner support: a square pier with two half-columns, heart-shaped on the plan."""
    r, top = SIDE_RADIUS, COLUMN_HEIGHT - 1.4
    for y0, y1, e, grow, color in ((INNER_FLOOR, stands, MEASURED, 0, SANDSTONE), (stands, 8.45, INFERRED, 0, WHITE), (8.45, top, HYPOTHETICAL, 0, WHITE),
                                   (INNER_FLOOR, stands, INFERRED, .015, WHITE)):
        g = r + grow
        blocks(mesh, x - g, x + g, y0, y1, z - g, z + g, color, e)
        for cx, cz in ((x - s * r, z), (x, z + r)):
            mesh.lathe(cx, cz, [(y0, g), (y1, g)], color, e, (24, 12)[lod])
    x0, x1 = x + s * (r + .15), x - s * (2 * r + .15)
    blocks(mesh, x0, x1, top, COLUMN_HEIGHT, z - r - .15, z + 2 * r + .15, LIMESTONE, HYPOTHETICAL)


def seats(mesh, lod):
    """The small theatre of the 1st century AD. Four rows and the walk below them are there today; the upper rows were lost."""
    n, zc = (24, 12)[lod], ORCHESTRA_Z
    tops = [1.48] + [1.87 + .3633 * k for k in range(4)] + [2.96 + .38 * k for k in range(1, 6)]
    radii = [ORCHESTRA_R] + [ORCHESTRA_R + 1.5 + .58 * k for k in range(9)] + [ORCHESTRA_R + 1.5 + .58 * 9]
    wide = SIDE_X - .42
    at = lambda r, a: (r * math.sin(a), zc - r * math.cos(a))
    for i, y in enumerate(tops):
        e, below = MEASURED if i < 5 else HYPOTHETICAL, tops[i - 1] if i else INNER_FLOOR
        r0, r1 = radii[i], radii[i + 1]
        lim = lambda r: math.asin(min(1, wide / r))
        for j in range(n):
            t0, t1 = -1 + 2 * j / n, -1 + 2 * (j + 1) / n
            # Beyond the side walls a row only exists behind the middle.
            (a, b), (c, d) = (at(r0, t0 * lim(r0)), at(r0, t1 * lim(r0))), (at(r1, t1 * lim(r1)), at(r1, t0 * lim(r1)))
            mesh.quad((a[0], below, a[1]), (b[0], below, b[1]), (b[0], y, b[1]), (a[0], y, a[1]), SEAT, e)
            mesh.quad((a[0], y, a[1]), (b[0], y, b[1]), (c[0], y, c[1]), (d[0], y, d[1]), (PALE, PURPLE)[j % 2] if i == 0 else SEAT, e)
        for s in (-1, 1):                           # ends of the rows
            if r0 < wide:
                p, q = s * r0, s * min(r1, wide)
                k = [(p, INNER_FLOOR, zc), (q, INNER_FLOOR, zc), (q, y, zc), (p, y, zc)]
                mesh.quad(*(k if s > 0 else k[::-1]), SEAT, e)
        if i and not lod:                           # three stairs: a half step in front of every row
            for a in (-.72, 0, .72):
                (x, z), out, side = at(r0 - .13, a), np.array([math.sin(a), 0, -math.cos(a)]), np.array([math.cos(a), 0, math.sin(a)])
                c = np.array([x, 0, z])
                p = [c - side * .35 - out * .15, c + side * .35 - out * .15, c + side * .35 + out * .15, c - side * .35 + out * .15]
                h = [np.array([0, below + .004, 0]), np.array([0, (below + y) / 2, 0])]
                mesh.quad(p[0] + h[0], p[1] + h[0], p[1] + h[1], p[0] + h[1], SEAT, e)
                mesh.quad(p[0] + h[1], p[1] + h[1], p[2] + h[1], p[3] + h[1], SEAT, e)
                mesh.quad(p[1] + h[0], p[2] + h[0], p[2] + h[1], p[1] + h[1], SEAT, e)
                mesh.quad(p[3] + h[0], p[0] + h[0], p[0] + h[1], p[3] + h[1], SEAT, e)
    y, r = UPPER_FLOOR, radii[-1]                   # platform behind the seats
    lim = math.asin(wide / r)
    for j in range(n):
        a, b = at(r, (-1 + 2 * j / n) * lim), at(r, (-1 + 2 * (j + 1) / n) * lim)
        mesh.quad((a[0], y, a[1]), (b[0], y, b[1]), (b[0], y, REAR_Z), (a[0], y, REAR_Z), SEAT, INFERRED)
    # Floor of the orchestra: long slabs of white, red and purple sandstone, running north to south.
    y = INNER_FLOOR + .005
    mesh.quad((-ORCHESTRA_R, y, zc + 2.6), (ORCHESTRA_R, y, zc + 2.6), (ORCHESTRA_R, y, zc - ORCHESTRA_R - .3), (-ORCHESTRA_R, y, zc - ORCHESTRA_R - .3), PURPLE, INFERRED)
    count = 13
    for i in range(count):
        x0, x1 = (-1 + 2 * i / count) * ORCHESTRA_R, (-1 + 2 * (i + 1) / count) * ORCHESTRA_R
        z0, z1 = (zc - math.sqrt(max(0, ORCHESTRA_R ** 2 - x * x)) for x in (x0, x1))
        y = INNER_FLOOR + .01
        mesh.quad((x0, y, zc + 2.6), (x1, y, zc + 2.6), (x1, y, z1), (x0, y, z0), (PALE, RED_STONE, PALE, PURPLE)[i % 4], MEASURED)


def superstructure(mesh, lod):
    """The architrave was never found. Everything here is a labelled hypothesis."""
    h, e = COLUMN_HEIGHT, ANTA_X + WALL + .05
    front, back = .85, BACK - .05
    from church import roof_face
    from solids import sweep
    steps = [(0, 0), (0, .22), (.05, .24), (.05, .46), (.12, .47), (.12, .56), (.04, .57), (.04, 1.08), (.16, 1.09), (.16, 1.20), (.40, 1.22), (.46, 1.32), (.46, 1.50)]
    colors = [PLASTER] * 3 + [WHITE] * 3 + [RED] + [WHITE] * 2 + [LIMESTONE] * 3
    if lod:
        steps, colors = [steps[k] for k in (0, 5, 6, 7, 9, 10, 12)], [PLASTER, WHITE, RED, WHITE, LIMESTONE, LIMESTONE]
    path = [(0, back), (-e, back), (-e, front), (e, front), (e, back), (0, back)]
    sweep(mesh, path, [(o, h + y) for o, y in steps], colors, HYPOTHETICAL, caps=False)
    for x0, x1, z0, z1 in ((-e, e, -.85, front), (-e, e, back, back + 1.3), (-e, -e + 1.3, back + 1.3, -.85), (e - 1.3, e, back + 1.3, -.85)):
        blocks(mesh, x0 + .01 * (x0 == -e), x1 - .01 * (x1 == e), h + .001, h + 1.4, z0 + .01 * (z0 == back), z1 - .01 * (z1 == front), PLASTER, HYPOTHETICAL)
    count = (64, 26)[lod]
    for i in range(count):
        x = -e + (i + .5) * 2 * e / count
        blocks(mesh, x - .11, x + .11, h + 1.02, h + 1.20, front + .1, front + .34, WHITE, HYPOTHETICAL)
    # Gable and roof. A flat wooden ceiling hides the roof from below.
    y0, y1, w = h + 1.50, TOTAL_HEIGHT, e + .46
    a, b, inset = front + .46, back - .46, front - .02
    mesh.triangle((-w + 1.6, y0, inset), (w - 1.6, y0, inset), (0, y1 - .36, inset), PLASTER, HYPOTHETICAL)
    mesh.triangle((w, y0, b), (-w, y0, b), (0, y1, b), PLASTER, HYPOTHETICAL)
    for s in (-1, 1):
        c, d = (0, y1 - .36, a), (s * (w - 1.6), y0, a)
        ci, di = (0, y1 - .36, inset), (s * (w - 1.6), y0, inset)
        A, B = (s * w, y0, a), (0, y1, a)
        quads = [((d, A, B, c), LIMESTONE), ((c, ci, di, d), WHITE)]
        k = [(s * w, y0, b), (s * w, y0, a), (0, y1, a), (0, y1, b)]
        roof_face(mesh, k[::-1][2:] + k[::-1][:2] if s > 0 else k, lod, HYPOTHETICAL, TILE, TIMBER)
        for k, color in quads:
            mesh.quad(*(k if s > 0 else k[::-1]), color, HYPOTHETICAL)
    y = h + .75
    mesh.quad((-e + 1.3, y, back + 1.3), (e - 1.3, y, back + 1.3), (e - 1.3, y, -.85), (-e + 1.3, y, -.85), TIMBER, HYPOTHETICAL)
    for i in range(0 if lod else 24):
        z = -1.9 - 1.67 * i
        blocks(mesh, -e + 1.3, e - 1.3, y - .28, y, z - .14, z + .14, TIMBER, HYPOTHETICAL)


def floors(mesh):
    """Paving of the porch and the corridors. Limestone slabs were found in the north of the west corridor."""
    y, e = PRONAOS_FLOOR + .01, ANTA_X - WALL
    mesh.quad((-e, y, STYLOBATE_BACK), (e, y, STYLOBATE_BACK), (e, y, SIDE_Z[0]), (-e, y, SIDE_Z[0]), PALE, INFERRED)
    for s in (-1, 1):
        a, b = sorted((s * (SIDE_X + .42), s * e))
        y = INNER_FLOOR + .01
        mesh.quad((a, y, SIDE_Z[0]), (b, y, SIDE_Z[0]), (b, y, BACK + 1.24), (a, y, BACK + 1.24), PALE, INFERRED)
    a = SIDE_X - .42
    mesh.quad((-a, y, REAR_Z - .4), (a, y, REAR_Z - .4), (a, y, BACK + 1.24), (-a, y, BACK + 1.24), PALE, INFERRED)
    for s in (-1, 1):
        a, b = sorted((s * ORCHESTRA_R, s * (SIDE_X - .42)))
        mesh.quad((a, y, SIDE_Z[0]), (b, y, SIDE_Z[0]), (b, y, ORCHESTRA_Z), (a, y, ORCHESTRA_Z), PALE, INFERRED)
    mesh.quad((-ORCHESTRA_R, y, SIDE_Z[0]), (ORCHESTRA_R, y, SIDE_Z[0]), (ORCHESTRA_R, y, ORCHESTRA_Z + 2.6), (-ORCHESTRA_R, y, ORCHESTRA_Z + 2.6), PALE, INFERRED)
    y0, y1, z = PRONAOS_FLOOR + .01, INNER_FLOOR + .01, SIDE_Z[0]
    mesh.quad((-e, y0, z), (e, y0, z), (e, y1, z), (-e, y1, z), PALE, INFERRED)
    for s in (-1, 1):                               # the two stretches of floor blocks under the front columns are there
        a, b = sorted((s * GAP, s * STYLOBATE_WIDTH / 2))
        z0, z1 = STYLOBATE_BACK - .01, STYLOBATE_EDGE + .01
        mesh.quad((a, .004, z1), (b, .004, z1), (b, .004, z0), (a, .004, z0), SANDSTONE, MEASURED)
        mesh.quad((a, -FORECOURT_DROP, z1), (b, -FORECOURT_DROP, z1), (b, .004, z1), (a, .004, z1), SANDSTONE, INFERRED)
        mesh.quad((b, y0, z0), (a, y0, z0), (a, .004, z0), (b, .004, z0), SANDSTONE, MEASURED)
        x = s * (STYLOBATE_WIDTH / 2 + .004)
        k = [(x, -FORECOURT_DROP, z1), (x, -FORECOURT_DROP, z0), (x, .004, z0), (x, .004, z1)]
        mesh.quad(*(k if s > 0 else k[::-1]), SANDSTONE, INFERRED)
        k = [(s * (GAP - .01), y, z) for _, y, z in k]      # the end beside the steps
        mesh.quad(*(k if s < 0 else k[::-1]), SANDSTONE, INFERRED)
        # The foot of the side wall goes down to the forecourt instead of ending in the air. How far back the ground beside it lies this low is not known.
        # It rises again in three steps, as if with the ground: a guess like the rest of it.
        for (za, low), (zb, up) in zip(((z0, -FORECOURT_DROP), (-8.0, -1.28), (-11.2, -.95), (-14.4, -.62)), ((-8.0, -1.28), (-11.2, -.95), (-14.4, -.62), (-17.6, PRONAOS_FLOOR))):
            k = [(x, low, za), (x, low, zb), (x, PRONAOS_FLOOR, zb), (x, PRONAOS_FLOOR, za)]
            mesh.quad(*(k if s > 0 else k[::-1]), SANDSTONE, HYPOTHETICAL)
            k = [(x, PRONAOS_FLOOR, za), (x, PRONAOS_FLOOR, zb), (s * ANTA_X, PRONAOS_FLOOR, zb), (s * ANTA_X, PRONAOS_FLOOR, za)]
            mesh.quad(*(k if s > 0 else k[::-1]), SANDSTONE, HYPOTHETICAL)
            k = [(x, low, zb), (s * ANTA_X, low, zb), (s * ANTA_X, up, zb), (x, up, zb)]
            mesh.quad(*(k if s > 0 else k[::-1]), SANDSTONE, HYPOTHETICAL)
    count = 10                                      # steps between the two stretches of floor blocks; their number is worked out
    for i in range(count):
        y0, z = -FORECOURT_DROP * (i + 1) / count, STYLOBATE_EDGE - .9 + .32 * (i + 1)
        mesh.box((-GAP, -FORECOURT_DROP, z - .32), (GAP, y0 + FORECOURT_DROP / count, z), LIMESTONE, HYPOTHETICAL)
    mesh.box((-GAP, PRONAOS_FLOOR, STYLOBATE_BACK), (GAP, 0, STYLOBATE_EDGE - .9), LIMESTONE, HYPOTHETICAL)


def ground(mesh):
    """Shown only in the 3D viewer: at the site the real platform is there."""
    w = STYLOBATE_WIDTH / 2
    for s in (-1, 1):
        blocks(mesh, s * GAP, s * w, -FORECOURT_DROP, 0, STYLOBATE_BACK, STYLOBATE_EDGE, SANDSTONE, PLATFORM)
    mesh.box((-w, -FORECOURT_DROP, BACK), (w, PRONAOS_FLOOR, STYLOBATE_BACK), SANDSTONE, PLATFORM)
    mesh.box((.03 - GAP, -FORECOURT_DROP, STYLOBATE_BACK), (GAP - .03, -.02, STYLOBATE_EDGE - .93), SANDSTONE, PLATFORM)      # the ground behind the steps hides the feet of the columns behind it
    back = BACK
    mesh.quad((-26, -FORECOURT_DROP, 24), (26, -FORECOURT_DROP, 24), (26, -FORECOURT_DROP, back - 5),
              (-26, -FORECOURT_DROP, back - 5), GROUND, CONTEXT)


def subdivide(v, n, c, f, limit):
    """Split long edges so that shading baked per vertex has somewhere to live."""
    while True:
        a, b, d = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
        lengths = np.stack([np.linalg.norm(b - a, axis=1), np.linalg.norm(d - b, axis=1), np.linalg.norm(a - d, axis=1)], 1)
        # Thin slivers such as flutes are left alone: they are long in one direction only.
        area = np.linalg.norm(np.cross(b - a, d - a), axis=1) / 2
        split = (lengths.max(1) > limit) & (area > .22 * limit)
        if not split.any():
            return v, n, c, f
        edge = lengths[split].argmax(1)
        g = f[split]
        k = np.arange(len(g))
        i, j, o = g[k, edge], g[k, (edge + 1) % 3], g[k, (edge + 2) % 3]
        middle = len(v) + k
        v = np.r_[v, (v[i] + v[j]) / 2]
        n = np.r_[n, n[i]]
        c = np.r_[c, c[i]]
        f = np.r_[f[~split], np.c_[i, middle, o], np.c_[middle, j, o]]


def ambient_occlusion(v, n, c, f, directions=96, grid=640):
    """Share of the sky each vertex can see, from depth maps drawn along many directions."""
    rng = np.random.default_rng(7)
    solid = f[c[f[:, 0], 3] >= PLATFORM]
    a, b, d = v[solid[:, 0]], v[solid[:, 1]], v[solid[:, 2]]
    area = np.linalg.norm(np.cross(b - a, d - a), axis=1) / 2
    pick = np.repeat(np.arange(len(solid)), np.ceil(area * 420).astype(int) + 2)
    s, t = np.sqrt(rng.random(len(pick))), rng.random(len(pick))
    cloud = a[pick] * (1 - s)[:, None] + b[pick] * (s * (1 - t))[:, None] + d[pick] * (s * t)[:, None]
    seen = np.zeros(len(v))
    total = np.zeros(len(v))
    size = np.linalg.norm(np.ptp(v[c[:, 3] >= PLATFORM], 0))
    centre = (cloud.max(0) + cloud.min(0)) / 2
    probe = v + n * .07
    for i in range(directions):
        up = 1 - (i + .5) / directions * 1.35           # a little light also comes from below the horizon
        turn = i * math.pi * (3 - math.sqrt(5))
        flat = math.sqrt(max(0, 1 - up * up))
        w = np.array([flat * math.cos(turn), up, flat * math.sin(turn)])
        x = np.cross(w, [0, 0, 1.0] if abs(w[1]) > .9 else [0, 1.0, 0])
        x /= np.linalg.norm(x)
        y = np.cross(w, x)
        scale = grid / size

        def cell(p):
            q = np.clip(((p - centre) @ np.c_[x, y] * scale + grid / 2).astype(int), 0, grid - 1)
            return q[:, 0] * grid + q[:, 1]
        nearest = np.full(grid * grid, -1e9)
        np.maximum.at(nearest, cell(cloud), cloud @ w)
        weight = np.maximum(n @ w, 0) * (1 if up > 0 else .35)
        seen += weight * (nearest[cell(probe)] < probe @ w + 1.6 / scale)
        total += weight
    return np.where(total > 0, seen / np.maximum(total, 1e-9), .5) ** .9


def build(lod):
    mesh = Mesh()
    for x, stands in zip(COLUMN_X, STUMPS):
        column(mesh, x, 0.0, lod, stands)
    outer_walls(mesh, lod)
    inner_temple(mesh, lod)
    seats(mesh, lod)
    floors(mesh)
    superstructure(mesh, lod)
    ground(mesh)
    return shade(mesh, (2.6, 6.0)[lod], ROUGHNESS)


def shade(mesh, limit, roughness):
    """Vertex data with baked ambient occlusion and the roughness of each colour."""
    v, n, c, f = (np.concatenate(a) for a in (mesh.v, mesh.n, mesh.c, mesh.f))
    v, n, c, f = subdivide(v, n, c, f, limit)
    rough = np.zeros(len(v))
    for color, value in roughness.items():
        rough[(c[:, :3] == color).all(1)] = value
    assert (rough > 0).all()
    detail = np.round(np.c_[np.ones(len(v)), rough] * 255)       # the light is worked out by materials/finish.py
    return v.astype('<f4'), n, c.astype('u1'), f, detail.astype('u1')


def write_glb(path, lods, extras, name='Great Temple porch', script='build_great_temple.py'):
    blob, views, accessors, meshes = b'', [], [], []

    def store(data, target, **accessor):
        nonlocal blob
        blob += b'\0' * (-len(blob) % 4)
        views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': len(data), 'target': target})
        if 'stride' in accessor:
            views[-1]['byteStride'] = accessor.pop('stride')
        accessors.append({'bufferView': len(views) - 1, **accessor})
        blob += data
        return len(accessors) - 1

    from materials.finish import finish
    lods, masonry, ranges = finish(path.parent.name, lods)
    extras = {**extras, 'masonry': masonry, 'ranges': ranges, 'detail': 'TEXCOORD_0: x how open the point is, y roughness; _SURFACE: x square root of the light from other surfaces, y material number + 16 x kind of masonry; _TODAY: how open the point is among the standing stones only'}
    for i, (v, n, c, f, detail) in enumerate(lods):
        packed = np.zeros((len(n), 4), 'i1')
        packed[:, :3] = np.round(n * 127)
        packed[:, 3] = detail[:, 4]
        detail = detail[:, :4]
        attributes = {
            'POSITION': store(v.tobytes(), 34962, componentType=5126, count=len(v), type='VEC3',
                              min=v.min(0).tolist(), max=v.max(0).tolist()),
            'NORMAL': store(packed.tobytes(), 34962, componentType=5120, normalized=True, count=len(v),
                            type='VEC3', stride=4),
            'COLOR_0': store(c.tobytes(), 34962, componentType=5121, normalized=True, count=len(v), type='VEC4'),
            'TEXCOORD_0': store(detail.tobytes(), 34962, componentType=5121, normalized=True, count=len(v), type='VEC2', stride=4),
        }
        accessors.append({**accessors[-1], 'byteOffset': 2})        # the same bytes, two further on
        attributes['_SURFACE'] = len(accessors) - 1
        accessors.append({**accessors[attributes['NORMAL']], 'byteOffset': 3, 'type': 'SCALAR'})       # the free byte after the normal
        attributes['_TODAY'] = len(accessors) - 1
        indices = store(f.astype('<u4').tobytes(), 34963, componentType=5125, count=f.size, type='SCALAR')
        meshes.append({'name': f'lod{i}', 'primitives': [{'attributes': attributes, 'indices': indices, 'material': 0}]})
    doc = {'asset': {'version': '2.0', 'generator': f'TouRathi {script}', 'extras': extras},
           'extensionsUsed': ['KHR_mesh_quantization'], 'extensionsRequired': ['KHR_mesh_quantization'],
           'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0, 'name': name}],
           'materials': [{'name': 'plaster and stone', 'pbrMetallicRoughness': {'metallicFactor': 0, 'roughnessFactor': 1}}],
           'meshes': meshes, 'accessors': accessors, 'bufferViews': views, 'buffers': [{'byteLength': len(blob)}]}
    text = json.dumps(doc, separators=(',', ':')).encode()
    text += b' ' * (-len(text) % 4)
    blob += b'\0' * (-len(blob) % 4)
    path.write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(text) + len(blob)) +
                     struct.pack('<II', len(text), 0x4E4F534A) + text +
                     struct.pack('<II', len(blob), 0x004E4942) + blob)


def check(v, n, c, f):
    """The build fails if the model stops matching the published measurements."""
    assert np.isfinite(v).all() and f.max() < len(v)
    solid = v[c[:, 3] >= HYPOTHETICAL]
    assert 0 <= solid[:, 1].max() - TOTAL_HEIGHT < .1 and solid[:, 1].min() >= -FORECOURT_DROP - 1e-6
    shaft = v[(c[:, 3] == MEASURED)]
    for x, stands in zip(COLUMN_X, STUMPS):
        low = shaft[(np.abs(shaft[:, 0] - x) < 1.0) & (np.abs(shaft[:, 2]) < 1.0)]
        assert abs(low[:, 1].max() - stands) < 1e-4, 'only the stumps stand'
        width = low[:, 0].max() - low[:, 0].min()
        assert abs(width - 1.5) < 0.03, f'column diameter {width}'
        assert abs((low[:, 0].max() + low[:, 0].min()) / 2 - x) < 0.005
    tri = v[f]
    face = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    agree = np.einsum('ij,ij->i', face, n[f].mean(1))
    area = np.linalg.norm(face, axis=1)
    flipped = (agree < 0) & (area > 1e-9)
    assert flipped.mean() < 0.002, f'{flipped.sum()} triangles face the wrong way'


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(2) as pool:
        lods = list(pool.map(build, (0, 1)))
    for lod in lods:
        check(*lod[:4])
    write_glb(OUT / 'model.glb', lods, {
        'license': 'Original geometry for TouRathi, built from published measurements',
        'evidence': 'COLOR_0 alpha: 255 measured, 170 inferred, 85 hypothetical, 40 surviving platform, 0 viewer-only ground',
        'detail': 'TEXCOORD_0: x ambient occlusion, y roughness'})
    print('model.glb', (OUT / 'model.glb').stat().st_size, 'bytes; triangles', [len(x[3]) for x in lods],
          'vertices', [len(x[0]) for x in lods])
