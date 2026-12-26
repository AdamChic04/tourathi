"""Build assets/ar/amman-qasr-al-abd/model.glb: Qasr al-Abd at Iraq al-Amir, about 200-175 BC.

Plan: E. Will, ADAJ 23 (1979), fig. 1. Heights of the ground storey: F. Larche, ADAJ 25 (1981), who rebuilt the west wall
block by block. Real joints, bosses, porch height and animals: photograph by B. Tabbah, measured with tools of the quality
phase (December 2025). Upper storey: written descriptions by Will and Larche; its full height is not certain.
Numbers and sources: docs/ar/research/amman-qasr-al-abd.md
Usage: python tools/ar/build_amman_qasr_al_abd.py
"""
import functools
import heapq
import math
from pathlib import Path

import numpy as np

from church import HYPOTHETICAL, INFERRED, MEASURED, Mesh, around, box, column, east, finish, floor, grid, ground, hole, north, save, skirt, solid, south, west
from solids import slab

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'amman-qasr-al-abd'

# Frame: middle of the north front, on its outer face, at the level of the entrance sill. The visitor looks south: +X is west, +Z is north.
HALF, LENGTH, WALL = 9.545, 37.50, .95
PORCH, INNER_X = 3.40, 3.90                     # half the opening of the porch (6.80 on Will's plan; the half columns narrow it to 6.14), half the width of the porch hall
PORCH_TOP = 5.07                                # underside of the beam: base .50, shaft 3.88 and capital .60 (Butler) and the photograph
COLUMN_X, COLUMN_Z, RADIUS = 1.16, -.38, .335
HALL = -(WALL + 5.4)                            # back of the porch hall
COURSES = (1.92, 4.62, 5.83)                    # tops of the three rows of giant blocks
GROUND_TOP = 6.25                               # with the cornice (Larche)
SILL, WINDOW = 2.52, .95
WINDOWS = (13.9, 16.9, 19.7, 22.5, 25.4, 28.3, 31.2)
SOUTH_WALL, SOUTH_HALL = -(LENGTH - WALL), -(LENGTH - WALL - 3.5)
# --- Upper storey. The lion course is there; what follows is described but not measured in print. ---
LIONS, OPENINGS, LEDGE = 8.20, 10.00, 10.50
FRIEZE, CORNICE, TOP = 11.75, 12.25, 12.60      # "slightly over 12 metres" (Will); a later drawing by Larche suggests about 14
BLOCK = 3.40                                    # the corner blocks begin here
LOGGIA = (6.95, 11.10)

STONE, PALE, SHAFT = (216, 184, 138), (226, 200, 158), (228, 204, 162)
BROWN, LIGHT = (188, 156, 112), (224, 194, 148)  # blocks that differ from their neighbours on the photograph, in the same light
UPPER = (215, 183, 137)                         # the same stone where the joints are not known
GAP = (166, 132, 92)                            # joints of the giant blocks, each at its real place
MOTTLE = (182, 132, 100)
OCHRE, PAINT = (204, 164, 88), (164, 88, 64)    # painted stucco
RED = (198, 148, 116)
EARTH, WATER = (190, 168, 132), (92, 128, 132)
ROUGHNESS = {STONE: .74, UPPER: .74, PALE: .66, SHAFT: .66, BROWN: .74, LIGHT: .72, GAP: .9, RED: .6, MOTTLE: .6, OCHRE: .8, PAINT: .8, EARTH: .96, WATER: .12}

# East wall today, read on two photographs of its whole length (Jean Housen, CC BY 3.0, and user Yaakov, CC BY-SA 4.0): the piers stand; above them loose, tilted blocks, not drawn.
EAST_STANDS = ((-LENGTH, 5.83), (-23.6, 5.83), (-23.5, 4.62), (-13.8, 4.62), (-13.7, 5.6), (-11.8, 5.83), (-11.7, 4.62), (-10.2, 4.62), (-9.4, 5.83), (0, 5.83))
EAST_CORNICE = (-31.3, -9.4)                    # between these two the cornice of the east side has fallen


# The joints that can be seen on the photograph. Upright ones: distance from the corner, from, to; level ones: from, to, height.
NORTH_UP = ((8.67, 0, 4.14), (3.62, 4.18, 5.42), (8.45, 4.18, 5.42))
NORTH_LEVEL = ((3.40, 9.55, 1.89), (3.62, 8.62, 4.16))
WEST_UP = ((3.92, 0, 1.89), (8.25, 0, 1.89), (10.42, 0, 1.89), (15.69, 0, 1.89), (21.5, 0, 1.89), (.96, 0, 4.14), (6.06, 1.89, 4.3), (10.93, 1.89, 4.6),
           (4.64, 4.3, 5.83), (8.95, 4.6, 5.83), (12.7, 4.62, 5.83), (15.75, 4.62, 5.83))
WEST_LEVEL = ((0, 37.5, 1.89), (0, 6.06, 4.20), (6.06, 10.93, 4.34), (10.93, 36.5, 4.64))
# Raised faces of the blocks: from, to, bottom, top, how far.
NORTH_RAISED = ((3.84, 8.60, 1.97, 4.08, .06), (3.66, 8.42, 4.22, 5.40, .06))
WEST_RAISED = ((4.02, 8.15, .12, 1.80, .04), (1.05, 5.95, 2.10, 4.12, .03), (6.18, 10.72, 2.18, 4.24, .05), (1.45, 4.60, 5.36, 5.81, .05), (4.68, 12.5, 4.88, 5.81, .05))


def joint_lines(mesh, face, up, level, sign, evidence):
    for u, y0, y1 in up:
        face.box(mesh, sign * u - .012, sign * u + .012, y0, y1, 0, .008, GAP, evidence)
    for a, b, y in level:
        face.box(mesh, *sorted((sign * a, sign * b)), y - .012, y + .012, 0, .008, GAP, evidence)


def raised(mesh, face, a, b, y0, y1, d, color, evidence):
    """The middle of a block stands out; its edge is cut back with a sloping rim."""
    a, b, k = *sorted((a, b)), .06
    p = [(a, y0, 0), (b, y0, 0), (b, y1, 0), (a, y1, 0)]
    q = [(a + k, y0 + k, d), (b - k, y0 + k, d), (b - k, y1 - k, d), (a + k, y1 - k, d)]
    face.quad(mesh, q, color, evidence)
    for i in range(4):
        j = (i + 1) % 4
        face.quad(mesh, (p[i], p[j], q[j], q[i]), color, evidence)


def slabs(mesh, face, u0, u1, lod, holes=(), level=INFERRED, rows=COURSES, base=0.0, length=3.0):
    """Joints on the sides without a measured photograph: rows as published, lengths about three metres."""
    if lod:
        return
    low = base
    for i, top in enumerate(rows):
        cuts = [u for h in holes if h['y0'] < top < h['y1'] - .01 for u in (h['a'], h['b'])]
        ends = [u0, *sorted(cuts), u1]
        for a, b in zip(ends[::2], ends[1::2]):
            if top < rows[-1] - .01:
                face.box(mesh, a, b, top - .012, top + .012, 0, .008, GAP, level)
        n = max(1, round((u1 - u0) / length))
        for k in range(1, n):
            u = u0 + (u1 - u0) * (k + (.0, .5, .25)[i % 3] - .25) / n
            if not any(h['a'] - .15 < u < h['b'] + .15 and h['y0'] < top and h['y1'] > low for h in holes):
                face.box(mesh, u - .012, u + .012, low, top, 0, .008, GAP, level)
        low = top


