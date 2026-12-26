"""Build assets/ar/ajloun-mar-elias-church/model.glb: the great upper church of Tell Mar Elias with its floor of about AD 622-624.

Plan: the published plan has a wrong scale, so it was scaled with the sizes given in the same article (Nassar and Sabbagh 2016).
Only low walls, bases and mosaics remain; every height is inferred or a guess.
Numbers and sources: docs/ar/research/ajloun-mar-elias-great-church.md
The floor follows the panels described and photographed there; what is still in place on the plan is measured, the rest of a panel inferred.
Usage: python tools/ar/build_ajloun_mar_elias_church.py
"""
import math
from pathlib import Path

import numpy as np

from basilica import front, nave_roof, rows, sanctuary, side, slope
from church import (HYPOTHETICAL, INFERRED, JOINTS, MEASURED, TILES, TIMBER, Mesh, apse, around, box, disc, east, finish, floor, grille, ground, hole, north,
                    place, ring, roof_face, save, shape, skirt, solid, south, turned, west)

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'ajloun-mar-elias-church'

# +X runs along the nave towards the apse, +Z is south; 0 is the inner face of the west wall on the middle line.
XS, ROW, SHAFT = (4.1, 7.5, 11.0, 14.5, 18.0, 21.5), 3.8, .20
IN_Z, WALL = 10.05, 1.0
OUT_Z, OUT_W, MOUTH, OUT_E = IN_Z + WALL, -.8, 29.7, 34.5
APSE_R = 3.1
SIDE_APSES = ((-1, 17.4, 2.6), (1, 16.5, 2.85))         # north, south: middle and radius
PORCH_W, PORCH_WALL, PORCH_DOOR = -4.7, .6, 3.2
# --- Heights: columns from the thin shaft, the rest chosen so that the parts fit together. ---
COLUMN, LOW, HIGH, NAVE, RIDGE, SPRING, SIDE_SPRING = 3.9, 5.9, 7.6, 9.8, 12.0, 4.2, 2.6
PORCH_LOW, PORCH_HIGH = 3.9, 5.3
THICK = .55

STONE, PLASTER, CAP = (216, 200, 168), (232, 224, 206), (222, 208, 180)
PAVING = (198, 186, 160)
WHITE, RED, PINK, GREY, OCHRE = (228, 220, 200), (142, 62, 54), (196, 124, 106), (92, 88, 88), (204, 164, 92)
SHADE, IRON = (214, 202, 180), (84, 78, 72)
GROUND = (170, 160, 116)
JOINTS[STONE] = (172, 156, 124)
ROUGHNESS = {STONE: .84, PLASTER: .74, CAP: .7, PAVING: .8, WHITE: .5, RED: .5, PINK: .5, GREY: .5, OCHRE: .5, SHADE: .5, IRON: .6, GROUND: .96, TILES: .85, TIMBER: .8, JOINTS[STONE]: .9}
INNER = ROW + THICK / 2


