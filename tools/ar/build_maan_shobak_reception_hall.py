"""Build assets/ar/maan-shobak-reception-hall/model.glb: the Ayyubid reception hall in Shobak Castle.

Plan: R. M. Brown 2016, fig. 2, with its scale bar. Heights: measured from photographs by solving the camera on the plan
(xorge, CC BY-SA 2.0, checked in Brown 2016, figs 3 and 6) and the survey picture in Drap et al. 2017 (CC BY 4.0); 5 to 10 percent uncertain.
Arch shapes, ledges, groove, rows of stone and paving slabs of the standing front: rectified from the same photo.
Numbers and sources: docs/ar/research/maan-shobak-ayyubid-palace-hall.md
Usage: python tools/ar/build_maan_shobak_reception_hall.py
"""
import math
from pathlib import Path

import numpy as np

import build_mafraq_umm_al_jimal_west_church as base
import qaa
from church import HYPOTHETICAL, INFERRED, JOINTS, MEASURED, Mesh, box, east, finish, floor, grid, hole, north, place, save, shape, solid, south, west

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'maan-shobak-reception-hall'

# Plan frame: 0 is the middle of the court, +X north-east, +Z south-east (the entrance). The visitor looks south-east.
HALF, LONG = 3.375, 3.3
CENTRE, SIDES = (-.985, .97), ((-3.15, -2.15), (2.15, 3.05))        # the middle opening is 1.96 m in the photo, 1.9 m on the small plan
SIDE_ARCHES = ((-3.2, -2.09), (2.02, 3.18))                         # the low arches start a little behind the piers
FRONT, SPRING, CROWN = 1.1, 4.17, 4.87
DROP = .11                              # rear edge of the tall arch, measured in the photo at eleven points: .09 to .13 below the front edge, more at the right end
SPLIT, GROOVE, SIDE_TOP = 1.94, .075, 2.36
HALL = (3.1, 5.5)                       # half width and length of the entrance hall
INNER, INNER_ARCH, INNER_SIDES, INNER_THICK = (-.7, .7), (-.8, .8), ((-2.85, -1.95), (1.93, 2.87)), 1.0
INNER_SPRING, INNER_TOP, INNER_SIDE_SPRING, INNER_SIDE_TOP, INNER_STANDS = 3.04, 3.7, 2.0, 2.55, 5.4
VESTIBULE = 2.3
OUTER, OUTER_ARCH, OUTER_SIDES, OUTER_SPRING, OUTER_TOP = (-.55, .55), (-.6, .6), ((-2.89, -1.93), (1.88, 2.82)), 2.65, 3.17
NICHES = {1: (-1.1, 1.3), -1: (-1.25, 1.15)}
NICHE_DEEP, NICHE_SPRING, NICHE_TOP = 2.2, 4.1, 4.85
DOORS = ((-2.78, -1.81), (1.92, 2.89))
DOOR_SPRING, DOOR_TOP = 1.85, 2.2
IWAN = (3.225, 1.18, 6.78)              # half width, thickness of its front, depth from the court
LOW_ROWS, HIGH_ROWS = (.155, .2845, 7), (1.94, .2765, 18)           # rows of stone below and above the groove: start, height, number
# Paving slabs that still lie in the middle arch: x edges and z edges.
SLABS = (((.83, .64, .05, -.31, -.62), 3.7, 4.2), ((.83, .31, -.1, -.63), 3.1, 3.64))
# --- Guesses ---
WALL_TOP, INNER_WALL, IWAN_SPRING, IWAN_TOP = 7.2, 6.2, 3.7, 6.7
POOL, POOL_DEEP = .8, .35

STONE, UPPER, ARCH, FLOOR, WOOD, IRON, ROOF = (222, 188, 134), (222, 188, 135), (230, 198, 146), (204, 186, 152), (122, 86, 56), (84, 58, 38), (200, 180, 146)
SEAM, WATER = (150, 132, 106), (92, 118, 116)
# Single stones that are lighter, yellower or browner than the rest, with their share of the wall; counted by colour in the same photo.
TONES = (((228, 196, 146), .17), ((214, 178, 118), .20), ((198, 160, 104), .04))
JOINTS[STONE] = (176, 142, 94)
JOINTS[UPPER] = (176, 142, 95)
JOINTS[ARCH] = (170, 136, 90)
ROUGHNESS = {STONE: .8, UPPER: .8, ARCH: .78, FLOOR: .9, WOOD: .72, IRON: .78, ROOF: .95, SEAM: .95, WATER: .15, JOINTS[STONE]: .9, JOINTS[UPPER]: .9, JOINTS[ARCH]: .9, **{color: .8 for color, _ in TONES}}

