"""Build assets/ar/tafilah-khirbet-edh-dharih-temple/model.glb: the Nabataean temple of about AD 100-150.

Plan: J. Humbert in Al-Muheisen and Villeneuve (CRAI 2000), fig. 9. Heights of the front: reconstruction by S. Gibson and
J. McKenzie (Oxford booklet on Khirbet et-Tannur, fig. 33). Numbers: docs/ar/research/tafilah-khirbet-edh-dharih-temple.md
Usage: python tools/ar/build_tafilah_khirbet_edh_dharih_temple.py
"""
from pathlib import Path
import math

import numpy as np

from build_tafilah_khirbet_et_tannur_temple import bust, dome, head_of, relief, rod, scrolls, victory
from church import HYPOTHETICAL, INFERRED, JOINTS, MEASURED, PLATFORM, Mesh, around, box, east, finish, floor, grille, ground, hole, north, save, solid, south, west
from qaa import leaves
from nabataean import CORNICE, door_frame, gable, heart
from solids import round_capital, round_column, slab, sweep

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'tafilah-khirbet-edh-dharih-temple'

# 0 is the middle of the front, on the front line of the wall and the paving. +X east, +Z towards the visitor (south).
HALF, DEEP, WALL = 8.4, -21.1, 1.05
COLUMNS = (-2.55, 2.35)
R, HEIGHT = .52, 9.5
# Quarter columns that grow out of the corner piers: middle of the plan (-7.38, 7.22) and the photograph of 2021 (-7.47, 7.32).
# Last two numbers: how much of the pier and of the quarter column still stands.
ENDS = ((-1, -7.43, 2.55, 2.1), (1, 7.28, 3.0, 3.0))
# Foot of the front columns and piers, one round moulding without a square slab (photograph): height / width, both in column radii.
FOOT = [(0, 1.22), (.09, 1.28), (.32, 1.29), (.43, 1.23), (.48, 1.14), (.57, 1.13), (.65, 1.20), (.84, 1.21), (.95, 1.14), (1.0, 1.05), (1.07, 1.0)]
DOOR = (1.2, 4.4)
BASES = (-4.85, 4.8)
TOP_BEAM, TOP = 11.95, 15.0
CROSS = (-7.05, -7.85, 1.95, 5.4)
MOTAB = (-3.25, 3.85, -13.15, -19.3, 1.4)
# Column ledge above the pavement: measured from photographs, with the published 1.40 m of the platform as scale.
LEDGE, PLINTH = 2.5, .36
LEDGE_IN = (-2.4, 2.75, -18.25)          # inner edges: west, east, north
STAIRS = ((-2.1, -1.45), (1.5, 2.2), -14.5)
# Last number: how much still stands above the ledge.
CORNERS = ((-2.6, -18.7, -1, -1, .9), (3.4, -18.7, 1, -1, 1.6), (-2.7, -13.5, -1, 1, 2.5), (3.2, -13.55, 1, 1, .9))
ROUND = ((-.45, -18.8, .5), (1.2, -18.8, .5), (-2.8, -16.9, 1.65), (-2.8, -15.3, 1.8), (3.35, -17.0, .7), (3.35, -15.2, .85))
# Columns of the platform and the wall with figures above them: scaled from fig. 33, good to about 0.3 m.
CANOPY, UPPER = 4.8, 2.7
STRING = 7.4                             # moulding on the walls of the inner hall, same drawing
SIGNS = ('aries', 'taurus', 'gemini', 'cancer', 'leo', 'virgo', 'libra', 'scorpio', 'sagittarius', 'capricorn', 'aquarius', 'pisces')
FOUND = ('taurus', 'gemini', 'cancer')   # busts shown in the Jordan Museum (fig. 34)
# --- Guess: nothing is published about this height. ---
INNER = 11.0

STONE, CARVED, PLAIN = (222, 188, 136), (232, 202, 152), (212, 178, 130)
PAVING, SAND = (206, 178, 136), (196, 170, 128)
RED, WOOD, IRON, IDOL = (170, 92, 70), (110, 78, 52), (64, 56, 50), (226, 196, 148)
JOINTS[STONE] = (184, 148, 102)
ROUGHNESS = {STONE: .82, CARVED: .78, PLAIN: .85, PAVING: .88, SAND: .97, RED: .75, WOOD: .8, IRON: .6, IDOL: .8, JOINTS[STONE]: .92}
STANDS = ((-HALF, 2.6), (-3.4, 2.7), (-1.3, 3.0), (1.3, 2.2), (3.4, 2.4), (HALF, 2.8))


