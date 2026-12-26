"""Build assets/ar/amman-roman-theatre-stage/model.glb: the stage building of the Roman theatre in Amman.

Plan: Spanish survey of 1970 (Almagro, ADAJ 27) and the survey of 2020-23 (Amoruso et al. 2024, fig. 3).
First storey: from the columns that stand again on the stage; its heights are measured in two photographs, not published. Second and third storey: the proposal of Amoruso et al.,
fig. 6; there is no direct evidence for them. Numbers and sources: docs/ar/research/amman-roman-theatre-stage-building.md
Usage: python tools/ar/build_amman_roman_theatre_stage.py
"""
from pathlib import Path
import math

import numpy as np

from church import HYPOTHETICAL, INFERRED, MEASURED, Mesh, around, box, east, finish, floor, ground, hole, north, save, solid, south, west
from build_mafraq_umm_al_jimal_west_church import planks
from fort import skin
from solids import abacus, leaf, prism, round_capital, round_column, scroll, slab, sweep

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'amman-roman-theatre-stage'

# 0 is the middle of the central door on the front line of the column platform, at stage level. +X east, +Z towards the seats.
HALF = 23.15
WALL_FRONT, WALL_BACK, OUTER_IN, OUTER_OUT = -2.6, -4.75, -7.75, -9.35
CENTRE, SIDE = (1.475, 4.6), (16.8, 19.7, 4.5)
COLUMNS, COLUMN_Z = (2.7, 6.9, 9.0, 13.6, 15.7, 20.7, 22.5), -.5
RETURN = (22.5, 1.3)
# Arched doorway in each side wall, read in three solved photographs (Commons, 175 for the east, 136 and 233 for the west), +-.25 m:
# middle, half width, springing, width of the moulding. The west arch is lower: springing 2.7 to 2.9, crown 4.1 to 4.4. The wall itself stands 6.2 to 7.0 high.
GATE, WEST_SPRING, SIDE_STANDS = (3.35, 1.45, 3.1, .5), 2.8, 6.5
PODIUM, COLUMN = 2.0, 5.5                           # from two photographs of 2012 solved together: 2.00 and 5.51, about 0.1 either way
STAGE_EDGE, LIP, ORCHESTRA = 6.95, 1.35, -1.5
# Low front wall, measured in the photograph Amman Amphitheater 23: the little columns, the depth of the niches and the end of the wall.
POSTS = (.96, 2.69, 4.64, 6.36, 8.30, 9.93, 11.82, 13.5)
NICHE_DEEP, FRONT_END = .92, 14.6
STEPS, TREAD = 5, .33                               # stairs at both ends: five steps are seen, their size is estimated from the same photograph
RADIUS = .33
# How high each shaft stands on the platform, measured in the same photographs; the two complete columns have their capitals.
STANDS = {2.7: COLUMN, 15.7: COLUMN, -9.0: 3.6, -2.7: 2.7, -6.9: 1.6, -13.6: 1.2, -15.7: 1.6, 6.9: 3.1, 9.0: 2.9, 13.6: 2.7, 20.7: 2.2, 22.5: 2.0}
RUIN = 5.4
FIRST = (PODIUM, COLUMN, 1.1)                       # the beam is a fifth of the column, as in the proposal
# --- Proposal for the upper storeys: pedestal, column, beam. ---
SECOND, THIRD = (1.0, 5.1, 1.0), (.5, 3.9, .8)
Y1 = sum(FIRST)
Y2 = Y1 + sum(SECOND)
TOP = Y2 + sum(THIRD)
NICHES = (4.8, 11.35)                               # upper storeys, proposal
# Row of columns on the square behind the building: the eight that stand, from the plan of 2024 and Hadidi 1974, fig. 7.
# The first capital and the underside of the beam (7.0 above the stage) are read in the solved photograph Amman Amphitheater 15.
PORTICO = [-30.6 - 2.92 * i for i in range(8)]
PORTICO_Z, SQUARE, PORTICO_R = -15.8, -.6, .37
PORTICO_PARTS = (.29, .71, 5.64, .96)               # block, base, shaft (what is left of the measured height), capital
LOWER_NICHES = (8.2, 14.9, 21.7)                    # small real niches behind the pairs of columns, from the photographs

SLABS, POST, LOWER, COPING = (226, 208, 182), (214, 178, 134), (158, 132, 104), (240, 232, 216)      # low front wall, its little columns, the dark foot of the column platform, the pale coping
STONE, WARM, CARVED, SHAFT = (222, 204, 176), (212, 186, 158), (228, 212, 186), (220, 200, 174)
BACK, PLANKS, PAVING, DARK = (178, 156, 130), (150, 112, 78), (212, 198, 172), (120, 100, 80)
DOOR, IRON = (112, 80, 54), (58, 53, 49)
CREAM, EARTHY, BURNT = (236, 222, 206), (208, 176, 144), (170, 140, 114)      # paler, browner and darkest stones of the back wall
WORN = (198, 172, 142)                              # carving worn down to a rough face
FLANK, FRAME, EDGE = (206, 178, 138), (218, 192, 154), (184, 156, 126)       # browner stone of the side walls; dirty front edge of the pale coping
ROUGHNESS = {COPING: .7, SLABS: .7, POST: .7, LOWER: .8, STONE: .72, WARM: .74, CARVED: .7, SHAFT: .62, BACK: .8, PLANKS: .75, PAVING: .8, DARK: .9, DOOR: .8, IRON: .6, CREAM: .72, EARTHY: .74, BURNT: .78, WORN: .82, FLANK: .8, FRAME: .8, EDGE: .85}
PLATFORM_PROFILE = [(.14, 0), (.14, .28), (.05, .40), (0, .44), (0, PODIUM - .42), (.06, PODIUM - .36), (.14, PODIUM - .24), (.17, PODIUM - .2), (.17, PODIUM)]
BEAM = [(0, 0), (0, .13), (.02, .14), (.02, .27), (.05, .30), (.05, .33), (.015, .35), (.015, .55), (.06, .58), (.06, .63), (.10, .64),
        (.10, .71), (.24, .74), (.24, .84), (.33, .97), (.33, 1)]
