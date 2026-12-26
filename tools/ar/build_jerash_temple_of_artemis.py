"""Build assets/ar/jerash-temple-of-artemis/model.glb: the Temple of Artemis as it probably stood, unfinished.

The plan follows C. Warren's measured sketch of 1868 and M. Brizzi's plan (both in ADAJ 61); heights were solved from
visitors' photographs with that plan as the scale. Each constant says which. See docs/ar/research/jerash-temple-of-artemis.md.
Usage: python -X utf8 tools/ar/build_jerash_temple_of_artemis.py
"""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from build_great_temple import Mesh, shade, write_glb
from solids import fan, patch, prism, ring, round_capital, slab, sweep

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'jerash-temple-of-artemis'
MEASURED, INFERRED, HYPOTHETICAL, PLATFORM, CONTEXT = 255, 170, 85, 40, 0

# Frame: middle of the front row of columns, at the foot of their bases. +X is the visitor's right (north-north-east),
# +Z points out of the front (bearing 116.5 degrees).
# --- Warren 1868, feet and inches: 12'8", 12'4", 15'3", 12'6", 12'6"; rows 12'6" and 12'8". Photographs agree to 0.1 m. ---
COLUMN_X = (-9.90, -6.15, -2.30, 2.28, 6.19, 9.94)
ROW_Z = (0.0, -3.86, -7.64)
CELLA_X, CELLA_Z0, CELLA_Z1 = 6.80, -7.40, -34.6        # 44'7" wide and 89'7" long, outside
WALL, REAR = 1.23, 2.70                                 # 4'; back wall with the niche, read off the sketch
TOWER_Z, TOWER_D, DOOR = -10.07, 2.75, 2.38                   # 8'9" behind the wall ends; 9' deep, 8'6" wide; opening 15'7"
NICHE = 2.05                                            # half of 13'5"
# --- Brizzi's plan and text (ADAJ 61): 53.90 x 22.70 m over the mouldings, wings 2.2 m thick. ---
PODIUM_X, WING_IN, WING_Z, BACK_Z, PORCH_Z = 11.0, 8.72, 14.65, -38.4, 1.25
# --- Solved from photographs with the plan above (two photographs, 26 points, typical error 1-2 pixels). ---
SHAFT_TOP, COLUMN_H = 11.65, 13.30                      # published height 13.20 m
SHAFT_R0, SHAFT_R1, BASE_H = .745, .675, .71
CORNICE_TOP, CORNICE_LOW, WALL_FOOT, GROUND = -.45, -1.25, -3.65, -4.20
COURSE = .585
# The north side of the podium sinks towards the back: its top edge read off photograph A at eight places, 0 at z 12 to 15, .16 m at z 3, .36 m at z -5, .55 m at z -20
# (its lowest cornice line, which lies further in, 6/7 of that). Further back it is hidden, and the same depth is kept.
SAG, SAG_FROM, SAG_TO = .50, 14.65, -20.7
SAG_IN = .856                                           # its share inside the moulded edge
NICHE_SPRING, NICHE_CROWN, RELIEF_CROWN = 5.8, 7.5, 10.6
# --- Not known. ---
WALL_TOP, DOOR_H, FLOOR = 13.20, 8.6, .32
STEPS = 24
# --- Inside of the room, solved from two photographs of it (Universes in Universe, nos. 20 and 22) with the plan as the scale; +/-0.3 m. ---
SIDE_NICHES = [(z - .34, z + .34, 4.4, 5.95) for z in np.linspace(-30.2, -15.2, 6)]
REAR_NICHES = [(-4.72, -3.76, 4.2, 5.95), (3.84, 4.75, 4.2, 5.95)]
REAR_DOORS = [(-4.75, -3.55, 0, 2.15), (3.8, 5.0, 0, 2.15)]          # lintel, and an arched light above it
STAIR_DOORS = [(-4.35, -3.45, 0, 2.4), (3.8, 4.7, 0, 2.4)]           # in the towers, from the room
PORCH_NICHES = [(-5.2, -4.2, 1.6, 4.0), (4.28, 5.12, 1.6, 4.0)]      # framed recesses towards the porch
BASE, FACING = 1.5, 8.0                                              # "a high wall base", marble slabs above: published; the heights are not
# --- Great altar: 12 x 12 m, 18 m in front of the steps (Brizzi); 5.9 m north of the axis read off the plan of the sanctuary. ---
ALTAR = (5.9, 14.65 + 18 + 6, 6.0)

# (column, row) -> height to which it stands today. The front corner on the right is the lost twelfth column.
# Of the capital on (4, 1) the lower two thirds are left.
# Of its base (photographs A and B) the front left part is broken away: between these angles, counted from +x towards +z.
BROKEN_BASE = (87, 199)
STANDING = {(5, 0): .71, (4, 1): 12.45, (5, 1): SHAFT_TOP, (5, 2): 10.65}
PORCH = [(i, 0) for i in range(6)] + [(i, 1) for i in (0, 1, 4, 5)] + [(0, 2), (5, 2)]
# Top of the side walls today: (from z, to z, height), read off photographs of either side.
SOUTH = ((-34.6, -33.8, 5.7), (-33.8, -32, 5.3), (-32, -30.4, 5.9), (-30.4, -29.2, 7.1), (-29.2, -27.8, 7.7), (-27.8, -15.5, 8.2), (-15.5, -13.8, 7.4),
         (-13.8, -11, 6.7), (-11, -8.5, 5.8), (-8.5, -7.4, .6))
