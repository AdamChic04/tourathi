"""Parts shared by the ruined churches: columns with arches, apses, tiled roofs and floors.

Each church has its own script with its own plan and evidence. Here +X is east (towards the apse),
+Z is south and +Y is up, in metres. place() then turns the church into the app's frame.
"""
import math

import numpy as np

from build_great_temple import Mesh, shade, write_glb  # noqa: F401
from build_mafraq_umm_al_jimal_barracks import CONTEXT, HYPOTHETICAL, INFERRED, MEASURED, PLATFORM, Face  # noqa: F401
from build_mafraq_umm_al_jimal_west_church import JOINTS, around, grille, hole, joints, planks, round_steps, solid  # noqa: F401
from solids import ionic_capital, patch, round_capital, slab

TILES, TIMBER = (166, 96, 66), (112, 80, 54)


def south(z, x0=0):
    return Face((x0, 0, z), (1, 0, 0), (0, 0, 1))


def north(z, x0=0):
    return Face((x0, 0, z), (1, 0, 0), (0, 0, -1))


def west(x):
    return Face((x, 0, 0), (0, 0, 1), (-1, 0, 0))


def east(x):
    return Face((x, 0, 0), (0, 0, 1), (1, 0, 0))


def column(mesh, x, z, y0, y1, r, lod, color, evidence, cap=None, stands=None, rest=INFERRED, base=.42, capital=.62, square=1.45, style='basket', known=None):
    """Moulded base, slightly tapering shaft and a capital under a square block.
    stands: height up to which the shaft is really there. style: 'basket' plain (carving left out), 'corinthian', 'smooth' (Corinthian with uncut leaves), 'ionic'.
    known: evidence of the capital when it differs, for example INFERRED for a carved kind that was found but not on this column."""
    cap = cap or color
    sides = (24, 12)[lod]
    e = evidence
    slab(mesh, (x, z), r * 1.38, r * 1.38, y0, y0 + base * .35, 0, cap, e)
    mesh.lathe(x, z, [(y0 + base * t, r * s) for t, s in ((.35, 1.34), (.47, 1.37), (.6, 1.3), (.66, 1.16), (.78, 1.14), (.84, 1.2), (.94, 1.18), (1, 1))], cap, e, sides)
    top = y1 - capital
    size = lambda y: r * (1 - .10 * ((y - y0) / (y1 - y0)) ** 1.6)
    cut = [(y0 + base, top, e)] if stands is None or stands >= top else [(y0 + base, max(stands, y0 + base + .02), e), (max(stands, y0 + base + .02), top, rest)]
    for a, b, level in cut:
        mesh.lathe(x, z, [(y, size(y)) for y in np.linspace(a, b, (5, 2)[lod])], color, level, sides)
    k = known if known is not None else e if stands is None or stands >= y1 - .05 else rest
    q = size(top)
    if style != 'basket':
        if style == 'ionic':
            ionic_capital(mesh, x, z, top, y1, q, lod, cap, k)
        else:
            round_capital(mesh, x, z, top, y1, q, lod, cap, k, lobes=.30 if style == 'corinthian' else 0)
        return
    mesh.lathe(x, z, [(top + capital * t, q * s) for t, s in ((0, 1.1), (.06, 1.12), (.1, 1.02), (.45, 1.1), (.68, 1.3), (.8, 1.42))], cap, k, sides)
    slab(mesh, (x, z), q * square, q * square, top + capital * .78, y1, 0, cap, k)


def arcade(mesh, x0, x1, xs, z, thick, cap, crown, top, r, lod, color, stands=None, rest=INFERRED, holes=(), courses=0.0):
    """Wall on arches from column to column. xs: column centres; x0 and x1: the end piers' inner edges."""
    edge = r * 1.05
    points = [x0 - edge, *xs, x1 + edge]
    arches = [hole(a + edge, b - edge, cap, crown, rise=min((b - a) / 2 - edge, crown - cap)) for a, b in zip(points, points[1:])]
    for face in (south(z + thick / 2),):
        solid(mesh, face, x0, x1, cap, top, thick, color, [*arches, *holes], stands, rest, lod=lod, courses=courses)