BEAM_FAR = [(0, 0), (.05, .32), (.015, .34), (.015, .55), (.10, .64), (.10, .71), (.24, .74), (.33, .98)]
PLATFORM_FAR = [(.14, 0), (.14, .28), (0, .44), (0, PODIUM - .42), (.17, PODIUM - .2), (.17, PODIUM)]


# Stones of the back wall that differ in colour, read block by block in the match photograph laid flat on the wall (Amman Amphitheater 23).
# Where a column hides the wall nothing is drawn. Bottom and top of the row: (left, right) of every stone.
BLOCKS = {
    CREAM: {(2.94, 3.41): ((10.8, 11.22),),
        (3.41, 3.88): ((6.12, 6.47), (3.32, 3.67), (11.65, 12.2), (11.2, 11.65), (10.02, 10.4),),
        (3.88, 4.35): ((-13.33, -12.7), (-14.33, -14.03), (6.35, 6.9), (3.32, 3.65), (11.75, 12.25), (10.47, 11.02), (10.02, 10.47),),
        (4.35, 4.82): ((-21.13, -20.3), (-15.8, -15.45), (-12.48, -11.95), (-13.35, -12.85), (-3.85, -3.33), (-5.03, -4.73), (-6.05, -5.33), (-6.93, -6.05), (6.15, 6.6), (4.52, 5.42), (3.95, 4.52), (3.65, 3.95), (3.32, 3.65), (8.77, 9.12), (12.47, 13.22), (11.87, 12.47), (10.62, 11.15), (10.32, 10.62), (20.32, 20.77),),
        (4.82, 5.29): ((-23, -22.7), (-21.13, -20.65), (-15.8, -15.45), (-10.45, -10), (-12.1, -11), (-13.38, -12.58), (-14.33, -13.98), (-9.13, -8.75), (-3.1, -2.55), (-5.15, -4.53), (-5.88, -5.48), (-7.13, -6.43), (-7.63, -7.13), (2.1, 2.42), (6.6, 6.9), (6.3, 6.6), (5.75, 6.3), (4.57, 5.22), (4.05, 4.57), (3.32, 4.05), (12.35, 12.97), (11.25, 12.35), (9.9, 10.67), (9.27, 9.9), (8.77, 9.27), (20.32, 21.15),)},
    EARTHY: {(2, 2.47): ((-23, -22.45), (-21.13, -20.3), (-16.18, -15.45), (-10.3, -10), (-10.6, -10.3), (-11.2, -10.6), (-11.95, -11.2), (-13.55, -13.1), (-14, -13.55), (-4.68, -3.85), (6, 6.9), (5.05, 6), (4.52, 5.05), (3.9, 4.52), (8.77, 9.12), (13.35, 14), (12.37, 13.35), (11.82, 12.37), (11.42, 11.82), (10.7, 11.05), (10.02, 10.4), (20.32, 20.62),),
        (2.47, 2.94): ((-20.63, -20.3), (-15.88, -15.45), (-10.6, -10.3), (-11.48, -11.03), (-12.15, -11.48), (-13.15, -12.15), (-14, -13.15), (-3.63, -3.33), (-4.68, -3.93), (6.3, 6.9), (5.85, 6.3), (4.47, 5.5), (3.85, 4.17), (8.77, 9.12), (13.67, 14), (13, 13.67), (12.47, 13), (11.77, 12.47), (10.37, 11.07), (15.47, 16.2),),
        (2.94, 3.41): ((-20.6, -20.3), (-15.88, -15.45), (-16.18, -15.88), (-10.45, -10), (-11.78, -10.78), (-12.2, -11.78), (-12.73, -12.2), (-14.33, -13.6), (-9.13, -8.75), (-3.63, -3.33), (-4, -3.63), (4.87, 5.35), (4.55, 4.87), (4.12, 4.55), (8.77, 9.12), (11.75, 12.42), (11.22, 11.75), (10.5, 10.8), (15.47, 16.2),),
        (3.41, 3.88): ((-22.7, -22.25), (-21.13, -20.83), (-11.15, -10), (-11.78, -11.48), (-13.33, -12.95), (-13.63, -13.33), (-14.33, -13.93), (-3.68, -3.33), (-4.33, -3.98), (-5.28, -4.33), (-5.85, -5.28), (-6.6, -6.2), (-7.25, -6.95), (-7.63, -7.25), (-2.43, -2.08), (2.1, 2.42), (6.47, 6.9), (5.7, 6.12), (3.67, 4.6), (13.7, 14), (15.9, 16.2),),
        (3.88, 4.35): ((-23, -22.25), (-20.6, -20.3), (-11.7, -11.03), (-4.28, -3.33), (-5.63, -4.85), (-7.3, -6.53), (4.35, 4.65), (12.67, 13.5), (11.42, 11.75), (15.87, 16.2), (20.62, 21.15),),
        (4.35, 4.82): ((-23, -22.7), (-13.85, -13.35), (-4.73, -3.85), (6.6, 6.9), (5.72, 6.15), (13.65, 14), (11.15, 11.87), (15.47, 15.77),),
        (4.82, 5.29): ((-20.65, -20.3), (-16.18, -15.8), (-4.15, -3.75), (5.22, 5.75), (13.4, 13.7), (12.97, 13.4), (10.67, 11.25), (15.77, 16.2), (22.57, 23), (22.27, 22.57),)},
    BURNT: {(2, 2.47): ((-9.13, -8.75), (-3.85, -3.33), (-2.43, -2.08), (3.32, 3.9), (11.05, 11.42), (15.47, 16.2), (20.62, 21.15), (22.45, 23),),
        (2.47, 2.94): ((-21.13, -20.63), (-16.18, -15.88), (-3.93, -3.63), (-2.43, -2.08), (20.32, 21.15), (22.45, 23),),
        (2.94, 3.41): ((-21.13, -20.6), (-10.78, -10.45), (-5.63, -5.25), (-5.98, -5.63), (-6.28, -5.98), (-2.43, -2.08), (13.65, 14), (20.8, 21.15), (20.32, 20.8), (22.45, 23),),
        (3.41, 3.88): ((-23, -22.7), (-20.83, -20.3), (-16.18, -15.45), (-11.48, -11.15), (-12.65, -11.78), (-12.95, -12.65), (-9.13, -8.75), (-3.98, -3.68), (-6.2, -5.85), (15.47, 15.9), (20.8, 21.15), (20.32, 20.8), (22.45, 23),),
        (3.88, 4.35): ((-15.75, -15.45), (-9.13, -8.75), (-6.23, -5.93), (11.02, 11.42), (20.32, 20.62), (22.45, 23),),
        (4.35, 4.82): ((-22.7, -22.25), (-11.6, -11.03), (5.42, 5.72), (22.67, 23), (22.27, 22.67),),
        (4.82, 5.29): ((-11, -10.45), (-4.53, -4.15), (13.7, 14.05),)}}