plain_head = base.head


def head(h, u):
    """Adds the arch of the tall openings: two arcs that meet in a low point. The bend is fitted to the standing arch (within 2 cm)."""
    if h['shape'] != 'low_point':
        return plain_head(h, u)
    w, r, t = (h['b'] - h['a']) / 2, h['rise'], min((h['b'] - h['a']) / 2, abs(u - (h['a'] + h['b']) / 2))
    c = .179 * w
    y = (r * r - w * w - 2 * w * c) / (2 * r)
    return h['y1'] - r + y + math.sqrt(max(0.0, c * c + (r - y) ** 2 - (t + c) ** 2))


base.head = qaa.head = head             # only for this script: the shared files stay as they are


def way(low, spring, crown, arch=None, bend='flat'):
    """Opening from the floor up: low = its width below the arch, arch = the width of the arch itself."""
    a, b = arch or low
    return {'low': low, 'spring': spring, 'arch': hole(a, b, 0, crown, crown - spring, shape=bend)}


def wall(mesh, face, u0, u1, top, thick, ways, stands, rest, lod, split=SPLIT, groove=0.0, inside=True, ends=False):
    """Wall with openings. Its lower part is built as piers, so that the arches can start behind them, with the groove between."""
    edges = [u0, *(u for w in ways for u in w['low']), u1]
    for i, (a, b) in enumerate(zip(edges[::2], edges[1::2])):
        solid(mesh, face, a, b, 0, split - groove, thick, STONE, (), stands, rest, ends=True, lod=lod, inside=inside)
        if groove:
            back = type(face)(face.o - face.n * .05, face.a, face.n)
            solid(mesh, back, a if i == 0 else a + .05, b if b == u1 else b - .05, split - groove, split, thick - .1, STONE, (), stands, rest, ends=True, lod=lod, inside=inside, cap=False)
    arches = [{**w['arch'], 'y0': split} for w in ways]
    # One bay for each arch, with plain wall above it: narrow strips over an arch would lose their rows of stone.
    bays = [u0, *((p['b'] + q['a']) / 2 for p, q in zip(arches, arches[1:])), u1]
    for a, b, h in zip(bays, bays[1:], arches):
        level = h['y1'] + .06
        solid(mesh, face, a, b, split, level, thick, UPPER, [h], stands, rest, lod=lod, inside=inside, cap=False, ends=ends)
        solid(mesh, face, a, b, level, top, thick, UPPER, (), stands, rest, lod=lod, inside=inside, ends=ends)
    for w, h in zip(ways, arches):
        if w['spring'] > split + .1:                    # jambs that reach up to a higher arch
            for a, b in ((h['a'], w['low'][0]), (w['low'][1], h['b'])):
                if b - a > .01:
                    solid(mesh, face, a, b, split, w['spring'], thick, UPPER, (), stands, rest, ends=True, lod=lod, inside=inside)
        if groove:                                      # underside of the upper part over the groove
            for a, b in zip(edges[::2], edges[1::2]):
                face.quad(mesh, ((a, split, -.05), (b, split, -.05), (b, split, 0), (a, split, 0)), UPPER, MEASURED if stands and not isinstance(stands, tuple) and stands > split else rest)
            groove = 0


def mixed_stones(mesh, face, u0, u1, ways, split, stands, top, seed):
    """Stones of slightly different colour, in the same rows. How many of each colour is from the photo; which stone has which colour is not."""
    luck = np.random.default_rng(seed)
    for start, step, count in (LOW_ROWS, HIGH_ROWS):
        for k in range(count):
            y0, y1 = start + step * k + .006, start + step * (k + 1) - .006
            if y0 < split < y1 or y1 > min(top, start + step * count) or SPLIT - GROOVE < y1 < SPLIT:
                continue
            gaps = [w['low'] if y1 <= split else (w['arch']['a'] - .37, w['arch']['b'] + .37) for w in ways if y1 <= split or y0 < w['arch']['y1'] + .37]
            edges = [u0, *(u for g in sorted(gaps) for u in g), u1]
            for a, b in zip(edges[::2], edges[1::2]):
                u = a + .006
                while u < b - .1:
                    v, pick = u + luck.uniform(.32, .6), luck.random()
                    v = b - .006 if v > b - .15 else v
                    for color, share in TONES:
                        if 0 <= pick < share:
                            face.quad(mesh, ((u, y0, .003), (v, y0, .003), (v, y1, .003), (u, y1, .003)), color, MEASURED if y1 < stands else INFERRED)
                        pick -= share
                    u = v + .012