def _tilted(mesh, x0, x1, low, high, up, lod, evidence, color, under, flip):
    """Sloping roof sheet with rows of round cover tiles. low and high: (y, z) of the two long edges."""
    a, b = np.array([0, low[0], low[1]]), np.array([0, high[0], high[1]])
    put = lambda x, t, h: tuple(np.array([x, 0, 0]) + a + (b - a) * t + up * h)
    q = lambda *p, c=color: mesh.quad(*(p[::-1] if flip else p), c, evidence)
    q(put(x0, 0, 0), put(x1, 0, 0), put(x1, 1, 0), put(x0, 1, 0))
    q(put(x1, 0, -.12), put(x0, 0, -.12), put(x0, 1, -.12), put(x1, 1, -.12), c=under)
    q(put(x0, 0, -.12), put(x1, 0, -.12), put(x1, 0, 0), put(x0, 0, 0))
    q(put(x1, 1, -.12), put(x0, 1, -.12), put(x0, 1, 0), put(x1, 1, 0))
    q(put(x0, 0, -.12), put(x0, 0, 0), put(x0, 1, 0), put(x0, 1, -.12))
    q(put(x1, 0, 0), put(x1, 0, -.12), put(x1, 1, -.12), put(x1, 1, 0))
    count = max(2, round((x1 - x0) / (.45, 1.1)[lod]))
    foot, head, across = put(0, 0, 0), put(0, 1, 0), np.array([1.0, 0, 0])
    for i in range(count):
        c = np.array([x0 + .2 + (x1 - x0 - .4) * i / (count - 1), 0, 0])
        cover(mesh, np.asarray(foot) + c, np.asarray(head) + c, across, up, color, evidence, lod)


def cover(mesh, foot, head, across, up, color, evidence, lod, r=.08):
    """Row of round cover tiles on a roof, from the eave up. Its lower end is closed."""
    foot, head, across, up = (np.asarray(v, float) for v in (foot, head, across, up))
    n = (4, 2)[lod]
    angle = np.linspace(math.pi, 0, n + 1)
    lift = [across * math.cos(t) * r + up * math.sin(t) * r for t in angle]
    p = [foot + v for v in lift] + [head + v for v in lift]
    faces = [(k, k + 1, n + 1 + k) for k in range(n)] + [(k + 1, n + 2 + k, n + 1 + k) for k in range(n)]
    if np.cross(p[1] - p[0], p[n + 1] - p[0]) @ (lift[0] + lift[1]) < 0:
        faces = [f[::-1] for f in faces]
    mesh.add(p, lift * 2, faces, color, evidence)
    if not lod:
        out = foot - head
        ring = p[:n + 1]
        end = [(0, k, k + 1) for k in range(1, n)]
        if np.cross(ring[1] - ring[0], ring[2] - ring[0]) @ out < 0:
            end = [f[::-1] for f in end]
        mesh.add(ring, [out] * len(ring), end, color, evidence)


def gable_roof(mesh, x0, x1, z, half, eave, ridge, lod, evidence=HYPOTHETICAL, beams=0, color=TILES, out=.35):
    """Two slopes along X, centred on z. half: from the middle to the outside of the wall."""
    slope = (ridge - eave) / half
    low = eave - slope * out
    for side in (1, -1):
        up = np.array([0, half, side * (ridge - eave)])
        _tilted(mesh, x0, x1, (low, z + side * (half + out)), (ridge, z), up / np.linalg.norm(up), lod, evidence, color, TIMBER, side < 0)
    mesh.box((x0, ridge - .04, z - .13), (x1, ridge + .09, z + .13), color, evidence)
    for x in np.linspace(x0 + 1.6, x1 - 1.6, beams) if beams else ():
        mesh.box((x - .11, eave - .10, z - half + .2), (x + .11, eave + .14, z + half - .2), TIMBER, evidence)


