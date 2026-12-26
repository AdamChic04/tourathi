"""Build assets/ar/irbid-pella-civic-complex-church/model.glb: the great church of Pella and its court, about AD 525-614.

Plan: the excavators' phase 2 plan (Smith and Day), measured from its scale bar. Height of the nave columns: worked out from
three free photographs together with the published distances. Nothing above the columns was found standing.
Numbers and sources: docs/ar/research/irbid-pella-civic-complex-church.md
Usage: python tools/ar/build_irbid_pella_civic_complex_church.py
"""
from pathlib import Path
import math

import numpy as np

from church import (HYPOTHETICAL, INFERRED, JOINTS, MEASURED, TILES, TIMBER, Mesh, apse, arcade, around, box, carpet, east, finish, floor,
                    gable_end, gable_roof, grille, ground, hole, north, place, roof_face, save, shape, shed_roof, skirt, solid, south, west)
from solids import abacus, leaf, round_capital, scroll, slab

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'irbid-pella-civic-complex-church'

# +X runs along the church towards the apse, +Z is south; 0 is between the two westernmost columns.
XS = tuple(round(2.45 * i, 2) for i in range(10))
ROW, SHAFT, COLUMN = 4.80, .28, 5.22            # mean of seven capitals that are in place again, above the southern bases
NORTH_FOOT = .28                                # the northern bases stand higher than the southern ones (.31 and .2 in two ways of measuring)
# The two northern feet nearest to the matched photograph, measured there: height of the base, and edges of the block from the middle of the column (x, x, z, z).
FEET = {3: (.20, (-.39, .355, -.20, .39)), 4: (.20, (-.48, .34, -.39, .39))}
# First north door: hole for a beam in its west side (z, z, y, y); its east side is broken away on the inside (x to, y, y).
BEAM, BROKEN, BROKEN_DEEP = (-9.39, -8.97, .88, 1.23), ((4.62, .54, 1.18), (4.73, 1.18, 1.62)), .45
SILL = .20                                      # west door, above the southern bases
IN_W, IN_Z, WALL = -2.10, 8.70, .93
OUT_W, OUT_E, OUT_Z = -3.05, 26.35, 9.65
FACE = 24.25                                    # wall with the three recesses
APSE = (25.0, 0, 3.50)
SIDE = (24.75, 6.90, 1.35)
CHANCEL = (19.3, 3.75, .40)
COURT_W, COURT_XS = -20.90, (-18.2, -15.9, -13.5, -11.2, -8.85, -6.7)
COURT_N, COURT_S = -5.90, 6.00
COURT_EAST, COURT_WEST = (-3.6, -1.5, 1.5, 3.7), (-3.5, -1.2, 1.1, 3.6)
PORTAL, PORCH = -12.90, ((-14.7, -13.5), (-10.9, -13.5))
PORCH_HEIGHT = 9.2                              # from the excavators' drawing
# Height to which the shafts stand again, west to east, from three photographs: 9 = with capital, None = base not seen in a photograph.
STANDS_SOUTH = (4.7, 4.6, 3.4, 9, 9, 4.7, 9, 4.7, None, None)
STANDS_NORTH = (.9, 3.85, 4.4, 9, 9, .8, 4.7, 9, 3.75, None)
# Walls today, read off the photograph on their inner faces: place along the wall, height. The eastern half of the side walls is not in the picture.
WALL_SOUTH = ((OUT_W, .40), (-1.0, .45), (0, .50), (.9, .83), (OUT_E, .85))
WALL_NORTH = ((OUT_W, 1.50), (0, 1.65), (2.7, 1.90), (4.3, 1.90), (4.31, 1.35), (8.0, 1.35), (8.01, 1.10), (OUT_E, 1.10))
WALL_WEST = ((-OUT_Z, 1.45), (-4.2, 1.45), (-4.19, 1.06), (OUT_Z, 1.10))
# --- Not known: chosen so that the parts above fit together. ---
AISLE_LOW, AISLE_HIGH, NAVE_TOP, RIDGE = 5.90, 7.60, 10.0, 12.6
SPRING, SIDE_SPRING = 5.2, 3.1
COURT_COLUMN, COURT_EAVE, COURT_WALL = 3.90, 4.35, 5.55
THICK = .62

