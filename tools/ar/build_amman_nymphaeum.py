"""Build assets/ar/amman-nymphaeum/model.glb: the Roman Nymphaeum of Philadelphia (Amman), about AD 200.

Plan: H. C. Butler 1907, ill. 38, checked against three photographs. Heights: the photographs and Butler's drawing.
Numbers and sources: docs/ar/research/amman-nymphaeum.md
Usage: python tools/ar/build_amman_nymphaeum.py
"""
import math
from pathlib import Path

import numpy as np

from build_great_temple import CONTEXT
from church import HYPOTHETICAL, INFERRED, MEASURED, Mesh, finish, save
from solids import Flat, niche, patch, prism, ring, round_column, slab, storey, sweep

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'amman-nymphaeum'

# While building, y = 0 is the upper platform and z = 0 the face of the middle wall.
SQUARE, FRONT = -3.5, 8.3                   # level of the square today; face of the lowest wall. The finished origin lies there.
TURN = math.radians(29.6)                   # the side walls stand at this angle
CORNER, END, DEEP = 13.9, 32.0, 2.08        # corner of middle and side wall; end walls; thickness of the wall
PIER, OUTER = 1.15, .78                     # wall piers beside the apses: width, projection
R_MID, R_SIDE = 4.2, 2.675                  # half width of the apses
MID_BACK, SIDE_BACK = .15, -2.45            # where their round part starts, in front of (+) or behind (-) the wall face
SPRING_MID, SPRING_SIDE, TOP = 12.2, 7.6, 12.2
LOWER, UPPER, WIDE = (2.2, 4.85), (7.2, 9.6), 1.25         # sill and top of the niches, width
SIDE_PIERS = (6.8, 13.3)                    # start of the piers along the side wall, counted from the corner
SIDE_NICHES = (2.08, 5.18, 16.05, 19.2)
MID_NICHES = (10.96, 7.2)
AXIS, STEP = (13.5, 6.40), .36              # corner column; height of the block below the bases
ROW = (4.7, 11.25, 16.05)                   # columns along the slanting row, counted from the corner column
BELT = 6.35, 7.15                            # course between the two rows of niches
R, COLUMN = .61, 11.75                      # the tall shaft is whole: it widens again at its top, 10.3 m up
STUMPS = {(-1, 0): 10.3, (-1, 1): 3.96, (1, 0): 1.9, (1, 1): .75}      # side (left -1), number from the slanting row's first column
LEDGE, FLOOR, FACE = -2.5, -5.66, 7.2
ARCHES = ((-6.7, 1.0), (-1.95, 1.0), (2.75, 1.1))           # passages under the platform: middle, half width
ARCH_TOP = -3.6
PROFILE = [(-.5, 0), (.5, 0), (.5, .24), (.54, .24), (.54, .5), (.58, .5), (.58, .72), (.7, .84), (.56, .9), (.56, 1.5), (.72, 1.6),
           (.74, 1.78), (1.12, 1.96), (1.2, 2.4), (-.5, 2.4), (-.5, 0)]

STONE, CARVED, PAVING = (224, 206, 178), (236, 220, 196), (212, 196, 172)
GROUND = (196, 178, 150)
SHAFT = (228, 214, 192)                     # the columns are paler than the walls in photo 42
MARBLE, FRAME, GAP, SHADE = (226, 224, 218), (232, 228, 214), (150, 134, 112), (168, 150, 124)     # facing, niche frames, joints of the floor, ground of the frieze
SKIN = .03                                  # thickness of the marble slabs
ROUGHNESS = {STONE: .88, SHAFT: .85, CARVED: .8, PAVING: .92, GROUND: .97, MARBLE: .4, FRAME: .5, GAP: .95, SHADE: .9}


class Wall:
    """Upright plane. s runs to the right as seen from the front, d goes into the wall."""

    def __init__(self, x, z, along):
        self.o, self.a = np.array([x, 0, z], float), np.array([along[0], 0, along[1]], float)
        self.out = np.array([-along[1], 0, along[0]], float)

    def point(self, s, y, d):
        return self.o + self.a * s + np.array([0, y, 0]) - self.out * d

    def frame(self, s):
        return self.a, self.out

    def back(self, d):
        p = self.point(0, 0, d)
        return Wall(p[0], p[2], (self.a[0], self.a[2]))


MIDDLE = Wall(0, 0, (1, 0))
SLANT = Wall(-CORNER, 0, (math.cos(TURN), -math.sin(TURN)))     # s is negative: 0 at the corner
RETURN = Wall(-END, 0, (0, -1))
Z_END = (END - CORNER) * math.tan(TURN)
S_END = -(END - CORNER) / math.cos(TURN)


def slices(part, steps, wall):
    """Cut a part by upright planes at the steps of the broken outline: ((s, height), ...) from left to right along the wall."""
    a = wall.a
    cuts = [-1e9] + [k[0] for k in steps[1:]] + [1e9]
    for (_, high), s0, s1 in zip(steps, cuts, cuts[1:]):
        piece = Part()
        for v, n, c, f in zip(part.v, part.n, part.c, part.f):
            t = f - part.start[id(v)]
            out = []
            for tri in t:
                poly = [(v[i], n[i]) for i in tri]
                for limit, sign in ((s0, 1), (s1, -1)):
                    new = []
                    for (p, m), (q, o) in zip(poly, poly[1:] + poly[:1]):
                        d, e = (sign * ((k - wall.o) @ a - limit) for k in (p, q))
                        if d >= 0:
                            new.append((p, m))
                        if (d >= 0) != (e >= 0):
                            k = d / (d - e)
                            new.append((p + (q - p) * k, m + (o - m) * k))
                    poly = new
                for i in range(1, len(poly) - 1):
                    w = [poly[0], poly[i], poly[i + 1]]
                    if np.linalg.norm(np.cross(w[1][0] - w[0][0], w[2][0] - w[0][0])) > 1e-7:
                        out += w
            if out:
                piece.add(np.array([k[0] for k in out]), np.array([k[1] for k in out]), np.arange(len(out)).reshape(-1, 3), c[0, :3], c[0, 3])
        yield piece, high


