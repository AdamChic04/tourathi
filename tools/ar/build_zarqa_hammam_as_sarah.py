"""Build assets/ar/zarqa-hammam-as-sarah/model.glb: the Umayyad bath house near Qasr al-Hallabat with its lost hall.

Plan: I. Arce 2015, fig. 5. What stands: measured in six photographs of 2026. The lost hall: old photographs in Arce and Butler.
Numbers and sources: docs/ar/research/zarqa-hammam-as-sarah.md
Usage: python tools/ar/build_zarqa_hammam_as_sarah.py
"""
import math
from pathlib import Path

import numpy as np

from church import HYPOTHETICAL, INFERRED, JOINTS, MEASURED, Face, Mesh, around, box, east, finish, floor, grid, ground, hole, north, save, solid, south, west
from qaa import paving, stones

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'zarqa-hammam-as-sarah'

# 0 is the middle of the south door on the outside, at the level of the hall floor. +X east, +Z south, towards the visitor.
BASE = -.31
HALL = (-4.65, 4.67, -10.6, 0)                  # outer faces
INSIDE = (-3.87, 3.93, -9.87, -.74)
DOOR, DOOR_TOP = (-.88, 1.05), 2.9
THICK, STEP = .74, (.42, 2.985)                  # south wall; behind the old lintel lies a second, higher beam: where it begins, its underside
PIERS = ((-4.28, -3.72), (-7.68, -7.12))        # depth of the two arches that carried the vaults
SPAN, SPRING = (-3.07, 3.17), 1.06
BAYS = ((-3.72, -.74), (-7.12, -4.28), (-9.87, -7.68))
ALCOVE = (-7.1, -4.28)
FRONT = ((-4.65, .38), (-3.07, .38), (-3.05, .73), (-2.99, .73), (-2.98, 1.32), (-2.74, 1.32), (-2.73, 2.22), (-2.59, 2.22), (-2.58, 2.55), (-2.4, 2.55), (-2.38, 2.9), (-1.78, 2.9), (-1.77, 3.33),
         (1.87, 3.33), (1.88, 2.9), (2.61, 2.9), (2.62, 2.55), (2.82, 2.55), (2.83, 2.22), (2.95, 2.22), (2.96, 1.9), (3.03, 1.9), (3.04, 1.03), (3.24, 1.03), (3.25, .74), (3.9, .74), (3.92, .41), (10.25, .41))
BATH, RAISED = 3.05, 4.37
DOME = (.77, 4.59, -16.94, 1.81)
SLOT = (-.95, 2.70, -14.65, -14.20)             # narrow chamber between the warm and the hot room, open to the sky
WARM = (-.67, 2.47, -13.97, -10.70)             # the heated rooms inside: x, x, z, z, all read off the plan
CHANGE = (-3.85, -1.45, -14.0, -10.60)
HOT = (.80, -16.88, 1.49, 1.39)                 # middle, half width east and half width north of the square under the dome
ARMS = (-.98, 2.58, -18.60, -14.96)             # ends of the four shallow arms of the hot room
SHOULDER = 2.45                                 # where arches and vaults begin (stated)
# --- Read off old photographs ---
WALL, SILL, PEAK, SIDE, THRONE = 5.3, 3.5, 4.5, 3.75, 5.0
# --- Guesses ---
ARCH, IMPOST, CROWN, SHELL = 4.25, 4.5, 5.75, .2

STONE, LIGHT, PLASTER, MARBLE, PINK, DARK = (214, 186, 140), (224, 200, 158), (229, 208, 180), (232, 228, 218), (206, 168, 150), (58, 48, 38)
JOINTS.update({STONE: (168, 140, 98), LIGHT: (178, 150, 108), PLASTER: (212, 190, 160), MARBLE: (196, 190, 178), PINK: (180, 140, 122), DARK: (50, 40, 32)})
EARTH = (206, 184, 142)
CORE = (188, 160, 118)                          # rough stones and lime inside the walls
CAP, WEDGE = (184, 154, 112), (220, 194, 150)   # weathered tops of the low walls; wedge stones of the arches, which have no level rows
JOINTS[WEDGE] = (172, 144, 102)
ROOF = (203, 174, 133)                          # waterproof mortar on vaults and dome, as it looks today
BUFF, CREAM = (196, 172, 138), (222, 212, 190)  # floor mosaic of the rest rooms: the pattern is recorded, its colours are not
ROUGHNESS = {CORE: .95, CAP: .96, WEDGE: .86, JOINTS[WEDGE]: .92, ROOF: .9, BUFF: .6, CREAM: .6, EARTH: .97, STONE: .88, LIGHT: .86, PLASTER: .84, MARBLE: .45, PINK: .5, DARK: .95, **{JOINTS[c]: .92 for c in (STONE, LIGHT, PLASTER, MARBLE, PINK, DARK)}}


def arch(c, half, foot, crown):
    """Height of a round vault above one point."""
    return lambda u: foot + (crown - foot) * math.sqrt(max(0.0, 1 - min(1.0, abs(u - c) / half) ** 2))


def barrel(mesh, along, c, half, foot, crown, a, b, lod, color, evidence, inside=False):
    """Curved surface of a barrel vault. along: 'x' or 'z'; c: middle line."""
    t = np.linspace(0, math.pi, (21, 11)[lod])
    s = np.linspace(a, b, max(2, round((b - a) / (.8, 2.5)[lod]) + 1))
    put = (lambda p, u, y: (p, y, u)) if along == 'x' else (lambda p, u, y: (u, y, p))
    rise, k = crown - foot, -1 if inside else 1
    n = [np.array([math.cos(q) / half, math.sin(q) / rise]) for q in t]
    n = [k * v / np.linalg.norm(v) for v in n]
    grid(mesh, [[put(p, c + half * math.cos(q), foot + rise * math.sin(q)) for q in t] for p in s], [[put(0, *v) for v in n] for _ in s], color, evidence)


def lunette(mesh, face, c, half, foot, crown, lod, color, evidence, d=0.0):
    """Flat end under a vault."""
    top, us = arch(c, half, foot, crown), c - half * np.cos(np.linspace(0, math.pi, (17, 9)[lod]))
    for a, b in zip(us, us[1:]):
        lo, hi = top(a), top(b)
        q = [(a, foot - .01, d), (b, foot - .01, d), (b, hi, d), (a, lo, d)]
        face.quad(mesh, q if hi > lo else q[1:] + q[:1], color, evidence)


def ball(mesh, x, y, z, r, a0, a1, foot, lod, color, evidence):
    """Dome or half dome above the height foot. a0, a1: compass range in degrees, 0 = east, 90 = south."""
    n, m = (36, 18)[lod], (10, 6)[lod]
    n = max(4, round(n * (a1 - a0) / 360))
    low = math.asin((foot - y) / r)
    points, normals = [], []
    for a in np.radians(np.linspace(a0, a1, n + 1)):
        dirs = [np.array([math.cos(t) * math.cos(a), math.sin(t), math.cos(t) * math.sin(a)]) for t in np.linspace(low, math.pi / 2, m + 1)[:-1]]
        points.append([np.array([x, y, z]) + r * d for d in dirs])
        normals.append(dirs)
    grid(mesh, points, normals, color, evidence)
    rim, up = [p[-1] for p in points], [k[-1] for k in normals]
    mesh.add([*rim, (x, y + r, z)], [*up, (0, 1, 0)], [(i + 1, i, n + 1) for i in range(n)], color, evidence)