def shed_roof(mesh, x0, x1, wall, eave, lod, evidence=HYPOTHETICAL, color=TILES):
    """One slope against a wall. wall and eave: (y, z) of the upper and the lower edge."""
    side = 1 if eave[1] > wall[1] else -1
    up = np.array([0, abs(eave[1] - wall[1]), side * (wall[0] - eave[0])])
    _tilted(mesh, x0, x1, eave, wall, up / np.linalg.norm(up), lod, evidence, color, TIMBER, side < 0)


def gable_end(mesh, x, out, z, half, eave, ridge, thick, color, evidence=INFERRED, lining=None):
    """Triangle of wall that closes the end of the roof. out: +1 east, -1 west. lining: colour of its inside."""
    for side, at in ((out, x), (-out, x - out * thick)):
        p = [(at, eave, z + half), (at, eave, z - half), (at, ridge, z)]
        mesh.triangle(*(p if side > 0 else p[::-1]), color if side == out or lining is None else lining, evidence)


def apse(mesh, x, z, r, thick, base, floor, spring, lod, color, inside, stands=None, roof=TILES, rest=INFERRED, windows=(), shell=True):
    """Half-round end wall, open to the west at x, with a half dome and a low half-cone roof.
    shell: False when it is hidden inside straight walls, so that only the inside is drawn."""
    n = round_steps(r, lod)
    windows = () if lod else windows            # too narrow for the coarse version
    angle = np.linspace(-math.pi / 2, math.pi / 2, n + 1)
    # Windows get their own upright cuts, as wide as they really are and round at the top.
    fine = sorted({*angle, *(float(w[0] + w[1] * math.sin(t)) for w in windows for t in np.linspace(-math.pi / 2, math.pi / 2, 9))})
    fine = [a for i, a in enumerate(fine) if i == 0 or a - fine[i - 1] > 1e-6]
    def head(w, a):
        half = min(w[1] * r, (w[3] - w[2]) / 2)
        return w[3] - half + half * math.sqrt(max(0.0, 1 - ((a - w[0]) / w[1]) ** 2))
    def at(a, radius, y):                       # on the flat faces between the even steps, not on the true circle
        step = math.pi / n
        mid = -math.pi / 2 + (min(max(math.floor((a + math.pi / 2) / step + 1e-9), 0), n - 1) + .5) * step
        radius *= math.cos(step / 2) / math.cos(a - mid)
        return (x + radius * math.cos(a), y, z + radius * math.sin(a))
    e = lambda y: MEASURED if stands is not None and y <= stands + 1e-6 else rest
    outer, top = r + thick, spring + r * .55
    levels = lambda lo, hi: sorted({lo, hi, *([stands] if stands is not None and lo < stands < hi else [])})
    for a, b in zip(fine, fine[1:]):
        m = (a + b) / 2
        w = next((w for w in windows if abs(m - w[0]) < w[1]), None)
        for radius, lo, hi, sign, shade_ in ((r, floor, spring, -1, inside), (outer, base, top, 1, color))[:2 if shell else 1]:
            spans = [(lo, hi)] if w is None else [(lo, w[2]), (w[3], hi)]
            for s in spans:
                cuts = levels(*s)
                for p, q in zip(cuts, cuts[1:]):
                    k = [at(a, radius, p), at(b, radius, p), at(b, radius, q), at(a, radius, q)]
                    mesh.quad(*(k[::-1] if sign > 0 else k), shade_, e(q))
            if w:                               # between the round head and its highest point
                k = [at(a, radius, head(w, a)), at(b, radius, head(w, b)), at(b, radius, w[3]), at(a, radius, w[3])]
                k = k[::-1] if sign > 0 else k
                k = [q for i, q in enumerate(k) if math.dist(q, k[i - 1]) > 1e-4]       # a triangle beside the highest point
                if len(k) > 2:
                    (mesh.quad if len(k) == 4 else mesh.triangle)(*k, shade_, e(w[3]))
        if w:
            for ya, yb, up in ((w[2], w[2], 1), (head(w, a), head(w, b), -1)):
                k = [at(a, r, ya), at(a, outer, ya), at(b, outer, yb), at(b, r, yb)]
                mesh.quad(*(k if up < 0 else k[::-1]), color, e(max(ya, yb)))
    if stands is not None and shell and max(base, floor) < stands < spring and rest != MEASURED:
        for a, b in zip(fine, fine[1:]):        # top of the broken wall, hidden while the rebuilt part is shown
            if not any(abs((a + b) / 2 - w[0]) < w[1] and w[2] < stands < w[3] for w in windows):
                mesh.quad(at(a, r + .003, stands), at(b, r + .003, stands), at(b, outer - .003, stands), at(a, outer - .003, stands), color, MEASURED)
    for w in windows:
        for a, sign in ((w[0] - w[1], -1), (w[0] + w[1], 1)):
            k = [at(a, r, w[2]), at(a, outer, w[2]), at(a, outer, head(w, a)), at(a, r, head(w, a))]
            mesh.quad(*(k[::-1] if sign > 0 else k), color, e(w[3]))
    m = (8, 4)[lod]
    rise = np.linspace(0, math.pi / 2, m + 1)
    points = [[(x + r * math.cos(t) * math.cos(a), spring + r * math.sin(t), z + r * math.cos(t) * math.sin(a)) for t in rise] for a in angle[::-1]]
    normals = [[(-math.cos(t) * math.cos(a), -math.sin(t), -math.cos(t) * math.sin(a)) for t in rise] for a in angle[::-1]]
    grid(mesh, points, normals, inside, rest)
    if not shell:
        return None
    peak = max(spring + r + .3, top + .5)
    for a, b in zip(angle, angle[1:]):
        mesh.triangle(at(b, outer + .15, top), at(a, outer + .15, top), (x, peak, z), roof, HYPOTHETICAL)
        k = [at(a, r, top - .02), at(b, r, top - .02), at(b, outer + .15, top - .02), at(a, outer + .15, top - .02)]
        mesh.quad(*k, color, HYPOTHETICAL)
    if roof is TILES:
        count = max(6, round(math.pi * outer / (.55, 1.3)[lod]))
        for i in range(count):                  # rows of cover tiles; every second one ends half way, where they would meet
            a = angle[0] + (i + .5) * (angle[-1] - angle[0]) / count
            j = min(int((a - angle[0]) / (angle[1] - angle[0])), n - 1)     # on the flat faces of the cone, not on the true circle
            t = (a - angle[j]) / (angle[j + 1] - angle[j])
            foot = (1 - t) * np.array(at(angle[j], outer + .15, top)) + t * np.array(at(angle[j + 1], outer + .15, top))
            head_ = foot + (np.array((x, peak, z)) - foot) * (.93 if i % 2 else .55)
            across = np.array((-math.sin(a), 0, math.cos(a)))
            up = np.cross(head_ - foot, across)
            up *= np.sign(up[1]) / np.linalg.norm(up)
            cover(mesh, foot, head_, across, up, roof, HYPOTHETICAL, lod)
    return peak


