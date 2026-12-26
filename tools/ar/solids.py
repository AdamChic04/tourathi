"""Curved walls, niches, entablatures and gables for the reconstruction scripts.

Used by build_jerash_nymphaeum.py, build_amman_hercules.py and build_petra_qasr_al_bint.py. The mesh class, shading and file writer come
from build_great_temple.py. All lengths are metres, +Y is up and +Z faces the visitor.
"""
import math

import numpy as np


class Arc:
    """Wall on the inside of a half cylinder that opens towards the visitor."""

    def __init__(self, radius, centre_z):
        self.r, self.z = radius, centre_z

    def point(self, s, y, d):
        """s runs along the wall from the middle, d goes into the wall."""
        a = s / self.r
        return np.array([(self.r + d) * math.sin(a), y, self.z - (self.r + d) * math.cos(a)])

    def frame(self, s):
        """Unit vectors along the wall and out of it."""
        a = s / self.r
        return np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)])


class Flat:
    """Straight wall facing the visitor. s is the x position."""

    def __init__(self, z):
        self.z = z

    def point(self, s, y, d):
        return np.array([s, y, self.z - d])

    def frame(self, s):
        return np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


def patch(mesh, points, normals, color, evidence):
    """Grid of points[i][j]; i runs to the visitor's right and j upwards."""
    p, n = np.asarray(points, float), np.asarray(normals, float)
    a, b = p.shape[:2]
    faces = []
    for i in range(a - 1):
        for j in range(b - 1):
            k = i * b + j
            faces += [(k, k + b, k + b + 1), (k, k + b + 1, k + 1)]
    mesh.add(p.reshape(-1, 3), n.reshape(-1, 3), faces, color, evidence)


def panel(mesh, wall, s0, s1, low, high, color, evidence, d=0.0, step=.5):
    """Part of a wall. low and high are heights, or functions of s."""
    lo = low if callable(low) else lambda s: low
    hi = high if callable(high) else lambda s: high
    count = max(1, math.ceil((s1 - s0) / step - 1e-9))
    ss = np.linspace(s0, s1, count + 1)
    patch(mesh, [[wall.point(s, lo(s), d), wall.point(s, hi(s), d)] for s in ss],
          [[wall.frame(s)[1]] * 2 for s in ss], color, evidence)


