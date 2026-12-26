"""Build assets/ar/amman-qasr-mushatta/model.glb: the north wing of Qasr al-Mushatta (gate of three arches, hall, throne room).

Plan and details: B. Schulz 1904 (Jahrbuch der Koeniglich Preussischen Kunstsammlungen 25, plates I-VII). Heights of the
arches as they were put up again in 2009-2014: measured on visitors' photographs of 2026.
Numbers and sources: docs/ar/research/amman-qasr-mushatta.md
Usage: python tools/ar/build_amman_qasr_mushatta.py
"""
import math
from pathlib import Path

import numpy as np

from church import round_steps, planks, HYPOTHETICAL, INFERRED, JOINTS, MEASURED, Face, Mesh, apse, box, column, east, finish, floor, grid, hole, north, save, solid, south, turned, west
from qaa import paving, stones
from solids import leaf, patch

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'amman-qasr-mushatta'

# 0 is the middle of the central opening, on the front of the gate, at the floor of the hall. +X east, +Z towards the court.
HALL, LONG, FRONT_THICK, REAR_THICK = 8.70, 23.05, 1.24, 1.30
REAR = -FRONT_THICK - LONG                                     # hall side of the rear wall
ROOM = REAR - REAR_THICK                                       # south side of the throne room
HALF, APSE_R, APSE_DEEP = 4.90, 2.53, 3.75
MIDDLE = ROOM - HALF
GROUND = -.25
IMPOST, IMPOST_LOW, CAP_LOW = 5.18, 4.76, 4.05
GATE = ((-6.43, 1.68, 7.42, 8.045), (0, 3.44, 9.56, 10.21), (6.54, 1.68, 7.42, 8.045))   # middle, radius, top of the opening and of the moulding
GATE_BLOCK, GATE_TOP = (-10.36, 10.42), 11.67
PIERS = ((-8.79, -8.24), (-4.87, -3.44), (3.43, 4.86), (8.33, 8.98))
SLIM = ({'e': .5}, {'e': .35}, {'w': .35}, {'w': .5})          # the feet stand out less towards the openings
QUOIN = 3.78                                                   # squared stone beside the outer piers, up to this height
ROSETTES, ROSE_Y = (-8.50, -6.50, -4.47, 4.53, 6.57, 8.55), 9.26
FRAME, FRAME_LOW, FRAME_HIGH = 9.15, 10.62, 11.12
REAR_BLOCK, REAR_TOP, REAR_CROWN = (-5.13, 5.00), 11.04, 9.50
WING, WING_BACK = 30.0, -44.4
ROW, COLUMNS, COLUMN_R = 4.15, tuple(REAR + 3.99 + 3.73 * i for i in range(5)), .245
CAPITAL, UPPER = 4.89, 5.15
SIDE_DOOR, DOOR_WIDE = REAR + 2.75, 1.57
THRONE_DOOR = (3.58, 4.64)
DADO = 1.40
# What stands today: (position along the wall, height), measured on the photographs.
WEST_FRONT = ((-30.0, 5.16), (-25.0, 5.16), (-24.3, 5.53), (-21.2, 5.58), (-19.7, 6.89), (-14.6, 6.91), (-12.7, 8.14), (-11.0, 8.14), (-10.36, 8.40), (-8.0, 8.40))
EAST_FRONT = ((8.0, 8.45), (10.47, 8.45), (11.2, 8.14), (12.9, 8.14), (14.5, 6.86), (21.9, 6.76), (22.4, 5.50), (24.7, 3.75), (30.0, 3.75))


def stairs(line, high=.24):
    """A broken wall end goes down in steps of three rows of bricks, not along a smooth slope."""
    out = [line[0]]
    for (a, p), (b, q) in zip(line, line[1:]):
        n = round(abs(q - p) / high)
        if n > 1 and abs(q - p) > .25 * (b - a):
            for i in range(n):
                y = p + (q - p) * (i + (1 if q > p else 0)) / n
                out += [(a + (b - a) * i / n + .003, y), (a + (b - a) * (i + 1) / n, y)]
        out.append((b + (.003 if n > 1 else 0), q))
    return tuple(out)


WEST_FRONT, EAST_FRONT = stairs(WEST_FRONT), stairs(EAST_FRONT)
REAR_WEST, REAR_EAST = ((-8.7, 7.4), (-7.0, 7.4), (-6.5, 8.05), (-5.0, 8.05)), ((4.9, 8.23), (5.4, 8.23), (6.4, 7.49), (8.7, 7.49))
SIDE_WEST, SIDE_EAST = ((REAR, 6.9), (-9.2, 7.1), (-1.0, 7.3)), ((REAR, 7.0), (-9.8, 7.43), (-6.8, 7.36), (-3.9, 7.33), (-3.7, 7.88), (-1.0, 7.88))
THRONE = 7.0
# Lower edge of the bricks laid in 2009-2014 (darker red), read from the same photograph laid flat on each wall.
NEW_WEST = ((REAR, 4.9), (-20.5, 4.9), (-9.3, 6.75), (-8.0, 6.75), (-7.8, 6.2), (-6.4, 6.3), (-5.2, 6.85), (-3.0, 6.9), (-2.4, 6.3), (-1.24, 6.0))
NEW_EAST = ((REAR, 5.2), (-10.2, 6.55), (-7.0, 6.3), (-4.6, 6.35), (-3.6, 6.2), (-2.6, 5.6), (-2.0, 4.8), (-1.24, 4.3))
NEW_REAR_WEST, NEW_REAR_EAST = ((-8.7, 5.9), (-5.13, 6.0)), ((5.0, 5.75), (8.7, 5.85))
NEW_THRONE = 6.4
# The same line on the front, on photographs 52 (left) and 161 (right) laid flat on the wall; about 0.2 m either way.
NEW_FRONT_WEST = ((-30.0, 3.95), (-26.0, 4.0), (-22.0, 4.1), (-20.0, 4.1), (-18.0, 3.9), (-16.0, 3.6), (-14.0, 3.35), (-10.36, 3.2))
NEW_FRONT_EAST = ((10.42, 3.25), (17.0, 3.2), (20.0, 2.7), (24.0, 2.4), (26.0, 2.0), (30.0, 1.45))
SILL_STONE = 4.85                                              # pale block above the new bricks beside the outer piers, up to the impost
# --- Reconstruction by Schulz, not certain. ---
WING_TOP, BEAMS, ROOF, SPRING, APSE_SPRING = 8.30, 9.90, 10.70, 7.50, 7.20
DRUM, DOME_OUT, DRUM_OUT = 12.40, 5.45, 6.35