def body(mesh, lod):
    e = HYPOTHETICAL
    lights = [around(x, .85, 7.95, 9.2, rise=.42) for x in np.arange(2.3, 28, 3.45)]
    for s in (-1, 1):
        rows(mesh, lod, XS, s * ROW, SHAFT, COLUMN, .5, 25.0, COLUMN + 1.5, NAVE, THICK, (CAP, CAP, PLASTER), (.1,) * 4 + (0, .1), lights, base=.3, capital=.45, square=1.7)
        box(mesh, 0, .5, 0, COLUMN, s * ROW - .3, s * ROW + .3, STONE, INFERRED)
        solid(mesh, west(0), *sorted((s * ROW - .27, s * ROW + .27)), COLUMN, NAVE, .5, PLASTER, (), None, e, lod=lod, cap=False, ends=True)
        for w in lights:
            grille(mesh, south(s * ROW + THICK / 2), w, THICK, IRON, e, gap=.42, lod=lod)       # 8 m up: few bars are enough
        solid(mesh, south(s * ROW + .275), 25.0, MOUTH, 0, NAVE, THICK, PLASTER, [around(27.4, 1.6, 0, 3.4, evidence=e), around(27.4, .85, 7.95, 9.2, rise=.42)], None, e, lod=lod, cap=False, ends=True)       # nothing of these walls is on the plan
        solid(mesh, south(s * ROW + THICK / 2), MOUTH, OUT_E - .59, LOW - .05, NAVE, THICK, PLASTER, (), None, e, lod=lod, cap=False)     # the same wall above the roofs beside the apse
    nave_roof(mesh, lod, OUT_W, OUT_E, INNER, ROW, NAVE, RIDGE, 12)
    doors, high = [(-6.8, 1.2, 2.4), (0, 1.8, 3.1), (6.8, 1.2, 2.4)], [around(z, .9, 6.9, 8.6, rise=.45, evidence=e) for z in (-1.7, 0, 1.7)]
    front(mesh, lod, OUT_W, .8, INNER, (OUT_Z, OUT_Z), NAVE, RIDGE, HIGH, LOW, doors, STONE, .6, high, known=INFERRED, courses=0)
    for z, w, h in doors:                       # plain stone frames
        for q in (z - w / 2 - .02, z + w / 2 - .06):
            box(mesh, -.14, .06, .034, h, q, q + .08, STONE, e)
        box(mesh, -.14, .06, h - .06, h + .06, z - w / 2 - .02, z + w / 2 + .02, STONE, e)
    for z, w, h in doors:                       # ends of the standing wall beside each door, hidden behind the rebuilt frame
        broken_ends(mesh, west(OUT_W), z - w / 2, z + w / 2, .6, .8)
    for w in high:
        grille(mesh, west(OUT_W), w, .8, IRON, e, gap=.24, lod=lod)
    for a, b, top in ((-INNER, INNER, NAVE), (-OUT_Z, -INNER, lambda z: slope(z, INNER, OUT_Z, HIGH, LOW)), (INNER, OUT_Z, lambda z: slope(z, INNER, OUT_Z, HIGH, LOW))):
        ways = [around(z, w + .08, -.02, h + .05, evidence=e) for z, w, h in doors if a < z < b]            # plaster on the inside
        ways += [around(z, .98, 6.86, 8.65, rise=.49, evidence=e) for z in (-1.7, 0, 1.7) if a < z < b < 5]
        solid(mesh, west(.004), a, b, 0, top, .02, PLASTER, ways, None, INFERRED, lod=lod, cap=False)
    mesh.triangle((.024, NAVE, INNER), (.024, NAVE, -INNER), (.024, RIDGE - .15, 0), PLASTER, e)
    for s in (-1, 1):                           # the end walls reach up to the roof boards
        a, b = sorted((s * INNER, s * OUT_Z))
        high_at = lambda z: slope(z, INNER, OUT_Z, HIGH, LOW)
        for face in (west(OUT_W), east(OUT_E)):
            face.quad(mesh, ((a, high_at(a) - .02, -.01), (b, high_at(b) - .02, -.01), (b, high_at(b) + .13, -.01), (a, high_at(a) + .13, -.01)), STONE, e)
    for face in (south(INNER), north(-INNER)):              # ends of the walls that carry the gables
        for x0, x1 in ((OUT_W, .03), (OUT_E - .6, OUT_E)):
            face.quad(mesh, ((x0, HIGH - 1.2, 0), (x1, HIGH - 1.2, 0), (x1, NAVE, 0), (x0, NAVE, 0)), STONE, e)
    for s, x, r in SIDE_APSES:
        way = hole(x - r, x + r, 0, SIDE_SPRING + r, r)
        small = [around(a, .7, 3.4, 4.7, rise=.35, evidence=e) for a in (2.5, 6.5, 10.5, 23.0, 26.5)]
        side(mesh, lod, s, OUT_W, OUT_E, OUT_Z, WALL, INNER, HIGH, LOW, STONE, .7, [way], small, beams=12, lining=PLASTER, courses=0)
        for w in small:
            grille(mesh, south(OUT_Z) if s > 0 else north(-OUT_Z), w, WALL, IRON, e, gap=.24, lod=lod)
        part = Mesh()
        apse(part, 0, 0, r, .8, 0, 0, SIDE_SPRING, lod, STONE, PLASTER, .7, rest=e, windows=[(0, .16, 1.5, 2.45)])
        for i, (v, n) in enumerate(zip(part.v, part.n)):              # sides of the window look into its opening
            turn = np.arctan2(v[:, 2], v[:, 0])
            if len(v) == 4 and np.ptp(turn) < 1e-6 and np.ptp(v[:, 1]) > .8 and (n[0] @ (np.sin(turn[0]), 0, -np.cos(turn[0]))) * turn[0] < 0 and abs(turn[0]) < 1:
                part.n[i], part.f[i] = -n, part.f[i][:, ::-1]
        turned(mesh, part, -90 * s, (x, 0, s * OUT_Z))
    sanctuary(mesh, lod, MOUTH, .5, OUT_E, .6, INNER, (OUT_Z - .004,) * 2, NAVE, RIDGE, HIGH, LOW, APSE_R, SPRING, ((-7.2, 1.2, 2.3), (9.05, 1.4, 2.3)), STONE, PLASTER,
              (.8, .8, .7), courses=0)
    t = np.linspace(0, np.pi, (24, 12)[lod] + 1)           # collar behind the joint between arch and half dome
    for a, b in zip(t, t[1:]):
        k = [(x, SPRING + (APSE_R + .012) * np.sin(q), (APSE_R + .012) * np.cos(q)) for x, q in ((MOUTH + .5 - .06, a), (MOUTH + .5 + .05, a), (MOUTH + .5 + .05, b), (MOUTH + .5 - .06, b))]
        mesh.quad(*k, PLASTER, e)
    for s in (-1, 1):                           # smooth sides of the three arches, over the edges of the walls
        z, p = s * (APSE_R - .004), [(MOUTH - .01, 0), (MOUTH + .52, 0), (MOUTH + .52, SPRING), (MOUTH - .01, SPRING)]
        mesh.quad(*[(x, y, z) for x, y in (p if s < 0 else p[::-1])], PLASTER, e)
        for k, x, r in SIDE_APSES:
            q, p = x + s * (r - .004), [(IN_Z - .03, 0), (OUT_Z + .01, 0), (OUT_Z + .01, SIDE_SPRING), (IN_Z - .03, SIDE_SPRING)]
            mesh.quad(*[(q, y, k * z) for z, y in (p if s * k > 0 else p[::-1])], PLASTER, e)