def niche(mesh, wall, c, width, sill, top, depth, color, evidence, sides, band=None):
    """Recess in a wall: half round with a shell-shaped head, or square when depth is given."""
    r = width / 2
    along, out = wall.frame(c)

    def at(a, y, b):
        return wall.point(c + a, y, 0) - out * b      # the mouth follows the curve of the wall

    if depth:
        for a, n in ((-r, along), (r, -along)):
            near, far = at(a, sill, 0), at(a, sill, depth)
            up = np.array([0, top - sill, 0])
            q = [near, far, far + up, near + up] if a < 0 else [far, near, near + up, far + up]
            mesh.quad(*q, color, evidence)
        mesh.quad(at(-r, sill, depth), at(r, sill, depth), at(r, top, depth), at(-r, top, depth), color, evidence)
        mesh.quad(at(-r, sill, 0), at(r, sill, 0), at(r, sill, depth), at(-r, sill, depth), color, evidence)
        mesh.quad(at(-r, top, depth), at(r, top, depth), at(r, top, 0), at(-r, top, 0), color, evidence)
        return
    spring = top - r
    turn = np.linspace(0, math.pi, sides + 1)

    def inner(t, e, y):
        return at(-r * math.cos(e) * math.cos(t), y + r * math.sin(e), r * math.cos(e) * math.sin(t))

    def inward(t, e):
        return (along * math.cos(t) + out * math.sin(t)) * math.cos(e) - np.array([0, math.sin(e), 0])

    patch(mesh, [[inner(t, 0, sill), inner(t, 0, spring)] for t in turn], [[inward(t, 0)] * 2 for t in turn], color, evidence)
    rise = np.linspace(0, math.pi / 2, max(3, sides // 2) + 1)
    patch(mesh, [[inner(t, e, spring) for e in rise] for t in turn], [[inward(t, e) for e in rise] for t in turn], color, evidence)
    if band:
        # Row of painted triangles inside the head, as survives in one upper niche.
        paint, where = band
        count = 14
        for i in range(count):
            t0, t1 = (math.pi * (i + k) / count for k in (0, 1))
            e0, e1 = where
            lift = lambda t, e: inner(t, e, spring) + inward(t, e) * .012
            mesh.add([lift(t0, e0), lift(t1, e0), lift((t0 + t1) / 2, e1)],
                     [inward(t0, e0), inward(t1, e0), inward((t0 + t1) / 2, e1)], [(0, 1, 2)], paint, evidence)
    floor = [at(0, sill, 0)] + [inner(t, 0, sill) for t in turn]
    mesh.add(floor, [(0, 1, 0)] * len(floor), [(0, i + 1, i) for i in range(1, len(floor) - 1)], color, evidence)


def storey(mesh, wall, s0, s1, low, high, niches, color, evidence, sides, inside=None, band=None, step=.5):
    """A wall between two heights with niches cut into it."""
    at = s0
    for n in sorted(niches, key=lambda n: n['c']):
        r = n['w'] / 2
        a, b = n['c'] - r, n['c'] + r
        panel(mesh, wall, at, a, low, high, color, evidence, step=step)
        if n['sill'] > low + 1e-6:
            panel(mesh, wall, a, b, low, n['sill'], color, evidence, step=step)
        if n.get('depth'):
            panel(mesh, wall, a, b, n['top'], high, color, evidence, step=step)
        else:
            spring = n['top'] - r
            head = lambda s: spring + math.sqrt(max(0, r * r - (s - n['c']) ** 2))
            # Even steps in angle keep the arch smooth at its feet.
            cut = [n['c'] - r * math.cos(t) for t in np.linspace(0, math.pi, sides + 1)]
            for p, q in zip(cut, cut[1:]):
                panel(mesh, wall, p, q, head, high, color, evidence, step=9)
        niche(mesh, wall, n['c'], n['w'], n['sill'], n['top'], n.get('depth'), inside or color, evidence, sides, None if n.get('depth') else band)
        at = b
    panel(mesh, wall, at, s1, low, high, color, evidence, step=step)


def sweep(mesh, path, profile, color, evidence, caps=True, close=False):
    """Moulding along a line on the plan. path: (x, z) from the visitor's left to right.
    profile: (out, y) from bottom to top; colours may be given per step.
    close: also draw the underside and the top back to the wall, where the moulding stands free."""
    if close:
        color = [color[0], *color, color[-1]] if isinstance(color, list) else color
        profile = [(-.3, profile[0][1]), *profile, (-.3, profile[-1][1])]
    # Long runs are cut up so that the baked shading has somewhere to live.
    cut = [np.asarray(path[0], float)]
    for a, b in zip(path, path[1:]):
        count = max(1, math.ceil(math.dist(a, b) / .9))
        cut += [np.asarray(a, float) + (np.asarray(b, float) - a) * i / count for i in range(1, count + 1)]
    path = np.array(cut)
    step = np.diff(path, axis=0)
    step /= np.linalg.norm(step, axis=1, keepdims=True)
    normal = np.c_[-step[:, 1], step[:, 0]]
    mitre = np.zeros_like(path)
    mitre[0], mitre[-1] = normal[0], normal[-1]
    for i in range(1, len(path) - 1):
        a, b = normal[i - 1], normal[i]
        mitre[i] = (a + b) / max(1 + a @ b, .35)
    colors = color if isinstance(color, list) else [color] * (len(profile) - 1)

    def at(i, k):
        o, y = profile[k]
        return np.array([path[i][0] + mitre[i][0] * o, y, path[i][1] + mitre[i][1] * o])

    for k in range(len(profile) - 1):
        (o0, y0), (o1, y1) = profile[k], profile[k + 1]
        for i in range(len(path) - 1):
            p = np.array([at(i, k), at(i + 1, k), at(i + 1, k + 1), at(i, k + 1)])
            n = np.array([normal[i][0] * (y1 - y0), o0 - o1, normal[i][1] * (y1 - y0)])
            # At a tight inner corner the overhang folds back on itself; the next stretch covers it.
            faces = [f for f in ((0, 1, 2), (0, 2, 3)) if np.cross(p[f[1]] - p[f[0]], p[f[2]] - p[f[0]]) @ n > 0]
            if faces:
                mesh.add(p, np.tile(n, (4, 1)), faces, colors[k], evidence)
    if caps:
        for i, side in ((0, -1), (len(path) - 1, 1)):
            ring = np.array([at(i, k) for k in range(len(profile))])
            n = np.array([step[min(i, len(step) - 1)][0], 0, step[min(i, len(step) - 1)][1]]) * side
            fan(mesh, ring, n, colors[0], evidence)


def fan(mesh, ring, normal, color, evidence):
    """Flat polygon, cut into triangles by ear clipping."""
    ring = np.asarray(ring, float)
    n = np.asarray(normal, float) / np.linalg.norm(normal)
    u = np.cross(n, [0, 1.0, 0] if abs(n[1]) < .9 else [1.0, 0, 0])
    u /= np.linalg.norm(u)
    q = np.c_[ring @ u, ring @ np.cross(n, u)]
    turn = lambda a, b, c: (q[b, 0] - q[a, 0]) * (q[c, 1] - q[a, 1]) - (q[b, 1] - q[a, 1]) * (q[c, 0] - q[a, 0])
    left = list(range(len(ring)))
    if sum(q[i, 0] * q[j, 1] - q[j, 0] * q[i, 1] for i, j in zip(left, left[1:] + left[:1])) < 0:
        left.reverse()
    faces = []
    while len(left) > 2:
        for k in range(len(left)):
            a, b, c = left[k - 1], left[k], left[(k + 1) % len(left)]
            if turn(a, b, c) <= 1e-12 and len(left) > 3:
                if abs(turn(a, b, c)) <= 1e-12:       # points on one line add nothing
                    left.pop(k)
                    break
                continue
            if any(turn(a, b, p) >= 0 and turn(b, c, p) >= 0 and turn(c, a, p) >= 0 for p in left if p not in (a, b, c)):
                continue
            faces.append((a, b, c))
            left.pop(k)
            break
        else:
            raise ValueError('polygon crosses itself')
    mesh.add(ring, np.tile(n, (len(ring), 1)), faces, color, evidence)


def prism(mesh, shape, origin, along, out, back, front, color, evidence):
    """Upright slab: shape is a polygon of (u, y), u along the wall; back and front are distances out of it."""
    shape = np.asarray(shape, float)
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(shape, np.roll(shape, -1, 0))) < 0:
        shape = shape[::-1]
    along, out, origin = (np.asarray(v, float) for v in (along, out, origin))
    at = lambda p, d: origin + along * p[0] + np.array([0, p[1], 0]) + out * d
    fan(mesh, [at(p, front) for p in shape], out, color, evidence)
    fan(mesh, [at(p, back) for p in shape], -out, color, evidence)
    for a, b in zip(shape, np.roll(shape, -1, 0)):
        # The outline runs anticlockwise seen from the front, so outside is on the right.
        q = [at(a, front), at(a, back), at(b, back), at(b, front)]
        mesh.quad(*(q if np.cross(along, [0, 1.0, 0]) @ out > 0 else q[::-1]), color, evidence)


def ring(centre, r0, r1, a0, a1, count):
    """Outline of a curved band for prism()."""
    angle = np.linspace(a0, a1, count + 1)
    return [(centre[0] + r0 * math.cos(a), centre[1] + r0 * math.sin(a)) for a in angle] + \
           [(centre[0] + r1 * math.cos(a), centre[1] + r1 * math.sin(a)) for a in angle[::-1]]


def tube(mesh, points, radius, sides, color, evidence):
    """Thin stream along a line of points."""
    p = np.asarray(points, float)
    run = np.gradient(p, axis=0)
    run /= np.linalg.norm(run, axis=1, keepdims=True)
    side = np.array([1.0, 0, 0])
    verts, normals = [], []
    for q, d, r in zip(p, run, np.broadcast_to(radius, len(p))):
        across = np.cross(d, side)
        across /= np.linalg.norm(across)
        for k in range(sides):
            a = 2 * math.pi * k / sides
            n = side * math.cos(a) + across * math.sin(a)
            verts.append(q + n * r)
            normals.append(n)
    faces = []
    for i in range(len(p) - 1):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            faces += [(a, a + sides, b), (b, a + sides, b + sides)]
    v, n, f = np.array(verts), np.array(normals), np.array(faces)
    tri = v[f]
    if np.einsum('ij,ij->i', np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), n[f].mean(1)).mean() < 0:
        f = f[:, ::-1]
    mesh.add(v, n, f, color, evidence)