def outline(h, n):
    """Points of an arch at equal distances along its curve."""
    us = (h['a'] + h['b']) / 2 - (h['b'] - h['a']) / 2 * np.cos(np.linspace(0, math.pi, 241))
    line = np.array([(u, head(h, u)) for u in us])
    way = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
    return np.stack([np.interp(np.linspace(0, way[-1], n + 1), way, line[:, k]) for k in (0, 1)], 1)


def rings(mesh, face, ways, counts, wide, evidence, proud=.006):
    """Arch stones of equal size with their joints, and a joint round the whole ring, where the joints of the stones end."""
    for w, count in zip(ways, counts):
        line, deep = outline(w['arch'], count * 2), wide if count > 6 else .3
        way = np.gradient(line, axis=0)
        out = np.stack([-way[:, 1], way[:, 0]], 1)
        out /= np.linalg.norm(out, axis=1, keepdims=True)
        far, edge, top = line + out * deep, line + out * (deep - .009), proud + .004
        for i in range(count * 2):
            a, b, p, q = line[i], line[i + 1], far[i + 1], far[i]
            face.quad(mesh, ((*a, proud), (*b, proud), (*p, proud), (*q, proud)), ARCH, evidence)
            face.quad(mesh, ((*q, proud), (*p, proud), (*p, 0), (*q, 0)), ARCH, evidence)
            face.quad(mesh, ((*edge[i], top), (*edge[i + 1], top), (*p, top), (*q, top)), JOINTS[ARCH], evidence)
        for i in range(0, count * 2 + 1, 2):
            a, q = line[i], edge[i]
            d = np.array([out[i][1], -out[i][0]]) * .007
            face.quad(mesh, ((*(a - d), top), (*(a + d), top), (*(q + d), top), (*(q - d), top)), JOINTS[ARCH], evidence)


def falling_vault(mesh, face, h, thick, evidence, lod):
    """Underside of the tall arch. In the photo its rear edge lies DROP lower than its front edge, along the whole curve."""
    line = outline(h, (24, 10)[lod])
    slope = np.gradient(line, axis=0)
    low = line - (0, DROP)
    at = lambda p, d: face.o + face.a * p[0] + np.array([0, p[1], 0]) + face.n * d
    normals = [face.a * k[1] - np.array([0, k[0], 0]) - face.n * (DROP / thick * k[0]) for k in slope]
    normals = [k / np.linalg.norm(k) for k in normals]
    grid(mesh, [[at(p, 0) for p in line], [at(p, -thick - .002) for p in low]], [normals, normals], UPPER, evidence)
    rear = type(face)(face.o - face.n * (thick + .002), -face.a, -face.n)
    for (a, b), (p, q) in zip(zip(line, line[1:]), zip(low, low[1:])):
        rear.quad(mesh, ((-q[0], q[1], 0), (-p[0], p[1], 0), (-a[0], a[1], 0), (-b[0], b[1], 0)), UPPER, evidence)


def level_lines(mesh, face):
    """Tells finish.py where the rows of stone lie; it takes these lines out again."""
    for color, (start, step, count) in ((STONE, LOW_ROWS), (UPPER, HIGH_ROWS)):
        for k in range(count):
            y = start + step * k
            face.quad(mesh, ((-2.1, y - .008, .004), (-1.1, y - .008, .004), (-1.1, y + .008, .004), (-2.1, y + .008, .004)), JOINTS[color], MEASURED)


def tall_front(mesh, face, thick, top, stands, rest, lod, centre=CENTRE):
    """A high arch between two low ones: the front of the entrance hall and, as its copy, the front of the ruler's hall."""
    ways = [way(SIDES[0], SPLIT, SIDE_TOP, SIDE_ARCHES[0]), way(centre, SPRING, CROWN, bend='low_point'), way(SIDES[1], SPLIT, SIDE_TOP, SIDE_ARCHES[1])]
    wall(mesh, face, -HALF, HALF, top, thick, ways, stands, rest, lod, groove=GROOVE)
    rings(mesh, face, ways, (5, 10, 5), .33, MEASURED if stands > CROWN else rest)
    if stands > CROWN:
        falling_vault(mesh, face, ways[1]['arch'], thick, MEASURED, lod)
    if not lod:
        mixed_stones(mesh, face, -HALF, HALF, ways, SPLIT, stands, top, round(stands * 10))


