"""Build assets/ar/maan-petra-temple-winged-lions/model.glb: the Temple of the Winged Lions in Petra, 1st century AD.

Plan: Q. Dasouqi in Corbett and Green, ADAJ 61, fig. 2. Columns inside: drawing for S. Twaissi, 2014. Front: reconstruction by
C. Kanellopoulos, scaled drawing. Upper floor, windows, niches, curtained platform and marble: Universes in Universe. Numbers: docs/ar/research/maan-petra-temple-winged-lions.md
Usage: python tools/ar/build_maan_petra_temple_winged_lions.py
"""
import math
from pathlib import Path

import numpy as np

from build_mafraq_umm_al_jimal_west_church import head, round_steps
from church import CONTEXT, HYPOTHETICAL, INFERRED, JOINTS, MEASURED, Mesh, around, box, east, finish, floor, hole, north, roof_face, save, solid, south, west
from solids import abacus, prism, round_capital, slab, square_pier, sweep, tube

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'maan-petra-temple-winged-lions'

# 0 is the middle of the doorway, on the outer line of the front wall and the floor of the hall.
# +X to the right of a visitor who looks in (east), +Z towards the visitor (south).
HALF, DEEP = 8.69, -17.1
WEST_IN, EAST_IN, NORTH_IN, SOUTH_IN = -7.85, 8.0, -16.25, -1.5
R, TALL = .355, 5.80
PODIUM = (-3.5, 3.6, -14.25, -8.5, 1.33)
SLOT = (-.4, .55, -11.65)
STAIRS = ((-3.05, -2.1), (2.15, 3.1))
# x, z, height that still stands above the floor of the hall
FREE = ((-5.48, -13.70, 3.36), (-5.40, -11.20, 2.0), (-5.40, -8.74, 3.24), (-5.58, -6.33, 2.35), (-5.52, -3.78, 1.0),
        (5.62, -13.73, 2.97), (5.56, -11.25, 1.5), (5.67, -8.87, 2.67), (5.66, -6.34, 1.5), (5.70, -3.89, 1.0))
LIONS = ((-3.52, -14.16, 3.0), (-1.39, -14.23, 2.0), (1.39, -14.30, 2.0), (3.62, -14.26, 2.99), (-3.51, -12.33, 3.02), (-3.52, -10.53, 3.0),
         (-3.46, -8.74, 3.32), (3.59, -12.42, 2.0), (3.59, -10.61, 2.0), (3.63, -8.76, 3.21), (-1.52, -8.75, 1.64), (1.61, -8.80, 2.36))
ENGAGED = (*((WEST_IN + .1, z, 2.6) for z in (-13.63, -11.25, -8.77, -6.26)), (WEST_IN + .1, -3.80, 1.0), (WEST_IN + .1, -15.9, 2.6), (WEST_IN + .1, -1.6, 1.0),
           *((x, NORTH_IN - .1, 2.4) for x in (-5.52, -3.11, -.98, 1.0, 3.16, 5.49)), (EAST_IN - .05, -15.95, 2.4), (EAST_IN - .05, -13.73, 2.4), (EAST_IN - .05, -11.25, 2.1),
           (EAST_IN - .05, -8.83, 2.0), (EAST_IN - .05, -6.33, 1.8), (EAST_IN - .05, -3.93, 1.4), (EAST_IN - .05, -1.6, .6),
           *((x, SOUTH_IN - .05, .5) for x in (-5.54, 5.68)))
DOOR, DOOR_HIGH = 2.2, 11.39
# Porch: two great columns between the ends of the side walls.
PORCH, EDGE, LOW = 8.65, 9.0, -4.0        # front of the beam, front of the platform, ground below it
GREAT, GREAT_R, GREAT_TALL, ANTA = 2.80, .75, 13.73, (8.02, 1.53)
BEAM, FRIEZE, CORNICE, APEX = 14.90, 16.23, 16.78, 19.36
OVER = .62                                # overhang of the cornice
def steps(*runs, start):
    """Broken top of a wall: runs of (end, height), one after the other from start."""
    out, a = [], start
    for b, y in runs:
        out += [(a + .01 if out else a, y), (b, y)]
        a = b
    return tuple(out)


