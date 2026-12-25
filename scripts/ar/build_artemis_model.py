#!/usr/bin/env python3
"""Builds the AR reconstruction of the Temple of Artemis, Jerash.

Writes assets/ar/jerash-artemis/model.json and model.bin. The geometry is a
simplified, procedural reconstruction built from published dimensions and
on-site photographs (2026-12-25). Every uncertain choice is listed under
"assumptions" in model.json and is shown to visitors in the app.

Coordinates: metres, +y up. The origin is the centre of the bottom step of the
temple's front (east) staircase, at courtyard ground level. +z points out of
the temple toward a visitor standing in the courtyard (east); +x points to the
visitor's right (north) when facing the temple.

Binary layout (little endian): for each part, vertices as 9 float32
(px py pz nx ny nz r g b), then indices as uint16. Each part has < 65536
vertices, so the same buffers work with SceneKit and OpenGL ES 2.
"""

from __future__ import annotations

import json
import math
import random
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "ar" / "jerash-artemis"

random.seed(150)  # Dedication year; any fixed seed keeps output reproducible.

# --- Published dimensions (see SOURCES) -------------------------------------
PODIUM_H = 4.3          # "a little more than 4 m high"
PODIUM_W = 22.0         # podium 22-23 x 40 m
PODIUM_L = 40.0
COLUMN_H = 13.2         # 13.20 m
COLUMN_D = 1.5          # about 1.5 m lower diameter
SPACING = 3.7           # derived: 6 x 11 colonnade fitted to the podium
STAIR_D = 4.9           # derived: 14 risers of ~0.31 m
ENTAB_H = 3.1           # derived: about a quarter of the column height

XS = [-9.25 + SPACING * i for i in range(6)]
ROW0_Z = -STAIR_D - 1.75
def row_z(i: int) -> float:
    return ROW0_Z - SPACING * i

PODIUM_Z0 = -STAIR_D
PODIUM_Z1 = -STAIR_D - PODIUM_L
TOP = PODIUM_H                       # stylobate level
COL_TOP = TOP + COLUMN_H             # 17.5 m
ROOF_Y = COL_TOP + ENTAB_H           # 20.6 m

CELLA_X = 6.6       # outer face of cella side walls
WALL_T = 1.3
DOOR_WALL_Z = -17.0
ANTA_END_Z = -13.4
BACK_WALL_Z = -41.4
BACK_T = 1.5

STONE = (0.80, 0.65, 0.47)
STONE_LOST = (0.86, 0.74, 0.58)
STONE_PLANNED = (0.93, 0.89, 0.80)
STONE_COURT = (0.83, 0.71, 0.55)


class Mesh:
    def __init__(self) -> None:
        self.v: list[tuple[float, ...]] = []
        self.i: list[int] = []

    def add(self, verts, tris):
        base = len(self.v)
        self.v.extend(verts)
        self.i.extend(base + t for t in tris)

    def quad(self, a, b, c, d, color):
        n = _normal(a, b, c)
        self.add([(*p, *n, *color) for p in (a, b, c, d)], [0, 1, 2, 0, 2, 3])


def _normal(a, b, c):
    ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    l = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
    return nx / l, ny / l, nz / l


def tint(color, amount=0.05):
    k = 1 + random.uniform(-amount, amount)
    return tuple(min(1.0, c * k) for c in color)


def shade(color, y):
    """Darkens stone slightly near the ground, a cheap ambient-occlusion cue."""
    k = 0.82 + 0.18 * min(1.0, max(0.0, y / 3.0))
    return tuple(c * k for c in color)


def box(m: Mesh, x0, x1, y0, y1, z0, z1, color, skip=()):
    x0, x1 = min(x0, x1), max(x0, x1)
    y0, y1 = min(y0, y1), max(y0, y1)
    z0, z1 = min(z0, z1), max(z0, z1)
    c = tint(color)
    lo, hi = shade(c, y0), shade(c, y1)
    faces = {
        "top": ((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0), hi),
        "bottom": ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), lo),
        "front": ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), None),
        "back": ((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0), None),
        "left": ((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0), None),
        "right": ((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1), None),
    }
    for name, (a, b, cc, d, col) in faces.items():
        if name in skip:
            continue
        if col is not None:
            m.quad(a, b, cc, d, col)
        else:
            n = _normal(a, b, cc)
            verts = [(*p, *n, *(lo if p[1] == y0 else hi)) for p in (a, b, cc, d)]
            m.add(verts, [0, 1, 2, 0, 2, 3])