# --- Animals: shapes are described by distances to rounded parts that flow into each other, turned into one closed skin and thinned out. ---

def ball(p, c, r):
    """Distance to an ellipsoid (approximately)."""
    q, r = p - np.asarray(c, float), np.asarray(r, float)
    a, b = np.linalg.norm(q / r, axis=-1), np.linalg.norm(q / r ** 2, axis=-1)
    return a * (a - 1) / np.maximum(b, 1e-9)


def limb(p, *joints):
    """Rounded limb through joints (x, y, z, radius)."""
    out = None
    for a, b in zip(joints, joints[1:]):
        a, b = np.asarray(a, float), np.asarray(b, float)
        w = b[:3] - a[:3]
        t = np.clip((p - a[:3]) @ w / (w @ w), 0, 1)
        d = np.linalg.norm(p - a[:3] - t[..., None] * w, axis=-1) - a[3] - t * (b[3] - a[3])
        out = d if out is None else np.minimum(out, d)
    return out


def melt(k, *parts):
    """Union whose parts flow into each other over the length k."""
    out = parts[0]
    for d in parts[1:]:
        h = np.clip(.5 + .5 * (out - d) / k, 0, 1)
        out = out + (d - out) * h - k * h * (1 - h)
    return out


def head(p, mane=1.0, fierce=1.0):
    """Head of a big cat, half as wide as 1. p: to its right, up, forward. mane: size of the mane, 0 for none."""
    q = np.concatenate([np.abs(p[..., :1]), p[..., 1:]], -1)                  # both halves are the same
    face = melt(.16, ball(q, (0, .14, -.12), (.88, .80, .92)), ball(q, (.46, -.20, .30), (.40, .44, .46)), limb(q, (0, .34, .55, .26), (0, .04, 1.18, .21)),
                ball(q, (0, -.20, .88), (.42, .27, .48)), ball(q, (.21, -.27, 1.10), (.25, .20, .27)), limb(q, (.36, -.52, .20, .22), (.10, -.76, .92, .19)))
    face = melt(.07, face, limb(q, (.14, .40, .84, .13), (.56, .36, .58, .13)), limb(q, (0, .01, 1.33, .10), (.13, .05, 1.28, .07)))
    face = -melt(.05, -face, ball(q, (.36, .17, .90), (.17, .115, .17)))                       # eye sockets
    face = -melt(.06, -face, ball(q, (0, -.545, 1.12), (.30, .115 * fierce, .60)))             # open mouth
    face = melt(.02, face, ball(q, (.36, .17, .74), (.125, .095, .13)))
    ear = np.maximum(ball(q, (.70, .72, -.02), (.25, .29, .15)), -ball(q, (.71, .73, .14), (.16, .19, .13)))
    if not mane:
        return melt(.05, melt(.35, face, limb(p, (0, -.10, -.35, .70), (0, -.65, -1.15, .80))), ear)
    hair = ball(p, (0, -.12, -.62), (1.10 * mane, 1.22 * mane, .86))
    for ring, (z, r0, r1, n, thick) in enumerate(((.16, .84, 1.16, 15, .17), (-.18, 1.02, 1.42, 17, .19), (-.62, 1.12, 1.56, 17, .20))):
        for i in range(n):
            a = 2 * math.pi * (i + .5 * (ring % 2)) / n + .5 * math.pi
            s, bend = 1 + .10 * math.sin(5.1 * i + ring), .20 * math.sin(2.3 * i + 1.7 * ring)
            low = 1.12 if math.sin(a) < -.2 else 1.0                                       # longer under the chin
            tip = lambda r, turn, back: (r * mane * math.cos(a + turn), r * mane * low * s * math.sin(a + turn) - .08, z - back)
            hair = melt(.035, hair, limb(p, (*tip(r0, 0, 0), thick), (*tip((r0 + r1) / 2, bend * .5, .10), thick * .85), (*tip(r1, bend, .30), thick * .30)))
    return melt(.05, melt(.06, hair, face), melt(.04, ear, ball(q, (.66, .55, -.15), (.22, .2, .2))))


def turned(p, at, forward, size):
    """Coordinates in a head that stands at a point, looks forward and is size wide from the middle to the side."""
    f = np.asarray(forward, float) / np.linalg.norm(forward)
    r = np.cross((0, 1.0, 0), f)
    r /= np.linalg.norm(r)
    return (p - np.asarray(at, float)) @ np.array([r, np.cross(f, r), f]).T / size


def lion_body(p):
    """Walking lion of a corner; his head and mane are made apart. x: from the corner along the wall, y: up, z: out of the wall."""
    b = melt(.16, limb(p, (.80, 1.20, .12, .40), (1.50, 1.14, .10, .32), (2.28, 1.18, .12, .34)), limb(p, (.95, 1.22, .20, .38), (.45, 1.34, .28, .46)),
             ball(p, (.98, 1.05, .24), (.27, .42, .25)), ball(p, (2.30, 1.08, .24), (.32, .40, .24)))
    b = melt(.09, b, limb(p, (.98, .92, .30, .18), (1.02, .54, .33, .125), (.98, .16, .33, .10)), limb(p, (.62, .95, .16, .16), (.46, .54, .20, .12), (.46, .16, .20, .095)),
             limb(p, (2.28, .98, .28, .23), (2.12, .62, .32, .145), (2.32, .36, .30, .095), (2.22, .12, .30, .085)),
             limb(p, (2.46, .95, .14, .18), (2.52, .56, .14, .125), (2.76, .37, .14, .085), (2.70, .12, .14, .08)))
    b = melt(.05, b, *(ball(p, c, (.17, .085, .115)) for c in ((.90, .085, .35), (.36, .085, .22), (2.13, .08, .32), (2.60, .08, .15))),
             limb(p, (2.55, 1.30, .10, .07), (2.80, 1.12, .09, .055), (2.93, .76, .08, .05), (2.90, .46, .08, .05)), ball(p, (2.89, .38, .08), (.085, .15, .08)))
    return b


def worn_body(p):
    """What the weather has left of a corner lion: a low, rough relief without its chest, with stumps of legs. It lies inside lion_body()."""
    x, y, z = np.moveaxis(p, -1, 0)
    rough = .022 * np.sin(13 * x + 5 * y) * np.sin(11 * y - 4 * x) + .014 * np.sin(29 * x + 9 * z) * np.sin(23 * y + 3)
    b = np.maximum(lion_body(p) + .045 + rough, z - (.25 + .06 * np.sin(4.1 * x + 1) * np.sin(5.3 * y) + rough))
    for c, r in (((1.02, .26, .30), (.36, .44, .36)), ((.40, .30, .16), (.36, .46, .40)), ((2.16, .22, .34), (.30, .13, .24)), ((2.86, .70, .10), (.26, .34, .20)), ((1.62, 1.50, .30), (.34, .13, .30))):
        b = np.maximum(b, -(ball(p, c, r) + rough))
    b = np.maximum(b, np.where(y > .78, .84 + .06 * np.sin(9 * y) - x, -9))
    chest = np.maximum(chest_core(p) + .03 + rough, z - (.33 + .08 * np.sin(6 * y + 2 * x) + 2 * rough))
    return melt(.05, b, chest)