def leaf(mesh, base, out, side, width, height, lean, steps, color, evidence, lobes=0.0):
    """One acanthus leaf as a curved rib whose tip turns over. lobes: depth of the notches in its edge (0: smooth leaf)."""
    base, out, side = (np.asarray(v, float) for v in (base, out, side))
    fine = max(steps, 8) if lobes and steps > 2 else steps
    verts = []
    for k in range(fine + 1):
        t = k / fine
        middle = base + out * (lean * t ** 2.2) + np.array([0, height * (t - .16 * t ** 6 - (.10 * max(0, t - .8) / .2 if fine > 3 else 0)), 0])
        half = width / 2 * math.sin(math.pi * (.12 + .80 * t)) ** .7 * (1 - (lobes if k % 2 and fine > 3 else 0))
        tuck = width * (.26 - .16 * t)                              # the edges lean against the bell, or a dark slit shows behind them
        verts += [middle - side * half - out * tuck, middle + out * width * .15, middle + side * half - out * tuck]
    faces = []
    for k in range(fine):
        for s in range(2):
            p = 3 * k + s
            faces += [(p, p + 1, p + 3), (p + 1, p + 4, p + 3)]
    if np.dot(np.cross(side, [0, 1.0, 0]), out) < 0:
        faces = [(a, c, b) for a, b, c in faces]
    v, normals = np.array(verts), np.zeros((len(verts), 3))         # from the shape itself, because the tip turns over
    for f in faces:
        normals[list(f)] += np.cross(v[f[1]] - v[f[0]], v[f[2]] - v[f[0]])
    normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-9)
    bent = normals.copy()                                           # rounder edges, so that each leaf stands out
    bent[::3] -= side * .7
    bent[2::3] += side * .7
    if all(np.dot(np.cross(v[f[1]] - v[f[0]], v[f[2]] - v[f[0]]), bent[list(f)].sum(0)) >= 0 for f in faces[:-4]):
        normals[:-6] = bent[:-6]
    faces = [f if np.dot(np.cross(v[f[1]] - v[f[0]], v[f[2]] - v[f[0]]), normals[list(f)].sum(0)) >= 0 else f[::-1] for f in faces]
    mesh.add(verts, normals, faces, color, evidence)


