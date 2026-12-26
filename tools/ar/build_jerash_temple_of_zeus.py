"""Build assets/ar/jerash-temple-of-zeus/model.glb: the upper Temple of Zeus Olympios.

The plan follows the IFAPO survey of December 1997 (printed in Egan and Bikai 1998); heights and column spacing were solved from
five visitors' photographs with that plan as the scale. Each constant says which. See docs/ar/research/jerash-temple-of-zeus.md.
Usage: python -X utf8 tools/ar/build_jerash_temple_of_zeus.py
"""
import math
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from build_great_temple import Mesh, shade, write_glb
from church import roof_face
from solids import fan, leaf, prism, ring, round_capital, slab, sweep

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'jerash-temple-of-zeus'
MEASURED, INFERRED, HYPOTHETICAL, PLATFORM, CONTEXT = 255, 170, 85, 40, 0

# Frame: middle of the front edge of the podium, on its paving. +X is the visitor's right (about north-north-west),
# +Z points out of the front (bearing 56 degrees, towards the lower terrace).
# --- Solved from five photographs (72 points, typical error under 1 pixel); the plan gives the scale. ---
COLUMN_X = (-12.62, -9.05, -5.49, -1.93, 1.93, 5.49, 9.05, 12.62)
ROW_Z = (-1.42, -5.06, -8.43, -11.80, -15.11, -18.51, -21.92, -25.32, -28.74, -32.15, -35.42, -38.94)
PLINTH_H, SHAFT_TOP, COLUMN_H = .35, 10.25, 11.67
SHAFT_R0, SHAFT_R1, PLINTH = .60, .51, .93
SPRING, CROWN, SILL, NICHE_R, SURROUND = 5.65, 6.35, 4.07, .55, .75  # wall niches; CROWN is the outside of the arch
NICHE_Z = tuple(-9.95 - 3.34 * k for k in range(8))
SIDE_DOOR = (-12.85, .70, 3.0, 1.18, 3.57)              # middle, half opening, its height, half frame, its height
INNER_CORNICE = (10.50, 11.62)
GROUND = -2.60
# --- Read off the plan (10 m bar and grid), agreeing with the photographs where both show the same stones. ---
CELLA_X, INNER_X = 9.75, 7.05
ANTA_Z, FRONT_Z, FRONT_BACK = -7.50, -8.0, -11.8        # corner pilasters, front wall and its inner face
CELLA_BACK, REAR_IN, DOOR = -35.9, -34.1, 2.35
PODIUM_X, PODIUM_BACK = 13.40, -40.0
# --- Not known. ---
DOOR_H = 8.6
ARCHITRAVE, FRIEZE, CORNICE, SLOPE = .95, .70, .75, .42
COURSE = .60
# --- The front stairway, as wide as the temple and with two landings (Universes in Universe), is lost; only that much is known. ---
RISER, TREAD, LANDING, FLIGHTS = .172, .34, 1.7, (17, 17, 16)
LOWER = -RISER * sum(FLIGHTS)
# --- "The room was divided into three; the western one had apparently a high platform" for the statue: all sizes are guesses. ---
STAGE_Z, STAGE_H, SPURS = -28.6, 1.8, (-27.6, -17.6)

# (column, row) -> height to which it stands today; columns that are not listed are lost.
RING = SHAFT_TOP
STANDING = {(3, 0): 4.6, (4, 0): 5.15, (5, 0): RING, (6, 0): COLUMN_H, (7, 0): COLUMN_H, (7, 1): COLUMN_H, (7, 2): COLUMN_H, (7, 3): COLUMN_H,
            (6, 1): RING, (7, 10): COLUMN_H, (7, 11): COLUMN_H, (6, 11): COLUMN_H, (5, 11): 4.45, (4, 11): 2.85, (3, 11): 5.1, (2, 11): 8.2,
            (1, 11): COLUMN_H, (0, 11): COLUMN_H, (0, 10): COLUMN_H, (0, 9): 7.4, (0, 8): RING}
SETTLED = {(5, 0): -.15, (6, 0): .10, (7, 1): -.08, (7, 3): -.05}                       # shafts that were set up again a little short or long
PLACES = [(i, j) for j in range(12) for i in range(8) if i in (0, 7) or j in (0, 11)] + [(1, 1), (6, 1)]
# Top of the walls today: (from, to, height). Side walls run along z, the front wall along x.
NORTH = ((-35.9, -30.8, 5.7), (-30.8, -26.95, 6.3), (-26.95, -23.5, 6.95), (-23.5, -17.9, 7.5), (-17.9, -12.8, 8.05), (-12.8, -9.2, 7.5), (-9.2, -7.5, 11.67))
SOUTH_OUT = ((-35.9, -33.5, 5.6), (-33.5, -15.8, 5.4), (-15.8, -14.2, 9.4), (-14.2, -9.2, 10.6), (-9.2, -7.5, 11.67))
SOUTH_IN = ((-34.1, -31.0, 5.8), (-31.0, -29.0, 7.0), (-29.0, -26.4, 8.6), (-26.4, -25.3, 10.4), (-25.3, -24.6, 11.0), (-24.6, -21.4, 11.6), (-21.4, -13.3, 12.3), (-13.3, -11.8, 11.6))
FRONT = ((-8.1, -6.25, 9.7), (-6.25, -5.75, 9.1), (-5.75, -5.1, 8.5), (-5.1, -4.4, 6.9), (-4.4, -3.6, 5.9), (-3.6, -2.35, 5.2),
         (2.35, 3.3, .6), (3.3, 3.8, 4.5), (3.8, 6.2, 5.4), (6.2, 8.1, 6.7))
# The dressed blocks of its face, about .9 m deep, are broken further back on the left than the rough core behind them (photograph A).
SKIN = ((-8.1, -6.95, 8.6), (-6.95, -6.6, 7.5), (-6.6, -5.9, 6.4), (-5.9, -5.55, 5.75), (-5.55, -5.3, 5.2), (-5.3, -2.35, 3.6))
SKIN_BACK = -8.9
# The right side of the podium stands free to here (photograph C); behind it reused blocks and earth lie against it.
NORTH_SEEN = -25.5
# Level of the ground along the podium front (photograph A): x, height. What lies below it is hidden.
FRONT_FOOT = ((-4.3, -.70), (-1.3, -1.37), (.6, -1.75), (3.0, -2.0), (11.0, -1.95), (12.8, -2.5), (13.4, -2.6))