def lioness(p, headed=True):
    """The lioness of the west wall: mane, head turned to the visitor, a cub standing under her."""
    b = melt(.16, limb(p, (.86, 1.20, .12, .36), (1.50, 1.13, .10, .31), (2.22, 1.15, .12, .32)), limb(p, (.88, 1.25, .16, .36), (.62, 1.45, .26, .30)),
             ball(p, (.86, 1.08, .22), (.25, .40, .24)), ball(p, (2.22, 1.05, .23), (.30, .39, .24)))
    b = melt(.09, b, limb(p, (.82, .95, .29, .17), (.68, .55, .32, .125), (.60, .16, .32, .10)), limb(p, (1.02, .92, .10, .15), (1.10, .52, .10, .11), (1.04, .15, .10, .09)),
             limb(p, (2.20, .96, .27, .22), (2.04, .62, .31, .14), (2.22, .36, .29, .095), (2.12, .12, .29, .085)),
             limb(p, (2.36, .95, .13, .18), (2.46, .56, .12, .12), (2.72, .36, .12, .085), (2.70, .12, .12, .08)))
    b = melt(.05, b, *(ball(p, c, (.17, .085, .115)) for c in ((.50, .085, .34), (.93, .08, .12), (2.02, .08, .31), (2.60, .08, .13))),
             limb(p, (2.48, 1.26, .10, .065), (2.74, 1.10, .09, .05), (2.92, .74, .08, .045), (2.90, .42, .08, .045)), ball(p, (2.88, .34, .08), (.07, .13, .07)),
             *(ball(p, (x, .80, .20), (.055, .09, .06)) for x in (1.50, 1.66, 1.82)))
    cub = melt(.04, limb(p, (1.52, .20, .14, .10), (1.50, .44, .16, .115)), ball(p, (1.48, .62, .20), (.105, .105, .105)), ball(p, (1.47, .59, .30), (.05, .045, .05)),
               *(ball(p, (1.48 + s * .075, .71, .18), (.035, .04, .03)) for s in (1, -1)), *(limb(p, (1.50 + s * .07, .30, .22, .05), (1.50 + s * .08, .05, .25, .045)) for s in (1, -1)))
    b = np.minimum(b, cub)
    return np.minimum(b, lioness_head(p)) if headed else b


def lioness_head(p):
    return head(turned(p, (.45, 1.56, .42), (-.42, -.12, 1), .265), .92)


def panther(p):
    """The panther of the fountain: slim, spotted, head raised, one paw lifted, the tail curled round the hind leg."""
    b = melt(.13, limb(p, (.82, 1.04, .10, .27), (1.35, .96, .08, .215), (1.92, .98, .10, .245)), limb(p, (.82, 1.10, .12, .27), (.55, 1.42, .18, .165)),
             ball(p, (.80, .96, .18), (.19, .32, .17)), ball(p, (1.94, .92, .18), (.24, .32, .17)))
    b = melt(.07, b, limb(p, (.80, .82, .21, .13), (.68, .48, .22, .095), (.60, .15, .22, .075)), limb(p, (.70, .90, .10, .12), (.42, .76, .14, .09), (.22, .92, .16, .07)),
             limb(p, (1.92, .82, .20, .17), (1.72, .50, .21, .105), (1.86, .30, .20, .07), (1.78, .11, .20, .065)),
             limb(p, (2.06, .80, .10, .14), (2.10, .46, .10, .09), (2.30, .30, .10, .065), (2.26, .11, .10, .06)))
    b = melt(.04, b, *(ball(p, c, (.125, .065, .085)) for c in ((.52, .07, .23), (.15, .95, .17), (1.70, .065, .21), (2.18, .065, .11))),
             limb(p, (2.12, 1.10, .08, .05), (2.36, 1.02, .08, .042), (2.46, .72, .08, .038), (2.40, .42, .08, .036), (2.24, .32, .10, .036), (2.14, .42, .12, .04)))
    return np.minimum(b, melt(.08, head(turned(p, (.47, 1.52, .24), (-.62, .04, 1), .185), 0, 1.15), limb(p, (.56, 1.40, .17, .15), (.52, 1.47, .20, .15))))


