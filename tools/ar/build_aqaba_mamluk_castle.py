"""Build assets/ar/aqaba-mamluk-castle/model.glb: the castle of Aqaba as it stood in 1828-39.

Plan: survey in al-Shqour, De Meulemeester and Herremans, SHAJ X (2009), fig. 13. Look of the lost parts: the views by
Leon de Laborde (1828) and David Roberts (1839). Heights: estimated from a photograph of the gate and from those views.
Gate opening, large arch and the box over the gate: our own measurements in four photographs, scaled on the plan (about 0.2 m).
Numbers and sources: docs/ar/research/aqaba-mamluk-castle.md
Usage: python tools/ar/build_aqaba_mamluk_castle.py
"""
from pathlib import Path
import math

import numpy as np

from church import (HYPOTHETICAL, INFERRED, JOINTS, MEASURED, TIMBER, Mesh, around, box, east, finish, floor, ground, hole, north, place, save, skirt, solid,
                    south, west)
from fort import curtain, lid, skin
from solids import prism, ring

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'aqaba-mamluk-castle'

# 0 is the outer north-west corner; +X plan east, +Z plan south.
LONG, WIDE, WALL = 57.0, 56.6, 1.6
GATEHOUSE, FRONT = (20.9, 36.65), -6.9             # east corner 36.4 on the small plan, 36.65 in the frontal photograph
TURRETS = ((24.3, 3.85, 1.8), (33.75, 3.65, 1.5))     # middle, width, how far it comes out: really unequal; widths from a frontal photograph
# Arrow slits seen in the photographs, per turret: place across the front (-1 to 1 in plan x), foot, height.
# Height of the old stones that stand today, read along each turret: place across (as in SLITS), height.
# The right turret is broken off in steps. The left one is whole, but above 6.1-6.3 m its pale stones are a modern repair up to 8.0 m.
STANDS = (((-1, 5.5), (-.84, 5.77), (-.68, 5.95), (-.63, 6.12), (-.49, 6.25), (-.36, 6.44), (-.24, 6.8), (-.12, 7.06), (0, 7.09), (.09, 7.41), (.17, 7.62), (1, 7.7)),
          ((-1, 6.34), (-.45, 6.34), (-.4, 6.16), (.7, 6.13), (1, 6.05)))
SLITS = (((.22, 2.27, .36), (-.88, 2.24, .4), (.64, 5.59, .58)), ((.95, 2.3, .6), (.14, 2.27, .55), (-.81, 2.3, .5), (.18, 5.36, .66)))
PLATES = ((.76, 3.4), (-.92, 3.56))                 # round plates for the sultan's name, seen in photo 14: place across, middle
GATE = (27.7, 29.8, 2.87)                            # 2.1 m wide in the photographs; 2.2 read off the plan
BETWEEN = (26.2, 31.65)
FRONT_EDGE = 31.93                                  # the high wall between the turrets starts at the left turret (photo 14)
CORNERS = {'ne': (57.2, .2, 7.5), 'se': (57.5, 56.7, 7.5), 'sw': (.3, 56.3, 7.8)}
NW = (-.5, 6.6, -.5, 6.6)                           # drawn by Roberts as a square block that hardly comes out
YARD = (7.1, 49.7, 8.6, 49.3)
# --- Estimated heights. ---
BLOCK_TOP, TURRET_TOP, CURTAIN_TOP, TOWER_TOP, WALK = 8.8, 10.0, 8.0, 8.5, 7.0
ARCH = (2.6, 4.47)                                  # large arch over the gate: outer radius, outer top; inner crown 4.05 in the photographs
BOX = (1.23, .6, 4.68, 5.33, 5.6)                   # box over the gate, from the photographs: half width, reach, foot of the brackets, slab
BAND, STRIPES = .37, 4.44                           # rows of stone; Roberts shows them striped on the lower half

