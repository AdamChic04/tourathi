#!/usr/bin/env python3
"""Builds the Temple of Artemis, Jerash, in Blender.

Run with Blender's Python module (pip install bpy) or inside Blender:

    python3 scripts/ar/build_artemis_blender.py            # build + bake + export
    python3 scripts/ar/build_artemis_blender.py --render   # also render app images
    python3 scripts/ar/build_artemis_blender.py --no-bake  # quick geometry check

Writes:
    ar_source/jerash-artemis.blend      editable Blender scene, one collection per layer
    ar_source/jerash-artemis.glb        preview copy for any glTF viewer
    assets/ar/jerash-artemis/model.*    the app's AR model (via export_ar_model.py)
    assets/images/ar/jerash-artemis-{today,rebuilt}.webp   with --render

Blender is Z-up. A point (x, up, z) in the app's coordinates is (x, -z, up) in
Blender, so the temple's front faces Blender's -Y and the front view shows the
facade.
"""

from __future__ import annotations

import math
import random
import sys
from pathlib import Path

import bpy  # noqa: I001  (bpy must load before bmesh and mathutils)
import bmesh
from mathutils import Matrix, Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import artemis_site as S  # noqa: E402
import export_ar_model  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = ROOT / "ar_source"
ASSET_DIR = ROOT / "assets" / "ar" / "jerash-artemis"

random.seed(150)

LAYERS = ("today", "restored", "planned", "sanctuary", "guide")
STONE = (0.80, 0.64, 0.45)
STONE_LOST = (0.85, 0.72, 0.55)
STONE_PLANNED = (0.93, 0.89, 0.80)
STONE_COURT = (0.82, 0.70, 0.53)
GAP = 0.012  # joint between ashlar blocks


def B(x, up, z):
    """App coordinates to Blender coordinates."""
    return Vector((x, -z, up))


# --------------------------------------------------------------------------
# Mesh building: one bmesh per layer, with a per-corner stone colour.
# --------------------------------------------------------------------------

class Layer:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.col = self.bm.loops.layers.float_color.new("Col")

    def face(self, verts, color, smooth=False, block_tint=None):
        """Adds a face from Blender-space points, wound counter-clockwise as seen
        from outside. The stone colour varies per block and with position."""
        vs = [self.bm.verts.new(p) for p in verts]
        try:
            f = self.bm.faces.new(vs)
        except ValueError:
            return None
        f.smooth = smooth
        tint = block_tint if block_tint is not None else 1.0
        for loop in f.loops:
            p = loop.vert.co
            n = noise.noise(p * 0.9) * 0.05 + noise.noise(p * 4.0) * 0.025
            k = tint * (1 + n)
            loop[self.col] = (color[0] * k, color[1] * k, color[2] * k, 1.0)
        return f

    def finish(self):
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=0.0005)
        mesh = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(mesh)
        self.bm.free()
        return mesh