def skin(shape, low, high, cell):
    """Closed surface where shape(points) is 0, as points and triangles seen from outside."""
    axes = [np.arange(a, b + cell, cell) for a, b in zip(low, high)]
    f = shape(np.stack(np.meshgrid(*axes, indexing='ij'), -1))
    for k in range(3):                                      # closed at the border of the box
        f[tuple(slice(None) if i != k else [0, -1] for i in range(3))] = cell
    n, inside = np.array(f.shape) - 1, f < 0
    total, count = np.zeros((*n, 3)), np.zeros(tuple(n))
    steps = [np.array(s) for s in ((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1))]
    part = lambda a, s: a[tuple(slice(s[k], s[k] + n[k]) for k in range(3))]
    for a in steps:
        for b in steps:
            if (b - a).min() >= 0 and (b - a).sum() == 1:
                fa, fb = part(f, a), part(f, b)
                cut = part(inside, a) != part(inside, b)
                t = np.where(cut, fa / np.where(cut, fa - fb, 1), 0)
                total += (a + t[..., None] * (b - a)) * cut[..., None]
                count += cut
    cells = count > 0
    name = np.full(tuple(n), -1)
    name[cells] = np.arange(cells.sum())
    points = (np.argwhere(cells) + total[cells] / count[cells][:, None]) * cell + np.array([a[0] for a in axes])
    faces = []
    for k in range(3):
        i, j = (k + 1) % 3, (k + 2) % 3
        a = inside
        b = np.roll(inside, -1, k)
        for sign in (True, False):
            e = np.argwhere((a != b) & (a == sign))
            e = e[(e[:, k] < n[k]) & (e[:, i] > 0) & (e[:, i] < n[i]) & (e[:, j] > 0) & (e[:, j] < n[j])]
            at = lambda di, dj: name[tuple((e - np.eye(3, dtype=int)[i] * di - np.eye(3, dtype=int)[j] * dj).T)]
            q = np.stack([at(1, 1), at(0, 1), at(0, 0), at(1, 0)], 1)
            q = q if sign else q[:, ::-1]
            faces += [q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
    return points, np.concatenate(faces)


def thin_out(points, faces, target):
    """Fewer triangles, taken away where the surface is flattest (quadric error, Garland and Heckbert)."""
    p = [v for v in points]
    tri = points[faces]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    area = np.linalg.norm(n, axis=1, keepdims=True)
    n = n / np.maximum(area, 1e-12)
    plane = np.c_[n, -np.einsum('ij,ij->i', n, tri[:, 0])]
    Q = np.zeros((len(p), 4, 4))
    for k in range(3):
        np.add.at(Q, faces[:, k], plane[:, :, None] * plane[:, None, :] * area[:, :, None])
    faces = [list(f) for f in faces.tolist()]
    round_ = [set() for _ in p]
    for i, f in enumerate(faces):
        for v in f:
            round_[v].add(i)
    stamp = [0] * len(p)

    def cost(a, b):
        q = Q[a] + Q[b]
        best = None
        try:
            x = np.linalg.solve(q[:3, :3] + np.eye(3) * 1e-7, -q[:3, 3] + ((p[a] + p[b]) / 2) * 1e-7)
            choice = (x, (p[a] + p[b]) / 2) if np.abs(x - p[a]).max() < 2 * np.abs(p[a] - p[b]).max() + 1e-6 else ((p[a] + p[b]) / 2, p[a], p[b])
        except np.linalg.LinAlgError:
            choice = ((p[a] + p[b]) / 2, p[a], p[b])
        for x in choice:
            h = np.append(x, 1)
            c = h @ q @ h
            if best is None or c < best[0]:
                best = c, x
        long = ((p[a] - p[b]) ** 2).sum()
        return best[0] + 1e-9 * long, best[1]

    heap = []
    for a, b in {(min(e), max(e)) for f in faces for e in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0]))}:
        c, x = cost(a, b)
        heap.append((c, a, b, 0, 0, tuple(x)))
    heapq.heapify(heap)
    left = len(faces)
    while left > target and heap:
        c, a, b, sa, sb, x = heapq.heappop(heap)
        if stamp[a] != sa or stamp[b] != sb or stamp[a] < 0 or stamp[b] < 0:
            continue
        both = round_[a] & round_[b]
        near = lambda v: {w for i in round_[v] for w in faces[i]} - {v}
        if len(near(a) & near(b)) != 2 or len(both) != 2:
            continue
        x = np.array(x)
        bad = False
        for v in (a, b):
            for i in round_[v] - both:
                o = [p[w] for w in faces[i]]
                m = [x if w == v else p[w] for w in faces[i]]
                n0, n1 = np.cross(o[1] - o[0], o[2] - o[0]), np.cross(m[1] - m[0], m[2] - m[0])
                if n0 @ n1 < .6 * np.sqrt((n0 @ n0) * (n1 @ n1)) + 1e-18:
                    bad = True
                    break
            if bad:
                break
        if bad:
            continue
        p[a] = x
        Q[a] += Q[b]
        for i in both:
            for v in faces[i]:
                round_[v].discard(i)
            faces[i] = None
        for i in list(round_[b]):
            faces[i] = [a if w == b else w for w in faces[i]]
            round_[a].add(i)
        round_[b], stamp[b] = set(), -1
        stamp[a] += 1
        left -= 2
        for w in near(a):
            c, x = cost(min(a, w), max(a, w))
            heapq.heappush(heap, (c, min(a, w), max(a, w), stamp[min(a, w)], stamp[max(a, w)], tuple(x)))
    faces = np.array([f for f in faces if f])
    used, back = np.unique(faces, return_inverse=True)
    return np.array(p)[used], back.reshape(-1, 3)


@functools.lru_cache(None)
def carved(shape, low, high, cell, target):
    """Points, normals and triangles of one animal; the part inside the wall (z below -.03) is left out."""
    points, faces = thin_out(*skin(shape, low, high, cell), target)
    slope = np.stack([shape(points + d) - shape(points - d) for d in np.eye(3) * .008], -1)
    slope /= np.maximum(np.linalg.norm(slope, axis=1, keepdims=True), 1e-9)
    tri = points[faces]
    flat = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    own = np.zeros_like(points)
    for k in range(3):
        np.add.at(own, faces[:, k], flat)
    own /= np.maximum(np.linalg.norm(own, axis=1, keepdims=True), 1e-12)
    against = np.einsum('ij,ij->i', slope, own) < .2
    normal = np.where(against[:, None], own, slope + own)
    wrong = np.unique(faces[np.einsum('ij,ij->i', flat, normal[faces].mean(1)) <= 0])
    normal[wrong] = own[wrong]
    wrong = np.einsum('ij,ij->i', flat, normal[faces].mean(1)) <= 0            # folds: these keep a flat face of their own
    more = np.arange(3 * wrong.sum()).reshape(-1, 3) + len(points)
    points, normal = np.r_[points, tri[wrong].reshape(-1, 3)], np.r_[normal, np.repeat(flat[wrong] + 1e-12, 3, 0)]
    faces = faces.copy()
    faces[wrong] = more
    return points, normal, faces


def put_animal(mesh, face, u, y, width, made, color, evidence, mirror=False, apart=None):
    """Place a carved animal on a wall. u, y: its lower left corner; width: metres for 3.05 units; mirror: looks to the other side.
    apart: (test on the middle of a triangle, evidence, colour) for the part that is known less well."""
    points, normals, faces = made
    k, along, out, up = width / 3.05, np.asarray(face.a, float), np.asarray(face.n, float), np.array([0, 1.0, 0])
    side = -1 if mirror else 1
    basis = np.array([along * side, up, out])
    world = np.asarray(face.o, float) + along * (u + (width if mirror else 0)) + up * y + points * k @ basis
    faces = faces[(points[faces][:, :, 2] > -.03).any(1)]
    faces = faces if np.linalg.det(basis) > 0 else faces[:, ::-1]
    far = apart[0](points[faces].mean(1)) if apart else np.zeros(len(faces), bool)
    for part, e, c in ((faces[~far], evidence, color), (faces[far], *(apart[1:] if apart else (0, 0)))):
        if len(part):
            used, back = np.unique(part, return_inverse=True)
            mesh.add(world[used], normals[used] @ basis, back.reshape(-1, 3), c, e)


def round_about(mesh, y0, y1, out, color, evidence, gap=None):
    """A band that runs round the whole building. gap: half width left open on the north front."""
    a, b = HALF + out, LENGTH + out
    for lo, hi in (((-a, a),) if gap is None else ((-a, -gap), (gap, a))):
        box(mesh, lo, hi, y0, y1, -.3, out, color, evidence)
    box(mesh, -a, a, y0, y1, -b, -LENGTH + .3, color, evidence)
    box(mesh, HALF - .3, a, y0, y1, -LENGTH + .3, -.3, color, evidence)
    fallen = EAST_CORNICE if evidence == MEASURED else ()
    ends = (-LENGTH + .3, *fallen, -.3)
    for i, (lo, hi) in enumerate(zip(ends, ends[1:])):
        box(mesh, -a, -HALF + .3, y0, y1, lo, hi, color, INFERRED if i == 1 else evidence)


def teeth(mesh, y0, y1, out, step, width, evidence, gap=0.0):
    for u in np.arange(-HALF, HALF + .01, step):
        if abs(u) >= gap:
            box(mesh, u - width / 2, u + width / 2, y0, y1, -.05, out, PALE, evidence)
        box(mesh, u - width / 2, u + width / 2, y0, y1, -LENGTH - out, -LENGTH + .05, PALE, evidence)
    for z in np.arange(-LENGTH + step, -.1, step):
        for s in (1, -1):
            gone = s < 0 and EAST_CORNICE[0] < z < EAST_CORNICE[1]
            box(mesh, s * (HALF - .05), s * (HALF + out), y0, y1, z - width / 2, z + width / 2, PALE, INFERRED if gone else evidence)


