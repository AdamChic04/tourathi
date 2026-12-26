"""Parts shared by the forts and castles: towers, curtain walls, battlements, flat roofs and rows of rooms.

Each building has its own script with its own plan and evidence. Frame as in church.py: +X east on the
plan, +Z south, +Y up, in metres; place() turns it into the app's frame afterwards.
"""
import numpy as np

from church import HYPOTHETICAL, INFERRED, MEASURED, around, east, hole, north, solid, south, west


def battlement(mesh, face, u0, u1, y, height, width, gap, thick, color, evidence=HYPOTHETICAL):
    """Row of merlons that starts and ends with a full one."""
    n = max(2, round((u1 - u0 + gap) / (width + gap)))
    w = (u1 - u0 - (n - 1) * gap) / n
    for i in range(n):
        a = u0 + i * (w + gap)
        face.box(mesh, a, a + w, y - .01, y + height, -thick, 0, color, evidence, True)


def flat(mesh, x0, x1, z0, z1, y, color, evidence=INFERRED, thick=.3):
    mesh.box((x0, y - thick, z0), (x1, y, z1), color, evidence)


def faces(x0, x1, z0, z1):
    """The four outsides of a block: name, face, start, end."""
    return (('n', north(z0), x0, x1), ('s', south(z1), x0, x1), ('w', west(x0), z0, z1), ('e', east(x1), z0, z1))


def tower(mesh, x0, x1, z0, z1, base, top, thick, color, roof, lod, stands=None, rest=INFERRED, holes=None, courses=0.0, parapet=1.1,
          merlons=None, roof_color=None, low=None):
    """Square tower. stands and holes: per side ('n', 's', 'e', 'w'); low: where the sides start that are hidden below.
    top: top of the solid parapet. merlons: (height, width, gap) or nothing."""
    holes, low = holes or {}, low or {}
    pick = lambda name: stands.get(name) if isinstance(stands, dict) else stands
    for name, face, u0, u1 in faces(x0, x1, z0, z1):
        solid(mesh, face, u0, u1, low.get(name, base), top, thick, color, holes.get(name, ()), pick(name), rest, lod=lod, cap=False, courses=courses)
        if merlons:
            h, w, g = merlons
            battlement(mesh, face, u0, u1, top, h, w, g, min(thick, .5), color)
    p = min(thick, .5) if merlons else thick
    y = top
    for a, b, c, d in ((x0, x1, z0, z0 + p), (x0, x1, z1 - p, z1), (x0, x0 + p, z0 + p, z1 - p), (x1 - p, x1, z0 + p, z1 - p)):
        mesh.quad((a, y, d), (b, y, d), (b, y, c), (a, y, c), color, rest)
    if p < thick:                               # thin parapet on a thick wall: its back, and the walk behind it
        for name, face, u0, u1 in faces(x0 + p, x1 - p, z0 + p, z1 - p):
            back = [(u1, y - parapet, 0), (u0, y - parapet, 0), (u0, y, 0), (u1, y, 0)]
            face.quad(mesh, back, color, rest)
    flat(mesh, x0 + p, x1 - p, z0 + p, z1 - p, top - parapet, roof_color or roof, rest)


def curtain(mesh, face, u0, u1, base, walk, top, thick, color, lod, stands=None, rest=INFERRED, holes=(), courses=0.0, merlons=None, parapet=.5, inner=True):
    """Wall with a walk behind a parapet. walk: height of the walk; top: top of the solid parapet."""
    solid(mesh, face, u0, u1, base, walk, thick, color, holes, stands, rest, lod=lod, cap=False, courses=courses, inside=inner)
    n = max(1, round((u1 - u0) / 2.5))
    cuts = np.linspace(u0, u1, n + 1)
    for a, b in zip(cuts, cuts[1:]):
        face.quad(mesh, ((a, walk, -parapet), (b, walk, -parapet), (b, walk, -thick), (a, walk, -thick)), color, rest)
    solid(mesh, face, u0, u1, walk, top, parapet, color, (), None, rest, lod=lod, courses=courses)
    if merlons:
        battlement(mesh, face, u0, u1, top, *merlons, parapet, color)


def rooms(mesh, face, u0, u1, height, doors, color, lod, stands=None, door=(.95, 1.9), pane=(.5, .6), storeys=1, thick=.7, frame=None, evidence=INFERRED, sure=MEASURED):
    """Front of a row of rooms round a yard. doors: positions that the plan shows. Upper openings are only an idea."""
    holes = [around(u, door[0], 0, door[1]) for u in doors]
    step = height / storeys
    for k in range(storeys):
        for u in doors:
            if k:
                holes.append(around(u, pane[0], k * step + 1.1, k * step + 1.1 + pane[1], evidence=HYPOTHETICAL))
    solid(mesh, face, u0, u1, 0, height + .5, thick, color, holes, stands, evidence, lod=lod, sure=sure)
    for u in doors if frame else ():
        face.box(mesh, u - door[0] / 2 - .3, u + door[0] / 2 + .3, door[1], door[1] + .32, 0, .05, frame, evidence)


