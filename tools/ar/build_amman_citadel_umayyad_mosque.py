"""Build assets/ar/amman-citadel-umayyad-mosque/model.glb: the Umayyad congregational mosque on the Amman Citadel.

Plan, sections and front: A. Almagro and P. Jimenez, ADAJ 44 (2000), figs. 2, 9 and 10. The door that was put up again and the
column bases: measured in eight photographs of 2010 to 2026 that were solved together against the plan.
Numbers and sources: docs/ar/research/amman-citadel-umayyad-mosque.md
Usage: python tools/ar/build_amman_citadel_umayyad_mosque.py
"""
import math
from pathlib import Path

import numpy as np

from build_zarqa_hammam_as_sarah import arch
from church import CONTEXT, HYPOTHETICAL, INFERRED, JOINTS, MEASURED, TIMBER, Face, Mesh, around, box, finish, floor, grid, hole, planks, save, solid
from qaa import paving, stones

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'amman-citadel-umayyad-mosque'

# 0 is the middle of the central door on the outer face of the north wall, at floor level. The visitor stands on the square north of the
# mosque and looks south: +X is west (his right), +Z is north, +Y up.
NE, NW, SE, SW = (-16.6, 0), (16.87, 0), (-17.3, -33.1), (16.65, -33.1)       # outer corners, without the buttresses
SOUTH, QIBLA, WALL = -33.1, -31.82, 1.25
DOORS = (-9.25, 0, 9.25)
OPEN, OPEN_H, LINTEL = .79, 3.29, 4.04
FOOT, SILL, BEAM, WIDER, BACK_TOP = 3.29, 2.24, .5, 1.27, 3.38        # blocks on the columns; foot of the columns; depth of the door frame; door behind it; back of the wall today
ROWS = (-4.85, -9.1, -12.6, -16.12, -20.0, -24.11, -28.12)                    # rows of columns, from north to south
LINES = ((-11.58, -11.67, -11.71, -11.8, -11.85, -11.91, -11.97), (-6.94, -7.04, -7.09, -7.17, -7.22, -7.29, -7.35), (-2.51, -2.59, None, None, -2.73, -2.79, -2.81),
         (2.42, 2.34, None, None, 2.2, 2.23, 2.09), (6.94, 6.89, 6.85, 6.81, 6.77, 6.68, 6.68), (11.4, 11.37, 11.36, 11.33, 11.32, 11.1, 11.28))