def ground_storey(mesh, lod):
    top = COURSES[2]
    porch = hole(-PORCH, PORCH, 0, PORCH_TOP)
    for face in (south(0), north(-LENGTH)):
        solid(mesh, face, -HALF, HALF, 0, top, WALL, STONE, [porch], top, lod=lod, cap=False)
        e = MEASURED if face.n[2] > 0 else INFERRED
        for s in (1, -1):
            if not lod:
                joint_lines(mesh, face, NORTH_UP, NORTH_LEVEL, s, e)
            for a, b, y0, y1, d in NORTH_RAISED:
                raised(mesh, face, s * a, s * b, y0, y1, d, STONE if face.n[2] < 0 else BROWN if s > 0 else LIGHT, e)
            if face.n[2] > 0 and s < 0:         # the lowest stones left of the door are paler than those on the right
                for a, b, y0, y1 in ((PORCH + .02, 8.66, 0, 1.88), (8.68, HALF, 1.90, 4.14)):
                    face.quad(mesh, ((-b, y0, .004), (-a, y0, .004), (-a, y1, .004), (-b, y1, .004)), LIGHT, e)
            if face.n[2] > 0:                   # moulding on the beam
                face.box(mesh, *sorted((s * PORCH, s * HALF)), 5.44, 5.50, 0, .05, PALE, MEASURED)
                face.box(mesh, *sorted((s * PORCH, s * HALF)), 5.50, 5.58, 0, .09, PALE, MEASURED)
        if face.n[2] > 0:
            face.box(mesh, -PORCH, PORCH, 5.44, 5.50, 0, .05, PALE, MEASURED)
            face.box(mesh, -PORCH, PORCH, 5.50, 5.58, 0, .09, PALE, MEASURED)
    holes = [around(-z, WINDOW, SILL, COURSES[1]) for z in WINDOWS]
    for face, stands in ((east(HALF), top), (west(-HALF), EAST_STANDS)):
        solid(mesh, face, -LENGTH, 0, 0, top, WALL, STONE, holes, stands, lod=lod, cap=False)
        seen = face.n[0] > 0
        if seen and not lod:
            joint_lines(mesh, face, WEST_UP, WEST_LEVEL[:3], -1, MEASURED)
            edges = [10.93, *(z + s * WINDOW / 2 for z in WINDOWS for s in (-1, 1)), 36.5]
            joint_lines(mesh, face, [(z, 4.62, top) for z in (18.3, 21.1, 23.95, 26.85, 29.75, 32.7)] + [(z, 0, 1.89) for z in (26.5, 31.6)],
                        [(a, b, 4.62) for a, b in zip(edges[::2], edges[1::2])], -1, INFERRED)
        elif not lod:
            slabs(mesh, face, -LENGTH, 0, lod, holes)
        for a, b, y0, y1, d in WEST_RAISED:
            raised(mesh, face, -a, -b, y0, y1, d, BROWN if seen and y0 > 4.8 else LIGHT if seen and a == 6.18 else STONE, MEASURED if seen else INFERRED)
        # The panther fountain: a block of red and white mottled stone near the north end.
        face.box(mesh, -10.38, -8.29, .05, 1.86, 0, .03, RED, MEASURED)
        cat = carved(panther, (-.1, -.03, -.1), (2.6, 1.95, .7), (.03, .05)[lod], (2700 if face.n[0] > 0 else 1500, 350)[lod])
        put_animal(mesh, face, -10.36 + 2.42 - 2.42 * 3.05 / 2.6, .10, 2.42 * 3.05 / 2.6, cat, RED, MEASURED, mirror=True)
        if not lod:
            mottled(mesh, face, -10.36 + 2.42, .10, 2.42 / 2.6, cat)
        for a, b, y1, d0, d1 in ((-10.7, -7.6, .62, .95, 1.1), (-10.7, -10.55, .62, 0, .95), (-7.75, -7.6, .62, 0, .95), (-10.55, -7.75, .12, 0, .95)):
            face.box(mesh, a, b, 0, y1, d0, d1, PALE, INFERRED)
    for sx in (1, -1):                          # flat corner pilasters with their uncut capitals
        for z, sz in ((0, 1), (-LENGTH, -1)):
            e = INFERRED if (sx, sz) == (-1, -1) else MEASURED
            for split, (low, high, d, level) in enumerate(((0, 1.89, .03, MEASURED), (1.89, 4.14, .03, MEASURED), (4.14, 5.40, .20, e), (5.40, top, .04, MEASURED))):
                tone = STONE if (sx, sz) != (1, 1) else LIGHT if low == 0 and split == 0 else BROWN if low < 5 else STONE
                box(mesh, *sorted((sx * (HALF - .95), sx * (HALF + d))), low, high, *sorted((z - sz * .95, z + sz * d)), tone, level)
    for z in (COLUMN_Z, -LENGTH - COLUMN_Z):
        for x in (-PORCH, -COLUMN_X, COLUMN_X, PORCH):
            rough_column(mesh, x, z, 0, PORCH_TOP, RADIUS, lod, MEASURED)


def mottled(mesh, face, nose, y, k, cat):
    """Darker veins and patches in the stone of the panther, irregular; their places are a guess."""
    points, normals, faces = cat
    basis = np.array([-np.asarray(face.a, float), [0, 1.0, 0], np.asarray(face.n, float)])
    tri = points[faces]
    size = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) * (tri[:, :, 2].min(1) > .05)
    total = np.cumsum(size) / size.sum()
    for i in range(70):
        f = tri[np.searchsorted(total, (i + .5) * .618034 % 1)]
        c, n = f.mean(0), np.cross(f[1] - f[0], f[2] - f[0])
        n /= np.linalg.norm(n)
        a = np.cross(n, (.3, 1.0, .2))
        a /= np.linalg.norm(a)
        b = np.cross(n, a)
        r = .030 + .030 * (i * .37 % 1)
        ring = np.array([c, *(c + r * (1 + .35 * math.sin(3 * t + i)) * (a * 1.5 * math.cos(t) + b * .8 * math.sin(t)) for t in np.arange(8) * math.pi / 4)])
        for _ in range(3):                                  # down to the skin
            d = panther(ring)
            slope = np.stack([panther(ring + e) - panther(ring - e) for e in np.eye(3) * .004], -1) / .008
            ring = ring - np.clip(d, -.03, .03)[:, None] * slope
        if (slope @ n).min() < .7:
            continue
        world = np.asarray(face.o, float) + np.asarray(face.a, float) * nose + np.array([0, y, 0]) + (ring + n * .006) * k @ basis
        fan = [(0, m, m % 8 + 1) for m in range(1, 9)]
        fan = fan if np.linalg.det(basis) > 0 else [q[::-1] for q in fan]
        mesh.add(list(world), list(slope @ basis), fan, MOTTLE, HYPOTHETICAL)


def rough_column(mesh, x, z, y0, y1, r, lod, evidence):
    """The porch columns as they are: foot and capital were never carved."""
    q = r * .92
    mesh.lathe(x, z, [(y0, r * 1.42), (y0 + .07, r * 1.42), (y0 + .11, r * 1.34), (y0 + .30, r * 1.10), (y0 + .36, r * 1.03), (y0 + .50, r), (y0 + 1.8, r * .985), (y0 + 3.2, r * .95),
                      (y1 - .60, q), (y1 - .595, q * 1.07), (y1 - .54, q * 1.07), (y1 - .53, q * 1.0), (y1 - .30, q * 1.08), (y1 - .14, q * 1.26)], SHAFT, evidence, (24, 12)[lod])
    slab(mesh, (x, z), q * 1.22, q * 1.22, y1 - .14, y1, 0, SHAFT, evidence)