NORTH = ((-34.6, -33.1, 8.0), (-33.1, -32, 8.2), (-32, -31, 8.7), (-31, -30, 9.3), (-30, -29.1, 9.9), (-29.1, -23.4, 10.4), (-23.4, -15.5, 9.9),
         (-15.5, -14.7, 8.9), (-14.7, -10.9, 7.0), (-10.9, -8.5, 6.0), (-8.5, -7.4, .6))

STONE = (226, 190, 148)
CARVED = (222, 196, 160)
WALLING = [(224, 188, 146), (216, 178, 136), (230, 198, 158), (208, 172, 134)]
PODIUM = [(222, 194, 160), (212, 182, 146), (230, 204, 172)]
JOINT = (150, 118, 88)
ROOF = (214, 196, 166)
WOOD = (104, 70, 44)
PAVING = (206, 188, 160)
CAPITAL = (221, 196, 160)        # the capitals are darker today than the shafts
SHAFT = (227, 190, 148)          # turned drums: no courses of blocks on them
SHAFT_PALE = (223, 197, 160)
SHAFT_ORANGE, SHAFT_DEEP = (225, 186, 142), (221, 180, 136)
# Tone of each drum from the foot up, read off the sunny side of the columns in photograph A: P pale, S as most, O orange, D deep orange.
DRUMS = {(0, 0): 'ODDDDD', (1, 0): 'OOSOOD', (2, 0): 'PPPSDO', (3, 0): 'PSSSOO', (4, 0): 'SOSSSO', (4, 1): 'OOSPSS', (5, 1): 'SPPSPP', (5, 2): 'OOOOSS'}
TONES = {'P': SHAFT_PALE, 'S': SHAFT, 'O': SHAFT_ORANGE, 'D': SHAFT_DEEP}
DRUM_JOINT = (151, 119, 88)
HOLE = (44, 36, 30)
MARBLE = (228, 222, 212)
YELLOW = (206, 170, 112)
PURPLE = (150, 120, 124)
VERDE = (74, 104, 84)
ROUGHNESS = {STONE: .85, CARVED: .8, JOINT: .95, ROOF: .92, WOOD: .7, PAVING: .95, SHAFT: .85, CAPITAL: .88, SHAFT_PALE: .85, SHAFT_ORANGE: .85, SHAFT_DEEP: .85, DRUM_JOINT: .95, HOLE: .95, MARBLE: .4, YELLOW: .4, PURPLE: .4, VERDE: .35, **{c: .9 for c in WALLING + PODIUM}}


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


def column(mesh, x, z, lod, top, drums='PSSSSP'):
    """Attic base without a plinth, plain shaft, Corinthian capital. top: height still standing. drums: their tones, from the foot up."""
    e = lambda y: MEASURED if y <= top + 1e-6 else INFERRED
    sides = (28, 14)[lod]
    foot = [(0, 1.02), (.05, 1.03), (.16, 1.03), (.24, .98), (.27, .89), (.38, .86), (.47, .90), (.50, .93), (.58, .93), (.63, .86), (BASE_H, SHAFT_R0)]
    if top > BASE_H + .01:
        mesh.lathe(x, z, foot, CARVED, MEASURED, sides)
    else:
        broken_base(mesh, x, z, foot, lod)
    size = lambda y: SHAFT_R0 - (SHAFT_R0 - SHAFT_R1) * ((y - BASE_H) / (SHAFT_TOP - BASE_H)) ** 1.5
    joints = np.linspace(BASE_H, SHAFT_TOP, 7)                  # six drums; the photographs show five to seven
    cuts = sorted({*joints.round(4), round(min(max(top, BASE_H + .02), SHAFT_TOP), 4)})
    if lod:                                                     # from afar neighbours of one tone are one piece
        tone = lambda y: drums[int(np.searchsorted(joints[1:-1], y))]
        cuts = [y for k, y in enumerate(cuts) if k in (0, len(cuts) - 1) or y not in joints.round(4) or tone(y - .1) != tone(y + .1)]
    for a, b in zip(cuts, cuts[1:]):
        color = TONES[drums[int(np.searchsorted(joints[1:-1], (a + b) / 2))]]
        mesh.lathe(x, z, [(a, size(a)), (b, size(b))], color, e(b), sides)
    if not lod:
        for y in joints[1:-1]:
            mesh.lathe(x, z, [(y - .008, size(y) + .003), (y + .008, size(y) + .003)], DRUM_JOINT, e(y), sides)
    mesh.lathe(x, z, [(SHAFT_TOP - .16, SHAFT_R1 + .005), (SHAFT_TOP - .11, .735), (SHAFT_TOP - .03, .735), (SHAFT_TOP, .69)], CARVED, e(SHAFT_TOP), sides)
    capital(mesh, x, z, SHAFT_TOP, COLUMN_H, SHAFT_R1, lod, MEASURED if top >= COLUMN_H - .1 else INFERRED, .89, top if SHAFT_TOP < top < COLUMN_H - .1 else None)