RUNS = (-11.78, -7.15, -2.69, 2.26, 6.8, 11.32)                               # middle of each line, for the walls on top of the arches
# (line, row) -> height up to which the column is there today; every other one shows only its base or a rough block.
STANDS = {(1, 0): 9, **{k: .82 for k in ((0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (1, 2), (1, 3), (3, 1), (5, 0), (5, 1))}}
BASE, SHAFT, ABACUS, IMPOST = (.375, .2), .27, 2.67, 3.03
PORCH_Z, PORCH_X = 4.85, (-11.5, -7.35, -2.7, 2.42, 11.4)                # modern row of column stumps in front of the door
STEPS, TREAD, EDGE, FALL = 8, .505, 6.67, .1                        # the terrace falls a little towards the steps
# --- Read off the excavators' drawing, their own proposal ---
CROWN, SPRING, TOP, ROOF, CORNICE, PANEL = 5.0, 5.3, 7.0, 7.4, 7.1, 5.87
MIHRAB, NICHE, NICHE_Z = -.36, 1.45, -32.49
MERLON, PITCH = .83, .875
LEVELS = (-FALL, -.33, -.57, -.79, -1.03, -1.27, -1.515, -1.755, -1.935)       # edge of the terrace, the steps, the ground at their foot
GROUND = LEVELS[-1]

SHAFTS = (222, 204, 170)                   # columns, without rows of blocks
NEW_STEP, OLD_STEP = (204, 184, 150), (178, 158, 126)     # four repaired steps above, four old and darker ones below
OLD_TREAD = (198, 180, 148)                  # their tops, worn clean and bright
CLEFT = (120, 104, 80)                      # earth and shade between two stones of the steps
RIB = (200, 172, 136)                       # raised lines of the carving
WORN = (190, 160, 124)                      # weathered backs of the small arches, darker than the rest in every photograph
STONE, LIGHT, RUBBLE, PLASTER, FLOOR, DARK = (218, 192, 152), (230, 210, 174), (206, 178, 138), (234, 220, 196), (208, 192, 164), (74, 62, 50)
JOINTS.update({STONE: (178, 150, 110), LIGHT: (196, 172, 134), RUBBLE: (160, 132, 96), PLASTER: (218, 202, 176)})
EARTH = (214, 196, 160)
ROUGHNESS = {TIMBER: .8, SHAFTS: .88, NEW_STEP: .9, OLD_STEP: .95, CLEFT: .97, OLD_TREAD: .95, WORN: .92, RIB: .88, STONE: .86, LIGHT: .82, RUBBLE: .92, PLASTER: .85, FLOOR: .92, DARK: .95, EARTH: .97, **{JOINTS[c]: .92 for c in (STONE, LIGHT, RUBBLE, PLASTER)}}

ahead = lambda z: Face((0, 0, z), (1, 0, 0), (0, 0, 1))
behind = lambda z: Face((0, 0, z), (1, 0, 0), (0, 0, -1))
right = lambda x: Face((x, 0, 0), (0, 0, 1), (1, 0, 0))
left = lambda x: Face((x, 0, 0), (0, 0, 1), (-1, 0, 0))


def bow(a, b, foot=IMPOST, top=CROWN, evidence=None):
    """Arch between two columns: a little pointed; narrow ones start higher so that all end at one height."""
    half = (b - a) / 2
    rise = min(half * 1.05, top - foot)
    return hole(a, b, foot, top, rise=rise, evidence=evidence, shape='pointed' if rise >= half else 'oval')


def merlons(mesh, face, a, b, y, lod, deep=.3):
    """Stepped teeth along the edge of the roof."""
    n = max(1, round((b - a) / PITCH))
    for i in range(n):
        c = a + (b - a) * (i + .5) / n
        for w, y0, y1 in (((.31, 0, .28), (.23, .28, .56), (.14, .56, MERLON)) if not lod else ((.23, 0, MERLON),)):
            face.box(mesh, c - w, c + w, y + y0, y + y1, -deep, 0, PLASTER, HYPOTHETICAL, True)


def cornice(mesh, face, a, b, d=0.0):
    face.box(mesh, a, b, CORNICE, CORNICE + .13, d, d + .08, LIGHT, HYPOTHETICAL), face.box(mesh, a, b, CORNICE + .13, ROOF + .03, d - .03, d + .16, LIGHT, HYPOTHETICAL, True)


def column(mesh, x, z, stand, lod):
    sides = (16, 6)[lod]
    w, h = BASE
    box(mesh, x - w, x + w, 0, h, z - w, z + w, SHAFTS, MEASURED)
    cuts = [(h, min(max(stand, h), ABACUS), MEASURED), (min(max(stand, h), ABACUS), ABACUS, INFERRED)]
    for a, b, e in cuts:
        if b - a > .01:
            mesh.lathe(x, z, [(a, SHAFT), (b, SHAFT)], SHAFTS, e, sides)
    if stand and stand < ABACUS:                                          # its present top would show as a hole when the rest is hidden
        mesh.lathe(x, z, [(stand, SHAFT), (stand + .002, .01)], SHAFTS, MEASURED, sides)
    e = MEASURED if stand > IMPOST else INFERRED
    head = [(ABACUS - .1, SHAFT + .002), (ABACUS - .06, SHAFT + .05), (ABACUS - .03, SHAFT + .05), (ABACUS, SHAFT + .09)]
    mesh.lathe(x, z, head[::3] if lod else head, SHAFTS, e, sides)
    box(mesh, x - w, x + w, ABACUS, IMPOST, z - w, z + w, SHAFTS, e)


def rod(mesh, face, line, width, d, high, color, evidence):
    """Raised line of the carving with a sharp crest. line: its middle as (u, y); d: the ground it stands on."""
    line = np.asarray(line, float)
    closed = len(line) > 3 and np.linalg.norm(line[0] - line[-1]) < 1e-6
    way = np.gradient(np.vstack([line[-2], line, line[1]]), axis=0)[1:-1] if closed else np.gradient(line, axis=0)
    way /= np.linalg.norm(way, axis=1)[:, None] + 1e-9
    side = np.stack([-way[:, 1], way[:, 0]], 1) * width
    put = lambda q, h: np.outer(q[:, 0], face.a) + np.outer(q[:, 1], (0, 1.0, 0)) + face.o + face.n * h
    crest = put(line, d + high)
    for k in (-1, 1):
        foot, lean = put(line + side * k, d), np.outer(side[:, 0] * k / width, face.a) + np.outer(side[:, 1] * k / width, (0, 1.0, 0))
        n = lean * high + face.n * width
        n /= np.linalg.norm(n, axis=1)[:, None]
        grid(mesh, np.stack([foot, crest], 1), np.stack([n, n], 1), color, evidence)


def oval(x, y, a, b, n, t0=0.0, t1=2 * math.pi):
    return [(x + a * math.cos(t), y + b * math.sin(t)) for t in np.linspace(t0, t1, n + 1)]


def chord(p, way, inside, reach=1.2, steps=96):
    """The longest stretch of a straight line that lies inside a figure."""
    t = [k for k in np.linspace(-reach, reach, steps * 2 + 1) if inside(p[0] + way[0] * k, p[1] + way[1] * k)]
    return [(p[0] + way[0] * k, p[1] + way[1] * k) for k in (t[0], t[-1])] if len(t) > 3 else None


def carving(name, fine):
    """Lines (points, half width) of one motif, simplified after photograph 89. Metres from the middle of the panel or of the round head. fine: short pieces for round lines."""
    n = 16 if fine else 9
    if name in ('lattice', 'net'):                       # double bands that cross
        inside = (lambda x, y: abs(x) < .155 and -.12 < y < .45) if name == 'lattice' else (lambda x, y: math.hypot(x, y) < .205)
        out = []
        for a in (35, 125):
            w = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])
            for k in np.arange(-7, 8) * .092:
                for o in (-.014, .014) if fine else (0,):
                    q = chord(np.array([-w[1], w[0]]) * (k + o) + (0, .165 if name == 'lattice' else 0), w, inside)
                    if q:
                        out.append((q, .010 if fine else .016))
        return out
    if name == 'scales':                                 # bows one above the other, like fish scales
        out = []
        for x, y in ((.055, .33), (-.07, .20), (.075, .10), (-.05, -.03), (.09, -.13), (-.09, -.22)):
            for r in (.035, .063, .091, .119) if fine else (.05, .1):
                q = [(u, v) for u, v in oval(x, y, r, r, n, 0, math.pi) if abs(u) < .165]
                if len(q) > 2:
                    out.append((q, .009 if fine else .014))
        return out
    if name == 'loops':                                  # two ovals knotted together
        up, low = (0, .11, .085, .15), (.01, -.29, .095, .16)
        out = [(oval(x, y, a + o, b + o, n), .010) for x, y, a, b in (up, low) for o in ((0, .032) if fine else (.015,))]
        return out + [([(-.13, -.03), (-.05, -.065), (.05, -.11), (.13, -.16)], .012), ([(.13, -.03), (.05, -.065), (-.05, -.11), (-.13, -.16)], .012)]
    if name == 'leaf':                                   # palm branch
        out = [([(0, -.16), (.012, .05), (.02, .28), (.01, .49)], .012)]
        for i in range(7 if fine else 5):
            y, k = -.10 + (.078 if fine else .11) * i, 1 if i < 6 else .7
            for s in (-1, 1):
                out.append(([(.012, y), (.012 + s * .055 * k, y + .055), (.012 + s * .115 * k, y + .085), (.012 + s * .150 * k, y + .080)], .021 if fine else .026))
        return out
    if name == 'medallion':                              # round flower in a ring
        out = [(oval(0, -.02, .145, .145, n + 4), .011)]
        for i in range(6):
            t = math.pi / 3 * i + .3
            c, w = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
            out.append(([tuple(np.array([0, -.02]) + c * a + w * b) for a, b in ((.02, 0), (.055, .030), (.095, .028), (.122, 0), (.095, -.026), (.055, -.012))], .009))
        return out + [(oval(0, -.02, .016, .016, 6), .010)]
    if name == 'whirl':                                  # wheel with bent spokes
        out = [(oval(0, -.01, r, r, n + 4), .009) for r in ((.17, .20) if fine else (.185,))]
        for i in range(7):
            t = 2 * math.pi * i / 7
            out.append(([(q * math.cos(t + 7.5 * q), -.01 + q * math.sin(t + 7.5 * q)) for q in np.linspace(.02, .162, 6 if fine else 4)], .012))
        return out
    if name == 'veins':                                  # stem with a scroll on both sides under two bows
        out = [([(0, -.19), (0, 0), (0, .06)], .012), *[(oval(0, 0, r, r, n, .15, math.pi - .15), .009) for r in ((.165, .195) if fine else (.18,))]]
        for s in (-1, 1):
            out.append(([(s * (.088 + (.082 - .011 * t) * math.cos(t)), -.055 + (.082 - .011 * t) * math.sin(t)) for t in np.linspace(math.pi, -1.2 * math.pi, 15 if fine else 9)], .010))
            out.append(([(0, .06), (s * .05, .10), (s * .11, .10)], .012))
        return out
    if name == 'rosette':                                # four leaves crosswise
        out = [(oval(0, 0, .195, .195, n + 4), .009)] if fine else []
        for i in range(4):
            t = math.pi / 4 + i * math.pi / 2
            c, w = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
            out += [([tuple(c * .02), tuple(c * .17)], .010), ([tuple(c * a + w * b) for a, b in ((.03, 0), (.08, .05), (.13, .042), (.175, 0), (.13, -.042), (.08, -.05), (.03, 0))], .010)]
        return out
    return []