def halls(mesh, lod):
    """The porch halls on the north and south and the wall behind them."""
    top = GROUND_TOP
    back = [around(0, 1.40, .4, 3.3), around(-2.0, .90, 1.3, 3.3), around(2.0, .70, 1.3, 3.3)]
    solid(mesh, south(HALL), -HALF + WALL, HALF - WALL, 0, top, 1.02, UPPER, back, 4.6, lod=lod)
    blind = [around(u, .95, SILL, COURSES[1]) for u in (-2.3, 0, 2.3)]
    solid(mesh, north(SOUTH_HALL), -HALF + WALL, HALF - WALL, 0, top, .98, UPPER, blind, 4.6, lod=lod)
    for s in (1, -1):
        for z0, z1 in ((HALL, -WALL), (SOUTH_WALL, SOUTH_HALL)):
            face = west(s * INNER_X) if s > 0 else east(-INNER_X)
            door = [around((z0 + z1) / 2, 1.05, .0, 2.6)] if z1 == -WALL else []
            solid(mesh, face, z0, z1, 0, top, .9, UPPER, door, 4.6, lod=lod)
    for z0, z1 in ((HALL - .5, -.3), (-LENGTH + .3, SOUTH_HALL + .5)):
        mesh.quad((-HALF + .5, COURSES[2], z0), (HALF - .5, COURSES[2], z0), (HALF - .5, COURSES[2], z1), (-HALF + .5, COURSES[2], z1), UPPER, MEASURED if z1 > -1 else INFERRED)
    floor(mesh, -HALF + .3, HALF - .3, -LENGTH + .3, -.1, .02, PALE, INFERRED)
    # Stucco painted like masonry, yellow and red: pieces were found in the south hall; the pattern is a guess.
    if not lod:
        for face, u0, u1 in ((north(SOUTH_HALL), -INNER_X, INNER_X), (west(INNER_X), SOUTH_WALL, SOUTH_HALL), (east(-INNER_X), SOUTH_WALL, SOUTH_HALL)):
            for row in range(4):
                n = max(2, round((u1 - u0) / 1.1))
                edges = [u0, *(u0 + (u1 - u0) * (i + (.5 if row % 2 else 0)) / n for i in range(1, n)), u1]
                for i, (a, b) in enumerate(zip(edges, edges[1:])):
                    face.box(mesh, a + .015, b - .015, .06 + row * .48, .06 + row * .48 + .45, 0, .012, (OCHRE, PAINT)[(i + row) % 2], INFERRED)
    floor(mesh, -HALF + .5, HALF - .5, -LENGTH + .3, SOUTH_HALL + .5, GROUND_TOP, PALE, INFERRED)
    # Middle part: rooms in the core with corridors round them, seen through the windows.
    for face, u0, u1 in ((west(-5.0), -31.0, -11.4), (east(5.0), -31.0, -11.4), (north(-31.0), -5.0, 5.0), (south(-11.4), -5.0, 5.0)):
        solid(mesh, face, u0, u1, 0, top, .9, UPPER, (), 1.6, lod=lod)