def mirror(points):
    return [(-x, z) for x, z in points[::-1]]


def platform(mesh, lod):
    """The curved platform that carries the columns, in two halves either side of the central door."""
    n = (24, 8)[lod]
    shallow = [(4.78 - 1.33 * math.cos(math.pi * i / n), -1.15 * math.sin(math.pi * i / n) ** .8) for i in range(n + 1)]
    deep = [(11.2 - 1.9 * math.cos(math.pi * i / n), -1.9 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    first = [(1.8, WALL_FRONT), (1.8, 0), *shallow, *deep, (16.5, 0), (16.5, WALL_FRONT)]
    last = [(20.0, WALL_FRONT), (20.0, 0), (21.7, 0), (21.7, 1.72), (HALF, 1.72)]      # it ends at the frame of the side doorway
    for path in (first, last, mirror(first), mirror(last)):
        sweep(mesh, path, *((PLATFORM_FAR, [LOWER, LOWER, WARM, CARVED, CARVED]) if lod else (PLATFORM_PROFILE, [LOWER, LOWER, LOWER, WARM, CARVED, CARVED, CARVED, CARVED])), MEASURED, caps=False)
        for (xa, za), (xb, zb) in zip(path, path[1:]):
            if abs(xb - xa) < 1e-6:                 # top of the moulding along a side that runs towards the wall
                d, (z0, z1) = math.copysign(.17, za - zb), sorted((za, zb))
                x0, x1 = sorted((xa, xa + d))
                mesh.quad((x0, PODIUM, z1 + .17), (x1, PODIUM, z1 + .17), (x1, PODIUM, z0), (x0, PODIUM, z0), CARVED, MEASURED)
                continue
            count = max(1, round(abs(xb - xa) / 1.2))
            for i in range(count):
                s, t = i / count, (i + 1) / count
                a, b = (xa + (xb - xa) * s, za + (zb - za) * s), (xa + (xb - xa) * t, za + (zb - za) * t)
                lip = .17
                mesh.quad((a[0], PODIUM, a[1] + lip), (b[0], PODIUM, b[1] + lip), (b[0], PODIUM, WALL_FRONT), (a[0], PODIUM, WALL_FRONT), CARVED, MEASURED)


def groups(r):
    """Stretches of beam above the columns, from left to right; the ends turn along the side walls."""
    w = r + .06
    right = [(2.7 - w, 2.7 + w), (6.9 - w, 9.0 + w), (13.6 - w, 15.7 + w)]
    return [(-b, -a) for a, b in right[::-1]], right


def beam_path(r):
    near, far = WALL_FRONT + .10, COLUMN_Z + r + .02
    left, right = groups(r)
    path = [(-HALF, RETURN[1] + r + .06), (-22.5 + r + .02, RETURN[1] + r + .06), (-22.5 + r + .02, far), (-20.7 + r + .06, far), (-20.7 + r + .06, near)]
    for a, b in left + right:
        path += [(a, near), (a, far), (b, far), (b, near)]
    return path + [(-x, z) for x, z in path[:5][::-1]]


def entablature(mesh, y0, y1, r, lod, evidence):
    path, h = beam_path(r), y1 - y0
    beam = (BEAM, BEAM_FAR)[lod]
    colors = [CARVED if .33 < b[1] <= .58 or b[1] > .63 else STONE for b in beam[1:]]
    sweep(mesh, path, [(o * h * 1.05, y0 + t * h) for o, t in beam], colors, evidence, caps=False)
    edge = BEAM[-1][0] * h * 1.05
    for (xa, za), (xb, zb) in zip(path, path[1:]):
        if xb - xa < 1e-6:
            continue
        count = max(1, round((xb - xa) / 1.2))
        out = za > WALL_FRONT + .5
        a0, b0 = xa - (edge if out else 0), xb + (edge if out else 0)
        a0, b0 = max(a0, -HALF), min(b0, HALF)
        for i in range(count):
            u, v = a0 + (b0 - a0) * i / count, a0 + (b0 - a0) * (i + 1) / count
            y = y1 + (.002 if out else 0)
            mesh.quad((u, y, za + edge), (v, y, za + edge), (v, y, WALL_FRONT), (u, y, WALL_FRONT), CARVED, evidence)
            if out:
                u, v = xa + (xb - xa) * i / count, xa + (xb - xa) * (i + 1) / count
                mesh.quad((u, y0, WALL_FRONT), (v, y0, WALL_FRONT), (v, y0, za), (u, y0, za), CARVED, evidence)
    if lod == 0:                                    # row of small blocks under the cornice
        for (x0, z0), (x1, z1) in zip(path, path[1:]):
            run = math.dist((x0, z0), (x1, z1))
            u = np.array([x1 - x0, z1 - z0]) / run
            n, count = np.array([-u[1], u[0]]), int(run / .42)
            for i in range(count):
                c = np.array([x0, z0]) + u * (i + .5) * run / count + n * (.125 * h)
                at = lambda a, b, y: (c[0] + u[0] * a + n[0] * b, y0 + y * h, c[1] + u[1] * a + n[1] * b)
                b = .055 * h
                for q in ((at(-.1, b, .645), at(.1, b, .645), at(.1, b, .708), at(-.1, b, .708)),
                          (at(.1, b, .645), at(.1, -b, .645), at(.1, -b, .708), at(.1, b, .708)),
                          (at(-.1, -b, .645), at(-.1, b, .645), at(-.1, b, .708), at(-.1, -b, .708)),
                          (at(-.1, -b, .645), at(.1, -b, .645), at(.1, b, .645), at(-.1, b, .645))):
                    mesh.quad(*q, CARVED, evidence)


def simple_column(mesh, x, z, y0, y1, r, color, evidence):
    """Column for the simple version of the model: base, shaft and the outline of the capital."""
    slab(mesh, (x, z), r * 1.4, r * 1.4, y0, y0 + .3 * r, 0, color, evidence)
    mesh.lathe(x, z, [(y0 + .3 * r, r * 1.36), (y0 + r, r), (y1 - 2.35 * r, r * .87), (y1 - 2.2 * r, r * 1.05), (y1 - 1.1 * r, r * 1.2), (y1 - .33 * r, r * 1.6)], color, evidence, 10)
    slab(mesh, (x, z), r * 1.35, r * 1.35, y1 - .33 * r, y1, 0, color, evidence)


def front_column(mesh, x, z, y0, y1, r, color, evidence, tops):
    """solids.round_column with the capital worked out only where the visitors can see it; the back faces the wall."""
    base, h = r * 1.05, r * 2.35
    slab(mesh, (x, z), r * 1.4, r * 1.4, y0, y0 + base * .3, 0, color, evidence)
    mesh.lathe(x, z, [(y0 + base * t, r * s) for t, s in ((.3, 1.36), (.42, 1.4), (.55, 1.34), (.6, 1.2), (.7, 1.16), (.78, 1.24), (.9, 1.22), (.96, 1.06), (1, 1))],
               color, evidence, 20)
    size = lambda y: r * (1 - .13 * ((y - y0) / (y1 - y0)) ** 1.6)
    low = y1 - h
    for a, b, level in ((y0 + base, tops[0], evidence), (tops[0], low, tops[1])) if tops else ((y0 + base, low, evidence),):
        mesh.lathe(x, z, [(y, size(y)) for y in np.linspace(a, b, 3)], color, level, 20)
    level, r = tops[1] if tops else evidence, size(low)
    mesh.lathe(x, z, [(low - .002, r * .9), (low, r * 1.1), (low + .05 * h, r * 1.1), (low + .06 * h, r * .88), (low + .5 * h, r * .92),
                      (low + .72 * h, r * 1.08), (low + .86 * h, r * 1.34)], color, level, 16)
    for tier, (up, tall, lean) in enumerate(((.06, .38, .40), (.24, .44, .52))):
        for j in range(8):
            a = 2 * math.pi * (j + tier / 2) / 8
            out = np.array([math.cos(a), 0, math.sin(a)])
            leaf(mesh, np.array([x, low + up * h, z]) + out * r * (1.0, .94)[tier], out, np.array([-out[2], 0, out[0]]),
                 r * .70, tall * h, lean * r, 6 if out[2] > -.5 else 3, color, level, .30)
    for q in range(4):
        a = math.pi / 4 + q * math.pi / 2
        out, side = np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)])
        k = min(.13 * h, .30 * r)
        scroll(mesh, np.array([x, low + .86 * h - k, z]) + out * r * 1.62, side, k, r * .24, int(out[2] < 0), color, level)
        leaf(mesh, np.array([x, low + .50 * h, z]) + out * r * 1.02, out, side, r * .34, .34 * h, r * .52, 4, color, level)
    abacus(mesh, x, z, r * 1.5, low + .86 * h, y1, 0, 0, color, level)