# Colours compared with sunlit and shaded parts of the photograph of 3 June 2026.
LIMESTONE, CARVED, BRICK, FLOOR, MARBLE, TIMBER, ROOFING, DARK, PLASTER = (255, 188, 116), (250, 174, 102), (255, 160, 96), (255, 200, 136), (252, 212, 160), (150, 94, 54), (240, 196, 136), (62, 40, 26), (255, 212, 156)
JOINTS[LIMESTONE] = (204, 142, 80)
PALE, OLD, PIER, FOOT, REAR_PALE = (255, 226, 178), (206, 142, 84), (240, 172, 104), (200, 144, 92), (236, 190, 144)
RED = (226, 122, 80)                                  # new bricks
DEEP = (150, 108, 74)                                 # drilled ground between the vines
ROUGHNESS = {PALE: .84, OLD: .88, PIER: .88, FOOT: .9, REAR_PALE: .85, LIMESTONE: .86, CARVED: .84, DEEP: .95, RED: .92, BRICK: .92, FLOOR: .92, MARBLE: .55, TIMBER: .8, ROOFING: .95, DARK: .95, PLASTER: .9, JOINTS[LIMESTONE]: .92}


# Colour of every arch stone from west to east, sampled in the same photograph: p pale, o old and dark, m between. The first and last are the straight feet.
VOUSSOIRS = ('omoooomoommmmmmppmoooommmmmmpm', 'mpmpoppoommmmmmpppoppopmmmooom', 'oppmmmmmmmmmmmmmmpmomommoooppm')
# Stones of another colour in the gate and in the rear wall: left, right, bottom, top, measured in the same photograph.
GATE_PALE = ((-8.21, -6.7, 10.24, 10.62), (-5.73, -4.93, 10.24, 10.62), (-3.88, 2.55, 10.24, 10.62), (-8.03, -6.23, 9.68, 10.2), (-4.29, -3.67, 9.69, 10.21), (-7.28, -6.28, 8.41, 8.78), (-3.88, -3.19, 8.8, 9.21), (3.46, 8.72, 10.27, 10.62), (5.55, 6.15, 9.75, 10.24), (7.02, 8.21, 9.78, 10.24), (5.09, 5.75, 8.84, 9.26), (7.28, 8.01, 8.86, 9.29))
REAR_OLD = ((-4.75, -3.78, 9.95, 10.4), (-3.3, -2.47, 9.95, 10.36), (-4.55, -2.64, 9.42, 9.91), (-2.0, -1.43, 10.4, 10.76), (0.77, 1.25, 10.45, 10.76), (1.56, 2.39, 9.91, 10.36), (3.08, 4.21, 9.33, 9.91), (3.28, 4.72, 8.76, 9.29), (3.79, 4.74, 7.92, 8.4), (4.12, 4.98, 7.36, 7.88), (-3.96, -2.92, 8.62, 9.02), (-4.73, -3.99, 8.1, 8.67), (-5.09, -4.14, 7.36, 7.84), (-5.1, -4.59, 6.5, 6.84))


def tint(name, n):
    """Colours of the n pieces of an arch."""
    return [{'p': PALE, 'o': OLD, 'm': CARVED}[name[min(len(name) - 1, int((i + .5) * len(name) / n))]] for i in range(n)]


def brick(mesh, face, a, b, top, thick, lod, stands, rest=HYPOTHETICAL, holes=(), base=0.0, inside=True):
    """Wall with a stone foot and bricks above it. The rows of stones and bricks are drawn by the app's shader."""
    low = sorted((h for h in holes if h['y0'] < DADO), key=lambda h: h['a'])
    edges = [a, *(h[k] for h in low for k in 'ab'), b]
    for p, q in zip(edges[::2], edges[1::2]):
        solid(mesh, face, p, q, base, DADO, thick, FOOT, (), DADO, ends=bool(low), lod=lod, inside=inside, cap=False)
    for h in low:
        if h['y0'] > base:
            solid(mesh, face, h['a'], h['b'], base, h['y0'], thick, FOOT, (), h['y0'], lod=lod, inside=inside)
    cut = [dict(h, y0=max(h['y0'], DADO)) for h in holes if h['y1'] > DADO]
    solid(mesh, face, a, b, DADO, top, thick, BRICK, cut, stands, rest, lod=lod, inside=inside)


def renewed(mesh, face, low, stands, rest=HYPOTHETICAL):
    """The part of a standing wall that was laid new in 2009-2014, between the line low and the top of the wall.
    In the finished building a skin of the old bricks lies over it (rest), so the repair shows only in the found state."""
    line = lambda way, u: float(np.interp(u, *zip(*way)))
    marks = sorted({u for u, _ in low} | {u for u, _ in stands if low[0][0] < u < low[-1][0]})
    for a, b in zip(marks, marks[1:]):
        p, q = [(line(low, u), max(line(low, u), line(stands, u))) for u in (a, b)]
        if max(p[1] - p[0], q[1] - q[0]) > .05:
            for d, color, e in ((.006, RED, MEASURED), (.014, BRICK, rest)):
                face.quad(mesh, ((a, p[0], d), (b, q[0], d), (b, q[1], d), (a, p[1], d)), color, e)