def skin(mesh, path, rows, smooth=True, closed=False, outside=None):
    """Upright surface along a line on the plan; path: (x, z), the outside on the right hand when seen from above going along it.
    rows: (y0, y1, color, evidence). outside: a point (x, z) on the outer side of an open line; closed lines turn by themselves."""
    p = np.asarray(path, float)
    if closed and np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]) > 0:
        p = p[::-1]                             # going the wrong way round would turn it inside out
    elif outside is not None:
        run = p[1] - p[0]
        if np.array([-run[1], run[0]]) @ (np.asarray(outside, float) - p[0]) < 0:
            p = p[::-1]
    q = np.vstack([p, p[:1]]) if closed else p
    step = np.diff(q, axis=0)
    step /= np.linalg.norm(step, axis=1, keepdims=True)
    out = np.c_[-step[:, 1], step[:, 0]]
    at = np.zeros_like(q)
    at[:-1] += out
    at[1:] += out
    if closed:
        at[0] = at[-1] = at[0] + at[-1]
    at /= np.linalg.norm(at, axis=1, keepdims=True)
    for y0, y1, color, evidence in rows:
        for i in range(len(q) - 1):
            a, b = q[i], q[i + 1]
            na, nb = (at[i], at[i + 1]) if smooth else (out[i], out[i])
            v = [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])]
            n = [(na[0], 0, na[1]), (nb[0], 0, nb[1]), (nb[0], 0, nb[1]), (na[0], 0, na[1])]
            face = np.cross(np.subtract(v[1], v[0]), np.subtract(v[2], v[0])) @ (n[0] if smooth else n[0])
            mesh.add(v, n, [(0, 1, 2), (0, 2, 3)] if face > 0 else [(0, 2, 1), (0, 3, 2)], color, evidence)


def lid(mesh, path, y, color, evidence):
    """Flat top on a convex outline."""
    c = np.mean(path, axis=0)
    p = [tuple(q) for q in path]
    for a, b in zip(p, p[1:] + p[:1]):
        v = [(c[0], y, c[1]), (a[0], y, a[1]), (b[0], y, b[1])]
        up = np.cross(np.subtract(v[1], v[0]), np.subtract(v[2], v[0]))[1]
        mesh.triangle(*(v if up > 0 else (v[0], v[2], v[1])), color, evidence)


def courses(low, high, step, one, two, stands, rest, change):
    """Rows of stone in two colours up to the height change, plain above it; for skin()."""
    ys = sorted({low, high, *([stands] if low < stands < high else []), *[round(low + step * k, 3) for k in range(1, 60) if low + step * k < min(change, high)], *([change] if low < change < high else [])})
    rows = []
    for a, b in zip(ys, ys[1:]):
        m = (a + b) / 2
        rows.append((a, b, two if m < change and int((m - low) / step) % 2 else one, MEASURED if m < stands else rest))
    return rows


def bands(mesh, face, u0, u1, low, high, step, color, holes=(), stands=0.0, rest=INFERRED):
    """Every second row of a flat wall in another colour, left out where the openings are."""
    from build_mafraq_umm_al_jimal_west_church import head
    for k in range(1, int((high - low) / step) + 1, 2):
        a, b = low + k * step, min(low + (k + 1) * step, high)
        if b - a < .05:
            continue
        edges = [u0]
        for h in sorted(holes, key=lambda h: h['a']):
            if h['y0'] < b and h['y1'] > a and h['a'] < u1 and h['b'] > u0:
                left, right = h['a'], h['b']
                if h['rise'] and a > h['y1'] - h['rise']:       # beside the curve of an arch
                    c, w = (left + right) / 2, (right - left) / 2
                    t = max(0.0, 1 - ((a - h['y1'] + h['rise']) / h['rise']) ** 2) ** .5
                    left, right = c - w * t, c + w * t
                edges += [left, right]
        edges.append(u1)
        for p, q in zip(edges[::2], edges[1::2]):
            n = max(1, round((q - p) / 2.5))
            for i in range(n):
                s, t = p + (q - p) * i / n, p + (q - p) * (i + 1) / n
                if t - s > .02:
                    face.quad(mesh, ((s, a, .004), (t, a, .004), (t, b, .004), (s, b, .004)), color, MEASURED if b <= stands else rest)