def centaur(u, v):
    """Sea-centaur, 2.5 wide and 1.05 high: a man's body, forelegs of a horse and a long coiled fish tail to the right."""
    out = np.maximum.reduce([dome(u, v, .42, .60, .15, .22, .22), rod(u, v, (.46, .38), (.95, .34), .17, .22), head_of(u, v, .42, .90, .42, beard=True),
                             rod(u, v, (.52, .72), (.70, .90), .045, .2), rod(u, v, (.34, .72), (.10, .74), .045, .2), rod(u, v, (.10, .74), (.05, .92), .038, .18),
                             rod(u, v, (.42, .34), (.16, .44), .06, .2), rod(u, v, (.16, .44), (.10, .24), .045, .18), rod(u, v, (.46, .28), (.24, .16), .055, .2), rod(u, v, (.24, .16), (.30, .03), .04, .18)])
    t = np.linspace(0, 1, 15)
    x, y = .92 + 1.38 * t, .30 - .12 * t + .15 * np.sin(3 * math.pi * t) * (1 - .55 * t)
    for k in range(14):
        out = np.maximum(out, rod(u, v, (x[k], y[k]), (x[k + 1], y[k + 1]), .15 * (1 - t[k]) + .035, .20 * (1 - .5 * t[k])))
    out = np.where((u > .95) & (out > 0), out + .014 * np.sin(u * 60) * np.sin(v * 60), out)
    for q in ((2.46, .30), (2.46, .06)):
        out = np.maximum(out, rod(u, v, (x[-1], y[-1]), q, .045, .13))
    return out


def beam_front(mesh, lod):
    """Vine scrolls, zodiac frieze and cornice. Returns the top."""
    out, y, (a, f, c) = .62, HEIGHT, (.70, 1.05, .70)
    path = [(-HALF, -1.0), (-HALF, out), (HALF, out), (HALF, -1.0)]
    sweep(mesh, path, [(0, y), (0, y + .50), (.05, y + .54), (.05, y + .58), (.10, y + .63), (.10, y + a)], [STONE, CARVED, CARVED, CARVED, CARVED], INFERRED, caps=False)
    sweep(mesh, path, [(.02, y + a), (.02, y + a + f)], STONE, INFERRED, caps=False)
    sweep(mesh, path, [(o * c * 1.25, y + a + f + t * c) for o, t in CORNICE], CARVED, INFERRED, caps=False)
    top, edge = y + a + f + c, CORNICE[-1][0] * c * 1.25
    for i in range(14):
        p, q = -HALF + 2 * HALF * i / 14, -HALF + 2 * HALF * (i + 1) / 14
        mesh.quad((p, y, -.02), (q, y, -.02), (q, y, out), (p, y, out), STONE, INFERRED)
        mesh.quad((p, top, out + edge), (q, top, out + edge), (q, top, out - 1), (p, top, out - 1), CARVED, INFERRED)
        south(out + .024).quad(mesh, ((p, y + a + .01, 0), (q, y + a + .01, 0), (q, y + a + f - .01, 0), (p, y + a + f - .01, 0)), RED, HYPOTHETICAL)
    scrolls(mesh, south(out + .002), -HALF + .52, HALF - .52, y + .04, y + .47, (.045, .14)[lod], CARVED, INFERRED, deep=.05)
    for s in (-1, 1):                               # Medusa heads at both ends
        relief(mesh, south(out), s * (HALF - .27) - .25, y + .02, .50, .47, lambda u, v: head_of(u, v, .5, .46, 1.55, hair=1.12), (1.0, .94), (.024, .08)[lod], CARVED, INFERRED)
    begin = len(mesh.f)
    n, step = 23, ((.029, .10)[lod], (.026, .10)[lod])
    pitch = 2 * (HALF - .10) / n
    for i in range(n):
        sign = SIGNS[i // 2]
        shape = victory if i % 2 else lambda u, v, k=sign: bust(u, v, k)
        relief(mesh, south(out + .024), -HALF + .10 + pitch * (i + .5) - .36, y + a + .02, .72, .98, shape, (1.0, 1.2), step[i % 2], CARVED, INFERRED if i % 2 or sign in FOUND else HYPOTHETICAL,
               dense=(.28, .72, .92, 1.2) if i % 2 else (.26, .74, .58, 1.1))
    facing(mesh, begin)
    return top


def facing(mesh, begin):
    """On steep edges of the figures a drawn normal can point away from its own small triangle: bend it back."""
    first = sum(len(v) for v in mesh.v[:begin])
    for v, n, f in zip(mesh.v[begin:], mesh.n[begin:], mesh.f[begin:]):
        t = f - first
        first += len(v)
        g = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
        g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)
        for _ in range(4):
            bad = np.einsum('ij,ij->i', g, n[t].mean(1)) < .02
            for k in range(3):
                np.add.at(n, t[bad, k], .5 * g[bad])
            n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)