STONE, PINK, CAP = (214, 192, 154), (224, 198, 172), (226, 208, 180)
CARVED = (204, 176, 142)                        # the capitals are browner than shafts and bases
PLASTER, MARBLE = (232, 222, 202), (226, 226, 224)
VEIN, GREY = (219, 221, 223), (176, 168, 152)
IRON = (70, 64, 60)
STEM = (150, 144, 130)
DADO, DARK = (188, 164, 152), (112, 92, 92)
WHITE, BLACK, RED, OCHRE = (226, 216, 192), (78, 76, 78), (164, 88, 70), (204, 164, 100)
GROUND = (176, 158, 118)
JOINTS[STONE] = (174, 150, 112)
ROUGHNESS = {CARVED: .7, STONE: .74, PINK: .5, CAP: .6, PLASTER: .72, MARBLE: .32, VEIN: .30, GREY: .6, IRON: .6, STEM: .5, DADO: .34, DARK: .34, WHITE: .5, BLACK: .5, RED: .5, OCHRE: .5,
             GROUND: .96, TILES: .85, TIMBER: .8, JOINTS[STONE]: .9}


def worn_capital(mesh, x, z, y0, y1, r, color, level):
    """Corinthian capital as it is today: two worn rows of leaves on a block hardly wider than the shaft (measured on the photograph).
    The corner scrolls and the wide top slab are broken off; they are completed as inferred parts."""
    h = y1 - y0
    mesh.lathe(x, z, [(y0 - .002, r * .9), (y0, r * 1.1), (y0 + .05 * h, r * 1.1), (y0 + .06 * h, r * .90), (y0 + .5 * h, r * .96), (y0 + .80 * h, r * 1.12), (y0 + .86 * h, r * 1.12)], color, level, 24)
    ring = lambda n, turn: [(np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)])) for a in (2 * math.pi * (j + turn) / n for j in range(n))]
    for low, tall, lean, turn in ((.06, .40, .20, 0), (.30, .46, .26, .5)):
        for out, side in ring(8, turn):
            leaf(mesh, np.array([x, y0 + low * h, z]) + out * r * .97, out, side, r * .74, tall * h, lean * r, 6, color, level, .38)
    slab(mesh, (x, z), r * .92, r * .92, y0 + .80 * h, y1 - .008, 0, color, level)
    mesh.lathe(x, z, [(y0 + .72 * h, r * 1.09), (y0 + .86 * h, r * 1.42)], color, INFERRED, 24)
    for out, side in ring(4, .5):
        k = min(.145 * h, .33 * r)
        scroll(mesh, np.array([x, y0 + .86 * h - k, z]) + out * r * 1.55, side, k, r * .30, 0, color, INFERRED)
        leaf(mesh, np.array([x, y0 + .50 * h, z]) + out * r * 1.02, out, side, r * .42, .34 * h, r * .46, 4, color, INFERRED)
    abacus(mesh, x, z, r * 1.5, y0 + .86 * h, y1, 0, 0, color, INFERRED)


def reused(mesh, x, z, y0, y1, r, lod, level, stands, base, capital, fine=True, square=1.38, edges=None):
    """Column of an older building used again. stands: height to which it is there, 9 with its capital, None if only its place is known.
    fine: capital in full detail, for those that can be seen today; the others stay coarser.
    edges: sides of the block of the base (x, x, z, z from the middle), where they are not those of a square."""
    sides, top = (24, 12)[lod], y1 - capital
    if edges:
        whole = r * square
        box(mesh, x + edges[0], x + edges[1], y0, y0 + base * .35, z + edges[2], z + edges[3], CAP, level)
        if edges[2] > -whole:                   # the part that is broken off
            box(mesh, x + edges[0] + .003, x + whole, 0, y0 + base * .35 - .003, z - whole, z + edges[2], CAP, INFERRED)
    else:
        slab(mesh, (x, z), r * square, r * square, y0, y0 + base * .35, 0, CAP, level)
    mesh.lathe(x, z, [(y0 + base * t, r * s) for t, s in ((.35, 1.34), (.47, 1.37), (.6, 1.3), (.66, 1.16), (.78, 1.14), (.84, 1.2), (.94, 1.18), (1, 1))], CAP, level, sides)
    size = lambda y: r * (1 - .10 * ((y - y0) / (y1 - y0)) ** 1.6)
    cut = min(max(stands or 0, y0 + base), top)
    for a, b, e in ((y0 + base, cut, level), (cut, top, INFERRED)):
        if b - a > .01:
            line = [(y, size(y)) for y in np.linspace(a, b, (3, 2)[lod])]
            broken = e == MEASURED and b < top - .01                          # its break, hidden while the completed shaft is shown
            mesh.lathe(x, z, line + [(b + .001, 0)] * broken, PINK, e, sides)
    e = level if (stands or 0) >= y1 - .05 else INFERRED
    if lod:                                     # far away: only the outline
        q = size(top)
        mesh.lathe(x, z, [(top + capital * t, q * s) for t, s in ((0, 1.1), (.45, 1.1), (.8, 1.42))], CARVED, e, sides)
        slab(mesh, (x, z), q * 1.5, q * 1.5, top + capital * .8, y1, 0, CARVED, e)
    elif fine and e == MEASURED:
        worn_capital(mesh, x, z, top, y1, size(top) * .94, CARVED, e)
    else:
        round_capital(mesh, x, z, top, y1, size(top) * .94, 0 if fine else 1, CARVED, e)