def grid(mesh, points, normals, color, evidence):
    """patch(), turned round when the triangles would face away from their normals."""
    p, n = np.asarray(points, float), np.asarray(normals, float)
    i, j = p.shape[0] // 2, p.shape[1] // 2 - 1
    face = np.cross(p[i + 1 if i + 1 < len(p) else i - 1, j] - p[i, j], p[i, j + 1] - p[i, j]) * (1 if i + 1 < len(p) else -1)
    if face @ n[i, j] < 0:
        p, n = p[::-1], n[::-1]
    patch(mesh, p, n, color, evidence)


def arch_wall(mesh, x, z, half, r, crown, top, thick, base, lod, color, stands=None, rest=INFERRED, high=None):
    """Wall across the nave with the great arch in front of the apse; it faces west."""
    solid(mesh, west(x), z - half, z + half, base, high or top, thick, color, [hole(z - r, z + r, base, crown, rise=r)], stands, rest, lod=lod, cap=False)


def floor(mesh, x0, x1, z0, z1, y, color, evidence):
    mesh.quad((x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0), color, evidence)


def shape(mesh, points, y, color, evidence):
    """Flat convex figure on a floor. points: (x, z)."""
    p = np.asarray(points, float)
    turn = np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])
    p = p[::-1] if turn > 0 else p
    mesh.add(np.c_[p[:, 0], np.full(len(p), y), p[:, 1]], np.tile((0, 1.0, 0), (len(p), 1)), [(0, i, i + 1) for i in range(1, len(p) - 1)], color, evidence)