def broken_ends(mesh, face, a, b, high, thick):
    """Closes a low standing wall on both sides of an opening from a to b."""
    for u, side in ((a - .004, 1), (b + .004, -1)):
        q = ((u, 0, 0), (u, 0, -thick), (u, high, -thick), (u, high, 0))
        face.quad(mesh, q if side > 0 else q[::-1], STONE, MEASURED)


def narthex(mesh, lod):
    e = HYPOTHETICAL
    broken_ends(mesh, west(PORCH_W), -PORCH_DOOR / 2, PORCH_DOOR / 2, .5, PORCH_WALL)
    x1 = OUT_W
    solid(mesh, west(PORCH_W), -OUT_Z, OUT_Z, 0, PORCH_LOW, PORCH_WALL, STONE,
          [around(0, PORCH_DOOR, 0, 3.3, evidence=INFERRED), *(around(z, .8, 1.7, 2.9, rise=.4, evidence=e) for z in (-8, -4.5, 4.5, 8))], .5, e, lod=lod, cap=False)
    rise = lambda x: PORCH_LOW + (x - PORCH_W) * (PORCH_HIGH - PORCH_LOW) / (x1 - PORCH_W) - .02
    solid(mesh, south(OUT_Z), PORCH_W, x1, 0, rise, WALL, STONE, (), .5, e, lod=lod, cap=False)
    solid(mesh, north(-OUT_Z), PORCH_W, x1, 0, rise, WALL, STONE, (), .5, e, lod=lod, cap=False)
    z, x, y = OUT_Z + .25, PORCH_W - .3, PORCH_LOW - .1
    roof_face(mesh, [(x, y, -z), (x, y, z), (x1, PORCH_HIGH + .02, z), (x1, PORCH_HIGH + .02, -z)], lod)
    for face in (south(z), north(-z)):          # edge of the boards
        face.quad(mesh, ((x, y - .14, 0), (x1, PORCH_HIGH - .12, 0), (x1, PORCH_HIGH + .02, 0), (x, y, 0)), TIMBER, e)


# --- Mosaics. Still in place according to the plan, in pixels of its picture (594 wide, .051 m each). ---
LEFT = tuple([((690 - y) * .051, (x - 294.5) * .051) for x, y in part] for part in (
    [(97, 108), (143, 108), (145, 140), (135, 170), (138, 195), (150, 215), (150, 262), (145, 285), (135, 300), (135, 330), (145, 345), (130, 365), (133, 420),
     (118, 440), (135, 455), (120, 480), (120, 540), (150, 545), (150, 556), (135, 565), (125, 590), (112, 604), (95, 600), (95, 450), (100, 430), (97, 300)],
    [(450, 135), (487, 135), (487, 305), (460, 305), (440, 290), (425, 290), (408, 270), (408, 180), (412, 180), (430, 215), (445, 240), (455, 190), (445, 180)],
    [(395, 625), (395, 690), (490, 690), (490, 560), (463, 560), (455, 590), (420, 585), (400, 575), (395, 590), (415, 610), (408, 625)],
    [(405, 460), (420, 445), (482, 445), (482, 470), (470, 490), (435, 495), (440, 478), (420, 468)],
    [(330, 208), (384, 208), (384, 230), (360, 250), (358, 262), (330, 262)],
    [(103, 12), (200, 12), (200, 90), (103, 90)],
    [(340, 640), (370, 625), (370, 690), (362, 670), (320, 665), (320, 655)],
    [(214, 485), (228, 485), (228, 518), (214, 518)]))


def in_place(x, z):
    for part in LEFT:
        inside = False
        for (a, b), (c, d) in zip(part, part[1:] + part[:1]):
            if (b > z) != (d > z) and x < a + (z - b) * (c - a) / (d - b):
                inside = not inside
        if inside:
            return True
    return False


