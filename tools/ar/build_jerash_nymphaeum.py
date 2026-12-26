"""Build the evidence-tagged reconstruction of the Nymphaeum of Jerash.

Positions of everything that still stands (walls, niches, antae, columns, entablature,
basin wall, porch columns) were measured from openly licensed visitor photographs; see
docs/ar/RECONSTRUCTION_EVIDENCE.md for the method, the sources and the uncertainty.

Evidence levels are those of build_great_temple.py. Local frame (metres): origin on
the centre line of the facade, at the level the antae stand on; +X right as seen by
the visitor, +Y up, +Z out towards the street.
Usage: python tools/ar/build_jerash_nymphaeum.py   (needs numpy only)
"""
import math
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from build_great_temple import (CONTEXT, HYPOTHETICAL, INFERRED, MEASURED, PLATFORM, Mesh, shade, write_glb)
from solids import (Arc, Flat, abacus, leaf, patch, prism, ring, round_capital, round_column, scroll, slab, storey, sweep,
                    tube)

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'jerash-nymphaeum'

# --- Measured from the photo reconstruction, in recess radii. Heights count from the floor
# the antae stand on. SCALE turns them into metres. It is the figure that fits the published
# sizes best (see RECONSTRUCTION_EVIDENCE.md); one tape measurement on site would settle it.
SCALE = 5.5
R = SCALE                                   # radius of the recess
ARC_Z = .104 * SCALE                        # its centre lies slightly in front of the antae
ARC_END = math.acos(.104)                   # so the wall is a little less than a half circle
WING_Z = -.17 * SCALE                       # face of the straight wings
ANTA_IN, ANTA_OUT = 1.07 * SCALE, 1.875 * SCALE     # centre lines of the antae
ANTA_W = .18 * SCALE
ANTA_TOP = 11.26
# The piers from left to right: top of the base, foot and top of the capital. The end pier on the right is broken; its upper part follows its neighbour.
PIERS = {-1.875: (.76, 9.60, 11.02), -1.07: (.77, 9.64, 11.08), 1.07: (1.03, 9.86, 11.26), 1.875: (1.02, 9.86, 11.26)}
LOWER_TOP, LOWER_CORNICE = .78 * SCALE, 1.01 * SCALE        # lower entablature
PEDESTAL = .07 * SCALE                      # blocks under the upper columns
UPPER_TOP, UPPER_CORNICE = 1.72 * SCALE, 1.94 * SCALE       # upper entablature
NICHES = (-64.5, -44, -23.8, 0, 23.8, 44, 64.5)     # degrees; square, round, square, round ...
COLUMNS = (-75, -54.5, -34, -14, 14, 34, 54.5, 75)  # degrees
STUMP = {-75: 1.59, -34: .70, -14: .44, 14: .46, 75: 1.59}      # what is left of the lower columns of the recess; those at 34 and 54.5 stand full height
LOST = (-54.5,)                             # nothing to be seen of this one
NICHE_W = {'round': .215 * SCALE, 'square': .21 * SCALE, 'middle': .29 * SCALE}
LOWER_HEAD = {'round': .68 * SCALE, 'square': .555 * SCALE, 'middle': .67 * SCALE}
UPPER_HEAD = {'round': 1.62 * SCALE, 'square': 1.62 * SCALE, 'middle': 1.66 * SCALE}
LOWER_SILL, UPPER_SILL = .07 * SCALE, 1.205 * SCALE
WING_NICHE, WING_COLUMN = 1.465 * SCALE, .17 * SCALE        # centre of the wing, columns to each side
PAVE = -.385 * SCALE                        # paving between fountain and porch
BASIN_FRONT, BASIN_TOP, BASIN_HALF = .56 * SCALE, -.025 * SCALE, 1.97 * SCALE
SPOUTS = tuple(.51 * SCALE * k for k in range(-3, 4))       # the seven outlets in the basin wall
INLET = .32 * SCALE                         # holes in the lower niches
BOWL_Z, BOWL_R, BOWL_TOP = .845 * SCALE, .253 * SCALE, -.235 * SCALE
SMALL_X, SMALL_Z, SMALL_R = 1.11 * SCALE, .785 * SCALE, .085 * SCALE
STUMPS = {-1: .70 * SCALE, 1: .46 * SCALE}  # how much of the two front columns stands
PORCH_X = tuple(x * SCALE for x in (-1.935, -1.125, 1.125, 1.935))
PORCH_Z, PORCH_R, PORCH_HEIGHT = 1.855 * SCALE, .1085 * SCALE, 2.2564 * SCALE
PORCH_FLOOR = PAVE
# The four tall columns as they stand, from left to right, measured in nine photographs: sideways and forward offset of the axis 1 m and 10 m
# above the paving, then heights above the paving of the top of the square block, the foot of the capital and its top. They lean and are not equally high.
PORCH_STAND = (((-.19, -.09), (-.25, -.02), .74, 10.62, 11.90), ((.11, -.03), (-.10, .05), .53, 10.82, 12.15),
               ((-.20, .02), (-.19, .21), .97, 11.15, 12.36), ((.05, -.03), (-.40, .18), 1.06, 11.15, 12.41))
RIGHT_STANDS = 8.04                         # the right end pier stands to this height: shaft to 6.56 m, on it its capital, set back 3 m lower than it belongs (read off photograph 23)
COLUMN_R = .035 * SCALE
OUT_COLUMN = .13 * SCALE                    # free-standing columns in front of the wall

# --- Not measured. ---
LEDGE = .16 * SCALE                         # front edge of the floor, behind the basin
WATER_LEVEL = BASIN_TOP - .12
SMALL_HEIGHT = SMALL_R * 2 * 10.9            # as slender as the tall porch columns
GABLE_TOP = PORCH_FLOOR + PORCH_HEIGHT + 8.7
STREET = PAVE - 1.65