def scroll(mesh, centre, axis, radius, width, lod, color, evidence, eye=True):
    """Volute: a short roll with a raised spiral on both ends. axis: level direction of the roll. eye False: a plain boss."""
    centre, axis = np.asarray(centre, float), np.asarray(axis, float)
    axis = axis / np.linalg.norm(axis)
    across, up = np.array([-axis[2], 0, axis[0]]), np.array([0, 1.0, 0])
    n = (14, 8)[lod]
    carved = eye and not lod
    at = lambda r, t, s: centre + axis * s + (across * math.cos(t) + up * math.sin(t)) * r
    turn = [2 * math.pi * k / n for k in range(n)]
    spokes = [across * math.cos(t) + up * math.sin(t) for t in turn]
    deep = min(.28 * radius, .35 * width) if carved else 0.0
    end = width / 2 - deep                              # the ground from which the spiral stands out

    def add(v, normals, faces, wanted):
        q = [np.asarray(v[k]) for k in faces[0]]
        if np.dot(np.cross(q[1] - q[0], q[2] - q[0]), wanted) < 0:
            faces = [f[::-1] for f in faces]
        mesh.add(v, normals, faces, color, evidence)

    add([at(radius * (.97 if carved else 1), t, -end) for t in turn] + [at(radius * (.97 if carved else 1), t, end) for t in turn], spokes * 2,
        [(k, n + k, (k + 1) % n) for k in range(n)] + [((k + 1) % n, n + k, n + (k + 1) % n) for k in range(n)], spokes[0] + spokes[1])
    steps, turns = 17, 1.65
    path = [(math.pi / 2 + 2 * math.pi * turns * k / steps, radius * (1 - .80 * (k / steps) ** .80)) for k in range(steps + 1)]
    for sign in (-1, 1):
        add([at(radius, t, sign * end) for t in turn] + [centre + axis * sign * end], [axis * sign] * (n + 1), [(k, (k + 1) % n, n) for k in range(n)], axis * sign)
        if not carved:
            continue
        s = sign * width / 2
        thick = [max(.27 * r, .07 * radius) for _, r in path]
        strip = [(k, k + 1, steps + 1 + k) for k in range(steps)] + [(k + 1, steps + 2 + k, steps + 1 + k) for k in range(steps)]
        outer, inner = [at(r, t, s) for t, r in path], [at(r - w, t, s) for (t, r), w in zip(path, thick)]
        ray = [across * math.cos(t) + up * math.sin(t) for t, _ in path]
        add(outer + inner, [axis * sign * .55 + v * .835 for v in ray] + [axis * sign * .55 - v * .835 for v in ray], strip, axis * sign)     # shaded as a round fillet
        add(outer + [at(r, t, sign * end) for t, r in path], ray * 2, strip, ray[0] + ray[1])
        add(inner + [at(r - w, t, sign * end) for (t, r), w in zip(path, thick)], [-v for v in ray] * 2, strip, -ray[0] - ray[1])
        add([at(.17 * radius, t, s) for t in turn[::2]] + [centre + axis * (s + sign * .05 * radius)], [axis * sign] * (len(turn[::2]) + 1),
            [(k, (k + 1) % len(turn[::2]), len(turn[::2])) for k in range(len(turn[::2]))], axis * sign)