def paved(mesh, x0, x1, z0, z1, evidence, lod, y=.012, size=.5, clear=lambda x, z: True):
    """Floor of slabs about as large as those left in the middle arch."""
    n, m = max(1, round((x1 - x0) / 1.6)), max(1, round((z1 - z0) / size))
    k = (z1 - z0) / m
    xs = np.linspace(x0, x1, max(1, round((x1 - x0) / size)) + 1)
    for j in range(m):
        z = z0 + k * j
        for a, b in zip(xs, xs[1:]) if not all(clear(x, z + k / 2) for x in xs) else [(x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n) for i in range(n)]:
            if clear((a + b) / 2, z + k / 2):
                floor(mesh, a, b, z, z + k, y, FLOOR, evidence)
        if lod:
            continue
        cuts = [x0, *(x + (xs[1] - xs[0]) * ((j * 3) % 4 - 1.5) / 4 for x in xs[1:-1]), x1]
        for a, b in zip(cuts, cuts[1:]):
            if clear((a + b) / 2, z + k / 2) and clear((a + b) / 2, z - k / 2):
                floor(mesh, a, b, z - .006, z + .006, y + .003, SEAM, evidence)
        for x in cuts[1:-1]:
            if clear(x - .2, z + k / 2) and clear(x + .2, z + k / 2):
                floor(mesh, x - .006, x + .006, z, z + k, y + .003, SEAM, evidence)