def portico(mesh, lod):
    """The eight columns that stand on the square behind the west end, with their beam. Heights: see the research note."""
    pedestal, base, shaft, capital = PORTICO_PARTS
    z, r, y = PORTICO_Z, PORTICO_R, SQUARE + pedestal
    top = y + base + shaft + capital
    for x in PORTICO:
        slab(mesh, (x, z), r * 1.5, r * 1.5, SQUARE, y, 0, CARVED, MEASURED)
        if lod:
            simple_column(mesh, x, z, y, top, r, SHAFT, MEASURED)
            continue
        slab(mesh, (x, z), r * 1.42, r * 1.42, y, y + .2, 0, SHAFT, MEASURED)
        mesh.lathe(x, z, [(y + base * t, r * k) for t, k in ((.28, 1.38), (.42, 1.42), (.54, 1.36), (.6, 1.2), (.7, 1.16), (.8, 1.24), (.92, 1.2), (1, 1))], SHAFT, MEASURED, 12)
        mesh.lathe(x, z, [(t, r * (1 - .13 * ((t - y) / (top - y)) ** 1.6)) for t in np.linspace(y + base, top - capital, 3)], SHAFT, MEASURED, 12)
        round_capital(mesh, x, z, top - capital, top, r * .87, 1, SHAFT, MEASURED)
    a, b = PORTICO[-1] - .4, PORTICO[0] + .4
    for y0, y1, grow in ((0, .16, 0), (.16, .33, .02), (.33, .52, .04), (.52, .65, .10)):    # beam with three bands
        box(mesh, a - grow, b + grow, top + y0, top + y1, z - .36 - grow, z + .36 + grow, CARVED, MEASURED)
    box(mesh, a - .5, b + .5, ORCHESTRA - .05, SQUARE, z - .8, z + .8, PAVING, INFERRED)