def carve(mesh, face, name, u, y, d, evidence, high=.022):
    for line, width in carving(name, evidence == MEASURED):
        rod(mesh, face, [(u + a, y + b) for a, b in line], width, d, high, RIB, evidence)


def wreath(mesh, face, c, cy, r, y0, wide, evidence):
    """Short leaves cut into the stone round a small arch."""
    for t in np.linspace(-.42, math.pi + .42, 30):
        s = 1 if t < math.pi / 2 else -1
        q = np.array([c + r * math.cos(t), cy + r * math.sin(t)])
        way = np.array([math.cos(t), math.sin(t)]) * .75 + np.array([-math.sin(t), math.cos(t)]) * s
        q = [q - way * .024, q, q + way * .024]
        if all(y0 + .01 < p[1] and abs(p[0] - c) < wide for p in q):
            rod(mesh, face, q, .011, .0, .012, LIGHT, evidence)


def horseshoe(mesh, face, c, u0, u1, y0, y1, r, cy, deep, evidence, lod, name=None, ring=.1):
    """Block with a round head cut into it that is wider than the opening below, and a ring of cut arch stones around it."""
    low = -math.asin((cy - y0) / r)
    n = (20, 10)[lod]
    ts = set(np.linspace(low, math.pi - low, n + 1)) | {math.atan2(y1 - cy, k - c) for k in (u0, u1)}
    ts |= {t for k in (u0, u1) for t in [math.atan2(y0 - cy, k - c)] if low < t < 0} | {t + 2 * math.pi for k in (u0, u1) for t in [math.atan2(y0 - cy, k - c)] if low < math.pi - (t + 2 * math.pi) < 0}
    ts = sorted(ts)

    def edge(t):
        k = [((u1 if math.cos(t) > 0 else u0) - c) / math.cos(t)] if abs(math.cos(t)) > 1e-9 else []
        if abs(math.sin(t)) > 1e-9:
            k.append(((y1 if math.sin(t) > 0 else y0) - cy) / math.sin(t))
        return max(r, min(k))

    at = lambda t, k, d: (c + k * math.cos(t), cy + k * math.sin(t), d)
    steps = ((0, 0), (.022, .012), (.045, -.012), (ring, -.004), (ring + .012, .008), (ring + .024, 0)) if not lod else ((0, 0),)
    for i, (t, q) in enumerate(zip(ts, ts[1:])):
        e, g = edge(t), edge(q)
        rows = [(min(r + k, e), min(r + k, g), d) for k, d in steps]
        for (a, b, d), (a1, b1, d1) in zip(rows, rows[1:]):
            if a1 - a > 1e-5 or b1 - b > 1e-5:
                face.quad(mesh, (at(t, a, d), at(t, a1, d1), at(q, b1, d1), at(q, b, d)), WORN if d < 0 or d1 < 0 else LIGHT, evidence)
        a, b, _ = rows[-1]
        if e - a > 1e-5 or g - b > 1e-5:
            k = (at(t, a, 0), at(t, e, 0), at(q, g, 0), at(q, b, 0))
            face.quad(mesh, k if e - a > 1e-5 else k[1:] + k[:1], LIGHT, evidence)      # an edge without length must not come first
        if not lod and i % 2 == 0 and min(e, g) > r + ring:                       # joints of the arch stones
            m = .16 * (q - t)
            face.quad(mesh, (at(t - m, r + .05, .003), at(t - m, r + ring, .003), at(t + m, r + ring, .003), at(t + m, r + .05, .003)), WORN, evidence)
        k, o = (at(t, r, 0), at(q, r, 0), at(q, r, -deep), at(t, r, -deep)), (t + q) / 2
        face.quad(mesh, k, LIGHT, evidence)
    full = np.linspace(low, low + 2 * math.pi, (31, 11)[lod])                       # sunk back of the head
    reach = [min(r, (cy - y0) / max(1e-9, -math.sin(t))) if math.sin(t) < 0 else r for t in full]
    if face.n @ np.cross(face.a, [0, 1.0, 0]) > 0:
        full, reach = full[::-1], reach[::-1]
    pts = np.array([[face.o + face.a * (c + k * m * math.cos(t)) - face.n * deep + [0, cy + k * m * math.sin(t), 0] for k in (0, 1)] for t, m in zip(full, reach)])
    grid(mesh, pts, np.broadcast_to(face.n, pts.shape), WORN, evidence)
    if name and not lod:
        carve(mesh, face, name, c, cy, -deep, evidence, .02)
    if ring > .06 and evidence == MEASURED and not lod:
        wreath(mesh, face, c, cy, r + ring + .045, y0, min(u1 - c, c - u0) - .02, evidence)


def pillar(mesh, face, x, evidence, lod, y0=SILL, y1=FOOT):
    p = face.o + face.a * x - face.n * .05
    mesh.lathe(p[0], p[2], [(y0 + .06, .062), (y1 - .07, .058)], LIGHT, evidence, (12, 6)[lod])