def lathe(m: Mesh, cx, cz, profile, color, seg=28, joints=()):
    """Revolves (radius, y) points around a vertical axis with smooth normals."""
    rows = len(profile)
    verts = []
    for j, (r, y) in enumerate(profile):
        # Slope of the profile gives the outward normal's vertical component.
        r0, y0 = profile[max(j - 1, 0)]
        r1, y1 = profile[min(j + 1, rows - 1)]
        dr, dy = r1 - r0, y1 - y0
        ln = math.hypot(dr, dy) or 1.0
        ny, nr = -dr / ln, dy / ln
        col = shade(color, y)
        if any(abs(y - jy) < 0.03 for jy in joints):
            col = tuple(c * 0.93 for c in col)
        for k in range(seg + 1):
            a = 2 * math.pi * k / seg
            ca, sa = math.cos(a), math.sin(a)
            verts.append((cx + r * ca, y, cz + r * sa, nr * ca, ny, nr * sa, *col))
    tris = []
    w = seg + 1
    for j in range(rows - 1):
        for k in range(seg):
            a, b = j * w + k, j * w + k + 1
            c, d = (j + 1) * w + k + 1, (j + 1) * w + k
            tris += [a, c, b, a, d, c]
    m.add(verts, tris)
    # Cap the top.
    r, y = profile[-1]
    if r > 0:
        centre = len(m.v)
        cap = [(cx, y, cz, 0, 1, 0, *shade(color, y))]
        cap += [(cx + r * math.cos(2 * math.pi * k / seg), y,
                 cz + r * math.sin(2 * math.pi * k / seg), 0, 1, 0, *shade(color, y))
                for k in range(seg + 1)]
        m.v.extend(cap)
        for k in range(seg):
            m.i += [centre, centre + 2 + k, centre + 1 + k]


def column(m: Mesh, cx, cz, base_y, color, height=COLUMN_H, seg=28, detail=True):
    s = height / COLUMN_H
    rb = COLUMN_D / 2 * s
    box(m, cx - 0.95 * s, cx + 0.95 * s, base_y, base_y + 0.35 * s,
        cz - 0.95 * s, cz + 0.95 * s, color)
    y = base_y + 0.35 * s
    base = [(0.93, 0), (0.95, .08), (0.93, .2), (0.82, .27), (0.80, .34),
            (0.84, .40), (0.86, .46), (0.80, .53)]
    shaft_top = base_y + 11.4 * s
    prof = [(r * s, y + dy * s) for r, dy in base]
    drums = []
    y_shaft0 = prof[-1][1]
    steps = 12
    for k in range(steps + 1):
        t = k / steps
        bulge = 0.012 * math.sin(math.pi * min(1.0, t * 1.5))
        r = (rb * (1 - 0.15 * t) + bulge * s)
        prof.append((r, y_shaft0 + (shaft_top - y_shaft0) * t))
    if detail:
        drum = 1.45 * s
        jy = y_shaft0 + drum
        while jy < shaft_top - 0.3:
            drums.append(jy)
            jy += drum
        # Add rows exactly at the joints so they can be darkened.
        prof = sorted(set(prof + [(_r_at(prof, j), j) for j in drums]), key=lambda p: p[1])
    prof += [(0.70 * s, shaft_top), (0.70 * s, shaft_top + 0.15 * s), (0.64 * s, shaft_top + 0.16 * s)]
    lathe(m, cx, cz, prof, color, seg, joints=drums)
    capital(m, cx, cz, shaft_top + 0.15 * s, s, color, detail)


def _r_at(prof, y):
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        if y0 <= y <= y1 and y1 > y0:
            return r0 + (r1 - r0) * (y - y0) / (y1 - y0)
    return prof[-1][0]


def capital(m: Mesh, cx, cz, y0, s, color, detail):
    h = 1.65 * s
    bell = [(0.64 * s, y0), (0.66 * s, y0 + h * .3), (0.72 * s, y0 + h * .7),
            (0.84 * s, y0 + h * .86), (0.84 * s, y0 + h * .86)]
    lathe(m, cx, cz, bell, color, 20 if detail else 12)
    leaves = 8 if detail else 4
    for ring, (hh, out, rot) in enumerate(((0.38, 0.22, 0.0), (0.62, 0.30, math.pi / leaves))):
        for k in range(leaves):
            a = rot + 2 * math.pi * k / leaves
            _leaf(m, cx, cz, y0, h * hh, 0.64 * s, out * s, a, 0.36 * s, color)
    # Corner volutes and the concave-sided abacus, simplified to blocks.
    ay = y0 + h * 0.86
    for dx, dz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        vx, vz = cx + dx * 0.78 * s, cz + dz * 0.78 * s
        box(m, vx - 0.16 * s, vx + 0.16 * s, ay - 0.30 * s, ay, vz - 0.16 * s, vz + 0.16 * s, color)
    box(m, cx - 1.02 * s, cx + 1.02 * s, ay, y0 + h, cz - 1.02 * s, cz + 1.02 * s, color)