def pool(mesh, lod):
    """Eight-sided pool in the middle of the court. Brown thinks a pool with running water probable; nothing of it was found."""
    e, y = HYPOTHETICAL, .012
    at = lambda r, i: (r / math.cos(math.pi / 8) * math.cos(math.pi / 4 * (i + .5)), r / math.cos(math.pi / 8) * math.sin(math.pi / 4 * (i + .5)))
    out, rim = POOL + .22, y + .1
    corners = [(1.0 * sx, 1.0 * sz) for sx, sz in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    for k, (cx, cz) in enumerate(corners):              # floor between the eight sides and the square of slabs that is left out
        a, b = at(out, 2 * k), at(out, 2 * k + 1)
        if abs(out - 1.0) > .03:
            continue
        shape(mesh, [a, (cx, cz), b], y, FLOOR, e)
    for i in range(8):
        (ax, az), (bx, bz), (cx, cz), (dx, dz) = at(out, i), at(out, i + 1), at(POOL, i + 1), at(POOL, i)
        mesh.quad((bx, y - .02, bz), (ax, y - .02, az), (ax, rim, az), (bx, rim, bz), ARCH, e)
        mesh.quad((bx, rim, bz), (ax, rim, az), (dx, rim, dz), (cx, rim, cz), ARCH, e)
        mesh.quad((dx, y - POOL_DEEP, dz), (cx, y - POOL_DEEP, cz), (cx, rim, cz), (dx, rim, dz), ARCH, e)
    shape(mesh, [at(POOL + .01, i) for i in range(8)], y - .04, WATER, e)


def wall_fountain(mesh, z, lod):
    """Slanting slab for running water behind the ruler's seat, between two posts and above a small basin."""
    e, face = HYPOTHETICAL, south(z)
    face.quad(mesh, ((-.35, .42, .3), (.35, .42, .3), (.35, 1.6, .06), (-.35, 1.6, .06)), ARCH, e)
    for s in (-1, 1):
        box(mesh, *sorted((s * .35, s * .52)), 0, 1.75, z, z + .34, ARCH, e)
    box(mesh, -.6, .6, 1.75, 1.93, z, z + .4, ARCH, e)
    box(mesh, -.52, .52, 0, .42, z + .3, z + .75, ARCH, e)
    face.quad(mesh, ((-.42, .425, .66), (.42, .425, .66), (.42, .425, .34), (-.42, .425, .34)), WATER, e)


def build(lod):
    mesh = Mesh()
    g = HYPOTHETICAL
    door = lambda face, w, thick: base.planks(mesh, face, {**w['arch'], 'a': w['low'][0], 'b': w['low'][1]}, thick, WOOD, IRON, g, lod)
    # Front of the entrance hall: the best preserved part.
    tall_front(mesh, north(LONG), FRONT, WALL_TOP, 7.0, INFERRED, lod)
    level_lines(mesh, north(LONG))
    z0, z1 = LONG + FRONT, LONG + FRONT + HALL[1]
    for s, f in ((1, west(HALL[0])), (-1, east(-HALL[0]))):
        side = [way((z0 + 2.2, z0 + 3.16), 1.85, 2.2)]
        side[0]['arch']['evidence'] = INFERRED
        wall(mesh, f, z0, z1, INNER_WALL, .9, side, 5.0, INFERRED, lod, split=1.85, ends=True)
        if s < 0:                                       # a door on the south-west side, a niche facing it
            door(f, side[0], 1.4)
        else:
            a, b = side[0]['low']
            for d, flip in ((-.7, 1), (-.72, -1)):
                f.quad(mesh, [(a, 0, d), (b, 0, d), (b, 2.2, d), (a, 2.2, d)][::flip], STONE, INFERRED)
    inner = [way(INNER_SIDES[0], INNER_SIDE_SPRING, INNER_SIDE_TOP), way(INNER, INNER_SPRING, INNER_TOP, INNER_ARCH), way(INNER_SIDES[1], INNER_SIDE_SPRING, INNER_SIDE_TOP)]
    wall(mesh, north(z1), -HALL[0], HALL[0], INNER_WALL, INNER_THICK, inner, INNER_STANDS, INFERRED, lod)
    rings(mesh, north(z1), inner, (5, 8, 5), .3, MEASURED)
    z2, z3 = z1 + INNER_THICK, z1 + INNER_THICK + VESTIBULE
    end = z3 + 1.2
    for f in (west(HALL[0]), east(-HALL[0])):
        solid(mesh, f, z2, z3, 0, 5.2, .9, STONE, (), 3.6, INFERRED, lod=lod)
    outer = [way(OUTER_SIDES[0], 1.75, 2.15), way(OUTER, OUTER_SPRING, OUTER_TOP, OUTER_ARCH), way(OUTER_SIDES[1], 1.75, 2.15)]
    wall(mesh, north(z3), -HALL[0], HALL[0], 5.2, 1.2, outer, 3.6, INFERRED, lod, split=1.75)
    rings(mesh, north(z3), outer, (5, 7, 5), .3, MEASURED)
    for w in outer:
        door(north(z3), w, 1.4)
    paved(mesh, -HALL[0], HALL[0], z0 + .1, end, INFERRED, lod)
    for a, b in ((-HALF, -.84), (.84, HALF)):
        paved(mesh, a, b, LONG, z0 + .1, INFERRED, lod)
    for xs, a, b in SLABS:                              # the slabs that are still there
        for p, q in zip(xs, xs[1:]):
            floor(mesh, q + .006, p - .006, a + .006, b - .006, .012, FLOOR, MEASURED)
    floor(mesh, -1.04, 1.04, LONG - .26, z0 + .16, .004, SEAM, INFERRED)     # bedding; runs a hand wide under the slabs and the piers, so that no gap shows
    floor(mesh, -.84, .84, 4.21, z0 + .1, .012, FLOOR, INFERRED)
    for xs, a, b in SLABS:                              # one slab is missing at the end of each row
        floor(mesh, -.84, xs[-1] - .006, a + .006, b - .006, .012, FLOOR, INFERRED)
    for s in (-1, 1):
        a, b = sorted((s * HALL[0], s * (HALL[0] + .9)))
        box(mesh, a, b, 0, INNER_WALL, z1, z2, STONE, INFERRED)
        box(mesh, a, b, 0, 5.2, z3, end, STONE, INFERRED)
    # Sides of the court with the vaulted niches. Only the north-east one is known from photographs.
    for s, face in ((1, west(HALF)), (-1, east(-HALF))):
        a, b = NICHES[s]
        ways = [way(DOORS[0], DOOR_SPRING, DOOR_TOP), way((a, b), NICHE_SPRING, NICHE_TOP, bend='low_point'), way(DOORS[1], DOOR_SPRING, DOOR_TOP)]
        # The south-west wall is seen in photographs only beside the entrance front, where it still stands at least 5 metres high.
        stands = 6.9 if s > 0 else ((-LONG, 1.0), (2.65, 1.0), (2.7, 5.0), (LONG, 5.0))
        wall(mesh, face, -LONG, LONG, WALL_TOP, 1.0, ways, stands, INFERRED, lod, split=DOOR_SPRING)
        e = MEASURED if s > 0 else INFERRED
        rings(mesh, face, ways, (5, 10, 5), .33, e)
        if not lod:
            mixed_stones(mesh, face, -LONG, LONG, ways, DOOR_SPRING, 6.9 if s > 0 else 0, WALL_TOP, 3 + s)
        qaa.hall(mesh, face, a, b, NICHE_SPRING, NICHE_TOP, 1.0, NICHE_DEEP, 'low_point', lod, STONE, 6.9 if s > 0 else 1.0, INFERRED, roof=e)
        paved(mesh, *sorted((s * HALF, s * (HALF + NICHE_DEEP))), a, b, INFERRED, lod)
        for w in (ways[0], ways[2]):
            door(face, w, .7)
            paved(mesh, *sorted((s * HALF, s * (HALF + 1.0))), *w['low'], INFERRED, lod)
    out = 1.0
    ring_free = lambda x, z: max(abs(x), abs(z)) > out
    for x0, x1, a, b in ((-HALF, HALF, -LONG, -out), (-HALF, HALF, out, LONG - .21), (-HALF, -out, -out, out), (out, HALF, -out, out), (-HALF, -.84, LONG - .21, LONG), (.84, HALF, LONG - .21, LONG)):
        paved(mesh, x0, x1, a, b, g, lod)
    pool(mesh, lod)
    # Hall of the ruler: its front repeats the opposite one; depth and vault are guesses.
    half, thick, deep = IWAN
    face = south(-LONG)
    tall_front(mesh, face, thick, WALL_TOP, 2.4, INFERRED, lod, (-.95, .95))
    qaa.hall(mesh, face, -half, half, IWAN_SPRING, IWAN_TOP, thick, deep, 'oval', lod, STONE, None, g, roof=g)
    wall_fountain(mesh, -LONG - deep, lod)
    paved(mesh, -half, half, -LONG - deep, -LONG, g, lod)
    for sx in (-1, 1):
        for a, b in ((LONG, LONG + FRONT), (-LONG - thick, -LONG)):
            box(mesh, *sorted((sx * HALF, sx * (HALF + 1.0))), 0, WALL_TOP, a, b, STONE, g)
    # Roof over the rooms beside and behind, seen only from above.
    x0, x1, back = -HALF - 2.7, HALF + 2.7, -LONG - deep - .5
    qaa.paving(mesh, -HALF, HALF, back, -LONG - thick, WALL_TOP - .02, ROOF, g)
    qaa.paving(mesh, x0, -HALF - 1, -LONG - thick, LONG + FRONT, WALL_TOP - .02, ROOF, g)
    qaa.paving(mesh, HALF + 1, x1, -LONG - thick, LONG + FRONT, WALL_TOP - .02, ROOF, g)
    for f, a, b in ((east(x1), -LONG - thick, LONG + FRONT), (west(x0), -LONG - thick, LONG + FRONT), (north(back), -HALF, HALF), (east(HALF), back, -LONG - thick), (west(-HALF), back, -LONG - thick)):
        solid(mesh, f, a, b, 0, WALL_TOP, .4, STONE, (), None, g, lod=1, inside=False)
    for f, a, b in ((north(-LONG - thick), x0, -HALF), (north(-LONG - thick), HALF, x1), (south(LONG + FRONT), x0, -HALL[0] - .9), (south(LONG + FRONT), HALL[0] + .9, x1)):
        solid(mesh, f, a, b, 0, WALL_TOP, .4, STONE, (), None, g, lod=1, inside=False)
    place(mesh, (0, 0, 0), 180)
    return finish(mesh, lod, ROUGHNESS, limit=(1.0, 2.8), light=210)


def check(v, n, c, f):
    real = v[c[:, 3] == MEASURED]
    for x, z in ((-.97, -3.3), (.985, -3.3), (-3.375, 1.1), (-3.375, -1.3)):
        assert (np.hypot(real[:, 0] - x, real[:, 2] - z) < .01).any(), (x, z)


if __name__ == '__main__':
    save(OUT, build, check, 'Reception hall in Shobak Castle', Path(__file__).name)