LIMESTONE = (226, 200, 152)
SHAFT = (226, 200, 153)     # the same stone, turned: no courses of blocks on it
DRUM_JOINT = (170, 146, 112)
CAPITAL = (225, 200, 153)   # the capitals are darker today than the shafts
HOLE = (52, 46, 40)
TIMBER = (112, 80, 54)
CARVED = (234, 212, 168)
MARBLE = (186, 199, 180)    # cipollino is a pale marble with green veins
VEIN = (150, 172, 152)
PLASTER = (236, 218, 172)
PAINT = (120, 134, 116)     # the grey-green of the surviving triangles
RED = (160, 72, 52)
SCORIA = (122, 92, 82)
GOLD = (214, 172, 92)
WATER = (96, 140, 146)
SPRAY = (206, 224, 226)
GRANITE = (178, 112, 98)
STATUE = (238, 232, 220)
PAVING = (204, 182, 146)
ROUGHNESS = {LIMESTONE: .85, SHAFT: .85, CAPITAL: .88, DRUM_JOINT: .95, HOLE: .95, TIMBER: .8, CARVED: .80, MARBLE: .42, VEIN: .40, PLASTER: .72, PAINT: .70, RED: .66, SCORIA: .95,
             GOLD: .48, WATER: .10, SPRAY: .18, GRANITE: .38, STATUE: .52, PAVING: .93}

WALL = Arc(R, ARC_Z)


def plan(wall, s, out):
    """Point on the plan (x, z) at a distance in front of a wall."""
    p = wall.point(s, 0, -out)
    return p[0], p[2]


def line_with_blocks(wall, s0, s1, blocks, near, far, step=.4):
    """Plan line along a wall that steps forward over the given stretches."""
    marks = [(s0, near)]
    for a, b in blocks:
        marks += [(a, near), (a, far), (b, far), (b, near)]
    marks.append((s1, near))
    path = []
    for (a, da), (b, db) in zip(marks, marks[1:]):
        path.append(plan(wall, a, da))
        if da == db:
            n = max(1, math.ceil((b - a) / step)) if isinstance(wall, Arc) else 1
            path += [plan(wall, a + (b - a) * i / n, da) for i in range(1, n)]
    path.append(plan(wall, s1, near))
    return [p for i, p in enumerate(path) if not i or math.dist(p, path[i - 1]) > 1e-3]


ENTABLATURE = [(0, 0), (0, .13), (.02, .14), (.02, .27), (.05, .30), (.05, .33), (.015, .35), (.015, .55), (.06, .58),
               (.06, .63), (.10, .64), (.10, .71), (.24, .74), (.24, .84), (.33, .97), (.33, 1)]


def entablature(mesh, wall, s0, s1, blocks, y0, y1, lod, evidence, near=.06, far=OUT_COLUMN + .24):
    """Architrave, frieze and cornice that step forward over the columns."""
    path = line_with_blocks(wall, s0, s1, blocks, near, far)
    h = y1 - y0
    grow = h / .95
    colors = [CARVED if .33 < b[1] <= .58 or b[1] > .63 else LIMESTONE for b in ENTABLATURE[1:]]
    sweep(mesh, path, [(o * grow, y0 + t * h) for o, t in ENTABLATURE], colors, evidence)
    # Undersides and tops.
    edge = ENTABLATURE[-1][0] * grow
    for a, b in blocks:
        n = max(1, math.ceil((b - a) / .5))
        for i in range(n):
            u, v = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            q = [wall.point(u, y0, 0), wall.point(v, y0, 0), wall.point(v, y0, -far), wall.point(u, y0, -far)]
            mesh.quad(*q, LIMESTONE, evidence)
    for a, b, d, more in [(s0, s1, near, 0)] + [(a, b, far, edge) for a, b in blocks]:
        n = max(1, math.ceil((b - a) / .5))
        wide = wall.r / (wall.r - d - edge) if isinstance(wall, Arc) else 1      # on a curve the front of the slab is shorter than its place on the wall
        a0, b0, a1, b1 = a - more * wide, b + more * wide, a - more, b + more
        for i in range(n):
            t, k = i / n, (i + 1) / n
            q = [wall.point(a0 + (b0 - a0) * t, y1, -d - edge), wall.point(a0 + (b0 - a0) * k, y1, -d - edge), wall.point(a1 + (b1 - a1) * k, y1, 0), wall.point(a1 + (b1 - a1) * t, y1, 0)]
            mesh.quad(*q, LIMESTONE, evidence)
    if lod == 0:                                  # dentils under the cornice
        for (x0, z0), (x1, z1) in zip(path, path[1:]):
            run = math.dist((x0, z0), (x1, z1))
            u = np.array([x1 - x0, z1 - z0]) / run
            n = np.array([-u[1], u[0]])
            for i in range(int(run / .15)):
                c = np.array([x0, z0]) + u * (i + .5) * run / int(run / .15) + n * (.115 * grow)
                slab(mesh, c, .042, .05 * grow, y0 + .645 * h, y0 + .705 * h, math.atan2(u[1], u[0]), CARVED, evidence)


def turn_of(wall, s):
    return s / wall.r if isinstance(wall, Arc) else 0.0