def support(mesh, x, z, stands, lod):
    """Column of the front, half or quarter inside the wall, on its round foot."""
    n, foot, cap = (28, 12)[lod], R * FOOT[-1][0], HEIGHT - R * 2.35
    size = lambda y: R * (1 - .13 * (y / HEIGHT) ** 1.6)
    mesh.lathe(x, z, [(R * t, R * w) for t, w in FOOT], CARVED, MEASURED, n)
    for a, b, e in ((foot, stands, MEASURED), (stands, cap, INFERRED)):
        mesh.lathe(x, z, [(y, size(y)) for y in np.linspace(a, b, (5, 3)[lod])], CARVED, e, n)
    mesh.lathe(x, z, [(stands, size(stands)), (stands + .001, 0)], CARVED, MEASURED, n)
    round_capital(mesh, x, z, cap, HEIGHT, size(cap), lod, CARVED, INFERRED)


def end(mesh, s, x, high, low, lod):
    """Corner of the front: one body, a pier with a quarter column on its inner side and the same foot round both."""
    z, back, out = .12, -.9, s * (HALF + .02)
    face, cap = z + R, HEIGHT - 1.05
    support(mesh, x, z, low, lod)
    a, b = sorted((x, out))
    for p, q, e in ((0, high, MEASURED), (high, cap, INFERRED)):
        for i in range(n := max(1, round((q - p) / 1.6))):
            box(mesh, a, b, p + (q - p) * i / n, p + (q - p) * (i + 1) / n, back, face, STONE, e)
    line = [(x, face), (out, face), (out, back)]
    sweep(mesh, line if s > 0 else line[::-1], [(R * (w - 1) + .001, R * t) for t, w in FOOT], CARVED, MEASURED, caps=False)
    for t0, t1, o in ((0, .12, .05), (.12, .74, .02), (.74, .86, .10), (.86, 1, .17)):
        p, q = sorted((x, out + s * o))
        box(mesh, p, q, cap + 1.05 * t0, cap + 1.05 * t1 + .02 * (t1 == 1), back, face + o, CARVED, INFERRED)


def front(mesh, lod):
    face = south(0)
    windows = [around(x, 1.5, 6.5, 9.0, evidence=INFERRED) for x in BASES]
    solid(mesh, face, -HALF, HALF, 0, TOP_BEAM, WALL, STONE, [hole(-DOOR[0], DOOR[0], 0, DOOR[1]), *windows], STANDS, INFERRED, ends=True, lod=lod)
    for x, stands in zip(COLUMNS, (3.8, 2.85)):
        support(mesh, x, .12, stands, lod)
    for where in ENDS:
        end(mesh, *where, lod)
    for x in BASES:                                 # bases for statues, with a moulded foot and top
        # 2.2 m high: the eastern one still has its cornice (photograph of 2021). Fig. 32 draws them about 0.6 m lower.
        for y0, y1, w, d, e in ((0, .30, 1.24, .72, MEASURED), (.30, 1.70, 1.1, .58, MEASURED), (1.70, 1.85, 1.16, .64, MEASURED), (1.85, 2.2, 1.26, .76, MEASURED if x > 0 else INFERRED)):
            face.box(mesh, x - w, x + w, y0, y1, 0, d, STONE if y0 == .30 else CARVED, e)
        for u, v in ((x - .98, x - .75), (x + .75, x + .98)):
            face.box(mesh, u, v, 6.4, 9.0, 0, .14, CARVED, INFERRED)
        face.box(mesh, x - 1.02, x + 1.02, 6.2, 6.42, 0, .2, CARVED, INFERRED)
        face.box(mesh, x - 1.02, x + 1.02, 9.0, 9.3, 0, .2, CARVED, INFERRED)
    door_frame(mesh, face, DOOR[0], DOOR[1], .45, STONE, CARVED, INFERRED, 2.0)
    leaves(mesh, face, hole(-DOOR[0], DOOR[0], 0, DOOR[1]), WOOD, IRON, WALL)
    for w in windows:
        grille(mesh, face, w, WALL, WOOD, HYPOTHETICAL)
    out = .62
    assert abs(beam_front(mesh, lod) - TOP_BEAM) < 1e-6
    gable(mesh, HALF + .1, TOP_BEAM, TOP - TOP_BEAM, out, 1.3, lod, STONE, CARVED, arch=(4.3, 2.0), birds=False)
    for left in (False, True):                      # sea-centaurs, facing the middle
        relief(mesh, south(out), -6.5 if left else 4.45, TOP_BEAM + .03, 2.05, .86, centaur, (2.5, 1.05), (.03, .09)[lod], CARVED, INFERRED, mirror=left)