# Tops of the walls as they stand today, read stone by stone in the matched photo (4.5 cm per pixel). Heights above the floor of the hall.
W_STANDS = steps((-5.2, 3.15), (-3.3, 3.05), (-1.5, 2.6), (0, 1.2), start=DEEP)
E_STANDS = steps((-16.2, 2.42), (-7.0, 2.2), (-5.9, 1.95), (-5.2, 1.7), (-4.2, 2.1), (-3.4, 1.25), (-2.6, 1.13), (0, 1.33), start=DEEP)
S_STANDS = steps((-3.4, 1.2), (2.7, .05), (6.5, .72), (HALF, .76), start=-HALF)
N_STANDS = ((-HALF, 3.1), (-5.0, 2.95), (1.5, 2.9), (HALF, 2.45))        # partly hidden behind the columns
# The walls under the porch. Between x -5.35 and -4.25 the front is open down to the ground.
FRONT_STANDS = steps((-8.15, -2.27), (-7.1, -1.9), (-6.2, -1.72), (-5.35, -2.4), (-4.25, LOW), (-3.5, -2.32), (-1.5, -1.8), (-.4, -3.0), (1.35, -2.75), (2.9, -3.0), (4.9, -3.3), (HALF, -3.6), start=-HALF)
RIGHT_STANDS = steps((1.0, -1.5), (1.6, -1.95), (2.5, -2.3), (3.25, -2.57), (4.1, -1.38), (5.0, -2.03), (6.4, -2.2), (7.5, -2.66), (EDGE, -3.2), start=0)
LEFT_STANDS = -3.6                        # on the plan, not visible in the photo: only its lowest row counts as found
STUB = steps((.9, 1.3), (PORCH - ANTA[1], 0), start=0)                  # the east wall runs on past the front of the hall
# --- Not known in size: niches between the wall columns, upper floor with columns and windows, ceiling. ---
NICHE_W, NICHE_LOW, NICHE_TOP, NICHE_DEEP = .8, 1.2, 2.5, .22
GALLERY, CEILING = TALL + .69, 12.2
WINDOW_Z, WINDOW = (-12.45, -10.0, -7.55, -5.1), (1.2, 7.9, 10.6)

STONE, CARVED, PLAIN = (224, 189, 165), (234, 200, 176), (216, 180, 154)
PAVING, SAND = (220, 188, 164), (214, 182, 158)
JOINTS[STONE] = (178, 142, 118)
# The hall was plastered and painted bright red, green, yellow, black and white; which colour was where is not known.
STUCCO, RED, YELLOW, GREEN, BLACK = (234, 224, 204), (158, 62, 44), (206, 160, 72), (92, 120, 84), (52, 48, 46)
MARBLE, DARK_MARBLE, WOOD, TILE = (232, 228, 220), (66, 64, 64), (104, 72, 48), (176, 112, 82)
ROUGHNESS = {STONE: .84, CARVED: .8, PLAIN: .86, PAVING: .88, SAND: .97, JOINTS[STONE]: .92, STUCCO: .7, RED: .6, YELLOW: .6, GREEN: .6, BLACK: .6, MARBLE: .4, DARK_MARBLE: .4, WOOD: .75, TILE: .88}


def broken_top(mesh, face, stands, thick):
    """Upper side of what still stands, seen when the rebuilt part is hidden."""
    for (a, y0), (b, y1) in zip(stands, stands[1:]):
        if b - a > .02 and y0 not in (LOW, .05, 0):
            face.quad(mesh, ((a, y0, 0), (b, y1, 0), (b, y1, -thick), (a, y0, -thick)), STONE, MEASURED)
        elif b - a <= .02 and abs(y1 - y0) > .02:       # side of a step
            face.quad(mesh, ((b, y1, 0), (b, y1, -thick), (b, y0, -thick), (b, y0, 0)), STONE, MEASURED)


def shaft(mesh, x, z, y0, y1, r, lod, stands, foot, paint=None):
    """Round shaft on a moulded foot; the drums up to `stands` are there today. paint: colours of its lost plaster, below and above."""
    n = (20, 10)[lod]
    core = r - .012 if paint else r
    slab(mesh, (x, z), r * 1.42, r * 1.42, y0, y0 + foot * .35, 0, CARVED, MEASURED if stands else INFERRED)
    e = MEASURED if stands else INFERRED
    mesh.lathe(x, z, [(y0 + foot * t, r * s) for t, s in ((.35, 1.36), (.5, 1.4), (.62, 1.3), (.7, 1.16), (.8, 1.22), (.92, 1.16), (1, 1))], CARVED, e, n)
    if stands:
        mesh.lathe(x, z, [(y0 + foot - .01, core), (y0 + stands - .01, core), (y0 + stands, 0)], CARVED, MEASURED, n)
    if paint:
        for a, b, color in ((y0 + foot, y0 + 1.9, paint[0]), (y0 + 1.9, y1, paint[1])):
            mesh.lathe(x, z, [(a, r), (b, r)], color, HYPOTHETICAL if color != STUCCO else INFERRED, n)
    else:
        mesh.lathe(x, z, [(y0 + max(foot, stands), r), (y1, r)], CARVED, INFERRED, n)