def small_column(mesh, x, z, y0, y1, r, lod, evidence, turn, tops):
    """round_column() for the forty thin columns on the wall, with fewer faces in the scrolls: the shafts are only 39 cm thick."""
    base, cap, sides = r * 1.05, r * 2.35, (18, 8)[lod]
    slab(mesh, (x, z), r * 1.4, r * 1.4, y0, y0 + base * .3, turn, SHAFT, evidence)
    rings = ((.3, 1.36), (.42, 1.4), (.55, 1.34), (.6, 1.2), (.7, 1.16), (.78, 1.24), (.9, 1.22), (.96, 1.06), (1, 1))
    mesh.lathe(x, z, [(y0 + base * t, r * k) for t, k in (rings if not lod else ((.3, 1.4), (.6, 1.2), (.9, 1.2), (1, 1)))], SHAFT, evidence, sides)
    size = lambda y: r * (1 - .13 * ((y - y0) / (y1 - y0)) ** 1.6)
    low, level, h = y1 - cap, tops[1] if tops else evidence, cap
    for a, b, e in ((y0 + base, tops[0], evidence), (tops[0], low, level)) if tops else ((y0 + base, low, evidence),):
        mesh.lathe(x, z, [(y, size(y)) for y in np.linspace(a, b, (5, 2)[lod])], SHAFT, e, sides)
    q = size(low)
    bell = ((0, 1.1), (.05, 1.1), (.06, .88), (.5, .92), (.72, 1.08), (.86, 1.34)) if not lod else ((0, 1.05), (.3, 1.15), (.6, 1.25), (.86, 1.45))
    mesh.lathe(x, z, [(low + t * h, q * k) for t, k in bell], CARVED, level, sides)
    if lod:
        slab(mesh, (x, z), q * 1.4, q * 1.4, low + .86 * h, y1, turn, CARVED, level)
        return
    for tier, (up, tall, lean) in enumerate(((.06, .38, .40), (.24, .44, .52))):
        for j in range(8):
            a = 2 * math.pi * (j + tier / 2) / 8 + turn
            out = np.array([math.cos(a), 0, math.sin(a)])
            leaf(mesh, np.array([x, low + up * h, z]) + out * q * (1.0 - .06 * tier), out, np.array([-out[2], 0, out[0]]), q * .70, tall * h, lean * q, 5, CARVED, level)
    for k in range(4):
        a = turn + math.pi / 4 + k * math.pi / 2
        out, size_ = np.array([math.cos(a), 0, math.sin(a)]), min(.13 * h, .30 * q)
        scroll(mesh, np.array([x, low + .86 * h - size_, z]) + out * q * 1.62, np.array([-out[2], 0, out[0]]), size_, q * .24, 1, CARVED, level)
    abacus(mesh, x, z, q * 1.5, low + .86 * h, y1, turn, 1, CARVED, level)


def colonnade(mesh, wall, places, y0, y1, r, lod, evidence, pedestal=0.0):
    for s, tops in places:
        x, z = plan(wall, s, OUT_COLUMN)
        t = turn_of(wall, s)
        if pedestal:
            slab(mesh, (x, z), r * 1.62, r * 1.62, y0, y0 + .82 * pedestal, t, LIMESTONE, evidence)
            slab(mesh, (x, z), r * 1.85, r * 1.85, y0 + .82 * pedestal, y0 + pedestal, t, CARVED, evidence)
        small_column(mesh, x, z, y0 + pedestal, y1, r, lod, evidence, t, tops)


def gable(mesh, wall, c, half, y, rise, out, thick, color, evidence, broken=0.0):
    """Small pediment above a niche; broken leaves a gap in the middle (share of the half width)."""
    origin = wall.point(c, 0, 0)
    along, front = wall.frame(c)
    for side in (-1, 1):
        a, b = side * half, side * half * broken
        ya, yb = y, y + rise * (1 - broken)
        shape = [(a, ya), (b, yb), (b, yb + thick), (a, ya + thick)]
        prism(mesh, shape, origin, along, front, -.02, out, color, evidence)
        prism(mesh, [(p, q + thick) if k < 2 else (p, q + thick * .55) for k, (p, q) in enumerate(shape)],
              origin, along, front, -.02, out + .12, color, evidence)
        if broken:                                # the field below the slope
            prism(mesh, [(a, y), (b, y), (b, yb + .02)], origin, along, front, -.02, out * .8, color, evidence)
    if not broken:
        prism(mesh, [(-half, y), (half, y), (0, y + rise)], origin, along, front, -.02, out * .45, color, evidence)


def statue(mesh, x, z, y, height, turn, lod):
    """Neutral draped figure. Nothing is known about the real statues."""
    k, sides = height / 1.62, (28, 14)[lod]
    slab(mesh, (x, z), .2 * k, .17 * k, y, y + .12 * k, turn, STATUE, HYPOTHETICAL)
    y += .12 * k
    mesh.lathe(x, z, [(y + q * k, r * k) for q, r in ((0, .185), (.04, .19), (.35, .165), (.7, .17), (.86, .175), (.98, .14),
               (1.12, .17), (1.2, .165), (1.26, .1))], STATUE, HYPOTHETICAL, sides, flutes=(9, 0)[lod], depth=.12)
    mesh.lathe(x, z, [(y + q * k, r * k) for q, r in ((1.24, .05), (1.30, .05), (1.33, .08), (1.40, .1), (1.47, .095), (1.52, .05), (1.53, .01))],
               STATUE, HYPOTHETICAL, (14, 8)[lod])
    c, s = math.cos(turn), math.sin(turn)
    at = lambda a, b, h: (x + (a * c - b * s) * k, y + h * k, z + (a * s + b * c) * k)
    tube(mesh, [at(.17, 0, 1.17), at(.22, .02, .98), at(.17, .13, .84), at(.05, .19, .9)], [.05 * k, .045 * k, .04 * k, .03 * k], 6, STATUE, HYPOTHETICAL)
    tube(mesh, [at(-.17, 0, 1.17), at(-.23, .01, .95), at(-.21, .05, .72)], [.05 * k, .045 * k, .035 * k], 6, STATUE, HYPOTHETICAL)


def lion(mesh, x, y, z, size):
    """Water spout. The lion heads are recorded; their carving is not."""
    for d, r, dy in ((0, .5, 0), (.12, .47, 0), (.24, .36, -.02), (.34, .24, -.08), (.44, .2, -.1), (.47, .1, -.1)):
        if d:
            loop(mesh, x, y, z, size, last, (d, r, dy))
        last = (d, r, dy)
    for s in (-1, 1):
        slab(mesh, (x + s * .33 * size, z + .06 * size), .1 * size, .07 * size, y + .33 * size, y + .52 * size, 0, CARVED, INFERRED)