def ring(mesh, x, z, inner, outer, y, color, evidence, sides=16, start=0.0, end=2 * math.pi):
    t = np.linspace(start, end, sides + 1)
    for a, b in zip(t, t[1:]):
        shape(mesh, [(x + r * math.cos(k), z + r * math.sin(k)) for k, r in ((a, inner), (a, outer), (b, outer), (b, inner))], y, color, evidence)


def disc(mesh, x, z, r, y, color, evidence, sides=12, turn=0.0):
    shape(mesh, [(x + r * math.cos(turn + 2 * math.pi * k / sides), z + r * math.sin(turn + 2 * math.pi * k / sides)) for k in range(sides)], y, color, evidence)


def mosaic_field(mesh, x0, x1, z0, z1, y, colors, pattern, size, evidence):
    """Repeating patterns known from the church floors of Jordan. size: width of one figure in metres.
    scales: overlapping scales, each with a bud; octagons: octagons with squares between them; roundels: linked
    circles, each with a spot; buds: small flowers in a diagonal net; squares: chequer of squares set on their points."""
    ground, line, one, two, spot = colors
    nx, nz = max(1, round((x1 - x0) / size)), max(1, round((z1 - z0) / size))
    w, d = (x1 - x0) / nx, (z1 - z0) / nz
    r = min(w, d) / 2
    clip = lambda pts: [(min(max(a, x0), x1), min(max(b, z0), z1)) for a, b in pts]
    if pattern == 'scales':
        for j in range(2 * nz):                              # every row covers half of the one behind it
            for i in range(nx + j % 2):
                c, e = x0 + w * (i + (0 if j % 2 else .5)), z0 + d * j / 2
                k = [(c + w / 2 * math.cos(t), e + d / 2 * math.sin(t)) for t in np.linspace(0, math.pi, 9)]
                lift = y + .0006 * (2 * nz - j)
                shape(mesh, clip(k), lift, line, evidence)
                shape(mesh, clip([(c + (a - c) * .9, e + (b - e) * .9) for a, b in k]), lift + .0003, ground, evidence)
                if x0 < c < x1:
                    disc(mesh, c, min(e + d * .32, z1 - .05), r * .16, lift + .0005, (one, two)[(i + j) % 2], evidence, 6)
        return
    for i in range(nx):
        for j in range(nz):
            c, e, odd = x0 + w * (i + .5), z0 + d * (j + .5), (i + j) % 2
            if pattern == 'octagons':
                disc(mesh, c, e, r * 1.06, y + .002, line, evidence, 8, math.pi / 8)
                disc(mesh, c, e, r * .96, y + .004, ground, evidence, 8, math.pi / 8)
                disc(mesh, c, e, r * .66, y + .006, (one, two)[odd], evidence, 8, math.pi / 8)
                disc(mesh, c, e, r * .52, y + .008, ground, evidence, 8, math.pi / 8)
                disc(mesh, c, e, r * .26, y + .010, spot, evidence, 4, 0)
                if i and j:
                    disc(mesh, c - w / 2, e - d / 2, r * .30, y + .006, (two, one)[odd], evidence, 4, 0)
            elif pattern == 'roundels':
                ring(mesh, c, e, r * .84, r * 1.0, y + .004, line, evidence, 14)
                ring(mesh, c, e, r * .74, r * .84, y + .004, (one, two)[odd], evidence, 14)
                disc(mesh, c, e, r * .34, y + .006, (two, one)[odd], evidence, 8)
                disc(mesh, c, e, r * .17, y + .008, spot, evidence, 6)
                if i and j:
                    disc(mesh, c - w / 2, e - d / 2, r * .24, y + .006, spot, evidence, 4, 0)
            elif pattern == 'buds':
                for q in range(4):
                    a = q * math.pi / 2
                    disc(mesh, c + r * .24 * math.cos(a), e + r * .24 * math.sin(a), r * .20, y + .004, (one, two)[odd], evidence, 5, a)
                disc(mesh, c, e, r * .12, y + .006, spot, evidence, 5)
                shape(mesh, [(c - w / 2, e - .012), (c - w / 2 + .024, e), (c, e - d / 2 + .024), (c - .012, e - d / 2)], y + .002, line, evidence)
                shape(mesh, [(c + w / 2, e - .012), (c + w / 2 - .024, e), (c, e - d / 2 + .024), (c + .012, e - d / 2)], y + .002, line, evidence)
                shape(mesh, [(c - w / 2, e + .012), (c - w / 2 + .024, e), (c, e + d / 2 - .024), (c - .012, e + d / 2)], y + .002, line, evidence)
                shape(mesh, [(c + w / 2, e + .012), (c + w / 2 - .024, e), (c, e + d / 2 - .024), (c + .012, e + d / 2)], y + .002, line, evidence)
            elif pattern == 'squares':
                shape(mesh, [(c - w / 2, e), (c, e + d / 2), (c + w / 2, e), (c, e - d / 2)], y + .002, (one, two)[odd], evidence)
                shape(mesh, [(c - w * .3, e), (c, e + d * .3), (c + w * .3, e), (c, e - d * .3)], y + .004, ground, evidence)
                disc(mesh, c, e, r * .2, y + .006, spot, evidence, 4, 0)
            else:
                raise ValueError(pattern)