def pierced(mesh, dome, foot, split, top, sectors, window, n, lod, color, evidence, inside=False):
    """Dome with round windows. dome(angle, y): distance from the middle line; window: (height, radius) or None. Returns the edges of the windows."""
    cx, cz = HOT[0] if inside else DOME[0], HOT[1] if inside else DOME[2]
    put = lambda a, y: np.array([cx + dome(a, y) * math.cos(a), y, cz + dome(a, y) * math.sin(a)])

    def normal(a, y):
        e = .004
        k = np.cross(put(a, min(y + e, top - 1e-4)) - put(a, y - e), put(a + e, y) - put(a - e, y))
        k /= np.linalg.norm(k)
        out = np.array([math.cos(a), .2, math.sin(a)])
        return k * (1 if (k @ out > 0) != inside else -1)

    step, rims = 2 * math.pi / sectors, []
    if window:
        yc, rad = window
        for i in range(sectors):
            c, half = i * step + math.pi / 20, step / 2
            edge = [(c - half + step * j / n, foot) for j in range(n)] + [(c + half, foot + (split - foot) * j / 4) for j in range(4)]
            edge += [(c + half - step * j / n, split) for j in range(n)] + [(c - half, split - (split - foot) * j / 4) for j in range(4)]
            rows = [[], [], []]
            for a, y in edge:
                w = math.atan2(y - yc, (a - c) * dome(c, yc))
                q = (c + rad * math.cos(w) / dome(c, yc), yc + rad * math.sin(w))
                for row, t in zip(rows, (0, .45, 1)):
                    row.append((a + (q[0] - a) * t, y + (q[1] - y) * t))
            points = [[put(*k) for k in (*row, row[0])] for row in rows]
            mesh_normals = [[normal(*k) for k in (*row, row[0])] for row in rows]
            grid(mesh, points, mesh_normals, color, evidence)
            rims.append(points[2])
    count, low = sectors * n, split if window else foot
    levels = [low + (top - low) * math.sin(t) for t in np.linspace(0, math.pi / 2, (7, 4)[lod])][:-1]
    angles = [math.pi / 20 - step / 2 + 2 * math.pi * j / count for j in range(count + 1)]
    points, normals = [[put(a, y) for y in levels] for a in angles], [[normal(a, y) for y in levels] for a in angles]
    grid(mesh, points, normals, color, evidence)
    turn = [(i + 1, i, count + 1) if not inside else (i, i + 1, count + 1) for i in range(count)]
    mesh.add([*[k[-1] for k in points], (cx, top, cz)], [*[k[-1] for k in normals], (0, -1 if inside else 1, 0)], turn, color, evidence)
    return rims


def slanted(p, q, out):
    """Wall face from ground point p to q that is not quite square to the hall."""
    p, q = np.array([p[0], 0, p[1]], float), np.array([q[0], 0, q[1]], float)
    long = np.linalg.norm(q - p)
    a = (q - p) / long
    n = np.array([-a[2], 0, a[0]])
    return Face(p, a, n if n @ np.array(out, float) > 0 else -n), long


def recess(mesh, face, h, deep, color=DARK, evidence=INFERRED):
    """Dark closing sheet at the back of an opening in a block that is not modelled inside."""
    face.quad(mesh, ((h['a'], h['y0'], -deep), (h['b'], h['y0'], -deep), (h['b'], h['y1'], -deep), (h['a'], h['y1'], -deep)), color, evidence)


def sheet(mesh, face, a, b, y0, top, holes, lod, evidence, thick=.02, stands=SHOULDER):
    """One side of a wall inside the heated rooms. Below the start of the vaults it is old, above it was built again."""
    solid(mesh, face, a, b, y0, top, thick, STONE, holes, stands if evidence == MEASURED else None, INFERRED, lod=lod, inside=False, cap=False)