def walls(mesh, lod):
    e = HYPOTHETICAL
    x = HALF
    for face in (east(x), west(-x)):
        solid(mesh, face, DEEP, -WALL, 0, TOP_BEAM - .7, WALL, STONE, [around(-10.4, 1.3, 8.0, 9.8, evidence=e)], ((DEEP, 1.6), (-8, 2.0), (-WALL, 2.6)), e, lod=lod)
        face.box(mesh, DEEP, -WALL, TOP_BEAM - .72, TOP_BEAM - .35, -.3, .18, CARVED, e)
    solid(mesh, north(DEEP), -x, x, 0, TOP_BEAM - .7, WALL, STONE, (), 1.6, e, lod=lod)
    north(DEEP).box(mesh, -x - .18, x + .18, TOP_BEAM - .72, TOP_BEAM - .35, -.3, .18, CARVED, e)
    a, b, half, h = CROSS
    solid(mesh, south(a), -x + WALL, x - WALL, 0, TOP_BEAM - .7, a - b, STONE, [hole(-half, half, 0, h)], 1.6, e, lod=lod)
    door_frame(mesh, south(a), half, h, .5, STONE, CARVED, e, 1.5)
    inner = x - WALL + .02
    n = 5
    for i in range(n):                              # flat roof over the inner part only: the first room was open to the sky
        for j in range(5):
            u0, u1 = -inner + 2 * inner * i / n, -inner + 2 * inner * (i + 1) / n
            v0, v1 = b + .02 + (DEEP + WALL - b - .04) * j / 5, b + .02 + (DEEP + WALL - b - .04) * (j + 1) / 5
            box(mesh, u0, u1, INNER, INNER + .27, v0, v1, PLAIN, e)


def canopy_column(mesh, x, z, stands, lod):
    """Round column of the platform, as solids.round_column. The four at the back have simple leaves: nobody comes closer than 7 m, in half-dark."""
    if z > -16:
        return round_column(mesh, x, z, LEDGE, LEDGE + CANOPY, .31, lod, CARVED, MEASURED, 0, (LEDGE + stands, INFERRED))
    r, sides = .31, (24, 12)[lod]
    foot, cap = LEDGE + r * 1.05, LEDGE + CANOPY - r * 2.35
    size = lambda y: r * (1 - .13 * ((y - LEDGE) / CANOPY) ** 1.6)
    slab(mesh, (x, z), r * 1.4, r * 1.4, LEDGE, LEDGE + r * .315, 0, CARVED, MEASURED)
    mesh.lathe(x, z, [(LEDGE + r * 1.05 * t, r * w) for t, w in ((.3, 1.36), (.42, 1.4), (.55, 1.34), (.6, 1.2), (.7, 1.16), (.78, 1.24), (.9, 1.22), (.96, 1.06), (1, 1))], CARVED, MEASURED, sides)
    for a, b, level in ((foot, LEDGE + stands, MEASURED), (LEDGE + stands, cap, INFERRED)):
        mesh.lathe(x, z, [(y, size(y)) for y in np.linspace(a, b, (4, 3)[lod])], CARVED, level, sides)
    round_capital(mesh, x, z, cap, LEDGE + CANOPY, size(cap), 1, CARVED, INFERRED)