def blob(mesh, centre, axes, lod, color, evidence, fine=False):
    """Rounded lump with three half axes; bodies, heads and feathers of the lions are made of them."""
    m = np.array(axes, float).T
    if np.linalg.det(m) < 0:
        m[:, 2] *= -1
    n, rows = ((5, 3), (8, 4))[bool(fine and not lod)]
    points = [(0, 1.0, 0)] + [(math.sin(a) * math.cos(b), math.cos(a), math.sin(a) * math.sin(b))
                              for a in np.linspace(0, math.pi, rows + 1)[1:-1] for b in np.linspace(0, 2 * math.pi, n, False)] + [(0, -1.0, 0)]
    faces = [(0, 1 + (k + 1) % n, 1 + k) for k in range(n)]
    for i in range(rows - 2):
        a = 1 + i * n
        for k in range(n):
            j = (k + 1) % n
            faces += [(a + k, a + j, a + n + k), (a + j, a + n + j, a + n + k)]
    last = len(points) - 1
    faces += [(last, last - n + k, last - n + (k + 1) % n) for k in range(n)]
    p = np.array(points)
    normal = p @ np.linalg.inv(m)
    mesh.add(np.asarray(centre, float) + p @ m.T, normal / np.linalg.norm(normal, axis=1, keepdims=True), faces, color, evidence)


def lion_capital(mesh, x, z, y0, y1, r, lod):
    """Capital with a winged lion at each corner in place of the scroll: head with mane, forelegs, feathered wings along both sides."""
    h, n, e = y1 - y0, (24, 12)[lod], INFERRED
    mesh.lathe(x, z, [(y0, r * 1.06), (y0 + .05 * h, r * 1.12), (y0 + .10 * h, r)], STUCCO, e, n)
    mesh.lathe(x, z, [(y0 + .10 * h, r), (y0 + .5 * h, r * 1.02), (y0 + .74 * h, r * 1.16), (y0 + .86 * h, r * 1.36)], RED, e, n)
    up = np.array([0, 1.0, 0])
    for q in range(4):
        a = math.pi / 4 + q * math.pi / 2
        ray = lambda t: np.array([math.cos(t), 0, math.sin(t)])
        out, side = ray(a), ray(a + math.pi / 2)
        at = lambda d, y, w=0.0: np.array([x, y0 + y * h, z]) + out * d * r + side * w * r
        put = lambda c, o, u, w, fine=True: blob(mesh, c, (out * o * r, up * u * r, side * w * r), lod, STUCCO, e, fine)
        put(at(1.16, .46), .36, .52, .33)                  # chest
        put(at(1.50, .67), .25, .44, .40)                  # mane
        put(at(1.74, .69), .24, .20, .19)                  # head
        if not lod:
            put(at(1.98, .635), .20, .115, .14)            # muzzle
            for s in (-1, 1):
                put(at(1.66, .80, s * .15), .05, .09, .045, False)
                tube(mesh, [at(1.36, .44, s * .17), at(1.60, .27, s * .18), at(1.52, .09, s * .18)], np.array([.12, .085, .07]) * r, 6, STUCCO, e)
                put(at(1.63, .06, s * .18), .16, .06, .09, False)
        for s in (-1, 1):
            for i in range(1 if lod else 5):               # long feathers, the lowest almost level, the highest steep
                t0, t1 = a + s * (.20 + .02 * i), a + s * (.76 - .09 * i)
                p = np.array([x, y0 + (.42 + .05 * i) * h, z]) + ray(t0) * r * 1.16
                w = np.array([x, y0 + (.36 + .125 * i if not lod else .66) * h, z]) + ray(t1) * r * (1.12 + .055 * i)
                long, face = (w - p) / 2, ray((t0 + t1) / 2)
                across = np.cross(long / np.linalg.norm(long), face)
                blob(mesh, (p + w) / 2, (long * 1.2, across * r * (.15 if not lod else .3), face * r * .10), lod, STUCCO, e)
    abacus(mesh, x, z, r * 1.5, y0 + .86 * h, y1, 0, lod, STUCCO, e)