STONE = (226, 192, 150)
CARVED = (224, 198, 162)
WALLING = [(224, 190, 148), (216, 180, 138), (230, 200, 160), (208, 174, 136)]
PODIUM = [(222, 194, 158), (212, 182, 146), (230, 204, 170)]
JOINT = (150, 118, 88)
TILE = (178, 108, 74)
WOOD = (104, 70, 44)
PAVING = (206, 188, 160)
SLAB = [(207, 188, 160), (206, 189, 160)]       # floor of the room, two tones
SEAM = (152, 119, 88)
SHAFT_PALE = (227, 193, 150)
CAPITAL = (223, 198, 162)        # the capitals are darker today than the shafts
SHAFT = (227, 192, 150)          # turned drums: no courses of blocks on them
DRUM_JOINT = (151, 119, 88)
ROUGHNESS = {STONE: .85, SHAFT: .85, SHAFT_PALE: .85, CAPITAL: .88, DRUM_JOINT: .95, CARVED: .8, JOINT: .95, TILE: .85, WOOD: .7, PAVING: .95, SEAM: .95, **{c: .95 for c in SLAB}, **{c: .9 for c in WALLING + PODIUM}}
V = lambda *p: np.array(p, float)


class Face:
    """An upright plane: u runs along it, out points away from it."""

    def __init__(self, origin, along, out):
        self.o, self.a, self.n = V(*origin), V(*along), V(*out)
        self.flip = np.dot(np.cross(self.a, [0, 1, 0]), self.n) < 0

    def at(self, u, y, d=0.0):
        return self.o + self.a * u + V(0, y, 0) + self.n * d

    def tile(self, mesh, a, b, lo, hi, d, color, e):
        p = [self.at(a, lo, d), self.at(b, lo, d), self.at(b, hi, d), self.at(a, hi, d)]
        mesh.quad(*(p[::-1] if self.flip else p), color, e)

    def block(self, mesh, a, b, lo, hi, front, color, e, back=0.0):
        """Solid block standing out of the wall."""
        p, q = self.at(a, lo, back), self.at(b, hi, front)
        mesh.box(np.minimum(p, q), np.maximum(p, q), color, e)

    def shape(self, mesh, points, d, color, e):
        fan(mesh, [self.at(u, y, d) for u, y in points], self.n, color, e)

    def prism(self, mesh, points, back, front, color, e):
        prism(mesh, points, self.o, self.a, self.n, back, front, color, e)


def ashlar(mesh, face, u0, u1, y0, y1, lod, colors, level, seed=0, course=COURSE, rough=False):
    """Squared blocks with open joints. level(u, y) gives the evidence of the block whose top is at y."""
    if u1 - u0 < .03:
        return
    rng = np.random.default_rng(seed)
    n = max(1, round((y1 - y0) / (course * (1 + lod))))
    for r in range(n):
        lo, hi = y0 + (y1 - y0) * r / n, y0 + (y1 - y0) * (r + 1) / n
        u, k, run = u0, 0, None
        while u < u1 - .01:
            w = (rng.uniform(.9, 1.7) if k else rng.uniform(.5, 1.3)) * (1, 3)[lod]
            v = u1 if u1 - u - w < .4 else u + w
            e = level((u + v) / 2, hi)
            if run and run[2] != e:
                face.tile(mesh, run[0], run[1], lo, hi, 0, JOINT, run[2])
                run = None
            run = (run[0] if run else u, v, e)
            face.tile(mesh, u + .012, v - .012, lo + .012, hi - .012, .018 + (rng.uniform(.03, .10) if rough else 0), colors[rng.integers(len(colors))], e)
            u, k = v, k + 1
        face.tile(mesh, run[0], run[1], lo, hi, 0, JOINT, run[2])


def height_at(profile, u):
    return next((h for a, b, h in profile if a - 1e-6 <= u <= b + 1e-6), 0)


def stands(profile):
    """Evidence of a wall: what stands is measured, up to the height of the columns inferred, above that a guess."""
    return lambda u, y: MEASURED if y <= height_at(profile, u) + .12 else (INFERRED if y <= COLUMN_H + .15 else HYPOTHETICAL)


def broken_top(mesh, profile, box, niches=(), deep=.30):
    """Tops and steps of the walls as they stand. box(a, b, y0, y1, back) gives the corners of a piece of wall; behind a niche it stays back."""
    tops = [h for _, _, h in profile]
    for (a, b, _), h in zip(profile, tops):
        edges = [(c - NICHE_R - .01, c + NICHE_R + .01) for c in niches if h - .3 < CROWN and a < c + NICHE_R and b > c - NICHE_R]
        cuts = sorted({a + .02, b - .02, *(min(max(k, a + .02), b - .02) for e in edges for k in e)})
        for u, v in zip(cuts, cuts[1:]):
            mesh.box(*box(u, v, h - deep, h - .005, .47 if any(e[0] < (u + v) / 2 < e[1] for e in edges) else 0), WALLING[1], MEASURED)
    for (a, b, _), h, g in zip(profile, tops, tops[1:]):
        if abs(h - g) > .1:
            lo, hi = sorted((h, g))
            u, v = (b - .3, b - .01) if h > g else (b + .01, b + .3)
            mesh.box(*box(u, v, lo, hi, .47 if lo < CROWN and any(u < c + NICHE_R and v > c - NICHE_R for c in niches) else 0), WALLING[1], MEASURED)