def braid(mesh, x0, x1, z0, z1, y, width, colors, evidence):
    """Border of two twisted strands, seen as a row of slanting strips, round a floor."""
    line, one, two = colors
    for (ax, az), (bx, bz) in (((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))):
        long = math.hypot(bx - ax, bz - az)
        n = max(2, round(long / (width * .8)))
        ux, uz = (bx - ax) / long, (bz - az) / long
        vx, vz = -uz, ux
        at = lambda s, t: (ax + ux * s + vx * t, az + uz * s + vz * t)
        shape(mesh, [at(0, 0), at(long, 0), at(long - width, width), at(width, width)], y, line, evidence)
        step = (long - 2 * width) / n
        for i in range(n):
            s = width + step * i
            shape(mesh, [at(s + step * .05, width * .18), at(s + step * .45, width * .12), at(s + step * .95, width * .82), at(s + step * .55, width * .88)], y + .002, (one, two)[i % 2], evidence)


def carpet(mesh, x0, x1, z0, z1, y, colors, nx, nz, evidence, border=.45, pattern=None, size=.6):
    """Mosaic floor with a border. Without a pattern: a net of diamonds, which stands for a floor whose design is not known,
    and is therefore never stronger evidence than hypothetical."""
    ground, line, one, two, spot = colors
    if pattern:
        floor(mesh, x0, x1, z0, z1, y + .004, ground, evidence)
        braid(mesh, x0 + .08, x1 - .08, z0 + .08, z1 - .08, y + .008, border * .6, (line, one, two), evidence)
        mosaic_field(mesh, x0 + border, x1 - border, z0 + border, z1 - border, y + .008, colors, pattern, size, evidence)
        return
    evidence = min(evidence, HYPOTHETICAL)
    b = border
    for k, (inset, color) in enumerate(((0, line), (.27 * b, ground), (.67 * b, one), (.84 * b, ground))):
        floor(mesh, x0 + inset, x1 - inset, z0 + inset, z1 - inset, y + .004 * (k + 1), color, evidence)
    w, d = (x1 - x0 - 2 * b) / nx, (z1 - z0 - 2 * b) / nz
    for i in range(nx):
        for j in range(nz):
            c, e = x0 + b + w * (i + .5), z0 + b + d * (j + .5)
            for s, lift, color in ((.46, .020, (one, two)[(i + j) % 2]), (.36, .024, ground), (.20, .028, spot)):
                mesh.quad((c - w * s, y + lift, e), (c, y + lift, e + d * s), (c + w * s, y + lift, e), (c, y + lift, e - d * s), color, evidence)