def abacus(mesh, x, z, half, y0, y1, turn, lod, color, evidence, hollow=.16):
    """Top slab whose four sides curve inwards, with a boss in the middle of each."""
    n = (6, 2)[lod]
    points = []
    for q in range(4):
        a = turn + q * math.pi / 2
        out, side = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        for k in range(n):
            t = -1 + 2 * k / n
            points.append(out * half * (1 - hollow * (1 - t * t)) + side * half * t)
    m = len(points)
    low, high = [(x + p[0], y0, z + p[1]) for p in points], [(x + p[0], y1, z + p[1]) for p in points]
    mesh.add(high + [(x, y1, z)], [(0, 1.0, 0)] * (m + 1), [((k + 1) % m, k, m) for k in range(m)], color, evidence)
    mesh.add(low + [(x, y0, z)], [(0, -1.0, 0)] * (m + 1), [(k, (k + 1) % m, m) for k in range(m)], color, evidence)
    for k in range(m):
        j = (k + 1) % m
        d = points[j] - points[k]
        mesh.quad(low[j], low[k], high[k], high[j], color, evidence) if d[0] * points[k][1] - d[1] * points[k][0] < 0 else mesh.quad(low[k], low[j], high[j], high[k], color, evidence)
    if not lod:
        for q in range(4):
            a = turn + q * math.pi / 2
            out = np.array([math.cos(a), 0, math.sin(a)])
            scroll(mesh, np.array([x, (y0 + y1) / 2, z]) + out * half * (1 - hollow), out, (y1 - y0) * .62, half * .10, 0, color, evidence, eye=False)