def inner_wall(mesh, face, u0, u1, stands, niches, windows, lod):
    """Inside of a wall: the stone that stands, and in front of it painted plaster with shallow niches."""
    line = lambda u: float(np.interp(u, *zip(*stands)))
    holes = [around(u, NICHE_W, NICHE_LOW, NICHE_TOP, rise=NICHE_W / 2) for u in niches]
    marks = {u0, u1, *(s[0] for s in stands if u0 < s[0] < u1)}
    for h in (*holes, *windows):
        w = (h['b'] - h['a']) / 2
        n = round_steps(w, lod) if h in windows else 6      # windows: the same steps as solid(), so that no slit is left
        marks |= {h['a'], h['b']} | {h['a'] + w - w * math.cos(math.pi * i / n) for i in range(1, n)}
    marks = sorted(m for m in marks if u0 - 1e-6 <= m <= u1 + 1e-6)
    d, back = 0, -NICHE_DEEP
    for a, b in zip(marks, marks[1:]):
        m = (a + b) / 2
        niche = next((h for h in holes if h['a'] < m < h['b']), None)
        window = next((h for h in windows if h['a'] < m < h['b']), None)
        deep = back - .02 if niche else -.015
        face.quad(mesh, ((a, 0, deep), (b, 0, deep), (b, line(b), deep), (a, line(a), deep)), STONE, MEASURED)
        for y0, y1, color in ((0, .85, YELLOW), (.85, .93, BLACK), (.93, 2.75, RED), (2.75, 2.95, GREEN), (2.95, CEILING, STUCCO)):
            e = INFERRED if color == STUCCO else HYPOTHETICAL
            gap = next((h for h in (niche, window) if h and y0 < h['y1'] and y1 > h['y0']), None)
            if not gap:
                face.quad(mesh, ((a, y0, d), (b, y0, d), (b, y1, d), (a, y1, d)), color, e)
                continue
            if y0 < gap['y0']:
                face.quad(mesh, ((a, y0, d), (b, y0, d), (b, gap['y0'], d), (a, gap['y0'], d)), color, e)
            if y1 > gap['y1'] - gap['rise']:
                face.quad(mesh, ((a, head(gap, a), d), (b, head(gap, b), d), (b, y1, d), (a, y1, d)), color, e)
        if niche:
            p, q = head(niche, a), head(niche, b)
            face.quad(mesh, ((a, NICHE_LOW, back), (b, NICHE_LOW, back), (b, q, back), (a, p, back)), STUCCO, HYPOTHETICAL)
            face.quad(mesh, ((a, p, d), (a, p, back), (b, q, back), (b, q, d)), STUCCO, HYPOTHETICAL)
            face.quad(mesh, ((a, NICHE_LOW, back), (a, NICHE_LOW, d), (b, NICHE_LOW, d), (b, NICHE_LOW, back)), STUCCO, HYPOTHETICAL)
    for h in holes:
        t = h['y1'] - h['rise']
        face.quad(mesh, ((h['a'], NICHE_LOW, d), (h['a'], NICHE_LOW, back), (h['a'], t, back), (h['a'], t, d)), STUCCO, HYPOTHETICAL)
        face.quad(mesh, ((h['b'], NICHE_LOW, back), (h['b'], NICHE_LOW, d), (h['b'], t, d), (h['b'], t, back)), STUCCO, HYPOTHETICAL)
        face.box(mesh, h['a'] - .08, h['b'] + .08, NICHE_LOW - .10, NICHE_LOW, 0, .10, STUCCO, HYPOTHETICAL)


def idol(mesh, face, u, y):
    """The stone with two eyes that was found in the temple; its place is not known."""
    face.box(mesh, u - .15, u + .15, y, y + .42, -.16, -.06, CARVED, HYPOTHETICAL)
    for s in (-1, 1):
        face.box(mesh, u + s * .07 - .045, u + s * .07 + .045, y + .25, y + .31, -.06, -.04, STUCCO, HYPOTHETICAL)
        face.box(mesh, u + s * .07 - .018, u + s * .07 + .018, y + .262, y + .298, -.04, -.034, BLACK, HYPOTHETICAL)
    face.box(mesh, u - .02, u + .02, y + .11, y + .25, -.06, -.035, STUCCO, HYPOTHETICAL)