def revetment(mesh, face, u0, u1, y0, y1, colors, evidence, holes=(), slab_width=.9, off=.03, lod=0):
    """Marble facing on a wall: plinth, upright slabs in turn of two colours with fine joints, and a thin cornice.
    Openings are left free. face: the wall's surface, facing into the room."""
    slabs, second, edge = colors
    n = max(1, round((u1 - u0) / slab_width))
    marks = sorted({*np.linspace(u0, u1, n + 1), *(h[k] for h in holes for k in 'ab' if u0 < h[k] < u1)})
    plinth, cornice = y0 + min(.25, .15 * (y1 - y0)), y1 - .10
    for a, b in zip(marks, marks[1:]):
        if b - a < .02:
            continue
        m = (a + b) / 2
        over = [h for h in holes if h['a'] < m < h['b']]
        low = max([y0] + [h['y1'] for h in over if h['y0'] <= y0 + .1])
        high = min([y1] + [h['y0'] for h in over if h['y0'] > y0 + .1])
        color = (slabs, second)[int((m - u0) / (u1 - u0) * n) % 2]
        for s, t, deep, shade_ in ((y0, plinth, off + .02, edge), (plinth, cornice, off, color), (cornice, y1, off + .04, edge)):
            s, t = max(s, low), min(t, high)
            if t - s < .02:
                continue
            g = .003 if shade_ is color else 0
            face.quad(mesh, ((a + g, s, deep), (b - g, s, deep), (b - g, t, deep), (a + g, t, deep)), shade_, evidence)
            if not lod:
                face.quad(mesh, ((a, t, deep), (b, t, deep), (b, t, 0), (a, t, 0)), edge, evidence)
                face.quad(mesh, ((a, s, 0), (b, s, 0), (b, s, deep), (a, s, deep)), edge, evidence)


def box(mesh, x0, x1, y0, y1, z0, z1, color, evidence):
    mesh.box((min(x0, x1), y0, min(z0, z1)), (max(x0, x1), y1, max(z0, z1)), color, evidence)


def ground(mesh, inner, outer, y, color):
    """Seen only in the 3D viewer: at the site the real ground is there. inner, outer: (x0, x1, z0, z1)."""
    a, b, c, d = inner
    p, q, r, s = outer
    for x0, x1, z0, z1 in ((p, q, d, s), (p, q, r, c), (p, a, c, d), (b, q, c, d)):
        xs, zs = np.linspace(x0, x1, max(1, round((x1 - x0) / 8)) + 1), np.linspace(z0, z1, max(1, round((z1 - z0) / 8)) + 1)
        for i, j in zip(xs, xs[1:]):
            for k, m in zip(zs, zs[1:]):
                mesh.quad((i, y, m), (j, y, m), (j, y, k), (i, y, k), color, CONTEXT)


def skirt(mesh, x0, x1, z0, z1, color, depth=1.0, top=.0):
    """The walls go on below today's ground, so that nothing behind them shows under their edge."""
    for face, u0, u1 in ((south(z1), x0, x1), (north(z0), x0, x1), (east(x1), z0, z1), (west(x0), z0, z1)):
        cuts = np.linspace(u0, u1, max(2, round((u1 - u0) / 3)) + 1)
        for a, b in zip(cuts, cuts[1:]):
            face.quad(mesh, ((a, -depth, -.02), (b, -depth, -.02), (b, top, -.02), (a, top, -.02)), color, PLATFORM)


def place(mesh, origin, turn):
    """Move the church point origin (x, y, z) to 0 and turn it so that the visitor's view runs along -Z.
    turn: degrees; 0 looks from the south, 90 from the west (east is then away from the visitor)."""
    c, s = round(math.cos(math.radians(turn)), 9), round(math.sin(math.radians(turn)), 9)
    m = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    mesh.v = [(v - np.asarray(origin, float)) @ m.T for v in mesh.v]
    mesh.n = [n @ m.T for n in mesh.n]