def _leaf(m: Mesh, cx, cz, y0, height, r0, out, a, width, color):
    """A curled acanthus leaf: a bent strip that leans out and curls at the tip."""
    ca, sa = math.cos(a), math.sin(a)
    px, pz = -sa, ca
    rows = 5
    verts, tris = [], []
    for j in range(rows):
        t = j / (rows - 1)
        r = r0 + out * t * t
        y = y0 + height * t - (0.06 * height if j == rows - 1 else 0)
        w = width * (0.55 + 0.45 * math.sin(math.pi * min(t * 1.2, 1)))
        n = (ca * (1 - t * .6), 0.4 + t * .4, sa * (1 - t * .6))
        ln = math.sqrt(sum(c * c for c in n))
        n = tuple(c / ln for c in n)
        col = tuple(c * (0.9 + 0.1 * t) for c in color)
        for side in (-1, 1):
            verts.append((cx + ca * r + px * w * side / 2, y,
                          cz + sa * r + pz * w * side / 2, *n, *col))
    for j in range(rows - 1):
        a0, b0, a1, b1 = 2 * j, 2 * j + 1, 2 * j + 2, 2 * j + 3
        tris += [a0, b0, b1, a0, b1, a1, a0, b1, b0, a0, a1, b1]  # two-sided
    m.add(verts, tris)


def entablature(m: Mesh, x0, x1, z0, z1, color, y=COL_TOP):
    box(m, x0, x1, y, y + 0.55, z0, z1, color)
    box(m, x0 - 0.05, x1 + 0.05, y + 0.55, y + 1.1, z0 - 0.05, z1 + 0.05, color)
    box(m, x0 + 0.08, x1 - 0.08, y + 1.1, y + 2.1, z0 + 0.08, z1 - 0.08, color)
    box(m, x0 - 0.35, x1 + 0.35, y + 2.1, y + 2.5, z0 - 0.35, z1 + 0.35, color)
    box(m, x0 - 0.6, x1 + 0.6, y + 2.5, y + ENTAB_H, z0 - 0.6, z1 + 0.6, color)


def wall_run(today: Mesh, lost: Mesh, axis, fixed0, fixed1, a0, a1, base, full,
             today_lo, today_hi, openings=()):
    """A wall in 1.2 m slices. Each slice stands to a ragged height today; the
    rest of it, up to full height, goes in the lost layer."""
    n = max(1, round(abs(a1 - a0) / 1.2))
    for k in range(n):
        s0 = a0 + (a1 - a0) * k / n
        s1 = a0 + (a1 - a0) * (k + 1) / n
        mid = (s0 + s1) / 2
        h = base + random.uniform(today_lo, today_hi)
        cut = next(((lo, hi) for (c0, c1, lo, hi) in openings if c0 <= mid <= c1), None)
        spans = [(base, h)] if cut is None else [(base, cut[0]), (cut[1], h)]
        lost_spans = [(h, full)] if cut is None or cut[1] <= h else [(max(h, cut[1]), full)]
        for target, ranges in ((today, spans), (lost, lost_spans)):
            for y0, y1 in ranges:
                if y1 - y0 < 0.05:
                    continue
                if axis == "z":
                    box(target, fixed0, fixed1, y0, y1, s0, s1, STONE if target is today else STONE_LOST)
                else:
                    box(target, s0, s1, y0, y1, fixed0, fixed1, STONE if target is today else STONE_LOST)