def upper_storey(mesh, lod):
    out = .45
    round_about(mesh, COURSES[2], COURSES[2] + .13, .06, PALE, MEASURED)
    round_about(mesh, COURSES[2] + .13, COURSES[2] + .27, .12, PALE, MEASURED)
    round_about(mesh, COURSES[2] + .27, GROUND_TOP, out, PALE, MEASURED)
    if not lod:
        teeth(mesh, COURSES[2] + .13, COURSES[2] + .27, .30, .30, .15, MEASURED)
    small = lambda lo, hi, n: [around(u, (hi - lo) / n - .45, LIONS + .02, OPENINGS) for u in np.linspace(lo, hi, 2 * n + 1)[1::2]]
    high = lambda *spans: tuple(p for a, b, y in spans for p in ((a, y), (b, y)))
    corner = [*small(BLOCK, HALF - .6, 3), *small(-HALF + .6, -BLOCK, 3)]
    loggia = hole(-PORCH, PORCH, *LOGGIA)
    e = .01
    front = high((-HALF, -BLOCK, LIONS), (-BLOCK + e, BLOCK - e, GROUND_TOP), (BLOCK, HALF, LIONS))
    solid(mesh, south(0), -HALF, HALF, GROUND_TOP, CORNICE, .80, UPPER, [*corner, loggia], front, lod=lod, cap=False)
    solid(mesh, north(-LENGTH), -HALF, HALF, GROUND_TOP, CORNICE, .80, UPPER, [*corner, *small(-BLOCK, BLOCK, 4)], LIONS, lod=lod, cap=False)
    middle = small(-LENGTH + 6.9, -6.9, 12)
    ends = [*small(-6.3, -.6, 3), *small(-LENGTH + .6, -LENGTH + 6.3, 3)]
    for m in middle:
        m['evidence'] = HYPOTHETICAL
    # On both long sides the lioness near the north end and the corner stones are in place.
    # West: the lioness' slab from 3.70 to 6.78 m and at the corner only the end of the north slab (photographs); east: three slabs in a row.
    west_side = high((-LENGTH, -31.2, LIONS), (-31.2 + e, -6.78 - e, GROUND_TOP), (-6.78, -3.70, LIONS), (-3.70 + e, -.8 - e, GROUND_TOP), (-.8, 0, LIONS))
    east_side = high((-LENGTH, -LENGTH + 3.2, LIONS), (-LENGTH + 3.2 + e, -6.30 - e, GROUND_TOP), (-6.30, 0, LIONS))
    for face, stands in ((east(HALF), west_side), (west(-HALF), east_side)):
        solid(mesh, face, -LENGTH, 0, GROUND_TOP, CORNICE, .80, UPPER, [*middle, *ends], stands, HYPOTHETICAL, lod=lod, cap=False)
    # Small columns against the posts between the openings.
    def posts(face, holes, evidence):
        edges = sorted({round(h['a'] - .225, 3) for h in holes} | {round(h['b'] + .225, 3) for h in holes})
        for u in edges:
            p = np.asarray(face.o, float) + np.asarray(face.a, float) * u + np.asarray(face.n, float) * .02
            mesh.lathe(p[0], p[2], [(LIONS, .17), (LIONS + .12, .17), (LIONS + .16, .13), (OPENINGS - .24, .115), (OPENINGS - .1, .17)], PALE, evidence, (8, 6)[lod])
            slab(mesh, (p[0], p[2]), .18, .18, OPENINGS - .1, OPENINGS + .01, 0, PALE, evidence)
    posts(south(0), corner, INFERRED)
    # South front: whole on the west block and in the middle; on the east block only stumps and one broken shaft are left.
    posts(north(-LENGTH), [*corner[:3], *small(-BLOCK, BLOCK, 4)], MEASURED)
    posts(north(-LENGTH), corner[3:], INFERRED)
    for face in (east(HALF), west(-HALF)):
        posts(face, ends[:3], INFERRED)
        posts(face, ends[3:], MEASURED if face.n[0] > 0 else INFERRED)
        posts(face, middle, HYPOTHETICAL)
    round_about(mesh, OPENINGS + .02, OPENINGS + .22, .08, PALE, INFERRED, gap=PORCH)
    round_about(mesh, OPENINGS + .22, LEDGE, .24, PALE, INFERRED, gap=PORCH)
    round_about(mesh, FRIEZE - .10, FRIEZE, .08, PALE, INFERRED)
    round_about(mesh, CORNICE, CORNICE + .12, .16, PALE, HYPOTHETICAL)
    round_about(mesh, CORNICE + .12, TOP, .40, PALE, HYPOTHETICAL)
    if not lod:                                 # grooved blocks of the upper frieze
        for d in (-.13, .13):
            for u in np.arange(-HALF + .45, HALF - .3, .92):
                for z0, z1 in ((-.02, .05), (-LENGTH - .05, -LENGTH + .02)):
                    box(mesh, u + d - .10, u + d + .10, FRIEZE, CORNICE, z0, z1, PALE, INFERRED)
            for z in np.arange(-LENGTH + .45, -.3, .92):
                for s in (1, -1):
                    box(mesh, s * (HALF - .02), s * (HALF + .05), FRIEZE, CORNICE, z + d - .10, z + d + .10, PALE, INFERRED)
    for x in (-PORCH, -COLUMN_X, COLUMN_X, PORCH):
        column(mesh, x, COLUMN_Z, *LOGGIA, .30, lod, PALE, INFERRED, base=.30, capital=.62)
    door = [around(0, 1.3, GROUND_TOP, 9.0, evidence=HYPOTHETICAL)]
    solid(mesh, south(HALL), -HALF + .8, HALF - .8, GROUND_TOP, CORNICE, .8, UPPER, door, None, HYPOTHETICAL, lod=lod, cap=False)
    for s in (1, -1):
        solid(mesh, west(s * INNER_X) if s > 0 else east(-INNER_X), HALL, -.8, GROUND_TOP, CORNICE, .5, UPPER, (), None, HYPOTHETICAL, lod=lod, cap=False, ends=True)
    floor(mesh, -HALF + .5, HALF - .5, HALL, -.5, GROUND_TOP + .02, PALE, INFERRED)
    # Flat roof behind a low edge, with a low gable over each corner room.
    floor(mesh, -HALF - .3, HALF + .3, -LENGTH - .3, .3, TOP - .05, PALE, HYPOTHETICAL)
    mesh.quad((-HALF + .5, CORNICE - .02, HALL), (HALF - .5, CORNICE - .02, HALL), (HALF - .5, CORNICE - .02, -.4), (-HALF + .5, CORNICE - .02, -.4), UPPER, HYPOTHETICAL)
    n0, n1, b0 = SOUTH_HALL + .98, HALL - 1.02, BLOCK - .3
    for x0, x1, z0, z1 in ((HALF + .02, HALF + .4, n0, n1), (-HALF - .4, -HALF - .02, n0, n1), (-b0, b0, .02, .4), (-b0, b0, -LENGTH - .4, -LENGTH - .02)):
        box(mesh, x0, x1, TOP - .06, TOP + .2, z0, z1, PALE, HYPOTHETICAL)
    for s in (1, -1):
        a, b = sorted((s * (HALF + .4), s * (BLOCK - .3)))
        m, up = (a + b) / 2, .75
        for z0, z1 in ((HALL - 1.02, .4), (-LENGTH - .4, SOUTH_HALL + .98)):
            mesh.quad((a, TOP, z1), (m, TOP + up, z1), (m, TOP + up, z0), (a, TOP, z0), PALE, HYPOTHETICAL)
            mesh.quad((m, TOP + up, z1), (b, TOP, z1), (b, TOP, z0), (m, TOP + up, z0), PALE, HYPOTHETICAL)
            mesh.triangle((a, TOP, z1), (b, TOP, z1), (m, TOP + up, z1), UPPER, HYPOTHETICAL)
            mesh.triangle((b, TOP, z0), (a, TOP, z0), (m, TOP + up, z0), UPPER, HYPOTHETICAL)


def animals(mesh, lod):
    """On every face of a corner block two animals. The lion at the corner shares his head with the one round the corner; behind him
    walks a lioness with a cub. Her model is the one on the west wall, the only animal that kept its head. Of the corner heads
    only rough lumps are left: these are drawn as found, and the lion's head round them as inferred. Eagles sit at the upper corners."""
    y = GROUND_TOP + .01
    n, s, r, l = south(0), north(-LENGTH), east(HALF), west(-HALF)      # north and south front, right and left side
    cell = (.035, .06)[lod]
    body = carved(lion_body, (-.2, -.03, -.1), (3.1, 2.0, .95), cell, (850, 200)[lod])
    best = carved(lioness, (-.1, -.03, -.1), (3.1, 2.15, .95), (.03, .06)[lod], (3600, 700)[lod])     # the one that is there
    lady = carved(lioness, (-.1, -.03, -.1), (3.1, 2.15, .95), (.03, .06)[lod], (1700, 330)[lod])
    face_only = lambda c: (c[:, 0] < .86) & (c[:, 1] > 1.18 + .55 * np.clip(c[:, 0] - .5, 0, 1))
    worn = carved(worn_body, (-.2, -.03, -.1), (3.1, 2.0, .95), cell, (640, 170)[lod])

    def corner_lion(face, u, evidence, mirror):
        """The whole body is rebuilt; where one was found, the worn relief that is left of it lies inside."""
        put_animal(mesh, face, u, y, 3.0, body, PALE, INFERRED, mirror=mirror)
        if evidence == MEASURED:
            put_animal(mesh, face, u, y, 3.0, worn, STONE, MEASURED, mirror=mirror)

    for face in (n, s):
        for side in (1, -1):
            at = lambda u0, u1: min(side * u0, side * u1)
            corner_lion(face, at(HALF - 3.0, HALF), MEASURED, side > 0)
            put_animal(mesh, face, at(BLOCK + .02, BLOCK + 3.0), y, 2.98, lady, PALE, INFERRED, mirror=side < 0)
    for face in (r, l):
        corner_lion(face, -3.0, INFERRED if face is r else MEASURED, True)
        put_animal(mesh, face, -6.77 if face is r else -6.27, y + .06, 3.05, best if face is r else lady, PALE, MEASURED, mirror=True, apart=None if face is r else (face_only, INFERRED, PALE))
        corner_lion(face, -LENGTH, MEASURED if face is r else INFERRED, False)
        put_animal(mesh, face, -LENGTH + 4.4, y, 3.05, lady, PALE, INFERRED)
    mask = carved(corner_head, (-1.15, -1.2, -1.15), (1.15, 1.1, 1.0), (.036, .07)[lod], (2700, 500)[lod])
    for sx in (1, -1):
        for z, sz in ((0, 1), (-LENGTH, -1)):
            corner = np.array([sx * HALF, 0, z])
            f = np.array([sx, -.10, sz]) / math.sqrt(2.01)
            right = np.cross((0, 1.0, 0), f) / np.linalg.norm(np.cross((0, 1.0, 0), f))
            basis = np.array([right, np.cross(f, right), f])
            points, normals, faces = mask
            world = corner + (sx * .20, y + 1.52, sz * .20) + points @ basis
            free = ((world - corner) * (sx, 0, sz))[:, [0, 2]].max(1) > -.05                # not inside the wall
            part = faces[free[faces].any(1)]
            used, back = np.unique(part, return_inverse=True)
            mesh.add(world[used], normals[used] @ basis, back.reshape(-1, 3), PALE, INFERRED)
            if sx > 0:                                      # the two west corners: the lump that is left of the head
                points, normals, faces = carved(high_lump if sz > 0 else worn_head, (-1.3, -.1, -1.3), (.9, 2.9, .7), (.045, .1)[lod], (1200, 200)[lod])
                turn = np.array([[1, 0, 0], [0, 1, 0], [0, 0, sz]])
                part = faces[(points[faces][:, :, [0, 2]].max((1, 2)) > -.03)]
                used, back = np.unique(part if sz > 0 else part[:, ::-1], return_inverse=True)
                mesh.add(points[used] @ turn + corner + (0, GROUND_TOP - .01, 0), normals[used] @ turn, back.reshape(-1, 3), STONE, MEASURED)
    bird = carved(eagle, (-.05, -.03, -.1), (1.75, 1.5, .6), (.03, .06)[lod], (520, 120)[lod])
    k = 1.42 * 3.05 / 1.7
    for face in (n, s):
        for a, b in ((BLOCK, HALF), (-HALF, -BLOCK)):
            for u in (a + .02, b - 1.44):
                put_animal(mesh, face, u, LEDGE - .02, k, bird, PALE, INFERRED)
    for face in (r, l):
        for u in (-1.44, -LENGTH + .02):
            put_animal(mesh, face, u, LEDGE - .02, k, bird, PALE, INFERRED)