def columns(mesh, base, height, r, lod, first=False, pedestal=0.0, simple=False):
    spots = [(s * x, COLUMN_Z) for x in COLUMNS for s in (1, -1)] + [(s * RETURN[0], RETURN[1]) for s in (1, -1)]
    for x, z in spots:
        level, tops = HYPOTHETICAL, None
        if first:
            stands = STANDS.get(x) if z == COLUMN_Z else None
            level = MEASURED if stands else INFERRED
            if stands and stands < height:
                tops = (base + stands, INFERRED)
        y = base + pedestal
        if pedestal:
            slab(mesh, (x, z), r * 1.5, r * 1.5, base, y - .14 * pedestal, 0, STONE, level)
            slab(mesh, (x, z), r * 1.72, r * 1.72, y - .14 * pedestal, y, 0, CARVED, level)
        if first and not lod:
            front_column(mesh, x, z, y, y + height, r, SHAFT, level, tops)
        elif first or not simple:
            round_column(mesh, x, z, y, y + height, r, lod, SHAFT, level, 0, tops)
        else:
            simple_column(mesh, x, z, y, y + height, r, SHAFT, level)


def aedicule(mesh, x, sill, half, top, pointed, lod, e):
    """Small framed niche with a gable or a round top. Only a plain base stands in it: where statues stood is not known."""
    face = south(WALL_FRONT)
    face.quad(mesh, ((x - half, sill, -.75), (x + half, sill, -.75), (x + half, top, -.75), (x - half, top, -.75)), BACK, e)
    face.box(mesh, x - half * .55, x + half * .55, sill, sill + .3, -.72, -.12, CARVED, e)
    for s in (-1, 1):
        u = x + s * (half + .14)
        face.box(mesh, u - .12, u + .12, sill, top, 0, .22, CARVED, e)
        face.box(mesh, u - .16, u + .16, top - .2, top, 0, .27, CARVED, e)
    face.box(mesh, x - half - .36, x + half + .36, sill - .2, sill, 0, .34, CARVED, e)
    face.box(mesh, x - half - .36, x + half + .36, top, top + .26, 0, .34, CARVED, e)
    w, y = half + .42, top + .26
    if pointed:
        prism(mesh, [(-w, y), (w, y), (0, y + .62)], (x, 0, WALL_FRONT), (1, 0, 0), (0, 0, 1), 0, .22, CARVED, e)
        for s in (-1, 1):
            prism(mesh, [(s * w, y), (0, y + .62), (0, y + .78), (s * (w + .06), y + .13)], (x, 0, WALL_FRONT), (1, 0, 0), (0, 0, 1), 0, .38, CARVED, e)
    else:
        n = (16, 6)[lod]
        arc = [(w * math.cos(math.pi * i / n), y + .6 * math.sin(math.pi * i / n)) for i in range(n + 1)]
        prism(mesh, arc, (x, 0, WALL_FRONT), (1, 0, 0), (0, 0, 1), 0, .32, CARVED, e)


def door_frame(mesh, face, x0, x1, top, lod):
    """Frame of a door as it stands, read in the match photograph: plain pilasters, a thin band, a block whose carved leaves are worn
    down to a rough face, and a lintel with two flat strips under a sloping crown."""
    rough = np.random.default_rng(7)
    n, m = (6, 3)[lod], (6, 3)[lod]
    for left in (x0 - .52, x1):
        right = left + .52
        face.box(mesh, left, right, 0, top - .70, 0, .07, STONE, MEASURED)
        sweep(mesh, [(left - .05, WALL_FRONT), (left - .05, WALL_FRONT + .06), (right + .05, WALL_FRONT + .06), (right + .05, WALL_FRONT)],
              [(0, top - .70), (.05, top - .67), (.05, top - .62), (0, top - .59)], CARVED, MEASURED, caps=False, close=True)
        u, v = np.linspace(left, right, n + 1), np.linspace(top - .60, top, m + 1)
        out = .10 + rough.uniform(-.022, .022, (m + 1, n + 1)) + .07 * (np.arange(m + 1)[:, None] / m) ** 2       # leans out towards the top
        out += .02 * np.sin(np.arange(n + 1) * 2.1) * (np.arange(m + 1)[:, None] % 4 > 1)                          # what is left of two rows of leaves
        dy, dx = np.gradient(out, v, u)
        points = [(x, y, WALL_FRONT + o) for y, row in zip(v, out) for x, o in zip(u, row)]
        faces = [t for j in range(m) for i in range(n) for k in [j * (n + 1) + i] for t in ((k, k + 1, k + n + 2), (k, k + n + 2, k + n + 1))]
        mesh.add(points, np.stack([-dx, -dy, np.ones_like(dx)], -1).reshape(-1, 3), faces, WORN, MEASURED)
        for j in range(m):
            face.quad(mesh, ((left, v[j], 0), (left, v[j], out[j, 0]), (left, v[j + 1], out[j + 1, 0]), (left, v[j + 1], 0)), WORN, MEASURED)
            face.quad(mesh, ((right, v[j], out[j, n]), (right, v[j], 0), (right, v[j + 1], 0), (right, v[j + 1], out[j + 1, n])), WORN, MEASURED)
    a, b = x0 - .52, x1 + .52
    sweep(mesh, [(a, WALL_FRONT), (a, WALL_FRONT + .14), (b, WALL_FRONT + .14), (b, WALL_FRONT)],
          [(0, top), (0, top + .20), (.03, top + .205), (.03, top + .43), (.05, top + .45), (.12, top + .60), (.15, top + .64), (.15, top + .78)],
          [CARVED, CARVED, CARVED, WORN, CARVED, CARVED, CARVED], MEASURED, caps=False, close=True)