def loop(mesh, x, y, z, k, a, b, count=12):
    t = np.linspace(0, 2 * math.pi, count + 1)
    pts = [[np.array([x + r * k * math.cos(q), y + dy * k + r * k * math.sin(q), z + d * k]) for d, r, dy in (a, b)] for q in t]
    slope = (a[1] - b[1]) / max(b[0] - a[0], .01)
    nor = [[np.array([math.cos(q), math.sin(q), slope])] * 2 for q in t]
    verts, normals = np.array(pts).reshape(-1, 3), np.array(nor).reshape(-1, 3)
    faces = [f for i in range(count) for f in ((2 * i, 2 * i + 2, 2 * i + 1), (2 * i + 2, 2 * i + 3, 2 * i + 1))]
    mesh.add(verts, normals, faces, CARVED, INFERRED)


FRONT = Flat(WING_Z)


def openings(lower):
    """The seven niches of the recess as distances along the wall."""
    out = []
    for i, a in enumerate(NICHES):
        kind = 'middle' if i == 3 else 'square' if i % 2 == 0 else 'round'
        out.append({'c': math.radians(a) * R, 'w': NICHE_W[kind], 'sill': LOWER_SILL if lower else UPPER_SILL,
                    'top': (LOWER_HEAD if lower else UPPER_HEAD)[kind], 'depth': .55 if kind == 'square' else None})
    return out


def walls(mesh, lod):
    sides, step = (16, 8)[lod], (.5, 1.0)[lod]
    end = R * ARC_END
    triangles = (PAINT, (.35, .75))
    storey(mesh, WALL, -end, end, 0, LOWER_TOP, openings(True), MARBLE, INFERRED, sides, step=step)
    storey(mesh, WALL, -end, end, LOWER_TOP, UPPER_CORNICE, openings(False), PLASTER, INFERRED, sides, band=triangles, step=step)
    for s in (-1, 1):
        a, b = sorted((s * (ANTA_IN + ANTA_W / 2 - .02), s * (ANTA_OUT - ANTA_W / 2 + .02)))
        for low, y0, y1, color in ((True, 0, LOWER_TOP, MARBLE), (False, LOWER_TOP, UPPER_CORNICE, PLASTER)):
            hole = {'c': s * WING_NICHE, 'w': NICHE_W['round'], 'sill': LOWER_SILL if low else UPPER_SILL,
                    'top': (LOWER_HEAD if low else UPPER_HEAD)['round']}
            storey(mesh, FRONT, a, b, y0, y1, [hole], color, INFERRED, sides, band=None if low else triangles, step=2)
    # Painted lines on the plaster and darker marble borders: invented. The colours are not known.
    for wall, a, b in ((WALL, -end, end), (FRONT, -ANTA_OUT + ANTA_W / 2, -ANTA_IN - ANTA_W / 2),
                       (FRONT, ANTA_IN + ANTA_W / 2, ANTA_OUT - ANTA_W / 2)):
        for y0, y1, color in ((UPPER_TOP - .24, UPPER_TOP - .08, RED), (UPPER_SILL - .22, UPPER_SILL - .08, RED),
                              (0, LOWER_SILL - .04, VEIN), (LOWER_TOP - .34, LOWER_TOP - .02, VEIN)):
            n = max(1, math.ceil((b - a) / .5)) if wall is WALL else 1
            ss = np.linspace(a, b, n + 1)
            patch(mesh, [[wall.point(q, y0, -.015), wall.point(q, y1, -.015)] for q in ss],
                  [[wall.frame(q)[1]] * 2 for q in ss], color, HYPOTHETICAL)


def pier(mesh, x, lod, base, neck, top, stands=None):
    """Wall pier with moulded base and a tall Corinthian capital. stands: height of a broken shaft."""
    w, deep = ANTA_W / 2, -WING_Z + .1
    zc = .0 - deep / 2
    block = lambda grow, y0, y1, color, e: slab(mesh, (x, zc), w + grow, deep / 2 + grow, y0, y1, 0, color, e)
    for a, b, grow in ((0, .34, .40), (.34, .46, .36), (.46, .62, .30), (.62, .70, .20), (.70, .88, .18), (.88, 1, .08)):
        block(grow, a * base, b * base, CARVED, MEASURED)
    if stands:                                          # The capital that lies on the stump is stone up to here too, but its leaves are not drawn: in the finished pier there was only shaft at this height.
        block(0, base, stands, LIMESTONE, MEASURED)
        block(0, stands, neck, LIMESTONE, INFERRED)
    else:
        block(0, base, neck, LIMESTONE, MEASURED)
    e, h = INFERRED if stands else MEASURED, top - neck
    block(.05, neck, neck + .05 * h, CARVED, e)
    block(.01, neck + .05 * h, neck + .46 * h, CARVED, e)
    block(.05, neck + .46 * h, top - .12 * h, CARVED, e)
    for up, tall, lean, out_more in ((.06, .38, .09, .0), (.50, .32, .12, .04)):
        for origin, out, side, run in (((x, 0), (0, 1), (1, 0), 2 * w), ((x - w, zc), (-1, 0), (0, 1), deep), ((x + w, zc), (1, 0), (0, -1), deep)):
            count = max(2, round(run / (w / 2)))
            for j in range(count):
                a = (j + .5 - count / 2) * run / count
                leaf(mesh, (origin[0] + side[0] * a + out[0] * out_more, neck + up * h, origin[1] + side[1] * a + out[1] * out_more), (out[0], 0, out[1]),
                     (side[0], 0, side[1]), run / count * .96, tall * h, lean, (4, 2)[lod], CARVED, e)
    for sx in (-1, 1):                                  # corner scrolls
        mesh.lathe(x + sx * (w + .05), .05, [(neck + h * t, 2 * w * k) for t, k in ((.70, .02), (.73, .08), (.79, .11), (.85, .09), (.88, .03))], CARVED, e, (12, 6)[lod])
    block(.16, top - .12 * h, top, CARVED, e)
    if ANTA_TOP - top > .02:                            # levels the seat of the half-dome
        block(.10, top, ANTA_TOP, LIMESTONE, HYPOTHETICAL)