def add(mesh, part, stands=None, rest=INFERRED, flip=False, wall=None):
    """Copy a part. Below stands it keeps its evidence, above it gets rest. flip: mirror image for the right half.
    stands may also be the steps of a broken outline along a wall."""
    if isinstance(stands, tuple):
        for piece, high in slices(part, stands, wall):
            if piece.v:
                add(mesh, piece, high, rest, flip)
        return
    for v, n, c, f in zip(part.v, part.n, part.c, part.f):
        base = part.start[id(v)]
        v, n, c, f = v.copy(), n.copy(), c.copy(), f - base
        if flip:
            v[:, 0] *= -1
            n[:, 0] *= -1
            f = f[:, ::-1]
        if stands is None:
            mesh.add(v, n, f, c[:, :3], c[0, 3])
            continue
        low, high = [], []
        for t in f:
            y = v[t, 1] - stands
            if (y <= 1e-6).all():
                low.append([v[t], n[t]])
            elif (y >= -1e-6).all():
                high.append([v[t], n[t]])
            else:
                for keep, out in ((y <= 0, low), (y > 0, high)):
                    p, q = [], []
                    for i in range(3):
                        j = (i + 1) % 3
                        if keep[i]:
                            p.append(v[t[i]])
                            q.append(n[t[i]])
                        if keep[i] != keep[j]:
                            k = y[i] / (y[i] - y[j])
                            p.append(v[t[i]] + (v[t[j]] - v[t[i]]) * k)
                            q.append(n[t[i]] + (n[t[j]] - n[t[i]]) * k)
                    for i in range(1, len(p) - 1):
                        out.append([[p[0], p[i], p[i + 1]], [q[0], q[i], q[i + 1]]])
        for tri, e in ((low, c[0, 3]), (high, rest)):
            if tri:
                p, q = (np.array([t[k] for t in tri]).reshape(-1, 3) for k in (0, 1))
                mesh.add(p, q, np.arange(len(p)).reshape(-1, 3), c[0, :3], e)


class Part(Mesh):
    """Mesh that remembers where each piece starts, so that add() can take it apart again."""

    def __init__(self):
        super().__init__()
        self.start = {}

    def add(self, verts, normals, faces, color, evidence):
        base = self.count
        super().add(verts, normals, faces, color, evidence)
        self.start[id(self.v[-1])] = base


def bay(wall, s0, s1, niches, lod, evidence=MEASURED):
    """Piece of wall with two rows of niches, its top and its back."""
    part, n = Part(), (12, 8)[lod]
    row = lambda span: [{'c': c, 'w': WIDE, 'sill': span[0], 'top': span[1]} for c in niches]
    storey(part, wall, s0, s1, 0, BELT[0], row(LOWER), STONE, evidence, n, step=9)
    storey(part, wall, s0, s1, BELT[1], TOP, row(UPPER), STONE, evidence, n, step=9)
    a, out = wall.frame(0)                          # projecting course that carried the mouldings of the upper niches
    prism(part, [(s0, BELT[0]), (s1, BELT[0]), (s1, BELT[1]), (s0, BELT[1])], wall.point(0, 0, 0), a, out, -.05, .2, CARVED, evidence)
    return part


def facing(wall, s0, s1, niches, lod):
    """Marble slabs on the wall. Slabs were found in place and clamp holes are everywhere; their size and colour here are assumed."""
    part, n, w = Part(), (16, 8)[lod], WIDE - 2 * SKIN
    skin = wall.back(-SKIN)
    row = lambda span: [{'c': c, 'w': w, 'sill': span[0] + SKIN, 'top': span[1] - SKIN} for c in niches]
    storey(part, skin, s0, s1, 0, BELT[0], row(LOWER), MARBLE, INFERRED, n, step=9)
    storey(part, skin, s0, s1, BELT[1], TOP, row(UPPER), MARBLE, INFERRED, n, step=9)
    a, out = wall.frame(0)
    prism(part, [(s0, BELT[0] - SKIN), (s1, BELT[0] - SKIN), (s1, BELT[1] + SKIN), (s0, BELT[1] + SKIN)], wall.point(0, 0, 0), a, out, 0, .2 + SKIN, MARBLE, INFERRED)
    return part


def frames(wall, niches, lod):
    """Small columns, a beam and a gable round each niche. Butler concluded them from the holes in the wall; their form is a guess."""
    part = Part()
    a, out = wall.frame(0)
    for i, c in enumerate(niches):
        for j, (sill, top) in enumerate((LOWER, UPPER)):
            o, half = wall.point(c, 0, -SKIN), WIDE / 2 + .38
            block = lambda u0, u1, y0, y1, d: prism(part, [(u0, y0), (u1, y0), (u1, y1), (u0, y1)], o, a, out, -.02, d, FRAME, HYPOTHETICAL)
            if j == 0:
                block(-half, half, sill - .22, sill - .04, .36)
                for u in (-half + .2, half - .2):
                    block(u - .1, u + .1, sill - .55, sill - .22, .26)
            for u in (-half + .2, half - .2):
                q = wall.point(c + u, 0, -SKIN - .2)
                low = sill - .04 if j == 0 else BELT[1]
                part.lathe(q[0], q[2], [(low, .13), (low + .09, .13), (low + .12, .095), (top - .12, .082), (top - .08, .10), (top + .03, .135), (top + .08, .14)], FRAME, HYPOTHETICAL, (10, 6)[lod])
            block(-half, half, top + .08, top + .22, .33)
            block(-half - .05, half + .05, top + .22, top + .30, .40)
            y = top + .30
            if (i + j) % 2:
                m = (16, 6)[lod]
                arc = [(half * math.cos(math.pi * k / m), y + .42 * math.sin(math.pi * k / m)) for k in range(m + 1)]
                prism(part, arc, o, a, out, -.02, .30, FRAME, HYPOTHETICAL)
            else:
                prism(part, [(-half, y), (half, y), (0, y + .42)], o, a, out, -.02, .24, FRAME, HYPOTHETICAL)
                for s in (-1, 1):
                    prism(part, [(s * half, y), (0, y + .42), (0, y + .53), (s * (half + .05), y + .10)], o, a, out, -.02, .38, FRAME, HYPOTHETICAL)
    return part