def small_arches(mesh, z, p, q, middles, motifs, evidence, lod, frame):
    """A stretch of the row of small arches. The columns stand in front of a sunk back; blocks with round heads lie on them."""
    g, deep, top = ahead(z), .126 + z, LINTEL - .1
    back = ahead(-.128)
    edge = .08 if frame else 0
    back.quad(mesh, ((p, SILL, 0), (q, SILL, 0), (q, FOOT, 0), (p, FOOT, 0)), WORN, evidence)
    if frame:
        for a, b in ((p, p + edge), (q - edge, q)):                            # upright strips with a row of small holes
            g.box(mesh, a, b, SILL, FOOT, -deep, 0, LIGHT, evidence)
            for k in range(14 if not lod else 0):
                y, m = SILL + .06 + k * .07, (a + b) / 2
                g.quad(mesh, ((m - .018, y, .002), (m + .018, y, .002), (m + .018, y + .03, .002), (m - .018, y + .03, .002)), WORN, evidence)
    posts = sorted(x for c in middles for x in (c - .28, c + .28))
    groups = []                                                             # neighbouring columns share a foot and a head
    for x in posts:
        if groups and x - groups[-1][-1] < .36 and not any(abs((x + groups[-1][-1]) / 2 - c) < .05 for c in middles):
            groups[-1].append(x)
        else:
            groups.append([x])
        pillar(mesh, g, x, evidence, lod)
    for k in groups:
        a, b = max(k[0] - .1, p), min(k[-1] + .1, q)
        g.box(mesh, a, b, SILL, SILL + .06, -deep, .02, LIGHT, evidence), g.box(mesh, a, b, FOOT - .07, FOOT, -deep, .02, LIGHT, evidence)
        if len(k) > 1 and k[-1] - k[0] > .2 and not lod:                       # ribs between a pair of columns
            m = (k[0] + k[-1]) / 2
            for o in (-.035, .035):
                back.box(mesh, m + o - .012, m + o + .012, SILL + .06, FOOT - .07, 0, .03, LIGHT, evidence)
    for i, c in enumerate(middles):
        low, head = motifs[i]
        back.quad(mesh, ((c - .175, SILL, .025), (c + .175, SILL, .025), (c + .175, FOOT, .025), (c - .175, FOOT, .025)), WORN, evidence)
        if low and not lod:
            carve(mesh, back, low, c, (SILL + FOOT) / 2, .025, evidence)
        for s in (-1, 1):
            Face(back.o + [c + s * .175, 0, 0], np.array([0, 0, 1.0]), np.array([s, 0, 0.0])).quad(mesh, ((0, SILL, 0), (.025, SILL, 0), (.025, FOOT, 0), (0, FOOT, 0)), WORN, evidence)
        u0 = p if i == 0 else (middles[i - 1] + c) / 2
        u1 = q if i == len(middles) - 1 else (middles[i + 1] + c) / 2
        horseshoe(mesh, g, c, u0, u1, FOOT, top, .24, FOOT + .17, deep, evidence, lod, head)
    if not middles:
        g.box(mesh, p, q, SILL, top, -deep, 0, LIGHT, evidence)
    # Band with a row of small teeth cut into it.
    g.box(mesh, p, q, top, LINTEL, -deep, .02, LIGHT, evidence)
    g.box(mesh, p, q, LINTEL - .02, LINTEL, 0, .05, LIGHT, evidence)
    n = round((q - p) / .075)
    for i in range(n if not lod else 0):
        a, b, y, d = p + (q - p) * i / n, p + (q - p) * (i + 1) / n, LINTEL - .02, .05
        m = (a + b) / 2
        g.quad(mesh, ((m, top + .015, d), (b, y, d), (a, y, d), (a, y, d)), LIGHT, evidence)
        for u in ((a, m), (m, b)):
            ends = [(u[0], y if u[0] == a else top + .015), (u[1], y if u[1] == b else top + .015)]
            g.quad(mesh, ((*ends[0], .02), (*ends[1], .02), (*ends[1], d), (*ends[0], d)), WORN, evidence)


# What each small arch of the standing part shows, from left to right: panel, round head.
CARVED = {-4.42: ('lattice', 'net'), -3.56: ('scales', None), -2.615: ('loops', None), -1.67: ('leaf', 'rosette'),
          1.67: ('medallion', 'whirl'), 2.615: ('medallion', None), 3.56: (None, 'veins'), 4.42: (None, None)}


def wings(mesh, d, lod):
    """Two plank wings that stand open behind the door frame. Nothing of them was found."""
    t = math.radians(68)
    for s in (-1, 1):
        way = np.array([-s * math.cos(t), 0, -math.sin(t)])
        out = np.array([s * math.sin(t), 0, -math.cos(t)])
        g = Face(np.array([d + s * (OPEN + .02), 0, -BEAM - .04]), way, -out)
        g.box(mesh, 0, OPEN - .01, .03, OPEN_H - .02, -.05, 0, TIMBER, HYPOTHETICAL, True)
        if lod:
            continue
        for y in (.35, 1.6, 2.85):
            g.box(mesh, .04, OPEN - .05, y - .07, y + .07, 0, .03, TIMBER, HYPOTHETICAL, True)
        for f, z in ((g, .002), (Face(g.o, g.a, -g.n), .052)):
            for k in range(1, 5):
                u = OPEN * k / 5
                f.quad(mesh, ((u - .006, .03, z), (u + .006, .03, z), (u + .006, OPEN_H - .02, z), (u - .006, OPEN_H - .02, z)), DARK, HYPOTHETICAL)