def broken_ends(mesh, face, a, b, high, thick):
    """Closes a low standing wall on both sides of an opening from a to b whose frame is not measured."""
    for u, side in ((a - .004, 1), (b + .004, -1)):
        q = ((u, 0, 0), (u, 0, -thick), (u, high, -thick), (u, high, 0))
        face.quad(mesh, q if side > 0 else q[::-1], STONE, MEASURED)


def beam_hole(mesh, start, x):
    """Cuts the hole for a door beam into the side of the opening at x, added since start."""
    a, b, y0, y1 = BEAM
    for i in range(start, len(mesh.v)):
        v = mesh.v[i]
        if len(v) == 4 and np.abs(v[:, 0] - x).max() < .01 and mesh.n[i][0][0] > .9 and v[:, 1].min() < y0 and v[:, 1].max() > y1:
            break
    else:
        raise ValueError('side of the door not found')
    low, high, level = v.min(0), v.max(0), mesh.c[i][0, 3]
    side = lambda z0, z1, h0, h1, u=x: mesh.quad((u, h0, z1), (u, h0, z0), (u, h1, z0), (u, h1, z1), STONE, level)
    v[:, 1] = np.minimum(v[:, 1], y0)           # below the hole; then above it and on both sides of it
    for q in ((low[2], high[2], y1, high[1]), (low[2], a, y0, y1), (b, high[2], y0, y1)):
        side(*q)
    e = x - .30
    side(a, b, y0, y1, e)
    mesh.quad((e, y0, b), (x, y0, b), (x, y0, a), (e, y0, a), STONE, level), mesh.quad((e, y1, a), (x, y1, a), (x, y1, b), (e, y1, b), STONE, level)
    mesh.quad((e, y0, a), (x, y0, a), (x, y1, a), (e, y1, a), STONE, level), mesh.quad((x, y0, b), (e, y0, b), (e, y1, b), (x, y1, b), STONE, level)


def closed_roof(mesh, points, lod):
    """Tiled face whose edges are closed as well."""
    p = np.asarray(points, float)
    n = np.cross(p[1] - p[0], p[2] - p[0])
    n = n / np.linalg.norm(n) * .12
    roof_face(mesh, points, lod)
    for a, b in zip(p[1:], np.roll(p, -1, 0)[1:]):
        mesh.quad(a - n, b - n, b, a, TILES, HYPOTHETICAL)


def lining(mesh, face, u0, u1, top, holes, lod):
    """Plaster on the inside of a wall. face: the surface that is seen."""
    solid(mesh, face, u0, u1, 0, top, .02, PLASTER, holes, None, HYPOTHETICAL, lod=lod, cap=False, inside=False)


def face_windows(mesh, start, x, z, middles):
    """The upright sides of the windows of an apse, added since start, are turned towards the middle of their opening."""
    for i in range(start, len(mesh.v)):
        c, n = mesh.v[i].mean(0), mesh.n[i][0]
        a = math.atan2(c[2] - z, c[0] - x)
        along = np.array([-math.sin(a), 0, math.cos(a)])
        if len(mesh.v[i]) == 4 and abs(n @ along) > .9:
            m = min(middles, key=lambda m: abs(m - a))
            if (n @ along) * (m - a) < 0:
                mesh.n[i], mesh.f[i] = -mesh.n[i], mesh.f[i][:, ::-1]


def nave(mesh, lod):
    windows = [around(x, .85, 8.0, 9.4, rise=.42) for x in np.arange(1.2, 23, 2.45)]
    for z, stands in ((-ROW, STANDS_NORTH), (ROW, STANDS_SOUTH)):
        for i, (x, top) in enumerate(zip(XS, stands)):
            foot, edges = FEET.get(i, (NORTH_FOOT, None)) if z < 0 else (0, None)
            level = INFERRED if top is None else MEASURED
            if foot:
                a, b, c, d = edges or (-.39, .39, -.39, .39)
                box(mesh, x + a, x + b, 0, foot, z + c, z + d, CAP, level)                # one block with the plinth above it
            reused(mesh, x, z, foot, COLUMN, SHAFT, lod, level, top, .38, .58, fine=top == 9, edges=edges)
        arcade(mesh, IN_W, FACE, XS, z, THICK, COLUMN, COLUMN + .95, NAVE_TOP, SHAFT, lod, PLASTER, None, HYPOTHETICAL, windows)
        solid(mesh, south(z + THICK / 2), FACE, OUT_E, AISLE_HIGH - .5, NAVE_TOP, THICK, PLASTER, (), None, HYPOTHETICAL, lod=lod, cap=False)   # over the apse
        for w in windows:
            grille(mesh, south(z + THICK / 2), w, THICK, IRON, HYPOTHETICAL, gap=.19, lod=lod)
    if lod:
        return
    for x in np.linspace(-.8, 23, 10):          # tie beams of the open roof
        box(mesh, x - .1, x + .1, NAVE_TOP - .12, NAVE_TOP + .10, -ROW, ROW, TIMBER, HYPOTHETICAL)