def broken_base(mesh, x, z, foot, lod):
    """Base of the lost column: what is left of it is measured, the missing part of the ring worked out."""
    a, b = np.radians(BROKEN_BASE)
    at = lambda t, y, q: (x + q * np.cos(t), y, z + q * np.sin(t))
    slope = np.gradient([q for _, q in foot], [y for y, _ in foot])
    for t0, t1, n, e in ((b - 2 * np.pi, a, (20, 10)[lod], MEASURED), (a, b, (10, 5)[lod], INFERRED)):
        ts = np.linspace(t1, t0, n + 1)                         # to the visitor's right, seen from outside
        patch(mesh, [[at(t, y, q) for y, q in foot] for t in ts], [[(np.cos(t), -k, np.sin(t)) for k in slope] for t in ts], CARVED, e)
    ts = np.linspace(b - 2 * np.pi, a, (20, 10)[lod] + 1)
    fan(mesh, [at(t, BASE_H, SHAFT_R0) for t in ts[::-1]], (0, 1, 0), CARVED, MEASURED)
    m = (a + b) / 2
    for (y0, q0), (y1, q1) in zip(foot, foot[1:]):              # the broken face
        mesh.quad(at(b, y0, q0), at(a, y0, q0), at(a, y1, q1), at(b, y1, q1), CARVED, MEASURED)


def ashlar(mesh, at, normal, u0, u1, y0, y1, lod, colors, level, seed=0, course=COURSE):
    """Face of squared blocks with open joints. at(u, y, out) gives a point; level(u, y) the evidence of a block."""
    rng = np.random.default_rng(seed)
    n = max(1, round((y1 - y0) / course))
    flip = np.dot(np.cross(at(1, 0, 0) - at(0, 0, 0), [0, 1, 0]), normal) < 0

    def tile(a, b, lo, hi, out, color, e):
        p = [at(a, lo, out), at(b, lo, out), at(b, hi, out), at(a, hi, out)]
        mesh.quad(*(p[::-1] if flip else p), color, e)
    for r in range(n):
        lo, hi = y0 + (y1 - y0) * r / n, y0 + (y1 - y0) * (r + 1) / n
        u, k = u0, 0
        while u < u1 - .05:
            w = (rng.uniform(1.0, 1.9) if k else rng.uniform(.6, 1.5)) * (1, 3)[lod]
            v = u1 if u1 - u - w < .5 else u + w
            e = level((u + v) / 2, hi)
            tile(u, v, lo, hi, 0, JOINT, e)
            tile(u + .012, v - .012, lo + .012, hi - .012, .018, colors[rng.integers(len(colors))], e)
            u, k = v, k + 1


def plane(mesh, at, normal, u0, u1, y0, y1, color, level, holes=(), cuts_u=(), cuts_y=()):
    """Flat wall with square openings; the shader draws its courses."""
    us = sorted({u0, u1, *(k for h in holes for k in h[:2] if u0 < k < u1), *(k for k in cuts_u if u0 < k < u1)})
    ys = sorted({y0, y1, *(k for h in holes for k in h[2:4] if y0 < k < y1), *(k for k in cuts_y if y0 < k < y1)})
    flip = np.dot(np.cross(at(1, 0, 0) - at(0, 0, 0), [0, 1, 0]), normal) < 0
    for a, b in zip(us, us[1:]):
        for lo, hi in zip(ys, ys[1:]):
            u, y = (a + b) / 2, (lo + hi) / 2
            if any(h[0] < u < h[1] and h[2] < y < h[3] for h in holes):
                continue
            p = [at(a, lo, 0), at(b, lo, 0), at(b, hi, 0), at(a, hi, 0)]
            mesh.quad(*(p[::-1] if flip else p), color, level(u, hi))


def recess(mesh, at, normal, hole, depth, back, color, evidence):
    """Sides and back of a square opening in a wall."""
    a, b, lo, hi = hole
    flip = np.dot(np.cross(at(1, 0, 0) - at(0, 0, 0), [0, 1, 0]), normal) < 0
    ring_ = [(a, lo), (b, lo), (b, hi), (a, hi)]
    for (u0, v0), (u1, v1) in zip(ring_, ring_[1:] + ring_[:1]):
        p = [at(u0, v0, 0), at(u0, v0, -depth), at(u1, v1, -depth), at(u1, v1, 0)]
        mesh.quad(*(p if flip else p[::-1]), color, evidence)
    p = [at(u, y, -depth) for u, y in ring_]
    mesh.quad(*(p[::-1] if flip else p), back, evidence)


def facing(mesh, at, normal, u0, u1, holes, bays):
    """Marble slabs on a wall of the room. Holes for their clamps prove them; the coloured fields are only a guess."""
    out = lambda d: (lambda u, y, o: at(u, y, o + d))
    known = lambda u, y: INFERRED
    plane(mesh, out(.05), normal, u0, u1, 0, BASE - .12, CARVED, known, holes)
    for lo, hi, d in ((BASE - .12, BASE, .10), (FACING - .14, FACING, .08)):
        for y, k in ((lo, -1), (hi, 1)):
            p = [at(u0, y, 0), at(u0, y, d), at(u1, y, d), at(u1, y, 0)]
            up = np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[1]))[1]
            if not any(h[2] < y < h[3] for h in holes):
                mesh.quad(*(p if up * k > 0 else p[::-1]), CARVED, INFERRED)
        plane(mesh, out(d), normal, u0, u1, lo, hi, CARVED, known, [h for h in holes if h[2] < lo and h[3] > hi])
    plane(mesh, out(.03), normal, u0, u1, BASE, FACING - .14, MARBLE, known, holes)
    for a, b, lo, hi, color in bays:
        if not any(h[0] < b and h[1] > a and h[2] < hi and h[3] > lo for h in holes):
            plane(mesh, out(.045), normal, a, b, lo, hi, color, lambda u, y: HYPOTHETICAL)