def pier_facing(wall, s):
    part = Part()
    a, out = wall.frame(0)
    prism(part, [(s - SKIN, 0), (s + PIER + SKIN, 0), (s + PIER + SKIN, TOP), (s - SKIN, TOP)], wall.point(0, 0, 0), a, out, .01, OUTER + SKIN, MARBLE, INFERRED)
    return part


def pier(wall, s, evidence=MEASURED):
    part = Part()
    a, out = wall.frame(0)
    prism(part, [(s, 0), (s + PIER, 0), (s + PIER, TOP), (s, TOP)], wall.point(0, 0, 0), a, out, -.1, OUTER, STONE, evidence)
    return part


def recess(wall, c, r, spring, front, start, lod, floor=0.0):
    """Apse: a straight part with a vault, then a half round with a half dome. front, start: distances in front of the wall."""
    part, n = Part(), (28, 14)[lod]
    a, out = wall.frame(0)
    line = [(-r, floor), (-r, spring)] + [(-r * math.cos(t), spring + r * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)[1:-1]] + [(r, spring), (r, floor)]
    at = lambda p, d: wall.point(c + p[0], p[1], -d)
    for p, q in zip(line, line[1:]):
        part.quad(at(p, start), at(q, start), at(q, front), at(p, front), STONE, MEASURED)
    niche(part, wall.back(-start), c, 2 * r, floor, spring + r, None, STONE, MEASURED, n)
    return part


def shell(wall, c, r, start, y0, y1, lod, inner=0.0, reach=0.0, cut=0.0):
    """Round back of an apse, seen from behind, with a flat top."""
    part, n = Part(), (24, 12)[lod]
    a, out = wall.frame(0)
    way = [-a * math.cos(t) - out * math.sin(t) for t in np.linspace(math.pi - cut, cut, n + 1)]
    o = wall.point(c, 0, -start)
    up = np.array([0, 1.0, 0])
    patch(part, [[o + w * r + up * y for y in np.linspace(y0, y1, 3)] for w in way], [[w] * 3 for w in way], STONE, MEASURED)
    for p, q in zip(way, way[1:]):                  # top: a ring, open where a half dome goes on above it
        if inner:
            part.quad(o + p * inner + up * y1, o + p * r + up * y1, o + q * r + up * y1, o + q * inner + up * y1, STONE, INFERRED)
        else:
            part.triangle(o + up * y1, o + p * r + up * y1, o + q * r + up * y1, STONE, INFERRED)
    for p, d in ((way[0], 1), (way[-1], -1)):       # straight bit between the round back and the back of the wall
        near, far = o + p * r + out * reach, o + p * r
        ends = (near, far) if d > 0 else (far, near)
        if reach:
            part.quad(ends[0] + up * y0, ends[1] + up * y0, ends[1] + up * y1, ends[0] + up * y1, STONE, MEASURED)
    if reach:                                       # and its top
        k = o + up * y1
        part.quad(k + way[-1] * r, k + way[-1] * r + out * (reach + .02), k + way[0] * r + out * (reach + .02), k + way[0] * r, STONE, INFERRED)
    return part


# Broken top of the left half today, read from photo 42 with the solved camera: (from this place along the wall, height).
OUTLINE = {'far': ((-30, 10.35), (-17.95, 11.0), (-17.6, 11.5), (-16.7, 10.95), (-14.9, 11.1)),
           'arch': ((-30, 9.4), (-12.5, 9.8), (-11.95, 10.5), (-11.2, 11.0), (-9.0, 10.85), (-8.1, 10.5), (-7.6, 10.1), (-7.25, 9.3)),
           'near': ((-30, 5.1), (-5.6, 5.35), (-2.7, 5.25), (-1.2, 5.0)),
           'middle': ((-30, 5.05), (-12.2, 5.35), (-10.2, 4.8)),
           'inner': ((-30, 4.6), (-8.4, 4.1), (-7.83, 2.2), (-6.57, 4.0))}
# Core of the main apse behind its lost face, photo 42: (inner radius, foot, top, first and last angle in degrees from the right).
APSE_CORE = ((4.6, 2.4, 4.1, 20, 168), (5.05, 4.1, 4.58, 38, 162), (5.5, 4.58, 5.15, 45, 157))
CORE = ((-7.6, -6.95, 9.5), (-6.95, -5.8, 10.8), (-5.8, -5.35, 9.9))      # inside of the wall that still stands behind its lost face