def plain(mesh, face, u0, u1, y0, y1, level, profile=(), hole=None):
    """Smooth wall of the room; the shader draws its courses. hole: (from, to, height) of a door."""
    us = sorted({u0, u1, *(k for a, b, _ in profile for k in (a, b) if u0 < k < u1), *(hole[:2] if hole else ())})
    ys = sorted({y0, y1, *(h for _, _, h in profile if y0 < h < y1), *((COLUMN_H,) if y0 < COLUMN_H < y1 else ()), *((hole[2], hole[2] + .2) if hole else ())})
    for a, b in zip(us, us[1:]):
        for lo, hi in zip(ys, ys[1:]):
            if not (hole and hole[0] < (a + b) / 2 < hole[1] and hi <= hole[2] + .01):
                face.tile(mesh, a, b, lo, hi, 0, WALLING[0], level((a + b) / 2, hi))


def capital(mesh, x, z, neck, top, r, lod, evidence, reach, broken=None):
    """Corinthian capital whose corners reach only as far as those of the real ones (reach: share of the full width at the top).
    broken: height up to which it still stands."""
    own = Mesh()
    round_capital(own, 0, 0, neck, top, r, lod, CAPITAL, evidence)
    for v, n, c, f in zip(own.v, own.n, own.c, own.f):
        t = np.clip((v[:, 1] - neck) / (top - neck), 0, 1)
        s = 1 - (1 - reach) * t * t * (3 - 2 * t)
        level = evidence if broken is None else MEASURED if v[:, 1].max() <= broken else INFERRED
        mesh.add(np.c_[x + v[:, 0] * s, v[:, 1], z + v[:, 2] * s], n, f - f.min(), c[:, :3], level)


def column(mesh, i, j, lod):
    x, z, top = COLUMN_X[i], ROW_Z[j], STANDING.get((i, j), 0)
    neck = SHAFT_TOP + SETTLED.get((i, j), 0)
    shade_ = SHAFT_PALE if j == 0 else SHAFT             # the front row is paler today than the others
    near = lod == 0 and (j <= 3 and i >= 2)
    far = lod == 0 and (i, j) in ((7, 10), (7, 11), (6, 11))         # three at the back that still carry their capitals, seen past the right side
    sides = 24 if near else 20 if far else (14, 8)[lod]
    e = lambda y: MEASURED if y <= top + 1e-6 else INFERRED
    foot = e(1.0)
    mesh.box((x - PLINTH, 0, z - PLINTH), (x + PLINTH, PLINTH_H, z + PLINTH), CARVED, foot)
    base = [(0, .80), (.05, .84), (.15, .84), (.20, .78), (.24, .71), (.32, .69), (.36, .72), (.44, .73), (.48, .67), (.52, SHAFT_R0)]
    mesh.lathe(x, z, [(PLINTH_H + y, r) for y, r in (base if lod == 0 else base[::2] + base[-1:])], CARVED, foot, sides)
    y0 = PLINTH_H + .52
    size = lambda y: SHAFT_R0 - (SHAFT_R0 - SHAFT_R1) * ((y - y0) / (neck - y0)) ** 1.5
    cuts = sorted({y0, neck - .14, min(max(top, y0 + .02), neck - .14)})
    for a, b in zip(cuts, cuts[1:]):
        mesh.lathe(x, z, [(y, size(y)) for y in np.linspace(a, b, max(2, round((b - a) / (2.6, 5)[lod]) + 1))], shade_, e(b), sides)
    if near:
        for y in np.linspace(y0, neck - .14, 6)[1:-1]:      # five drums; the photographs show four to six
            mesh.lathe(x, z, [(y - .007, size(y) + .003), (y + .007, size(y) + .003)], DRUM_JOINT, e(y), sides)
    if 0 < top < neck - .2:                            # the broken end
        r = size(top)
        fan(mesh, [(x + r * math.cos(t), top, z + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 12, endpoint=False)], (0, 1, 0), shade_, MEASURED)
    mesh.lathe(x, z, [(neck - .14, SHAFT_R1), (neck - .10, .56), (neck - .03, .56), (neck, .52)], CARVED, e(SHAFT_TOP), sides)
    if lod == 0:
        capital(mesh, x, z, neck, COLUMN_H, SHAFT_R1, 0 if near or far else 1, e(COLUMN_H), .88)
    else:                                                   # seen from far away
        h = COLUMN_H - neck
        mesh.lathe(x, z, [(neck + h * t, SHAFT_R1 * k) for t, k in ((0, 1.08), (.36, 1.32), (.40, 1.12), (.62, 1.45), (.66, 1.2), (.86, 1.6))], CAPITAL, e(COLUMN_H), 12)
        slab(mesh, (x, z), SHAFT_R1 * 1.5, SHAFT_R1 * 1.5, neck + .86 * h, COLUMN_H, 0, CAPITAL, e(COLUMN_H))