def heated(mesh, lod):
    """Inside of the changing room, the warm room and the hot room."""
    n = (16, 8)[lod]
    # Changing room: barrel vault, bench on the north wall.
    x0, x1, z0, z1 = CHANGE
    c, half = (x0 + x1) / 2, (x1 - x0) / 2
    up = arch(c, half, 2.8, 4.0)
    way, side = around(-2.65, .88, 0, 1.67, evidence=MEASURED), hole(-12.78, -11.89, 0, 1.66, evidence=MEASURED)
    cuts = tuple(c - half * np.cos(np.linspace(0, math.pi, n + 1)))
    for face, ways in ((south(z0), ()), (north(z1), (way,))):
        solid(mesh, face, x0, x1, 0, up, .02, STONE, ways, SHOULDER, INFERRED, cuts, lod=lod, inside=False, cap=False)
    sheet(mesh, east(x0), z0, z1, 0, 2.8, (), lod, MEASURED)
    sheet(mesh, west(x1), z0, z1, 0, 2.8, (side,), lod, MEASURED, WARM[0] - x1)
    barrel(mesh, 'z', c, half, 2.8, 4.0, z0, z1, lod, PLASTER, INFERRED, inside=True)
    floor(mesh, x0, x1, z0, z1, 0, STONE, INFERRED)
    south(z0).box(mesh, x0, x1, 0, .4, 0, .5, STONE, MEASURED)
    # Warm room: cross vault, recess for a bath on the east side.
    x0, x1, z0, z1 = WARM
    cx, cz, hx, hz, crown = (x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0) / 2, (z1 - z0) / 2, 4.1
    ux, uz = arch(cx, hx, SHOULDER, crown), arch(cz, hz, SHOULDER, crown)
    door, bay = hole(.41, 1.21, 0, 1.66, evidence=MEASURED), hole(-13.07, -11.60, 0, 3.45, rise=.735, evidence=MEASURED)
    s = -np.cos(np.linspace(0, math.pi, n + 1))
    for face, up, mid, h, ways, thick in ((south(z0), ux, cx, hx, (door,), z0 - ARMS[3]), (north(z1), ux, cx, hx, (), .02), (east(x0), uz, cz, hz, (side,), .02), (west(x1), uz, cz, hz, (bay,), .02)):
        solid(mesh, face, mid - h, mid + h, 0, up, thick, STONE, ways, SHOULDER, INFERRED, tuple(mid + h * s), lod=lod, inside=False, cap=False)
    for along in 'xz':
        h, w, mid, far = (hx, hz, cx, cz) if along == 'x' else (hz, hx, cz, cx)
        for k in (-1, 1):
            rows, norms = [], []
            for t in s:
                y = SHOULDER + (crown - SHOULDER) * math.sqrt(max(0, 1 - t * t))
                m = np.array([-t / h, -math.sqrt(max(0, 1 - t * t)) / (crown - SHOULDER)])
                m /= np.linalg.norm(m)
                at = lambda q: (mid + h * t, y, far + k * w * q) if along == 'x' else (far + k * w * q, y, mid + h * t)
                rows.append([at(abs(t)), at((abs(t) + 1) / 2), at(1)])
                norms.append([(m[0], m[1], 0) if along == 'x' else (0, m[1], m[0])] * 3)
            grid(mesh, rows, norms, PLASTER, INFERRED)
    floor(mesh, x0, x1, z0, z1, 0, MARBLE, INFERRED), floor(mesh, door['a'], door['b'], ARMS[3], z0, 0, STONE, INFERRED), floor(mesh, CHANGE[1], x0, side['a'], side['b'], 0, STONE, INFERRED)
    deep, c, h = 3.95, (bay['a'] + bay['b']) / 2, (bay['b'] - bay['a']) / 2
    sheet(mesh, south(bay['a']), x1, deep, 0, 2.715, (), lod, MEASURED), sheet(mesh, north(bay['b']), x1, deep, 0, 2.715, (), lod, MEASURED)
    solid(mesh, west(deep), bay['a'], bay['b'], 0, arch(c, h, 2.715, 3.45), .02, STONE, (), SHOULDER, INFERRED, tuple(c + h * s), lod=lod, inside=False, cap=False)
    barrel(mesh, 'x', c, h + .015, 2.715, 3.465, x1 + .01, deep, lod, PLASTER, INFERRED, inside=True)
    floor(mesh, x1, deep, bay['a'], bay['b'], 0, MARBLE, INFERRED)
    # Chamber open to the sky, above the door between the two rooms.
    a, b, p, q = SLOT
    for face, u, v in ((south(p), a, b), (north(q), a, b), (east(a), p, q), (west(b), p, q)):
        solid(mesh, face, u, v, 2.0, RAISED, .02, STONE, (), None, INFERRED, lod=lod, inside=False, cap=False)
    floor(mesh, a, b, p, q, 2.0, STONE, INFERRED)
    # Hot room: a square with four shallow arms under arches, two half-round niches with windows, and the dome.
    cx, cz, hx, hz = HOT
    w, e, back, front = ARMS
    crown, r = 3.95, 1.175
    ux, uz = arch(cx, hx, SHOULDER, crown), arch(cz, hz, SHOULDER, crown)
    pane = (.375, 1.12, 2.38, .42)
    for face, up, mid, h, ways, level in ((south(back), ux, cx, hx, (), INFERRED), (north(front), ux, cx, hx, (door,), MEASURED), (east(w), uz, cz, hz, (hole(cz - r, cz + r, 0, SHOULDER + r, rise=r, evidence=MEASURED),), MEASURED),
                                          (west(e), uz, cz, hz, (hole(cz - r, cz + r, 0, SHOULDER + r, rise=r, evidence=MEASURED),), MEASURED)):
        solid(mesh, face, mid - h, mid + h, 0, up, .02, STONE, ways, SHOULDER if level == MEASURED else None, INFERRED, tuple(mid + h * s), lod=lod, inside=False, cap=False)
    for x, z, dx, dz in ((w, 0, cx - hx - w, 0), (e, 0, cx + hx - e, 0), (0, back, 0, cz - hz - back), (0, front, 0, cz + hz - front)):      # sides and arches of the arms
        if dx:
            for face in (south(cz - hz), north(cz + hz)):
                sheet(mesh, face, min(x, x + dx), max(x, x + dx), 0, SHOULDER, (), lod, MEASURED)
            barrel(mesh, 'x', cz, hz, SHOULDER, crown, min(x, x + dx), max(x, x + dx), lod, STONE, MEASURED, inside=True)
        else:
            for face in (east(cx - hx), west(cx + hx)):
                sheet(mesh, face, min(z, z + dz), max(z, z + dz), 0, SHOULDER, (), lod, MEASURED)
            barrel(mesh, 'z', cx, hx, SHOULDER, crown, min(z, z + dz), max(z, z + dz), lod, STONE, MEASURED, inside=True)
    floor(mesh, w, e, cz - hz, cz + hz, 0, MARBLE, INFERRED), floor(mesh, cx - hx, cx + hx, back, cz - hz, 0, MARBLE, INFERRED), floor(mesh, cx - hx, cx + hx, cz + hz, front, 0, MARBLE, INFERRED)
    edge = math.asin(pane[0] / r)
    angles = sorted({*np.linspace(-math.pi / 2, -edge, (8, 4)[lod]), *np.linspace(-edge, edge, (7, 5)[lod]), *np.linspace(edge, math.pi / 2, (8, 4)[lod])})
    top_of = lambda u: pane[2] - pane[3] + pane[3] * math.sqrt(max(0, 1 - (u / pane[0]) ** 2))
    for x, k in ((w, -1), (e, 1)):
        at = lambda a, y, q=1.0: np.array([x + k * r * q * math.cos(a), y, cz + r * q * math.sin(a)])
        inward = lambda a: np.array([-k * math.cos(a), 0, -math.sin(a)])
        for a, b in zip(angles, angles[1:]):
            gap = abs(a + b) / 2 < edge
            for (lo0, lo1), (up0, up1) in ((((0, 0), (pane[1],) * 2), ((top_of(r * math.sin(a)), top_of(r * math.sin(b))), (SHOULDER,) * 2)) if gap else (((0, 0), (SHOULDER,) * 2),)) if gap else (((0, 0), (SHOULDER, SHOULDER)),):
                grid(mesh, [[at(a, lo0), at(a, up0)], [at(b, lo1), at(b, up1)]], [[inward(a)] * 2, [inward(b)] * 2], STONE, MEASURED)
            mesh.quad(*[(at(a, 0) if i == 0 else at(b, 0) if i == 1 else np.array([x, 0, cz])) for i in ((0, 1, 2, 2) if k < 0 else (1, 0, 2, 2))], MARBLE, INFERRED)
        rise = np.linspace(0, math.pi / 2, (8, 5)[lod])
        cap = [[at(a, SHOULDER + r * math.sin(t), math.cos(t)) for t in rise[:-1]] for a in angles]
        norm = [[inward(a) * math.cos(t) - np.array([0, math.sin(t), 0]) for t in rise[:-1]] for a in angles]
        grid(mesh, cap, norm, STONE, MEASURED)
        m = len(angles)
        tri = [(i, i + 1, m) if k < 0 else (i + 1, i, m) for i in range(m - 1)]
        pts = [*[row[-1] for row in cap], (x, SHOULDER + r, cz)]
        flat = np.cross(np.subtract(pts[1], pts[0]), np.subtract(pts[m], pts[0]))
        mesh.add(pts, [*[row[-1] for row in norm], (0, -1, 0)], tri if (flat[1] < 0) == (tri[0] == (0, 1, m)) else [t[::-1] for t in tri], STONE, MEASURED)
    # Pendentives and umbrella dome: 20 webs between ribs that stand out; five round windows at its foot, their number is a guess.
    foot, peak = 4.28, 6.15
    lobes = lambda a, y: 1 + .085 * abs(math.sin(10 * (a))) * max(0.0, 1 - ((y - foot) / (peak - foot)) ** 2)
    dome = lambda a, y: 1.36 * math.sqrt(max(1e-6, 1 - ((y - foot) / (peak - foot)) ** 2)) * lobes(a, y)
    count = (120, 40)[lod]
    rows, norms = [], []
    corner = math.atan2(hz, hx)
    turn = sorted({round(t, 6) for t in [*np.linspace(-math.pi, math.pi, count + 1), corner, -corner, math.pi - corner, corner - math.pi]})
    for a in turn:
        ca, sa = math.cos(a), math.sin(a)
        reach = min(hx / max(abs(ca), 1e-9), hz / max(abs(sa), 1e-9))
        px, pz = ca * reach, sa * reach
        y = ux(cx + px) if abs(abs(pz) - hz) < 1e-6 else uz(cz + pz)
        end = dome(a, foot + 1e-6)
        line = [np.array([cx + ca * (reach + (end - reach) * t), y + (foot - y) * math.sin(t * math.pi / 2) ** .8, cz + sa * (reach + (end - reach) * t)]) for t in (0, .33, .66, 1)]
        d = line[3] - line[0]
        m = np.array([-ca, 0, -sa]) * max(.2, d[1]) + np.array([0, -1, 0]) * max(.05, reach - end)
        rows.append(line), norms.append([m / np.linalg.norm(m)] * 4)
    grid(mesh, rows, norms, STONE, MEASURED)
    window = None if lod else (4.95, .16)
    inner = pierced(mesh, dome, foot, 5.35, peak, 5, window, (24, 8)[lod], lod, PLASTER, INFERRED, inside=True)
    x, y, z, r = DOME
    outer = pierced(mesh, lambda a, t: math.sqrt(max(1e-6, r * r - (t - y) ** 2)), RAISED - .02, 5.35, y + r, 5, window, (24, 5)[lod], lod, ROOF, MEASURED)
    for one, two in zip(outer, inner):
        c = (np.mean(one[:-1], 0) + np.mean(two[:-1], 0)) / 2
        axis = np.mean(two[:-1], 0) - np.mean(one[:-1], 0)
        axis /= np.linalg.norm(axis)
        side = lambda q: (c - q) - axis * ((c - q) @ axis)
        grid(mesh, [one, two], [[side(np.array(q)) / np.linalg.norm(side(np.array(q))) for q in row] for row in (one, two)], PLASTER, HYPOTHETICAL)