def walls(mesh, lod):
    m = MID_NICHES
    outer, inner = -CORNER + PIER, -R_MID - PIER
    split = -(m[0] + m[1]) / 2
    for flip in (False, True):
        put = lambda part, left, right, rest=INFERRED, wall=None: add(mesh, part, right if flip else left, rest, flip, wall)
        put(bay(MIDDLE, outer, split, [-m[0]], lod), OUTLINE['middle'], 2.9, wall=MIDDLE)
        put(bay(MIDDLE, split, inner, [-m[1]], lod), OUTLINE['inner'], 2.95, wall=MIDDLE)     # today the wall is plain where a niche is drawn
        put(pier(MIDDLE, -CORNER), 4.1, 2.6)
        put(pier(MIDDLE, inner), 3.85, 3.05)
        near, far = SIDE_PIERS
        c = -(near + PIER + far) / 2
        for wall, s0, s1, spots in ((MIDDLE, outer, inner, [-m[0], -m[1]]), (SLANT, -near, 0, [-s for s in SIDE_NICHES[:2]]), (SLANT, S_END, -far - PIER, [-s for s in SIDE_NICHES[2:]])):
            add(mesh, facing(wall, s0, s1, spots, lod), flip=flip)
            add(mesh, frames(wall, spots, lod), flip=flip)
        for wall, s in ((MIDDLE, -CORNER), (MIDDLE, inner), (SLANT, -near - PIER), (SLANT, -far - PIER)):
            add(mesh, pier_facing(wall, s), flip=flip)
        put(bay(SLANT, -near, 0, [-s for s in SIDE_NICHES[:2]], lod), OUTLINE['near'], 1.9, wall=SLANT)
        put(pier(SLANT, -near - PIER), 7.3, 1.9)
        put(pier(SLANT, -far - PIER), 9.4, 0)
        put(bay(SLANT, -18.0, -far - PIER, [-SIDE_NICHES[2]], lod), OUTLINE['far'], 0, wall=SLANT)
        put(bay(SLANT, S_END, -18.0, [-SIDE_NICHES[3]], lod), 7.6, 0)
        put(recess(SLANT, c, R_SIDE, SPRING_SIDE, OUTER, SIDE_BACK, lod), 8.4, -9)
        face = Part()                                                   # wall round the arch of the side apse
        arc = [(R_SIDE * math.cos(t), SPRING_SIDE + R_SIDE * math.sin(t)) for t in np.linspace(0, math.pi, (24, 12)[lod] + 1)]
        a, out = SLANT.frame(0)
        prism(face, [(R_SIDE, TOP), *arc, (-R_SIDE, TOP)], SLANT.point(c, 0, 0), a, out, OUTER - .75, OUTER, STONE, MEASURED)
        put(face, OUTLINE['arch'], 0, wall=SLANT)
        put(shell(SLANT, c, 4.45, SIDE_BACK, FLOOR, TOP, lod, reach=-SIDE_BACK - DEEP), 9.0, -9)
        part = Part()                                                   # end wall: Butler saw its foot on the left
        depth = Z_END + FACE + 1.0 - .6
        storey(part, RETURN, -depth, -Z_END, 0, TOP, [{'c': -(Z_END + q), 'w': WIDE, 'sill': k[0], 'top': k[1]} for q in (2.0, 4.9) for k in (LOWER,)], STONE, INFERRED, (14, 8)[lod], step=9)
        part.quad((-END - 2, FLOOR, depth), (-END, FLOOR, depth), (-END, TOP, depth), (-END - 2, TOP, depth), STONE, HYPOTHETICAL)
        part.quad((-END - 2, FLOOR, Z_END - 2), (-END - 2, FLOOR, depth), (-END - 2, TOP, depth), (-END - 2, TOP, Z_END - 2), STONE, HYPOTHETICAL)
        part.quad((-END - 2, TOP, depth), (-END, TOP, depth), (-END, TOP, Z_END), (-END - 2, TOP, Z_END - 2), STONE, HYPOTHETICAL)
        put(part, 3.0, 3.0, HYPOTHETICAL)
        back(mesh, flip)
    core = Part()
    a, out = SLANT.frame(0)
    for s0, s1, high in CORE:
        prism(core, [(s0, 5.0), (s1, 5.0), (s1, high), (s0, high)], SLANT.point(0, 0, 0), a, out, -DEEP + .1, -.65, STONE, MEASURED)
    # On the right only a low stub is left, on the left the core still reaches the apse.
    for x0, x1, z0, z1, high in ((-8.4, -4.85, -DEEP + .1, -1.0, 5.05), (4.05, 4.8, -DEEP + .1, -.8, 3.88)):
        prism(core, [(x0, 2.4), (x1, 2.4), (x1, high), (x0, high)], (0, 0, 0), (1, 0, 0), (0, 0, 1), z0, z1, STONE, MEASURED)
    up = np.array([0, 1.0, 0])
    for r, y0, y1, first, last in APSE_CORE:
        n, back_ = (20, 10)[lod], 5.9
        way = [np.array([math.cos(t), 0, -math.sin(t)]) for t in np.radians(np.linspace(last, first, n + 1))]
        o = np.array([0, 0, MID_BACK])
        for p, q in zip(way, way[1:]):
            core.quad(o + p * r + up * y0, o + q * r + up * y0, o + q * r + up * y1, o + p * r + up * y1, STONE, MEASURED)
            core.quad(o + p * r + up * y1, o + q * r + up * y1, o + q * back_ + up * y1, o + p * back_ + up * y1, STONE, MEASURED)
            core.quad(o + q * back_ + up * y0, o + p * back_ + up * y0, o + p * back_ + up * y1, o + q * back_ + up * y1, STONE, MEASURED)
        for p, a_, b_ in ((way[0], back_, r), (way[-1], r, back_)):
            core.quad(o + p * a_ + up * y0, o + p * b_ + up * y0, o + p * b_ + up * y1, o + p * a_ + up * y1, STONE, MEASURED)
    add(mesh, core)
    add(mesh, recess(MIDDLE, 0, R_MID, SPRING_MID, OUTER, MID_BACK, lod), 3.6)
    add(mesh, shell(MIDDLE, 0, 5.96, MID_BACK, FLOOR, TOP, lod, inner=R_MID, cut=math.asin((DEEP + MID_BACK) / 5.96)), 2.5)
    lid = Part()                                    # top of the wall beside the half dome
    for x0, x1 in ((-5.1, -R_MID), (R_MID, 5.1)):
        lid.quad((x0, TOP - .004, 0), (x1, TOP - .004, 0), (x1, TOP - .004, -DEEP), (x0, TOP - .004, -DEEP), STONE, INFERRED)
    add(mesh, lid)
    arch = Part()
    for r0, r1, z in ((R_MID, 4.75, OUTER), (4.75, 5.15, OUTER + .12)):
        prism(arch, ring((0, SPRING_MID), r0, r1, 0, math.pi, (36, 18)[lod]), (0, 0, 0), (1, 0, 0), (0, 0, 1), MID_BACK - .1, z, CARVED, INFERRED)
    add(mesh, arch)
    dome, n = Part(), (20, 10)[lod]
    pts = lambda t, e: np.array([math.cos(e) * math.cos(t), math.sin(e), -math.cos(e) * math.sin(t)])
    way = [[pts(t, e) for e in np.linspace(0, math.pi / 2, n // 2 + 1)] for t in np.linspace(0, math.pi, n + 1)]
    patch(dome, [[p * 5.0 + np.array([0, SPRING_MID, MID_BACK]) for p in row] for row in way], way, STONE, HYPOTHETICAL)
    add(mesh, dome)


def back(mesh, flip):
    """Straight back and top of the wall."""
    k = DEEP * math.tan(TURN / 2)
    a, b, c = (0, -DEEP), (-CORNER - k + .0, -DEEP), (-END - 2, Z_END - DEEP / math.cos(TURN) + 2 * math.tan(TURN))
    front = [(-R_MID - .9, 0), (-CORNER, 0), (-END, Z_END)]
    part, beyond, guess, ends = Part(), Part(), Part(), Part()
    # The backs of the apses are round and stand out behind the wall, so the straight wall is left out there.
    apse = (SIDE_PIERS[0] + PIER + SIDE_PIERS[1]) / 2
    way = np.array([math.cos(TURN), -math.sin(TURN)])
    mark = lambda s: tuple(np.array(b) - way * (s + k))
    last = (-END, Z_END - DEEP / math.cos(TURN))
    for p, q in (((-5.53, -DEEP), b), (b, mark(apse - 4.45)), (mark(apse + 4.45), last), (last, c)):
        {last: beyond, c: guess}.get(q, part).quad((p[0], FLOOR, p[1]), (q[0], FLOOR, q[1]), (q[0], TOP, q[1]), (p[0], TOP, p[1]), STONE, MEASURED)
    for p, q, u, w in ((a, b, front[0], front[1]), (b, c, front[1], front[2])):
        if p == a:
            p = (u[0], p[1])
        part.quad((w[0], TOP, w[1]), (u[0], TOP, u[1]), (p[0], TOP, p[1]), (q[0], TOP, q[1]), STONE, INFERRED)
    add(mesh, part, 2.5 if flip else 4.0, INFERRED, flip)
    add(mesh, beyond, -9 if flip else 7.6, INFERRED, flip)      # on the right nothing is left of the wall beyond the apse
    add(mesh, guess, -9, INFERRED, flip)
    # Where the standing wall ends today its thickness is closed, so that it does not look like a sheet when the guesses are hidden.
    s0, high = (SIDE_PIERS[0] + PIER, 1.9) if flip else (-S_END, 7.6)
    fore = np.array([-CORNER, 0]) - way * s0
    rear = np.array(mark(s0)) if flip else np.array(last)
    if flip:
        p = mark(apse - 4.45)
        ends.quad((p[0], FLOOR, p[1]), (rear[0], FLOOR, rear[1]), (rear[0], high, rear[1]), (p[0], high, p[1]), STONE, MEASURED)
    ends.quad((rear[0], FLOOR, rear[1]), (fore[0], FLOOR, fore[1]), (fore[0], high, fore[1]), (rear[0], high, rear[1]), STONE, MEASURED)
    add(mesh, ends, flip=flip)


def columns(mesh, lod):
    away = np.array([-math.cos(TURN), math.sin(TURN)])
    corner = np.array([-AXIS[0], AXIS[1]])
    places = [(corner + away * ROW[0], TURN, 0), (corner, TURN / 2, 1), (corner + away * ROW[1], TURN, 2), (corner + away * ROW[2], TURN, 3),
              (np.array([-9.2, AXIS[1]]), 0, 4), (np.array([-4.8, AXIS[1]]), 0, 5)]
    for side in (-1, 1):
        for (x, z), turn, k in places:
            stump = STUMPS.get((side, k))
            level = MEASURED if stump else INFERRED
            x, turn = (x, -turn) if side < 0 else (-x, turn)
            slab(mesh, (x, z), R * 1.46, R * 1.46, 0, STEP, turn, SHAFT, level)
            tops = None if not stump else (max(stump, STEP + R * 1.05 + .02), INFERRED)
            round_column(mesh, x, z, STEP, COLUMN, R, lod, SHAFT, level, turn, tops)


def entablature(mesh, lod):
    """Beam above the columns. It rises as an arch in front of each apse, as the curved blocks found here show."""
    n, up = (24, 12)[lod], np.array([0, 1.0, 0])
    left, mid, right = (np.array(p) for p in ((math.cos(TURN), -math.sin(TURN)), (1.0, 0), (math.cos(TURN), math.sin(TURN))))
    normal = lambda d: np.array([-d[1], d[0]])
    corner = lambda p, q: (normal(p) + normal(q)) / (1 + normal(p) @ normal(q))
    a, b = np.array([-AXIS[0], AXIS[1]]), np.array([AXIS[0], AXIS[1]])
    run = (END - AXIS[0]) / math.cos(TURN)
    lift = lambda p, y: np.array([p[0], COLUMN + y, p[1]])

    def arch(centre, along, half, o, y):
        """Points of one moulding line over an arch, from left to right."""
        r = half + y
        t = np.linspace(math.asin(y / r), math.pi - math.asin(y / r), n + 1)[::-1]
        return [lift(centre + along * r * math.cos(q) + normal(along) * o, r * math.sin(q)) for q in t]

    middle, half = (ROW[0] + ROW[1]) / 2, (ROW[1] - ROW[0]) / 2 - .5
    def line(o, y):
        e0, e1 = a - left * run, b + right * run
        e0 = e0 + normal(left) * o + left * (o * -math.tan(TURN))      # ends flush with the end walls
        e1 = e1 + normal(right) * o + right * (o * math.tan(TURN))
        return np.array([lift(e0, y), *arch(a - left * middle, left, half, o, y), lift(a + corner(left, mid) * o, y),
                         *arch((a + b) / 2, mid, 4.3, o, y), lift(b + corner(mid, right) * o, y), *arch(b + right * middle, right, half, o, y), lift(e1, y)])

    lines = [line(o, y) for o, y in PROFILE]
    for k, (low, high) in enumerate(zip(lines, lines[1:])):
        color = CARVED if 6 <= k <= 12 else STONE
        for i in range(len(low) - 1):
            q = [low[i], low[i + 1], high[i + 1], high[i]]
            if np.linalg.norm(np.cross(q[1] - q[0], q[2] - q[0])) + np.linalg.norm(np.cross(q[2] - q[0], q[3] - q[0])) > 1e-6:
                mesh.quad(*q, color, INFERRED)
    for end, turn in ((0, left), (-1, right)):      # close the two ends
        p = [k[end] for k in lines[:-1]]
        out = np.array([turn[0], 0, turn[1]]) * (1 if end else -1)
        for tri in ((0, 1, 13), *((i, i + 1, 13) for i in range(1, 12)), (0, 13, 14)):
            a3, b3, c3 = (p[i] for i in tri)
            if np.cross(b3 - a3, c3 - a3) @ out < 0:
                b3, c3 = c3, b3
            if np.linalg.norm(np.cross(b3 - a3, c3 - a3)) > 1e-6:
                mesh.triangle(a3, b3, c3, CARVED, INFERRED)
    if not lod:
        carving(mesh, line)


def carving(mesh, line):
    """What the blocks found here show: bead rows, a scroll frieze with heads of lions and panthers, teeth and brackets.
    Blocks: Dell'Acqua 2025, figs 14 and 15. The order of the heads and the sizes are assumed."""
    known = {}

    def at(o, y, w):
        """Point on the beam; w counts the corners of its line."""
        if (o, y) not in known:
            known[o, y] = line(o, y)
        p, i = known[o, y], min(int(w), len(known[o, y]) - 2)
        return p[i] + (p[i + 1] - p[i]) * (w - i)

    base = line(.56, 1.2)
    long = np.r_[0, np.cumsum(np.linalg.norm(np.diff(base, axis=0), axis=1))]
    where = lambda t: float(np.interp(t, long, np.arange(len(base))))

    def block(t, wide, y0, y1, o0, o1):
        """Small block that stands out of the beam: front, sides and underside."""
        u, v = where(t - wide / 2), where(t + wide / 2)
        p = {(i, j, k): at((o0, o1)[k], (y0, y1)[j], (u, v)[i]) for i in (0, 1) for j in (0, 1) for k in (0, 1)}
        for q in (((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)), ((1, 0, 1), (1, 0, 0), (1, 1, 0), (1, 1, 1)),
                  ((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)), ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1))):
            mesh.quad(*(p[c] for c in q), CARVED, INFERRED)

    total = long[-1]
    for y, o in ((.225, .50), (.485, .54)):                     # beads below the edge of each band
        count = round(total / .24)
        for i in range(count):
            t = (i + .5) * total / count
            u, m, v = where(t - .06), where(t), where(t + .06)
            tip, ring = at(o + .035, y, m), [at(o, y, u), at(o, y - .035, m), at(o, y, v), at(o, y + .035, m)]
            for p, q in zip(ring, ring[1:] + ring[:1]):
                mesh.triangle(p, q, tip, CARVED, INFERRED)
    for step, wide, y0, y1, o0, o1 in ((.27, .15, 1.52, 1.66, .57, .70), (.62, .24, 1.78, 1.94, .74, 1.06)):    # teeth, brackets
        count = round(total / step)
        for i in range(count):
            block((i + .5) * total / count, wide, y0, y1, o0, o1)
    # Frieze: one ring of the scroll per block, with a head in every third one.
    count = round(total / .95)
    turn = total / count
    n, m = count * 11, 6

    def high(t, y):
        x = t % turn - turn / 2
        r = math.hypot(x, y - 1.2)
        ring = max(0.0, 1 - abs(r - .225) / .06)
        way = 1 if int(t / turn) % 2 else -1
        stem = max(0.0, 1 - abs(y - 1.2 - way * .22 * math.cos(math.pi * x / turn)) / .055) if abs(x) > .2 else 0.0
        lobes = max(0.0, 1 - r / (.13 * (.6 + .4 * abs(math.cos(2.5 * math.atan2(y - 1.2, x)))))) if int(t / turn) % 3 else 0.0
        return max(ring, stem, lobes) ** .6

    ts, ys = np.linspace(0, total, n + 1), np.linspace(.92, 1.48, m + 1)
    h = np.array([[high(t, y) for y in ys] for t in ts])
    pts = np.array([[at(.565, float(y), where(t)) for y in ys] for t in ts])
    away = np.array([[at(1.565, float(y), where(t)) for y in ys] for t in ts]) - pts
    pts += away * (.055 * h)[..., None]
    nor = np.cross(np.gradient(pts, axis=0), np.gradient(pts, axis=1))
    nor *= np.sign(np.einsum('ijk,ijk->ij', nor, away))[..., None]
    color = np.where(h[..., None] > .25, CARVED, SHADE).reshape(-1, 3)
    patch(mesh, pts, nor / np.maximum(np.linalg.norm(nor, axis=2, keepdims=True), 1e-9), color, INFERRED)
    for i in range(0, count, 3):
        w = where((i + .5) * turn)
        o, out = at(.60, 1.2, w), at(1.6, 1.2, w) - at(.6, 1.2, w)
        out /= np.linalg.norm(out)
        side = at(.6, 1.2, w + .02) - at(.6, 1.2, w - .02)
        side /= np.linalg.norm(side)
        up = np.cross(out, side)
        # Mask of a lion or panther: mane, ears, brow, eyes, muzzle and open mouth.
        k = np.linspace(-1, 1, 12)
        spot = lambda x, y, wx, wy: math.exp(-(x / wx) ** 2 - (y / wy) ** 2)
        def mask(x, y):
            q = min(1.0, math.hypot(x, y))
            z = .15 * math.sqrt(1 - q * q) + (.025 * math.cos(9 * math.atan2(y, x)) * q * (1 - q) * 4 if q > .55 else 0)
            z += .13 * spot(x, y + .28, .30, .26) + .05 * spot(x, y - .12, .13, .45) - .10 * spot(x, y + .60, .24, .10)
            for e in (-1, 1):
                z += .06 * spot(x - e * .55, y - .62, .16, .16) + .035 * spot(x - e * .3, y - .36, .22, .10) - .05 * spot(x - e * .33, y - .14, .13, .10)
            return z
        square = lambda x, y: (x * math.sqrt(1 - y * y / 2), y * math.sqrt(1 - x * x / 2))      # square net drawn onto a circle
        pts = np.array([[o + side * .23 * p + up * .26 * q + out * (mask(p, q) - .02) for p, q in (square(x, y) for y in k)] for x in k])
        nor = np.cross(np.gradient(pts, axis=0), np.gradient(pts, axis=1))
        nor *= np.sign((nor @ out).sum())
        patch(mesh, pts, nor / np.linalg.norm(nor, axis=2, keepdims=True), CARVED, INFERRED)


def edge(offset):
    """Line of the platform front, moved outwards."""
    k = math.tan(TURN / 2)
    z = FACE + offset
    x = 13.25 - offset * k
    far = z + (END - x) * math.tan(TURN)
    return [(-END, far), (-x, z), (x, z), (END, far)]


def platform(mesh, lod):
    line = edge(0)
    crown = [(0, LEDGE), (0, -.5), (.06, -.46), (.06, -.36), (.2, -.22), (.32, -.16), (.36, 0), (-.3, 0)]
    for i, level in enumerate((MEASURED, MEASURED, INFERRED)):
        sweep(mesh, line[i:i + 2] if i != 1 else line[1:3], crown, [STONE] + [CARVED] * 6, level, caps=False)
    slabs = [(-.02, LEDGE), (SKIN, LEDGE), (SKIN, -.5), (-.02, -.5)]            # marble slabs on the front, as the clamp holes show
    for i in range(3):
        sweep(mesh, line[i:i + 2], slabs, MARBLE, INFERRED, caps=False)
    low = edge(FRONT - FACE)                        # top of the lowest wall, also at its corners
    for i in range(3):
        mesh.quad(*((p[0], LEDGE - .004, p[1]) for p in (low[i], low[i + 1], line[i + 1], line[i])), STONE, INFERRED)
    # Both ends of the platform, closed up to the end walls: nobody has seen them, but the platform is filled ground.
    for s in (-1, 1):
        x, near = s * END, low[0][1]
        for z1, y0, y1 in ((near, FLOOR, LEDGE), (line[0][1], LEDGE, 0)):
            q = [(x, y0, Z_END), (x, y0, z1), (x, y1, z1), (x, y1, Z_END)]
            mesh.quad(*(q if s < 0 else q[::-1]), STONE, INFERRED)
    # The part of the platform that is there is filled ground too: closed on the left, on the right where it breaks off, and below the ledge.
    near, x = line[0][1], line[2][0]
    mesh.quad((-END, FLOOR, Z_END), (-END, FLOOR, near), (-END, 0, near), (-END, 0, Z_END), STONE, MEASURED)
    # On the right two broken columns still stand on it, so it is there as far as the wall behind them.
    way = np.array([math.cos(TURN), math.sin(TURN)])
    a, b = np.array(line[2]) + way * 6.15, np.array([CORNER, 0]) + way * (SIDE_PIERS[0] + PIER)
    at = lambda p, y: (p[0], y, p[1])
    mesh.quad(at(a, FLOOR), at(b, FLOOR), at(b, -.004), at(a, -.004), STONE, MEASURED)
    inside = [np.array(p) + np.array([math.sin(TURN), -math.cos(TURN)]) * .01 for p in (line[2], a)]
    mesh.quad(at(inside[0], FLOOR), at(inside[1], FLOOR), at(inside[1], -.004), at(inside[0], -.004), STONE, MEASURED)
    mesh.quad(at(line[2], -.004), at(a, -.004), at(b, -.004), at((CORNER, 0), -.004), PAVING if lod else GAP, MEASURED)
    x0, x1, z = ARCHES[0][0] - ARCHES[0][1] - .02, ARCHES[0][0] + ARCHES[0][1] + .62, FACE - 3.02      # the first passage is a guess: the hollow it leaves
    mesh.quad((x0, FLOOR, z), (x1, FLOOR, z), (x1, LEDGE, z), (x0, LEDGE, z), STONE, MEASURED)
    mesh.quad((x0, FLOOR, FACE), (x0, FLOOR, z), (x0, LEDGE, z), (x0, LEDGE, FACE), STONE, MEASURED)
    mesh.quad((x1, FLOOR, z), (x1, FLOOR, FACE), (x1, LEDGE, FACE), (x1, LEDGE, z), STONE, MEASURED)
    mesh.quad((x0, LEDGE - .01, z), (x1, LEDGE - .01, z), (x1, LEDGE - .01, FACE), (x0, LEDGE - .01, FACE), STONE, MEASURED)
    for p, q in ((line[0], line[1]), (line[1], (ARCHES[0][0] - ARCHES[0][1], FACE)), ((low[2][0], FACE), line[2])):
        if q[0] - p[0] > .02:
            mesh.quad((p[0], FLOOR, p[1]), (q[0], FLOOR, q[1]), (q[0], LEDGE, q[1]), (p[0], LEDGE, p[1]), STONE, MEASURED)
    # Strips below the columns, over which the cornice steps forward today.
    for x in (-13.0, -9.2, -4.8, 4.8, 9.2, 13.0):
        slab(mesh, (x, FACE + .03), .5, .09, LEDGE, -.5, 0, STONE, MEASURED)
        slab(mesh, (x, FACE + .06), .5 + SKIN, .09, LEDGE, -.5, 0, MARBLE, INFERRED)
    # Lowest wall with the passages.
    for p, q, level in ((low[0], low[1], INFERRED), (low[2], low[3], INFERRED)):
        sweep(mesh, [p, q], [(0, FLOOR), (0, LEDGE), (-1.3, LEDGE)], STONE, level, caps=False)
    at, wall = low[1][0], Flat(FRONT)
    for c, r in ARCHES:
        shape = [(at, FLOOR), (at, LEDGE), (c, LEDGE), (c, ARCH_TOP)]
        n = (12, 6)[lod]
        rise = ARCH_TOP - r
        arc = [(c + r * math.cos(t), rise + r * math.sin(t)) for t in np.linspace(math.pi / 2, math.pi, n + 1)]
        level = INFERRED if c < -5 else MEASURED
        origin, along, out = (0, 0, 0), (1, 0, 0), (0, 0, 1)
        prism(mesh, [(at, LEDGE), (at, FLOOR), (c - r, FLOOR), *arc[::-1], (c, LEDGE)], origin, along, out, FACE - .1, FRONT, STONE, level)
        far = c + r + .6
        prism(mesh, [(far, LEDGE), (far, FLOOR), (c + r, FLOOR), *[(2 * c - x, y) for x, y in arc[::-1]], (c, LEDGE)], origin, along, out, FACE - .1, FRONT, STONE, level)
        for x, y0, y1 in ((c, FLOOR, ARCH_TOP),):                       # dark end of the passage
            mesh.quad((c - r, y0, FACE - 3), (c + r, y0, FACE - 3), (c + r, y1, FACE - 3), (c - r, y1, FACE - 3), STONE, level)
            line2 = [(c - r, FLOOR), *arc[::-1], *[(2 * c - x, y) for x, y in arc[1:]], (c + r, FLOOR)]
            for p, q in zip(line2, line2[1:]):
                mesh.quad((*p, FACE - 3), (*q, FACE - 3), (*q, FACE - .1), (*p, FACE - .1), STONE, level)
        at = far
    prism(mesh, [(at, LEDGE), (at, FLOOR), (low[2][0], FLOOR), (low[2][0], LEDGE)], (0, 0, 0), (1, 0, 0), (0, 0, 1), FACE - .1, FRONT, STONE, MEASURED)
    # Floor of the platform and of the apses.
    e, w = edge(-.2), [(-END, Z_END), (-CORNER, 0), (CORNER, 0), (END, Z_END)]
    for i in range(3):                              # paving slabs, about .9 m; the real pattern is not known
        n, m = (round(math.dist(e[i], e[i + 1]) / .95), 8) if not lod else (0, 0)
        for k in range(-1, n):                      # a half stone begins every second row
            for j in range(m):
                a, b, c, d = (max(0, (k + .5 * (j % 2)) / n + .006 / n * 2), min(1, (k + 1 + .5 * (j % 2)) / n - .006 / n * 2), j / m + .001, (j + 1) / m - .001)
                if a >= b:
                    continue
                spot = lambda t, q: tuple((e[i][x] + (e[i + 1][x] - e[i][x]) * t) * (1 - q) + (w[i][x] + (w[i + 1][x] - w[i][x]) * t) * q for x in (0, 1))
                p = [spot(a, c), spot(b, c), spot(b, d), spot(a, d)]
                mesh.quad(*((x, .006, z) for x, z in p), PAVING, INFERRED)
    for i, level in enumerate((MEASURED, MEASURED, INFERRED)):
        n = 6
        for k in range(n):
            mix = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, 0, p[1] + (q[1] - p[1]) * t)
            mesh.quad(mix(e[i], e[i + 1], k / n), mix(e[i], e[i + 1], (k + 1) / n), mix(w[i], w[i + 1], (k + 1) / n), mix(w[i], w[i + 1], k / n), PAVING if lod else GAP, level)