def build():
    L = {name: Mesh() for name in ("today", "restored", "planned", "sanctuary", "guide")}
    today, lost, planned, court = L["today"], L["restored"], L["planned"], L["sanctuary"]

    # Podium: base course, die and crowning cornice (photos 314-316).
    hw = PODIUM_W / 2
    box(today, -hw - 0.35, hw + 0.35, 0, 0.55, PODIUM_Z1 - 0.35, PODIUM_Z0 + 0.35, STONE)
    box(today, -hw, hw, 0.55, PODIUM_H - 0.5, PODIUM_Z1, PODIUM_Z0, STONE)
    box(today, -hw - 0.3, hw + 0.3, PODIUM_H - 0.5, PODIUM_H, PODIUM_Z1 - 0.3, PODIUM_Z0 + 0.3, STONE)

    # Monumental front staircase, lost (a narrow modern stair stands today).
    risers = 14
    for k in range(risers):
        z0 = -STAIR_D * k / risers
        box(lost, -10.0, 10.0, 0, PODIUM_H * (k + 1) / risers, z0 - STAIR_D / risers, z0, STONE_LOST,
            skip=("back",) if k < risers - 1 else ())

    # Columns: 6 across the front, two flank columns on each side behind them,
    # and two between the cella's antae: 12 erected, 11 standing.
    built = [(x, row_z(0)) for x in XS]
    built += [(x, row_z(r)) for r in (1, 2) for x in (XS[0], XS[-1])]
    built += [(XS[2], row_z(2)), (XS[3], row_z(2))]
    missing = (XS[3], row_z(2))
    for (x, z) in built:
        column(lost if (x, z) == missing else today, x, z, TOP, STONE_LOST if (x, z) == missing else STONE)
    # A base without its shaft marks the missing column today (photo 299).
    box(today, missing[0] - 0.95, missing[0] + 0.95, TOP, TOP + 0.35, missing[1] - 0.95, missing[1] + 0.95, STONE)

    # Planned peristyle that was never built: the rest of the 6 x 11 ring.
    ring = [(x, row_z(0)) for x in XS] + [(x, row_z(10)) for x in XS]
    ring += [(x, row_z(r)) for r in range(1, 10) for x in (XS[0], XS[-1])]
    for (x, z) in ring:
        if (x, z) not in built:
            column(planned, x, z, TOP, STONE_PLANNED, seg=20)

    # Cella walls: standing to two-thirds of the column height (photos 303-315).
    door = (-2.4, 2.4, TOP, TOP + 8.6)
    for side in (-1, 1):
        x_out, x_in = side * CELLA_X, side * (CELLA_X - WALL_T)
        wall_run(today, lost, "z", min(x_out, x_in), max(x_out, x_in),
                 ANTA_END_Z, BACK_WALL_Z, TOP, COL_TOP, 7.5, 10.5)
    wall_run(today, lost, "x", DOOR_WALL_Z - WALL_T, DOOR_WALL_Z,
             -CELLA_X + WALL_T, CELLA_X - WALL_T, TOP, COL_TOP, 6.5, 9.5,
             openings=[(door[0], door[1], door[2], door[3])])
    wall_run(today, lost, "x", BACK_WALL_Z, BACK_WALL_Z + BACK_T,
             -CELLA_X + WALL_T, CELLA_X - WALL_T, TOP, COL_TOP, 9.0, 11.0)
    # Door frame (its cornice was later removed, so the cornice is lost).
    for dx in (door[0] - 0.5, door[1]):
        box(today, dx, dx + 0.5, TOP, door[3], DOOR_WALL_Z, DOOR_WALL_Z + 0.25, STONE)
    box(lost, door[0] - 0.9, door[1] + 0.9, door[3], door[3] + 0.9, DOOR_WALL_Z, DOOR_WALL_Z + 0.6, STONE_LOST)
    # Thalamos: raised platform and arched niche for the cult statue.
    nz = BACK_WALL_Z + BACK_T
    box(today, -3.4, 3.4, TOP, TOP + 1.6, nz, nz + 3.6, STONE)
    for k in range(13):
        a0, a1 = math.pi * k / 13, math.pi * (k + 1) / 13
        r, cy = 3.2, TOP + 1.6 + 4.2
        x0, y0 = r * math.cos(a0), cy + r * math.sin(a0)
        x1, y1 = r * math.cos(a1), cy + r * math.sin(a1)
        box(today, min(x0, x1) - 0.25, max(x0, x1) + 0.25, min(y0, y1) - 0.25, max(y0, y1) + 0.25,
            nz, nz + 0.35, STONE)
    for dx in (-3.2, 2.85):
        box(today, dx - 0.25, dx + 0.6, TOP + 1.6, TOP + 5.8, nz, nz + 0.35, STONE)
    # Statue of the goddess, lost (form is interpretive).
    lathe(lost, 0, nz + 1.8, [(0.9, TOP + 1.6), (0.75, TOP + 3.5), (0.55, TOP + 5.6),
                              (0.35, TOP + 6.0), (0.3, TOP + 6.5), (0.0, TOP + 6.8)],
          (0.93, 0.92, 0.88), 16)

    # Entablature and flat terrace roof as built: over the porch and the cella.
    front_z, porch_back = row_z(0) + 1.0, row_z(2) - 1.0
    entablature(lost, XS[0] - 1.0, XS[-1] + 1.0, porch_back, front_z, STONE_LOST)
    entablature(lost, -CELLA_X, CELLA_X, BACK_WALL_Z, porch_back, STONE_LOST)
    box(lost, XS[0] - 1.0, XS[-1] + 1.0, ROOF_Y - 0.1, ROOF_Y + 0.35, porch_back, front_z, STONE_LOST)
    box(lost, -CELLA_X, CELLA_X, ROOF_Y - 0.1, ROOF_Y + 0.35, BACK_WALL_Z, porch_back, STONE_LOST)
    # Planned: entablature over the side and back colonnades.
    for side in (-1, 1):
        x = XS[0] if side < 0 else XS[-1]
        entablature(planned, x - 1.0, x + 1.0, row_z(10) - 1.0, porch_back, STONE_PLANNED)
    entablature(planned, XS[0] - 1.0, XS[-1] + 1.0, row_z(10) - 1.0, row_z(10) + 1.0, STONE_PLANNED)

    # Altar: 12 m square, 18 m in front of the steps, north of the axis.
    ax, az = 6.0, 18.0 + 6.0
    box(lost, ax - 6, ax + 6, 0, 0.5, az - 6, az + 6, STONE_LOST)
    box(lost, ax - 5.6, ax + 5.6, 0.5, 2.2, az - 5.6, az + 5.6, STONE_LOST)
    box(lost, ax - 5.9, ax + 5.9, 2.2, 2.6, az - 5.9, az + 5.9, STONE_LOST)
    for k in range(4):
        box(lost, ax - 3, ax + 3, 0, 0.5 + 0.5 * k, az + 6 + 2.0 - 0.5 * k, az + 6 + 2.5 - 0.5 * k, STONE_LOST)

    # Sanctuary court (temenos) with colonnades, about 162 x 123 m (approximate).
    t_len, t_w = 162.0, 123.0
    tz0 = (PODIUM_Z0 + PODIUM_Z1) / 2 + t_len / 2
    tz1 = tz0 - t_len
    tx = t_w / 2
    depth, ch = 6.0, 8.5
    for side in (-1, 1):
        cx = side * (tx - depth)
        for k in range(36):
            z = tz0 - 2.25 - 4.5 * k
            column(court, cx, z, 0.4, STONE_COURT, height=ch, seg=12, detail=False)
        box(court, side * tx - side * 0.8, side * tx, 0, ch + 1.5, tz1, tz0, STONE_COURT)
        box(court, min(cx, side * tx) - 0.6, max(cx, side * tx), ch + 0.4, ch + 1.3, tz1, tz0, STONE_COURT)
    for zz, gap in ((tz0 - depth, 11.0), (tz1 + depth, 0.0)):
        for k in range(26):
            x = -tx + 2.37 + 4.73 * k
            if abs(x) < gap:
                continue
            column(court, x, zz, 0.4, STONE_COURT, height=ch, seg=12, detail=False)
        wall_z = tz0 if zz > 0 else tz1
        for x0, x1 in ((-tx, -gap), (gap, tx)) if gap else ((-tx, tx),):
            box(court, x0, x1, 0, ch + 1.5, wall_z - 0.4, wall_z + 0.4, STONE_COURT)
            box(court, x0, x1, ch + 0.4, ch + 1.3, min(zz, wall_z), max(zz, wall_z), STONE_COURT)

    # Guide: a stylised robed figure, 1.8 m tall, beside the stairs.
    gx, gz = -12.5, 3.0
    robe, skin, sash = (0.94, 0.92, 0.86), (0.72, 0.52, 0.38), (0.62, 0.20, 0.16)
    lathe(L["guide"], gx, gz, [(0.32, 0), (0.30, 0.4), (0.24, 1.0), (0.21, 1.35),
                               (0.17, 1.45), (0.08, 1.5)], robe, 16)
    lathe(L["guide"], gx, gz, [(0.0, 1.48), (0.09, 1.52), (0.12, 1.62), (0.11, 1.72),
                               (0.06, 1.79), (0.0, 1.81)], skin, 12)
    box(L["guide"], gx - 0.23, gx + 0.23, 1.0, 1.08, gz - 0.23, gz + 0.23, sash)
    box(L["guide"], gx - 0.36, gx - 0.24, 0.85, 1.38, gz - 0.07, gz + 0.07, robe)
    box(L["guide"], gx + 0.24, gx + 0.36, 1.10, 1.38, gz - 0.07, gz + 0.07, robe)
    box(L["guide"], gx + 0.30, gx + 0.38, 1.30, 1.65, gz + 0.05, gz + 0.35, robe)  # raised arm
    return L