def moulding(mesh, face, path, color, evidence, wide=.62, proud=.13):
    """Band of a round and a hollow profile along a line on the wall. The line is its inner edge; it grows to the left of the way."""
    p = np.asarray(path, float)
    step = np.diff(p, axis=0)
    step /= np.linalg.norm(step, axis=1, keepdims=True)
    side = np.stack([-step[:, 1], step[:, 0]], 1)
    out = np.empty_like(p)
    out[0], out[-1] = side[0], side[-1]
    for i in range(1, len(p) - 1):
        out[i] = (side[i - 1] + side[i]) / (1 + side[i - 1] @ side[i])
    profile = ((0, 0), (0, .45), (.10, .80), (.28, .80), (.40, .45), (.50, .50), (.86, 1.0), (1, 1.0), (1, 0))
    for (r0, d0), (r1, d1) in zip(profile, profile[1:]):
        for i in range(len(p) - 1):
            at = lambda j, r, d: (*(p[j] + out[j] * r * wide), d * proud)
            face.quad(mesh, (at(i, r0, d0), at(i + 1, r0, d0), at(i + 1, r1, d1), at(i, r1, d1)), color[i] if isinstance(color, list) else color, evidence)


def arch(c, r, top, lod, foot=IMPOST):
    """Line over an opening from right to left: straight feet and half a circle."""
    n = (28, 12)[lod]
    return [(c + r, foot), *[(c + r * math.cos(math.pi * i / n), top - r + r * math.sin(math.pi * i / n)) for i in range(n + 1)], (c - r, foot)][::-1]


def pier(mesh, x0, x1, z0, z1, lod, sides, base=GROUND, vines=False, slim={}, lip={}):
    """Stone pier with a moulded foot, a capital of two rows of leaves and a plain block. sides: which sides can be seen.
    slim: share of the foot's width on a side; lip: how far the block on top stands out on a side."""
    def part(g, a, b, color, on={}):
        out = lambda k: 0 if k not in sides else on.get(k, g)
        p, q, r, s = x0 - out('w'), x1 + out('e'), z0 - out('n'), z1 + out('s')
        box(mesh, p, q, a, b, r, s, color, MEASURED)
    for g, a, b in ((.16, base, .34), (.14, .34, .47), (.07, .47, .56), (.10, .56, .68), (.04, .68, .77)):
        part(g, a, b, OLD, {k: g * t for k, t in slim.items()})
    rows = 7
    for k in range(rows):
        part(0, .77 + (CAP_LOW - .77) * k / rows, .77 + (CAP_LOW - .77) * (k + 1) / rows, PIER)
    part(.04, CAP_LOW, CAP_LOW + .06, OLD)
    if vines:                                               # block that widens upwards, covered with vine scrolls
        w, d = x1 - x0, z1 - z0
        low, high = CAP_LOW + .06, IMPOST_LOW
        for origin, out, run, wide in (((x0, z1), (0, 1), (1, 0), w), ((x1, z0), (0, -1), (-1, 0), w), ((x0, z0), (-1, 0), (0, 1), d), ((x1, z1), (1, 0), (0, -1), d)):
            def at(a, b, g, origin=origin, out=out, run=run, wide=wide):
                grow = .03 + .15 * math.sin(math.pi / 2 * b) ** 1.5
                u = -grow + (wide + 2 * grow) * a
                return (origin[0] + run[0] * u + out[0] * (grow + g), low + (high - low) * b, origin[1] + run[1] * u + out[1] * (grow + g))
            hidden = out[0] * x0 > 0 or out == (0, -1)          # the side in the wall, and the one towards the throne room
            relief(mesh, at, lambda a, b, wide=wide: 0.0 if min(a, 1 - a, 1 - b) < .001 else .05 * lace(a * wide, b * (high - low), high - low, wide / max(1, round(wide / .29))),
                   round(wide / (.16 if lod else .05 if hidden else .029)), 4 if lod else 13 if hidden else 20, CARVED, MEASURED, DEEP, .014)
        part(.18, IMPOST_LOW - .001, IMPOST_LOW, CARVED)
        part(.10, IMPOST_LOW, IMPOST, PALE)
        return
    part(.02, CAP_LOW + .06, 4.62, OLD)
    for name, origin, out, run, wide in (('s', ((x0 + x1) / 2, z1), (0, 1), (1, 0), x1 - x0), ('n', ((x0 + x1) / 2, z0), (0, -1), (-1, 0), x1 - x0),
                                         ('w', (x0, (z0 + z1) / 2), (-1, 0), (0, 1), z1 - z0), ('e', (x1, (z0 + z1) / 2), (1, 0), (0, -1), z1 - z0)):
        if name not in sides:
            continue
        for tier in range(2):
            count = max(2, round(wide / .24)) - tier
            for j in range(count):
                a = (j + .5 - count / 2) * wide / (count + tier)
                leaf(mesh, (origin[0] + run[0] * a, CAP_LOW + .07 + .24 * tier, origin[1] + run[1] * a), (out[0], 0, out[1]), (run[0], 0, run[1]),
                     wide / (count + tier) * .95, .32, .10 + .04 * tier, (3, 2)[lod], OLD, MEASURED)
    part(.12, 4.62, IMPOST_LOW, OLD, lip)
    part(.10, IMPOST_LOW, IMPOST, PALE, lip)


def relief(mesh, at, height, n, m, color, evidence, deep=None, cut=0.0):
    """Carved surface. at(a, b, d) gives a point of the plain surface (a, b from 0 to 1) moved out by d; height(a, b) is the carving.
    deep: colour of the shaded ground that lies lower than cut."""
    a, b = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, m + 1), indexing='ij')
    p = np.array([[at(u, v, height(u, v)) for u, v in zip(*row)] for row in zip(a, b)])
    base = np.array([[at(u, v, 1.0) for u, v in zip(*row)] for row in zip(a, b)]) - np.array([[at(u, v, 0.0) for u, v in zip(*row)] for row in zip(a, b)])
    normal = np.cross(np.gradient(p, axis=0), np.gradient(p, axis=1))
    normal *= np.sign(np.einsum('ijk,ijk->ij', normal, base))[..., None]
    normal /= np.maximum(np.linalg.norm(normal, axis=2, keepdims=True), 1e-9)
    flip = np.einsum('ijk,ijk->', np.cross(p[1:, :-1] - p[:-1, :-1], p[:-1, 1:] - p[:-1, :-1]), base[:-1, :-1]) < 0
    c = np.array([[color if deep is None or height(u, v) > cut else deep for u, v in zip(*row)] for row in zip(a, b)])
    if flip:
        p, normal, c = p[::-1], normal[::-1], c[::-1]
    patch(mesh, p, normal, c.reshape(-1, 3), evidence)