class Pavement:
    """Figures of small stones laid flat: measured where the floor is still there, otherwise the continuation of its panel."""

    def __init__(self, mesh, lod, x0=0, x1=0, z0=0, z1=0):
        self.mesh, self.lod, self.box = mesh, lod, (x0, x1, z0, z1)

    def of(self, x0, x1, z0, z1):
        return Pavement(self.mesh, self.lod, x0, x1, z0, z1)

    def sure(self, x, z):
        return MEASURED if in_place(x, z) else INFERRED

    def put(self, points, level, color):
        x, z = np.mean(points, 0)
        shape(self.mesh, points, .004 * level, color, self.sure(x, z))

    def bar(self, a, b, width, level, color):
        """Straight strip from a to b."""
        (x, z), (p, q) = a, b
        k = width / 2 / max(math.hypot(p - x, q - z), 1e-6)
        u, v = (z - q) * k, (p - x) * k
        self.put([(x + u, z + v), (p + u, q + v), (p - u, q - v), (x - u, z - v)], level, color)

    def field(self, x0, x1, z0, z1, level, color):
        """Plain area; neighbouring squares of the same evidence are joined."""
        step = (.5, 1.0)[self.lod]
        xs, zs = np.linspace(x0, x1, max(1, round((x1 - x0) / step)) + 1), np.linspace(z0, z1, max(1, round((z1 - z0) / step)) + 1)
        for a, b in zip(zs, zs[1:]):
            known = [self.sure((p + q) / 2, (a + b) / 2) for p, q in zip(xs, xs[1:])]
            i = 0
            while i < len(known):
                j = i
                while j < len(known) and known[j] == known[i]:
                    j += 1
                floor(self.mesh, xs[i], xs[j], a, b, .004 * level, color, known[i])
                i = j

    def sides(self, near, far):
        """The four sides of the panel at the given distances from its edge: length and a function (along, inwards) -> (x, z)."""
        x0, x1, z0, z1 = self.box
        for (ax, az), (bx, bz) in (((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))):
            long = math.hypot(bx - ax, bz - az)
            u, v = (bx - ax) / long, (bz - az) / long
            yield long - near - far, lambda s, t, ax=ax, az=az, u=u, v=v: (ax + u * (s + near) - v * t, az + v * (s + near) + u * t)

    def line(self, near, far, level, color):
        for long, at in self.sides(near, far):
            n = max(1, round(long / (.7, 2.0)[self.lod]))
            for i in range(n):
                a, b = long * i / n, long * (i + 1) / n
                self.put([at(a, near), at(b, near), at(b, far), at(a, far)], level, color)

    def teeth(self, near, far, level, color, step=.12, inward=True):
        """Saw-tooth."""
        if self.lod:
            return self.line(near, (near + far) / 2, level, color)
        for long, at in self.sides(near, far):
            n = max(1, round(long / step))
            foot, tip = (near, far) if inward else (far, near)
            for i in range(n):
                self.put([at(long * i / n, foot), at(long * (i + 1) / n, foot), at(long * (i + .5) / n, tip)], level, color)

    def bitmap(self, near, far, level, color, units, gap=2):
        """Meander: pictures of rows of # drawn one after another along the border."""
        if self.lod:
            return self.line(near + .3 * (far - near), near + .7 * (far - near), level, PINK)
        rows_ = len(units[0])
        for long, at in self.sides(near, far):
            wide = sum(len(k[0]) + gap for k in units)
            c = (far - near) / rows_
            n = max(1, round(long / wide / c))
            c1 = long / n / wide
            for i in range(n):
                s = i * wide
                for unit in units:
                    for u0, u1, v0, v1 in bars(unit):
                        self.put([at((s + u0) * c1, near + v0 * c), at((s + u1) * c1, near + v0 * c), at((s + u1) * c1, near + v1 * c), at((s + u0) * c1, near + v1 * c)], level, color)
                    s += len(unit[0]) + gap

    def braid(self, near, far, level, colors, period=.5):
        """Two twisted strands: each a dark band with a coloured one on it, passing over and under in turn."""
        dark, one, two = colors
        self.line(near, far, level, dark)
        if self.lod:
            return self.line(near + .3 * (far - near), near + .7 * (far - near), level + 1, one)
        middle, high = (near + far) / 2, (far - near) * .31
        for long, at in self.sides(near, far):
            n = 6 * max(1, round(long / period))
            for i in range(n):
                a, b = 2 * math.pi * i / 6, 2 * math.pi * (i + 1) / 6
                for k, color in ((1, one), (-1, two)):
                    over = k * math.cos((a + b) / 2) > 0
                    p, q = at(long * i / n, middle + k * high * math.sin(a)), at(long * (i + 1) / n, middle + k * high * math.sin(b))
                    self.bar(p, q, (far - near) * .30, level + (2 if over else 1), WHITE)
                    self.bar(p, q, (far - near) * .17, level + (2.6 if over else 1.6), color)

    def weave(self, near, far, level, across=4):
        """Six-stranded guilloche, seen as short slanting strips that change direction."""
        self.line(near, far, level, GREY)
        if self.lod:
            return self.line(near + .2 * (far - near), near + .8 * (far - near), level + 1, PINK)
        c = (far - near) / across
        for long, at in self.sides(near, far):
            n = max(1, round(long / c))
            w = long / n
            for i in range(n):
                for j in range(across):
                    a, b = (.08, .92) if (i + j) % 2 else (.92, .08)
                    self.bar(at((i + a) * w, near + (j + .08) * c), at((i + b) * w, near + (j + .92) * c), c * .5, level + 1, (WHITE, RED, WHITE, PINK)[(i + 2 * j) % 4])

    def ring(self, x, z, inner, outer, level, color, sides=16, turn=0.0, squeeze=1.0, lean=0.0):
        t = np.linspace(0, 2 * math.pi, sides // (1 + self.lod) + 1) + turn
        c, s = math.cos(lean), math.sin(lean)
        at = lambda k, r: (x + r * math.cos(k) * c - r * squeeze * math.sin(k) * s, z + r * math.cos(k) * s + r * squeeze * math.sin(k) * c)
        for a, b in zip(t, t[1:]):
            self.put([at(a, inner), at(a, outer), at(b, outer), at(b, inner)], level, color)

    def disc(self, x, z, r, level, color, sides=8, turn=0.0):
        self.put([(x + r * math.cos(turn + 2 * math.pi * k / sides), z + r * math.sin(turn + 2 * math.pi * k / sides)) for k in range(sides)], level, color)

    def band(self, x, z, r, level, colors, sides=16, turn=0.0, wide=.12):
        """Closed band with a dark outline."""
        self.ring(x, z, r - wide, r, level, colors[0], sides, turn)
        self.ring(x, z, r - wide * .75, r - wide * .25, level + .5, colors[1], sides, turn)


def bars(rows_):
    """Rectangles that cover the # of a small picture: long ones across first, then the rest downwards."""
    left = {(i, j) for j, row in enumerate(rows_) for i, k in enumerate(row) if k == '#'}
    out = []
    while left:
        best = max(((n, i, j, d) for i, j in left for d in (0, 1) for n in [next(k for k in range(1, 99) if (i + k * (1 - d), j + k * d) not in left)]))
        n, i, j, d = best
        out.append((i, i + (1 if d else n), j, j + (n if d else 1)))
        left -= {(i + k * (1 - d), j + k * d) for k in range(n)}
    return out


HOOKS = ('..#...#######', '..#...#......', '..#...#......', '..#...#......', '..#########..', '......#...#..', '......#...#..', '......#...#..', '#######...#..')
SQUARE = ('#########', '#.......#', '#.#####.#', '#.#...#.#', '#.#...#.#', '#.#...#.#', '#.#####.#', '#.......#', '#########')
DENTIL = ('###.', '#.#.', '#.##')


def net(p, x0, x1, z0, z1, nx, nz, level, color, spot, cross=True, wide=.035):
    """Lozenges with a small cross in each."""
    w, d = (x1 - x0) / nx, (z1 - z0) / nz
    for i in range(nx):
        for j in range(nz):
            c, e = x0 + w * (i + .5), z0 + d * (j + .5)
            for u, v in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                p.bar((c + u * w / 2, e), (c, e + v * d / 2), wide, level, color)
            if cross and not p.lod:
                for a, b in ((c, e), (c + w / 2, e + d / 2)):
                    if a < x1 - .1 and b < z1 - .1:
                        p.bar((a - w * .13, b), (a + w * .13, b), .04, level, spot)
                        p.bar((a, b - d * .13), (a, b + d * .13), .04, level + .3, spot)


def chancel(p):
    p = p.of(21.4, 25.0, -4.5, 4.5)
    p.line(.02, .06, 2, RED)
    p.bitmap(.12, .66, 2, RED, (HOOKS, SQUARE), gap=0)
    p.line(.72, .76, 2, RED)
    p.teeth(.80, .92, 2, PINK)
    nx, nz = ((4, 12), (2, 6))[p.lod]
    net(p, 22.36, 24.04, -3.5, 3.5, nx, nz, 2, RED, RED, cross=False, wide=.05)
    for i in range(nx):                         # a smaller lozenge in each
        for j in range(nz):
            for a, b in ((0, 0), (.5, .5)):
                x, z = 22.36 + 1.68 / nx * (i + .5 + a), -3.5 + 7 / nz * (j + .5 + b)
                if x < 24.0 and z < 3.45:
                    p.disc(x, z, .11, 2, RED, 4)


def nave(p):
    """Three borders; of the picture inside them too little is left."""
    p = p.of(.1, 21.3, -3.0, 3.0)
    p.line(.02, .05, 2, GREY)
    p.bitmap(.08, .23, 2, PINK, (DENTIL,), gap=0)
    p.line(.26, .29, 2, GREY)
    p.braid(.32, .62, 2, (GREY, RED, OCHRE), .62)
    p.line(.65, .68, 2, GREY)
    p.teeth(.70, .84, 2, RED, .16)
    n = (17, 0)[p.lod]
    for a, b in zip((.1, *(np.array(XS) + .36)), (*(np.array(XS) - .36), 21.4)):         # circles between the columns of the north row
        k = max(1, round((b - a) / .55))
        z, r = -3.8, .28
        if b - a < 1 or not n:
            continue
        p.field(a, b, -4.15, -3.45, 2, PINK)
        for i in range(k):
            x = a + (b - a) * (i + .5) / k
            for q in range(4):                  # four petals of white with a red heart
                t = math.pi / 4 + q * math.pi / 2
                u, v = x + r * .62 * math.cos(t), z + r * .62 * math.sin(t)
                for big, color, level in ((1, WHITE, 3), (.55, RED, 4)):
                    c, s, long, wide = math.cos(t), math.sin(t), .17 * big, .065 * big
                    p.put([(u + long * c, v + long * s), (u - wide * s, v + wide * c), (u - long * c, v - long * s), (u + wide * s, v - wide * c)], level, color)
            p.bar((x + .17, z), (x + .27, z), .03, 3, WHITE)
            p.bar((x + .22, z - .05), (x + .22, z + .05), .03, 3.4, WHITE)


def north_aisle(p):
    z0, z1 = -9.9, -5.05
    # First panel: four squares joined by loops, a circle with a rosette and a cross of leaves in each.
    a = p.of(25.3, 29.55, z0, -5.35)
    a.line(0, .04, 2, RED)
    a.braid(.08, .38, 2, (GREY, PINK, WHITE), .5)
    a.line(.42, .46, 2, RED)
    for x in (26.65, 28.2):
        for z in (-8.4, -6.85):
            a.band(x, z, .92, 2, (GREY, OCHRE), 4, math.pi / 4, .14)
            a.band(x, z, .36, 2, (GREY, PINK), 14, 0, .10)
            a.disc(x, z, .16, 2, RED, 8)
            a.disc(x, z, .07, 3, OCHRE, 6)
            for q in range(4):
                t = q * math.pi / 2
                c, s = math.cos(t), math.sin(t)
                a.put([(x + .37 * c, z + .37 * s), (x + .5 * c - .13 * s, z + .5 * s + .13 * c), (x + .6 * c, z + .6 * s), (x + .5 * c + .13 * s, z + .5 * s - .13 * c)], 2, OCHRE)
    a.band(27.425, -7.625, .30, 4, (GREY, RED), 14)
    # Second panel: a large circle with eight smaller ones and eight squares round an eight-pointed star.
    a = p.of(20.95, 25.15, z0, -5.35)
    a.line(0, .04, 2, RED)
    a.teeth(.06, .18, 2, PINK)
    x, z = 23.05, -7.62
    a.band(x, z, 2.0, 2, (GREY, PINK), 32, 0, .16)
    for q in range(8):
        t = q * math.pi / 4
        c, s = math.cos(t), math.sin(t)
        a.band(x + 1.35 * c, z + 1.35 * s, .50, (2, 3)[q % 2], (RED, WHITE), 14)
        a.band(x + 1.02 * math.cos(t + math.pi / 8), z + 1.02 * math.sin(t + math.pi / 8), .46, 4, (GREY, PINK), 4, t + math.pi / 8)
        a.disc(x + 1.35 * c, z + 1.35 * s, .10, 5, RED, 4, t)
    for q in (0, 1):
        a.band(x, z, .62, 5.2 + q, (RED, OCHRE), 4, q * math.pi / 4, .10)
    a.disc(x, z, .14, 5, RED, 8)
    # Between the second and third: three looped circles and two squares.
    a = p.of(19.95, 20.8, z0, z1)
    a.field(*a.box, 2, RED)
    a.line(.03, .07, 3, WHITE)
    for k in range(5):
        z = -7.475 + (k - 2) * .92
        if k % 2:
            a.band(20.375, z, .36, 4.4, (GREY, WHITE), 4, 0, .12)
        else:
            a.band(20.375, z, .33, 3, (GREY, PINK), 14, 0, .12)
            a.disc(20.375, z, .10, 3, WHITE, 6)
    # Third panel: rows of zigzags inside a border of lotus flowers.
    a = p.of(14.8, 19.8, z0, z1)
    a.line(0, .04, 2, GREY)
    if not p.lod:
        for long, at in a.sides(.08, .42):
            n = round(long / .42)
            for i in range(n):
                s, w = long * (i + .5) / n, long / n
                a.put([at(s - .15, .38), at(s, .26), at(s, .12)], 2, PINK)
                a.put([at(s + .15, .38), at(s, .26), at(s, .12)], 2, PINK)
                a.put([at(s - .05, .10), at(s + .05, .10), at(s, .24)], 3, GREY)
    a.line(.44, .48, 2, GREY)
    m, n = ((8, 13), (4, 6))[p.lod]
    w, h = 3.86 / m, 3.98 / n
    for i in range(m):
        z = z0 + .5 + w * (i + .5)
        for j in range(n):
            x, color = 15.32 + h * j, (RED, OCHRE, GREY, PINK)[(j + i) % 4]
            for side in (-1, 1):
                a.put([(x, z + side * w * .36), (x + h * .55, z + side * w * .36), (x + h, z), (x + h * .45, z)], 2, color)
    # Between the third and fourth: octagons.
    a = p.of(13.75, 14.65, z0, z1)
    a.field(*a.box, 2, RED)
    a.line(.03, .07, 3, WHITE)
    for k in range(6):
        z = z0 + .45 + .79 * k
        a.band(14.2, z, .38, 3, (GREY, WHITE), 8, math.pi / 8, .13)
        a.disc(14.2, z, .15, 3, WHITE, 4, math.pi / 4)
        a.disc(14.2, z, .08, 4, GREY, 4, math.pi / 4)
    # Fourth panel: three Solomon knots are left inside a meander.
    a = p.of(7.5, 13.6, z0, z1)
    a.line(0, .04, 2, RED)
    a.bitmap(.10, .64, 2, RED, (HOOKS, SQUARE), gap=0)
    a.line(.70, .74, 2, RED)
    for x in (9.0, 10.55, 12.1):
        for q in (0, 1):
            for r, color, level in ((.50, RED, 2 + q), (.44, WHITE, 2.4 + q), (.36, RED, 2.7 + q)):
                a.ring(x, -8.6, r - .06, r, level, color, 16, 0, .42, math.pi / 4 + q * math.pi / 2)
    # Fifth panel, before the side entrance: pairs of calyxes round scales with roses.
    a = p.of(4.15, 7.3, z0, z1)
    a.field(*a.box, 2, RED)
    if not p.lod:
        for long, at in a.sides(.06, .40):
            n = 2 * round(long / .60)
            for i in range(n):
                s, w, up = long * (i + .5) / n, long / n, i % 2
                foot, tip = ((.40, .08) if up else (.06, .38))
                a.put([at(s - w * .42, tip), at(s - w * .16, foot), at(s + w * .16, foot), at(s, (foot + tip) / 2)], 3, WHITE)
                a.put([at(s + w * .42, tip), at(s, (foot + tip) / 2), at(s + w * .16, foot)], 3, PINK)
    a.line(.44, .48, 3, WHITE)
    m, n = ((5, 3), (3, 2))[p.lod]
    for i in range(m):
        for j in range(n):
            x, z = 4.7 + 2.05 * (j + .5) / n, -9.35 + 3.75 * (i + .5) / m
            a.ring(x, z, .27, .33, 3, WHITE, 12)
            a.disc(x, z, .15, 3, PINK, 8)
            a.disc(x, z, .06, 4, WHITE, 6)


def south_aisle(p):
    a = p.of(19.5, 29.0, 4.5, 9.9)
    a.line(.0, .06, 2, RED)
    net(a, 19.65, 28.85, 4.65, 9.75, *((23, 13), (10, 6))[p.lod], 2, PINK, RED)
    a = p.of(.1, 19.4, 5.1, 9.95)
    a.teeth(.02, .11, 2, RED, .16, False)
    a.weave(.13, .47, 2)
    a.teeth(.49, .58, 2, PINK, .16)
    for x in (1.66, 1.78):                      # double line before the row of lozenges at the west end
        a.field(x, x + .05, 5.7, 9.35, 2, RED)
    k = (5, 0)[p.lod]
    for i in range(k):
        x, z, c = 1.17, 5.7 + 3.65 * (i + .5) / 5, .082
        for u in range(-4, 5):
            for v in range(-4, 5):
                if abs(u) + abs(v) <= 5 and (u + v) % 2 == 0:
                    d = abs(u) + abs(v)
                    a.disc(x + u * c, z + v * c, c * .8, 2, (RED, PINK, GREY)[(d // 2 + i) % 3], 4, math.pi / 4)
    # Scales in outline, a flower in each, and the text with the date in the middle of the west part.
    nx, nz = ((56, 13), (22, 6))[p.lod]
    w, d = 16.85 / nx, 3.65 / nz
    for i in range(nx):
        for j in range(nz + i % 2):
            x, z = 1.92 + w * i, 5.70 + d * (j + (0 if i % 2 else .5))
            if 3.15 < x < 4.2 and 7.1 < z < 8.9 or not 5.72 < z < 9.33:
                continue
            if not p.lod:
                k = [(x + w * .98 * math.sin(t), z - d / 2 * math.cos(t)) for t in np.linspace(.15, math.pi - .15, 4)]
                for s, t in zip(k, k[1:]):
                    a.bar(s, t, .012, 2, SHADE)
                a.put([(x + .02, z), (x + .08, z + .04), (x + .08, z - .04)], 2, GREY)
            a.put([(x + .08, z - .025), (x + .08, z + .025), (x + .135, z + .07), (x + .135, z - .07)], 2, RED)
    text(p.of(3.32, 4.12, 7.22, 8.78))


def text(a):
    """Panel with the date. Its size and place are read off the plan; the rows of letters are only hinted at."""
    x0, x1, z0, z1 = a.box
    a.field(*a.box, 2, WHITE)
    a.line(0, .025, 3, GREY)
    a.line(.05, .075, 3, RED)
    a.field(x0 + .08, x1 - .08, z0 + .08, z1 - .08, 3, PINK)
    if a.lod:
        return
    rng, h = np.random.default_rng(686), (x1 - x0 - .2) / 7
    for row in range(7):                        # read by somebody who looks towards the apse
        x, z = x1 - .1 - h * (row + .5), z0 + .12
        while z < z1 - .16:
            kind = rng.integers(4)
            a.bar((x - h * .3, z), (x + h * .3, z), .014, 4, WHITE)
            if kind % 2:
                a.bar((x - h * .3, z + .04), (x + h * .3, z + .04), .014, 4, WHITE)
            if kind > 0:
                y = x + h * (.3, .3, 0, -.3)[kind]
                a.bar((y, z), (y, z + .045), .014, 4.3, WHITE)
            z += .075


def rooms(p):
    """Room north of the apse: squares of several sizes round a basket of pomegranates. South: a simple pattern."""
    a = p.of(30.55, 34.0, -9.75, -4.95)
    a.line(0, .04, 2, RED)
    a.bitmap(.08, .44, 2, RED, (HOOKS, SQUARE), gap=0)
    a.line(.48, .52, 2, GREY)
    x, z = 32.275, -7.35
    for q in range(4):                          # large squares on their points
        u, v = ((-.62, -1.05), (.62, -1.05), (.62, 1.05), (-.62, 1.05))[q]
        a.band(x + u, z + v, .60, 2, (GREY, (PINK, OCHRE)[q % 2]), 4, 0, .12)
        for k in range(0 if p.lod else 4):
            for s in (-1, 1):
                b = z + v - .24 + .12 * k + .04
                a.bar((x + u + s * .16, b), (x + u, b + .07), .035, 2, (RED, GREY)[k % 2])
    for u, v in ((0, -1.05), (0, 1.05), (-.95, 0), (.95, 0), (-.95, -1.75), (.95, -1.75), (-.95, 1.75), (.95, 1.75)):
        a.disc(x + u, z + v, .24, 2, RED, 4, math.pi / 4)
        a.disc(x + u, z + v, .13, 3, WHITE, 4, math.pi / 4)
    a.field(x - .42, x + .42, z - .42, z + .42, 5, WHITE)
    a = p.of(x - .42, x + .42, z - .42, z + .42)
    a.line(0, .05, 6, GREY)
    a.put([(x - .28, z - .14), (x - .28, z + .14), (x, z + .24), (x, z - .24)], 6, OCHRE)
    a.bar((x - .14, z - .19), (x - .14, z + .19), .03, 7, RED)
    for u, v in ((.05, -.16), (.05, 0), (.05, .16), (.17, -.08), (.17, .08), (.27, 0)):
        a.disc(x + u, z + v, .065, 7, RED, 7)
    a = p.of(30.55, 34.0, 4.7, 9.75)
    a.line(.05, .09, 2, RED)
    net(a, 30.75, 33.8, 4.9, 9.55, *((7, 11), (3, 5))[p.lod], 2, PINK, RED, cross=False)


def slabs(mesh, lod):
    """Rows of flat blocks behind the column bases, dividing nave and aisles. Measured where the plan draws them."""
    for z0, z1, end, known in ((-4.95, -4.25, 21.3, ((2.5, 12.05),)), (4.5, 5.05, 27.3, ((0, 3.3), (5.6, 6.9), (21.2, 27.3)))):
        n = round(end / (.68, 1.36)[lod])
        for a, b in zip(np.linspace(0, end, n + 1), np.linspace(0, end, n + 1)[1:]):
            sure = any(p - .1 < (a + b) / 2 < q + .1 for p, q in known)
            box(mesh, a + .012, b - .012, 0, .034, z0, z1, STONE, MEASURED if sure else INFERRED)


def floors(mesh, lod):
    floor(mesh, PORCH_W, .02, -IN_Z - .2, IN_Z + .2, 0, PAVING, HYPOTHETICAL)
    for s, x, r in SIDE_APSES:
        floor(mesh, x - r, x + r, *sorted((s * IN_Z, s * (OUT_Z + .01))), .036, WHITE, INFERRED)
        n = (16, 8)[lod]
        t = np.linspace(0, np.pi, n + 1)
        for a, b in zip(t, t[1:]):
            p, q = ((x + r * np.cos(k), .036, s * (OUT_Z + r * np.sin(k))) for k in (a, b))
            mesh.triangle(*(((x, .036, s * OUT_Z), q, p) if s > 0 else ((x, .036, s * OUT_Z), p, q)), WHITE, INFERRED)
    p = Pavement(mesh, lod)
    p.field(0, OUT_E - .5, -IN_Z - .2, IN_Z + .2, 1, WHITE)          # the whole church had mosaic floors (Nassar and Sabbagh, p. 531)
    slabs(mesh, lod)
    for part in (nave, chancel, north_aisle, south_aisle, rooms):
        part(p)


def honest(mesh):
    """Less than a metre of the walls stands and no height was published, so every wall face above that is a guess, its plaster included.
    What stands is bare stone: where the rebuilt wall is plastered, a guessed coat lies over it."""
    for i in range(len(mesh.v)):
        v, n, c, f = mesh.v[i], mesh.n[i], mesh.c[i], mesh.f[i]
        wall = tuple(c[0, :3]) in (STONE, PLASTER)
        if v[:, 1].max() > .85:
            c[(c[:, 3] == MEASURED) | (wall & (c[:, 3] == INFERRED)), 3] = HYPOTHETICAL
        elif wall and tuple(c[0, :3]) == PLASTER and c[0, 3] == MEASURED:
            mesh.add(v + n * .005, n, f - f.min(), PLASTER, HYPOTHETICAL)
            c[:, :3] = STONE


def build(lod):
    mesh = Mesh()
    body(mesh, lod)
    narthex(mesh, lod)
    honest(mesh)
    floors(mesh, lod)
    skirt(mesh, PORCH_W, OUT_E, -OUT_Z, OUT_Z, STONE)
    ground(mesh, (PORCH_W, OUT_E, -OUT_Z, OUT_Z), (-22, 50, -30, 30), -.05, GROUND)
    place(mesh, (14, 0, 0), 90)
    return finish(mesh, lod, ROUGHNESS, limit=(3.2, 4), light=205)


def check(v, n, c, f):
    assert abs(v[c[:, 3] >= HYPOTHETICAL][:, 1].max() - RIDGE) < .2
    real = v[(c[:, 3] == MEASURED) & (v[:, 1] > .2)]
    for s, x, r in SIDE_APSES:                          # corners of the side apses, after the turn
        assert np.any((abs(real[:, 0] - s * IN_Z) < .03) & (abs(real[:, 2] - (14 - x + r)) < .03))


if __name__ == '__main__':
    save(OUT, build, check, 'Great church of Mar Elias', Path(__file__).name)