def platform(mesh, lod):
    x0, x1, z0, z1, h = MOTAB
    e = HYPOTHETICAL
    west_, east_, north_ = LEDGE_IN
    (w0, w1), (e0, e1), back = STAIRS
    # Pavement of the platform, with the two narrow stairs cut into its front.
    for a, b, c, d in ((west_, east_, north_, back), (w1, e0, back, z0), (west_, w0, back, back + .35), (e1, east_, back, back + .35)):
        box(mesh, a, b, 0, h, c, d, STONE, MEASURED)
    box(mesh, w1 - .03, e0 + .03, h - .25, h + .002, z0 - .4, z0 + .06, CARVED, MEASURED)
    box(mesh, x0 - .08, x1 + .08, 0, PLINTH, z0, z0 + .2, STONE, MEASURED)
    for a, b in ((w0, w1), (e0, e1)):
        for k in range(4):
            box(mesh, a, b, 0, PLINTH + (h - PLINTH) * (k + 1) / 5, z0 + (back - z0) * (k + 1) / 4, z0 + (back - z0) * k / 4, PLAIN, MEASURED)
    # Raised ledge on three sides that carries the columns.
    o = .07
    for a, b, c, d in ((x0, west_, z1, z0), (east_, x1, z1, z0), (west_, east_, z1, north_), (west_, w0, back + .35, z0), (e1, east_, back + .35, z0)):
        box(mesh, a, b, 0, LEDGE - .2, c, d, STONE, MEASURED)
    for a, b, c, d in ((x0 - o, west_ + o, z1 - o, z0 + o), (east_ - o, x1 + o, z1 - o, z0 + o), (west_ + o, east_ - o, z1 - o, north_ + o),
                       (west_ + o, w0 + o, back + .35 - o, z0 + o), (e1 - o, east_ - o, back + .35 - o, z0 + o)):
        box(mesh, a, b, LEDGE - .2, LEDGE, c, d, CARVED, MEASURED)
    for x, z, sx, sz, stands in CORNERS:
        heart(mesh, x, z, sx, sz, .33, LEDGE, LEDGE + CANOPY, lod, CARVED, CARVED, stands, INFERRED)
    for x, z, stands in ROUND:
        canopy_column(mesh, x, z, stands, lod)
    # Tall wall above the columns with pilasters and standing figures between them (fig. 33).
    y, top, i_ = LEDGE + CANOPY, LEDGE + CANOPY + UPPER, INFERRED
    wa, wb, ea, eb, na, nb, end = x0 + .2, x0 + .95, x1 - 1.05, x1 - .25, z1 + .2, z1 + .95, z0 + .1
    for a, b, c, d in ((wa, wb, na, end), (ea, eb, na, end), (wb, ea, na, nb)):
        n = max(1, round(max(b - a, d - c) / 1.5))
        for k in range(n):
            p, q, u, v = (a, b, c + (d - c) * k / n, c + (d - c) * (k + 1) / n) if d - c > b - a else (a + (b - a) * k / n, a + (b - a) * (k + 1) / n, c, d)
            box(mesh, p, q, y, top - .5, u, v, STONE, i_)
        for y0, y1, o in ((y + .33, y + .45, .08), (top - .5, top - .34, .06), (top - .34, top - .17, .13), (top - .17, top, .20)):
            box(mesh, a - o, b + o, y0, y1, c - o, d + o, CARVED, i_)
    side = (-18.35, -16.9, -15.3, -13.45)
    for a, b in ((wa, wb), (ea, eb)):               # the two front ends
        relief(mesh, south(end), (a + b) / 2 - .33, y + .50, .66, 1.15, victory, (1.0, 1.2), (.05, .14)[lod], CARVED, e)
    for face, marks in ((east(wb), side), (west(ea), side), (south(nb), (wb, -.45, 1.2, ea))):
        for m in marks:
            face.box(mesh, m - .17, m + .17, y + .45, top - .5, 0, .07, CARVED, i_)
        for a, b in zip(marks, marks[1:]):
            relief(mesh, face, (a + b) / 2 - .40, y + .50, .80, 1.18, victory, (1.0, 1.2), (.06, .16)[lod], CARVED, e)
    # Middle slab of the pavement: a rectangular hole between two small round ones. One sacred stone stood in it at first;
    # holes for two more were cut later (universes.art, Khirbet edh-Dharih). Sizes are not published.
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    box(mesh, cx - .85, cx + .85, h, h + .012, cz - .45, cz + .45, CARVED, INFERRED)
    box(mesh, cx - .22, cx + .22, h, h + .9, cz - .13, cz + .13, IDOL, e)
    for q in (-1, 1):
        mesh.lathe(cx + q * .52, cz, [(h + .014, .07), (h + .015, 0)], IRON, e, (16, 8)[lod])
    inner = HALF - WALL                             # small rooms in the back corners; walls beside the platform
    for face, u0, u1 in ((east(-4.35), DEEP + WALL, z0 + .1), (west(4.95), DEEP + WALL, z0 + .1)):
        solid(mesh, face, u0, u1, 0, INNER, .5, STONE, [around(-14.7, 1.0, 0, 2.3, evidence=e), around(-18.6, 1.0, 0, 2.3, evidence=e)], 1.4, e, lod=lod)
    for a, b in ((-inner, -4.85), (5.45, inner)):
        solid(mesh, south(z0 + .1), a, b, 0, INNER, .5, STONE, [around((a + b) / 2, .95, 0, 2.3, evidence=e)], 1.4, e, lod=lod)