def wall(mesh, lod):
    face, e = south(WALL_FRONT), HYPOTHETICAL
    c, (a, b, h) = CENTRE, SIDE
    doors = [hole(-c[0], c[0], 0, c[1], evidence=MEASURED)] + [hole(*sorted((s * a, s * b)), 0, h, evidence=MEASURED) for s in (1, -1)]
    small = [around(s * x, 1.0, 2.45, 4.8, rise=.5, evidence=MEASURED) for x in LOWER_NICHES for s in (1, -1)]
    solid(mesh, face, -HALF, HALF, 0, Y1, WALL_FRONT - WALL_BACK, STONE, doors + small, RUIN, INFERRED, lod=lod, inside=False)
    for s in (1, -1):
        for x in LOWER_NICHES:                      # round backs would not be seen; a flat one closes the niche
            face.quad(mesh, ((s * x - .5, 2.45, -.55), (s * x + .5, 2.45, -.55), (s * x + .5, 4.8, -.55), (s * x - .5, 4.8, -.55)), BACK, MEASURED)
            face.box(mesh, s * x - .32, s * x + .32, 2.45, 2.75, -.5, -.06, CARVED, HYPOTHETICAL)
    for d in doors:                                 # wooden leaves: the openings are real, the doors a guess
        face.quad(mesh, ((d['a'], -.03, 0), (d['b'], -.03, 0), (d['b'], .021, 0), (d['a'], .021, 0)), PAVING, INFERRED)      # edge of the sill
        m = (d['a'] + d['b']) / 2
        for u, v in ((d['a'] + .01, m - .008), (m + .008, d['b'] - .01)):
            planks(mesh, face, hole(u, v, 0, d['y1']), 1.2, DOOR, IRON, HYPOTHETICAL, lod)
        face.box(mesh, m - .05, m + .05, 0, d['y1'], -.62, -.57, DOOR, HYPOTHETICAL, True)
    for x0, x1, top in ((-c[0], c[0], c[1]), (a, b, h), (-b, -a, h)):      # door frames and lintels
        door_frame(mesh, face, x0, x1, top, lod)
    for color, rows in BLOCKS.items():
        for (y0, y1), stones in rows.items():
            for a, b in stones:
                a, b, low, high = a + .007, b - .007, y0 + .006, y1 - .006        # the wall shows between them as a joint
                face.quad(mesh, ((a, low, .006), (b, low, .006), (b, high, .006), (a, high, .006)), color, MEASURED)
    for base, order, sill, height, half in ((Y1, SECOND, 1.7, 2.5, .62), (Y2, THIRD, 1.05, 1.9, .5)):
        spots = [0.0, *(s * x for x in (*NICHES, 18.25) for s in (1, -1))]
        holes = []
        for x in spots:
            k = 1.35 if x == 0 else 1.0
            holes.append(hole(x - half * k, x + half * k, base + sill, base + sill + height * (1.12 if x == 0 else 1), evidence=e))
            aedicule(mesh, x, base + sill, half * k, base + sill + height * (1.12 if x == 0 else 1), abs(x) in (0, 11.35), lod, e)
        solid(mesh, face, -HALF, HALF, base, base + sum(order), WALL_FRONT - WALL_BACK, STONE, holes, None, e, lod=lod, inside=False)


def gate(mesh, face, spring, lod):
    """Round-headed frame of a side doorway: two pilasters with a moulded head and an arch of three steps."""
    c, w, _, wide = GATE
    count = (20, 8)[lod]
    turn = np.linspace(0, math.pi, count + 1)
    steps = ((0, wide, .12),) if lod else ((0, .16, .05), (.16, .33, .09), (.33, wide, .15))
    for i, (r0, r1, out) in enumerate(steps):
        at = lambda r, t, d: (c - (w + r) * math.cos(t), spring + (w + r) * math.sin(t), d)
        for t, u in zip(turn, turn[1:]):
            face.quad(mesh, (at(r0, t, out), at(r0, u, out), at(r1, u, out), at(r1, t, out)), FRAME, MEASURED)
            low = steps[i - 1][2] if i else 0
            face.quad(mesh, (at(r0, t, low), at(r0, u, low), at(r0, u, out), at(r0, t, out)), FRAME, MEASURED)
            if r1 == wide:
                face.quad(mesh, (at(r1, t, out), at(r1, u, out), at(r1, u, 0), at(r1, t, 0)), FRAME, MEASURED)
    for s in (1, -1):
        for a, b, y0, y1, out in ((w, w + .46, 0, spring - .22, .06), (w - .02, w + .5, spring - .22, spring - .1, .10), (w - .04, w + wide + .04, spring - .1, spring, .18)):
            u, v = sorted((c + s * a, c + s * b))
            face.box(mesh, u, v, y0, y1, 0, out, FRAME, MEASURED)