LABELS = [
    ("porch-columns", (XS[0], COL_TOP + 1.0, row_z(0)),
     "Porch columns", "أعمدة الرواق",
     "Twelve Corinthian columns about 13 m tall were raised in the porch. Eleven still stand.",
     "أقيم في الرواق اثنا عشر عمودًا كورنثيًا يبلغ ارتفاع كل منها نحو ثلاثة عشر مترًا، ولا يزال أحد عشر منها قائمًا.",
     "today"),
    ("capital", (XS[2], COL_TOP + 0.3, row_z(0) + 1.2),
     "Corinthian capital", "تاج كورنثي",
     "The capitals are well preserved and bear the signature of Hygeinos, the contractor who carved the columns.",
     "التيجان محفوظة جيدًا وتحمل توقيع هيجينوس، المتعهد الذي نحت الأعمدة.",
     "today"),
    ("missing-column", (XS[3], TOP + 2.0, row_z(2)),
     "The missing column", "العمود المفقود",
     "Only its base remains. Which position it held is approximated in this model.",
     "لم يبق منه إلا قاعدته. موضعه في هذا النموذج تقريبي.",
     "restored"),
    ("podium", (PODIUM_W / 2 + 0.4, 2.5, -24.0),
     "Podium", "المنصة",
     "The temple stands on a podium a little more than 4 m high, built over vaulted chambers.",
     "يقوم المعبد على منصة يزيد ارتفاعها قليلًا على أربعة أمتار، بُنيت فوق غرف مقببة.",
     "today"),
    ("cella", (CELLA_X + 0.3, TOP + 9.0, -30.0),
     "Cella", "قدس المعبد",
     "The inner hall. Its walls were once clad in coloured marble. An earthquake in the 12th or 13th century brought down their upper half.",
     "القاعة الداخلية. كانت جدرانها مكسوة بالرخام الملون، وأسقط زلزال في القرن الثاني عشر أو الثالث عشر نصفها العلوي.",
     "today"),
    ("thalamos", (0.0, TOP + 9.6, BACK_WALL_Z + BACK_T + 0.5),
     "Thalamos", "مقام التمثال",
     "An arched niche at the back of the cella held the statue of the goddess.",
     "كان التجويف المقوس في صدر القاعة يضم تمثال الإلهة.",
     "today"),
    ("door", (0.0, TOP + 9.8, DOOR_WALL_Z + 0.6),
     "Great doorway", "البوابة الكبرى",
     "The doorway's cornice was later taken down and replaced with plain jambs.",
     "أُزيل إفريز البوابة لاحقًا واستُبدل بدعامات بسيطة.",
     "restored"),
    ("planned-ring", (XS[-1], COL_TOP + 1.0, row_z(6)),
     "Planned colonnade", "الرواق المخطط",
     "The plan called for 32 columns around the temple, but the temple was never finished. These columns were never built.",
     "نصّ التصميم على اثنين وثلاثين عمودًا حول المعبد، لكن المعبد لم يكتمل، ولم تُبنَ هذه الأعمدة قط.",
     "planned"),
    ("altar", (6.0, 3.4, 24.0),
     "Altar", "المذبح",
     "A square altar, 12 m on each side, stood 18 m in front of the temple steps, north of the temple's axis.",
     "كان المذبح مربعًا طول ضلعه اثنا عشر مترًا، ويقع على بعد ثمانية عشر مترًا أمام درج المعبد، إلى الشمال من محوره.",
     "restored"),
    ("temenos", (-40.0, 10.5, 30.0),
     "Sacred courtyard", "الساحة المقدسة",
     "The temple stood in a courtyard of about 162 by 123 m, framed by colonnades.",
     "قام المعبد في ساحة مساحتها نحو 162 في 123 مترًا، تحيط بها الأروقة.",
     "sanctuary"),
]