def box(L: Layer, lo: Vector, hi: Vector, color, tint=None, smooth=False):
    """Axis-aligned box in Blender coordinates."""
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    t = tint if tint is not None else random.uniform(0.92, 1.06)
    v = [Vector(c) for c in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                             (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
    for idx in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        L.face([v[i] for i in idx], color, smooth, t)


def app_box(L, x0, x1, y0, y1, z0, z1, color, tint=None):
    """Box given in app coordinates (x, up, z)."""
    box(L, Vector((min(x0, x1), -max(z0, z1), min(y0, y1))),
        Vector((max(x0, x1), -min(z0, z1), max(y0, y1))), color, tint)


def hull(L: Layer, points, color, tint=None, smooth=False):
    """Convex solid through the given Blender-space points."""
    tmp = bmesh.new()
    for p in points:
        tmp.verts.new(p)
    bmesh.ops.convex_hull(tmp, input=tmp.verts)
    t = tint if tint is not None else random.uniform(0.93, 1.05)
    for f in tmp.faces:
        f.normal_update()
        L.face([v.co.copy() for v in f.verts], color, smooth, t)
    tmp.free()


def lathe(L: Layer, cx, cy, z0, profile, color, seg=32, smooth=True, cap_top=True, cap_bottom=False, tint=1.0):
    """Revolves (radius, height) points around a vertical axis at (cx, cy)."""
    rings = []
    for r, h in profile:
        rings.append([Vector((cx + r * math.cos(2 * math.pi * k / seg),
                              cy + r * math.sin(2 * math.pi * k / seg), z0 + h)) for k in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for k in range(seg):
            k1 = (k + 1) % seg
            L.face([a[k], a[k1], b[k1], b[k]], color, smooth, tint)
    if cap_top:
        L.face(rings[-1], color, False, tint)
    if cap_bottom:
        L.face(list(reversed(rings[0])), color, False, tint)


def offset_polygon(poly, d):
    """Mitred outward offset of a counter-clockwise polygon in the XY plane."""
    out = []
    n = len(poly)
    for i in range(n):
        p0, p1, p2 = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        e1, e2 = (p1 - p0).normalized(), (p2 - p1).normalized()
        n1, n2 = Vector((e1.y, -e1.x)), Vector((e2.y, -e2.x))
        m = n1 + n2
        out.append(p1 + m * (d / (1 + n1.dot(n2))))
    return out


def loft(L: Layer, poly, profile, color, z0=0.0, cap_top=False, closed=True, tint=1.0):
    """Sweeps a moulding profile of (outward offset, height) around a polygon."""
    poly = [Vector((p.x, p.y)) for p in poly]
    area = sum(poly[i].x * poly[(i + 1) % len(poly)].y - poly[(i + 1) % len(poly)].x * poly[i].y
               for i in range(len(poly)))
    if area < 0:
        poly.reverse()
    rings = [[Vector((p.x, p.y, z0 + h)) for p in offset_polygon(poly, d)] for d, h in profile]
    n = len(poly)
    for a, b in zip(rings, rings[1:]):
        for k in range(n if closed else n - 1):
            k1 = (k + 1) % n
            L.face([a[k], a[k1], b[k1], b[k]], color, False, tint)
    if cap_top:
        L.face(rings[-1], color, False, tint)


def tube(L: Layer, path, radius, color, sides=6, tint=1.0):
    """A round tube along a path, for volutes and stems."""
    frames = []
    t_prev = (path[1] - path[0]).normalized()
    nrm = t_prev.orthogonal().normalized()
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        axis = t_prev.cross(t)
        if axis.length > 1e-6:
            nrm = Matrix.Rotation(t_prev.angle(t), 3, axis.normalized()) @ nrm
        t_prev = t
        bnm = t.cross(nrm)
        r = radius(i / (len(path) - 1)) if callable(radius) else radius
        frames.append([p + (nrm * math.cos(2 * math.pi * k / sides) + bnm * math.sin(2 * math.pi * k / sides)) * r
                       for k in range(sides)])
    for a, b in zip(frames, frames[1:]):
        for k in range(sides):
            k1 = (k + 1) % sides
            L.face([a[k], a[k1], b[k1], b[k]], color, True, tint)


# --------------------------------------------------------------------------
# Corinthian column (photos 299-318: plain drums, Attic base on a plinth)
# --------------------------------------------------------------------------

def column(L: Layer, x, z, base_up, color, lod=0, height=S.COLUMN_H):
    """lod 0: full capital; 1: simplified (never-built ring); 2: courtyard."""
    s = height / S.COLUMN_H
    cx, cy, cz = x, -z, base_up
    seg = (32, 20, 10)[lod]
    tint = random.uniform(0.95, 1.04)
    box(L, Vector((cx - .95 * s, cy - .95 * s, cz)), Vector((cx + .95 * s, cy + .95 * s, cz + .35 * s)), color)
    prof = []
    # Attic base: torus, scotia, torus, then the shaft's apophyge.
    for r, h in ((.93, .35), (.95, .40), (.95, .47), (.92, .53), (.86, .56), (.84, .58), (.79, .62),
                 (.77, .66), (.80, .70), (.85, .72), (.87, .76), (.85, .80), (.80, .83), (.78, .88)):
        prof.append((r * s, h * s))
    shaft0, shaft1 = .95 * s, 11.4 * s
    rb, rt = S.COLUMN_D / 2 * s, .64 * s
    steps = (24, 10, 4)[lod]
    joints = []
    if lod == 0:
        j = shaft0 + 1.45 * s
        while j < shaft1 - .4:
            joints.append(j)
            j += 1.45 * s
    hs = sorted(set([shaft0 + (shaft1 - shaft0) * i / steps for i in range(steps + 1)] + joints))
    for h in hs:
        t = (h - shaft0) / (shaft1 - shaft0)
        r = rb + (rt - rb) * (t ** 1.4) + .012 * s * math.sin(math.pi * min(1, t * 1.6))
        if any(abs(h - jj) < 1e-6 for jj in joints):
            prof += [(r, h - .008), (r - .005, h), (r, h + .008)]
        else:
            prof.append((r, h))
    # Apophyge, astragal and the capital's bell.
    prof += [(.68 * s, shaft1 + .08 * s), (.70 * s, shaft1 + .1 * s), (.73 * s, shaft1 + .16 * s),
             (.70 * s, shaft1 + .22 * s), (.64 * s, shaft1 + .24 * s)]
    bell0 = shaft1 + .24 * s
    bell_h = 1.55 * s
    for i in range(1, 7 if lod < 2 else 3):
        t = i / (6 if lod < 2 else 2)
        prof.append(((.64 + .20 * t ** 1.8) * s, bell0 + bell_h * t))
    prof = [(r, h) for r, h in prof]
    lathe(L, cx, cy, cz, prof, color, seg, True, cap_top=True, tint=tint)
    top = cz + bell0 + bell_h
    abacus(L, cx, cy, top, s, color, lod, tint)
    if lod < 2:
        leaves(L, cx, cy, cz + bell0, bell_h, s, color, lod, tint)
    if lod == 0:
        volutes(L, cx, cy, cz + bell0, bell_h, s, color, tint)


def abacus(L, cx, cy, z, s, color, lod, tint):
    """Concave-sided abacus with a two-step moulding."""
    a, sag = 1.02 * s, .13 * s
    pts = []
    per = 8 if lod == 0 else 3
    corners = [(1, -1), (1, 1), (-1, 1), (-1, -1)]
    for i in range(4):
        (x0, y0), (x1, y1) = corners[i], corners[(i + 1) % 4]
        for k in range(per):
            t = k / per
            mx, my = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            inward = sag * math.sin(math.pi * t)
            nx, ny = (x0 + x1) / 2, (y0 + y1) / 2
            pts.append((mx * a - nx * inward, my * a - ny * inward))
    poly = [Vector((cx + px, cy + py)) for px, py in pts]
    # Counter-clockwise check.
    area = sum(poly[i].x * poly[(i + 1) % len(poly)].y - poly[(i + 1) % len(poly)].x * poly[i].y for i in range(len(poly)))
    if area < 0:
        poly.reverse()
    loft(L, poly, [(-.06 * s, 0), (0, .05 * s), (0, .12 * s), (.04 * s, .14 * s), (.04 * s, .26 * s)], color,
         z0=z - .26 * s, cap_top=True, tint=tint)
    if lod == 0:
        for ang in (0, 90, 180, 270):
            r = math.radians(ang)
            fx, fy = cx + math.cos(r) * (a - sag + .05 * s), cy + math.sin(r) * (a - sag + .05 * s)
            hull(L, [Vector((fx + dx * .09 * s, fy + dy * .09 * s, z - .2 * s + dz * .09 * s))
                     for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1) if abs(dx) + abs(dy) + abs(dz) == 1],
                 color, tint, smooth=True)


def leaves(L, cx, cy, z0, h, s, color, lod, tint):
    """Two tiers of curled acanthus leaves, each a thin two-sided sheet."""
    rows, cols = (8, 7) if lod == 0 else (3, 3)
    for tier, (count, rot, height, out) in enumerate(((8, 0.0, .40, .16), (8, math.pi / 8, .68, .22))):
        for k in range(count):
            a = rot + 2 * math.pi * k / count
            d = Vector((math.cos(a), math.sin(a), 0))
            side = Vector((-d.y, d.x, 0))
            grid = []
            for j in range(rows):
                t = j / (rows - 1)
                bell_r = (.64 + .2 * (t * height) ** 1.8) * s
                curl = t ** 5
                r = bell_r + .02 * s + out * s * t ** 2 + .16 * s * curl
                up = z0 + h * height * (t - .22 * curl)
                lobes = 1 + (.12 * abs(math.sin(t * math.pi * 3.5)) if lod == 0 else 0)
                w = .29 * s * (.55 + .45 * math.sin(math.pi * min(1, t * 1.1))) * lobes * (1 - .6 * t ** 4)
                row = []
                for i in range(cols):
                    u = i / (cols - 1) * 2 - 1
                    # A groove down the midrib, edges turned slightly outward.
                    cup = -.025 * s * (1 - abs(u)) * (1 - t) + .04 * s * u * u * t
                    row.append(Vector((cx, cy, up)) + d * (r + cup) + side * (w * u))
                grid.append(row)
            for j in range(rows - 1):
                for i in range(cols - 1):
                    q = [grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]]
                    L.face(q, color, True, tint * (.96 + .04 * j / rows))
                    back = [p - d * .025 * s for p in reversed(q)]
                    L.face(back, color, True, tint * .9)


def volutes(L, cx, cy, z0, h, s, color, tint):
    """Corner volutes and inner helices curling up under the abacus."""
    top = z0 + h
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        d = Vector((math.cos(a), math.sin(a), 0))
        path = []
        for i in range(30):
            t = i / 29
            if t < .55:
                u = t / .55
                r = (.62 + .42 * u) * s
                up = z0 + h * (.6 + .3 * u)
                path.append(Vector((cx, cy, up)) + d * r)
            else:
                u = (t - .55) / .45
                ang = u * 2.6 * math.pi
                rad = .13 * s * (1 - .7 * u)
                centre = Vector((cx, cy, top - .3 * s)) + d * (1.03 * s)
                path.append(centre + d * (math.sin(ang) * rad) + Vector((0, 0, math.cos(ang) * rad)))
        tube(L, path, lambda t: .075 * s * (1 - .45 * t), color, 7, tint)
        # Two smaller helices toward the middle of each face.
        for sgn in (-1, 1):
            b = a + sgn * math.pi / 4 * .55
            e = Vector((math.cos(b), math.sin(b), 0))
            hp = []
            for i in range(16):
                t = i / 15
                if t < .6:
                    u = t / .6
                    hp.append(Vector((cx, cy, z0 + h * (.6 + .3 * u))) + e * (.62 + .3 * u) * s)
                else:
                    u = (t - .6) / .4
                    ang = u * 2 * math.pi
                    centre = Vector((cx, cy, top - .25 * s)) + e * .92 * s
                    hp.append(centre + e * math.sin(ang) * .07 * s + Vector((0, 0, math.cos(ang) * .07 * s)))
            tube(L, hp, .045 * s, color, 6, tint)


# --------------------------------------------------------------------------
# Masonry
# --------------------------------------------------------------------------

def ragged(seed, s, lo, hi):
    """A smooth, irregular ruin height along a wall."""
    v = noise.noise(Vector((s * .18, seed, 0.5))) * .6 + noise.noise(Vector((s * .6, seed * 2, 1.5))) * .4
    return lo + (hi - lo) * min(1, max(0, .5 + v))


def wall(today: Layer, lost: Layer, axis, a0, a1, t0, t1, base, full, lo, hi, seed,
         openings=(), course=.62, length=1.25):
    """Ashlar wall of full-thickness blocks in staggered courses. Blocks whose
    top is under today's ragged height stand today; the rest are lost.
    axis 'z': runs along the app's z, thickness across x (t0..t1)."""
    y = base
    row = 0
    while y < full - 1e-6:
        top = min(full, y + course)
        d = 1 if a1 > a0 else -1
        edges = [a0]
        s = a0 + (length / 2 if row % 2 else length) * d
        while (a1 - s) * d > .3:
            edges.append(s)
            s += length * d
        edges.append(a1)
        for e0, e1 in zip(edges, edges[1:]):
            mid = (e0 + e1) / 2
            if any(o0 <= mid <= o1 and y < oh for o0, o1, oh in openings):
                continue
            target = today if top <= base + ragged(seed, mid, lo, hi) else lost
            color = STONE if target is today else STONE_LOST
            g = GAP / 2
            if axis == "z":
                app_box(target, t0, t1, y + g, top - g, e0 + g * (1 if e1 > e0 else -1), e1 - g * (1 if e1 > e0 else -1), color)
            else:
                app_box(target, e0 + g * (1 if e1 > e0 else -1), e1 - g * (1 if e1 > e0 else -1), y + g, top - g, t0, t1, color)
        y = top
        row += 1


def podium(L: Layer):
    hw = S.PODIUM_W / 2
    poly = [Vector(p) for p in ((-hw, -S.PODIUM_Z0), (hw, -S.PODIUM_Z0), (hw, -S.PODIUM_Z1), (-hw, -S.PODIUM_Z1))]
    base = [(.42, 0), (.42, .30), (.36, .34), (.30, .42), (.26, .48), (.12, .54), (.05, .60), (0, .66)]
    loft(L, poly, base, STONE)
    crown = [(0, 3.55), (.05, 3.62), (.13, 3.70), (.21, 3.80), (.26, 3.90), (.30, 3.95), (.30, 4.10),
             (.36, 4.14), (.36, S.PODIUM_H)]
    loft(L, poly, crown, STONE, cap_top=True)
    # Die of the podium: ashlar courses, a hair proud of the mouldings.
    for side, (a0, a1, t0, t1, ax) in enumerate((
            (-hw, hw, S.PODIUM_Z0, S.PODIUM_Z0 - .5, "x"),
            (-hw, hw, S.PODIUM_Z1 + .5, S.PODIUM_Z1, "x"),
            (S.PODIUM_Z0 - .5, S.PODIUM_Z1 + .5, -hw, -hw + .5, "z"),
            (S.PODIUM_Z0 - .5, S.PODIUM_Z1 + .5, hw - .5, hw, "z"))):
        wall(L, L, ax, a0, a1, t0, t1, .66, 3.55, 99, 99, side + 10, course=.58, length=1.45)


def entablature(L: Layer, poly, color, closed=True, base=S.COL_TOP, roof=True):
    """Architrave with three fasciae, frieze, and a cornice with dentils."""
    prof = [(-.05, 0), (-.05, .32), (0, .34), (0, .66), (.05, .68), (.05, 1.0), (.1, 1.05), (.1, 1.1),
            (0, 1.12), (0, 2.08), (.12, 2.12), (.2, 2.22), (.5, 2.3), (.55, 2.55), (.62, 2.62), (.66, 2.85),
            (.6, 2.95), (.6, S.ENTAB_H)]
    loft(L, poly, prof, color, z0=base, cap_top=roof, closed=closed)


def thalamos(L: Layer):
    """The statue's raised platform and arched niche (photos 303, 308)."""
    nz = S.BACK_WALL_Z + S.BACK_T
    app_box(L, -3.4, 3.4, S.TOP, S.TOP + 1.6, nz, nz + 3.6, STONE)
    for k in range(3):
        app_box(L, -2.0, 2.0, S.TOP, S.TOP + .5 * (k + 1), nz + 3.6 + .4 * (2 - k), nz + 4.0 + .4 * (2 - k), STONE)
    for (r_in, r_out, cy, n) in ((3.0, 3.6, S.TOP + 5.8, 15), (4.2, 4.8, S.TOP + 6.9, 17)):
        for k in range(n):
            a0, a1 = math.pi * k / n, math.pi * (k + 1) / n
            pts = []
            for a in (a0 + .004, a1 - .004):
                for r in (r_in, r_out):
                    for dz in (0, .45):
                        pts.append(B(r * math.cos(a), cy + r * math.sin(a), nz + dz))
            hull(L, pts, STONE)
    for dx in (-3.6, 3.0):
        app_box(L, dx, dx + .6, S.TOP + 1.6, S.TOP + 5.8, nz, nz + .45, STONE)


def door_frame(today: Layer, lost: Layer):
    """Moulded frame of the great door; its cornice was later removed."""
    x0, x1, top = -S.DOOR_HALF_W, S.DOOR_HALF_W, S.TOP + S.DOOR_H
    z = S.DOOR_WALL_Z
    for k, (w, d) in enumerate(((.7, .18), (.45, .3), (.2, .4))):
        e = .01 * k
        app_box(today, x0 - w, x0 - e, S.TOP, top + w - e, z, z + d, STONE, tint=1.0 - .03 * k)
        app_box(today, x1 + e, x1 + w, S.TOP, top + w - e, z, z + d, STONE, tint=1.0 - .03 * k)
        app_box(today, x0 - w + e, x1 + w - e, top + e, top + w - e, z, z + d, STONE, tint=1.0 - .03 * k)
    app_box(lost, x0 - 1.1, x1 + 1.1, top + .7, top + 1.0, z, z + .7, STONE_LOST)
    app_box(lost, x0 - 1.3, x1 + 1.3, top + 1.0, top + 1.5, z, z + .95, STONE_LOST)


def statue(L: Layer):
    nz = S.BACK_WALL_Z + S.BACK_T + 1.8
    lathe(L, 0, -nz, S.TOP + 1.6, [(.95, 0), (.9, .3), (.72, 1.6), (.62, 2.8), (.55, 3.6), (.62, 3.9),
                                     (.45, 4.2), (.2, 4.35), (.22, 4.6), (.26, 4.85), (.22, 5.05), (.0, 5.15)],
          (.93, .91, .87), 24)


def altar(L: Layer):
    ax, az, side = S.ALTAR_X, S.ALTAR_Z, S.ALTAR_SIDE
    h = side / 2
    poly = [Vector((ax - h, -(az + h))), Vector((ax + h, -(az + h))), Vector((ax + h, -(az - h))), Vector((ax - h, -(az - h)))]
    loft(L, poly, [(.3, 0), (.3, .4), (.15, .55), (0, .6)], STONE_LOST)
    wall(L, L, "x", ax - h, ax + h, az + h, az + h - .4, .6, 2.1, 99, 99, 41, course=.5, length=1.2)
    wall(L, L, "x", ax - h, ax + h, az - h + .4, az - h, .6, 2.1, 99, 99, 42, course=.5, length=1.2)
    wall(L, L, "z", az - h + .4, az + h - .4, ax - h, ax - h + .4, .6, 2.1, 99, 99, 43, course=.5, length=1.2)
    wall(L, L, "z", az - h + .4, az + h - .4, ax + h - .4, ax + h, .6, 2.1, 99, 99, 44, course=.5, length=1.2)
    loft(L, poly, [(0, 2.1), (.18, 2.2), (.25, 2.35), (.25, 2.6)], STONE_LOST, cap_top=True)
    for k in range(4):
        app_box(L, ax - 3, ax + 3, 0, .55 * (k + 1), az + h + .45 * (3 - k), az + h + .45 * (4 - k), STONE_LOST)


def sanctuary(L: Layer):
    """Approximate colonnades and enclosure wall of the sacred courtyard."""
    tz0 = (S.PODIUM_Z0 + S.PODIUM_Z1) / 2 + S.TEMENOS_LEN / 2
    tz1 = tz0 - S.TEMENOS_LEN
    tx = S.TEMENOS_W / 2
    depth, ch = 6.0, 8.5
    for sgn in (-1, 1):
        cx = sgn * (tx - depth)
        app_box(L, cx - 1, cx + 1, 0, .4, tz1 + depth, tz0 - depth, STONE_COURT)
        for k in range(36):
            column(L, cx, tz0 - 2.25 - 4.5 * k, .4, STONE_COURT, lod=2, height=ch)
        app_box(L, sgn * tx - (.8 if sgn > 0 else 0), sgn * tx + (0 if sgn > 0 else .8), 0, ch + 1.6, tz1, tz0, STONE_COURT)
        app_box(L, min(cx, sgn * tx) - .7, max(cx, sgn * tx) + .2, ch + .4, ch + 1.35, tz1, tz0, STONE_COURT)
    for zz, gap in ((tz0 - depth, 11.0), (tz1 + depth, 0.0)):
        wall_z = tz0 if zz > 0 else tz1
        for k in range(26):
            x = -tx + 2.37 + 4.73 * k
            if abs(x) >= gap:
                column(L, x, zz, .4, STONE_COURT, lod=2, height=ch)
        for x0, x1 in (((-tx + .8, -gap), (gap, tx - .8)) if gap else ((-tx + .8, tx - .8),)):
            app_box(L, x0, x1, 0, ch + 1.6, wall_z - .4, wall_z + .4, STONE_COURT)
            app_box(L, x0, x1, ch + .4, ch + 1.35, min(zz, wall_z) - .2, max(zz, wall_z) + .2, STONE_COURT)


def guide(L: Layer):
    gx, _, gz = S.GUIDE_POS
    cx, cy = gx, -gz
    robe, skin, sash = (.94, .92, .86), (.72, .52, .38), (.62, .20, .16)
    lathe(L, cx, cy, 0, [(.34, 0), (.33, .2), (.29, .6), (.25, 1.0), (.23, 1.25), (.24, 1.38), (.18, 1.45),
                         (.07, 1.5)], robe, 20)
    lathe(L, cx, cy, 1.0, [(.255, 0), (.255, .08)], sash, 20, cap_top=False)
    lathe(L, cx, cy, 1.47, [(.0, 0), (.07, .02), (.11, .1), (.12, .2), (.1, .28), (.05, .33), (.0, .34)], skin, 14)
    lathe(L, cx, cy, 1.62, [(.125, 0), (.13, .08), (.1, .16), (.0, .2)], (.25, .17, .12), 14)
    for sgn, lift in ((-1, 0), (1, .25)):
        p0 = Vector((cx + sgn * .27, cy, 1.36))
        p1 = p0 + Vector((sgn * .08, -.12 - lift * .4, -.3 + lift * 1.3))
        p2 = p1 + Vector((0, -.18, .02 + lift * .3))
        tube(L, [p0, (p0 + p1) / 2, p1, (p1 + p2) / 2, p2], .065, robe, 8)
    tube(L, [Vector((cx - .45, cy - .1, 0)), Vector((cx - .45, cy - .12, 1.0)), Vector((cx - .45, cy - .14, 1.9))],
         .025, (.42, .30, .2), 6)


# --------------------------------------------------------------------------
# Assembly
# --------------------------------------------------------------------------

def build():
    Ls = {name: Layer(name) for name in LAYERS}
    today, lost, planned = Ls["today"], Ls["restored"], Ls["planned"]
    podium(today)

    # Monumental front staircase (lost; a narrow modern stair stands today).
    risers = 14
    for k in range(risers):
        z0 = -S.STAIR_D * k / risers
        app_box(lost, -10, 10, 0, S.PODIUM_H * (k + 1) / risers, z0 - S.STAIR_D / risers, z0, STONE_LOST)
    for sgn in (-1, 1):
        app_box(lost, sgn * 10, sgn * 10.9, 0, S.PODIUM_H, -S.STAIR_D, 0, STONE_LOST)

    built = [(x, S.row_z(0)) for x in S.XS]
    built += [(x, S.row_z(r)) for r in (1, 2) for x in (S.XS[0], S.XS[-1])]
    built += [(S.XS[2], S.row_z(2)), (S.XS[3], S.row_z(2))]
    missing = (S.XS[3], S.row_z(2))
    for (x, z) in built:
        if (x, z) == missing:
            column(lost, x, z, S.TOP, STONE_LOST)
            app_box(today, x - .95, x + .95, S.TOP, S.TOP + .35, z - .95, z + .95, STONE)
        else:
            column(today, x, z, S.TOP, STONE)
    ring = [(x, S.row_z(0)) for x in S.XS] + [(x, S.row_z(10)) for x in S.XS]
    ring += [(x, S.row_z(r)) for r in range(1, 10) for x in (S.XS[0], S.XS[-1])]
    for (x, z) in ring:
        if (x, z) not in built:
            column(planned, x, z, S.TOP, STONE_PLANNED, lod=1)

    # Cella walls in ashlar, standing to two-thirds of the column height today.
    for sgn, seed in ((-1, 1), (1, 2)):
        xo, xi = sgn * S.CELLA_X, sgn * (S.CELLA_X - S.WALL_T)
        wall(today, lost, "z", S.ANTA_END_Z, S.BACK_WALL_Z, min(xo, xi), max(xo, xi), S.TOP, S.COL_TOP, 7.0, 11.0, seed)
    wall(today, lost, "x", -S.CELLA_X + S.WALL_T, S.CELLA_X - S.WALL_T, S.DOOR_WALL_Z, S.DOOR_WALL_Z - S.WALL_T,
         S.TOP, S.COL_TOP, 6.0, 10.0, 3, openings=[(-S.DOOR_HALF_W, S.DOOR_HALF_W, S.TOP + S.DOOR_H)])
    wall(today, lost, "x", -S.CELLA_X + S.WALL_T, S.CELLA_X - S.WALL_T, S.BACK_WALL_Z + S.BACK_T, S.BACK_WALL_Z,
         S.TOP, S.COL_TOP, 9.5, 11.5, 4)
    door_frame(today, lost)
    thalamos(today)
    statue(lost)

    # Entablature and flat terrace roof as built: over the porch and cella.
    front, porch_back = S.row_z(0) + 1.0, S.row_z(2) - 1.0
    x0, x1 = S.XS[0] - 1.0, S.XS[-1] + 1.0
    outline = [(x0, -front), (x1, -front), (x1, -porch_back), (S.CELLA_X, -porch_back),
               (S.CELLA_X, -S.BACK_WALL_Z), (-S.CELLA_X, -S.BACK_WALL_Z), (-S.CELLA_X, -porch_back), (x0, -porch_back)]
    entablature(lost, [Vector(p) for p in outline], STONE_LOST)
    # Planned: entablature over the side and back colonnades, and its roof.
    ring_outline = [(x0, -front), (x1, -front), (x1, -(S.row_z(10) - 1.0)), (x0, -(S.row_z(10) - 1.0))]
    side_beams = [
        [Vector((x1 - 2.0, -porch_back)), Vector((x1, -porch_back)), Vector((x1, -(S.row_z(10) - 1.0))),
         Vector((x1 - 2.0, -(S.row_z(10) - 1.0)))],
        [Vector((x0, -porch_back)), Vector((x0 + 2.0, -porch_back)), Vector((x0 + 2.0, -(S.row_z(10) - 1.0))),
         Vector((x0, -(S.row_z(10) - 1.0)))],
        [Vector((x0 + 2.0, -(S.row_z(10) + 1.0))), Vector((x1 - 2.0, -(S.row_z(10) + 1.0))),
         Vector((x1 - 2.0, -(S.row_z(10) - 1.0))), Vector((x0 + 2.0, -(S.row_z(10) - 1.0)))],
    ]
    del ring_outline
    for poly in side_beams:
        entablature(planned, poly, STONE_PLANNED)
    for sgn in (-1, 1):
        xa, xb = sorted((sgn * S.CELLA_X, sgn * (S.XS[-1] - 1.0)))
        app_box(planned, xa, xb, S.ROOF_Y - .3, S.ROOF_Y, S.row_z(10) + 1.0, porch_back, STONE_PLANNED)
    app_box(planned, -S.CELLA_X, S.CELLA_X, S.ROOF_Y - .3, S.ROOF_Y, S.row_z(10) + 1.0, S.BACK_WALL_Z, STONE_PLANNED)

    altar(lost)
    sanctuary(Ls["sanctuary"])
    guide(Ls["guide"])
    return Ls


def scene_from(Ls):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    objects = {}
    for name, L in Ls.items():
        coll = bpy.data.collections.new(name)
        scene.collection.children.link(coll)
        mesh = L.finish()
        mesh.color_attributes.active_color_name = "Col"
        obj = bpy.data.objects.new(f"artemis_{name}", mesh)
        coll.objects.link(obj)
        mat = stone_material(name)
        mesh.materials.append(mat)
        objects[name] = obj
    return objects


def stone_material(name):
    """Vertex-colour stone with a fine bump, for Blender renders and GLB."""
    mat = bpy.data.materials.new(f"stone_{name}")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "Col"
    # The app treats vertex colours as display colours; Cycles needs linear ones.
    gamma = nt.nodes.new("ShaderNodeGamma")
    gamma.inputs["Gamma"].default_value = 2.2
    nt.links.new(attr.outputs["Color"], gamma.inputs["Color"])
    nt.links.new(gamma.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = .9
    tex = nt.nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = 18.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = .25
    nt.links.new(tex.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def ground(name="render_ground", size=420):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=size / 2)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = (0, 20, -0.02)
    coll = bpy.data.collections.get("render_only") or bpy.data.collections.new("render_only")
    if coll.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(coll)
    coll.objects.link(obj)
    mat = bpy.data.materials.get("ground")
    if mat is not None:
        mesh.materials.append(mat)
        return obj
    mat = bpy.data.materials.new("ground")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tex = nt.nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = 0.6
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (.22, .15, .08, 1)
    ramp.color_ramp.elements[1].color = (.36, .26, .15, 1)
    nt.links.new(tex.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 1.0
    mesh.materials.append(mat)
    return obj


def bake_ao(objects):
    """Bakes ambient occlusion per corner and darkens the stone colour with it."""
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.render.bake.target = "VERTEX_COLORS"
    g = ground("bake_ground")
    scene.world = scene.world or bpy.data.worlds.new("bake_world")
    scene.world.light_settings.distance = 2.5
    occluders = {
        "today": {"today"},
        "restored": {"today", "restored"},
        "planned": {"today", "restored", "planned"},
        "sanctuary": {"sanctuary"},
        "guide": {"guide"},
    }
    for name, obj in objects.items():
        for other, o in objects.items():
            o.hide_render = other not in occluders[name]
        mesh = obj.data
        ao = mesh.color_attributes.new("AO", "FLOAT_COLOR", "CORNER")
        mesh.color_attributes.active_color = ao
        for o in bpy.context.view_layer.objects:
            o.select_set(False)
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.bake(type="AO")
        col = mesh.color_attributes["Col"]
        for i in range(len(col.data)):
            a = ao.data[i].color[0]
            c = col.data[i].color
            k = .38 + .62 * a
            col.data[i].color = (c[0] * k, c[1] * k, c[2] * k, 1.0)
        mesh.color_attributes.remove(mesh.color_attributes["AO"])
        mesh.color_attributes.active_color_name = "Col"
        print(f"baked {name}", flush=True)
    for o in objects.values():
        o.hide_render = False
    bpy.data.objects.remove(g)


def setup_render():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 1200, 900
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Punchy"
    scene.view_settings.exposure = -1.0
    world = scene.world or bpy.data.worlds.new("world")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes.get("Background")
    sky = nt.nodes.new("ShaderNodeTexSky")
    try:
        sky.sky_type = "NISHITA"
    except TypeError:
        pass
    try:
        sky.sun_elevation = math.radians(38)
        sky.sun_rotation = math.radians(150)
    except AttributeError:
        pass
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = .3
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 4.0
    sun.angle = math.radians(1.5)
    sun_obj = bpy.data.objects.new("sun", sun)
    # Morning sun from the east, on the temple's facade.
    sun_obj.rotation_euler = (math.radians(50), 0, math.radians(-25))
    render_coll = bpy.data.collections.get("render_only") or bpy.data.collections.new("render_only")
    if render_coll.name not in scene.collection.children:
        scene.collection.children.link(render_coll)
    render_coll.objects.link(sun_obj)
    ground()
    cam = bpy.data.cameras.new("courtyard")
    cam.lens = 24
    cam_obj = bpy.data.objects.new("courtyard_camera", cam)
    render_coll.objects.link(cam_obj)
    eye, target = B(-19, 1.7, 40), B(-1, 7.5, -20)
    cam_obj.location = eye
    cam_obj.rotation_euler = (target - eye).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj


def render(path, visible):
    scene = bpy.context.scene
    for coll in bpy.data.collections:
        if coll.name in LAYERS:
            coll.hide_render = coll.name not in visible
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def main():
    args = set(sys.argv[1:])
    Ls = build()
    objects = scene_from(Ls)
    if "--no-bake" not in args:
        bake_ao(objects)
    SRC_DIR.mkdir(exist_ok=True)
    setup_render()
    bpy.ops.wm.save_as_mainfile(filepath=str(SRC_DIR / "jerash-artemis.blend"), compress=True)
    export_ar_model.export(ASSET_DIR, S)
    for o in bpy.context.view_layer.objects:
        o.select_set(o in objects.values())
    try:
        bpy.ops.export_scene.gltf(filepath=str(SRC_DIR / "jerash-artemis.glb"), export_format="GLB",
                                  use_selection=True, export_vertex_color="ACTIVE")
    except TypeError:
        bpy.ops.export_scene.gltf(filepath=str(SRC_DIR / "jerash-artemis.glb"), export_format="GLB",
                                  use_selection=True)
    if "--render" in args:
        out = SRC_DIR / "renders"
        out.mkdir(exist_ok=True)
        render(out / "today.png", {"today"})
        render(out / "rebuilt.png", {"today", "restored", "planned", "sanctuary", "guide"})
        from PIL import Image
        img_dir = ROOT / "assets" / "images" / "ar"
        for n in ("today", "rebuilt"):
            Image.open(out / f"{n}.png").convert("RGB").save(img_dir / f"jerash-artemis-{n}.webp", quality=82, method=6)


if __name__ == "__main__":
    main()