def roof_line(z):
    """Top of the walls under the roofs of the aisles."""
    fall = (AISLE_HIGH - AISLE_LOW) / (OUT_Z - ROW - THICK / 2)
    return AISLE_HIGH - (abs(z) - ROW - THICK / 2) * fall - .12 * math.hypot(1, fall)


def facing(mesh, face, runs, evidence=INFERRED):
    """Marble at the foot of the walls: it is recorded, its height and colours are not."""
    for a, b in runs:
        face.box(mesh, a, b, .002, 1.55, 0, .025, DADO, evidence)
        face.box(mesh, a, b, 1.55, 1.66, 0, .045, DARK, evidence)


def shell(mesh, lod):
    inner = ROW + THICK / 2
    front = [around(0, 2.32, 0, 3.4), around(-6.7, 1.55, 0, 2.6), around(6.5, 1.60, 0, 2.6)]
    high = [around(z, .95, 7.6, 9.3, rise=.47, evidence=HYPOTHETICAL) for z in (-1.7, 0, 1.7)]
    solid(mesh, west(OUT_W), -inner, inner, 0, NAVE_TOP, OUT_W * -1 + IN_W, STONE, [front[0], *high], WALL_WEST, HYPOTHETICAL, lod=lod, ends=True)
    gable_end(mesh, OUT_W, -1, 0, inner, NAVE_TOP, RIDGE - .15, .9, STONE, HYPOTHETICAL, PLASTER)
    slope = roof_line
    lining(mesh, east(IN_W + .02), -inner, inner, NAVE_TOP, [front[0], *high], lod)
    for h in high:
        grille(mesh, west(OUT_W), h, IN_W - OUT_W, IRON, HYPOTHETICAL, gap=.19, lod=lod)
    for z0, z1, d in ((-OUT_Z, -inner, front[1]), (inner, OUT_Z, front[2])):
        solid(mesh, west(OUT_W), z0, z1, 0, slope, .95, STONE, [d], WALL_WEST, HYPOTHETICAL, lod=lod)
        lining(mesh, east(IN_W + .02), z0, z1, slope, [d], lod)
    for d in front:                             # sills: the one of the middle door lies .20 m above the southern bases
        box(mesh, OUT_W - .02, IN_W + .02, 0, SILL, d['a'], d['b'], STONE, MEASURED if d is front[0] else INFERRED)
    box(mesh, IN_W + .02, IN_W + .34, 0, SILL / 2, front[0]['a'], front[0]['b'], STONE, INFERRED)
    edges = [-IN_Z, *(e for d in (front[1], front[0], front[2]) for e in (d['a'], d['b'])), IN_Z]
    facing(mesh, east(IN_W + .02), list(zip(edges[::2], edges[1::2])))
    doors = {-1: [around(x, 1.1, 0, 2.4, evidence=e) for x, e in ((3.7, None), (10.6, None), (17.8, INFERRED))], 1: [around(x, 1.6, 0, 2.6) for x in (4.6, 21.3)]}
    for side, face in ((1, south(OUT_Z)), (-1, north(-OUT_Z))):
        lights = [around(x, .7, 3.7, 4.8, rise=.35, evidence=HYPOTHETICAL) for x in np.arange(1.2, 23, 4.9)]
        lost = [hole(doors[-1][0]['b'], x, y0, y1) for x, y0, y1 in BROKEN] if side < 0 else []
        start = len(mesh.v)
        solid(mesh, face, OUT_W, OUT_E, 0, AISLE_LOW, .95, STONE, [*doors[side], *lost, *lights], WALL_SOUTH if side > 0 else WALL_NORTH, HYPOTHETICAL, lod=lod, cap=False)
        if lost:
            beam_hole(mesh, start, doors[side][0]['a'])
            for h in lost:                      # the outer part of the wall is there; the inner one is completed
                box(mesh, h['a'], h['b'], h['y0'], h['y1'], -OUT_Z, BROKEN_DEEP * -1 - IN_Z, STONE, MEASURED if h['y1'] < 1.3 else INFERRED)
                box(mesh, h['a'], h['b'], h['y0'], h['y1'], BROKEN_DEEP * -1 - IN_Z, .001 - IN_Z, STONE, HYPOTHETICAL)
        for d in doors[side]:
            if d['evidence']:
                broken_ends(mesh, face, d['a'], d['b'], 1.10, .95)
        inside = north(IN_Z - .02) if side > 0 else south(.02 - IN_Z)
        lining(mesh, inside, IN_W, FACE, AISLE_LOW, [*doors[side], *lights], lod)
        for h in lights:
            grille(mesh, face, h, .95, IRON, HYPOTHETICAL, gap=.19, lod=lod)
        for d in doors[side]:                   # sills
            box(mesh, d['a'], d['b'], -.05, .03, side * (IN_Z - .02), side * (OUT_Z + .02), STONE, d['evidence'] or MEASURED)
        edges = [IN_W + .06, *(e for d in doors[side] for e in (d['a'], d['b'])), FACE]
        facing(mesh, inside, list(zip(edges[::2], edges[1::2])))
        shed_roof(mesh, OUT_W - .2, OUT_E + .2, (AISLE_HIGH, side * inner), (AISLE_LOW, side * (OUT_Z + .1)), lod)
        for x in () if lod else np.linspace(-.8, 23, 10):
            box(mesh, x - .08, x + .08, AISLE_LOW - .22, AISLE_LOW - .05, side * inner, side * IN_Z, TIMBER, HYPOTHETICAL)
    gable_roof(mesh, OUT_W - .3, OUT_E + .3, 0, inner, NAVE_TOP, RIDGE, lod)