def north_front(mesh, lod):
    """The front towards the square. Its middle part was put up again from found pieces; that part gives the pattern for the rest."""
    a, b = NE[0], NW[0]
    outline = lambda top: ((a, 0), (-5.6, 0), (-5.59, 1.82), (-5.51, 1.82), (-5.5, 2.0), (-5.34, 2.0), (-5.33, SILL), (-5.04, SILL), (-5.03, FOOT), (-4.84, FOOT), (-4.83, top),
                           (4.86, top), (4.87, FOOT), (5.1, FOOT), (5.11, SILL), (5.32, SILL), (5.33, 2.0), (5.51, 2.0), (5.52, 1.82), (5.59, 1.82), (5.6, 0), (b, 0))
    way = lambda half, y0, y1: [hole(d - half, d + half, y0, y1, evidence=MEASURED if d == 0 else None) for d in DOORS]
    f, rear = ahead(0), ahead(-BEAM)
    for half, g, thick, y in ((OPEN, f, BEAM, SILL), (WIDER, rear, WALL - BEAM, BACK_TOP)):      # frame of the doors in front, wider behind
        piers = [a, *[d + s * half for d in DOORS for s in (-1, 1)], b]
        for p, q in zip(piers[::2], piers[1::2]):
            solid(mesh, g, p, q, -.02, y, thick, STONE if g is f else RUBBLE, (), outline(BACK_TOP), INFERRED, ends=True, lod=lod, cap=False, inside=g is rear)
    solid(mesh, ahead(-.13), a, b, SILL, LINTEL, BEAM - .13, STONE, way(OPEN, SILL, OPEN_H), outline(LINTEL), INFERRED, lod=lod, inside=False)
    behind(-BEAM).quad(mesh, ((-4.83, BACK_TOP, 0), (4.86, BACK_TOP, 0), (4.86, LINTEL, 0), (-4.83, LINTEL, 0)), LIGHT, MEASURED)      # back of the thin upper part
    solid(mesh, rear, a, b, BACK_TOP, LINTEL, WALL - BEAM, RUBBLE, [hole(d - WIDER, d + WIDER, BACK_TOP, 3.75, evidence=INFERRED) for d in DOORS], None, INFERRED, lod=lod, cap=False)
    fans = [hole(d - OPEN, d + OPEN, LINTEL, LINTEL + OPEN, rise=OPEN, evidence=HYPOTHETICAL) for d in DOORS]
    solid(mesh, f, a, b, LINTEL, ROOF, WALL, LIGHT, fans, None, HYPOTHETICAL, lod=lod, cap=False)
    # Strips that stand out a little; they end under a smooth band.
    strips = [(a - .05, -15.2), (-11.98, -10.94), (-7.51, -6.47), (-3.14, -2.11), (2.11, 3.14), (6.47, 7.51), (10.93, 11.97), (15.45, b + .05)]
    middles = [x for d in (DOORS[0], DOORS[2]) for x in (d - 1.67, d + 1.67)] + [*CARVED] + [s * x for s in (-1, 1) for x in (5.25, 6.05, 6.99, 11.45, 12.6, 13.4, 14.2, 15.0)] + [-15.9, 16.18]
    joint = sorted({a - .05, *[d + s * WIDER for d in DOORS for s in (-1, 1)], *[x for p in strips for x in p], b + .05, -4.83, 4.86})
    cycle = [('leaf', 'rosette'), ('medallion', 'whirl'), ('lattice', 'veins'), ('loops', None), ('scales', 'net')]
    for p, q in zip(joint, joint[1:]):
        m = (p + q) / 2
        if q - p < .02 or any(abs(m - d) < WIDER for d in DOORS):
            continue
        e = MEASURED if abs(m) < 4.8 else INFERRED
        d = .13 if any(x0 - .01 < m < x1 + .01 for x0, x1 in strips) else 0
        if d:
            f.box(mesh, p, q, 0, SILL, 0, d, STONE, e), f.box(mesh, p, q, LINTEL, PANEL, 0, d, LIGHT, HYPOTHETICAL)
        inside = sorted(c for c in middles if p + .24 < c < q - .24)
        small_arches(mesh, d, p, q, inside, [CARVED.get(c) or cycle[round(abs(c) * 3) % 5] for c in inside], e, lod, bool(d))
        for y0, y1, out in ((1.82, 1.91, .05), (1.91, 2.0, .1)):
            g = ahead(d)
            cuts = sorted({p, q, *[x for x in (-5.51, 5.51) if p < x < q]})
            for u, v in zip(cuts, cuts[1:]):
                g.box(mesh, u, v, y0, y1, -d, out, LIGHT, MEASURED if abs(u + v) / 2 < 5.51 else INFERRED)
    for x in (-4.97, 4.99):                                                                   # a last column stands alone at each end
        pillar(mesh, f, x, MEASURED, lod)
        f.box(mesh, x - .1, x + .1, SILL, SILL + .062, -.126, .021, LIGHT, MEASURED), f.box(mesh, x - .1, x + .1, FOOT - .072, FOOT, -.126, .021, LIGHT, MEASURED)
    f.box(mesh, a - .05, b + .05, PANEL, ROOF, 0, .13, LIGHT, HYPOTHETICAL)
    for d in DOORS:
        wings(mesh, d, lod)
        e = MEASURED if d == 0 else INFERRED
        g = ahead(.03)
        for s in (-1, 1):                                                                     # jamb with a smaller blind arch
            p, q = sorted((d + s * OPEN, d + s * WIDER))
            c = (p + q) / 2
            slot = hole(c - .08, c + .08, 2.33, 2.98, evidence=e)
            solid(mesh, g, p, q, 0, 2.98, .16, LIGHT, [slot], None, e, lod=lod, inside=False, cap=False, ends=True)
            ahead(-.09).quad(mesh, ((c - .08, 2.33, 0), (c + .08, 2.33, 0), (c + .08, 2.98, 0), (c - .08, 2.98, 0)), WORN, e)
            horseshoe(mesh, g, c, p, q, 2.98, OPEN_H, .125, 3.075, .12, e, lod, None, .05)
            for u in (c - .13, c + .13):
                g.box(mesh, u - .035, u + .035, 2.33, 2.98, 0, .025, LIGHT, e)
        box(mesh, d - WIDER, d + WIDER, OPEN_H, LINTEL, -BEAM, .04, LIGHT, e)                  # one large beam
        behind(-WALL).box(mesh, d - WIDER, d + WIDER, 3.75, LINTEL, 0, .02, LIGHT, INFERRED)
        stones(mesh, f, hole(d - OPEN, d + OPEN, LINTEL, LINTEL + OPEN, rise=OPEN), .38, 9, LIGHT, HYPOTHETICAL, .03)
        box(mesh, d - OPEN - .05, d + OPEN + .05, -.02, .01, -WALL, .05, LIGHT, e)
        box(mesh, d - WIDER, d + WIDER, -.02, .005, -WALL - .02, -BEAM, FLOOR, e)
        paving(mesh, d - OPEN - .02, d + OPEN + .02, -WALL, -BEAM + .02, LINTEL + .002, LIGHT, INFERRED)                # foot of the round opening above
        for s in (-1, 1):                                                                     # back of the door frame
            u, v = sorted((d + s * OPEN, d + s * WIDER))
            u, v = (u - .06 if s < 0 else u), (v + .06 if s > 0 else v)
            behind(-BEAM).quad(mesh, ((u, 0, 0), (v, 0, 0), (v, BACK_TOP, 0), (u, BACK_TOP, 0)), LIGHT, e)
    cornice(mesh, f, a - .05, b + .05, .13), merlons(mesh, f, a, b, ROOF, lod)
    inner = behind(-WALL)
    for x in RUNS:
        top = MEASURED if abs(x) < 3 else INFERRED
        k = -2.62 if x == RUNS[2] else 2.4 if x == RUNS[3] else x
        inner.box(mesh, k - .5, k + .5, 0, IMPOST, 0, .12, RUBBLE, top)
    for c in (1.9, 3.45, 3.95, 4.45):                                                         # small arches on the side of the hall
        for s in (-1, 1):
            u0, u1 = c - .25, c + .25
            inner.box(mesh, s * c - .25, s * c + .25, SILL, SILL + .06, 0, .1, LIGHT, MEASURED)
            back = behind(-WALL - .01)
            back.quad(mesh, ((s * c - .25, SILL, 0), (s * c + .25, SILL, 0), (s * c + .25, 2.95, 0), (s * c - .25, 2.95, 0)), WORN, MEASURED)
            horseshoe(mesh, behind(-WALL - .1), s * c, s * c - .25, s * c + .25, 2.95, BACK_TOP, .185, 3.0, .09, MEASURED, 1)
            for o in (-.215, .215):
                mesh.lathe(s * c + o, -WALL - .06, [(SILL + .06, .04), (2.95, .04)], LIGHT, MEASURED, (10, 6)[lod])


def strip(mesh, face, a, b, top, d=.12):
    """Flat pillar on a wall. Above the height of the inferred walls it is a guess like the wall behind it."""
    face.box(mesh, a, b, 0, LINTEL, 0, d, PLASTER, INFERRED), face.box(mesh, a, b, LINTEL, top, 0, d, PLASTER, HYPOTHETICAL)


def slanted(p, q, s):
    """Face from ground point p to q. s: +1 looks to +X."""
    d = np.array([q[0] - p[0], 0, q[1] - p[1]], float)
    long = np.linalg.norm(d)
    d /= long
    return Face((p[0], 0, p[1]), d, np.array([-d[2], 0, d[0]]) * s), long