def sides(mesh, lod):
    """Side walls of the stage and the outer wall towards the square."""
    e, thick = HYPOTHETICAL, 1.5
    c, w, _, wide = GATE
    for s, face, spring in ((1, west(HALF), GATE[2]), (-1, east(-HALF), WEST_SPRING)):
        door = around(c, 2 * w, 0, spring + w, rise=w, evidence=MEASURED)
        part = Mesh()                               # the wall stands on both sides of the stage; how thick it is and what lies behind is not known
        solid(part, face, WALL_FRONT - .1, 4.95, 0, TOP, thick, FLANK, [door], SIDE_STANDS, e, ends=True, lod=lod)
        for v, k in zip(part.v, part.c):
            if (np.abs(v[:, 0]) > HALF + .02).all():
                k[k[:, 3] == MEASURED, 3] = INFERRED
        for v, n, k, t in zip(part.v, part.n, part.c, part.f):
            mesh.v.append(v), mesh.n.append(n), mesh.c.append(k), mesh.f.append(t + mesh.count)
        mesh.count += part.count
        solid(mesh, face, 4.95, STAGE_EDGE, 0, TOP, thick, FLANK, (), None, e, ends=True, lod=lod)      # hidden today behind the seats
        solid(mesh, face, WALL_FRONT - .1, STAGE_EDGE, ORCHESTRA - .05, 0, thick, FLANK, (), None, e, ends=True, lod=lod)
        gate(mesh, face, spring, lod)
        planks(mesh, face, door, thick, DOOR, IRON, e, lod)
        for y, h in ((Y1, FIRST[2]), (Y2, SECOND[2]), (TOP, THIRD[2])):      # the beams go on along the side walls
            face.box(mesh, RETURN[1] + .5, STAGE_EDGE, y - .4 * h, y, 0, .30, CARVED, e)
            face.box(mesh, RETURN[1] + .5, STAGE_EDGE, y - h, y - .4 * h, 0, .10, STONE, e)
        out = east(HALF + thick) if s > 0 else west(-HALF - thick)
        solid(mesh, out, OUTER_OUT + .05, WALL_FRONT + .05, ORCHESTRA - .05, TOP, .6, STONE, (), 5.0, e, lod=1, inside=False)
        x = s * (HALF + thick)
        box(mesh, s * HALF, x, TOP - .6, TOP - .02, OUTER_OUT, WALL_FRONT, STONE, e)
    c, (a, b, h) = CENTRE, SIDE
    back = north(OUTER_OUT)
    doors = [hole(-c[0], c[0], -.6, 4.4, evidence=MEASURED)] + [hole(*sorted((s * a, s * b)), -.6, 4.0, evidence=MEASURED) for s in (1, -1)]
    windows = [around(x, 1.4, y, y + 2.6, rise=.7, evidence=e) for y in (Y1 + 1.6, Y2 + 1.0) for x in np.arange(-19.6, 20, 4.9)]
    solid(mesh, back, -HALF - thick, HALF + thick, ORCHESTRA - .05, TOP, OUTER_IN - OUTER_OUT, STONE, doors + windows, 5.0, e, ends=True, lod=1, inside=False)
    for h in doors:
        m = (h['a'] + h['b']) / 2
        for u, v in ((h['a'] + .01, m - .008), (m + .008, h['b'] - .01)):
            planks(mesh, back, hole(u, v, -.6, h['y1']), 1.0, DOOR, IRON, e, 1)
        back.box(mesh, m - .05, m + .05, -.6, h['y1'], -.52, -.47, DOOR, e, True)
    for h in windows:
        back.quad(mesh, ((h['a'], h['y0'], -1.2), (h['b'], h['y0'], -1.2), (h['b'], h['y1'], -1.2), (h['a'], h['y1'], -1.2)), DARK, e)
    for x0, x1, top in ((-c[0], c[0], 4.4), (a, b, 4.0), (-b, -a, 4.0)):
        for u, v in ((x0 - .4, x0), (x1, x1 + .4)):
            back.box(mesh, u, v, -.6, top, 0, .3, CARVED, MEASURED)
        back.box(mesh, x0 - .45, x1 + .45, top, top + .6, 0, .34, CARVED, INFERRED)
    for y in (Y1, Y2, TOP):
        back.box(mesh, -HALF - thick, HALF + thick, y - .5, y, 0, .35, CARVED, e)
    n = 12
    for i in range(n):                              # flat closing of the rear passage; the real roof is unknown
        u, v = -HALF + 2 * HALF * i / n, -HALF + 2 * HALF * (i + 1) / n
        floor(mesh, u, v, OUTER_OUT, WALL_FRONT, TOP + .015, BACK, e)
        floor(mesh, u, v, OUTER_IN, WALL_FRONT, .02, PAVING, INFERRED)