def east_end(mesh, lod):
    inner = ROW + THICK / 2
    x, _, r = APSE
    e, lift = HYPOTHETICAL, CHANCEL[2]
    solid(mesh, west(FACE), -inner, inner, 0, NAVE_TOP, x - FACE, PLASTER, [hole(.03 - r, r - .03, 0, SPRING + r - .03, r - .03)], 1.0, e, lod=lod, cap=False)
    # The gable wall stands over the half dome and follows it.
    low, d = SPRING + r * .55 - .1, r * r - (OUT_E - .15 - x) ** 2 + .1
    w = math.sqrt(d - (low - SPRING) ** 2)
    solid(mesh, east(OUT_E), -inner, inner, low, NAVE_TOP, .15, STONE, [hole(-w, w, low, SPRING + math.sqrt(d), rise=SPRING + math.sqrt(d) - low, shape='flat')], None, e, lod=lod, cap=False)
    box(mesh, OUT_E, OUT_E + .10, SPRING + 3.25, SPRING + math.sqrt(d) + .1, -1.3, 1.3, STONE, e)
    gable_end(mesh, OUT_E, 1, 0, inner, NAVE_TOP, RIDGE - .15, .5, STONE, e, PLASTER)
    lights = [(a, .11, 3.4, 4.6) for a in (-.5, 0, .5)]
    start = len(mesh.v)
    apse(mesh, x, 0, r, .90, 0, lift, SPRING, lod, STONE, PLASTER, 1.0, rest=e, windows=lights)
    face_windows(mesh, start, x, 0, [w[0] for w in lights])
    sx, sz, sr = SIDE
    slope = roof_line
    for s in (1, -1):
        facing(mesh, west(FACE), [sorted((s * r, s * (sz - sr))), sorted((s * (sz + sr), s * IN_Z))], HYPOTHETICAL)
    for side in (1, -1):
        z0, z1 = sorted((side * inner, side * IN_Z))
        solid(mesh, west(FACE), z0, z1, 0, slope, sx - FACE, PLASTER, [hole(side * sz - sr, side * sz + sr, 0, SIDE_SPRING + sr, sr)], .9, e, lod=lod, cap=False)
        z0, z1 = sorted((side * (r + .3), side * OUT_Z))
        solid(mesh, east(OUT_E), z0, z1, 0, slope, .24, STONE, [around(side * sz, .55, 2.2, 3.3, rise=.27, evidence=e)], .9, e, lod=lod, cap=False)        # no thicker: the side recess is right behind it
        start = len(mesh.v)
        apse(mesh, sx, side * sz, sr, .3, 0, lift, SIDE_SPRING, lod, PLASTER, PLASTER, .9, rest=e, shell=False, windows=[(0, .2, 2.2, 3.3)])
        face_windows(mesh, start, sx, side * sz, [0])
        t = np.linspace(-math.pi / 2, math.pi / 2, (12, 6)[lod] + 1)       # top and back of what stands of the side recess
        at = lambda q, k, y: (sx + q * math.cos(k), y, side * sz + q * math.sin(k))
        for a, b in zip(t, t[1:]):
            mesh.quad(at(sr + .003, a, .895), at(sr + .003, b, .895), at(sr + .2, b, .895), at(sr + .2, a, .895), STONE, MEASURED)
            mesh.quad(at(sr + .2, b, 0), at(sr + .2, a, 0), at(sr + .2, a, .895), at(sr + .2, b, .895), STONE, MEASURED)
        floor(mesh, FACE - .4, sx + sr, side * sz - sr, side * sz + sr, lift, MARBLE, INFERRED)
        box(mesh, FACE - .75, FACE - .4, 0, lift / 2, side * sz - sr, side * sz + sr, MARBLE, INFERRED)
        box(mesh, FACE - .4, FACE, 0, lift, side * sz - sr, side * sz + sr, MARBLE, INFERRED)
    # Bench for the clergy: 1.40 m high, about a metre wide, five steps in the middle.
    n = (24, 12)[lod]
    a = np.linspace(-math.pi / 2, math.pi / 2, n + 1)
    at = lambda q, t, y: (x + q * math.cos(t), y, q * math.sin(t))
    for p, q in zip(a, a[1:]):
        stairs = abs((p + q) / 2) < .22
        for k in range(5 if stairs else 1):
            y0, y1 = (lift + .28 * k, lift + .28 * (k + 1)) if stairs else (lift, lift + 1.4)
            r0 = r - 1.0 - (.28 * (4 - k) if stairs else 0)
            r1 = r0 + .28 if stairs and k < 4 else r
            mesh.quad(at(r0, p, y0), at(r0, p, y1), at(r0, q, y1), at(r0, q, y0), MARBLE, MEASURED)
            mesh.quad(at(r0, p, y1), at(r1, p, y1), at(r1, q, y1), at(r0, q, y1), MARBLE, MEASURED)
    # Chancel platform with a lattice screen about a metre high.
    cx, cz, _ = CHANCEL
    box(mesh, cx - .32, cx, 0, lift / 2, -cz, cz, MARBLE, MEASURED)
    box(mesh, cx, x + .2, 0, lift, -cz, cz, MARBLE, MEASURED)
    runs = [((cx + .12, z0), (cx + .12, z1)) for z0, z1 in ((-cz + .1, -.75), (.75, cz - .1))] + [((cx + .12, s * (cz - .1)), (FACE - .5, s * (cz - .1))) for s in (1, -1)]
    for (ax, az), (bx, bz) in runs:
        length = math.hypot(bx - ax, bz - az)
        m = max(1, round(length / 1.45))
        for i in range(m + 1):
            px, pz = ax + (bx - ax) * i / m, az + (bz - az) * i / m
            box(mesh, px - .08, px + .08, lift, lift + 1.08, pz - .08, pz + .08, MARBLE, INFERRED)
        w = .035
        if ax == bx:
            box(mesh, ax - w, ax + w, lift, lift + .16, az, bz, MARBLE, INFERRED)
            box(mesh, ax - w, ax + w, lift + .84, lift + .98, az, bz, MARBLE, INFERRED)
        else:
            box(mesh, ax, bx, lift, lift + .16, az - w, az + w, MARBLE, INFERRED)
            box(mesh, ax, bx, lift + .84, lift + .98, az - w, az + w, MARBLE, INFERRED)
        count = 0 if lod else round(length / .23)
        for i in range(count):                  # openwork: upright bars and a middle rail stand for the lattice
            t = (i + .5) / count
            px, pz = ax + (bx - ax) * t, az + (bz - az) * t
            box(mesh, px - .025, px + .025, lift + .16, lift + .84, pz - .025, pz + .025, MARBLE, INFERRED)
    for s in (1, -1):                           # low benches of the presbyters right behind the side screens; the west end of the northern one is on the plan
        for x0, x1, e in ((20.2, 20.7, MEASURED if s < 0 else INFERRED), (20.7, FACE - .6, INFERRED)):
            box(mesh, x0, x1, lift, lift + .40, s * (cz - .20), s * (cz - .60), CAP, e)
            box(mesh, x0 - (.03 if x0 < 20.5 else 0), x1, lift + .40, lift + .45, s * (cz - .20), s * (cz - .63), CAP, e)
    # Slots in the column bases show that screens closed off the two western corners of the hall. Their form is not known.
    for s, foot in ((1, 0), (-1, NORTH_FOOT)):
        z0, z1 = sorted((s * (ROW + .30), s * (IN_Z - .03)))
        for (ax, az), (bx, bz) in (((XS[0] + .3, s * ROW), (XS[1] - .3, s * ROW)), ((XS[1], z0), (XS[1], z1))):
            w = .05
            box(mesh, min(ax, bx) - (w if ax == bx else 0), max(ax, bx) + (w if ax == bx else 0), 0, 1.0, min(az, bz) - (w if az == bz else 0), max(az, bz) + (w if az == bz else 0), MARBLE, HYPOTHETICAL)
    for dx in (-.45, .45):
        for dz in (-.75, .75):
            mesh.lathe(22.6 + dx, dz, [(lift, .07), (lift + .9, .07)], MARBLE, HYPOTHETICAL, (12, 6)[lod])
    box(mesh, 22.0, 23.2, lift + .9, lift + 1.0, -.95, .95, MARBLE, HYPOTHETICAL)