def chest_core(p):
    q = p + .03 * np.stack([np.sin(9 * p[..., 1]), np.sin(11 * p[..., 0]), np.sin(8 * p[..., 1] + 6 * p[..., 0])], -1)
    return limb(q, (1.04, 1.21, .13, .37), (.80, 1.25, .18, .42), (.58, 1.24, .10, .27))


def corner_head(p):
    return head(p / .56) * .56


def worn_head(p):
    """What is left of the head at a west corner. x: west, y: up from the cornice, z: along the wall, away from the building."""
    x, y, z = np.moveaxis(p, -1, 0)
    q = p + .05 * np.stack([np.sin(7 * y + 3 * z) + .6 * np.sin(17 * z + 9 * y), np.sin(8 * x + 5 * z) + .6 * np.sin(19 * x - 7 * y), np.sin(6 * y + 9 * x) + .6 * np.sin(15 * y + 13 * x)], -1)
    slab_ = np.max(np.abs(q - (-.40, .60, -.36)) - (.44, .62, .42), -1)
    return melt(.18, ball(q, (-.10, 1.44, -.26), (.62, .66, .62)), ball(q, (-.25, 1.62, -.40), (.55, .52, .55)), slab_)


def high_lump(p):
    """The same at the north-west corner, where the rock stands higher: its outline follows the photograph the model is matched to."""
    x, y, z = np.moveaxis(p, -1, 0)
    q = p + .05 * np.stack([np.sin(7 * y + 3 * z) + np.sin(17 * z + 9 * y), np.sin(8 * x + 5 * z) + np.sin(19 * x - 7 * y), np.sin(6 * y + 9 * x) + np.sin(15 * y + 13 * x)], -1)
    slab_ = np.max(np.abs(q - (-.48, .62, -.36)) - (.50, .66, .42), -1)
    return melt(.18, ball(q, (.00, 1.48, -.26), (.66, .76, .68)), ball(q, (-.20, 1.92, -.40), (.58, .68, .60)), slab_)


def eagle(p):
    """Eagle seen from the front with open wings."""
    q = np.concatenate([np.abs(p[..., :1] - .85), p[..., 1:]], -1)
    b = melt(.08, ball(q, (0, .74, .12), (.21, .38, .20)), ball(q, (0, 1.14, .18), (.115, .13, .125)), limb(p, (.90, 1.15, .26, .055), (.99, 1.11, .30, .028)))
    b = melt(.05, b, limb(q, (.12, .98, .10, .10), (.42, 1.22, .10, .085), (.62, 1.12, .10, .07)))
    b = melt(.025, b, *(limb(q, (.16 + .092 * i, 1.00 + .035 * i - .025 * max(0, i - 3) ** 2, .08, .062), (.20 + .108 * i, .44 + .045 * i, .05, .040)) for i in range(6)))
    b = melt(.03, b, *(limb(q, (.04 * i, .46, .09, .06), (.085 * i, .12, .06, .05)) for i in range(3)), limb(q, (.13, .45, .16, .075), (.15, .16, .18, .05)), ball(q, (.15, .08, .20), (.075, .05, .09)))
    return b


def build(lod):
    mesh = Mesh()
    ground_storey(mesh, lod)
    halls(mesh, lod)
    upper_storey(mesh, lod)
    animals(mesh, lod)
    skirt(mesh, -HALF, HALF, -LENGTH, 0, STONE)
    platform = (-22.85, 22.85, -LENGTH / 2 - 32.75, -LENGTH / 2 + 32.75)
    # Foot of the walls, a step that stands out: seen at the north-west corner.
    for d, low, high in ((.32, -.5, -.24), (.03, -.24, .0)):
        box(mesh, 3.9, HALF + d, low, high, -.3, d, STONE, MEASURED)
        box(mesh, HALF - .3, HALF + d, low, high, -7.5, -.3, STONE, MEASURED)
        box(mesh, -HALF - d, -3.9, low, high, -.3, d, STONE, INFERRED)          # the other sides: the same, not seen
        box(mesh, HALF - .3, HALF + d, low, high, -LENGTH - d, -7.5, STONE, INFERRED)
        box(mesh, -HALF - d, -HALF + .3, low, high, -LENGTH - d, -.3, STONE, INFERRED)
        box(mesh, -HALF + .3, HALF - .3, low, high, -LENGTH - d, -LENGTH + .3, STONE, INFERRED)
    ground(mesh, (-HALF, HALF, -LENGTH, 0), platform, -.03, EARTH)
    ground(mesh, platform, (-44, 44, -62, 24), -.55, WATER)
    return finish(mesh, lod, ROUGHNESS, limit=(1.7, 4))


def check(v, n, c, f):
    real = v[c[:, 3] == MEASURED]
    assert abs(real[:, 1].max() - OPENINGS) < .3
    for x in (-COLUMN_X, COLUMN_X):
        shaft = real[(np.hypot(real[:, 0] - x, real[:, 2] - COLUMN_Z) < .47) & (real[:, 1] > .02) & (real[:, 1] < 4.9)]
        assert abs((shaft[:, 0].max() + shaft[:, 0].min()) / 2 - x) < .01
    assert abs(v[c[:, 3] >= HYPOTHETICAL][:, 1].max() - TOP - .75) < .02


if __name__ == '__main__':
    save(OUT, build, check, 'Qasr al-Abd, Iraq al-Amir', Path(__file__).name)