GUIDE_SCRIPT = {
    "en": [
        "Welcome to the Temple of Artemis, the heart of ancient Gerasa. Artemis was the city's patron goddess. Her sanctuary was dedicated around AD 150 and was probably completed about thirty years later.",
        "You are standing in her sacred courtyard, about 162 by 123 metres, once framed by colonnades. In front of the steps stood a great square altar, 12 metres on each side.",
        "The temple rises on a podium a little more than four metres high, built over vaulted chambers. Twelve Corinthian columns, each about thirteen metres tall, were raised in its porch. Eleven still stand. Their capitals carry the signature of Hygeinos, the contractor who carved them.",
        "The plan called for thirty-two columns all around the temple, but the temple was never finished. In this reconstruction, the columns that were planned but never built appear in a pale tone.",
        "Inside, the walls of the cella were once clad in coloured marble, and an arched niche at the back held the statue of the goddess. An earthquake in the twelfth or thirteenth century brought down the upper half of the walls. Slide the control to compare the temple today with how it may have looked.",
    ],
    "ar": [
        "أهلًا بك في معبد أرتميس، قلب مدينة جراسا القديمة. كانت أرتميس الإلهة الحامية للمدينة، وقد كُرّس معبدها نحو عام 150 للميلاد، واكتمل على الأرجح بعد ذلك بنحو ثلاثين عامًا.",
        "أنت تقف الآن في ساحتها المقدسة التي تبلغ مساحتها نحو 162 في 123 مترًا، وكانت تحيط بها الأروقة. وأمام الدرج كان يقوم مذبح مربع كبير، طول ضلعه اثنا عشر مترًا.",
        "يرتفع المعبد على منصة يزيد ارتفاعها قليلًا على أربعة أمتار، بُنيت فوق غرف مقببة. وأقيم في رواقه اثنا عشر عمودًا كورنثيًا، يبلغ ارتفاع كل منها نحو ثلاثة عشر مترًا، ولا يزال أحد عشر منها قائمًا. وتحمل تيجانها توقيع هيجينوس، المتعهد الذي نحتها.",
        "نصّ التصميم على اثنين وثلاثين عمودًا حول المعبد، لكن المعبد لم يكتمل قط. وفي هذه المحاكاة، تظهر الأعمدة التي خُطط لها ولم تُبنَ بلون باهت.",
        "في الداخل، كانت جدران القاعة مكسوة بالرخام الملون، وكان التجويف المقوس في صدرها يضم تمثال الإلهة. وأسقط زلزال في القرن الثاني عشر أو الثالث عشر النصف العلوي من الجدران. حرّك المؤشر لتقارن المعبد اليوم بما ربما كان عليه في الماضي.",
    ],
}