def court(mesh, lod):
    x0, x1 = COURT_XS[0], COURT_XS[-1]
    spots = [(x, z) for x in COURT_XS for z in (COURT_N, COURT_S)] + [(x1, z) for z in COURT_EAST] + [(x0, z) for z in COURT_WEST]
    for x, z in spots:
        reused(mesh, x, z, 0, COURT_COLUMN, .25, 1, *((MEASURED, .5) if x > x0 + .1 else (INFERRED, None)), .34, .50)
    y0, y1, w = COURT_COLUMN, COURT_COLUMN + .42, .24
    box(mesh, x0 - w, x1 + w, y0, y1, COURT_N - w, COURT_N + w, STONE, HYPOTHETICAL)
    box(mesh, x0 - w, x1 + w, y0, y1, COURT_S - w, COURT_S + w, STONE, HYPOTHETICAL)
    for x in (x0, x1):
        box(mesh, x - w, x + w, y0, y1, COURT_N + w, COURT_S - w, STONE, HYPOTHETICAL)
    gate = around(PORTAL, 2.80, 0, 4.2)
    solid(mesh, north(-OUT_Z), COURT_W - WALL, OUT_W, 0, COURT_WALL + .25, .95, STONE, [gate], 1.0, HYPOTHETICAL, lod=lod)
    solid(mesh, south(OUT_Z), COURT_W - WALL, OUT_W, 0, COURT_WALL + .25, .95, STONE, (), .8, HYPOTHETICAL, lod=lod)
    solid(mesh, west(COURT_W - WALL), -OUT_Z, OUT_Z, 0, COURT_WALL + .25, WALL, STONE, [around(0, 1.8, 0, 2.9, evidence=HYPOTHETICAL)], .6, HYPOTHETICAL, lod=lod)
    broken_ends(mesh, west(COURT_W - WALL), -.9, .9, .6, WALL)
    # Four sloping roofs around the open middle.
    e = .45
    a = [(x0 + e, COURT_EAVE, COURT_S - e), (x1 - e, COURT_EAVE, COURT_S - e), (x1 - e, COURT_EAVE, COURT_N + e), (x0 + e, COURT_EAVE, COURT_N + e)]
    b = [(COURT_W, COURT_WALL, IN_Z), (OUT_W, COURT_WALL, IN_Z), (OUT_W, COURT_WALL, -IN_Z), (COURT_W, COURT_WALL, -IN_Z)]
    for i in range(4):
        j = (i + 1) % 4
        roof_face(mesh, [a[j], a[i], b[i], b[j]], lod)
    # The two giant columns in front of the north gate, with a plain beam and gable.
    for x, z in PORCH:
        reused(mesh, x, z, -.3, PORCH_HEIGHT, .50, lod, *((INFERRED, None) if x > PORTAL else (MEASURED, 6.0)), .62, 1.05, fine=False)
    p0, p1 = PORCH[0][0] - .55, PORCH[1][0] + .55
    box(mesh, p0, p1, PORCH_HEIGHT, PORCH_HEIGHT + .75, -14.05, -12.95, STONE, HYPOTHETICAL)
    for x in (p0, p1 - .7):
        box(mesh, x, x + .7, PORCH_HEIGHT, PORCH_HEIGHT + .75, -12.95, -OUT_Z, STONE, HYPOTHETICAL)
        box(mesh, x, x + .7, -.3, PORCH_HEIGHT, -OUT_Z - .7, -OUT_Z, STONE, HYPOTHETICAL)
    top, m, up = PORCH_HEIGHT + .75, (p0 + p1) / 2, 1.05
    mesh.triangle((p1, top, -14.05), (p0, top, -14.05), (m, top + up, -14.05), STONE, HYPOTHETICAL)
    mesh.triangle((p0, top, -OUT_Z + .01), (p1, top, -OUT_Z + .01), (m, top + up, -OUT_Z + .01), STONE, HYPOTHETICAL)
    closed_roof(mesh, [(p0 - .2, top - .05, -14.2), (p0 - .2, top - .05, -OUT_Z), (m, top + up + .1, -OUT_Z), (m, top + up + .1, -14.2)], lod)
    closed_roof(mesh, [(p1 + .2, top - .05, -OUT_Z), (p1 + .2, top - .05, -14.2), (m, top + up + .1, -14.2), (m, top + up + .1, -OUT_Z)], lod)