def niche(mesh, face, c, lod, e, back=.45):
    """Arched wall niche with pilasters, sill and a shell in its head. The seven ribs of the shell are simplified."""
    r, n = NICHE_R, (12, 6)[lod]
    o = CROWN - SPRING
    arc = [(c + r * math.cos(t), SPRING + r * math.sin(t)) for t in np.linspace(math.pi, 0, n + 1)]
    edge = [(c - r, SILL)] + arc + [(c + r, SILL)]
    face.shape(mesh, edge, -back, WALLING[1], e)
    for (u0, y0), (u1, y1) in zip(edge, edge[1:]):
        p = [face.at(u0, y0, -back), face.at(u0, y0, .018), face.at(u1, y1, .018), face.at(u1, y1, -back)]
        mesh.quad(*(p if face.flip else p[::-1]), WALLING[1], e)
    p = [face.at(c - r, SILL, .018), face.at(c + r, SILL, .018), face.at(c + r, SILL, -back), face.at(c - r, SILL, -back)]
    mesh.quad(*(p[::-1] if face.flip else p), WALLING[1], e)
    for s in (-1, 1):                                       # masonry around the arch
        a, b = sorted((c + s * SURROUND, c + s * r))
        face.tile(mesh, a, b, SILL, SPRING, .018, WALLING[2], e)
        half = [(c + s * r * math.cos(t), SPRING + r * math.sin(t)) for t in np.linspace(0, math.pi / 2, n // 2 + 1)]
        face.shape(mesh, half + [(c, 6.40), (c + s * SURROUND, 6.40), (c + s * SURROUND, SPRING)], .018, WALLING[2], e)
        a, b = sorted((c + s * r, c + s * o))
        face.block(mesh, a, b, SILL, SPRING - .14, .07, CARVED, e)
        a, b = sorted((c + s * (r - .02), c + s * (o + .05)))
        face.block(mesh, a, b, SPRING - .14, SPRING, .12, CARVED, e)
    face.prism(mesh, ring((c, SPRING), r, o, 0, math.pi, n), 0, .08, CARVED, e)
    face.block(mesh, c - .92, c + .92, SILL - .22, SILL, .15, CARVED, e)
    if lod == 0:
        for k in range(7):
            t = math.pi * (k + .5) / 7
            d = np.array([math.cos(t), math.sin(t)])
            w = np.array([-d[1], d[0]]) * .07
            tip, root = V(c, SPRING, 0)[:2] + d * (r - .03), V(c, SPRING + .02, 0)[:2] + d * .08
            face.prism(mesh, [tuple(root), tuple(tip - w), tuple(tip + w)], -back, -back + .10, CARVED, e)


def pierced(mesh, face, u0, u1, niches, top, lod, level, seed, skip=None, seen=MEASURED):
    """Wall with a row of niches. skip: (from, to, height) of a doorway below them."""
    lo, hi = SILL - .22, 6.40
    if skip:
        a, b, h = skip
        ashlar(mesh, face, u0, a, 0, h, lod, WALLING, level, seed)
        ashlar(mesh, face, b, u1, 0, h, lod, WALLING, level, seed + 1)
        ashlar(mesh, face, u0, u1, h, lo, lod, WALLING, level, seed + 2)
    else:
        ashlar(mesh, face, u0, u1, 0, lo, lod, WALLING, level, seed)
    at = u0
    for c in sorted(niches):
        ashlar(mesh, face, at, c - SURROUND, lo, hi, lod, WALLING, level, seed + int(abs(c) * 7))
        e = min(level(c, 5.4), seen)
        face.tile(mesh, c - SURROUND, c + SURROUND, lo, SILL, .018, WALLING[0], e)
        for q0, q1, r0, r1 in ((-SURROUND, -SURROUND + .1, lo, hi), (SURROUND - .1, SURROUND, lo, hi), (-SURROUND, SURROUND, hi - .04, hi), (-SURROUND, SURROUND, lo, SILL)):
            face.tile(mesh, c + q0, c + q1, r0, r1, 0, JOINT, e)        # closes the slit behind the surround
        niche(mesh, face, c, lod, e)
        at = c + SURROUND
    ashlar(mesh, face, at, u1, lo, hi, lod, WALLING, level, seed + 5)
    ashlar(mesh, face, u0, u1, hi, top, lod, WALLING, level, seed + 6, .57)      # courses as high as in the photographs


def anta(mesh, sx, z0, z1, lod, cut):
    """Corner pilaster with moulded foot and Corinthian capital. Above cut only its front 0.6 m stands."""
    lost = z1 - .6                                          # behind this line the upper blocks have fallen
    pieces = lambda y: ((z0, z1, MEASURED),) if y <= cut else ((lost, z1, MEASURED), (z0, lost, INFERRED))
    a, b = sorted((sx * (CELLA_X + .06), sx * 8.08))
    for lo, hi, g in ((0, .22, .16), (.22, .40, .10), (.40, .52, .05)):
        mesh.box((a - g, lo, z0 - g * .5), (b + g, hi, z1 + g), CARVED, MEASURED)
    n = round((SHAFT_TOP - .52) / COURSE)
    for k in range(n):
        lo, hi = .52 + (SHAFT_TOP - .52) * k / n, .52 + (SHAFT_TOP - .52) * (k + 1) / n
        for q0, q1, e in pieces(hi):
            mesh.box((a, lo + .003, q0), (b, hi - .003, q1), WALLING[(k * 5 + (sx > 0)) % 4], e)
    h, cap = COLUMN_H - SHAFT_TOP, MEASURED
    for lo, hi, g in ((0, .06, .05), (.06, .62, .01), (.62, .84, .10), (.84, 1, .20)):
        for q0, q1, e in pieces(COLUMN_H):
            mesh.box((a - g, SHAFT_TOP + lo * h, q0 - g * (q0 == z0)), (b + g, SHAFT_TOP + hi * h, q1 + g * (q1 == z1)), CARVED, e)
    w, d = b - a, z1 - z0
    for tier, (up, tall, lean) in enumerate(((.06, .34, .10), (.27, .38, .17))):
        for o, out, side, run in (((sum((a, b)) / 2, z1), (0, 1), (1, 0), w), ((b, (z0 + z1) / 2), (1, 0), (0, -1), d), ((a, (z0 + z1) / 2), (-1, 0), (0, 1), d)):
            count = 5 - tier
            for k in range(count):
                q = (k + .5 - count / 2) * run / 5
                leaf(mesh, (o[0] + side[0] * q, SHAFT_TOP + up * h, o[1] + side[1] * q), (out[0], 0, out[1]), (side[0], 0, side[1]), run / 5 * .96, tall * h, lean, (3, 2)[lod], CARVED, cap if cut > COLUMN_H or o[1] + side[1] * q > lost else INFERRED)
    for px in (a, b):
        mesh.lathe(px, z1, [(SHAFT_TOP + h * t, r) for t, r in ((.60, .03), (.66, .14), (.75, .19), (.82, .14), (.86, .04))], CARVED, cap, (10, 6)[lod])


def cella(mesh, lod):
    top = COLUMN_H + ARCHITRAVE
    for s, profile in ((-1, SOUTH_OUT), (1, NORTH)):
        outer = Face((s * CELLA_X, 0, 0), (0, 0, 1), (s, 0, 0))
        door = SIDE_DOOR
        pierced(mesh, outer, CELLA_BACK + 1.7, ANTA_Z - 1.7, NICHE_Z, top, lod if s > 0 else 1, stands(profile), 30 + 10 * s, (door[0] - door[1], door[0] + door[1], door[2]) if s > 0 else None)
        Face((s * (CELLA_X - .05), 0, 0), (0, 0, 1), (-s, 0, 0)).tile(mesh, CELLA_BACK + 1.7, ANTA_Z - 1.7, INNER_CORNICE[0], top, 0, WALLING[0], HYPOTHETICAL)      # back of the top courses
        inner = Face((s * INNER_X, 0, 0), (0, 0, 1), (-s, 0, 0))
        level = stands(SOUTH_IN if s < 0 else NORTH)
        plain(mesh, inner, REAR_IN, FRONT_BACK, 0, INNER_CORNICE[0], level, SOUTH_IN if s < 0 else NORTH, (door[0] - door[1], door[0] + door[1], door[2]) if s > 0 else None)
        for k in range(7):                                  # flat pilasters
            z = -14.6 - 3.42 * k + .55
            if z - 1.2 > REAR_IN:
                for y0, y1 in zip((0, 3, 6), (3, 6, 9.0)):
                    inner.block(mesh, z - 1.25, z, y0, y1, .16, WALLING[2], level(z - .6, y1))
        spans = [(REAR_IN, FRONT_BACK, INFERRED)] if s > 0 else [(REAR_IN, -24.6, INFERRED), (-24.6, FRONT_BACK, MEASURED)]
        for a, b, e in spans:                               # inner cornice, still in place on the left wall
            for y0, y1, d in ((0, .42, .03), (.42, .72, .09), (.72, .86, .16), (.86, 1.12, .30)):
                inner.block(mesh, a, b, INNER_CORNICE[0] + y0, INNER_CORNICE[0] + y1, d, CARVED, e)
        ashlar(mesh, inner, REAR_IN, FRONT_BACK, INNER_CORNICE[1], top, 1, WALLING, lambda z, y: MEASURED if s < 0 and -21.4 <= z <= -13.3 and y < 12.4 else HYPOTHETICAL, 66 + s, .68)
        mid = s * 8.45
        for prof, x0, x1 in (((NORTH, INNER_X, CELLA_X),) if s > 0 else ((SOUTH_OUT[:-1], -CELLA_X, -8.4), (SOUTH_IN, -8.4, -INNER_X))):
            out = prof is not SOUTH_IN                      # the side with the niches
            piece = lambda a, b, y0, y1, d, x0=x0, x1=x1: ((x0 + .01 + (d if s < 0 else 0), y0, a), (x1 - .01 - (d if s > 0 else 0), y1, b))
            broken_top(mesh, prof[:-1] if s > 0 else prof, piece, NICHE_Z if out else ())
        anta(mesh, s, ANTA_Z - 1.7, ANTA_Z, lod, 9.7 if s < 0 else 12)
        anta_back(mesh, s, 5.8)
    # Frame of the side door on the right.
    c, half, h, frame, fh = SIDE_DOOR
    side = Face((CELLA_X, 0, 0), (0, 0, 1), (1, 0, 0))
    for q in (-1, 1):
        a, b = sorted((c + q * half, c + q * frame))
        side.block(mesh, a, b, 0, h, .08, CARVED, MEASURED)
        m = Face((0, 0, c + q * half), (1, 0, 0), (0, 0, -q))
        m.tile(mesh, INNER_X, CELLA_X, 0, h, 0, WALLING[1], MEASURED)
    side.block(mesh, c - frame, c + frame, h, fh, .10, CARVED, MEASURED)
    mesh.quad((INNER_X, h, c - half), (CELLA_X, h, c - half), (CELLA_X, h, c + half), (INNER_X, h, c + half), WALLING[1], MEASURED)
    # Back wall: little more than its line is left.
    low = lambda u, y: MEASURED if y <= (5.6 if u < -5.5 else 1.0) else (INFERRED if y <= COLUMN_H + .1 else HYPOTHETICAL)
    ashlar(mesh, Face((0, 0, CELLA_BACK), (1, 0, 0), (0, 0, -1)), -8.08, 8.08, 0, top, 1, WALLING, low, 71)
    plain(mesh, Face((0, 0, REAR_IN), (1, 0, 0), (0, 0, 1)), -INNER_X, INNER_X, 0, top, lambda u, y: INFERRED if y <= COLUMN_H + .1 else HYPOTHETICAL)
    # Front wall with the great door between two thick piers.
    face, rear = Face((0, 0, FRONT_Z), (1, 0, 0), (0, 0, 1)), Face((0, 0, FRONT_BACK), (1, 0, 0), (0, 0, -1))
    level = stands(FRONT)
    core = Face((0, 0, SKIN_BACK), (1, 0, 0), (0, 0, 1))
    for a, b, h in FRONT[:6]:                               # rough core, seen today where the face has fallen
        ashlar(mesh, core, max(a, -8.08), b, 0, h, 1, WALLING, lambda u, y: MEASURED, 86, .57)
    for s in (-1, 1):
        a, b = sorted((s * DOOR, s * 8.08))
        pierced(mesh, face, a, b, (s * 7.25,), top, lod, stands(SKIN) if s < 0 else level, 80 + s, seen=MEASURED if s < 0 else INFERRED)
        if s > 0:                                           # the niche here is a guess, the wall is not: solid behind it
            face.tile(mesh, 7.25 - SURROUND - .3, 8.08, SILL - .22, 6.7, -.47, WALLING[0], MEASURED)
        a, b = sorted((s * DOOR, s * INNER_X))
        plain(mesh, rear, a, b, 0, top, level, FRONT)
        jamb = Face((s * DOOR, 0, 0), (0, 0, 1), (-s, 0, 0))
        for u0, u1, h in ((FRONT_BACK, SKIN_BACK, FRONT[5][2] if s < 0 else FRONT[6][2]), (SKIN_BACK, FRONT_Z, SKIN[5][2] if s < 0 else FRONT[6][2])):     # stands as high as the wall beside it
            ashlar(mesh, jamb, u0, u1, 0, h, 1, WALLING, lambda u, y: MEASURED, 90 + s, .57)
            ashlar(mesh, jamb, u0, u1, h, DOOR_H, 1, WALLING, lambda u, y: INFERRED, 92 + s)
        for d, wide in ((.12, .60), (.22, .24)):
            face.block(mesh, *sorted((s * DOOR, s * (DOOR + wide))), 0, DOOR_H + wide, d, CARVED, HYPOTHETICAL)
        leaf_at = Face((0, 0, FRONT_Z - .8), (1, 0, 0), (0, 0, 1))
        u0, u1 = sorted((s * .02, s * DOOR))
        leaf_at.block(mesh, u0, u1, .04, DOOR_H, .12, WOOD, HYPOTHETICAL)
        for y in (.6, 3.2, 5.8):
            leaf_at.block(mesh, u0 + .3, u1 - .3, y, y + 2.2, .18, WOOD, HYPOTHETICAL, .12)
        part = [p for p in FRONT if p[0] * s > 0]
        edge = SKIN_BACK + .02 if s < 0 else FRONT_Z            # on the left the core only, then the face before it
        broken_top(mesh, part, lambda a, b, y0, y1, d: ((a, y0, FRONT_BACK + .01), (b, y1, edge - .01 - d)), (s * 7.25,) if s > 0 else (), .30 if s > 0 else .6)
        if s < 0:
            broken_top(mesh, SKIN, lambda a, b, y0, y1, d: ((a, y0, SKIN_BACK + .01), (b, y1, FRONT_Z - .01 - d)), (s * 7.25,), .6)
            for (_, x, h), g in zip(SKIN, [p[2] for p in SKIN[1:]]):      # broken ends of its rows
                Face((x - .015, 0, 0), (0, 0, 1), (1, 0, 0)).tile(mesh, SKIN_BACK, FRONT_Z, g, h, 0, WALLING[1], MEASURED)
    mesh.box((-DOOR, DOOR_H, FRONT_BACK), (DOOR, top, FRONT_Z), WALLING[0], HYPOTHETICAL)
    face.block(mesh, -DOOR, DOOR, DOOR_H, DOOR_H + .6, .12, CARVED, HYPOTHETICAL)
    face.block(mesh, -DOOR - .9, DOOR + .9, DOOR_H + .75, DOOR_H + 1.15, .5, CARVED, HYPOTHETICAL)


def anta_back(mesh, s, top):
    a, b = sorted((s * (CELLA_X + .06), s * 8.08))
    n = round(COLUMN_H / COURSE)
    for k in range(n):
        lo, hi = COLUMN_H * k / n, COLUMN_H * (k + 1) / n
        mesh.box((a, lo + .003, CELLA_BACK - .06), (b, hi - .003, CELLA_BACK + 1.72), WALLING[(k * 3 + (s > 0)) % 4], MEASURED if hi <= top + .1 else INFERRED)


CROWNING = (((0, .02), (.12, .06), (.40, .13), (.42, .22), (.58, .25), (.60, .34), (ARCHITRAVE, .36)), ((0, .04), (FRIEZE, .04)),
            ((0, .06), (.12, .14), (.14, .26), (.30, .26), (.32, .62), (.52, .66), (CORNICE, .86)))


def beams(mesh, lod):
    """Entablature on the columns. Its three layers are certain for this kind of temple; every size is a guess."""
    x, z0, z1, r = COLUMN_X[-1], ROW_Z[0], ROW_Z[-1], SHAFT_R1
    path = [(0, z1 - r), (-x - r, z1 - r), (-x - r, z0 + r), (x + r, z0 + r), (x + r, z1 - r), (0, z1 - r)]
    y = COLUMN_H
    for part in CROWNING:
        sweep(mesh, path, [(o, y + h) for h, o in (part if lod == 0 else part[::3] + part[-1:])], CARVED, HYPOTHETICAL, caps=False, close=True)
        y += part[-1][0]
    # Underside of the beams, and the flat ceiling of the walk inside them.
    for a, b, c, d in ((-x - r - .02, x + r + .02, z0 - r, z0 + r + .02), (-x - r - .02, x + r + .02, z1 - r - .02, z1 + r), (-x - r - .02, -x + r, z1 + r, z0 - r), (x - r, x + r + .02, z1 + r, z0 - r)):
        mesh.quad((a, COLUMN_H, c), (b, COLUMN_H, c), (b, COLUMN_H, d), (a, COLUMN_H, d), STONE, HYPOTHETICAL)
    c = COLUMN_H + ARCHITRAVE
    for a, b, d in ((V(-x + r, 0, z0 - r), V(x - r, 0, z0 - r), (0, 0, -1)), (V(-x + r, 0, z1 + r), V(x - r, 0, z1 + r), (0, 0, 1)), (V(-x + r, 0, z1 + r), V(-x + r, 0, z0 - r), (1, 0, 0)), (V(x - r, 0, z1 + r), V(x - r, 0, z0 - r), (-1, 0, 0))):
        run = np.linalg.norm(b - a)
        Face(a, (b - a) / run, d).tile(mesh, 0, run, COLUMN_H, c, 0, STONE, HYPOTHETICAL)
    mesh.box((-x + r, c, z1 + r), (x - r, c + .15, z0 - r), WOOD, HYPOTHETICAL)


def roof(mesh, lod):
    x, r = COLUMN_X[-1], SHAFT_R1
    front, back = ROW_Z[0] + r, ROW_Z[-1] - r
    base, half = COLUMN_H + ARCHITRAVE + FRIEZE + CORNICE, x + r
    reach = half + .86
    line = lambda u: base + SLOPE * (reach - abs(u))
    for z, s in ((front, 1), (back, -1)):
        prism(mesh, [(-half, base - .02), (half, base - .02), (half, line(half)), (0, line(0)), (-half, line(half))], (0, 0, z), (1, 0, 0), (0, 0, s), -.5, -.15, STONE, HYPOTHETICAL)
        for q in (-1, 1):
            for lo, hi, g in ((-.02, .18, .14), (.18, .34, .60), (.34, .60, .84)):
                prism(mesh, [(q * reach, line(reach) + lo), (0, line(0) + lo), (0, line(0) + hi), (q * reach, line(reach) + hi)], (0, 0, z), (1, 0, 0), (0, 0, s), -.5, g, CARVED, HYPOTHETICAL)
    for z, s in ((front, 1), (back, -1)):                       # moulded frame of the gable field
        inner = lambda u, d: line(u) - d
        for q in (-1, 1):
            tip = reach - .5 / SLOPE
            prism(mesh, [(q * half * .99, base), (q * half * .99, inner(half * .99, 0)), (0, inner(0, 0)), (0, inner(0, .5)), (q * tip, base)], (0, 0, z), (1, 0, 0), (0, 0, s), -.2, -.05, CARVED, HYPOTHETICAL)
        mesh.box(*map(tuple, np.sort([(-half + 1.2, base, z - s * .05), (half - 1.2, base + .22, z - s * .2)], axis=0)), CARVED, HYPOTHETICAL)
    if not lod:                                             # dentils: under the cornice and up the gable
        y = COLUMN_H + ARCHITRAVE + FRIEZE + .13
        for u in np.arange(-half + .1, half, .42):
            mesh.box((u - .10, y, front + .10), (u + .10, y + .17, front + .44), CARVED, HYPOTHETICAL)
            t = line(u)
            prism(mesh, [(u - .10, line(u - .10) + .17), (u + .10, line(u + .10) + .17), (u + .10, line(u + .10) + .02), (u - .10, line(u - .10) + .02)], (0, 0, front), (1, 0, 0), (0, 0, 1), .10, .42, CARVED, HYPOTHETICAL)
        for z in np.arange(back + .1, front, .42):
            mesh.box((half + .10, y, z - .10), (half + .44, y + .17, z + .10), CARVED, HYPOTHETICAL)
    z0, z1 = back + .4, front - .4
    top = line(0) + .50
    for q in (-1, 1):
        a, b = sorted((q * (reach - .35), q * reach))
        mesh.box((a, base - .02, z0 - .1), (b, line(reach) + .49, z1 + .1), CARVED, HYPOTHETICAL)      # gutter along the eave
        eave = [(q * reach, line(reach) + .50, z1), (q * reach, line(reach) + .50, z0), (0, top, z0), (0, top, z1)]
        roof_face(mesh, eave if q > 0 else [eave[1], eave[0], eave[3], eave[2]], lod, color=TILE, under=WOOD, spacing=.8)
    mesh.box((-.16, top - .05, z0), (.16, top + .12, z1), TILE, HYPOTHETICAL)


CAP = ((-.56, -.02), (-.56, .02), (-.50, .08), (-.42, .10), (-.30, .16), (-.20, .32), (-.16, .42), (0, .45), (0, -.02))
FOOT = ((GROUND, -.02), (GROUND, .42), (-2.42, .42), (-2.38, .34), (-2.28, .30), (-2.16, .12), (-2.08, .03), (-2.08, -.02))


def podium(mesh, lod):
    x, back = PODIUM_X, PODIUM_BACK
    # Fine mouldings on the sides and the back; the right side and the back can be seen today, the left is buried.
    for path, e in (([(x, 0), (x, NORTH_SEEN)], MEASURED), ([(x, NORTH_SEEN), (x, back), (0, back)], INFERRED), ([(0, back), (-x, back), (-x, back + 6)], MEASURED), ([(-x, back + 6), (-x, 0)], INFERRED)):
        for profile in (CAP, FOOT):
            sweep(mesh, path, [(o, y) for y, o in (profile if lod == 0 else profile[:2] + profile[4::2] + profile[-1:])], CARVED, e, caps=lod == 0)
    ashlar(mesh, Face((x, 0, 0), (0, 0, 1), (1, 0, 0)), back, 0, -2.08, -.56, lod, PODIUM, lambda u, y: MEASURED if u > NORTH_SEEN else INFERRED, 101, .5)
    ashlar(mesh, Face((0, 0, back), (1, 0, 0), (0, 0, -1)), -x, x, -2.08, -.56, 1, PODIUM, lambda u, y: MEASURED if u < 0 else INFERRED, 103, .5)
    ashlar(mesh, Face((-x, 0, 0), (0, 0, 1), (-1, 0, 0)), back, 0, -2.08, -.56, 1, PODIUM, lambda u, y: MEASURED if u < back + 6 else INFERRED, 105, .5)
    # The front has rough blocks, because the lost stairway stood against it, under one smooth course.
    front = Face((0, 0, -.12), (1, 0, 0), (0, 0, 1))
    ashlar(mesh, front, -x, x, GROUND, -.53, lod, PODIUM, lambda u, y: MEASURED if u > -4.5 and y > np.interp(u, *zip(*FRONT_FOOT)) + .1 else INFERRED, 107, .5, rough=True)
    for a, b, e in ((-x - .45, -4.3, INFERRED), (-4.3, x + .45, MEASURED)):
        mesh.box((a, -.53, -.40), (b, 0, 0), CARVED, e)
    o = .45
    walk = lambda u, z: MEASURED if (z < ANTA_Z and NORTH_SEEN < z and u > 8) or (z > ANTA_Z and u > -4.3) else INFERRED     # stone or earth lies there today
    for x0, x1, z0, z1 in ((-x - o, x + o, ANTA_Z, -.40), (-x - o, -8.08, back - o, ANTA_Z), (8.08, x + o, back - o, ANTA_Z), (-8.08, 8.08, back - o, CELLA_BACK)):
        nx, nz = max(1, round((x1 - x0) / 2.4)), max(1, round((z1 - z0) / 2.4))
        for i in range(nx):
            for j in range(nz):
                a, b, c, d = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx, z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz
                mesh.quad((a, -.004, d), (b, -.004, d), (b, -.004, c), (a, -.004, c), PAVING, walk((a + b) / 2, (c + d) / 2))
    slabs(mesh, -8.08, 8.08, REAR_IN, ANTA_Z, lod)


def slabs(mesh, x0, x1, z0, z1, lod):
    """Floor of the room. That it was paved is likely, the pattern and size of its slabs are a guess."""
    if lod:
        mesh.quad((x0, -.004, z1), (x1, -.004, z1), (x1, -.004, z0), (x0, -.004, z0), SLAB[0], HYPOTHETICAL)
        return
    mesh.quad((x0, -.012, z1), (x1, -.012, z1), (x1, -.012, z0), (x0, -.012, z0), SEAM, HYPOTHETICAL)
    rows = round((z1 - z0) / .9)
    rng = np.random.default_rng(5)
    for j in range(rows):
        c, d, u = z0 + (z1 - z0) * j / rows, z0 + (z1 - z0) * (j + 1) / rows, x0
        while u < x1 - .01:
            v = u + rng.uniform(.9, 1.6) if u > x0 else u + rng.uniform(.5, 1.4)
            v = x1 if x1 - v < .5 else v
            mesh.quad((u + .008, -.004, d - .008), (v - .008, -.004, d - .008), (v - .008, -.004, c + .008), (u + .008, -.004, c + .008), SLAB[rng.integers(2)], HYPOTHETICAL)
            u = v


def stairs(mesh):
    """From the lower terrace to the podium. Width: as the temple. Steps, landings and length are guesses."""
    x, y, z, line = PODIUM_X, 0.0, 0.0, [(0.0, 0.0)]
    for k, count in enumerate(FLIGHTS):
        for i in range(count):
            line.append((z, y - RISER))
            y -= RISER
            z += LANDING if i == count - 1 and k < 2 else TREAD
            line.append((z, y))
    line = line[:-1]
    for (za, ya), (zb, yb) in zip(line, line[1:]):
        mesh.quad((-x, yb, zb), (x, yb, zb), (x, ya, za), (-x, ya, za), CARVED, HYPOTHETICAL)
    for s in (-1, 1):
        fan(mesh, [(s * x, yy, zz) for zz, yy in [*line, (0, LOWER)]], (s, 0, 0), PODIUM[0], HYPOTHETICAL)
    mesh.box((-x, LOWER, -1.4), (x, GROUND + .02, 0), PODIUM[0], HYPOTHETICAL)      # the foot of the podium behind it, down to the lower terrace; on site it is inside the hill
    return line[-1][0]


def stage(mesh):
    """Platform for the statue across the back of the room, and what divided the room in three."""
    x = INNER_X
    mesh.box((-x, 0, REAR_IN), (x, STAGE_H - .22, STAGE_Z), WALLING[0], HYPOTHETICAL)
    mesh.box((-x, STAGE_H - .22, REAR_IN), (x, STAGE_H, STAGE_Z + .12), CARVED, HYPOTHETICAL)
    n = 8
    for i in range(n):
        mesh.box((-1.6, 0, STAGE_Z), (1.6, STAGE_H * (n - i) / n - .01, STAGE_Z + .12 + .32 * (i + 1)), CARVED, HYPOTHETICAL)
    for z in SPURS:
        for s in (-1, 1):
            a, b = sorted((s * x, s * (x - 2.0)))
            mesh.box((a, 0, z - .45), (b, 8.0, z + .45), WALLING[0], HYPOTHETICAL)
            mesh.box((a - .08 * (s > 0), 8.0, z - .55), (b + .08 * (s < 0), 8.4, z + .55), CARVED, HYPOTHETICAL)


def build(lod):
    mesh = Mesh()
    for i, j in PLACES:
        column(mesh, i, j, lod)
    cella(mesh, lod)
    beams(mesh, lod)
    roof(mesh, lod)
    stairs(mesh)
    stage(mesh)
    podium(mesh, lod)
    # The hill under the podium. It is never drawn on site, but hides what lies below ground for visitors on the lower terrace.
    mesh.box((-14.2, -12, PODIUM_BACK - .8), (14.2, GROUND - .02, .2), PAVING, PLATFORM)
    mesh.box((-14.2, -12, -.1), (12.9, -2.1, .5), PAVING, PLATFORM)
    # Ground for viewers only: level round the podium, then down the slope under the stairway to the lower terrace.
    mesh.quad((-26, GROUND, 0), (26, GROUND, 0), (26, GROUND, -50), (-26, GROUND, -50), PAVING, CONTEXT)
    mesh.quad((-26, LOWER, 24), (26, LOWER, 24), (26, GROUND, 0), (-26, GROUND, 0), PAVING, CONTEXT)
    mesh.quad((-26, LOWER, 56), (26, LOWER, 56), (26, LOWER, 24), (-26, LOWER, 24), PAVING, CONTEXT)
    return shade(mesh, (4.0, 9.0)[lod], ROUGHNESS)


def check(v, n, c, f):
    assert np.isfinite(v).all() and f.max() < len(v)
    tri = v[f]
    face = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    flipped = (np.einsum('ij,ij->i', face, n[f].mean(1)) < 0) & (np.linalg.norm(face, axis=1) > 1e-7)
    assert flipped.mean() < .002, f'{flipped.sum()} triangles face the wrong way'
    solid = v[c[:, 3] == MEASURED]
    for (i, j), top in STANDING.items():                    # what stands today must stay where it was measured
        near = solid[(np.hypot(solid[:, 0] - COLUMN_X[i], solid[:, 2] - ROW_Z[j]) < .92) & (solid[:, 1] > .4)]
        assert abs((near[:, 0].min() + near[:, 0].max()) / 2 - COLUMN_X[i]) < .08 and abs(near[:, 1].max() - top) < .25, (i, j, near[:, 1].max())


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(1) as pool:
        lods = list(pool.map(build, (0, 1)))
    for item in lods:
        check(*item[:4])
    write_glb(OUT / 'model.glb', lods, {
        'license': 'Original geometry for TouRathi, from published measurements and openly licensed photographs',
        'evidence': 'COLOR_0 alpha: 255 measured, 170 inferred, 85 hypothetical, 40 surviving platform, 0 viewer-only ground',
        'detail': 'TEXCOORD_0: x ambient occlusion, y roughness'}, 'Temple of Zeus', 'build_jerash_temple_of_zeus.py')
    print('model.glb', (OUT / 'model.glb').stat().st_size, 'bytes; triangles', [len(x[3]) for x in lods], 'vertices', [len(x[0]) for x in lods])