def other_walls(mesh, lod):
    for s, p, q, door in ((-1, NE, SE, (13.84, 14.76)), (1, NW, SW, (13.98, 14.91))):
        f, long = slanted(p, q, s)
        f = f if f.n[0] * s > 0 else Face(f.o, f.a, -f.n)
        stand = .35 if s > 0 else .02
        ways = [hole(*door, 0, 2.0, evidence=INFERRED)]
        solid(mesh, f, 0, long, -.02, LINTEL, WALL, PLASTER, ways, ((0, .02), (13, .02), (17, stand), (long, stand)), INFERRED, lod=lod)
        solid(mesh, f, 0, long, LINTEL, ROOF, WALL, PLASTER, (), None, HYPOTHETICAL, lod=lod, cap=False)
        planks(mesh, f, ways[0], WALL, TIMBER, DARK, HYPOTHETICAL, lod)
        strip(mesh, f, 0, 1.35, ROOF), strip(mesh, f, long - 1.35, long, ROOF)
        for u in (7.0, 10.95, 17.92, 21.78, 25.95):
            strip(mesh, f, u - .5, u + .5, PANEL)
        inner = Face(f.o - f.n * WALL, f.a, -f.n)
        for z in ROWS:
            inner.box(mesh, -z - .5, -z + .5, 0, IMPOST, 0, .1, PLASTER, INFERRED)
        cornice(mesh, f, 0, long, .02), merlons(mesh, f, 0, long, ROOF, lod)
    back, block = behind(SOUTH), (-3.15, 2.36)
    top = IMPOST + NICHE
    ways = [hole(MIHRAB - NICHE, MIHRAB + NICHE, 0, top, rise=NICHE), hole(3.9, 4.88, 0, 2.0, evidence=INFERRED)]
    solid(mesh, back, SE[0], SW[0], -.02, top + .1, WALL, PLASTER, ways, ((SE[0], .35), (-3, .35), (-2.9, .7), (2, .7), (2.2, .4), (SW[0], .4)), INFERRED, lod=lod)
    solid(mesh, back, SE[0], SW[0], top + .1, ROOF, WALL, PLASTER, (), None, HYPOTHETICAL, lod=lod, cap=False)
    planks(mesh, back, ways[1], WALL, TIMBER, DARK, HYPOTHETICAL, lod)
    for a, b in ((SE[0], SE[0] + 1.4), (SW[0] - 1.45, SW[0]), (10.76, 11.76), (6.2, 7.2), (-5.8, -4.8), (-10.3, -9.3), (-13.6, -12.6)):
        strip(mesh, back, a, b, PANEL)
    for a, b in ((SE[0], block[0]), (block[1], SW[0])):
        cornice(mesh, back, a, b, .02), merlons(mesh, back, a, b, ROOF, lod)
    front = ahead(QIBLA - .03)
    for x in RUNS:
        if abs(x - MIHRAB) > 2.6 or x > 2:
            front.box(mesh, max(x - .5, MIHRAB + NICHE + .12) if 1 < x < 3 else x - .5, x + .5, 0, IMPOST, 0, .1, PLASTER, INFERRED)
        else:
            front.box(mesh, x - .5, min(x + .5, MIHRAB - NICHE - .12), 0, IMPOST, 0, .1, PLASTER, INFERRED)
    stones(mesh, front, ways[0], .3, 11, LIGHT, HYPOTHETICAL, .02)
    # The prayer niche and the block that holds it.
    for g, u0, u1 in ((behind(-35.07), *block), (left(block[0]), -35.07, SOUTH), (right(block[1]), -35.07, SOUTH)):
        solid(mesh, g, u0, u1, -.02, 4.2, .3, PLASTER, (), .5, INFERRED, lod=lod, inside=False, cap=False)
        solid(mesh, g, u0, u1, 4.2, ROOF, .3, PLASTER, (), None, HYPOTHETICAL, lod=lod, inside=False, cap=False)
        cornice(mesh, g, u0, u1), merlons(mesh, g, u0, u1, ROOF, lod)
    floor(mesh, *block, -35.07, SOUTH, ROOF, PLASTER, HYPOTHETICAL)
    turn = np.linspace(math.pi, 2 * math.pi, (25, 13)[lod])
    ring = lambda y: [(MIHRAB + NICHE * math.cos(t), y, NICHE_Z + NICHE * math.sin(t)) for t in turn]
    for y0, y1, e in ((.05, .7, MEASURED), (.7, IMPOST, INFERRED)):
        grid(mesh, [[p, q] for p, q in zip(ring(y0), ring(y1))], [[(-math.cos(t), 0, -math.sin(t))] * 2 for t in turn], STONE, e)
    k = np.linspace(0, math.pi / 2, (9, 5)[lod])
    out = lambda t, h: np.array([math.cos(h) * math.cos(t), math.sin(h), math.cos(h) * math.sin(t)])
    grid(mesh, [[out(t, h) * NICHE + [MIHRAB, IMPOST, NICHE_Z] for h in k] for t in turn], [[-out(t, h) for h in k] for t in turn], PLASTER, INFERRED)
    paving(mesh, MIHRAB - NICHE, MIHRAB + NICHE, NICHE_Z - NICHE, QIBLA, .05, LIGHT, INFERRED)


def pave(mesh, x0, x1, z0, z1, y, color):
    """Floor in large pieces for the view from afar."""
    xs, zs = np.linspace(x0, x1, max(1, round((x1 - x0) / 3.5)) + 1), np.linspace(z0, z1, max(1, round((z1 - z0) / 3.5)) + 1)
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(zs, zs[1:]):
            floor(mesh, a, b, c, d, y, color, INFERRED)


def vault(mesh, c, half, x0, x1, lod):
    """Barrel vault from east to west, seen from below. Coarser along its straight lines than barrel(), where nothing changes."""
    t = np.linspace(0, math.pi, (17, 9)[lod])
    xs = np.linspace(x0, x1, max(2, round((x1 - x0) / (1.6, 4)[lod]) + 1))
    out = [np.array([0, math.sin(q) / (TOP - SPRING), math.cos(q) / half]) for q in t]
    grid(mesh, [[(x, SPRING + (TOP - SPRING) * math.sin(q), c + half * math.cos(q)) for q in t] for x in xs], [[-n / np.linalg.norm(n) for n in out] for _ in xs], PLASTER, HYPOTHETICAL)