STONE, RED, PLASTER = (214, 178, 136), (190, 134, 106), (206, 176, 136)
RUBBLE, ROOF, YARD_COLOR, GROUND = (192, 158, 118), (198, 176, 142), (200, 172, 132), (204, 182, 146)
FACING, WORN, HALL, PAVING = (216, 176, 136), (192, 146, 120), (206, 178, 144), (186, 164, 134)      # wall between the turrets; faded red stones; dressed stone and paving of the hall
CELL = (166, 140, 110)                              # inside the rooms round the yard: always in shade
JOINTS[STONE] = JOINTS[FACING] = (178, 142, 104)
WOOD, DARK = (96, 70, 48), (52, 42, 34)
ROUGHNESS = {STONE: .78, RED: .76, PLASTER: .8, RUBBLE: .9, ROOF: .95, YARD_COLOR: .97, GROUND: .97, TIMBER: .8, JOINTS[STONE]: .9, WOOD: .75, DARK: .95, FACING: .78, WORN: .8, HALL: .82, PAVING: .8, CELL: .92}


def slit(u, y, evidence=INFERRED):
    return around(u, .16, y, y + .7, evidence=evidence)


def red_stones(mesh, at, long, low, high, lod, holes=(), evidence=INFERRED, seed=1, first=0.0, bends=()):
    """Rows with red stones among the pale ones, as today: about two in three. at(u, y): point and outward normal."""
    pick = np.random.default_rng(seed)
    for k in range(1, int((high - low) / BAND + .01), 2):
        a, b = low + k * BAND + .008, low + (k + 1) * BAND - .008
        u = 0.0
        while u < long - .15:
            w = min(pick.uniform(.25, .5) * (3, 1)[not lod], long - u)
            v = u + w
            clear = not any(h['y0'] < b and h['y1'] > a and h['a'] - .02 < first + v and h['b'] + .02 > first + u for h in holes)
            if clear and pick.random() < .66:
                cuts = [u + .008, *[t for t in bends if u + .02 < t < v - .02], v - .008]
                for g, h in zip(cuts, cuts[1:]):        # a stone on a curve follows its bends
                    (p, n), (q, m) = at(g + 1e-6), at(h - 1e-6)
                    c = [(p[0] + n[0] * .006, a, p[1] + n[1] * .006), (q[0] + m[0] * .006, a, q[1] + m[1] * .006), (q[0] + m[0] * .006, b, q[1] + m[1] * .006), (p[0] + n[0] * .006, b, p[1] + n[1] * .006)]
                    turn = np.cross(np.subtract(c[1], c[0]), np.subtract(c[2], c[0])) @ (n[0], 0, n[1]) > 0
                    mesh.quad(*(c if turn else c[::-1]), RED if (k * 7 + int(u * 5)) % 5 < 3 else WORN, evidence)
            u = v


def bands(mesh, face, u0, u1, low, high, lod, holes=(), evidence=INFERRED):
    at = lambda u: ((np.asarray(face.o, float) + face.a * (u0 + u))[[0, 2]], np.asarray(face.n, float)[[0, 2]])
    red_stones(mesh, at, u1 - u0, low, high, lod, holes, evidence, int(abs(u0 * 7 + u1 * 13)) + 1, u0)


def along(path, centre):
    """Point and outward normal at a length along a line on the plan."""
    p = np.asarray(path, float)
    step = np.hypot(*np.diff(p, axis=0).T)
    far = np.r_[0, np.cumsum(step)]

    def at(u):
        i = min(int(np.searchsorted(far, u, 'right')) - 1, len(step) - 1)
        q = p[i] + (p[i + 1] - p[i]) * (u - far[i]) / step[i]
        d = (p[i + 1] - p[i]) / step[i]
        n = np.array([-d[1], d[0]])
        return q, n if n @ (q - centre) > 0 else -n
    return at, far[-1], far[1:-1]


def ceiling(mesh, xs, zs, height, color, evidence):
    """Vault seen from below: height(x, z) above the floor."""
    y = np.array([[height(x, z) for z in zs] for x in xs])
    dx, dz = np.gradient(y, xs, zs)
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            k = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            v = [(xs[a], y[a, b], zs[b]) for a, b in k]
            n = [(dx[a, b], -1, dz[a, b]) for a, b in k]
            down = np.cross(np.subtract(v[1], v[0]), np.subtract(v[2], v[0]))[1] < 0
            mesh.add(v, n, [(0, 1, 2), (0, 2, 3)] if down else [(0, 2, 1), (0, 3, 2)], color, evidence)