def vine(s, q, high, turn=.34):
    """Height of a vine scroll, s along the band and q across it (0 to high): rings with a three-lobed leaf in each, joined by a stem. The real carving is richer."""
    k = math.floor(s / turn)
    x, y = s - (k + .5) * turn, q - high / 2
    r = math.hypot(x, y)
    ring = max(0.0, 1 - abs(r - .42 * min(high, turn)) / (.15 * turn))
    stem = max(0.0, 1 - abs(q - high * (.5 + .36 * math.sin(math.pi * s / turn))) / (.13 * turn)) * .8
    a = math.atan2(y, x) * (1 if k % 2 else -1)
    leafy = max(0.0, 1 - r / (.27 * turn * (.55 + .45 * abs(math.cos(1.5 * a))))) ** .5
    return max(ring ** .5, stem, leafy)


def lace(s, q, high, turn):
    """Two rows of small scrolls, one shifted by half a turn: close to the dense, deeply drilled vines of the real blocks, which are finer still."""
    k = min(1, int(2 * q / high))
    return vine(s + k * turn / 2, q - k * high / 2, high / 2, turn)


def rosette(mesh, x, lod):
    """Round flower with six lobes, a deep bowl of leaves inside a thick rim and a button in the middle. Outline and depth are read from
    photographs; the pierced leaves are only suggested. Four of the six have a smooth new lower half of paler stone, and of the
    first one only the upper left part is left."""
    big, kind = .475, ROSETTES.index(x)
    edge = lambda t: big * (.86 + .14 * abs(math.cos(3 * t)) ** .7)
    way = ((0, 0), (.12, .10), (.24, .22), (.38, .34), (.52, .46), (.64, .58), (.74, .70), (.82, .78), (.90, .86), (.96, .94), (1, .985), (1.0001, 1))
    def carved(a, b):
        t = 2 * math.pi * a
        leaves = .022 * math.cos(18 * t) * math.sin(math.pi * min(1, max(0, (b - .22) / .56)))
        return float(np.interp(b, (0, .16, .22, .30, .74, .80, .90, .97, 1), (.16, .14, .07, .08, .20, .235, .235, .17, 0))) + leaves
    def smooth(a, b):
        return float(np.interp(b, (0, .22, .26, .50, .54, .76, .80, .90, .97, 1), (.15, .13, .08, .10, .15, .17, .235, .235, .17, 0)))
    def part(a0, a1, high, color, deep, evidence):
        knots = np.linspace(0, 1, len(way))
        bowl = lambda b: float(np.interp(b, knots, [min(1, r) for _, r in way]))
        def at(a, b, d):
            t = 2 * math.pi * (a0 + (a1 - a0) * a)
            q = edge(t) * bowl(b)
            return (x + q * math.cos(t), ROSE_Y + q * math.sin(t), d)
        relief(mesh, at, lambda a, b: high(a0 + (a1 - a0) * a, bowl(b)), round((42, 24)[lod] * (a1 - a0)), (len(way) - 1, 5)[lod], color, evidence, deep, .15)
    if kind == 0:
        part(.21, .62, carved, OLD, OLD, MEASURED)
        part(-.38, .21, smooth, CARVED, OLD, INFERRED)
    elif kind == 4:
        part(0, 1, carved, OLD, OLD, MEASURED)
    else:
        part(0, .5, carved, CARVED, OLD, MEASURED)
        part(.5, 1, smooth, PALE, CARVED, MEASURED)