def bath(mesh, lod):
    """The heated rooms from outside: complete and restored."""
    wall = lambda face, a, b, holes=(), top=BATH: solid(mesh, face, a, b, BASE, top, .74, STONE, holes, top, MEASURED, lod=lod, inside=False, cap=False)
    wall(west(-4.65), -14.95, -10.6)
    wall(north(-14.95), -4.65, -2.87)
    f, long = slanted((-2.87, -14.95), (-3.05, -21.85), (-1, 0, 0))
    pane = around(2.0, .75, 1.12, 2.38, rise=.42, evidence=MEASURED)
    wall(f, 0, long, [pane])
    f, long = slanted((4.67, -10.6), (4.3, -21.85), (1, 0, 0))
    pane = around(6.35, .75, 1.12, 2.38, rise=.42, evidence=MEASURED)
    wall(f, 0, long, [pane])
    fire = around(.77, 2.4, BASE, 2.98, rise=1.3, evidence=MEASURED)
    wall(north(-21.85), -3.05, 4.3, [fire])
    stones(mesh, north(-21.85), fire, .32, 13, WEDGE, MEASURED)
    barrel(mesh, 'z', .77, 1.2, 1.68, 2.98, -21.85, -18.62, lod, STONE, MEASURED, inside=True)
    for x, side in ((-.43, east(-.43)), (1.97, west(1.97))):
        side.quad(mesh, ((-21.85, BASE, 0), (-18.62, BASE, 0), (-18.62, 1.68, 0), (-21.85, 1.68, 0)), STONE, MEASURED)
    solid(mesh, north(-18.62), -.43, 1.97, BASE, arch(.77, 1.2, 1.68, 2.98), .02, STONE, (), None, INFERRED, tuple(.77 - 1.2 * np.cos(np.linspace(0, math.pi, 9))), lod=lod, inside=False, cap=False)   # wall towards the hot room, gone today
    floor(mesh, -.43, 1.97, -21.85, -18.62, BASE + .01, EARTH, INFERRED)
    for strip in ((-4.65, -4.08, -14.95, -10.6), (-4.08, -1.73, -14.95, -14.6), (2.75, 4.67, -14.95, -14.6), (3.2, 4.67, -14.6, -13.6), (3.2, 4.67, -11.6, -10.6), (4.3, 4.67, -13.6, -11.6),
                  (-2.96, -1.73, -15.65, -14.95), (-2.96, -1.73, -18.6, -18.35), (2.75, 4.55, -15.65, -14.95), (2.75, 4.47, -18.6, -18.35), (4.0, 4.51, -18.35, -15.65),
                  (-3.02, -.82, -21.85, -18.6), (2.36, 4.37, -21.85, -18.6)):                # the flat roof lies only where there is masonry under it
        floor(mesh, *strip, BATH - .01, ROOF, MEASURED)
    for x, k in ((-1.73, -1), (2.75, 1)):
        for a, b in zip(np.linspace(-90, 90, 13), np.linspace(-90, 90, 13)[1:]):
            q = [(x + k * 1.3 * math.cos(t), BATH - .01, -17 + 1.3 * math.sin(t)) for t in np.radians((a, b))]
            q += [(x + k * 1.3, BATH - .01, -17 + 1.35 * (b / 90)), (x + k * 1.3, BATH - .01, -17 + 1.35 * (a / 90))]
            mesh.quad(*(q if np.cross(np.subtract(q[2], q[0]), np.subtract(q[3], q[1]))[1] > 0 else q[::-1]), ROOF, MEASURED)
    for (x0, x1, z0, z1) in ((-1.45, 3.2, -14.6, -10.6), (-1.73, 2.75, -18.6, -14.6)):
        hot = z1 < -14
        for g, a, b in ((south(z1), x0, -1.45 if hot else x1), (north(z0), x0 if hot else 2.75, x1), (east(x1), z0, z1), (west(x0), z0, z1)):
            solid(mesh, g, a, b, BATH - .02, RAISED, .4, STONE, (), RAISED, MEASURED, lod=lod, inside=False, cap=False)
        if z1 == -10.6:                         # the roof of the warm room, cut by the open chamber
            a, b, p, q = SLOT
            floor(mesh, x0, x1, q, z1, RAISED, ROOF, MEASURED), floor(mesh, x0, a, z0, q, RAISED, ROOF, MEASURED), floor(mesh, b, x1, z0, q, RAISED, ROOF, MEASURED)
        else:
            cx, _, cz, _ = DOME                 # the roof round the dome
            turn = sorted({*np.linspace(-math.pi, math.pi, (49, 25)[lod]), *[math.atan2(z - cz, x - cx) for x in (x0, x1) for z in (z0, SLOT[2])]})
            for a, b in zip(turn, turn[1:]):
                far = [max(1.79, min(((x1 if math.cos(t) > 0 else x0) - cx) / math.cos(t), ((SLOT[2] if math.sin(t) > 0 else z0) - cz) / (math.sin(t) or 1e-9))) for t in (a, b)]
                q = [(cx + k * math.cos(t), RAISED, cz + k * math.sin(t)) for t, k in ((b, 1.79), (b, far[1]), (a, far[0]), (a, 1.79))]
                if max(far) > 1.795:
                    mesh.quad(*(q if far[1] > 1.795 else q[2:] + q[:2]), ROOF, MEASURED)
            for a, b in ((x0, SLOT[0]), (SLOT[1], x1)):
                floor(mesh, a, b, SLOT[2], z1, RAISED, ROOF, MEASURED)
    if not lod:                                                                                 # above the lost hall the dressed face of the warm room is gone
        side = south(-10.6)
        side.quad(mesh, ((-1.07, 3.1, .006), (2.2, 3.1, .006), (2.2, 4.3, .006), (-1.07, 4.3, .006)), CORE, MEASURED)
        lumps(mesh, side, -1.07, 2.2, 3.1, 4.3, .006, .21, .10, 5)
    heated(mesh, lod)
    for x, a in ((2.75, -90), (-1.73, 90)):                                                    # half domes over the two warm niches
        ball(mesh, x, 2.45, -17, 1.45, a, a + 180, BATH - .02, lod, ROOF, MEASURED)
    barrel(mesh, 'z', -2.7, 1.42, BATH - .02, 4.2, -14.6, -10.6, lod, ROOF, MEASURED)      # changing room
    lunette(mesh, north(-14.6), -2.7, 1.42, BATH - .02, 4.2, lod, STONE, MEASURED)
    barrel(mesh, 'x', -12.6, 1.05, BATH - .02, 3.66, 3.2, 4.32, lod, ROOF, MEASURED)        # recess of the warm room
    lunette(mesh, east(4.32), -12.6, 1.05, BATH - .02, 3.66, lod, STONE, MEASURED)
    barrel(mesh, 'z', .77, 1.62, BATH - .02, 4.2, -21.85, -18.6, lod, ROOF, MEASURED)      # furnace
    lunette(mesh, north(-21.85), .77, 1.62, BATH - .02, 4.2, lod, STONE, MEASURED)
    # Service yard behind the furnace: only its lowest stones remain.
    for g, a, b in ((north(-26.3), -3.25, 4.3), (west(-3.25), -26.3, -21.85), (east(4.3), -26.3, -21.85)):
        way = [around(-24.4, 1.15, BASE, 1.8)] if a == -26.3 and g.n[0] > 0 else []
        solid(mesh, g, a, b, BASE, 2.5, .7, STONE, way, .3, INFERRED, lod=lod)