SOURCES = [
    {"title": "Temple of Artemis, Jerash (Wikipedia)", "url": "https://en.wikipedia.org/wiki/Temple_of_Artemis,_Jerash",
     "used_for": "6 x 11 design, 11 standing columns 13.20 m high, Hygeinos signature, marble cladding, thalamos niche, flat terrace roof, altar 12 m square 18 m in front of the steps and north of the axis, earthquake damage, never finished"},
    {"title": "The Sanctuary of Artemis, Gerasa (universes.art)", "url": "https://universes.art/en/art-destinations/jordan/jerash/artemis-sanctuary",
     "used_for": "podium a little more than 4 m high, about 23 x 40 m; 12 of 32 planned columns erected"},
    {"title": "Temple of Artemis (Archnet)", "url": "https://www.archnet.org/sites/14885",
     "used_for": "peristyle of 11 by 6 columns; temple on a high platform with vaults; precinct about 160 x 120 m"},
    {"title": "Temple of Artemis (Column of Jerash project, CUNY)", "url": "https://columnofjerash.commons.gc.cuny.edu/temple-of-artemis/",
     "used_for": "dedicated around AD 150/1, probably completed in AD 180; temenos 162 x 123 m"},
    {"title": "Temple of Artemis (Jordan News)", "url": "https://www.jordannews.jo/Section-121/Travel/Temple-of-Artemis-One-of-the-world-s-largest-still-standing-temples-5580",
     "used_for": "column diameter about 1.5 m"},
    {"title": "TouRathi site photographs, 2026-12-25", "url": "",
     "used_for": "unfluted drum shafts, Attic bases on plinths, podium mouldings, standing wall heights, thalamos arch, doorway frame, empty column base"},
]

ASSUMPTIONS = [
    {"en": "Porch layout: 6 columns across the front, 2 flank columns on each side behind them, and 2 between the antae (6 + 4 + 2 = 12). Sources describe the porch differently; check against a published plan.",
     "ar": "ترتيب الرواق: ستة أعمدة في الواجهة، وعمودان على كل جانب خلفها، وعمودان بين الدعامتين (6 + 4 + 2 = 12). تختلف المصادر في وصف الرواق، لذا يجب مطابقته مع مخطط منشور."},
    {"en": "The position of the missing 12th column is approximated.",
     "ar": "موضع العمود الثاني عشر المفقود تقريبي."},
    {"en": "Column spacing (3.7 m), stair depth, cella size, entablature height and door size are derived from the overall dimensions, not measured.",
     "ar": "المسافة بين الأعمدة (3.7 م) وعمق الدرج وحجم القاعة وارتفاع السطح العلوي وحجم البوابة مستنتجة من الأبعاد العامة وليست مقيسة."},
    {"en": "Today's wall heights are estimated from photographs and vary in a simplified, random pattern.",
     "ar": "ارتفاعات الجدران الحالية مقدّرة من الصور وتتفاوت بنمط مبسّط."},
    {"en": "The front staircase is shown across the full facade; today a narrow modern stair stands there.",
     "ar": "يظهر الدرج الأمامي بعرض الواجهة كاملة، أما اليوم فيوجد مكانه درج حديث ضيق."},
    {"en": "The statue's form is interpretive.",
     "ar": "شكل التمثال تخيلي."},
    {"en": "The sanctuary court's orientation, column count per side (36 and 26), column height (8.5 m) and wall are approximate.",
     "ar": "اتجاه الساحة المقدسة وعدد أعمدة كل جانب (36 و26) وارتفاع الأعمدة (8.5 م) والجدار تقريبية."},
]