def stage(mesh, lod):
    """Wooden floor and the low wall with niches that faces the orchestra."""
    boards = (96, 26)[lod]                          # boards about 48 cm wide; their width is a guess
    for i in range(boards):
        u, v = -HALF + 2 * HALF * i / boards, -HALF + 2 * HALF * (i + 1) / boards
        floor(mesh, u + .004, v - .004, WALL_FRONT, STAGE_EDGE - LIP, 0, PLANKS, INFERRED)
    n, back = 12, STAGE_EDGE - LIP
    for i in range(n):
        u, v = -HALF + 2 * HALF * i / n, -HALF + 2 * HALF * (i + 1) / n
        floor(mesh, u, v, WALL_FRONT, back, -.02, DARK, INFERRED)
    k = (16, 8)[lod]                                # an arc of 16 pieces is 4 mm from the round line
    def line(grow):
        """Front line of the wall; the coping lies `grow` further out and follows the niches."""
        z, posts = STAGE_EDGE + grow, [-x for x in POSTS[::-1]] + list(POSTS)
        path = [(-FRONT_END - grow, back), (-FRONT_END - grow, z)]
        for i, (a, b) in enumerate(zip(posts, posts[1:])):
            a, b = a + .13 + grow, b - .13 - grow
            c, w = (a + b) / 2, (b - a) / 2
            if i % 2:                               # seven round niches, with straight ones between
                path += [(c - w * math.cos(math.pi * j / k), z - NICHE_DEEP * math.sin(math.pi * j / k)) for j in range(k + 1)]
            else:
                path += [(a, z), (a, z - NICHE_DEEP), (b, z - NICHE_DEEP), (b, z)]
        return path + [(FRONT_END + grow, z), (FRONT_END + grow, back)]
    path, edge, low, high = line(0), line(.06), ORCHESTRA, -.17
    straight = {i for i in range(len(path) - 1) if abs(path[i][1] - path[i + 1][1]) < 1e-6 and path[i][1] < STAGE_EDGE - .5}
    for i, (p, q) in enumerate(zip(path, path[1:])):
        if i in straight:                           # back of a straight niche, with the small arched opening of the water pipe
            m = (p[0] + q[0]) / 2
            solid(mesh, south(p[1]), p[0], q[0], low, high, .3, SLABS, [around(m, .66, -.68, -.17 - .08, rise=.33, evidence=MEASURED)], high, lod=lod, inside=False, cap=False)
            south(p[1]).quad(mesh, ((m - .34, -.69, -.3), (m + .34, -.69, -.3), (m + .34, -.24, -.3), (m - .34, -.24, -.3)), DARK, MEASURED)
        else:
            skin(mesh, [p, q], [(low, high, SLABS, MEASURED)], smooth=False)
        skin(mesh, [edge[i], edge[i + 1]], [(high, .01, EDGE, MEASURED)], smooth=False)
        a, b = edge[i], edge[i + 1]
        mesh.quad((p[0], high, p[1]), (q[0], high, q[1]), (b[0], high, b[1]), (a[0], high, a[1]), CARVED, MEASURED)
        if b[0] - a[0] > 1e-6:
            mesh.quad((a[0], .01, a[1]), (b[0], .01, b[1]), (b[0], .01, back), (a[0], .01, back), COPING, MEASURED)
            if p[1] < STAGE_EDGE - 1e-6 or q[1] < STAGE_EDGE - 1e-6:              # floor of the niche, one low step above the orchestra
                y, z = low + .12, STAGE_EDGE - .02
                mesh.quad((p[0], y, z), (q[0], y, z), (q[0], y, q[1]), (p[0], y, p[1]), PAVING, MEASURED)
                skin(mesh, [(p[0], z), (q[0], z)], [(low, y, SLABS, MEASURED)], smooth=False)
    for x in [s * x for x in POSTS for s in (1, -1)]:                             # little columns between the niches
        slab(mesh, (x, STAGE_EDGE + .02), .13, .10, low, low + .16, 0, POST, MEASURED)
        mesh.lathe(x, STAGE_EDGE + .02, [(low + .16, .09), (high - .24, .08)], POST, MEASURED, (10, 5)[lod])
        mesh.lathe(x, STAGE_EDGE + .02, [(high - .24, .08), (high - .16, .10), (high, .14)], POST, MEASURED, (10, 5)[lod])
    for s in (1, -1):                               # stairs from the orchestra to the stage, between the low wall and the seats
        x0, x1 = sorted((s * FRONT_END, s * HALF))
        for i in range(STEPS):
            y, z = -(i + 1) * -ORCHESTRA / (STEPS + 1), back + i * TREAD
            skin(mesh, [(x0, z), (x1, z)], [(y, y - ORCHESTRA / (STEPS + 1), CARVED, INFERRED)], smooth=False)
            floor(mesh, x0, x1, z, z + TREAD, y, CARVED, INFERRED)
        skin(mesh, [(x0, back + STEPS * TREAD), (x1, back + STEPS * TREAD)], [(ORCHESTRA, y, CARVED, INFERRED)], smooth=False)


def build(lod):
    mesh = Mesh()
    platform(mesh, lod)
    wall(mesh, lod)
    columns(mesh, PODIUM, COLUMN, RADIUS, lod, first=True)
    entablature(mesh, PODIUM + COLUMN, Y1, RADIUS, lod, INFERRED)
    columns(mesh, Y1, SECOND[1], .285, 1, pedestal=SECOND[0], simple=lod)
    entablature(mesh, Y2 - SECOND[2], Y2, .285, lod, HYPOTHETICAL)
    columns(mesh, Y2, THIRD[1], .22, 1, pedestal=THIRD[0], simple=lod)
    entablature(mesh, TOP - THIRD[2], TOP, .22, 1, HYPOTHETICAL)
    sides(mesh, lod)
    stage(mesh, lod)
    portico(mesh, lod)
    ground(mesh, (-HALF, HALF, OUTER_OUT, STAGE_EDGE), (-57, 40, -26, 34), ORCHESTRA, PAVING)
    return finish(mesh, lod, ROUGHNESS, limit=(5, 9), light=130)


def check(v, n, c, f):
    real = v[c[:, 3] == MEASURED]
    for x in (2.7, 15.7):                           # the two complete columns
        near = real[(np.hypot(real[:, 0] - x, real[:, 2] - COLUMN_Z) < .85) & (real[:, 1] > PODIUM + .01)]
        assert abs((near[:, 0].max() + near[:, 0].min()) / 2 - x) < .01 and abs(near[:, 1].max() - PODIUM - COLUMN) < .02
    for x in (-1.475, 1.475, 16.8, 19.7):
        assert np.hypot(real[:, 0] - x, real[:, 2] - WALL_FRONT).min() < .02, x


if __name__ == '__main__':
    save(OUT, build, check, 'Stage building of the Roman theatre, Amman', Path(__file__).name)