def finish(mesh, lod, roughness, limit=(1.2, 3.2), light=160):
    """Shading; light: lowest value indoors, for light that comes back from walls and floors."""
    out = shade(mesh, limit[lod], roughness)
    out[4][:, 0] = np.maximum(out[4][:, 0], light)
    return out


def sound(v, n, c, f):
    """Nothing broken and no surface inside out."""
    assert np.isfinite(v).all() and f.max() < len(v)
    tri = v[f]
    face = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    flipped = (np.einsum('ij,ij->i', face, n[f].mean(1)) < 0) & (np.linalg.norm(face, axis=1) > 1e-7)
    assert flipped.mean() < .002, f'{flipped.sum()} of {len(f)} triangles face the wrong way'


def save(folder, build, check, name, script):
    """Both levels of detail, checked and written. build(lod) returns what finish() returns."""
    from concurrent.futures import ProcessPoolExecutor
    folder.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(2) as pool:
        lods = list(pool.map(build, (0, 1)))
    for item in lods:
        sound(*item[:4])
        check(*item[:4])
    write_glb(folder / 'model.glb', lods, {
        'license': 'Original geometry for TouRathi, from published measurements and openly licensed photographs',
        'evidence': 'COLOR_0 alpha: 255 measured, 170 inferred, 85 hypothetical, 40 surviving platform, 0 viewer-only ground',
        'detail': 'TEXCOORD_0: x ambient occlusion, y roughness'}, name, script)
    print('model.glb', (folder / 'model.glb').stat().st_size, 'bytes; triangles', [len(x[3]) for x in lods])


def roof_face(mesh, points, lod, evidence=HYPOTHETICAL, color=TILES, under=TIMBER, thick=.12, spacing=.45, ribs=True):
    """One flat, convex face of a tiled roof. points: anticlockwise from outside, the eave first (0 to 1)."""
    p = np.asarray(points, float)
    n = np.cross(p[1] - p[0], p[2] - p[0])
    n /= np.linalg.norm(n)
    for i in range(1, len(p) - 1):
        mesh.triangle(p[0], p[i], p[i + 1], color, evidence)
        q = p - n * thick
        mesh.triangle(q[0], q[i + 1], q[i], under, evidence)
    mesh.quad(p[0] - n * thick, p[1] - n * thick, p[1], p[0], color, evidence)
    if not ribs:
        return
    spacing *= (1, 2.4)[lod]
    along = p[1] - p[0]
    length = np.linalg.norm(along)
    along /= length
    up = np.cross(n, along)
    flat = np.c_[(p - p[0]) @ along, (p - p[0]) @ up]

    def reach(u):
        """Where a line up the slope enters and leaves the face."""
        ys = []
        for a, b in zip(flat, np.roll(flat, -1, 0)):
            if (a[0] - u) * (b[0] - u) < 0:
                ys.append(a[1] + (b[1] - a[1]) * (u - a[0]) / (b[0] - a[0]))
        return (max(0, min(ys)), max(ys)) if len(ys) > 1 else (0, 0)
    lo, hi = flat[:, 0].min(), flat[:, 0].max()
    for u in np.arange(lo + spacing / 2, hi, spacing):
        t0, t1 = reach(u)
        if t1 - t0 > .3:
            foot = p[0] + along * u
            cover(mesh, foot + up * t0, foot + up * t1, along, n, color, evidence, lod)


def turned(mesh, part, degrees, move=(0, 0, 0)):
    """Add a separately built part, turned about the vertical (anticlockwise from above) and then moved."""
    a = math.radians(degrees)
    c, s = math.cos(a), math.sin(a)
    m = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    for v, n, k, f in zip(part.v, part.n, part.c, part.f):
        mesh.v.append(v @ m.T + np.asarray(move, float))
        mesh.n.append(n @ m.T)
        mesh.c.append(k)
        mesh.f.append(f + mesh.count)
    mesh.count += part.count