def round_capital(mesh, x, z, y0, y1, r, lod, color, evidence, turn=0.0, lobes=.38):
    """Corinthian capital on a round shaft of radius r: two tiers of leaves, corner scrolls and a curved top slab.
    lobes 0: smooth, uncut leaves, as many capitals were left."""
    h, sides, steps = y1 - y0, (24, 12)[lod], (6, 2)[lod]
    mesh.lathe(x, z, [(y0 - .002, r * .9), (y0, r * 1.1), (y0 + .05 * h, r * 1.1), (y0 + .06 * h, r * .88), (y0 + .5 * h, r * .92),
                      (y0 + .72 * h, r * 1.14), (y0 + .86 * h, r * 1.42)], color, evidence, sides)
    for tier, (low, tall, lean) in enumerate(((.06, .38, .40), (.24, .44, .52))):
        for j in range(8):
            a = 2 * math.pi * (j + tier / 2) / 8 + turn
            out = np.array([math.cos(a), 0, math.sin(a)])
            leaf(mesh, np.array([x, y0 + low * h, z]) + out * r * (1.0 if tier == 0 else .94), out, np.array([-out[2], 0, out[0]]),
                 r * .70, tall * h, lean * r, steps, color, evidence, lobes)
    for q in range(4):
        a = turn + math.pi / 4 + q * math.pi / 2
        out, side = np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)])
        k = min(.145 * h, .33 * r)
        scroll(mesh, np.array([x, y0 + .86 * h - k, z]) + out * r * 1.55, side, k, r * .30, lod, color, evidence)
        if not lod:                                     # stalk that carries the scroll
            leaf(mesh, np.array([x, y0 + .50 * h, z]) + out * r * 1.02, out, side, r * .42, .34 * h, r * .46, 4, color, evidence)
    abacus(mesh, x, z, r * 1.5, y0 + .86 * h, y1, turn, lod, color, evidence)


def ionic_capital(mesh, x, z, y0, y1, r, lod, color, evidence, turn=0.0):
    """Ionic capital: echinus, two rolls with spirals towards the front and back, and a thin slab. turn 0: spirals towards +Z and -Z."""
    h = y1 - y0
    mesh.lathe(x, z, [(y0, r), (y0 + .12 * h, r * 1.08), (y0 + .18 * h, r * 1.0), (y0 + .45 * h, r * 1.18), (y0 + .6 * h, r * 1.24)], color, evidence, (24, 12)[lod])
    side, front = np.array([math.cos(turn), 0, math.sin(turn)]), np.array([-math.sin(turn), 0, math.cos(turn)])
    k = .40 * h
    for s in (-1, 1):
        scroll(mesh, np.array([x, y0 + .42 * h, z]) + side * s * r * 1.22, front, k, r * 2.0, lod, color, evidence)
    slab(mesh, (x, z), r * 1.25, r * 1.02, y0 + .58 * h, y0 + .84 * h, turn, color, evidence)
    slab(mesh, (x, z), r * 1.42, r * 1.2, y0 + .84 * h, y1, turn, color, evidence)