def hall(mesh, lod):
    """38 columns, arches in both directions, vaults that run east to west, and the open court."""
    for i, line in enumerate(LINES):
        for j, x in enumerate(line):
            if x is not None:
                column(mesh, x, ROWS[j], STANDS.get((i, j), 0), lod)
    half, reach = .375, .38
    court_x, court_z = (RUNS[1], RUNS[4]), (ROWS[4], ROWS[1])
    edge_e = lambda z: NE[0] + (SE[0] - NE[0]) * z / SOUTH + WALL
    edge_w = lambda z: NW[0] + (SW[0] - NW[0]) * z / SOUTH - WALL
    for j, z in enumerate(ROWS):                                          # walls on the arches along the prayer rows
        x = [line[j] for line in LINES]
        a, b = edge_e(z), edge_w(z)
        for run in ([x] if None not in x else [x[:2], x[4:]]):
            u0, u1 = (a if run[0] == x[0] else run[0] - half), (b if run[-1] == x[-1] else run[-1] + half)
            stops = [*([u0 + .1] if run[0] == x[0] else []), *[v for c in run for v in (c - reach, c + reach)], *([u1 - .1] if run[-1] == x[-1] else [])]
            if run[0] != x[0]:
                stops = stops[1:]
            if run[-1] != x[-1]:
                stops = stops[:-1]
            holes = [bow(p, q) for p, q in zip(stops[::2], stops[1::2])]
            solid(mesh, ahead(z + half), u0, u1, IMPOST, SPRING, 2 * half, PLASTER, holes, None, HYPOTHETICAL, lod=max(lod, int(j > 1)), cap=False)       # rounder where it is seen from near
    for i, x in enumerate(RUNS):                                          # and across them
        for runs in ([ROWS] if i not in (2, 3) else [ROWS[:2], ROWS[4:]]):
            u0, u1 = (QIBLA if runs[-1] == ROWS[-1] else runs[-1] - half), (-WALL if runs[0] == ROWS[0] else runs[0] + half)
            z = sorted(runs)
            stops = [v for c in z for v in (c - reach, c + reach)]
            stops = [*([u0] if runs[-1] == ROWS[-1] else []), *stops, *([u1 - .12] if runs[0] == ROWS[0] else [])]
            if runs[-1] != ROWS[-1]:
                stops = stops[1:]
            if runs[0] != ROWS[0]:
                stops = stops[:-1]
            solid(mesh, right(x + half), u0, u1, IMPOST, SPRING, 2 * half, PLASTER, [bow(p, q) for p, q in zip(stops[::2], stops[1::2])], None, HYPOTHETICAL, lod=1, cap=False)
            for p, q in zip(stops[::2], stops[1::2]):                     # the part under the vault
                if q - p > 1.5:
                    in_court = court_z[0] < (p + q) / 2 < court_z[1]
                    if in_court and i in (1, 4):
                        continue
                    c, w = (p + q) / 2, (q - p) / 2 + .02
                    for g in (right(x + half), left(x - half)):
                        t = arch(c, w, SPRING, TOP)
                        us = c - w * np.cos(np.linspace(0, math.pi, (13, 7)[lod]))
                        for u, v in zip(us, us[1:]):
                            k = [(u, SPRING - .01, 0), (v, SPRING - .01, 0), (v, t(v), 0), (u, t(u), 0)]
                            g.quad(mesh, k if t(v) > t(u) else k[1:] + k[:1], PLASTER, HYPOTHETICAL)
    bands = [-WALL, *ROWS, QIBLA]
    for j, (hi, lo) in enumerate(zip(bands, bands[1:])):
        z0, z1 = lo + (half if j < 7 else 0), hi - (half if j else 0)
        a, b = edge_e((z0 + z1) / 2) - .1, edge_w((z0 + z1) / 2) + .1
        for x0, x1 in ([(a, b)] if j not in (2, 3, 4) else [(a, court_x[0]), (court_x[1], b)]):
            vault(mesh, (z0 + z1) / 2, (z1 - z0) / 2 + .01, x0, x1, lod)
    # Walls of the court above the arches.
    for g, u0, u1 in ((behind(court_z[1] - half), court_x[0] + half, court_x[1] - half), (ahead(court_z[0] + half), court_x[0] + half, court_x[1] - half),
                      (right(court_x[0] + half), court_z[0] + half, court_z[1] - half), (left(court_x[1] - half), court_z[0] + half, court_z[1] - half)):
        solid(mesh, g, u0, u1, SPRING, ROOF, .3, PLASTER, (), None, HYPOTHETICAL, lod=lod, cap=False)
        cornice(mesh, g, u0, u1), merlons(mesh, g, u0, u1, ROOF, lod)
    x0, x1, z0, z1 = court_x[0] + half, court_x[1] - half, court_z[0] + half, court_z[1] - half
    east, west = (lambda z: NE[0] - .04 + (SE[0] - NE[0]) * z / SOUTH), (lambda z: NW[0] + .04 + (SW[0] - NW[0]) * z / SOUTH)
    for lo, hi, u, v in ((z1, 0, east, west), (SOUTH, z0, east, west), (z0, z1, east, lambda z: x0), (z0, z1, lambda z: x1, west)):       # roof, up to the edge of the walls
        mesh.quad((u(lo), ROOF + .01, lo), (u(hi), ROOF + .01, hi), (v(hi), ROOF + .01, hi), (v(lo), ROOF + .01, lo), PLASTER, HYPOTHETICAL)
    for r in ((-15.3, 15.5, z1, -WALL), (-15.8, 15.35, QIBLA, z0), (-15.6, x0, z0, z1), (x1, 15.4, z0, z1)):
        if lod:
            pave(mesh, *r, 0, FLOOR)
        else:
            paving(mesh, *r, 0, FLOOR, INFERRED)
    paving(mesh, x0 - .4, x1 + .4, z0 - .4, z1 + .4, -.02, EARTH, INFERRED)
    for x, z, r in ((.52, -14.6, .32), (-9.04, -6.86, .4)):                # mouth of the cistern; basin for washing
        mesh.lathe(x, z, [(-.02, r + .22), (.05, r + .2), (.06, r), (-.3, r)], LIGHT, MEASURED, (24, 12)[lod])
        mesh.lathe(x, z, [(-.3, r), (-.298, .01)], DARK, MEASURED, (24, 12)[lod])


# Ends of the stones in the eight steps, read off photograph amman-citadel-umayyad-mosque.webp (x -7.5 to 6). Further out they go on in the same lengths.
CUTS = ((-4.29, -2.26, .5), (-6.12, -4.29, -.88, -.11, 2.26), (-6.14, -2.93, -1.28, .49, 2.82), (-3.69, -1.52, -.26, 1.13, 2.43),
        (-6.23, -5.45, -4.16, -3.11, -2.09, -.71, .27, 1.26, 1.92, 3.0, 4.53), (-5.81, -5.17, -3.76, -2.73, -1.36, -.96, -.08, 1.56, 2.2, 3.49),
        (-5.49, -5.12, -4.26, -3.1, -2.13, -.67, .18, 1.01, 2.84, 4.17), (-5.91, -4.87, -3.55, -2.55, -1.59, -.55, -.23, .28, 1.56, 2.73, 3.88))
LOST = (7, -.55, -.23)                                                # here a piece of the lowest step is gone


def ends(i, a, b):
    """All stone ends of one step from a to b."""
    out, k = list(CUTS[i]), 0
    long = (1.7, 1.05)[i > 3]
    while out[0] - a > .7 * long:
        k += 1
        out.insert(0, out[0] - long * (.75 + .6 * ((k * 37 + i * 53) % 17) / 16))
    while b - out[-1] > .7 * long:
        k += 1
        out.append(out[-1] + long * (.75 + .6 * ((k * 41 + i * 29) % 17) / 16))
    return [a, *[x for x in out if a + .25 < x < b - .25], b]