def cord(mesh, face, line, width, d, high, lod, color, evidence):
    """Half round rod carved on a wall. line: its middle as (u, y); width(t): half its breadth; d: ground of the carving; high: how far it stands out."""
    line = np.asarray(line, float)
    way = np.gradient(line, axis=0) if len(line) > 2 and np.linalg.norm(line[0] - line[-1]) > .2 or len(line) == 2 else np.gradient(np.vstack([line[-2], line, line[1]]), axis=0)[1:-1]
    way /= np.linalg.norm(way, axis=1)[:, None] + 1e-9
    side = np.stack([-way[:, 1], way[:, 0]], 1)
    points, normals = [], []
    for i, (q, k) in enumerate(zip(line, side)):
        w = width(i / (len(line) - 1))
        row, norm = [], []
        for a in np.linspace(0, math.pi, (5, 3)[lod]):
            c = q + k * w * math.cos(a)
            row.append(face.o + face.a * c[0] + np.array([0, c[1], 0]) + face.n * (d + high * math.sin(a)))
            m = k * math.cos(a) / w
            v = face.a * m[0] + np.array([0, m[1], 0]) + face.n * (math.sin(a) / high)
            norm.append(v / np.linalg.norm(v))
        points.append(row), normals.append(norm)
    grid(mesh, points, normals, color, evidence)


def broken(mesh, face, u0, u1, y0, y1, lod, seed):
    """Broken end of a wall: squared stones on both sides, rough stones and lime between them. The single stones are not surveyed."""
    a, b, deep = u0 + .16, u1 - .15, .13
    for p, q in ((u0, a), (b, u1)):
        face.quad(mesh, ((p, y0, 0), (q, y0, 0), (q, y1, 0), (p, y1, 0)), STONE, MEASURED)
    face.quad(mesh, ((a, y0, -deep), (b, y0, -deep), (b, y1, -deep), (a, y1, -deep)), CORE, MEASURED)
    for u, way in ((a, 1), (b, -1)):
        q = ((u, y0, 0), (u, y0, -deep), (u, y1, -deep), (u, y1, 0))
        face.quad(mesh, q if way > 0 else q[::-1], STONE, MEASURED)
    if lod:
        return
    lumps(mesh, face, a, b, y0, y1, -deep, .19, .13, seed)


def lumps(mesh, face, u0, u1, y0, y1, d, size, out, seed):
    """Rough stones with flat broken sides, set in lime. Drawn by chance: the single stones are not surveyed."""
    chance = np.random.default_rng(seed)
    put = lambda q: face.o + face.a * q[0] + np.array([0, q[1], 0]) + face.n * q[2]
    right = np.cross(face.a, (0, 1, 0)) @ face.n > 0
    m = max(1, round((y1 - y0) / size / .75))
    h, wide = (y1 - y0) / m, u1 - u0 > 1
    for j in range(m):
        n = max(1, round((u1 - u0) / size * (chance.uniform(.7, 1.15) if wide else 1)))
        ends = np.linspace(u0, u1, n + 1) + np.r_[0, chance.uniform(-.3, .3, n - 1) * (u1 - u0) / n, 0] * wide
        for i in range(n):
            w = ends[i + 1] - ends[i]
            c = np.array([(ends[i] + ends[i + 1]) / 2 + w * chance.uniform(-.1, .1), y0 + h * (j + .5 + chance.uniform(-.1, .1) * (2.6 if wide else 1))])
            k = int(chance.integers(5, 7))
            turn = (np.arange(k) + chance.uniform(-.25, .25, k) + chance.uniform()) * 2 * math.pi / k
            r = chance.uniform(.85, 1.2, k)[:, None] * np.stack([np.cos(turn) * w * .55, np.sin(turn) * h * .58], 1)
            r = np.clip(c + r, (u0, y0), (u1, y1)) - c
            low = [np.array([*(c + v), d]) for v in r]
            tilt, high = chance.uniform(-.25, .25, 2), out * chance.uniform(.55, 1)
            top = [np.array([*(c + v * chance.uniform(.55, .8)), d + high * (1 + tilt @ (v / size))]) for v in r]
            color = (STONE, CORE)[int(chance.integers(2))]
            for p, q, e, g in zip(low, low[1:] + low[:1], top[1:] + top[:1], top):
                if np.hypot(*(q - p)[:2]) > .015:
                    mesh.quad(*[put(t) for t in ((p, q, e, g) if right else (q, p, g, e))], color, MEASURED)
            flat = np.cross(top[2] - top[0], top[1] - top[0])
            flat = -flat if flat[2] < 0 else flat
            mesh.add([put(t) for t in top], np.tile(put(flat / np.linalg.norm(flat)) - face.o, (k, 1)), [(0, i, i + 1) if right else (0, i + 1, i) for i in range(1, k - 1)], color, MEASURED)


def rough(mesh, x0, x1, z0, z1, y, lod, seed):
    """Top of a wall as it is today: a level edge of squared stones, rough stones and lime between."""
    rim = .16
    for q in ((x0, x1, z1 - rim, z1), (x0, x1, z0, z0 + rim), (x0, x0 + rim, z0 + rim, z1 - rim), (x1 - rim, x1, z0 + rim, z1 - rim)):
        floor(mesh, *q, y, STONE, MEASURED)
    a, b, c, d = x0 + rim, x1 - rim, z0 + rim, z1 - rim
    side = (.17, .6)[lod]
    xs, zs = np.linspace(a, b, max(2, round((b - a) / side)) + 1), np.linspace(c, d, max(2, round((d - c) / side)) + 1)
    up = np.random.default_rng(seed).uniform(-.03, .03, (len(xs), len(zs)))
    up[0], up[-1], up[:, 0], up[:, -1] = 0, 0, 0, 0
    p = np.array([[(x, y + up[i, j], z) for j, z in enumerate(zs)] for i, x in enumerate(xs)])
    dx, dz = np.gradient(p, axis=0), np.gradient(p, axis=1)
    n = np.cross(dz, dx)
    grid(mesh, p, n / np.linalg.norm(n, axis=2, keepdims=True), CAP, MEASURED)