def height_at(profile, z):
    return next(h for a, b, h in profile if a - 1e-6 <= z <= b + 1e-6)


def sag(z):
    return SAG * np.clip((SAG_FROM - np.asarray(z, float)) / (SAG_FROM - SAG_TO), 0, 1)


def side_walls(mesh, lod):
    for s, profile in ((-1, SOUTH), (1, NORTH)):
        outer, inner = s * CELLA_X, s * (CELLA_X - WALL)
        # Below the floor that was planned the wall goes on down to the walk on the podium, as photograph A shows; today that floor is missing beside it.
        zs = np.linspace(CELLA_Z1, CELLA_Z0, 9)
        for a, b in zip(zs, zs[1:]):
            low = [CORNICE_TOP - (sag(z) * SAG_IN if s > 0 else 0) - .02 for z in (a, b)]
            q = [(outer, low[1], b), (outer, low[0], a), (outer, 0, a), (outer, 0, b)]
            mesh.quad(*(q if s > 0 else q[::-1]), WALLING[0], MEASURED)
        level = lambda z, y: MEASURED if y <= height_at(profile, z) + .15 else (INFERRED if y <= SHAFT_TOP else HYPOTHETICAL)
        ashlar(mesh, lambda z, y, o: np.array([outer + s * o, y, z]), (s, 0, 0), CELLA_Z1, CELLA_Z0, 0, WALL_TOP - .9, lod, WALLING, level, 3 + s)
        at, inward = lambda z, y, o: np.array([inner - s * o, y, z]), (-s, 0, 0)
        steps = [round(h / COURSE) * COURSE for _, _, h in profile]
        plane(mesh, at, inward, CELLA_Z1 + REAR, CELLA_Z0, 0, WALL_TOP - .9, WALLING[0], level, SIDE_NICHES, [a for a, _, _ in profile], [*steps, SHAFT_TOP])
        for h in SIDE_NICHES:
            recess(mesh, at, inward, h, .45, WALLING[1], WALLING[2], level((h[0] + h[1]) / 2, h[3]))
        middle = [(h[0] + h[1]) / 2 for h in SIDE_NICHES]
        bays = [(m - 1.3 + k, m - .2 + k, 1.75, 4.1, (YELLOW, PURPLE)[(i + j) % 2]) for i, m in enumerate(middle) for j, k in enumerate((0, 1.5))]
        bays += [(m + .75, m + 2.25, 4.4, 5.95, YELLOW) for m in middle[:-1]] + [(m - .9, m + .9, 6.3, 7.6, PURPLE) for m in middle]
        facing(mesh, at, inward, CELLA_Z1 + REAR, TOWER_Z - TOWER_D, SIDE_NICHES, bays)
        for a, b, h in profile:                                 # broken edges and the tops of the standing wall
            x0, x1 = sorted((outer, inner))
            h = round(h / COURSE) * COURSE
            mesh.quad((x0, h, b), (x1, h, b), (x1, h, a), (x0, h, a), WALLING[1], MEASURED)
        steps = [round(h / COURSE) * COURSE for _, _, h in profile]
        for (a, b, _), h0, h1 in zip(profile, steps, steps[1:]):
            if abs(h1 - h0) > .01:
                x0, x1 = sorted((outer, inner))
                p = [(x0, min(h0, h1), b), (x1, min(h0, h1), b), (x1, max(h0, h1), b), (x0, max(h0, h1), b)]
                mesh.quad(*(p if h0 > h1 else p[::-1]), WALLING[1], MEASURED)
        # The end of the wall beside the porch, and the flat corner pilasters.
        x0, x1 = sorted((outer + s * .10, inner - s * .02))
        for y0, y1, e in ((0, .6, MEASURED), (.6, SHAFT_TOP, INFERRED)):       # its facing is broken away
            mesh.box((x0, y0, CELLA_Z0 - 1.3), (x1, y1, CELLA_Z0 + .02), WALLING[0], e)
        mesh.box((x0 - .08, 0, CELLA_Z0 - 1.35), (x1 + .08, .45, CELLA_Z0 + .10), CARVED, MEASURED)
        for t0, t1, out in ((0, .08, .06), (.08, .84, .03), (.84, 1, .16)):
            mesh.box((x0 - out, SHAFT_TOP + 1.55 * t0 - .9 * t0, CELLA_Z0 - 1.3 - out), (x1 + out, SHAFT_TOP + .65 * t1, CELLA_Z0 + .02 + out), CARVED, HYPOTHETICAL)
        back = height_at(profile, CELLA_Z1 + .5)
        x0, x1 = sorted((outer - s * .2, outer + s * .10))
        for y0, y1, e in ((0, back, MEASURED), (back, SHAFT_TOP, INFERRED), (SHAFT_TOP, WALL_TOP - .9, HYPOTHETICAL)):
            mesh.box((x0, y0, CELLA_Z1 - .10), (x1, y1, CELLA_Z1 + 1.5), WALLING[0], e)