def floors(mesh, lod):
    f = lambda *a, c, e=INFERRED: floor(mesh, *a, c, e)
    f(OUT_W - .2, FACE + .4, -IN_Z - .2, IN_Z + .2, 0, c=GREY)
    f(COURT_W - .2, OUT_W, -IN_Z - .2, IN_Z + .2, 0, c=GREY, e=MEASURED)
    f(PORCH[0][0] - 1.5, PORCH[1][0] + 1.5, -14.8, -IN_Z - .2, -.004, c=GREY)
    if lod:
        f(IN_W, CHANCEL[0] - .33, -ROW + .42, ROW - .42, .006, c=MARBLE)
    else:                                       # white marble slabs with blue veins; the size of each slab is an example
        for i, x in enumerate(np.arange(IN_W, CHANCEL[0] - .35, 1.14)):
            for j, z in enumerate(np.linspace(-ROW + .42, ROW - .42, 7)[:-1]):
                w = min(1.128, CHANCEL[0] - .33 - x)
                f(x, x + w, z, z + 1.478, .006, c=VEIN if (i * 5 + j * 3) % 7 < 3 else MARBLE)
    florets(mesh, lod, .2, 20.0, ROW + .5, IN_Z - .10)
    # Patterned stone tiles: recorded at these three places, the pattern itself is not.
    colors = (WHITE, BLACK, RED, GREY, OCHRE)
    for x0, x1, s in ((IN_W + .1, 3.0, -1), (20.2, FACE - .85, 1), (20.2, FACE - .85, -1)):
        z0, z1 = sorted((s * (ROW + .5), s * (IN_Z - .10)))
        if lod:
            floor(mesh, x0, x1, z0, z1, .006, WHITE, INFERRED)
        else:
            carpet(mesh, x0, x1, z0, z1, .002, colors, 1, 1, HYPOTHETICAL, border=.30, pattern='octagons', size=.62)