def main() -> None:
    layers = build()
    OUT.mkdir(parents=True, exist_ok=True)
    blob = bytearray()
    parts = []
    for layer, mesh in layers.items():
        _orient(mesh)
        for chunk_v, chunk_i in _chunks(mesh):
            vo = len(blob)
            for v in chunk_v:
                blob += struct.pack("<9f", *v)
            io = len(blob)
            blob += struct.pack(f"<{len(chunk_i)}H", *chunk_i)
            while len(blob) % 4:
                blob += b"\0"
            parts.append({"layer": layer, "vertexOffset": vo, "vertexCount": len(chunk_v),
                          "indexOffset": io, "indexCount": len(chunk_i)})
    (OUT / "model.bin").write_bytes(bytes(blob))

    xs = [v[0] for m in layers.values() for v in m.v]
    ys = [v[1] for m in layers.values() for v in m.v]
    zs = [v[2] for m in layers.values() for v in m.v]
    temple = [v for k in ("today", "restored") for v in layers[k].v]
    meta = {
        "id": "jerash-artemis",
        "formatVersion": 1,
        "units": "metres",
        "vertexStride": 36,
        "vertexLayout": ["px", "py", "pz", "nx", "ny", "nz", "r", "g", "b"],
        "indexType": "uint16",
        "name": {"en": "Temple of Artemis", "ar": "معبد أرتميس"},
        "place": {"en": "Jerash", "ar": "جرش"},
        "period": {"en": "Roman Gerasa, 2nd century AD", "ar": "جراسا الرومانية، القرن الثاني للميلاد"},
        "origin": {
            "en": "Stand at the foot of the temple's front steps, in the middle, facing the columns. Tap the ground at your feet.",
            "ar": "قف عند أسفل درج المعبد الأمامي، في المنتصف، ووجهك نحو الأعمدة. ثم اضغط على الأرض عند قدميك.",
        },
        "viewpoint": {
            "en": "For the best view, walk back into the courtyard, staying a little to the left of the altar.",
            "ar": "للحصول على أفضل مشهد، عد إلى الخلف في الساحة، مع الابتعاد قليلًا إلى يسار المذبح.",
        },
        "bounds": {"min": [min(xs), min(ys), min(zs)], "max": [max(xs), max(ys), max(zs)]},
        "templeBounds": {"min": [min(v[0] for v in temple), 0.0, min(v[2] for v in temple)],
                         "max": [max(v[0] for v in temple), max(v[1] for v in temple), max(v[2] for v in temple)]},
        "tabletopScale": 0.01,
        "layers": [
            {"id": "today", "name": {"en": "Standing today", "ar": "القائم اليوم"}},
            {"id": "restored", "name": {"en": "Built, now lost", "ar": "بُني ثم فُقد"}},
            {"id": "planned", "name": {"en": "Planned, never built", "ar": "مخطط ولم يُبنَ"}},
            {"id": "sanctuary", "name": {"en": "Sacred courtyard (approximate)", "ar": "الساحة المقدسة (تقريبية)"}},
            {"id": "guide", "name": {"en": "Guide", "ar": "المرشد"}},
        ],
        "parts": parts,
        "labels": [{"id": i, "position": [round(c, 3) for c in p], "layer": layer,
                    "title": {"en": te, "ar": ta}, "detail": {"en": de, "ar": da}}
                   for (i, p, te, ta, de, da, layer) in LABELS],
        "guide": {"position": [-12.5, 0.0, 3.0], "height": 1.81, "script": GUIDE_SCRIPT},
        "sources": SOURCES,
        "assumptions": ASSUMPTIONS,
    }
    (OUT / "model.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {len(blob)/1e6:.2f} MB, {sum(p['vertexCount'] for p in parts)} vertices, "
          f"{sum(p['indexCount'] for p in parts)//3} triangles, {len(parts)} parts")


def _orient(mesh: Mesh) -> None:
    """Winds every triangle counter-clockwise around its vertex normals, so the
    phones can cull back faces. Duplicate back-facing leaf strips are dropped."""
    out, seen = [], set()
    for k in range(0, len(mesh.i), 3):
        a, b, c = mesh.i[k:k + 3]
        pa, pb, pc = mesh.v[a][:3], mesh.v[b][:3], mesh.v[c][:3]
        g = _cross_raw(pa, pb, pc)
        n = [mesh.v[a][3 + j] + mesh.v[b][3 + j] + mesh.v[c][3 + j] for j in range(3)]
        if sum(g[j] * n[j] for j in range(3)) < 0:
            b, c = c, b
        key = tuple(sorted((a, b, c)))
        if key in seen:
            continue
        seen.add(key)
        out += [a, b, c]
    mesh.i = out


def _cross_raw(a, b, c):
    ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    return uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx


def _chunks(mesh: Mesh, limit=65000):
    """Splits a mesh into pieces with fewer than 65536 vertices each."""
    tris = [mesh.i[k:k + 3] for k in range(0, len(mesh.i), 3)]
    verts, remap, idx = [], {}, []
    for t in tris:
        if len(verts) + 3 > limit:
            yield verts, idx
            verts, remap, idx = [], {}, []
        for vi in t:
            if vi not in remap:
                remap[vi] = len(verts)
                verts.append(mesh.v[vi])
            idx.append(remap[vi])
    if idx:
        yield verts, idx


if __name__ == "__main__":
    main()