def worn_step(mesh, i, a, b, z, low, top):
    """One old step: separate stones with rounded and chipped front edges."""
    dice = np.random.default_rng(40 + i)
    cuts = ends(i, a, b)
    for p, q in ((a, b),) if i != LOST[0] else ((a, LOST[1]), (LOST[2], b)):         # core behind the joints
        ahead(z - .09).quad(mesh, ((p, low - .06, 0), (q, low - .06, 0), (q, top - .05, 0), (p, top - .05, 0)), CLEFT, MEASURED)
        mesh.quad((p, top - .05, z - .09), (q, top - .05, z - .09), (q, top - .05, z - TREAD - .1), (p, top - .05, z - TREAD - .1), CLEFT, MEASURED)
    for p, q in zip(cuts, cuts[1:]):
        if i == LOST[0] and p == LOST[1]:
            ahead(z - .3).quad(mesh, ((p, low, 0), (q, low, 0), (q, top, 0), (p, top, 0)), CLEFT, MEASURED)
            mesh.quad((p, low + .03, z), (q, low + .03, z), (q, low + .06, z - .3), (p, low + .06, z - .3), CLEFT, MEASURED)
            mesh.quad((p, top, z - .3), (q, top, z - .3), (q, top, z - TREAD), (p, top, z - TREAD), OLD_TREAD, MEASURED)
            continue
        n = max(3, round((q - p) / .24))
        u = np.array([p + .006, p + .05, *(p + (q - p) * (np.arange(1, n) + dice.uniform(-.25, .25, n - 1)) / n), q - .05, q - .006])
        m = len(u)
        wear = dice.uniform(0, .5, m) + (dice.random(m) > .86) * 1.3      # here and there a chip
        wear[[0, -1]] += .5
        sink = np.zeros(m)
        sink[[0, -1]] = .3 if i == LOST[0] and LOST[1] in (p, q) else .07
        lean, sag = dice.uniform(-.012, .012), dice.uniform(0, .006)
        out = np.linspace(-lean, lean, m) - sink
        rows = [(np.full(m, low), z + out - .012), (top - sag - .014 - .035 * wear, z + out + dice.uniform(-.006, .006, m)), (top - sag - .002 - .012 * wear, z + out - .008 - .03 * wear), (np.full(m, top), z + np.minimum(out, 0) * .4 - .16 - .03 * wear)]
        pts = np.stack([np.stack([u, y, d], 1) for y, d in rows], 1)
        along, up = np.gradient(pts, axis=0), np.gradient(pts, axis=1)
        nrm = np.cross(along, up)
        nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
        grid(mesh, pts[:, :3], nrm[:, :3], OLD_STEP, MEASURED), grid(mesh, pts[:, 2:], nrm[:, 2:], OLD_TREAD, MEASURED)
        back = pts[:, -1]
        for k in range(m - 1):
            mesh.quad(back[k], back[k + 1], (u[k + 1], top, z - TREAD), (u[k], top, z - TREAD), OLD_TREAD, MEASURED)


def terrace(mesh, lod):
    """The flat ground in front of the door with the flight of steps down to the square."""
    a, b = -16.46, 16.7
    for i in range(12):                                                   # sloping floor
        u, v = a + (b - a) * i / 12, a + (b - a) * (i + 1) / 12
        for p, q in ((0, EDGE / 2), (EDGE / 2, EDGE)):
            mesh.quad((u, -FALL * q / EDGE, q), (v, -FALL * q / EDGE, q), (v, -FALL * p / EDGE, p), (u, -FALL * p / EDGE, p), FLOOR, MEASURED)
    level = lambda i: LEVELS[i]
    for i in range(STEPS):
        z = EDGE + TREAD * i
        if i > 3 and not lod:
            worn_step(mesh, i, a, b, z, level(i + 1), level(i))
            continue
        color = NEW_STEP if i < 4 else OLD_STEP
        ahead(z).quad(mesh, ((a, level(i + 1), 0), (b, level(i + 1), 0), (b, level(i), 0), (a, level(i), 0)), color, MEASURED)
        if i:
            paving(mesh, a, b, z - TREAD, z, level(i), color if i < 4 else OLD_TREAD, MEASURED)
        for u in ends(i, a, b)[1:-1] if not lod else ():                  # thin joints of the repaired steps
            ahead(z).quad(mesh, ((u - .005, level(i + 1), .003), (u + .005, level(i + 1), .003), (u + .005, level(i), .003), (u - .005, level(i), .003)), CLEFT, MEASURED)
    for g in (left(a), right(b)):
        solid(mesh, g, 0, EDGE, GROUND, lambda u: -FALL * u / EDGE, .3, RUBBLE, (), None, INFERRED, lod=lod, inside=False, cap=False)
        for i in range(1, STEPS):
            z = EDGE + TREAD * i
            g.quad(mesh, ((z - TREAD, GROUND, 0), (z, GROUND, 0), (z, level(i), 0), (z - TREAD, level(i), 0)), RUBBLE, INFERRED)
    for x in PORCH_X:
        w = BASE[0]
        box(mesh, x - w, x + w, -.12, .12, PORCH_Z - w, PORCH_Z + w, LIGHT, MEASURED)
        mesh.lathe(x, PORCH_Z, [(.12, SHAFT), (.6, SHAFT), (.602, .01)], SHAFTS, MEASURED, (16, 8)[lod])


def ground(mesh):
    """Seen only in the 3D viewer."""
    for x0, x1, z0, z1, y in ((-26, 26, 0, 24, GROUND), (-26, -16.7, -42, 0, -.05), (16.95, 26, -42, 0, -.05), (-26, 26, -42, -33.2, -.05)):
        paving(mesh, x0, x1, z0, z1, y, EARTH, CONTEXT)
    for x0, x1 in ((-26, -16.61), (16.95, 26)):
        ahead(0).quad(mesh, ((x0, GROUND, 0), (x1, GROUND, 0), (x1, -.05, 0), (x0, -.05, 0)), EARTH, CONTEXT)


def build(lod):
    mesh = Mesh()
    north_front(mesh, lod), other_walls(mesh, lod), hall(mesh, lod), terrace(mesh, lod), ground(mesh)
    return finish(mesh, lod, ROUGHNESS, limit=(2.4, 6), light=172)


def check(v, n, c, f):
    real = v[c[:, 3] == MEASURED]
    for x, z in ((-OPEN, 0), (OPEN, 0), (-7.35, PORCH_Z), (11.4, PORCH_Z)):
        assert (np.hypot(real[:, 0] - x, real[:, 2] - z) < .6).any(), (x, z)


if __name__ == '__main__':
    save(OUT, build, check, 'Umayyad mosque, Amman Citadel', Path(__file__).name)