def florets(mesh, lod, x0, x1, z0, z1):
    """Mosaic of the south aisle: the text calls it a popular floret pattern. Rows of small red buds on a white ground, in a plain frame."""
    e = INFERRED
    for inset, color in ((0, WHITE), (.12, BLACK), (.16, WHITE), (.24, RED), (.32, WHITE)):
        floor(mesh, x0 + inset, x1 - inset, z0 + inset, z1 - inset, .004 + inset * .02, color, e)
    y, step = .013, (.38, .84)[lod]
    a, b, c, d = x0 + .50, x1 - .50, z0 + .50, z1 - .50
    nx, nz = round((b - a) / step), round((d - c) / step)
    for j in range(2 * nz + 1):
        for i in range(nx + 1 - j % 2):
            x, z = a + (b - a) * (i + .5 * (j % 2)) / nx, c + (d - c) * j / (2 * nz)
            k = (1, 1.8)[lod]
            shape(mesh, [(x - .008 * k, z), (x + .008 * k, z), (x + .008 * k, z + .085 * k), (x - .008 * k, z + .085 * k)], y, STEM, e)
            for q in (-1, 0, 1):                # three petals that open away from the stem
                t = -math.pi / 2 + q * .75
                u, v = math.cos(t), math.sin(t)
                at = lambda l, w: (x + (u * l - v * w) * k, z + (v * l + u * w) * k)
                shape(mesh, [at(0, 0), at(.045, .020), at(.080, 0), at(.045, -.020)], y + .001, RED, e)


def bare(mesh):
    """What stands of the east end is bare stone; its plaster is a guess and lies over it as a thin coat."""
    for i in range(len(mesh.v)):
        v, n, c, f = mesh.v[i], mesh.n[i], mesh.c[i], mesh.f[i]
        if tuple(c[0, :3]) == PLASTER and c[0, 3] == MEASURED:
            mesh.add(v + n * .005, n, f - f.min(), PLASTER, HYPOTHETICAL)
            c[:, :3] = STONE


def build(lod):
    mesh = Mesh()
    nave(mesh, lod)
    shell(mesh, lod)
    east_end(mesh, lod)
    bare(mesh)
    court(mesh, lod)
    floors(mesh, lod)
    skirt(mesh, COURT_W - WALL, OUT_E, -OUT_Z, OUT_Z, STONE)
    ground(mesh, (COURT_W - WALL, OUT_E, -14.8, OUT_Z), (-40, 44, -34, 28), -.12, GROUND)
    place(mesh, (7.35, 0, 0), -90)
    return finish(mesh, lod, ROUGHNESS, limit=(2.6, 4.5))


def check(v, n, c, f):
    real = v[c[:, 3] == MEASURED]
    for x in (-ROW, ROW):                       # the marked columns, after the turn
        shaft = real[np.hypot(real[:, 0] - x, real[:, 2]) < .6]
        assert abs((shaft[:, 0].max() + shaft[:, 0].min()) / 2 - x) < .01 and abs(shaft[:, 1].max() - COLUMN) < .01
    assert abs(v[c[:, 3] >= HYPOTHETICAL][:, 1].max() - RIDGE) < .2


if __name__ == '__main__':
    save(OUT, build, check, 'Civic Complex Church, Pella', Path(__file__).name)