def entrance(mesh, lod):
    """Cross-vaulted hall with benches and an inscription band, then a room with a shallow dome and the passage to the yard.
    Dressed stone and paving as in 'Aqaba Fortress Interior.jpg' (Bashar Tabbah, 2013)."""
    m, a, b, c = 28.75, FRONT + 1.6, .6, YARD[2] - .7
    n = (14, 6)[lod]
    curve = lambda p, q, k: [(p + q) / 2 - (q - p) / 2 * math.cos(math.pi * i / k) for i in range(k + 1)]
    half, spring, rise = 2.5, 2.4, 2.0
    bow = lambda t: rise * math.sqrt(max(0, 1 - t * t))
    mid, reach = (a + b) / 2, (b - a) / 2
    ceiling(mesh, curve(m - half, m + half, n), curve(a, b, n), lambda x, z: spring + max(bow((x - m) / half), bow((z - mid) / reach)), HALL, INFERRED)
    r, w = 1.55, 1.6                                # dome on corner triangles; the circle is on the plan
    dome_z, low = b + 2.55, 2.3

    def second(x, z):
        d, e = abs(x - m), abs(z - dome_z)
        if e > w:
            return low + math.sqrt(max(0, w * w - d * d))
        far = math.hypot(d, e)
        return low + 1.55 + .55 * math.sqrt(max(0, 1 - (far / r) ** 2)) if far < r else low + math.sqrt(max(0, 2 * w * w - far * far)) * 1.0
    k = (18, 8)[lod]
    ceiling(mesh, curve(m - w, m + w, k), [b, *curve(dome_z - w - .001, dome_z + w + .001, k), c], second, HALL, INFERRED)
    for side in (-1, 1):
        f = east(m - half) if side < 0 else west(m + half)
        zs = curve(a, b, n)
        for p, q in zip(zs, zs[1:]):
            f.quad(mesh, ((p, 0, 0), (q, 0, 0), (q, spring + .02 + bow((q - mid) / reach), 0), (p, spring + .02 + bow((p - mid) / reach), 0)), HALL, INFERRED)
        f.box(mesh, a, b - .2, 0, .45, 0, .55, STONE, INFERRED)                         # bench
        for y0, y1, d in ((1.95, 2.0, .05), (2.0, 2.4, .025), (2.4, 2.45, .05)):        # inscription band; its text is not copied
            f.box(mesh, a + .3, b - .5, y0, y1, 0, d, STONE, INFERRED)
        f = east(m - w) if side < 0 else west(m + w)
        zs = [b, *curve(dome_z - w, dome_z + w, k), c]
        top = lambda z: low + .02 + math.sqrt(max(0, w * w - (z - dome_z) ** 2))
        for p, q in zip(zs, zs[1:]):
            f.quad(mesh, ((p, 0, 0), (q, 0, 0), (q, top(q), 0), (p, top(p), 0)), HALL, INFERRED)
    floor(mesh, m - half, m + half, FRONT, b, .01, PAVING, INFERRED)
    floor(mesh, m - w, m + w, b, c, .01, PAVING, INFERRED)
    solid(mesh, south(b), m - half, m + half, 0, 4.5, .2, HALL, [around(m, 2 * w, 0, 3.9, rise=1.6)], None, INFERRED, lod=lod, cap=False)