def hall(mesh, lod):
    e, top = HYPOTHETICAL, CORNICE
    light = [around(z, *WINDOW, rise=WINDOW[0] / 2, evidence=HYPOTHETICAL) for z in WINDOW_Z]
    solid(mesh, west(-HALF), DEEP, 0, 0, top, WEST_IN + HALF + .015, STONE, light, W_STANDS, e, lod=lod, inside=False, ends=True)
    solid(mesh, east(HALF), DEEP, 0, 0, top, HALF - EAST_IN + .015, STONE, light, E_STANDS, e, lod=lod, inside=False, ends=True)
    solid(mesh, north(DEEP), -HALF + .15, HALF - .15, 0, top, NORTH_IN - DEEP, STONE, (), N_STANDS, e, lod=lod, inside=False)
    door = hole(-DOOR, DOOR, 0, DOOR_HIGH, evidence=INFERRED)
    solid(mesh, south(0), -HALF + .15, HALF - .15, 0, top, -SOUTH_IN + .015, STONE, [door], S_STANDS, e, lod=lod, inside=False)
    for f, stands, thick in ((west(-HALF), W_STANDS, WEST_IN + HALF - .02), (east(HALF), E_STANDS, HALF - EAST_IN - .02), (north(DEEP), N_STANDS, NORTH_IN - DEEP - .02), (south(0), S_STANDS, -SOUTH_IN - .02)):
        broken_top(mesh, f, stands, thick)
    # The hill falls away beside the front of the hall. Its foot goes down with it instead of ending in the air; the depth is a guess.
    for f in (west(-HALF), east(HALF)):
        for a, b, low in ((-7.5, -4.5, -.6), (-4.5, -2.0, -1.0), (-2.0, 0, -1.5)):
            f.quad(mesh, ((a, low, 0), (b, low, 0), (b, 0, 0), (a, 0, 0)), STONE, HYPOTHETICAL)
    middle = lambda places: [(a + b) / 2 for a, b in zip(places, places[1:])]
    sides = middle(sorted(z for x, z, _ in ENGAGED if x < WEST_IN + .2))
    inner_wall(mesh, east(WEST_IN), NORTH_IN, SOUTH_IN, W_STANDS, sides, light, lod)
    inner_wall(mesh, west(EAST_IN), NORTH_IN, SOUTH_IN, E_STANDS, middle(sorted(z for x, z, _ in ENGAGED if x > EAST_IN - .1)), light, lod)
    places = middle(sorted(x for x, z, _ in ENGAGED if z < NORTH_IN))
    inner_wall(mesh, south(NORTH_IN), WEST_IN, EAST_IN, N_STANDS, places, (), lod)
    idol(mesh, south(NORTH_IN), places[len(places) // 2], NICHE_LOW)
    for a, b in ((WEST_IN, -DOOR), (DOOR, EAST_IN)):
        inner_wall(mesh, north(SOUTH_IN), a, b, S_STANDS, (), (), lod)
    north(SOUTH_IN).quad(mesh, ((-DOOR, DOOR_HIGH, 0), (DOOR, DOOR_HIGH, 0), (DOOR, CEILING, 0), (-DOOR, CEILING, 0)), STUCCO, e)
    for x, z, stands in (*FREE, *ENGAGED):          # the ones against the walls are half hidden, so they stay coarse
        rough = 1 if lod or (x, z, stands) in ENGAGED else 0
        shaft(mesh, x, z, 0, TALL - .73, R, rough, stands, .25, (RED if rough == 0 else YELLOW, STUCCO))
        if lod:                                     # seen from far away: only the outline of the capital
            mesh.lathe(x, z, [(TALL - .73, R * 1.08), (TALL - .4, R * 1.15), (TALL - .1, R * 1.45)], STUCCO, INFERRED, 8)
            slab(mesh, (x, z), R * 1.5, R * 1.5, TALL - .1, TALL, 0, STUCCO, INFERRED)
        else:
            round_capital(mesh, x, z, TALL - .73, TALL, R, rough, STUCCO, INFERRED)
    for x, z, stands in LIONS:
        shaft(mesh, x, z, 0, TALL - .73, R, lod, stands, .25, (GREEN, STUCCO))
        lion_capital(mesh, x, z, TALL - .73, TALL, R, lod)
    # Beams over the rows; those over the platform carried a canopy.
    y0, y1, w = TALL, TALL + .55, .33
    for a, b, c, d in ((-5.5 - w, -5.5 + w, NORTH_IN, SOUTH_IN), (5.64 - w, 5.64 + w, NORTH_IN, SOUTH_IN), (-3.5 - w, -3.5 + w, -14.25 - w, -8.75 + w), (3.6 - w, 3.6 + w, -14.25 - w, -8.75 + w),
                       (-3.5 + w, 3.6 - w, -14.25 - w, -14.25 + w), (-3.5 + w, 3.6 - w, -8.78 - w, -8.78 + w)):
        box(mesh, a, b, y0, y1 - .12, c, d, STUCCO, e)
        box(mesh, a - .02, b + .02, y1 - .12, y1, c - .01, d + .01, GREEN, e)
        box(mesh, a - .07, b + .07, y1, y1 + .14, c - .02, d + .02, STUCCO, e)
    # Upper floor over the side aisles, with columns above the lower ones.
    for a, b, x in ((WEST_IN, -5.5 - w, -5.5), (5.64 + w, EAST_IN, 5.64)):
        box(mesh, a, b, GALLERY - .16, GALLERY, NORTH_IN, SOUTH_IN, WOOD, e)
        for z in np.linspace(NORTH_IN + .5, SOUTH_IN - .5, 9 if lod == 0 else 0):
            box(mesh, a, b, TALL + .02, GALLERY - .16, z - .11, z + .11, WOOD, e)
        for _, z, _ in FREE[:5]:
            shaft(mesh, x, z, GALLERY, CEILING - 1.05, R * .82, 1, 0, .2, (STUCCO, STUCCO))
            round_capital(mesh, x, z, CEILING - 1.05, CEILING - .45, R * .82, 1, STUCCO, e)
        box(mesh, x - .28, x + .28, CEILING - .45, CEILING + .02, NORTH_IN, SOUTH_IN, STUCCO, e)
    box(mesh, WEST_IN, EAST_IN, CEILING, CEILING + .12, NORTH_IN, SOUTH_IN, WOOD, e)
    for z in np.linspace(NORTH_IN + .6, SOUTH_IN - .6, 13 if lod == 0 else 0):
        box(mesh, -5.22, 5.36, CEILING - .24, CEILING, z - .12, z + .12, WOOD, e)
    x0, x1, z0, z1, h = PODIUM
    (a0, a1), (b0, b1), back = *STAIRS, z1 - 1.25
    for a, b, c, d in ((x0, SLOT[0], z0, back), (SLOT[1], x1, z0, back), (SLOT[0], SLOT[1], SLOT[2], back), (x0, a0, back, z1), (a1, b0, back, z1), (b1, x1, back, z1)):
        box(mesh, a, b, 0, h - .16, c, d, STONE, MEASURED)
        box(mesh, a, b, h - .16, h, c, d, CARVED, MEASURED)
    # Black and white marble in geometric patterns is recorded; this chequer with small squares is an example.
    n = 12
    size = (x1 - x0 - .6) / n
    for i in range(n):
        for j in range(7):
            u, v = x0 + .3 + size * i, z0 + .35 + size * j
            if v + size > back or (u + size > SLOT[0] and u < SLOT[1] and v < SLOT[2]):
                continue
            dark = (i + j) % 2
            floor(mesh, u, u + size, v, v + size, h + .008, (MARBLE, DARK_MARBLE)[dark], e)
            if not lod:
                c, d, k = u + size / 2, v + size / 2, size * .3
                mesh.quad((c - k, h + .012, d), (c, h + .012, d + k), (c + k, h + .012, d), (c, h + .012, d - k), (DARK_MARBLE, MARBLE)[dark], e)
    for a, b in STAIRS:
        for k in range(5):
            box(mesh, a, b, 0, h * (k + 1) / 6, z1 - 1.25 * (k + 1) / 5, z1 - 1.25 * k / 5, PLAIN, MEASURED)
    floor(mesh, WEST_IN, EAST_IN, NORTH_IN, SOUTH_IN, 0, PAVING, INFERRED)
    floor(mesh, -DOOR, DOOR, SOUTH_IN, 0, 0, PAVING, INFERRED)


def porch(mesh, lod):
    e = HYPOTHETICAL
    for s in (-1, 1):
        face = (west, east)[s > 0](s * HALF)
        solid(mesh, face, 0, PORCH - ANTA[1], 0, FRIEZE, 1.2, STONE, (), STUB if s > 0 else None, e, lod=lod)
        solid(mesh, face, 0, EDGE, LOW, -.02, 1.3, STONE, (), RIGHT_STANDS if s > 0 else LEFT_STANDS, INFERRED, lod=lod, ends=True)
        square_pier(mesh, s * ANTA[0], PORCH, ANTA[1], ANTA[1], 0, GREAT_TALL, lod, STONE, CARVED, INFERRED)
        x, z = s * GREAT, PORCH - .77
        shaft(mesh, x, z, 0, GREAT_TALL - 1.64, GREAT_R, lod, 0, .65)
        round_capital(mesh, x, z, GREAT_TALL - 1.64, GREAT_TALL, GREAT_R * .97, lod, CARVED, INFERRED)
        for i in range(0 if lod else 24):       # flutes on the upper part of the shaft
            a = 2 * math.pi * i / 24
            q = lambda t, r, y: (x + r * math.cos(t), y, z + r * math.sin(t))
            k, r0, r1 = .045, GREAT_R - .01, GREAT_R + .025
            for t0, t1, p, w in ((a - k, a, r0, r1), (a, a + k, r1, r0)):
                mesh.quad(q(t0, p, 4.4), q(t0, p, GREAT_TALL - 1.7), q(t1, w, GREAT_TALL - 1.7), q(t1, w, 4.4), CARVED, INFERRED)
        box(mesh, s * (HALF - 1.2), s * HALF, GREAT_TALL, FRIEZE + .02, PORCH - ANTA[1] - .02, PORCH - .01, STONE, INFERRED)
        # Pilasters of the door frame.
        square_pier(mesh, s * (DOOR + .55), .32, 1.1, .32, 0, DOOR_HIGH, lod, STONE, CARVED, INFERRED)
    face = south(0)
    w = DOOR + 1.2
    face.box(mesh, -w, w, DOOR_HIGH, DOOR_HIGH + .8, 0, .30, STONE, INFERRED)
    face.box(mesh, -w, w, DOOR_HIGH + .8, DOOR_HIGH + 1.75, 0, .24, STONE, INFERRED)
    face.box(mesh, -w - .2, w + .2, DOOR_HIGH + 1.75, DOOR_HIGH + 2.1, 0, .5, CARVED, INFERRED)
    for i in range(5):                          # grooved blocks with round shields between them
        c = -2.88 + 1.44 * i
        for j in range(3):
            face.box(mesh, c - .29 + .2 * j, c - .11 + .2 * j, DOOR_HIGH + .8, DOOR_HIGH + 1.75, .24, .31, CARVED, INFERRED)
        if i < 4:
            n = (20, 10)[lod]
            prism(mesh, [(.4 * math.cos(2 * math.pi * k / n), .4 * math.sin(2 * math.pi * k / n)) for k in range(n)], (c + .72, DOOR_HIGH + 1.275, .24), (1, 0, 0), (0, 0, 1), 0, .08, CARVED, INFERRED)
    # Beam, frieze and cornice over the front; the building keeps the same height all round.
    inner = PORCH - ANTA[1]
    sweep(mesh, [(-HALF, PORCH), (HALF, PORCH)], [(0, GREAT_TALL), (0, BEAM - .25), (.10, BEAM - .1), (.10, BEAM), (0, BEAM + .02), (0, FRIEZE)], STONE, INFERRED, caps=False)
    turn, edge = PORCH - 1.0, [(0, FRIEZE), (.06, FRIEZE + .02), (.10, FRIEZE + .15), (.32, FRIEZE + .22), (.55, FRIEZE + .36), (OVER, CORNICE), (0, CORNICE)]
    sweep(mesh, [(-HALF, turn), (-HALF, PORCH), (HALF, PORCH), (HALF, turn)], edge, CARVED, INFERRED, caps=False)
    sweep(mesh, [(HALF, turn), (HALF, DEEP), (-HALF, DEEP), (-HALF, turn)], edge, CARVED, e, caps=False)
    for i in range(0 if lod else 72):
        c = -HALF + .12 + (2 * HALF - .24) * i / 71
        south(PORCH).box(mesh, c - .07, c + .07, FRIEZE + .03, FRIEZE + .16, .08, .2, CARVED, INFERRED)
    for i in range(10):
        a, b = -HALF + 2 * HALF * i / 10, -HALF + 2 * HALF * (i + 1) / 10
        mesh.quad((a, GREAT_TALL, inner), (b, GREAT_TALL, inner), (b, GREAT_TALL, PORCH), (a, GREAT_TALL, PORCH), STONE, INFERRED)
        mesh.quad((b, GREAT_TALL, inner), (a, GREAT_TALL, inner), (a, FRIEZE, inner), (b, FRIEZE, inner), STONE, INFERRED)
        for j in range(4):
            floor(mesh, a, b, EDGE * j / 4, EDGE * (j + 1) / 4, 0, PAVING, INFERRED)
    gable(mesh, HALF, PORCH, lod)
    solid(mesh, south(EDGE), -HALF + .01, HALF - .01, LOW, -.02, 2.2, STONE, (), FRONT_STANDS, INFERRED, lod=lod)
    solid(mesh, north(0), -HALF, HALF, LOW, -.02, .8, STONE, (), None, INFERRED, lod=lod, ends=True)     # closes the rooms under the porch towards the hall; hidden in the photo
    broken_top(mesh, south(EDGE), FRONT_STANDS, 2.2)
    broken_top(mesh, east(HALF), RIGHT_STANDS, 1.3)
    broken_top(mesh, east(HALF), STUB, 1.2)
    broken_top(mesh, west(-HALF), ((0, LEFT_STANDS), (EDGE, LEFT_STANDS)), 1.3)


def gable(mesh, half, z, lod):
    """Low triangular gable whose sloping edge rests on the end of the level cornice, and the tiled roof behind it."""
    wide = half + OVER
    k = (APEX - .55 - CORNICE) / wide
    line = lambda x, h: CORNICE + k * (wide - x) + h
    field = [(-half, CORNICE), (half, CORNICE), (half, line(half, .05)), (0, line(0, .05)), (-half, line(half, .05))]
    prism(mesh, field, (0, 0, z), (1, 0, 0), (0, 0, 1), -.8, 0, STONE, INFERRED)
    prism(mesh, field, (0, 0, DEEP), (1, 0, 0), (0, 0, 1), 0, .8, STONE, HYPOTHETICAL)
    front, back = z - .78, DEEP - .5
    for s in (1, -1):
        for h0, h1, out in ((0, .2, .25), (.2, .34, .5), (.34, .55, .68)):
            prism(mesh, [(0, line(0, h0)), (s * wide, line(wide, h0)), (s * wide, line(wide, h1)), (0, line(0, h1))], (0, 0, z), (1, 0, 0), (0, 0, 1), -.8, out, CARVED, INFERRED)
        p = [(s * wide, line(wide, .14), front), (s * wide, line(wide, .14), back), (0, line(0, .14), back), (0, line(0, .14), front)]
        roof_face(mesh, p if s > 0 else [p[1], p[0], p[3], p[2]], lod, HYPOTHETICAL, TILE, WOOD)
        prism(mesh, [(0, line(0, 0)), (s * wide, line(wide, 0)), (s * wide, line(wide, .15)), (0, line(0, .15))], (0, 0, back), (1, 0, 0), (0, 0, 1), -.04, .10, CARVED, HYPOTHETICAL)
    mesh.box((-.13, line(0, .06), back), (.13, line(0, .26), front), TILE, HYPOTHETICAL)


def surroundings(mesh):
    """Seen only in the 3D viewer: level beside the hall, falling to the lower ground in front of the porch."""
    level = lambda z: float(np.interp(z, (-2, EDGE), (-.3, LOW)))
    zs = (-30, -24, DEEP, -9, -2, 3.5, EDGE, 17, 25)
    xs = (-26, -17, -HALF, 0, HALF, 17, 26)
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(zs, zs[1:]):
            if a >= -HALF and b <= HALF and c >= DEEP and d <= EDGE:
                continue
            mesh.quad((a, level(d), d), (b, level(d), d), (b, level(c), c), (a, level(c), c), SAND, CONTEXT)
    for face, u0, u1 in ((north(DEEP), -HALF, HALF), (east(HALF), DEEP, -7.5), (west(-HALF), DEEP, -7.5)):
        for i in range(6):
            a, b = u0 + (u1 - u0) * i / 6, u0 + (u1 - u0) * (i + 1) / 6
            face.quad(mesh, ((a, -1.2, -.01), (b, -1.2, -.01), (b, .01, -.01), (a, .01, -.01)), STONE, 40)


def build(lod):
    mesh = Mesh()
    hall(mesh, lod)
    porch(mesh, lod)
    surroundings(mesh)
    return finish(mesh, lod, ROUGHNESS, limit=(4.2, 9), light=190)


def check(v, n, c, f):
    real = v[c[:, 3] == MEASURED]
    for x, z, stands in (*FREE, *LIONS):
        near = real[(np.hypot(real[:, 0] - x, real[:, 2] - z) < R * 1.1) & (real[:, 1] > max(.3, 1.35 if abs(x) < 4 else .3))]
        if len(near):
            assert abs((near[:, 0].max() + near[:, 0].min()) / 2 - x) < .05 and near[:, 1].max() < 3.5, (x, z)
    assert abs(v[c[:, 3] >= HYPOTHETICAL][:, 1].max() - APEX) < .05


if __name__ == '__main__':
    save(OUT, build, check, 'Temple of the Winged Lions, Petra', Path(__file__).name)