def wreath(mesh, face, x, y, r, d, lod):
    """Wreath bound with a ribbon: overlapping leaves run up both sides from the knot, eleven bands cross them. Worn, as the stone is today."""
    n, m = (132, 22)[lod], (8, 4)[lod]
    points = []
    for t in np.linspace(0, 1, n + 1):
        a = -math.pi / 2 + 2 * math.pi * t
        s = abs(2 * t - 1)                       # 1 at the knot, 0 at the top
        band = abs((s * 5.5) % 1 - .5) * 2      # 1 at a band
        leaf = (s * 22) % 1
        wide, high = .026 + .006 * (1 - band ** 4), .030 + .008 * (1 - band ** 4)
        if lod:
            leaf = 0
        row = []
        for q in np.linspace(0, math.pi, m + 1):
            lift = 1 - .22 * leaf * abs(math.sin(2.5 * q)) if band < .8 else 1.12 if band > .9 else .8
            w, h = wide * math.cos(q) * (.85 + .15 * lift), high * math.sin(q) * lift
            row.append(face.o + face.a * (x + (r + w) * math.cos(a)) + np.array([0, y + (r + w) * math.sin(a), 0]) + face.n * (d + h))
        points.append(row)
    p = np.array(points)
    along = np.gradient(p, axis=0)
    along[0] = along[-1] = (p[1] - p[-2]) / 2
    k = np.cross(along, np.gradient(p, axis=1))
    k /= np.linalg.norm(k, axis=2, keepdims=True) + 1e-12
    if k[n // 3, m // 2] @ face.n < 0:
        k = -k
    grid(mesh, p, k, LIGHT, MEASURED)


def front(mesh, lod):
    """South wall with the door that was put up again."""
    face = south(0)
    door = hole(*DOOR, 0, STEP[1], evidence=MEASURED)
    face.box(mesh, DOOR[0] - .01, DOOR[1] + .01, DOOR_TOP, STEP[1] + .01, -STEP[0], 0, LIGHT, MEASURED)
    runs = [(a, b) for a, b in zip(FRONT, FRONT[1:]) if abs(a[1] - b[1]) < .1]                 # each row on its own, so that its broken end stays free
    for i, ((u, y), (v, _)) in enumerate(runs):
        u = u if i == 0 else (runs[i - 1][1][0] + u) / 2
        v = HALL[1] if i == len(runs) - 1 else (v + runs[i + 1][0][0]) / 2
        solid(mesh, face, u, v, BASE, WALL, THICK, STONE, [door] if u < DOOR[0] < v else (), y, INFERRED, lod=lod)
    for i, ((u, low), (v, high)) in enumerate(zip(FRONT, FRONT[1:])):                          # the broken ends of the rows
        if abs(high - low) > .1 and u < HALL[1]:
            left = high > low
            broken(mesh, (west if left else east)((u + v) / 2), -THICK, 0, min(low, high), max(low, high), lod, i)
    rough(mesh, HALL[1], 10.25, -.75, 0, .41, lod, 3)
    slit = around(6.4, .2, 2.25, 3.05)
    face.quad(mesh, ((6.3, 2.25, -.3), (6.5, 2.25, -.3), (6.5, 3.05, -.3), (6.3, 3.05, -.3)), DARK, HYPOTHETICAL)       # the windows had glass
    solid(mesh, face, HALL[1], 10.25, BASE, SIDE, .75, STONE, [slit], FRONT, INFERRED, lod=lod, inside=False)
    put = lambda *b, c=LIGHT: face.box(mesh, *b, c, MEASURED)
    put(-.9, 1.22, 2.9, 3.34, 0, .05)                                                          # reused Roman lintel
    for x in (-.49, .78):                                                                      # its two wreaths, knotted below, with the ends of the ribbon
        wreath(mesh, face, x, 3.125, .163, .05, lod)
        for k in (-1, 1):
            cord(mesh, face, [(x - k * .035, 2.985), (x + k * .01, 2.962), (x + k * .07, 2.972), (x + k * .12, 2.965), (x + k * .16, 2.93), (x + k * .19, 2.925)], lambda t: .012, .05, .02, lod, LIGHT, MEASURED)
    put(-.09, .42, 2.965, 3.28, .05, .072)                                                     # tablet between them, with its two handles
    for x, k in ((-.09, -1), (.42, 1)):
        tip, far = (x + k * .005, 3.12), x + k * .115
        cord(mesh, face, [(far, 3.27), tip, (far, 2.97)], lambda t: .017, .05, .026, lod, LIGHT, MEASURED)
        cord(mesh, face, [(far, 2.97), (far, 3.27)], lambda t: .012, .05, .02, lod, LIGHT, MEASURED)
        u, m = x + k * .075, (10, 6)[lod]
        ring = [face.o + face.a * (u + .024 * math.cos(a)) + np.array([0, 3.12 + .024 * math.sin(a), 0]) + face.n * .05 for a in np.linspace(0, 2 * math.pi, m, endpoint=False)]
        mid = face.o + face.a * u + np.array([0, 3.12, 0]) + face.n * .075
        mesh.add([*ring, mid], [*[(q - mid) * 20 + face.n for q in ring], face.n], [(i, (i + 1) % m, m) for i in range(m)], LIGHT, MEASURED)
    for x0, x1 in ((-1.15, -.85), (1.12, 1.42)):
        m = (x0 + x1) / 2
        put(x0 - .06, x1 + .06, -.25, .12, 0, .16), put(x0 - .02, x1 + .02, .12, .36, 0, .12), put(x0 - .05, x1 + .05, .36, .45, 0, .15)
        put(x0, x1, .45, 2.4, 0, .05)
        for k in range(4):                                                                     # round rods, with hollows between them
            u = x0 + .045 + k * .07
            for low, high in ((.66, 1.38), (1.5, 2.28)):
                cord(mesh, face, [(u, low), (u, high)], lambda t: .024, .048, .026, lod, LIGHT, MEASURED)
        for y in (.6, 1.44, 2.34):
            put(x0 - .02, x1 + .02, y - .05, y + .05, .05, .09)
        put(x0 - .03, x1 + .03, 2.4, 2.66, 0, .07), put(m - .24, m + .24, 2.66, 2.78, 0, .1), put(m - .3, m + .3, 2.78, 2.88, 0, .13)


def hall(mesh, lod):
    x0, x1, z0, z1 = HALL
    a, b, n, s = INSIDE
    curves = [arch((p + q) / 2, (q - p) / 2 + SHELL, IMPOST, CROWN + SHELL) for p, q in BAYS]
    high = lambda u: max(WALL, *[c(u) if abs(u - (p + q) / 2) < (q - p) / 2 + SHELL else 0 for c, (p, q) in zip(curves, BAYS)])
    cuts = [c + h * t for p, q in BAYS for c, h in [((p + q) / 2, (q - p) / 2 + SHELL)] for t in np.cos(np.linspace(0, math.pi, (15, 9)[lod]))]
    cuts = [u for u in cuts if z0 < u < z1]
    panes = [around((p + q) / 2, .62, SILL, PEAK, rise=.31, evidence=INFERRED) for p, q in BAYS]
    solid(mesh, west(x0), z0, z1, BASE, WALL, .78, STONE, panes, .55, INFERRED, lod=lod)
    door = around(-2.65, .88, 0, 1.67, evidence=MEASURED)
    solid(mesh, north(z0), x0, x1, BASE, WALL, .73, STONE, [door], BATH, INFERRED, lod=lod)
    opening = hole(*ALCOVE, 0, 4.7, rise=1.41)
    solid(mesh, east(x1), z0, z1, BASE, WALL, .74, STONE, [opening], ((z0, 1.05), (ALCOVE[0], 1.05), (ALCOVE[1], .78), (-3.7, .78), (-3.68, 1.12), (-2.8, 1.12), (-2.78, .42), (z1, .42)), INFERRED, lod=lod)
    # What closes the barrel vaults above the level wall top, at both ends.
    for (p, q) in BAYS:
        c, half = (p + q) / 2, (q - p) / 2
        foot, k = WALL - .02, math.sqrt(1 - ((WALL - .02 - IMPOST) / (CROWN + SHELL - IMPOST)) ** 2) * (half + SHELL)
        barrel(mesh, 'x', c, half + SHELL, IMPOST, CROWN + SHELL, x0, x1, lod, ROOF, HYPOTHETICAL)
        barrel(mesh, 'x', c, half, IMPOST, CROWN, a - .02, b + .02, lod, PLASTER, HYPOTHETICAL, inside=True)
        for f in (west(x0), east(x1)):
            t = arch(c, half + SHELL, IMPOST, CROWN + SHELL)
            us = c - k * np.cos(np.linspace(0, math.pi, (15, 9)[lod]))
            for u, v in zip(us, us[1:]):
                g = [(u, foot, 0), (v, foot, 0), (v, t(v), 0), (u, t(u), 0)]
                f.quad(mesh, g if t(v) > t(u) else g[1:] + g[:1], STONE, HYPOTHETICAL)
            for d, face in ((.78 if f.n[0] < 0 else .74, Face(f.o, f.a, -f.n)),):             # the same ends, from the inside
                lunette(mesh, face, c, .76 * half, WALL, CROWN, lod, STONE, HYPOTHETICAL, d)
    paving(mesh, x0 + .02, x1 - .02, z0 + .02, z1 - .02, WALL - .03, ROOF, HYPOTHETICAL)
    # Two arches across the hall, and the moulding from which the vaults rose.
    for p, q in PIERS:
        way = hole(*SPAN, 0, ARCH, rise=ARCH - SPRING, shape='pointed')
        solid(mesh, south(q), a, b, 0, IMPOST, q - p, LIGHT, [way], SPRING, INFERRED, lod=lod, cap=False)
        for f in (south(q), north(p)):
            stones(mesh, f, way, .36, 15, WEDGE, INFERRED)
        for x, k in ((SPAN[0], 1), (SPAN[1], -1)):                                             # brackets under the arches
            box(mesh, x, x + k * .1, SPRING - .24, SPRING - .12, p, q, LIGHT, MEASURED), box(mesh, x, x + k * .2, SPRING - .12, SPRING, p - .03, q + .03, LIGHT, MEASURED)
    for z, k in ((s, -1), (PIERS[0][1], 1), (PIERS[0][0], -1), (PIERS[1][1], 1), (PIERS[1][0], -1), (n, 1)):
        box(mesh, a, b, IMPOST - .06, IMPOST, z, z + k * .1, LIGHT, INFERRED), box(mesh, a, b, IMPOST - .12, IMPOST - .06, z, z + k * .05, LIGHT, INFERRED)


def alcove(mesh, lod):
    """The raised end of the hall with a rest room and a latrine on each side."""
    ways = [hole(4.95, 5.8, 0, 1.95)]
    for z, face, stand in ((-3.66, south(-3.66), .75), (-7.1, south(-7.1), .8)):
        solid(mesh, face, 4.67, 8.98, 0, THRONE, .59, STONE, ways, stand, INFERRED, lod=lod)
        for f in (face, north(z - .59)):                                                       # high relieving arch over the door (Arce, p. 68)
            stones(mesh, f, hole(4.95, 5.8, 1.95, 2.72, rise=.42), .2, 7, WEDGE, INFERRED)
        floor(mesh, 4.95, 5.8, z - .6, z + .01, .003, STONE, INFERRED)
    slits = [around(u, .2, 2.25, 3.05) for u in (-3.0, -5.7, -8.3)]
    solid(mesh, east(9.0), -8.9, -2.35, BASE, SIDE, .78, STONE, slits, .42, INFERRED, lod=lod)
    solid(mesh, east(9.0), -7.69, -3.66, SIDE, THRONE, .78, STONE, (), None, INFERRED, lod=lod)
    solid(mesh, north(-11.05), 4.67, 10.2, BASE, SIDE, .5, STONE, [around(6.4, .2, 2.25, 3.05)], .42, INFERRED, lod=lod, inside=False)
    north(-11.05).quad(mesh, ((6.3, 2.25, -.3), (6.5, 2.25, -.3), (6.5, 3.05, -.3), (6.3, 3.05, -.3)), DARK, HYPOTHETICAL)
    for z0, z1, inner in ((-2.35, 0, (-1.67, -.75)), (-11.05, -8.9, (-10.55, -9.62))):         # latrines
        solid(mesh, east(10.22), z0, z1, BASE, SIDE, .57, STONE, (), .42, INFERRED, lod=lod, inside=False)
        f = north(z0) if z1 == 0 else south(z1)
        solid(mesh, f, 9.0, 10.22, BASE, SIDE, .68 if z1 == 0 else .72, STONE, (), .42, INFERRED, lod=lod, inside=False)
        a, b = inner
        c, h, y = (a + b) / 2, .11, .2                                                         # floor .20 m above the rest room, marble with a hole in the middle
        for q in ((8.23, 9.0 - h, a, b), (9.0 + h, 9.66, a, b), (9.0 - h, 9.0 + h, a, c - h), (9.0 - h, 9.0 + h, c + h, b)):
            floor(mesh, *q, y, MARBLE, INFERRED)
        for f, u, v in ((east(9.0 - h), c - h, c + h), (west(9.0 + h), c - h, c + h), (south(c - h), 9.0 - h, 9.0 + h), (north(c + h), 9.0 - h, 9.0 + h)):
            f.quad(mesh, ((u, -.3, 0), (v, -.3, 0), (v, y, 0), (u, y, 0)), MARBLE, INFERRED)
        floor(mesh, 9.0 - h, 9.0 + h, c - h, c + h, -.3, DARK, INFERRED)
        west(8.23).quad(mesh, ((a, 0, 0), (b, 0, 0), (b, y, 0), (a, y, 0)), MARBLE, INFERRED)
        for f in (south(a), north(b)):
            sheet(mesh, f, 8.23, 9.65, y, 2.0, (), lod, INFERRED)
        up = arch(c, (b - a) / 2, 2.0, 2.46)
        solid(mesh, west(9.65), a, b, y, up, .02, STONE, (), None, INFERRED, tuple(c - (b - a) / 2 * np.cos(np.linspace(0, math.pi, 9))), lod=lod, inside=False, cap=False)
        barrel(mesh, 'x', c, (b - a) / 2, 2.0, 2.46, 8.23, 9.65, lod, PLASTER, HYPOTHETICAL, inside=True)
        paving(mesh, 8.2, 10.2, z0 + .02, z1 - .02, SIDE - .02, ROOF, HYPOTHETICAL)
    for z0, z1, end in ((-3.66, 0, -.75), (-11.05, -7.68, -10.55)):                            # rest rooms
        paving(mesh, 4.67, 8.98, z0, z1, SIDE - .02, ROOF, HYPOTHETICAL)
        lo, hi = sorted((z0 if end > z0 and z1 == 0 else z1, end))
        barrel(mesh, 'x', (lo + hi) / 2, (hi - lo) / 2, 2.2, 3.6, 4.67, 8.25, lod, PLASTER, HYPOTHETICAL, inside=True)
        tiles(mesh, 4.67, 8.25, lo, hi, CREAM, BUFF, lod)                                       # mosaic of diagonal squares, traces found
        a, b = (-1.67, -.75) if z1 == 0 else (-10.55, -9.62)
        up = arch((lo + hi) / 2, (hi - lo) / 2, 2.2, 3.6)
        cuts = tuple((lo + hi) / 2 - (hi - lo) / 2 * np.cos(np.linspace(0, math.pi, (17, 9)[lod])))
        solid(mesh, west(8.23), lo, hi, 0, up, .02, STONE, [hole(a, b, 0, 2.46, rise=.46), around((lo + hi) / 2 - (.6 if z1 == 0 else -.6), .2, 2.25, 3.05)], None, INFERRED, cuts, lod=lod, inside=False, cap=False)
        solid(mesh, east(4.69), lo, hi, 2.2, up, .02, STONE, (), None, INFERRED, cuts, lod=lod, inside=False, cap=False)
        sheet(mesh, north(-.75) if z1 == 0 else south(-10.55), 4.67, 8.25, 0, 2.21, (), lod, INFERRED)
    c, half = sum(ALCOVE) / 2, (ALCOVE[1] - ALCOVE[0]) / 2
    barrel(mesh, 'x', c, half, 3.29, 4.7, 4.67, 8.24, lod, PLASTER, HYPOTHETICAL, inside=True)
    lunette(mesh, west(8.23), c, half, 3.29, 4.7, lod, STONE, INFERRED)
    paving(mesh, 4.69, 8.98, -7.68, -3.66, THRONE - .02, ROOF, HYPOTHETICAL)
    for z, k in ((ALCOVE[0], 1), (ALCOVE[1], -1)):
        box(mesh, 4.0, 8.22, 3.17, 3.29, z, z + k * .08, LIGHT, INFERRED)
        box(mesh, 4.12, 4.37, .1, .5, z, z + k * .25, STONE, INFERRED), box(mesh, 4.12, 4.37, .5, 3.05, z, z + k * .25, STONE, HYPOTHETICAL)     # pilasters: only their square sockets are left
        box(mesh, 4.07, 4.42, 3.05, 3.17, z, z + k * .3, LIGHT, HYPOTHETICAL)
    box(mesh, 3.95, 4.46, 0, .1, *ALCOVE, STONE, INFERRED)                                       # threshold .51 m wide, then five long bands of marble
    for i in range(5):
        w = (ALCOVE[1] - ALCOVE[0]) / 5
        floor(mesh, 4.46, 8.23, ALCOVE[0] + w * i + (.008 if i else 0), ALCOVE[0] + w * (i + 1), .1, MARBLE, INFERRED)
        if i:
            floor(mesh, 4.46, 8.23, ALCOVE[0] + w * i, ALCOVE[0] + w * i + .008, .1, JOINTS[MARBLE], INFERRED)


def tiles(mesh, x0, x1, z0, z1, under, color, lod, side=.24 * math.sqrt(2) / 2):
    """Chessboard of squares of 24 cm set diagonally. side: half a diagonal."""
    if under:
        paving(mesh, x0, x1, z0, z1, 0, under, INFERRED)
    if lod:
        return
    nx, nz = round((x1 - x0) / side / 2), round((z1 - z0) / side / 2)
    w, d = (x1 - x0) / nx / 2, (z1 - z0) / nz / 2
    for i in range(nx):
        for j in range(nz):
            x, z = x0 + w * (2 * i + 1), z0 + d * (2 * j + 1)
            mesh.quad((x - w, .004, z), (x, .004, z + d), (x + w, .004, z), (x, .004, z - d), color, INFERRED)


def ground_floor(mesh, lod):
    """Marble: bands along the walls and arches, squares of 24 cm set diagonally between them, and the sunken pool."""
    a, b, n, s = INSIDE
    paving(mesh, a, b, -7.15, s, 0, MARBLE, INFERRED), paving(mesh, a, .1, n, -7.15, 0, MARBLE, INFERRED)
    paving(mesh, *DOOR, s, 0, 0, STONE, MEASURED)
    for area in ((-3.07, 3.17, -3.72, -1.62), (-3.07, 3.17, -7.1, -4.28), (-3.07, -.6, -9.12, -7.72)):
        tiles(mesh, *area, None, PINK, lod)
    deep = (-.2, -.4, -.6)                                                                    # depth: a guess
    x, z, top = .1, -7.15, 0
    for y, xn, zn in zip(deep, (.4, .68, .68), (-7.42, -7.7, -7.7)):
        east(x).quad(mesh, ((n, y, 0), (z, y, 0), (z, top, 0), (n, top, 0)), MARBLE, HYPOTHETICAL)
        north(z).quad(mesh, ((x, y, 0), (3.72, y, 0), (3.72, top, 0), (x, top, 0)), MARBLE, HYPOTHETICAL)
        if y > deep[-1]:
            paving(mesh, x, xn, n, z, y, MARBLE, HYPOTHETICAL), paving(mesh, xn, 3.72, zn, z, y, MARBLE, HYPOTHETICAL)
        else:
            paving(mesh, x, 3.72, n, z, y, MARBLE, HYPOTHETICAL)
        x, z, top = xn, zn, y
    west(3.71).quad(mesh, ((n, deep[-1], 0), (-7.68, deep[-1], 0), (-7.68, 1.0, 0), (n, 1.0, 0)), MARBLE, INFERRED)
    south(n).quad(mesh, ((.1, deep[-1], .012), (3.72, deep[-1], .012), (3.72, 1.0, .012), (.1, 1.0, .012)), MARBLE, INFERRED)
    mesh.lathe(2.5, -8.8, [(deep[-1], .28), (.12, .28), (.12, 0)], MARBLE, MEASURED, (20, 10)[lod])


def weathered(part, lod):
    """Tops of the hall walls as they stand: broken stones and lime, uneven and darker than the squared faces (photograph of 2019)."""
    mesh, base, tops = Mesh(), 0, []
    for v, n, c, f in zip(part.v, part.n, part.c, part.f):
        f, base = f - base, base + len(v)
        if len(v) == 4 and (c[:, 3] == MEASURED).all() and (n[:, 1] > .9).all() and (c[:, :3] == STONE).all() and -.02 < v[0, 1] < 2.6 and v[:, 2].min() > -11.2:
            (x0, y, z0), (x1, _, z1) = v.min(0), v.max(0)
            tops.append([x0, x1, z0, z1, y])
            continue
        mesh.v.append(v), mesh.n.append(n), mesh.c.append(c), mesh.f.append(f + mesh.count)
        mesh.count += len(v)
    for low in (0, 2):                              # the strips of one wall joined again
        whole = []
        for t in sorted(tops, key=lambda t: (round(t[4], 3), round(t[2 - low], 3), round(t[3 - low], 3), t[low])):
            last = whole[-1] if whole else None
            if last and abs(last[4] - t[4]) + abs(last[2 - low] - t[2 - low]) + abs(last[3 - low] - t[3 - low]) < .003 and abs(last[low + 1] - t[low]) < .002:
                last[low + 1] = t[low + 1]
            else:
                whole.append(list(t))
        tops = whole
    chance = np.random.default_rng(11)
    for x0, x1, z0, z1, y in tops:
        if lod or min(x1 - x0, z1 - z0) < .2:
            floor(mesh, x0, x1, z0, z1, y, CAP, MEASURED)
            continue
        xs, zs = (np.linspace(a, b, max(2, round((b - a) / .17)) + 1) for a, b in ((x0 - .004, x1 + .004), (z0 - .004, z1 + .004)))
        q = np.array([[(x, y, z) for z in zs] for x in xs])
        q[1:-1, 1:-1, 1] += chance.uniform(-.07, .035, (len(xs) - 2, len(zs) - 2))
        q[1:-1, 1:-1, ::2] += chance.uniform(-.05, .05, (len(xs) - 2, len(zs) - 2, 2))
        k = np.cross(np.gradient(q, axis=0), np.gradient(q, axis=1))
        k *= np.where(k[..., 1:2] < 0, -1, 1) / np.linalg.norm(k, axis=2, keepdims=True)
        grid(mesh, q, k, CAP, MEASURED)
    return mesh


def build(lod):
    mesh = Mesh()
    bath(mesh, lod), front(mesh, lod), hall(mesh, lod), alcove(mesh, lod), ground_floor(mesh, lod)
    mesh = weathered(mesh, lod)
    ground(mesh, (-4.6, 4.6, -21.8, -.05), (-20, 24, -36, 16), -.22, EARTH)
    return finish(mesh, lod, ROUGHNESS, limit=(1.1, 3.2))


def check(v, n, c, f):
    real = v[c[:, 3] == MEASURED]
    for x, z in ((-4.65, 0), (DOOR[0], 0), (DOOR[1], 0), (10.25, 0)):
        assert (np.hypot(real[:, 0] - x, real[:, 2] - z) < .04).any(), (x, z)


if __name__ == '__main__':
    save(OUT, build, check, 'Hammam as-Sarah', Path(__file__).name)