def wall_top(mesh, lod):
    """Simple cornice on the wall. Nothing of it was found in place."""
    d = OUTER + .02
    k = math.tan(TURN / 2)
    x, z = -CORNER + d * k, d
    far = (-END, z + (END + x) * math.tan(TURN))
    line = [far, (x, z), (-5.17, z)]
    crown = [(0, TOP + .003), (.05, TOP + .15), (.25, TOP + .4), (.3, TOP + .6), (-2.2, TOP + .6), (-2.2, TOP + .003)]
    for path in (line, [(-p[0], p[1]) for p in line[::-1]]):
        sweep(mesh, path, crown, CARVED, HYPOTHETICAL)


def ground(mesh):
    """Shown only in the 3D viewer."""
    x0, x1, z1 = -10.5, 7.0, 15.0
    quad = lambda a, b, c, d, y: mesh.quad((a, y, d), (b, y, d), (b, y, c), (a, y, c), GROUND, CONTEXT)
    quad(x0, x1, FRONT - 6, z1, FLOOR)
    quad(-42, x0, -14, 44, SQUARE)
    quad(x1, 42, -14, 44, SQUARE)
    quad(x0, x1, z1, 44, SQUARE)
    mesh.quad((x0, FLOOR, z1), (x0, FLOOR, FRONT), (x0, SQUARE, FRONT), (x0, SQUARE, z1), GROUND, CONTEXT)
    mesh.quad((x1, FLOOR, FRONT), (x1, FLOOR, z1), (x1, SQUARE, z1), (x1, SQUARE, FRONT), GROUND, CONTEXT)
    mesh.quad((x1, FLOOR, z1), (x0, FLOOR, z1), (x0, SQUARE, z1), (x1, SQUARE, z1), GROUND, CONTEXT)


def build(lod):
    mesh = Mesh()
    walls(mesh, lod)
    wall_top(mesh, lod)
    columns(mesh, lod)
    entablature(mesh, lod)
    platform(mesh, lod)
    ground(mesh)
    mesh.v = [v + np.array([0, -SQUARE, -FRONT]) for v in mesh.v]
    return finish(mesh, lod, ROUGHNESS, limit=(2.4, 5.0), light=120)


def check(v, n, c, f):
    real = v[c[:, 3] == MEASURED]
    for x, z, top in ((-17.59, 8.72, 10.3), (-13.5, 6.40, 3.96)):       # columns that stand today
        near = real[np.hypot(real[:, 0] - x, real[:, 2] - z + FRONT) < R * 1.02]
        assert abs(near[:, 1].max() - top + SQUARE) < .03, near[:, 1].max()
    assert abs(np.ptp(v[c[:, 3] >= HYPOTHETICAL][:, 0]) - 68) < .1


if __name__ == '__main__':
    save(OUT, build, check, 'Nymphaeum, Amman', Path(__file__).name)