def architecture(mesh, lod):
    for x in (-ANTA_OUT, -ANTA_IN, ANTA_IN, ANTA_OUT):
        pier(mesh, x, lod, *PIERS[round(x / SCALE, 3)], RIGHT_STANDS if x == ANTA_OUT else None)
    spots, end = [math.radians(a) * R for a in COLUMNS], R * ARC_END
    r = COLUMN_R
    grip = r * 1.5
    pairs = [(spots[0] - grip, spots[0] + grip)] + [(spots[i] - grip, spots[i + 1] + grip) for i in (1, 3, 5)] + [(spots[7] - grip, spots[7] + grip)]
    single = [(s - grip, s + grip) for s in spots]
    colonnade(mesh, WALL, [(s, STUMP.get(a) and (STUMP[a], INFERRED)) for s, a in zip(spots, COLUMNS) if a not in LOST], 0, LOWER_TOP, r, lod, MEASURED)
    colonnade(mesh, WALL, [(s, None) for s, a in zip(spots, COLUMNS) if a in LOST], 0, LOWER_TOP, r, lod, INFERRED)
    entablature(mesh, WALL, -end, end, pairs, LOWER_TOP, LOWER_CORNICE, lod, MEASURED)
    colonnade(mesh, WALL, [(s, None) for s in spots], LOWER_CORNICE, UPPER_TOP, r * .86, lod, INFERRED, pedestal=PEDESTAL)
    entablature(mesh, WALL, -end, end, single, UPPER_TOP, UPPER_CORNICE, lod, MEASURED)
    for i, a in enumerate(NICHES):
        if i % 2:                                  # a broken pediment on the columns, a whole one behind it
            pediments(mesh, WALL, math.radians(a) * R, (spots[i + 1] - spots[i]) / 2 + grip + .1)
    for s in (-1, 1):
        places = [s * WING_NICHE - WING_COLUMN, s * WING_NICHE + WING_COLUMN]
        a, b = sorted((s * (ANTA_IN + ANTA_W / 2), s * (ANTA_OUT - ANTA_W / 2)))
        colonnade(mesh, FRONT, [(p, None if s < 0 else (2.7 if p == places[0] else 1.6, INFERRED)) for p in places], 0, LOWER_TOP, r, lod, MEASURED)
        entablature(mesh, FRONT, a, b, [(places[0] - grip, places[1] + grip)], LOWER_TOP, LOWER_CORNICE, lod, MEASURED)
        colonnade(mesh, FRONT, [(p, None) for p in places], LOWER_CORNICE, UPPER_TOP, r * .86, lod, INFERRED, pedestal=PEDESTAL)
        entablature(mesh, FRONT, a, b, [(p - grip, p + grip) for p in places], UPPER_TOP, UPPER_CORNICE, lod, MEASURED if s < 0 else INFERRED)
        pediments(mesh, FRONT, s * WING_NICHE, WING_COLUMN + grip + .1)


def pediments(mesh, wall, c, half):
    gable(mesh, wall, c, half, UPPER_CORNICE, half * .55, OUT_COLUMN + .3, .16, CARVED, INFERRED, broken=.45)
    gable(mesh, wall, c, half * .52, UPPER_CORNICE, half * .30, .28, .12, CARVED, INFERRED)