def hall(mesh, lod):
    """Moulding round the hall in front of the platform and pilasters opposite its corners (fig. 33)."""
    x, z0, z1 = HALF - WALL, CROSS[1], MOTAB[2] + .1
    for face, a, b in ((east(-x), z1, z0), (west(x), z1, z0), (north(z0), -x, x), (south(z1), -x, -4.86), (south(z1), 5.46, x)):
        a, b = sorted((a, b))
        for y0, y1, o in ((STRING, STRING + .12, .07), (STRING + .12, STRING + .3, .14)):
            face.box(mesh, a, b, y0, y1, 0, o, CARVED, INFERRED)
    for u in (-5.22, 5.82):
        south(z1).box(mesh, u - .3, u + .3, 0, STRING, 0, .16, CARVED, INFERRED)
        south(z1).box(mesh, u - .36, u + .36, 0, .3, 0, .22, CARVED, INFERRED)


def outside(mesh, lod):
    x = HALF
    for i in range(8):
        a, b = -x + 2 * x * i / 8, -x + 2 * x * (i + 1) / 8
        for j in range(8):
            c, d = DEEP + (2.4 - DEEP) * j / 8, DEEP + (2.4 - DEEP) * (j + 1) / 8
            floor(mesh, a, b, c, d, 0, PAVING, MEASURED)
        for k in range(3):                          # steps down to the court
            box(mesh, a, b, -.17 * (k + 1) - .3, -.17 * k - (.001 if k else .002), 2.4 + .34 * k - .34 * bool(k), 2.4 + .34 * (k + 1), PLAIN, INFERRED)


    # Hides what lies behind the foot of the walls. Ends just under the paving: higher up it would cut a line into it.
    for face, a, b in ((south(2.38), -x, x), (north(DEEP + .02), -x, x), (east(x - .02), DEEP, 2.4), (west(.02 - x), DEEP, 2.4)):
        for i in range(8):
            p, q = a + (b - a) * i / 8, a + (b - a) * (i + 1) / 8
            face.quad(mesh, ((p, -.7, 0), (q, -.7, 0), (q, -.004, 0), (p, -.004, 0)), STONE, PLATFORM)
    # Side and back walls go on below the paving down to the ground, which nobody has published: without it the building hovers.
    for face, a, b in ((north(DEEP), -x, x), (east(x), DEEP, 2.38), (west(-x), DEEP, 2.38)):
        for i in range(8):
            p, q = a + (b - a) * i / 8, a + (b - a) * (i + 1) / 8
            face.quad(mesh, ((p, -.7, 0), (q, -.7, 0), (q, .001, 0), (p, .001, 0)), STONE, INFERRED)


def build(lod):
    mesh = Mesh()
    front(mesh, lod)
    walls(mesh, lod)
    platform(mesh, lod)
    hall(mesh, lod)
    outside(mesh, lod)
    ground(mesh, (-HALF, HALF, DEEP, 3.4), (-30, 30, -36, 42), -.55, SAND)
    return finish(mesh, lod, ROUGHNESS, limit=(1.9, 3.4), light=165)


def check(v, n, c, f):
    real = v[c[:, 3] == MEASURED]
    for x, z in ((COLUMNS[0], .12), (COLUMNS[1], .12)):
        near = real[(np.hypot(real[:, 0] - x, real[:, 2] - z) < R * 1.45) & (real[:, 2] > .2) & (real[:, 1] > .8)]
        assert abs((near[:, 0].max() + near[:, 0].min()) / 2 - x) < .04, x
    assert abs(v[c[:, 3] >= HYPOTHETICAL][:, 1].max() - TOP) < .05


if __name__ == '__main__':
    save(OUT, build, check, 'Temple of Khirbet edh-Dharih', Path(__file__).name)