def broken(mesh, path, x, width, line, away):
    """Skin of a turret: found up to the broken edge, worked out above it. line: (place across, height)."""
    p = np.asarray(path, float)
    run = p[1] - p[0]
    if np.array([-run[1], run[0]]) @ (np.asarray(away, float) - p[0]) < 0:
        p = p[::-1]
    d = np.diff(p, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    out = np.c_[-d[:, 1], d[:, 0]]
    at = np.vstack([out[:1], out]) + np.vstack([out, out[-1:]])
    at /= np.linalg.norm(at, axis=1, keepdims=True)
    y = np.interp((p[:, 0] - x) / (width / 2), *zip(*line))
    for i in range(len(p) - 1):
        (a, b), (m, n) = p[i:i + 2], at[i:i + 2]
        normal = [(m[0], 0, m[1]), (n[0], 0, n[1]), (n[0], 0, n[1]), (m[0], 0, m[1])]
        for lo, hi, e in ((0, y[i:i + 2], MEASURED), (y[i:i + 2], TURRET_TOP, INFERRED)):
            lo, hi = np.broadcast_to(lo, 2), np.broadcast_to(hi, 2)
            v = [(a[0], lo[0], a[1]), (b[0], lo[1], b[1]), (b[0], hi[1], b[1]), (a[0], hi[0], a[1])]
            good = np.cross(np.subtract(v[1], v[0]), np.subtract(v[2], v[0])) @ normal[0] > 0
            mesh.add(v, normal, [(0, 1, 2), (0, 2, 3)] if good else [(0, 2, 1), (0, 3, 2)], STONE, e)


def gatehouse(mesh, lod):
    x0, x1 = GATEHOUSE
    gate = hole(GATE[0], GATE[1], 0, GATE[2], rise=1.02, evidence=MEASURED)
    window = hole(28.0, 29.71, 5.65, 7.5)           # square opening onto the box, as it stands today
    front = north(FRONT)
    for a, b, stands in ((x0, 25.35, 5.49), (FRONT_EDGE, x1, 5.87)):             # the front stands to three heights
        solid(mesh, front, a, b, 0, BLOCK_TOP, 1.6, STONE, (), stands, INFERRED, lod=lod, courses=BAND)
    split = 8 * BAND                                # above the gate the stone is paler and pinker, below it is stained
    solid(mesh, front, 25.35, FRONT_EDGE, 0, split, 1.6, STONE, [gate], split, INFERRED, lod=lod, courses=BAND, ends=True, cap=False)
    solid(mesh, front, 25.35, FRONT_EDGE, split, BLOCK_TOP, 1.6, FACING, [window], BLOCK_TOP, INFERRED, lod=lod, courses=BAND, ends=True)
    big = hole(28.75 - ARCH[0] - .1, 28.75 + ARCH[0] + .1, 0, ARCH[1] + .1, rise=ARCH[0] + .1)
    bands(mesh, front, x0, x1, 0, STRIPES, lod, (big,))
    for face, a, b, stands in ((east(x1), FRONT, 0, 5.87), (west(x0), FRONT, 0, 5.49)):       # seen only from the front: as high as the corner there
        solid(mesh, face, a, b, 0, BLOCK_TOP, 1.4, STONE, [slit(-3.2, 5.0)], stands, INFERRED, lod=lod, courses=BAND)
        bands(mesh, face, a, b, 0, STRIPES, lod)
    solid(mesh, south(YARD[2] - .7), x0, x1, WALK, BLOCK_TOP, .7, RUBBLE, (), 0, INFERRED, lod=lod)
    for face in (east(x1), west(x0)):
        solid(mesh, face, 0, YARD[2] - .7, WALK, BLOCK_TOP, .7, RUBBLE, (), 0, INFERRED, lod=lod)
    floor(mesh, x0 + .3, x1 - .3, FRONT + .6, YARD[2] - .9, BLOCK_TOP - .75, ROOF, INFERRED)
    # Arch stones, red and pale in turn, over the plain field round the gate.
    count = 23
    for i in range(count):
        a0, a1 = math.pi * i / count, math.pi * (i + 1) / count
        centre = (28.75, ARCH[1] - ARCH[0])
        prism(mesh, ring(centre, ARCH[0] - .42, ARCH[0], a0, a1, (3, 1)[lod]), (0, 0, FRONT), (1, 0, 0), (0, 0, -1), 0, .05, STONE if i % 2 == 0 else WORN if 8 < i < 16 else RED, MEASURED)      # the red ones at the top have faded
    # Box on three brackets above the gate, for throwing things on attackers.
    half, reach, foot, under, slab = BOX
    step = (under - foot) / 3
    for u in (-1, 0, 1):
        for k in range(3):
            front.box(mesh, 28.75 + u - .14, 28.75 + u + .14, foot + step * k, foot + step * (k + 1), 0, .18 * (k + 1), STONE, MEASURED)
    front.box(mesh, 28.75 - half, 28.75 + half, under, slab, 0, reach, STONE, MEASURED)
    a, b, out = 28.75 - half + .05, 28.75 + half - .05, reach - .04
    for a, b, d0, d1 in ((a, a + .2, 0, out), (b - .2, b, 0, out), (a + .2, b - .2, out - .2, out)):
        front.box(mesh, a, b, slab, slab + 1.14, d0, d1, STONE, INFERRED, True)
    for u in (-.75, 0, .75):                        # slits in the front of the box
        front.box(mesh, 28.75 + u - .05, 28.75 + u + .05, slab + .3, slab + .9, out - .01, out + .004, DARK, HYPOTHETICAL)
    for (x, width, reach), slits, plate, left_over in zip(TURRETS, SLITS, PLATES, STANDS):
        n = (20, 10)[lod]
        curve = [(x - width / 2 * math.cos(math.pi * i / n), FRONT - reach * math.sin(math.pi * i / n) ** .8) for i in range(n + 1)]
        path = [(x - width / 2, FRONT + 1.4), *curve, (x + width / 2, FRONT + 1.4)]
        away, centre = (x - 99, FRONT + 1), np.array([x, FRONT + .6])
        broken(mesh, path, x, width, left_over, away)
        at, long, bends = along(curve, centre)
        red_stones(mesh, at, long, 0, STRIPES, lod, (), INFERRED, int(x), 0.0, bends)
        skin(mesh, [path[-1], path[0]], [(BLOCK_TOP - .8, TURRET_TOP, STONE, INFERRED)], False, outside=(x, 9))
        inner = [(x + (p - x) * .78, FRONT + 1.4 + (q - FRONT - 1.4) * .84) for p, q in path]
        skin(mesh, inner, [(TURRET_TOP - 1.0, TURRET_TOP, STONE, INFERRED)], outside=centre)
        for a, b, c, d in zip(path, path[1:], inner[1:], inner):
            mesh.quad((a[0], TURRET_TOP, a[1]), (d[0], TURRET_TOP, d[1]), (c[0], TURRET_TOP, c[1]), (b[0], TURRET_TOP, b[1]), STONE, INFERRED)
        lid(mesh, inner, TURRET_TOP - 1.0, ROOF, INFERRED)
        def spot(t, w, y, out):                     # point on the turret: t across, w sideways in metres
            a = math.acos(max(-1, min(1, -t)))
            px, pz = x - width / 2 * math.cos(a), FRONT - reach * math.sin(a) ** .8
            nx, nz = -math.cos(a) / (width / 2), -math.sin(a) / reach
            k = math.hypot(nx, nz)
            nx, nz = nx / k, nz / k
            return np.array([px + nx * out - nz * w, y, pz + nz * out + nx * w]), (nx, 0, nz)
        for t, y, tall in slits:
            quad = [spot(t, w, h, .014)[0] for w, h in ((-.07, y), (.07, y), (.07, y + tall), (-.07, y + tall))]
            normal = np.cross(quad[1] - quad[0], quad[2] - quad[0])
            mesh.quad(*(quad if normal @ spot(t, 0, y, 0)[1] > 0 else quad[::-1]), DARK, MEASURED)
        middle, n_ = spot(plate[0], 0, plate[1], 0) # plain disc: the worn writing cannot be read in the photograph
        for r0, r1, d in ((.21, .27, .05), (0, .21, .02)):
            for i in range(m := (24, 10)[lod]):
                t0, t1 = 2 * math.pi * i / m, 2 * math.pi * (i + 1) / m
                prism(mesh, [(r0 * math.cos(t0), r0 * math.sin(t0)), (r1 * math.cos(t0), r1 * math.sin(t0)), (r1 * math.cos(t1), r1 * math.sin(t1)), (r0 * math.cos(t1), r0 * math.sin(t1))][(0 if r0 else 1):],
                      tuple(middle), (n_[2], 0, -n_[0]), n_, -.10, d, STONE, MEASURED)
    front.box(mesh, 30.79, 30.89, .93, 1.25, -.01, .006, DARK, MEASURED)        # small slit in the wall beside the left turret
    # A plain room behind the opening onto the box, so that one does not look through the building.
    a, b, c, d = 27.0, 30.7, FRONT + 1.6, FRONT + 5.0
    north(d).quad(mesh, ((a, 5.3, 0), (b, 5.3, 0), (b, 8.0, 0), (a, 8.0, 0)), CELL, HYPOTHETICAL)
    east(a).quad(mesh, ((c, 5.3, 0), (d, 5.3, 0), (d, 8.0, 0), (c, 8.0, 0)), CELL, HYPOTHETICAL)
    west(b).quad(mesh, ((c, 5.3, 0), (d, 5.3, 0), (d, 8.0, 0), (c, 8.0, 0)), CELL, HYPOTHETICAL)
    mesh.quad((a, 8.0, c), (b, 8.0, c), (b, 8.0, d), (a, 8.0, d), CELL, HYPOTHETICAL)
    mesh.quad((a, 5.3, d), (b, 5.3, d), (b, 5.3, c), (a, 5.3, c), CELL, HYPOTHETICAL)
    entrance(mesh, lod)
    for x in (GATE[0] - .02, GATE[1] - .06):        # the two leaves of the gate, open
        box(mesh, x, x + .08, .03, 2.7, FRONT + 1.62, FRONT + 2.75, WOOD, HYPOTHETICAL)


def stump_end(mesh, face, u, side, high, thick):
    """Closes the end of a wall that stands to a height: without it one looks into the hollow wall when guesses are hidden. side: -1 or 1."""
    q = ((u, 0, 0), (u, 0, -thick), (u, high, -thick), (u, high, 0))
    p = [np.asarray(face.o, float) + face.a * a + np.array([0, b, 0]) + face.n * c for a, b, c in q]
    mesh.quad(*(p if np.cross(p[1] - p[0], p[2] - p[0]) @ face.a * side > 0 else p[::-1]), STONE, MEASURED)


def walls(mesh, lod):
    x0, x1 = GATEHOUSE
    e = INFERRED
    # The small windows of the three sides away from the gate are drawn with fewer corners: visitors come no closer than the yard.
    run = lambda face, a, b, stands, holes, rest=e: (curtain(mesh, face, a, b, 0, WALK, CURTAIN_TOP, WALL, STONE, lod if face.n[2] < 0 else 1, stands, rest, holes, BAND),
                                                     bands(mesh, face, a, b, 0, STRIPES, lod, holes, rest), dark(face, holes))
    def dark(face, holes):                          # the windows end at a dark sheet behind the wall
        for h in holes:
            face.quad(mesh, ((h['a'] - .3, 5.0, -WALL - .02), (h['b'] + .3, 5.0, -WALL - .02), (h['b'] + .3, 6.4, -WALL - .02), (h['a'] - .3, 6.4, -WALL - .02)), DARK, HYPOTHETICAL)
    windows = lambda a, b: [around(u, .45, 5.3, 6.0, evidence=HYPOTHETICAL) for u in np.arange(a, b, 4.4)]
    run(north(0), NW[1], x0, 3.6, windows(9, 20))
    run(north(0), x1, 54.5, 3.6, windows(38.8, 54))
    # Today's height of the south wall is not published, and the photograph through the gate shows a pale wall and a palm tree there: not measured.
    run(south(WIDE), 3, 54.5, None, windows(8, 54), HYPOTHETICAL)
    run(east(LONG), 3, 54, 3.6, windows(8, 53), HYPOTHETICAL)
    run(west(0), NW[3], 53.4, 1.0, windows(10, 52), HYPOTHETICAL)
    for face, u, side, high in ((north(0), NW[1], -1, 3.6), (north(0), 54.5, 1, 3.6), (east(LONG), 3, -1, 3.6), (east(LONG), 54, 1, 3.6), (west(0), NW[3], -1, 1.0), (west(0), 53.4, 1, 1.0)):
        stump_end(mesh, face, u, side, high, WALL)
    for face, high in ((east(x1), 5.87), (west(x0), 5.49)):
        stump_end(mesh, face, 0, 1, high, 1.4)
    for name, (x, z, across) in CORNERS.items():
        r = across / 2 / math.cos(math.pi / 8)
        path = [(x + r * math.cos(a), z + r * math.sin(a)) for a in (np.arange(8) + .5) * math.pi / 4]
        stands = {'ne': 4.5, 'se': 4.5, 'sw': 2.5}[name]
        skin(mesh, path, [(0, stands, STONE, MEASURED), (stands, TOWER_TOP, STONE, INFERRED)], False, True)
        for i in range(8):
            at, long, _ = along([path[i], path[(i + 1) % 8]], np.array([x, z]))
            red_stones(mesh, at, long, 0, STRIPES, lod, (), INFERRED, i + 3)
        inner = [(x + (p - x) * .84, z + (q - z) * .84) for p, q in path]
        skin(mesh, [*inner, inner[0]], [(TOWER_TOP - 1.1, TOWER_TOP, STONE, INFERRED)], False, outside=(x, z))
        for i in range(8):
            j = (i + 1) % 8
            a, b, c, d = path[i], path[j], inner[j], inner[i]
            mesh.quad((a[0], TOWER_TOP, a[1]), (d[0], TOWER_TOP, d[1]), (c[0], TOWER_TOP, c[1]), (b[0], TOWER_TOP, b[1]), STONE, INFERRED)
        lid(mesh, inner, TOWER_TOP - 1.1, ROOF, INFERRED)
        if name == 'ne':                            # square gun port, seen in de Laborde's view
            face = north(z - across / 2)
            face.box(mesh, x - .55, x + .55, 5.6, 6.5, 0, .012, DARK, INFERRED)
    a, b, c, d = NW
    for face, u0, u1 in ((north(c), a, b), (west(a), c, d), (south(d), a, 0), (east(b), c, 0)):
        solid(mesh, face, u0, u1, 0, CURTAIN_TOP + .2, .6, STONE, (), None, HYPOTHETICAL, lod=lod, courses=BAND)
        bands(mesh, face, u0, u1, 0, STRIPES, lod, (), HYPOTHETICAL)
    floor(mesh, a + .5, WALL + .01, c + .5, d - .5, WALK, ROOF, HYPOTHETICAL)
    floor(mesh, WALL, b - .5, c + .5, WALL + .01, WALK, ROOF, HYPOTHETICAL)
    solid(mesh, south(d), 0, b, WALK, CURTAIN_TOP + .2, .6, STONE, (), None, HYPOTHETICAL, lod=lod)
    solid(mesh, east(b), 0, d, WALK, CURTAIN_TOP + .2, .6, STONE, (), None, HYPOTHETICAL, lod=lod)


def ranges(mesh, lod):
    """Two storeys of vaulted rooms round the yard. The depth is from the plan, the fronts are partly a guess."""
    x0, x1, z0, z1 = YARD
    height = WALK
    def row(face, a, b, middles, stands, evidence, gate=None, cuts=()):
        holes = [gate] if gate else []
        for u in middles:
            holes += [around(u, 2.7, 0, 2.95, rise=1.2), around(u, .95, 4.0, 6.0, rise=.45, evidence=HYPOTHETICAL)]
        solid(mesh, face, a, b, 0, height + .35, .7, RUBBLE, holes, stands, evidence, lod=lod, cuts=cuts)
    # The rooms are on the survey plan, but nobody has published how high their fronts stand; the photograph through the gate
    # does not show the front of the south range or the left side of the yard arch where they are drawn: nothing here is called measured.
    row(south(z0), x0, x1, [9.8, 14.2, 18.6, 23.0, 34.6, 39.0, 43.4, 47.4], None, INFERRED, around(28.75, 3.2, 0, 4.0, rise=1.6),
        (28.75 - 1.249, 28.75 + 1.249))             # cut where the arch rises above what still stands, or a corner of the wall hangs into it
    for a, b in ((26.2, 27.12), (30.38, 31.3)):
        bands(mesh, south(z0), a, b, 0, 4.0, lod)
    row(west(x1), z0, z1, np.arange(10.9, 48.5, 4.4), None, INFERRED)
    row(north(z1), x0, x1, [9.5, 13.9, 18.3, 22.6, 28.4, 34.2, 38.6, 43.0, 47.3], None, INFERRED)
    row(east(x0), z0, z1, np.arange(10.9, 48.5, 4.4), None, HYPOTHETICAL)
    # Cells: walls between the rooms half way between the arches; the plan shows cells about 4.4 m apart.
    rooms = ((south(z0), (9.8, 14.2, 18.6, 23.0), 4.6), (south(z0), (34.6, 39.0, 43.4, 47.4), 4.6), (west(x1), np.arange(10.9, 48.5, 4.4), 4.4),
             (north(z1), (9.5, 13.9, 18.3, 22.6), 4.4), (north(z1), (34.2, 38.6, 43.0, 47.3), 4.4), (east(x0), np.arange(10.9, 48.5, 4.4), 4.4))
    for face, middles, deep in rooms:
        m = list(middles)
        between = [(p + q) / 2 for p, q in zip(m, m[1:])]
        for u in (m[0] - 2.2, *between, m[-1] + 2.2):
            for y0, y1 in ((0, 3.4), (3.7, 6.6)):
                for d, turn in ((-.3, 1), (.3, -1)):
                    q = ((u + d, y0, -.7), (u + d, y0, -deep), (u + d, y1, -deep), (u + d, y1, -.7))
                    face.quad(mesh, q[::-1] if turn > 0 else q, CELL, INFERRED)
    for face, a, b, deep in ((south(z0), x0, x1, 4.6), (west(x1), z0, z1, 4.4), (north(z1), x0, x1, 4.4), (east(x0), z0, z1, 4.4)):
        spans = ((a, 26.0), (31.5, b)) if face.o[2] == z0 and face.n[2] > 0 else ((a, b),)
        spans = [(p - 4.5 * (p == a), q + 4.5 * (q == b)) for p, q in spans]
        for p, q in spans:
            for y0, y1 in ((0, 3.4), (3.7, 6.6)):
                face.quad(mesh, ((p, y0, -deep), (q, y0, -deep), (q, y1, -deep), (p, y1, -deep)), CELL, INFERRED)
                face.quad(mesh, ((p, y1, -.7), (p, y1, -deep), (q, y1, -deep), (q, y1, -.7)), CELL, INFERRED)
                if y0:
                    face.quad(mesh, ((p, y0, -deep), (p, y0, -.7), (q, y0, -.7), (q, y0, -deep)), CELL, INFERRED)
    # Prayer niche of the small mosque in the middle of the south range.
    face, n = north(z1 + 4.4), (12, 6)[lod]
    arch = [(.42 * math.cos(math.pi * i / n), 1.5 + .42 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    prism(mesh, [(-.42, .3), *arch[::-1], (.42, .3)][::-1], (28.4, 0, z1 + 4.4), (-1, 0, 0), (0, 0, -1), -.05, .01, DARK, INFERRED)
    for p, q in zip(arch, arch[1:]):
        prism(mesh, [p, (p[0] * 1.25, 1.5 + (p[1] - 1.5) * 1.25), (q[0] * 1.25, 1.5 + (q[1] - 1.5) * 1.25), q], (28.4, 0, z1 + 4.4), (-1, 0, 0), (0, 0, -1), -.05, .06, STONE, INFERRED)
    for u in (-.47, .47):
        face.box(mesh, 28.4 + u - .055, 28.4 + u + .055, .3, 1.5, 0, .06, STONE, INFERRED)
    y, t = WALK, .7
    for a, b, c, d in ((WALL, GATEHOUSE[0], WALL, z0 - t), (GATEHOUSE[1], LONG - WALL, WALL, z0 - t), (WALL, LONG - WALL, z1 + t, WIDE - WALL),
                       (WALL, x0 - t, z0 - t, z1 + t), (x1 + t, LONG - WALL, z0 - t, z1 + t)):
        n = max(1, round(max(b - a, d - c) / 3))
        for i in range(n):
            p, q = i / n, (i + 1) / n
            r = (a + (b - a) * p, a + (b - a) * q, c, d) if b - a > d - c else (a, b, c + (d - c) * p, c + (d - c) * q)
            floor(mesh, *r, y, ROOF, INFERRED)


def build(lod):
    mesh = Mesh()
    gatehouse(mesh, lod)
    walls(mesh, lod)
    ranges(mesh, lod)
    n = 8
    for i in range(n):
        for j in range(n):
            w, d = (LONG - 2) / n, (WIDE - 2) / n
            floor(mesh, 1 + i * w, 1 + (i + 1) * w, 1 + j * d, 1 + (j + 1) * d, 0, YARD_COLOR, INFERRED)
    ground(mesh, (0, LONG, FRONT, WIDE), (-26, 84, -48, 80), -.05, GROUND)
    place(mesh, (28.75, 0, FRONT), 180)
    return finish(mesh, lod, ROUGHNESS, limit=(2.6, 7), light=120)


def check(v, n, c, f):
    real = v[c[:, 3] == MEASURED]
    for x in (1.05, -1.05, -7.9, 7.85):
        assert np.hypot(real[:, 0] - x, real[:, 2]).min() < .02, x
    assert abs(v[c[:, 3] >= HYPOTHETICAL][:, 1].max() - TURRET_TOP) < .02


if __name__ == '__main__':
    save(OUT, build, check, 'Aqaba Castle', Path(__file__).name)