def rolls(mesh, c, r, top, thick, z, lod, color, count=4):
    """The four round rolls on the underside of an arch, side by side through the thickness of the wall. Returns their radius."""
    k = thick / count / 2
    path = np.asarray(arch(c, r + k, top + k, lod))
    out = np.gradient(path, axis=0)
    out = np.stack([out[:, 1], -out[:, 0]], 1) / np.linalg.norm(out, axis=1, keepdims=True)
    if (path[len(path) // 2] + out[len(path) // 2])[1] > path[len(path) // 2][1]:
        out = -out                                              # towards the opening
    turn = np.linspace(0, math.pi, (8, 4)[lod] + 1)
    for i in range(count):
        middle = z - k * (2 * i + 1)
        pts = [[(*(p + o * k * math.sin(t)), middle + k * math.cos(t)) for t in turn] for p, o in zip(path, out)]
        nor = [[(*(o * math.sin(t)), math.cos(t)) for t in turn] for o in out]
        shade, start = color if isinstance(color, list) else [color] * (len(pts) - 1), 0
        for q in range(1, len(pts)):                        # one strip for every run of stones of the same colour
            if q == len(pts) - 1 or shade[q] != shade[start]:
                grid(mesh, pts[start:q + 1], nor[start:q + 1], shade[start], MEASURED)
                start = q
    return k


def vine_arch(mesh, face, r, top, wide, lod):
    """Outer band of the arch to the throne room: a round vine scroll between two plain edges."""
    path = np.asarray(arch(0, r, top, 0)[::-1])
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    long, count = run[-1], round(run[-1] / .36)
    lay = lambda q: float(np.interp(q, (0, .07, .12, .20, .50, .80, .88, .93, 1), (.05, .11, .05, .06, .085, .06, .05, .11, 0)))
    def at(a, q, d):
        s = a * long
        x, y = np.interp(s, run, path[:, 0]), np.interp(s, run, path[:, 1])
        out = np.array([x, y - (top - r)]) if y > top - r else np.array([np.sign(x), 0.0])
        out = out / np.linalg.norm(out)
        return face.o + face.a * (x + out[0] * wide * q) + np.array([0, y + out[1] * wide * q, 0]) + face.n * d
    relief(mesh, at, lambda a, q: lay(q) + (.05 * vine(a * long, (q - .2) * wide, .6 * wide, long / count) if .2 < q < .8 else 0), (300, 40)[lod], (18, 5)[lod], CARVED, MEASURED, None if lod else DEEP, .074)


def gate(mesh, lod):
    face = south(0)
    k = FRONT_THICK / 8
    holes = [hole(c - r - k, c + r + k, IMPOST, top + k, rise=r + k) for c, r, top, _ in GATE]
    solid(mesh, face, *GATE_BLOCK, IMPOST, GATE_TOP, FRONT_THICK, LIMESTONE, holes, GATE_TOP, ends=True, lod=lod)
    for a, b, y0, y1 in GATE_PALE:
        face.quad(mesh, ((a, y0, .006), (b, y0, .006), (b, y1, .006), (a, y1, .006)), PALE, MEASURED)
    for name, (c, r, top, high) in zip(VOUSSOIRS, GATE):
        rolls(mesh, c, r, top, FRONT_THICK, 0, lod, tint(name, (30, 14)[lod]))
        moulding(mesh, face, arch(c, r + k, top + k, lod), tint(name, (30, 14)[lod]), MEASURED, high - top - k)
        back = [(-u, y) for u, y in arch(c, r + k, top + k, lod)][::-1]
        moulding(mesh, Face((0, 0, -FRONT_THICK), (-1, 0, 0), (0, 0, -1)), back, LIMESTONE, MEASURED, high - top - k, .05)
    moulding(mesh, face, [(-FRAME, IMPOST), (-FRAME, FRAME_LOW), (FRAME, FRAME_LOW), (FRAME, IMPOST)], CARVED, MEASURED, FRAME_HIGH - FRAME_LOW, .16)
    for x in ROSETTES:
        rosette(mesh, x, lod)
    for i, (a, b) in enumerate(PIERS):
        pier(mesh, a, b, -FRONT_THICK, 0, lod, ('nse', 'nsew', 'nsew', 'nsw')[i], slim=SLIM[i], lip=({'e': .13}, {}, {}, {'w': .08})[i])
    for a, b in ((GATE_BLOCK[0], PIERS[0][0]), (PIERS[-1][1], GATE_BLOCK[1])):
        solid(mesh, face, a, b, GROUND, IMPOST, FRONT_THICK, BRICK, (), IMPOST, lod=lod, cap=False)
        face.box(mesh, a, b, GROUND, DADO, 0, .012, FOOT, MEASURED)
        near, far = (b, max(a, b - .9)) if a < 0 else (a, min(b, a + .9))
        face.box(mesh, *sorted((near, far)), DADO, QUOIN, 0, .012, PIER, MEASURED)
        for p, q, low in ((near, far, QUOIN), (far, a if a < 0 else b, 3.2)):                    # new bricks above and beside the squared stones
            p, q = sorted((p, q))
            for d, color, e in ((.006, RED, MEASURED), (.014, BRICK, INFERRED)):
                face.quad(mesh, ((p, low, d), (q, low, d), (q, SILL_STONE, d), (p, SILL_STONE, d)), color, e)
        face.box(mesh, a, b, SILL_STONE, IMPOST, 0, .03, PALE, MEASURED)


def front_wings(mesh, lod):
    face = south(0)
    for a, b, stands in ((-WING, GATE_BLOCK[0], WEST_FRONT), (GATE_BLOCK[1], WING, EAST_FRONT)):
        brick(mesh, face, a, b, WING_TOP, 1.33, lod, stands, INFERRED, base=GROUND)
        renewed(mesh, face, NEW_FRONT_WEST if a < 0 else NEW_FRONT_EAST, stands, INFERRED)
        torn(mesh, west(-WING) if a < 0 else east(WING), stands[0][1] if a < 0 else stands[-1][1], lod)
    # The rooms on both sides are closed blocks: outer walls and a flat terrace.
    for s, f, inner in ((-1, west(-WING), west(-HALL - 1.2)), (1, east(WING), east(HALL + 1.2))):
        # Schulz's plan has one wide doorway on each side, in line with the side doors of the hall, and none towards the court.
        way = hole(SIDE_DOOR - .8, SIDE_DOOR + .8, GROUND, 3.0, evidence=HYPOTHETICAL)
        brick(mesh, f, WING_BACK, -.002, WING_TOP, 1.33, 1, 0, INFERRED, [way], base=GROUND, inside=False)
        planks(mesh, f, way, 1.0, TIMBER, DARK, HYPOTHETICAL, lod)
        x0, x1 = sorted((s * WING, s * (HALL + 1.2)))
        brick(mesh, north(WING_BACK), x0, x1, WING_TOP, 1.33, 1, 0, INFERRED, base=GROUND, inside=False)
        for i in range(8):                                      # terrace; nobody sees it from the ground
            for j in range(18):
                floor(mesh, *(x0 + (x1 - x0) * k / 8 for k in (i, i + 1)), *(WING_BACK - (WING_BACK + .01) * k / 18 for k in (j, j + 1)), WING_TOP + .01, ROOFING, HYPOTHETICAL)


def torn(mesh, face, top, lod):
    """End of the front wall where the outer wall is lost: every second row of bricks stands out, as laid in 2009-2014 (photographs 52 and 161)."""
    face.quad(mesh, ((-1.33, GROUND, -.04), (0, GROUND, -.04), (0, DADO, -.04), (-1.33, DADO, -.04)), FOOT, MEASURED)
    face.quad(mesh, ((-1.33, DADO, -.04), (0, DADO, -.04), (0, DADO, -.16), (-1.33, DADO, -.16)), FOOT, MEASURED)
    face.quad(mesh, ((-1.33, DADO, -.16), (0, DADO, -.16), (0, top, -.16), (-1.33, top, -.16)), RED, MEASURED)
    for k in range(int((top - DADO) / .18) if not lod else 0):
        y = DADO + .09 + .18 * k
        face.box(mesh, -1.33, -.002, y, y + .09, -.16, -.01, RED, MEASURED)


def chamber(mesh, face, a, b, y0, y1, near, far, evidence=HYPOTHETICAL):
    """Plain dark space behind a doorway, so that one looks into a room and not at a black sheet."""
    for q in (((a, y0, -far), (b, y0, -far), (b, y1, -far), (a, y1, -far)), ((a, y0, -near), (a, y0, -far), (a, y1, -far), (a, y1, -near)),
              ((b, y0, -far), (b, y0, -near), (b, y1, -near), (b, y1, -far)), ((a, y0, -near), (b, y0, -near), (b, y0, -far), (a, y0, -far)),
              ((a, y1, -far), (b, y1, -far), (b, y1, -near), (a, y1, -near))):
        face.quad(mesh, q, BRICK, evidence)


def hall(mesh, lod):
    door = lambda: [hole(SIDE_DOOR - DOOR_WIDE / 2, SIDE_DOOR + DOOR_WIDE / 2, 0, 3.43, evidence=MEASURED),
                    hole(SIDE_DOOR - DOOR_WIDE / 2, SIDE_DOOR + DOOR_WIDE / 2, 3.80, 4.96, rise=1.0, shape='pointed', evidence=MEASURED)]
    for x, f, stands in ((-HALL, east(-HALL), SIDE_WEST), (HALL, west(HALL), SIDE_EAST)):
        ways = door()
        brick(mesh, f, REAR, -FRONT_THICK, ROOF + .3, 1.2, lod, stands, HYPOTHETICAL, ways, base=GROUND)
        f.box(mesh, ways[0]['a'] - .25, ways[0]['b'] + .25, 3.43, 3.80, 0, .05, LIMESTONE, MEASURED)
        stones(mesh, f, ways[1], .5, 9, LIMESTONE, MEASURED, .02)
        renewed(mesh, f, NEW_WEST if x < 0 else NEW_EAST, stands)
        chamber(mesh, f, ways[0]['a'] - .6, ways[0]['b'] + .6, 0, 5.1, 1.19, 3.2)
    # Rear wall with the carved arch.
    face = south(REAR)
    inner, k = 3.385, REAR_THICK / 8
    solid(mesh, face, *REAR_BLOCK, IMPOST, REAR_TOP, REAR_THICK, REAR_PALE, [hole(-inner - k, inner + k, IMPOST, REAR_CROWN + k, rise=inner + k)], REAR_TOP, ends=True, lod=lod)
    for a, b, y0, y1 in REAR_OLD:
        face.quad(mesh, ((a, y0, .006), (b, y0, .006), (b, y1, .006), (a, y1, .006)), OLD, MEASURED)
    rolls(mesh, 0, inner, REAR_CROWN, REAR_THICK, REAR, lod, OLD)
    vine_arch(mesh, face, inner + k, REAR_CROWN + k, .71 - k, lod)
    for a, b, stands in ((-HALL, REAR_BLOCK[0], REAR_WEST), (REAR_BLOCK[1], HALL, REAR_EAST)):
        brick(mesh, face, a, b, ROOF + .3, REAR_THICK, lod, stands, HYPOTHETICAL, base=GROUND, inside=False)
        renewed(mesh, face, NEW_REAR_WEST if a < 0 else NEW_REAR_EAST, stands)
    for s in (-1, 1):
        x0, x1 = sorted((s * inner, s * 4.55))
        pier(mesh, x0, x1, ROOM, REAR + .66, lod, 'nsew', vines=True)
        a, b = sorted((s * 4.55, REAR_BLOCK[s > 0]))
        brick(mesh, face, a, b, IMPOST, REAR_THICK, lod, IMPOST, INFERRED, base=GROUND, inside=False)
    # Two rows of columns on low stone strips.
    for s in (-1, 1):
        box(mesh, s * 3.72, s * 4.62, GROUND, .05, REAR + .7, -FRONT_THICK - .7, LIMESTONE, MEASURED)
        for i, z in enumerate(COLUMNS):
            real = s < 0 and i < 2
            column(mesh, s * ROW, z, .05, CAPITAL, COLUMN_R, lod, MARBLE, MEASURED if real else INFERRED, stands=4.05 if real else None, base=.42, capital=.60, style='corinthian', known=INFERRED)
            box(mesh, s * ROW - .3, s * ROW + .3, CAPITAL, UPPER, z - .3, z + .3, LIMESTONE, HYPOTHETICAL)
            column(mesh, s * ROW, z, UPPER, 7.20, .19, 1, MARBLE, HYPOTHETICAL, base=.24, capital=.42, style='smooth')
        ends = [REAR, *COLUMNS, -FRONT_THICK]
        arches = [hole(a + .28, b - .28, 7.20, 7.62 + (b - a) / 2 - .28, rise=(b - a) / 2 - .28) for a, b in zip(ends, ends[1:])]
        solid(mesh, east(s * ROW + .28), REAR, -FRONT_THICK, 7.20, BEAMS, .56, PLASTER, arches, None, HYPOTHETICAL, lod=lod, cap=False)
    paving(mesh, -HALL, HALL, REAR, -FRONT_THICK, -.08, FLOOR, INFERRED)
    paving(mesh, *GATE_BLOCK, -FRONT_THICK, 0, -.08, FLOOR, INFERRED)
    paving(mesh, -3.385, 3.385, ROOM, REAR, -.08, FLOOR, INFERRED)
    # Flat ceiling at one height over the three aisles.
    n = 17
    for i in range(n):
        z = REAR + .45 + (LONG - .9) * i / (n - 1)
        mesh.box((-HALL, BEAMS, z - .13), (HALL, BEAMS + .30, z + .13), TIMBER, HYPOTHETICAL)
    box(mesh, -HALL, HALL, BEAMS + .30, ROOF, REAR, -FRONT_THICK, TIMBER, HYPOTHETICAL)
    paving(mesh, -HALL, HALL, REAR, -FRONT_THICK, ROOF + .01, ROOFING, HYPOTHETICAL)


def lion(mesh, x, z, lod):
    """Lying lion, .725 high and 1.215 long, looking at the visitor. One such lion and the paw of a second are known; where they lay is a guess."""
    n, m = ((10, 6), (7, 4))[lod]
    def ball(c, size, level=0.0):
        t, e = np.linspace(0, 2 * math.pi, n + 1), np.linspace(-math.pi / 2, math.pi / 2, m + 1)
        unit = [[(math.cos(b) * math.cos(a), math.sin(b), math.cos(b) * math.sin(a)) for b in e] for a in t]
        tilt = lambda p: (p[0], p[1] + level * p[2], p[2])
        pts = [[np.array([x, 0, z]) + np.array(c) + np.array(tilt(np.array(p) * size)) for p in row] for row in unit]
        nor = [[np.array(p) / np.array(size) for p in row] for row in unit]
        grid(mesh, pts, np.array(nor) / np.linalg.norm(nor, axis=2, keepdims=True), LIMESTONE, HYPOTHETICAL)
    box(mesh, x - .22, x + .22, -.08, .02, z - .60, z + .615, LIMESTONE, HYPOTHETICAL)
    ball((0, .20, -.10), (.17, .17, .46), .05)                   # body
    for s in (-1, 1):
        ball((s * .12, .17, -.36), (.10, .16, .20))             # hind legs
        ball((s * .13, .06, -.20), (.05, .045, .17))
        ball((s * .11, .20, .20), (.08, .18, .13))              # shoulders
        ball((s * .11, .065, .38), (.052, .05, .22))            # forelegs
        ball((s * .11, .06, .55), (.062, .042, .06))
        ball((s * .10, .60, .26), (.032, .045, .025))           # ears
    ball((0, .36, .20), (.17, .22, .17))                        # mane
    ball((0, .50, .29), (.125, .135, .14))                      # head
    ball((0, .45, .42), (.07, .065, .075))                      # muzzle


def throne(mesh, lod):
    """Square room with three apses under a dome. Built round its own middle, then moved."""
    room = Mesh()
    curve = lambda u: SPRING + math.sqrt(max(0.0, HALF ** 2 - u ** 2))
    cuts = [-HALF * math.cos(math.pi * i / 20) for i in range(1, 20)]
    stilt = APSE_DEEP - APSE_R
    for turn in (0, 90, 180):                                   # east, north, west
        side = Mesh()
        way = hole(-APSE_R, APSE_R, -.08, APSE_SPRING + APSE_R, rise=APSE_R)
        slots = [hole(*sorted((s * 2.66, s * 3.06)), 1.20, 4.86, evidence=MEASURED) for s in (-1, 1)]
        doors = []
        if turn == 90:
            for s in (-1, 1):
                a, b = sorted((s * THRONE_DOOR[0], s * THRONE_DOOR[1]))
                doors += [hole(a, b, -.08, 2.44, evidence=MEASURED), hole(a, b, 2.77, 3.66, rise=.53, evidence=MEASURED)]
        f = west(HALF)
        solid(side, f, -HALF, HALF, -.08, curve, stilt, BRICK, [way, *slots, *doors], THRONE, HYPOTHETICAL, cuts, lod=lod, inside=False, cap=False)
        for s, slot in zip((-1, 1), slots):
            f.quad(side, ((slot['a'], 1.2, -.42), (slot['b'], 1.2, -.42), (slot['b'], 4.86, -.42), (slot['a'], 4.86, -.42)), BRICK, MEASURED)
            box(side, HALF - .06, HALF + .42, 4.86, 5.30, s * 2.55, s * 3.15, LIMESTONE, MEASURED)
            a, b = sorted((s * 2.55, s * (3.3 if turn == 90 else HALF)))
            f.box(side, a, b, -.08, 1.20, 0, .02, LIMESTONE, MEASURED)
            column(side, HALF + .16, s * 2.86, 1.20, 4.86, .14, lod, MARBLE, INFERRED, base=.22, capital=.40)
        for d in doors:
            if d['y0'] < 0:
                chamber(side, f, d['a'] - .1, d['b'] + .1, -.08, 3.8, stilt - .01, stilt + 1.0)
                paving(side, HALF, HALF + 1.3, d['a'], d['b'], -.08, FLOOR, INFERRED)
                f.box(side, d['a'] - .2, d['b'] + .2, 2.44, 2.77, 0, .03, LIMESTONE, MEASURED)
        apse(side, HALF + stilt, 0, APSE_R, .8, -.08, -.08, APSE_SPRING, lod, BRICK, BRICK, THRONE, rest=HYPOTHETICAL, shell=False)
        paving(side, HALF, HALF + APSE_DEEP, -APSE_R, APSE_R, -.08, FLOOR, INFERRED)
        for a, b in ((-HALF, -APSE_R), (APSE_R, HALF)):
            renewed(side, f, ((a, NEW_THRONE), (b, NEW_THRONE)), ((a, THRONE), (b, THRONE)))
        ring = [(HALF + .01, -APSE_R + .008)] + [(HALF + stilt + (APSE_R - .008) * math.cos(t), (APSE_R - .008) * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, round_steps(APSE_R, lod) + 1)] + [(HALF + .01, APSE_R - .008)]
        for (xa, za), (xb, zb) in zip(ring, ring[1:]):
            side.quad((xa, NEW_THRONE, za), (xb, NEW_THRONE, zb), (xb, THRONE, zb), (xa, THRONE, za), RED, MEASURED)
            k = (APSE_R - .016) / (APSE_R - .008)                # the skin of old bricks
            (xc, zc), (xd, zd) = [(HALF + stilt + (x - HALF - stilt) * k if x > HALF + .02 else x - .004, z * k) for x, z in ((xa, za), (xb, zb))]
            side.quad((xc, NEW_THRONE, zc), (xd, NEW_THRONE, zd), (xd, THRONE, zd), (xc, THRONE, zc), BRICK, HYPOTHETICAL)
        foot = [(HALF + .01, -APSE_R + .015)] + [(HALF + stilt + (APSE_R - .015) * math.cos(t), (APSE_R - .015) * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, (20, 10)[lod] + 1)] + [(HALF + .01, APSE_R - .015)]
        for (xa, za), (xb, zb) in zip(foot, foot[1:]):          # stone foot of the brick wall
            side.quad((xa, -.08, za), (xb, -.08, zb), (xb, DADO, zb), (xa, DADO, za), LIMESTONE, MEASURED)
            side.quad((xa, DADO, za), (xb, DADO, zb), (xb * 1.004, DADO, zb * 1.01), (xa * 1.004, DADO, za * 1.01), LIMESTONE, MEASURED)
        turned(room, side, turn)
    for s in (-1, 1):
        lion(room, s * 2.05, -HALF + .85, lod)
    # South side: the block with the carved arch, and above it only the last bit of wall under the dome.
    solid(room, north(HALF), -HALF, HALF, REAR_TOP, curve, .02, BRICK, (), None, HYPOTHETICAL, cuts, lod=lod, inside=False, cap=False)
    # Corners between the square and the round dome, then the dome.
    big, n, m = HALF * math.sqrt(2), (10, 5)[lod], (8, 4)[lod]
    for q in range(4):
        middle = math.pi / 4 + q * math.pi / 2
        points, normals = [], []
        for i in range(n + 1):
            row = []
            t = -1 + 2 * i / n
            a = middle + t * math.pi / 4
            reach = HALF / math.cos(math.pi / 4 - abs(a - middle))
            foot = math.acos(min(1, reach / big))
            for j in range(m + 1):
                e = foot + (math.pi / 4 - foot) * j / m
                row.append((big * math.cos(e) * math.cos(a), SPRING + big * math.sin(e), big * math.cos(e) * math.sin(a)))
            points.append(row)
            normals.append([(-x, SPRING - y, -z) for x, y, z in row])
        grid(room, points, normals, BRICK, HYPOTHETICAL)
    around, up = np.linspace(0, 2 * math.pi, (32, 16)[lod] + 1), np.linspace(0, math.pi / 2, (10, 5)[lod] + 1)
    for r, low, sign in ((HALF, DRUM, -1), (DOME_OUT, DRUM - .2, 1)):
        for a, b in zip(around[::4], around[4::4]):
            turnway = np.linspace(a, b, 5)
            pts = [[(r * math.cos(e) * math.cos(t), low + r * math.sin(e), r * math.cos(e) * math.sin(t)) for e in up] for t in turnway]
            nor = [[(sign * math.cos(e) * math.cos(t), sign * math.sin(e), sign * math.cos(e) * math.sin(t)) for e in up] for t in turnway]
            grid(room, pts, nor, BRICK if sign < 0 else ROOFING, HYPOTHETICAL)
    room.lathe(0, 0, [(ROOF - .02, DRUM_OUT), (DRUM - .25, DRUM_OUT)], BRICK, HYPOTHETICAL, (32, 16)[lod])
    room.lathe(0, 0, [(DRUM - .25, DRUM_OUT), (DRUM - .15, DOME_OUT - .05)], ROOFING, HYPOTHETICAL, (32, 16)[lod])
    paving(room, -HALF, HALF, -HALF, HALF, -.08, FLOOR, INFERRED)
    turned(mesh, room, 0, (0, 0, MIDDLE))
    # Outside of the block round the throne room.
    x, z = HALL + 1.2, WING_BACK + 4.4
    for f, a, b in ((west(-x), z, REAR), (east(x), z, REAR), (north(z), -x, x)):
        solid(mesh, f, a, b, WING_TOP, ROOF, .5, BRICK, (), None, HYPOTHETICAL, lod=1, inside=False)
    for a, b, c, d in ((-x, x, z, MIDDLE - DRUM_OUT), (-x, x, MIDDLE + DRUM_OUT, REAR), (-x, -DRUM_OUT, MIDDLE - DRUM_OUT, MIDDLE + DRUM_OUT), (DRUM_OUT, x, MIDDLE - DRUM_OUT, MIDDLE + DRUM_OUT)):
        paving(mesh, a, b, c, d, ROOF - .01, ROOFING, HYPOTHETICAL)
    for sx in (-1, 1):                                          # corners of the square left open by the round drum
        for sz in (-1, 1):
            for i in range(6):
                a, b = math.pi / 2 * i / 6, math.pi / 2 * (i + 1) / 6
                p = [(sx * DRUM_OUT * math.cos(t), ROOF - .01, MIDDLE + sz * DRUM_OUT * math.sin(t)) for t in (a, b)]
                c = (sx * DRUM_OUT, ROOF - .01, MIDDLE + sz * DRUM_OUT)
                tri = (c, p[0], p[1])
                mesh.triangle(*(tri if np.cross(np.subtract(p[0], c), np.subtract(p[1], c))[1] > 0 else (c, p[1], p[0])), ROOFING, HYPOTHETICAL)
    paving(mesh, -x, x, WING_BACK, z, WING_TOP + .01, ROOFING, HYPOTHETICAL)
    solid(mesh, north(WING_BACK), -x, x, GROUND, WING_TOP, .5, BRICK, (), None, INFERRED, lod=1, inside=False)


def build(lod):
    mesh = Mesh()
    gate(mesh, lod)
    front_wings(mesh, lod)
    hall(mesh, lod)
    throne(mesh, lod)
    return finish(mesh, lod, ROUGHNESS, limit=(2.4, 4.4), light=190)


def check(v, n, c, f):
    real = v[c[:, 3] == MEASURED]
    for x, y, z in ((-3.44, 2.0, 0), (3.43, 2.0, 0), (-10.36, GATE_TOP, 0), (10.42, GATE_TOP, 0), (-3.385, IMPOST, REAR), (5.0, REAR_TOP, REAR)):
        assert (np.linalg.norm(real - (x, y, z), axis=1) < .6).any(), (x, y, z)


if __name__ == '__main__':
    save(OUT, build, check, 'North wing of Qasr al-Mushatta', Path(__file__).name)