def rear_wall(mesh, lod):
    """Back wall with the niche of the goddess; its inner face stands to about 8 metres."""
    x, z = CELLA_X - WALL, CELLA_Z1 + REAR
    level = lambda u, y: MEASURED if y <= 8.2 else (INFERRED if y <= SHAFT_TOP else HYPOTHETICAL)
    ashlar(mesh, lambda u, y, o: np.array([u, y, CELLA_Z1 - o]), (0, 0, -1), -CELLA_X, CELLA_X, 0, WALL_TOP - .9, lod, WALLING,
           lambda u, y: MEASURED if y <= 5.3 else (INFERRED if y <= SHAFT_TOP else HYPOTHETICAL), 11)
    r = NICHE
    at, ahead = lambda u, y, o: np.array([u, y, z + o]), (0, 0, 1)
    for k, (a, b) in enumerate(((-x, -r), (r, x))):
        d, w = REAR_DOORS[k], REAR_NICHES[k]
        light = (d[0] + .1, d[1] - .1, 2.8, 3.5)
        plane(mesh, at, ahead, a, b, 0, WALL_TOP - .9, WALLING[0], level, [d, w], (), [8.2, SHAFT_TOP])
        recess(mesh, at, ahead, d, .7, HOLE, WALLING[2], MEASURED)
        recess(mesh, at, ahead, w, .45, WALLING[1], WALLING[2], MEASURED)
        m, q = (light[0] + light[1]) / 2, (light[1] - light[0]) / 2
        half = [(m + q * np.cos(t), light[2] + q * np.sin(t) * 1.2) for t in np.linspace(0, np.pi, (13, 7)[lod])]
        fan(mesh, [(u, y, z + .052) for u, y in half], (0, 0, 1), HOLE, MEASURED)       # the arched light over the lintel
        facing(mesh, at, ahead, a, b, [d, w], [(a + .15, a + .9, 1.75, 5.9, PURPLE)] if k else [(b - .9, b - .15, 1.75, 5.9, PURPLE)])
    n = (14, 8)[lod]
    rise = NICHE_CROWN - NICHE_SPRING
    arc = [(r * np.cos(t), NICHE_SPRING + rise * np.sin(t)) for t in np.linspace(np.pi, 0, n + 1)]
    fan(mesh, [(u, y, z) for u, y in arc] + [(r, 9.0, z), (-r, 9.0, z)], (0, 0, 1), WALLING[0], MEASURED)
    ashlar(mesh, lambda u, y, o: np.array([u, y, z + o]), (0, 0, 1), -r, r, 9.0, WALL_TOP - .9, 1, WALLING, lambda u, y: INFERRED if y <= SHAFT_TOP else HYPOTHETICAL, 17)
    top = FACING - .14
    fan(mesh, [(u, y, z + .03) for u, y in arc] + [(r, top, z + .03), (-r, top, z + .03)], (0, 0, 1), MARBLE, INFERRED)
    mesh.box((-r, top, z + .001), (r, FACING, z + .08), CARVED, INFERRED)
    deep = z - 1.6
    edge = [(-r, 1.6)] + arc + [(r, 1.6)]
    for (u0, v0), (u1, v1) in zip(edge, edge[1:]):
        mesh.quad((u0, v0, deep), (u0, v0, z), (u1, v1, z), (u1, v1, deep), WALLING[1], MEASURED)
    fan(mesh, [(u, y, deep) for u, y in edge], (0, 0, 1), WALLING[1], MEASURED)
    mesh.box((-r, 0, deep), (r, 1.6, z + .02), CARVED, INFERRED)
    # The relieving arch above it still stands free.
    m = (13, 7)[lod]
    for i in range(m):
        t0, t1 = np.pi * i / m, np.pi * (i + 1) / m
        prism(mesh, ring((0, RELIEF_CROWN - 2.35), 1.75, 2.35, t0, t1, 1), (0, 0, z), (1, 0, 0), (0, 0, 1), -.4, .03, WALLING[i % 4], MEASURED)