def slab(mesh, centre, half_side, half_out, y0, y1, turn, color, evidence):
    """Block turned about the vertical: turn 0 faces the visitor."""
    c, s = math.cos(turn), math.sin(turn)
    at = lambda a, b, y: (centre[0] + a * c - b * s, y, centre[1] + a * s + b * c)
    w, d = half_side, half_out
    k = [(-w, d), (w, d), (w, -d), (-w, -d)]
    for (a0, b0), (a1, b1) in zip(k, k[1:] + k[:1]):
        mesh.quad(at(a0, b0, y0), at(a1, b1, y0), at(a1, b1, y1), at(a0, b0, y1), color, evidence)
    mesh.quad(*(at(a, b, y1) for a, b in k), color, evidence)
    mesh.quad(*(at(a, b, y0) for a, b in k[::-1]), color, evidence)


def round_column(mesh, x, z, y0, y1, r, lod, color, evidence, turn=0.0, tops=None):
    """Attic base, slightly tapering shaft and Corinthian capital. tops: evidence above a break, (height, level)."""
    base, cap = r * 1.05, r * 2.35
    slab(mesh, (x, z), r * 1.4, r * 1.4, y0, y0 + base * .3, turn, color, evidence)
    mesh.lathe(x, z, [(y0 + base * t, r * s) for t, s in ((.3, 1.36), (.42, 1.4), (.55, 1.34), (.6, 1.2), (.7, 1.16),
               (.78, 1.24), (.9, 1.22), (.96, 1.06), (1, 1))], color, evidence, (24, 12)[lod])
    cut = [(y0 + base, y1 - cap, evidence)]
    if tops:
        cut = [(y0 + base, tops[0], evidence), (tops[0], y1 - cap, tops[1])]
    size = lambda y: r * (1 - .13 * ((y - y0) / (y1 - y0)) ** 1.6)
    for a, b, level in cut:
        mesh.lathe(x, z, [(y, size(y)) for y in np.linspace(a, b, (6, 3)[lod])], color, level, (24, 12)[lod])
    round_capital(mesh, x, z, y1 - cap, y1, size(y1 - cap), lod, color, tops[1] if tops else evidence, turn)


def square_pier(mesh, x, z_front, width, depth, y0, y1, lod, color, carved, evidence):
    """Anta: moulded base, plain shaft and a Corinthian capital on the three visible sides."""
    base, cap, w = width * .55, width * 1.05, width / 2
    zc = z_front - depth / 2
    for a, b, grow in ((0, .28, .22), (.28, .5, .17), (.5, .62, .08), (.62, .85, .12), (.85, 1, .05)):
        slab(mesh, (x, zc), w + grow, depth / 2 + grow, y0 + a * base, y0 + b * base, 0, carved, evidence)
    slab(mesh, (x, zc), w, depth / 2, y0 + base, y1 - cap, 0, color, evidence)
    low = y1 - cap
    slab(mesh, (x, zc), w + .05, depth / 2 + .05, low, low + .07 * cap, 0, carved, evidence)
    slab(mesh, (x, zc), w + .01, depth / 2 + .01, low + .07 * cap, y1 - .14 * cap, 0, carved, evidence)
    for tier, (up, tall, lean) in enumerate(((.08, .36, .10), (.27, .38, .16))):
        for origin, out, side, run in (((x, z_front), (0, 1), (1, 0), width), ((x - w, zc), (-1, 0), (0, 1), depth),
                                       ((x + w, zc), (1, 0), (0, -1), depth)):
            count = max(2, round(run / (width / 4))) - tier
            for j in range(count):
                a = (j + .5 - count / 2) * run / (count + tier)
                leaf(mesh, (origin[0] + side[0] * a, low + up * cap, origin[1] + side[1] * a), (out[0], 0, out[1]),
                     (side[0], 0, side[1]), run / (count + tier) * .96, tall * cap, lean * width, (4, 2)[lod], carved, evidence)
    for sx in (-1, 1):
        mesh.lathe(x + sx * w, z_front, [(low + cap * t, width * s) for t, s in ((.62, .02), (.66, .08), (.75, .11), (.83, .09), (.87, .03))],
                   carved, evidence, (12, 6)[lod])
    slab(mesh, (x, zc), w + .16 * width, depth / 2 + .16 * width, y1 - .14 * cap, y1, 0, carved, evidence)