def shell(mesh, radius, y, sides, color, inside):
    """Part of a sphere behind the front plane z = 0."""
    steep = math.acos(ARC_Z / radius) - .001
    points, normals = [], []
    for i in range(sides + 1):
        t = (2 * i / sides - 1) * (1 if inside else -1)
        for_p, for_n = [], []
        for e in np.linspace(0, steep, sides // 2 + 1):
            a = t * math.acos(min(1, ARC_Z / (radius * math.cos(e))))
            way = np.array([math.cos(e) * math.sin(a), math.sin(e), -math.cos(e) * math.cos(a)])
            for_p.append(np.array([0, y, ARC_Z]) + radius * way)
            for_n.append(-way if inside else way)
        points.append(for_p)
        normals.append(for_n)
    patch(mesh, points, normals, color, INFERRED)


def dome(mesh, lod):
    """The half dome is recorded, but its exact height and its finish are not."""
    sides, y, thick = (40, 20)[lod], ANTA_TOP + .3, .75
    n, end = (32, 16)[lod], R * ARC_END
    ss = np.linspace(-end, end, n + 1)
    patch(mesh, [[WALL.point(q, UPPER_CORNICE, 0), WALL.point(q, y, 0)] for q in ss], [[WALL.frame(q)[1]] * 2 for q in ss], PLASTER, INFERRED)
    outside = [[WALL.point(q, UPPER_CORNICE, thick), WALL.point(q, y + .02, thick)] for q in ss[::-1]]
    patch(mesh, outside, [[-WALL.frame(q)[1]] * 2 for q in ss[::-1]], SCORIA, INFERRED)
    shell(mesh, R, y, sides, PLASTER, True)
    shell(mesh, R + thick, y, sides, SCORIA, False)
    near = R - .04
    for i in range(1, 12):                         # gilded ribs: "possibly coloured or gilded"
        t = (i / 6 - 1) * .97
        rib = []
        for e in np.linspace(.02, 1.36, (9, 5)[lod]):
            a = t * math.acos(ARC_Z / (near * math.cos(e)))
            rib.append((near * math.cos(e) * math.sin(a), y + near * math.sin(e), ARC_Z - near * math.cos(e) * math.cos(a)))
        tube(mesh, rib, .05, (6, 4)[lod], GOLD, HYPOTHETICAL)
    # Front arch, on the inner antae.
    r = R * math.sin(ARC_END)
    for r0, r1, z in ((r, r + .30, .03), (r + .30, r + .58, .10), (r + .58, r + thick + .12, .26)):
        prism(mesh, ring((0, y), r0, r1, 0, math.pi, (36, 18)[lod]), (0, 0, 0), (1, 0, 0), (0, 0, 1), -.6, z, CARVED, INFERRED)
    for s in (-1, 1):
        a, b = sorted((s * r, s * (ANTA_IN + ANTA_W / 2 + .1)))
        mesh.box((a, ANTA_TOP - .02, WING_Z), (b, y, .1), LIMESTONE, INFERRED)


def body(mesh):
    """The mass of the building behind the front. It survives, so it only hides what is behind it."""
    back, top = -7.2, UPPER_CORNICE
    w = ANTA_OUT + ANTA_W / 2
    mesh.quad((w, PAVE, back), (-w, PAVE, back), (-w, top, back), (w, top, back), LIMESTONE, PLATFORM)
    for s in (-1, 1):
        q = [(s * w, PAVE, back), (s * w, PAVE, WING_Z), (s * w, top, WING_Z), (s * w, top, back)]
        mesh.quad(*(q if s < 0 else q[::-1]), LIMESTONE, PLATFORM)
        a, b = sorted((s * (R + .3), s * w))
        mesh.quad((a, top, WING_Z + .02), (b, top, WING_Z + .02), (b, top, back), (a, top, back), SCORIA, PLATFORM)
    ss = np.linspace(-R * ARC_END, R * ARC_END, 17)[::-1]        # top of the masonry behind the curved wall
    patch(mesh, [[(WALL.point(q, 0, .7)[0], top, min(WALL.point(q, 0, .7)[2], WING_Z + .02)), (WALL.point(q, 0, .7)[0], top, back)] for q in ss][::-1], [[(0, 1.0, 0)] * 2 for q in ss], SCORIA, PLATFORM)
    # Ledge on which the columns stand, up to the water.
    mesh.box((-w - .1, WATER_LEVEL - .6, -R + ARC_Z - .4), (w + .1, 0, LEDGE), PAVING, PLATFORM)


def basin(mesh, lod):
    w, f = BASIN_HALF, BASIN_FRONT
    path = [(-w, LEDGE - .4), (-w, f), (w, f), (w, LEDGE - .4)]
    h = BASIN_TOP - PAVE
    profile = [(.42, PAVE), (.42, PAVE + .16 * h), (.30, PAVE + .22 * h), (.24, PAVE + .28 * h), (.10, PAVE + .33 * h), (0, PAVE + .36 * h),
               (0, PAVE + .80 * h), (.06, PAVE + .83 * h), (.16, PAVE + .92 * h), (.18, BASIN_TOP), (-.45, BASIN_TOP), (-.45, WATER_LEVEL - .5)]
    sweep(mesh, path, profile, [LIMESTONE] * 6 + [CARVED] * 3 + [LIMESTONE] * 2, MEASURED, caps=False)
    mesh.quad((-w + .3, WATER_LEVEL, f - .3), (w - .3, WATER_LEVEL, f - .3), (w - .3, WATER_LEVEL, LEDGE - .1), (-w + .3, WATER_LEVEL, LEDGE - .1), WATER, INFERRED)
    for x in SPOUTS:                               # seven outlets ended in lions' heads
        slab(mesh, (x, f + .04), .27, .1, PAVE + .36 * h, BASIN_TOP - .02, 0, LIMESTONE, MEASURED)
        slab(mesh, (x, f + .1), .33, .16, PAVE + .84 * h, BASIN_TOP + .02, 0, CARVED, MEASURED)
        y = PAVE + .66 * h
        lion(mesh, x, y, f + .13, .36)
        z0 = f + .13 + .16
        fall = [(x, y - .04 - 4.9 * t * t, z0 + 1.15 * t) for t in np.linspace(0, math.sqrt((y - .04 - PAVE - .02) / 4.9), 9)]
        if abs(x) < .1:                            # the middle one filled the granite bowl
            reach, drop = BOWL_Z - .5 - z0, y - .04 - BOWL_TOP
            t1 = math.sqrt(drop / 4.9)
            fall = [(x, y - .04 - 4.9 * t * t, z0 + reach * t / t1) for t in np.linspace(0, t1, 9)]
        tube(mesh, fall, np.linspace(.028, .045, 9), (8, 5)[lod], SPRAY, INFERRED)
    # Water came through holes in the lower niches.
    for q in openings(True):
        p, out = WALL.point(q['c'], INLET, q['depth'] - .035 if q['depth'] else q['w'] / 2 * .96), WALL.frame(q['c'])[1]
        inlet(mesh, p, out, lod)
    for s in (-1, 1):
        inlet(mesh, FRONT.point(s * WING_NICHE, INLET, NICHE_W['round'] / 2 * .96), np.array([0, 0, 1.0]), lod)


def inlet(mesh, p, out, lod):
    """Opening of 17 by 22 cm in the back of a niche (Athamneh 2025, p. 134) and the thin stream from it, which runs over the ledge into the basin.
    The marble in which it is shown is gone, so the opening is not marked as measured."""
    side = np.array([out[2], 0, -out[0]])
    for half, tall, lift, color in ((.125, .15, .012, CARVED), (.085, .11, .018, HOLE)):
        q = [p + out * lift + side * a + np.array([0, b, 0]) for a, b in ((-half, -tall), (half, -tall), (half, tall), (-half, tall))]
        mesh.quad(*q, color, INFERRED)
    t1 = math.sqrt((p[1] - .09) / 4.9)
    ts = np.linspace(0, t1, 7)
    tube(mesh, [p + out * 1.3 * t + np.array([0, -.06 - 4.9 * t * t, 0]) for t in ts], np.linspace(.02, .035, 7), (6, 4)[lod], SPRAY, INFERRED)


def bowl(mesh, lod):
    y, k, sides = PAVE, BOWL_R, (48, 24)[lod]
    mesh.lathe(0, BOWL_Z, [(y, .42 * k), (y + .42, .40 * k)], LIMESTONE, MEASURED, sides)
    mesh.lathe(0, BOWL_Z, [(y + .40, .40 * k), (y + .47, .62 * k), (y + .60, .84 * k), (y + .75, .96 * k), (BOWL_TOP - .02, k), (BOWL_TOP, k * .99),
                           (BOWL_TOP + .001, k * .93)], GRANITE, MEASURED, sides)
    mesh.lathe(0, BOWL_Z, [(BOWL_TOP - .035, k * .94), (BOWL_TOP - .034, .001)], WATER, INFERRED, sides)


def wings(mesh, lod):
    """Kraeling: from the straight walls on both sides a roof reached over the basin to the tall columns, and four smaller columns stood below it.
    How it was built is not known. Here beams run from the piers over the small columns to the shafts of the tall ones, on brackets,
    as the beam of the next street colonnade does on one of these shafts."""
    y0, e, w = PAVE + SMALL_HEIGHT, HYPOTHETICAL, .40
    back, front = -.02, PORCH_Z - PORCH_R * .87 + .05
    for s in (-1, 1):
        for x in (s * PORCH_X[2], s * PORCH_X[3]):
            for lo, hi, grow, color in ((0, .30, 0, LIMESTONE), (.30, .56, .03, LIMESTONE), (.56, .66, .08, CARVED)):
                mesh.box((x - w - grow, y0 + lo, back), (x + w + grow, y0 + hi, front), color, e)
            for lo, reach in ((-.34, .16), (-.17, .34)):               # bracket on the tall column
                mesh.box((x - .30, y0 + lo, front - reach), (x + .30, y0 + lo + .17, front + .1), CARVED, e)
        a, b = sorted((s * PORCH_X[2], s * PORCH_X[3]))
        mesh.box((a + w, y0, SMALL_Z - w), (b - w, y0 + .56, SMALL_Z + w), LIMESTONE, e)
        n = (14, 0)[lod]
        for i in range(n):
            z = back + .4 + (front - back - .8) * i / (n - 1)
            if abs(z - SMALL_Z) > w + .08:
                mesh.box((a + w, y0 + .42, z - .08), (b - w, y0 + .64, z + .08), TIMBER, e)
        a, b = a - w - .14, b + w + .14
        mesh.box((a, y0 + .66, back), (b, y0 + .74, front), TIMBER, e)
        for lo, hi, grow in ((.74, .84, .06), (.84, .96, .16)):
            mesh.box((a - grow, y0 + lo, back), (b + grow, y0 + hi, front), CARVED, e)


def tall_column(mesh, x, top, stand, lod):
    """One of the four columns that still stand, leaning as it does, and a guessed block that fills up to the roof."""
    (bx, bz), (tx, tz), block, neck, head = stand
    own, r = Mesh(), PORCH_R
    for y0, y1, w in ((0, .12, .87), (.12, .24, .78), (.24, block - .22, .69), (block - .22, block - .12, .76), (block - .12, block, .82)):
        slab(own, (0, 0), w, w, y0, y1, 0, LIMESTONE, MEASURED)
    slab(own, (0, 0), r * 1.36, r * 1.36, block, block + .19, 0, SHAFT, MEASURED)
    base = r * 1.05
    sides = (24, 12)[lod]
    own.lathe(0, 0, [(block + base * t, r * s) for t, s in ((.3, 1.36), (.42, 1.4), (.55, 1.34), (.6, 1.2), (.7, 1.16), (.78, 1.24), (.9, 1.22), (.96, 1.06), (1, 1))],
              SHAFT, MEASURED, sides)
    size = lambda y: r * (1 - .13 * ((y - block) / (neck - block)) ** 1.6)
    own.lathe(0, 0, [(y, size(y)) for y in np.linspace(block + base, neck, (6, 3)[lod])], SHAFT, MEASURED, sides)
    for i in range(1, 7) if not lod else ():            # joints between the drums; their number is not measured
        y = block + base + (neck - block - base) * i / 7
        own.lathe(0, 0, [(y - .007, size(y) + .002), (y + .007, size(y) + .002)], DRUM_JOINT, MEASURED, sides)
    round_capital(own, 0, 0, neck, head, .50, lod, CAPITAL, MEASURED)
    if top - PORCH_FLOOR - head > .02:
        slab(own, (0, 0), .56, .56, head, top - PORCH_FLOOR, 0, LIMESTONE, HYPOTHETICAL)
    lean = lambda y, a, b: a + (b - a) * (y - 1) / 9
    for v, n, c, f in zip(own.v, own.n, own.c, own.f):
        y = v[:, 1]
        mesh.add(np.c_[x + v[:, 0] + lean(y, bx, tx), PORCH_FLOOR + y, PORCH_Z + v[:, 2] + lean(y, bz, tz)], n, f - f.min(), c[:, :3], c[0, 3])


def porch(mesh, lod):
    top = PORCH_FLOOR + PORCH_HEIGHT
    for x in PORCH_X:
        tall_column(mesh, x, top, PORCH_STAND[PORCH_X.index(x)], lod)
    for x in (-PORCH_X[-1], -SMALL_X, SMALL_X, PORCH_X[-1]):         # Kraeling counted four; shafts of the inner two still stand
        inner = abs(x) == SMALL_X
        height = STUMPS[int(math.copysign(1, x))] if inner else SMALL_R * 1.2
        round_column(mesh, x, SMALL_Z, PAVE, PAVE + SMALL_HEIGHT, SMALL_R, lod, SHAFT, MEASURED if inner else INFERRED, tops=(PAVE + height, HYPOTHETICAL))
    wings(mesh, lod)
    # Everything above the porch columns is a guess: "it is unclear exactly how it was contrived".
    h, half, arch = 1.2, PORCH_X[-1] + PORCH_R + .15, PORCH_X[-2] - PORCH_R - .1
    z0, z1 = PORCH_Z - PORCH_R - .1, PORCH_Z + PORCH_R + .1
    for s in (-1, 1):
        a, b = sorted((s * arch, s * half))
        for lo, hi, grow, color in ((0, .25, 0, LIMESTONE), (.25, .45, .05, CARVED), (.45, .8, .02, LIMESTONE), (.8, .93, .12, CARVED), (.93, h, .34, CARVED)):
            mesh.box((a - grow * (s < 0), top + lo * 1, z0 - grow), (b + grow * (s > 0), top + hi * 1, z1 + grow), color, HYPOTHETICAL)
    n = (36, 18)[lod]
    for r0, r1, grow in ((arch, arch + .45, 0), (arch + .45, arch + .8, .02), (arch + .8, arch + h, .2)):
        prism(mesh, ring((0, top), r0, r1, 0, math.pi, n), (0, 0, PORCH_Z), (1, 0, 0), (0, 0, 1), z0 - grow - PORCH_Z, z1 + grow - PORCH_Z, CARVED if grow > .1 else LIMESTONE, HYPOTHETICAL)
    eave, reach = top + h, half + .34
    peak = GABLE_TOP
    angle = np.linspace(math.asin(h / (arch + h)), math.pi - math.asin(h / (arch + h)), n + 1)
    under = [((arch + h) * math.cos(a), top + (arch + h) * math.sin(a)) for a in angle]
    prism(mesh, [(reach - .5, eave), (0, peak - .45), (-reach + .5, eave)] + under[::-1], (0, 0, PORCH_Z), (1, 0, 0), (0, 0, 1), -.5, .5, LIMESTONE, HYPOTHETICAL)
    for s in (-1, 1):
        for low, high, grow in ((-.45, -.2, .1), (-.2, 0, .42)):
            prism(mesh, [(s * reach, eave + .45 + low), (0, peak + low), (0, peak + high), (s * reach, eave + .45 + high)], (0, 0, PORCH_Z), (1, 0, 0), (0, 0, 1),
                  -.75 - grow, .75 + grow, CARVED, HYPOTHETICAL)
        run = math.hypot(reach, peak - eave - .45)
        n = 0 if lod else round(run / .42)                          # blocks under the sloping cornice, as on the walls
        for i in range(1, n):
            t = i / n
            x, y = s * reach * (1 - t), eave + .45 + (peak - eave - .45) * t - .47
            for z in (PORCH_Z - .82, PORCH_Z + .66):
                if y > eave + .1:
                    mesh.box((x - .09, y - .10, z), (x + .09, y + .06, z + .16), CARVED, HYPOTHETICAL)


def ground(mesh):
    """Shown only in the 3D viewer: at the site the real paving is there."""
    edge = PORCH_Z + 1.2
    mesh.quad((-13, PAVE, edge), (13, PAVE, edge), (13, PAVE, -7.4), (-13, PAVE, -7.4), PAVING, CONTEXT)
    steps = 5
    for i in range(steps):
        y0, y1 = STREET + (PAVE - STREET) * i / steps, STREET + (PAVE - STREET) * (i + 1) / steps
        mesh.box((-11, y0, PORCH_Z), (11, y1, edge + .34 * (steps - i)), LIMESTONE, CONTEXT)
    mesh.quad((-22, STREET, 27), (22, STREET, 27), (22, STREET, -9), (-22, STREET, -9), PAVING, CONTEXT)


def build(lod):
    mesh = Mesh()
    walls(mesh, lod)
    architecture(mesh, lod)
    dome(mesh, lod)
    body(mesh)
    basin(mesh, lod)
    bowl(mesh, lod)
    porch(mesh, lod)
    for i, q in enumerate(openings(False)):
        if i % 2:
            p = WALL.point(q['c'], 0, .12)
            statue(mesh, p[0], p[2], UPPER_SILL, 1.62, turn_of(WALL, q['c']), lod)
    ground(mesh)
    return shade(mesh, (1.4, 2.6)[lod], ROUGHNESS)


def check(v, n, c, f):
    assert np.isfinite(v).all() and f.max() < len(v)
    tri = v[f]
    face = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    flipped = (np.einsum('ij,ij->i', face, n[f].mean(1)) < 0) & (np.linalg.norm(face, axis=1) > 1e-7)
    assert flipped.mean() < .002, f'{flipped.sum()} triangles face the wrong way'
    # What stands today must stay where it was measured.
    solid = v[c[:, 3] == MEASURED]
    for x, ((bx, _), (tx, _), _, _, head) in zip(PORCH_X, PORCH_STAND):
        tx += (tx - bx) * (head - 10.2) / 9
        near = solid[(np.abs(solid[:, 0] - x - tx) < 1.2) & (np.abs(solid[:, 2] - PORCH_Z) < 1.6) & (solid[:, 1] > PORCH_FLOOR + head - .3)]
        assert abs((near[:, 0].min() + near[:, 0].max()) / 2 - x - tx) < .08 and abs(near[:, 1].max() - PORCH_FLOOR - head) < .05


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(2) as pool:
        lods = list(pool.map(build, (0, 1)))
    for item in lods:
        check(*item[:4])
    write_glb(OUT / 'model.glb', lods, {
        'license': 'Original geometry for TouRathi, measured from openly licensed photographs and published dimensions',
        'evidence': 'COLOR_0 alpha: 255 measured, 170 inferred, 85 hypothetical, 40 surviving platform, 0 viewer-only ground',
        'detail': 'TEXCOORD_0: x ambient occlusion, y roughness'}, 'Nymphaeum of Jerash', 'build_jerash_nymphaeum.py')
    print('model.glb', (OUT / 'model.glb').stat().st_size, 'bytes; triangles', [len(x[3]) for x in lods], 'vertices', [len(x[0]) for x in lods])