def door_wall(mesh, lod):
    """Two stair towers with the great doorway between them. They stand to about 5.4 and 7 metres."""
    x = CELLA_X - WALL
    for s, stands in ((-1, 7.0), (1, 5.4)):
        a, b = sorted((s * DOOR, s * x))
        level = lambda u, y: MEASURED if y <= stands else (INFERRED if y <= SHAFT_TOP else HYPOTHETICAL)
        ashlar(mesh, lambda u, y, o: np.array([u, y, TOWER_Z + o]), (0, 0, 1), a, b, 0, WALL_TOP - .9, lod, WALLING, level, 19 + s)
        at, inward, door = lambda u, y, o: np.array([u, y, TOWER_Z - TOWER_D - o]), (0, 0, -1), STAIR_DOORS[(s + 1) // 2]
        plane(mesh, at, inward, a, b, 0, WALL_TOP - .9, WALLING[0], level, [door], (), [stands, SHAFT_TOP])
        recess(mesh, at, inward, door, .7, HOLE, WALLING[2], MEASURED)
        facing(mesh, at, inward, a, b, [door], [])
        # Framed recess towards the porch, filled with blocks.
        u0, u1, y0, y1 = PORCH_NICHES[(s + 1) // 2]
        mesh.box((u0, y0, TOWER_Z), (u1, y1, TOWER_Z + .022), WALLING[1], MEASURED)
        for c0, c1 in ((u0 - .24, u0), (u1, u1 + .24)):
            mesh.box((c0, y0 - .02, TOWER_Z), (c1, y1, TOWER_Z + .11), CARVED, MEASURED)
        mesh.box((u0 - .30, y1, TOWER_Z), (u1 + .30, y1 + .55, TOWER_Z + .16), CARVED, MEASURED)
        mesh.box((u0 - .30, y0 - .30, TOWER_Z), (u1 + .30, y0 - .02, TOWER_Z + .10), CARVED, MEASURED)
        for y0, y1, e in ((0, stands, MEASURED), (stands, DOOR_H, INFERRED)):
            q = s * DOOR
            p = [(q, y0, TOWER_Z), (q, y0, TOWER_Z - TOWER_D), (q, y1, TOWER_Z - TOWER_D), (q, y1, TOWER_Z)]
            mesh.quad(*(p if s < 0 else p[::-1]), WALLING[2], e)
        # Moulded frame of the great door. The ancient one was taken away in the 5th century.
        for out, wide in ((.12, .55), (.22, .22)):
            u0, u1 = sorted((s * DOOR, s * (DOOR + wide)))
            mesh.box((u0, 0, TOWER_Z), (u1, DOOR_H + wide, TOWER_Z + out), CARVED, HYPOTHETICAL)
        u0, u1 = sorted((s * .02, s * DOOR))
        mesh.box((u0, .03, TOWER_Z - .75), (u1, DOOR_H, TOWER_Z - .66), WOOD, HYPOTHETICAL)
        for c0, c1 in ((u0, u0 + .26), (u1 - .26, u1)):
            mesh.box((c0, .03, TOWER_Z - .67), (c1, DOOR_H, TOWER_Z - .57), WOOD, HYPOTHETICAL)
        for y in (.03, 2.75, 5.45, DOOR_H - .34):
            mesh.box((u0 + .26, y, TOWER_Z - .67), (u1 - .26, y + .34, TOWER_Z - .57), WOOD, HYPOTHETICAL)
    mesh.box((-DOOR, DOOR_H, TOWER_Z - TOWER_D), (DOOR, WALL_TOP - .9, TOWER_Z), WALLING[0], HYPOTHETICAL)
    mesh.box((-DOOR - .55, DOOR_H, TOWER_Z), (DOOR + .55, DOOR_H + .55, TOWER_Z + .12), CARVED, HYPOTHETICAL)
    mesh.box((-DOOR - .95, DOOR_H + .75, TOWER_Z), (DOOR + .95, DOOR_H + 1.15, TOWER_Z + .5), CARVED, HYPOTHETICAL)


def crown(mesh):
    """Plain moulding and flat roof terrace. That priests went up there is certain; its height is not."""
    x, z0, z1 = CELLA_X, CELLA_Z0, CELLA_Z1
    y = WALL_TOP - .9
    path = [(-x, z0), (x, z0), (x, z1), (-x, z1), (-x, z0)]
    sweep(mesh, path, [(.02, y), (.06, y + .10), (.06, y + .42), (.20, y + .52), (.20, y + .62), (.42, y + .74), (.42, y + .9)], CARVED, HYPOTHETICAL, caps=False)
    mesh.box((-x - .02, WALL_TOP - .02, z1 - .02), (x + .02, WALL_TOP + .001, z0 + .02), ROOF, HYPOTHETICAL)
    sweep(mesh, path, [(.42, WALL_TOP), (-.02, WALL_TOP)], CARVED, HYPOTHETICAL, caps=False)
    mesh.box((-x + .02, y - .05, z1 + .1), (x - .02, y + .02, z0 - .02), WOOD, HYPOTHETICAL)
    for s in (-1, 1):                                           # low parapet
        a, b = sorted((s * (x + .02), s * (x - .38)))
        mesh.box((a, WALL_TOP, z1), (b, WALL_TOP + .8, z0), WALLING[0], HYPOTHETICAL)
    for z in (z0, z1 + .4):
        mesh.box((-x + .38, WALL_TOP, z - .4), (x - .38, WALL_TOP + .8, z), WALLING[0], HYPOTHETICAL)


CROWN = ((CORNICE_LOW, .02), (CORNICE_LOW + .10, .10), (CORNICE_LOW + .22, .12), (CORNICE_LOW + .40, .20), (CORNICE_LOW + .56, .36), (CORNICE_LOW + .62, .44), (CORNICE_TOP, .46))
FOOT = ((GROUND, .46), (GROUND + .22, .46), (GROUND + .24, .38), (GROUND + .34, .36), (GROUND + .46, .16), (WALL_FOOT + .03, .04))


def podium(mesh, lod):
    """The podium, its north side lowered as it is today."""
    own = Mesh()
    podium_level(own, lod)
    for v, n, c, f in zip(own.v, own.n, own.c, own.f):
        x = v[:, 0]
        edge = SAG_IN + (1 - SAG_IN) * np.clip((x - 11) / .46, 0, 1)
        side = np.where(v[:, 2] < BACK_Z + 1.25, np.clip((x + 11) / 22, 0, 1) * edge,       # the hidden back runs evenly from the level south side to the north side,
                        np.where(v[:, 2] > PORCH_Z - .01, np.clip((x - WING_IN + .46) / 3.2, 0, 1), np.where(x > 6.7, edge, 0)))       # and so does the top of the arm beside the steps
        drop = np.where(v[:, 1] < -.01, side * sag(v[:, 2]), 0)
        mesh.add(np.c_[v[:, 0], v[:, 1] - drop, v[:, 2]], n, f - f.min(), c[:, :3], c[0, 3])


def podium_level(mesh, lod):
    x, w, front, back, porch = PODIUM_X, WING_IN, WING_Z, BACK_Z, PORCH_Z
    parts = [([(-x, back), (-x, front)], MEASURED), ([(-x, front), (-w, front)], MEASURED), ([(-w, front), (-w, porch)], MEASURED),
             ([(w, porch), (w, front)], MEASURED), ([(w, front), (x, front)], MEASURED), ([(x, front), (x, -20.7)], MEASURED), ([(x, -20.7), (x, back)], INFERRED),
             ([(x, back), (-x, back)], INFERRED)]
    whole = [(-x, back + 1), (-x, front), (-w, front), (-w, porch)], [(w, porch), (w, front), (x, front), (x, -20.7)], [(x, -20.7), (x, back), (-x, back), (-x, back + 1)]
    for k, (path, e) in enumerate(zip(whole, (MEASURED, MEASURED, INFERRED))):
        for profile in (CROWN, FOOT):
            sweep(mesh, path, [(o, y) for y, o in profile], CARVED, e if profile is CROWN else INFERRED, caps=False)       # the foot is under the ground today
    for k, ((a, b), e) in enumerate(parts):
        a, b = np.array(a, float), np.array(b, float)
        run = np.linalg.norm(b - a)
        d = (b - a) / run
        n = (-d[1], d[0])
        ashlar(mesh, lambda u, y, o: np.array([a[0] + d[0] * u + n[0] * o, y, a[1] + d[1] * u + n[1] * o]), (n[0], 0, n[1]), 0, run, WALL_FOOT, CORNICE_LOW, lod, PODIUM,
               lambda u, y: e, 31 + k, .60)
    ashlar(mesh, lambda u, y, o: np.array([u, y, porch + o]), (0, 0, 1), -w, w, GROUND, 0, lod, PODIUM, lambda u, y: MEASURED, 41, .60)
    # Tops: the wings and the walk around the building, half a metre below the columns.
    top, o = CORNICE_TOP, .46
    for x0, x1, z0, z1, e in ((-x - o, -w + o, porch, front + o, MEASURED), (w - o, x + o, porch, front + o, MEASURED),
                              (-x - o, -9.95 - 1.05, back - o, porch, MEASURED), (9.95 + 1.05, x + o, -20.7, porch, MEASURED),
                              (9.95 + 1.05, x + o, back - o, -20.7, INFERRED), (-11, 11, back - o, back + 1.2, INFERRED)):
        zs = np.linspace(z0, z1, max(2, round((z1 - z0) / 4) + 1))
        for a, b in zip(zs, zs[1:]):
            mesh.quad((x0, top, b), (x1, top, b), (x1, top, a), (x0, top, a), PAVING, e)
    # The walk between the edge and the walls. It is stone today; the floor that was to lie on it at the level of the columns is not.
    zs = np.linspace(back + 1.2, CELLA_Z0, 9)
    for a, b in zip(zs, zs[1:]):
        for x0, x1 in ((-11, -CELLA_X), (CELLA_X, 11)):
            mesh.quad((x0, top, b), (x1, top, b), (x1, top, a), (x0, top, a), PAVING, MEASURED if x0 < 0 or a > -20.7 else INFERRED)
    for s in (-1, 1):                                           # the course of blocks that carries the columns
        ashlar(mesh, lambda u, y, q: np.array([s * (11.0 + q), y, u]), (s, 0, 0), back + 1.2, porch, top, 0, lod, PODIUM, lambda u, y: MEASURED if u > -9 else INFERRED, 43 + s, .45)
    ashlar(mesh, lambda u, y, q: np.array([u, y, back + 1.2 - q]), (0, 0, -1), -11, 11, top, 0, lod, PODIUM, lambda u, y: INFERRED, 47, .45)
    for a, b in ((-11, -w), (w, 11)):
        mesh.quad((a, top, porch), (b, top, porch), (b, 0, porch), (a, 0, porch), PODIUM[0], MEASURED)
    for x0, x1, z0, z1, e in ((-11, 11, CELLA_Z0, porch, MEASURED), (-11, -CELLA_X, back + 1.2, CELLA_Z0, INFERRED), (CELLA_X, 11, back + 1.2, CELLA_Z0, INFERRED),
                              (-CELLA_X, CELLA_X, back + 1.2, CELLA_Z1, INFERRED), (-5.57, 5.57, TOWER_Z - TOWER_D, CELLA_Z0, INFERRED)):
        nx, nz = max(1, round((x1 - x0) / 2.2)), max(1, round((z1 - z0) / 2.2))
        for i in range(nx):
            for j in range(nz):
                a, b, c, d = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx, z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz
                mesh.quad((a, 0, d), (b, 0, d), (b, 0, c), (a, 0, c), PAVING, e)


def room_floor(mesh):
    """Pieces of green verde antico were found. The pale bands between the slabs are a guess."""
    x, z0, z1 = CELLA_X - WALL, CELLA_Z1 + REAR, TOWER_Z - TOWER_D
    mesh.quad((-x, 0, z1), (x, 0, z1), (x, 0, z0), (-x, 0, z0), VERDE, INFERRED)
    lay = lambda a, b, c, d: mesh.quad((a, .012, d), (b, .012, d), (b, .012, c), (a, .012, c), MARBLE, HYPOTHETICAL)
    for a, b in ((-x, -x + .5), (-1.95, -1.70), (1.70, 1.95), (x - .5, x)):
        lay(a, b, z0, z1)
    for z in np.linspace(z0 + .15, z1 - .15, 7):
        for a, b in ((-x + .5, -1.95), (-1.70, 1.70), (1.95, x - .5)):
            lay(a, b, z - .12, z + .12)


def altar(mesh):
    """Only its lowest course, which was found. Its upper part, a tower with half columns, is known from a few reused stones and is not drawn."""
    x, z, r = ALTAR
    path = [(x - r, z - r), (x - r, z + r), (x + r, z + r), (x + r, z - r), (x - r, z - r)]
    sweep(mesh, path, [(.0, GROUND), (.0, GROUND + .26), (-.05, GROUND + .30), (-.10, GROUND + .42), (-.22, GROUND + .50), (-.24, GROUND + .58)], CARVED, INFERRED, caps=False)
    q = r - .24
    mesh.quad((x - q, GROUND + .58, z + q), (x + q, GROUND + .58, z + q), (x + q, GROUND + .58, z - q), (x - q, GROUND + .58, z - q), PAVING, INFERRED)


def stairs(mesh):
    """The flight between the wings was taken away in the 6th century: its width is known, its steps are not."""
    rise, tread, half = -GROUND / STEPS, .42, STEPS // 2
    landing = (WING_Z - .2 - PORCH_Z) - tread * (STEPS - 1)
    for i in range(STEPS - 1):
        front = PORCH_Z + tread * (STEPS - 1 - i) + (landing if i < half else 0)
        low, w = GROUND + rise * i, WING_IN
        back = PORCH_Z if i == STEPS - 2 else PORCH_Z + tread * (STEPS - 2 - i) + (landing if i + 1 < half else 0)
        mesh.quad((-w, low, front), (w, low, front), (w, low + rise, front), (-w, low + rise, front), CARVED, INFERRED)
        mesh.quad((-w, low + rise, front), (w, low + rise, front), (w, low + rise, back), (-w, low + rise, back), CARVED, INFERRED)


def build(lod):
    mesh = Mesh()
    for i, row in PORCH:
        column(mesh, COLUMN_X[i], ROW_Z[row], lod, STANDING.get((i, row), COLUMN_H), DRUMS.get((i, row), 'PSSSSP'))
    side_walls(mesh, lod)
    rear_wall(mesh, lod)
    door_wall(mesh, lod)
    crown(mesh)
    podium(mesh, lod)
    stairs(mesh)
    room_floor(mesh)
    altar(mesh)
    mesh.quad((-26, GROUND, 52), (26, GROUND, 52), (26, GROUND, -50), (-26, GROUND, -50), PAVING, CONTEXT)
    return shade(mesh, (2.6, 6.0)[lod], ROUGHNESS)


def check(v, n, c, f):
    assert np.isfinite(v).all() and f.max() < len(v)
    tri = v[f]
    face = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    flipped = (np.einsum('ij,ij->i', face, n[f].mean(1)) < 0) & (np.linalg.norm(face, axis=1) > 1e-7)
    assert flipped.mean() < .002, f'{flipped.sum()} triangles face the wrong way'
    solid = v[c[:, 3] == MEASURED]
    for i, row in PORCH:                                        # what stands today must stay where it was measured
        near = solid[(np.hypot(solid[:, 0] - COLUMN_X[i], solid[:, 2] - ROW_Z[row]) < 1.04) & (solid[:, 1] > .1)]
        top = STANDING.get((i, row), COLUMN_H)
        assert abs((near[:, 0].min() + near[:, 0].max()) / 2 - COLUMN_X[i]) < .08 and near[:, 1].max() <= COLUMN_H + .05
        assert abs(near[:, 1].max() - top) < .85, (i, row, near[:, 1].max())


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(1) as pool:
        lods = list(pool.map(build, (0, 1)))
    for item in lods:
        check(*item[:4])
    write_glb(OUT / 'model.glb', lods, {
        'license': 'Original geometry for TouRathi, from published measurements and openly licensed photographs',
        'evidence': 'COLOR_0 alpha: 255 measured, 170 inferred, 85 hypothetical, 40 surviving platform, 0 viewer-only ground',
        'detail': 'TEXCOORD_0: x ambient occlusion, y roughness'}, 'Temple of Artemis', 'build_jerash_temple_of_artemis.py')
    print('model.glb', (OUT / 'model.glb').stat().st_size, 'bytes; triangles', [len(x[3]) for x in lods], 'vertices', [len(x[0]) for x in lods])
