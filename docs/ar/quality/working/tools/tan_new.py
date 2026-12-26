"""Build assets/ar/tafilah-khirbet-et-tannur-temple/model.glb: the hilltop temple in the first half of the 2nd century AD.

Plan, front and altar: scaled drawings by J. McKenzie in the free Oxford booklet by Whiting and Wellman, figs 17, 19, 27.
The carved figures are my own simplified shapes after the subjects, places and sizes in those drawings, not copies.
Numbers and sources: docs/ar/research/tafilah-khirbet-et-tannur-temple.md
Usage: python tools/ar/build_tafilah_khirbet_et_tannur_temple.py
"""
from pathlib import Path
import math

import numpy as np

from church import HYPOTHETICAL, INFERRED, JOINTS, MEASURED, Face, Mesh, box, east, finish, floor, ground, hole, north, save, solid, south, west
from nabataean import ARCHITRAVE, CORNICE, engaged, gable, pier
from qaa import leaves
from solids import leaf, prism, ring, slab, sweep

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'tafilah-khirbet-et-tannur-temple'

# 0 is the middle of the front of the inner building, on the paving. +X visitor's right (north), +Z towards the visitor (east).
HALF, DEEP = 5.55, -12.4
SIDE, ENDS = .69, 1.0
COLUMNS, R = (-2.0, 2.0), .40
STEP, CAPITAL_TOP, BEAM_TOP, GABLE_TOP, WALL_TOP = .3, 6.6, 7.6, 9.4, 10.4
DOOR = (.8, 3.45)                               # half width, height above the step
LINTEL, FIELD = (3.9, 4.66), 1.235              # beam over the door; radius of the carved half-round field (2.47 m wide in the text)
ALTAR = (-6.9, 1.2, 2.6)
NICHE = (.64, 1.52, 1.87, .5)                   # half width, foot and crown of the arch, depth (depth not published)
COURT = (-10.03, 10.02, -17.0, 16.0)
ENTRANCE, ENTRANCE_COLUMNS, ENTRANCE_PIERS = .83, 1.78, 4.5
ROWS = (-8.5, 8.4)
PLACES = [round(-1.2 + 2.55 * k, 3) for k in range(-5, 7)]
FOUND = ((8.4, -1.2), (8.4, -3.75))
SMALL_ALTAR = (5.0, 10.9, 1.225)
# --- Guesses: no heights are published for these. ---
COURT_WALL, SMALL, INNER = 4.3, 3.3, 7.6

STONE, CARVED, PLAIN = (224, 200, 156), (234, 212, 170), (208, 182, 140)
PAVING, EARTH, ROOF, WOOD = (204, 184, 146), (186, 164, 126), (190, 168, 130), (112, 80, 54)
RED, IRON = (168, 88, 66), (66, 58, 52)
JOINTS[STONE] = (186, 160, 118)
ROUGHNESS = {STONE: .84, CARVED: .8, PLAIN: .88, PAVING: .9, EARTH: .97, ROOF: .96, WOOD: .8, RED: .7, IRON: .6, JOINTS[STONE]: .92}


# --- Carved figures: heights above the ground of the relief, worked out for every point (u, v). Units: width of a bust = 1. ---
def dome(u, v, x, y, a, b, deep):
    return deep * np.sqrt(np.clip(1 - ((u - x) / a) ** 2 - ((v - y) / b) ** 2, 0, None))


def rod(u, v, p, q, r, deep):
    d = np.subtract(q, p)
    t = np.clip(((u - p[0]) * d[0] + (v - p[1]) * d[1]) / max(d @ d, 1e-9), 0, 1)
    return deep * np.sqrt(np.clip(1 - ((u - p[0] - t * d[0]) ** 2 + (v - p[1] - t * d[1]) ** 2) / r ** 2, 0, None))


def dent(u, v, x, y, a, b, deep):
    return deep * np.exp(-((u - x) / a) ** 2 - ((v - y) / b) ** 2)


def head_of(u, v, x, y, k=1.0, beard=False, hair=1.0, veil=False):
    """Face with brow, nose, eyes and mouth in a ring of curls. (x, y): middle of the face; k: size."""
    a, b = (u - x) / k, (v - y) / k
    turn, far = np.arctan2(b - .02, a), np.hypot(a, b)
    curls = dome(a, b, 0, .03, .245 * hair, .275 * hair, .22) * (1 + (.0 if veil else .16) * np.sin(turn * 13 + 2.5 * np.sin(far * 34)))
    curls = np.where((b < -.10) & ~np.bool_(veil) & (not beard), curls * np.clip(1 + (b + .10) * 7, 0, 1), curls)
    face = dome(a, b, 0, -.02, .150, .205, .30)
    face = face + rod(a, b, (0, .055), (0, -.035), .030, .05) * (face > 0) + dent(a, b, 0, -.145, .05, .03, .015)
    for s in (-1, 1):
        face -= dent(a, b, s * .062, .030, .034, .020, .055) * (face > 0)
        face += dent(a, b, s * .062, .078, .050, .014, .022) * (face > 0)
    face -= dent(a, b, 0, -.098, .048, .012, .035) * (face > 0)
    if beard:
        chin = dome(a, b, 0, -.17, .155, .17, .27) * (1 + .12 * np.sin(a * 70) * np.cos(b * 40))
        face = np.maximum(face, np.where(b < -.105, chin, 0))
    return k * np.maximum(curls, face)


def body_of(u, v, folds=.022):
    """Neck, shoulders and chest under a cloak, cut off straight at the bottom."""
    out = np.maximum(dome(u, v, .5, .10, .47, .46, .20), rod(u, v, (.5, .40), (.5, .64), .095, .20))
    chest = (out > 0) & (v < .50)
    lines = np.where(u < .5, u * .9 + v, (1 - u) * .55 + v * 1.1)
    return np.where(chest & (np.hypot((u - .5) / .75, v - .62) > .17), out + folds * np.sin(lines * 58), out)


def bust(u, v, sign=None, beard=False, veil=False):
    """Head and shoulders, 1 wide and 1.2 high. sign: what it carries, for the figures of the zodiac."""
    if sign == 'gemini':
        out = np.maximum(dome(u, v, .28, .08, .30, .44, .18), dome(u, v, .70, .10, .32, .48, .20))
        out = out + .02 * np.sin((u + v) * 58) * (out > 0)
        return np.maximum.reduce([out, rod(u, v, (.28, .38), (.28, .58), .08, .18), rod(u, v, (.70, .4), (.70, .62), .09, .2), head_of(u, v, .28, .74, .82), head_of(u, v, .70, .82, .95)])
    out = np.maximum(body_of(u, v), head_of(u, v, .5, .84, beard=beard, veil=veil, hair={'leo': 1.25}.get(sign, 1.0)))
    more = []
    for s in (-1, 1):
        x = lambda k: .5 + s * k
        more += {'aries': [dome(u, v, x(.27), .84, .10, .12, .2) - dent(u, v, x(.27), .84, .035, .04, .12)],
                 'taurus': [rod(u, v, (x(.16), 1.02), (x(.30), 1.05), .045, .2), rod(u, v, (x(.30), 1.05), (x(.33), 1.17), .032, .18)],
                 'cancer': [rod(u, v, (x(.05), 1.06), (x(.17), 1.16), .045, .24), rod(u, v, (x(.17), 1.16), (x(.06), 1.19), .03, .2)],
                 'virgo': [rod(u, v, (x(.34), .30), (x(.36), .78), .03, .16), dome(u, v, x(.36), .82, .05, .12, .18)] if s > 0 else [],
                 'libra': [dome(u, v, x(.34), .74, .11, .045, .16), rod(u, v, (x(.34), .76), (x(.34), .98), .018, .10), rod(u, v, (.5, 1.10), (x(.38), 1.0), .024, .12)],
                 'scorpio': [rod(u, v, (x(.30), .55), (x(.40), .80), .05, .18), rod(u, v, (x(.40), .80), (x(.33), 1.02), .04, .16), rod(u, v, (x(.33), 1.02), (x(.24), 1.0), .03, .14)] if s > 0 else [],
                 'sagittarius': [rod(u, v, (x(.32), .30), (x(.42), .70), .025, .14), rod(u, v, (x(.42), .70), (x(.32), 1.12), .025, .14), rod(u, v, (x(.32), .30), (x(.32), 1.12), .012, .07)] if s > 0 else [],
                 'capricorn': [rod(u, v, (x(.09), 1.06), (x(.15), 1.19), .032, .2)],
                 'aquarius': [dome(u, v, x(.36), .66, .09, .14, .22), rod(u, v, (x(.36), .78), (x(.40), .90), .035, .16)] if s > 0 else [],
                 'pisces': [rod(u, v, (x(.04), 1.13), (x(.24), 1.10), .045, .22), rod(u, v, (x(.27), 1.06), (x(.27), 1.14), .022, .14)],
                 'sceptre': [rod(u, v, (x(.36), .15), (x(.36), 1.12), .022, .14), dome(u, v, x(.36), 1.14, .045, .05, .16)] if s > 0 else [],
                 'crown': [dome(u, v, x(.10), 1.09, .11, .10, .22)], 'rays': [rod(u, v, (x(.05 + .07 * k), 1.06 - .05 * k), (x(.08 + .11 * k), 1.19 - .07 * k), .02, .13) for k in range(3)],
                 'moon': [rod(u, v, (x(.12), 1.0), (x(.24), 1.17), .03, .16)]}.get(sign, [])
    return np.maximum.reduce([out, *more]) if more else out


def victory(u, v):
    """Winged woman in a belted dress on a small globe, 1 wide and 1.2 high."""
    wing = 0
    for s in (-1, 1):
        x = lambda k: .5 + s * k
        w = np.maximum.reduce([rod(u, v, (x(.10), .80), (x(.30), .98), .10, .13), rod(u, v, (x(.30), .98), (x(.36), .52), .10, .12), rod(u, v, (x(.20), .84), (x(.24), .48), .10, .10)])
        wing = np.maximum(wing, np.where(w > 0, w + .014 * np.sin((v + s * u * .25) * 80), 0))
        wing = np.maximum(wing, np.maximum(rod(u, v, (x(.12), .78), (x(.24), .66), .042, .22), rod(u, v, (x(.24), .66), (x(.29), .90), .036, .22)))       # raised arm
    dress = np.maximum(dome(u, v, .5, .70, .135, .20, .24), rod(u, v, (.5, .56), (.5, .22), .20, .20) * (np.abs(u - .5) < .07 + .17 * np.clip((.62 - v) / .5, 0, 1)))
    dress = np.where((dress > 0) & (v < .57), dress + .022 * np.sin((u - .5) * 85), dress)
    belt = rod(u, v, (.40, .57), (.60, .57), .030, .25)
    return np.maximum.reduce([wing, dress, belt, rod(u, v, (.5, .85), (.5, .93), .05, .2), head_of(u, v, .5, 1.04, .50), dome(u, v, .5, .06, .13, .10, .17)])


def eagle(u, v):
    """Eagle from the front, wings half open and hanging, head to one side, a snake across its breast; 1 wide and 1.3 high."""
    body = dome(u, v, .5, .62, .20, .36, .30)
    body = np.where(body > 0, body + .012 * np.sin(u * 62) * np.sin(v * 50), 0)
    out = np.maximum.reduce([body, dome(u, v, .5, 1.10, .11, .13, .30), rod(u, v, (.5, .85), (.5, 1.05), .10, .28), rod(u, v, (.57, 1.10), (.66, 1.06), .035, .24)])
    for s in (-1, 1):
        x = lambda k: .5 + s * k
        w = np.maximum(rod(u, v, (x(.20), .92), (x(.33), .95), .11, .24), rod(u, v, (x(.33), .95), (x(.31), .30), .13, .19))
        out = np.maximum.reduce([out, np.where(w > 0, w + .016 * np.sin((u * s) * 95) * (v < .75) + .012 * np.sin(v * 70) * (v >= .75), 0), rod(u, v, (x(.10), .40), (x(.11), .18), .055, .24)])
    snake = [(.24, 1.0), (.30, .82), (.46, .60), (.62, .42), (.50, .26), (.36, .16)]
    for p, q in zip(snake, snake[1:]):
        out = np.maximum(out, rod(u, v, p, q, .040, .36))
    return np.maximum(out, dome(u, v, .5, .06, .42, .13, .22) + .015 * np.sin(u * 60) * (v < .15))


def goddess(u, v):
    """Half-round field, 2 wide and 1 high (radius 1): a woman's head and shoulders covered with leaves, among vines, figs and flowers."""
    x, far = u - 1, np.hypot(u - 1, v)
    turn = np.arctan2(v, x)
    out = .02 + 0 * u
    for r, n, size, shift in ((.86, 11, .105, .5), (.64, 8, .10, 0), (.86, 11, .045, 0), (.46, 5, .07, .5)):       # flowers, figs, buds
        for k in range(n):
            t = math.pi * (k + shift) / n if shift else math.pi * k / max(n - 1, 1)
            cx, cy = r * math.cos(t), max(r * math.sin(t), .07)
            a = np.arctan2(v - cy, x - cx)
            d = np.hypot(x - cx, v - cy) / size
            out = np.maximum(out, .085 * np.clip(1 - d ** 2, 0, None) ** .5 * (.72 + .28 * np.cos(a * 5 + k)) + .03 * np.exp(-(d * 4) ** 2))
    vine = .04 * np.clip(1 - np.abs(far - .75 - .055 * np.sin(turn * 16)) / .03, 0, None)
    out = np.maximum(out, vine)
    s = .80                                           # size of the bust inside the field
    a, b = (x / s) + .5, v / s - .0
    figure = np.maximum(dome(a, b, .5, .10, .47, .48, .24), rod(a, b, (.5, .40), (.5, .64), .10, .22))
    row = np.floor(b / .085)
    scale = np.abs(((a / .115 + .5 * (row % 2)) % 1) - .5)
    figure = np.where((figure > 0) & (b < .52), figure + .045 * np.clip(1 - (scale * 2) ** 2, 0, 1) * ((b / .085) % 1), figure)       # leaves like scales
    face = head_of(a, b, .5, .82, 1.0)
    q = np.hypot(a - .5, b - .82)
    w = np.arctan2(b - .82, a - .5)
    leafy = .05 * np.clip(np.cos(w * 9), 0, 1) * np.exp(-((q - .15) / .035) ** 2)      # leaves on forehead, cheeks and chin
    out = np.maximum(out, s * np.maximum(figure, face + leafy * (face > 0)))
    return out * np.clip((1.0 - far) / .02, 0, 1)


def seated(u, v, god):
    """Cult figure 1.5 wide and 2 high: the god between two young bulls, the goddess between two lions."""
    out = np.maximum.reduce([dome(u, v, .75, 1.10, .27, .40, .34), rod(u, v, (.75, .85), (.75, .25), .25, .30)])
    for s in (-1, 1):
        x = lambda k: .75 + s * k
        out = np.maximum.reduce([out, rod(u, v, (x(.14), .72), (x(.13), .20), .12, .40), rod(u, v, (x(.13), .07), (x(.15), .05), .07, .42)])       # knees and feet
        out = np.maximum(out, np.maximum(rod(u, v, (x(.24), 1.28), (x(.33), 1.02), .075, .34), rod(u, v, (x(.33), 1.02), (x(.20 if s > 0 else .40), .95 if s > 0 else 1.30), .062, .40)))
        beast = np.maximum.reduce([dome(u, v, x(.52), .30, .13, .30, .26), dome(u, v, x(.52), .60, .12, .13, .36), rod(u, v, (x(.45), .30), (x(.45), .06), .05, .30), rod(u, v, (x(.59), .30), (x(.59), .06), .05, .30)])
        if god:
            beast = np.maximum.reduce([beast, rod(u, v, (x(.45), .70), (x(.41), .80), .03, .28), rod(u, v, (x(.59), .70), (x(.63), .80), .03, .28)])
        else:
            mane = dome(u, v, x(.52), .59, .18, .19, .30)
            beast = np.maximum(beast, np.where(mane > 0, mane + .015 * np.sin(np.arctan2(v - .59, u - x(.52)) * 11), 0))
        out = np.maximum(out, beast)
    cloth = (np.abs(u - .75) < .27) & (v > .12) & (v < 1.32)
    out = np.where(cloth, out + .022 * np.sin((u + .35 * np.sin(v * 3)) * 64), out)
    head = head_of(u, v, .75, 1.66, .95, beard=god)
    if not god:                                       # crown like a city wall
        head = np.maximum(head, dome(u, v, .75, 1.86, .17, .14, .26) * (v > 1.80) * (.8 + .2 * np.sign(np.sin(u * 60))))
    return np.maximum.reduce([out, rod(u, v, (.75, 1.3), (.75, 1.5), .09, .3), head])


def bearer(u, v):
    """Victory who holds up a ring with the signs of the zodiac round a goddess; 1 wide and 2.6 high."""
    x, y = u - .5, v - 1.95
    far, turn = np.hypot(x, y), np.arctan2(y, x)
    ring_ = np.where((far > .30) & (far < .48), .16 + .05 * np.clip(np.cos(turn * 12), 0, 1), 0)
    inside = np.where(far <= .30, .05, 0)
    return np.maximum.reduce([np.where(v < 1.5, victory(u, np.clip(v - .28, 0, 1.2)) * (v > .28), 0), ring_, inside, np.where(far < .30, bust(x / .55 + .5, y / .55 + .55), 0) * .7, dome(u, v, .5, .16, .17, .16, .2)])


def relief(mesh, face, u, y, width, tall, shape, size, step, color, evidence, mirror=False, back=False):
    """Puts a carved figure on a wall: lower left corner (u, y), width in metres; size: width and height in the figure's own units.
    back: closes it with the same shape turned to the other side, for figures that stand free."""
    k = width / size[0]
    nu, nv = max(8, round(width / step)), max(8, round(tall / step))
    a, b = np.meshgrid(np.linspace(0, size[0], nu + 1), np.linspace(0, size[1], nv + 1), indexing='ij')
    z = np.clip(shape(a, b), 0, None)
    z[[0, -1], :], z[:, -1] = 0, 0
    if mirror:
        z = z[::-1]
    da, db = np.gradient(z, a[:, 0], b[0])
    up, sheets = np.array([0, 1.0, 0]), ((1, 1), (-1, .6)) if back else ((1, 1),)
    for sign, strong in sheets:
        p = np.asarray(face.o, float) + (u + a * k)[..., None] * face.a + (y + b * tall / size[1])[..., None] * up + (z * k * sign * strong)[..., None] * face.n
        n = -(da * strong)[..., None] * face.a - (db * strong)[..., None] * up + sign * face.n
        used = np.maximum.reduce([z[:-1, :-1], z[1:, :-1], z[1:, 1:], z[:-1, 1:]]) > 0
        ids = -np.ones(z.shape, int)
        i, j = np.nonzero(used)
        for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)):
            ids[i + di, j + dj] = 0
        keep = ids == 0
        ids[keep] = np.arange(keep.sum())
        q = np.stack([ids[i, j], ids[i + 1, j], ids[i + 1, j + 1], ids[i, j + 1]], 1)
        if face.flip != (sign < 0):
            q = q[:, ::-1]
        mesh.add(p[keep], n[keep], np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]], color, evidence)


def scrolls(mesh, face, u0, u1, y0, y1, step, color, evidence, upright=False, deep=.03):
    """Running vine: a wavy stem with a flower or a bunch of grapes in every turn."""
    long, wide = (y1 - y0, u1 - u0) if upright else (u1 - u0, y1 - y0)
    n = max(1, round(long / wide))

    def vine(u, v):
        s, t = (v, u) if upright else (u, v)
        s = s / long * n
        t = t / wide - .5
        cell, m = np.floor(np.clip(s, 0, n - 1e-6)), 0
        c = s - cell - .5
        wave = np.abs(t - .34 * np.cos(math.pi * s)) / .09
        d, w = np.hypot(c, t), np.arctan2(t, c)
        flower = np.where(cell % 2 == 0, np.clip(1 - (d / .27) ** 2, 0, 1) ** .5 * (.7 + .3 * np.cos(w * 5)), np.clip(1 - (d / .24) ** 2, 0, 1) ** .5 * (.75 + .25 * np.sin(c * 50) * np.sin(t * 50)))
        m = np.maximum(np.clip(1 - wave ** 2, 0, 1) ** .5 * .8, flower)
        edge = np.minimum.reduce([s, n - s, (t + .5) * 3, (.5 - t) * 3])
        return deep * m * np.clip(edge * 6, 0, 1)
    relief(mesh, face, u0, y0, u1 - u0, y1 - y0, vine, (u1 - u0, y1 - y0), step, color, evidence)


def horned(mesh, x, z, y0, y1, r, lod, color, evidence, turned=0.0):
    """Plain Nabataean capital with four horns."""
    h = y1 - y0
    mesh.lathe(x, z, [(y0, r), (y0 + .06 * h, r * 1.12), (y0 + .15 * h, r * 1.12), (y0 + .19 * h, r * 1.02), (y0 + .5 * h, r * 1.14), (y0 + .72 * h, r * 1.34)], color, evidence, (20, 10)[lod])
    for t in (math.pi / 4, -math.pi / 4):
        slab(mesh, (x, z), r * 1.95, r * .34, y0 + .60 * h, y0 + .84 * h, t + turned, color, evidence)
    slab(mesh, (x, z), r * 1.28, r * 1.28, y0 + .56 * h, y0 + .85 * h, turned, color, evidence)
    slab(mesh, (x, z), r * 1.5, r * 1.5, y0 + .85 * h, y1, turned, color, evidence)


def closed(mesh, face, u0, u1, base, top, thick, stands, evidence):
    """The two free ends of a wall."""
    for u, side in ((u0, -1), (u1, 1)):
        f = Face(face.o + face.a * u, face.n, face.a * side)
        for a, b, e in ((base, max(base, stands), MEASURED), (max(base, stands), top, evidence)):
            if b - a > .01:
                f.quad(mesh, ((-thick, a, 0), (0, a, 0), (0, b, 0), (-thick, b, 0)), STONE, e)


def collar(mesh, x, z, y, r, lod):
    """Ring of upright leaves round the foot of a column of the front, as on the drawing."""
    for k in range(10):
        a = 2 * math.pi * (k + .5) / 10
        out = np.array([math.cos(a), 0, math.sin(a)])
        if out[2] > -.45:
            leaf(mesh, np.array([x, y, z]) + out * r * .97, out, np.array([-out[2], 0, out[0]]), r * .62, .36, r * .16, (5, 2)[lod], CARVED, INFERRED, .25)


SKY = ['crown', 'crown', 'rays', 'moon', None, 'crown', None, None, 'sceptre', None, None, 'sceptre']


def entablature(mesh, lod):
    """Beam, frieze and cornice, stepping forward over the columns; twelve busts of gods with a Victory between each two."""
    far, near = .5, .16
    path = [(-HALF, -.9), (-HALF, far), (-4.05, far), (-4.05, near), (-2.45, near), (-2.45, far), (-1.55, far), (-1.55, near)]
    path = path + [(-x, z) for x, z in path[::-1]]
    a, f, c = .34, .46, .20
    y = CAPITAL_TOP
    sweep(mesh, path, [(o * a, y + t * a) for o, t in ARCHITRAVE], [STONE, STONE, STONE, CARVED, CARVED, CARVED, CARVED], INFERRED, caps=False)
    sweep(mesh, path, [(.02, y + a), (.02, y + a + f)], STONE, INFERRED, caps=False)
    sweep(mesh, path, [(o * c * 1.1, y + a + f + t * c) for o, t in CORNICE], CARVED, INFERRED, caps=False)
    for (x0, z0), (x1, z1) in zip(path[1:-1], path[2:-1]):
        if x1 - x0 > .1:
            mesh.quad((x0, y, -.02), (x1, y, -.02), (x1, y, z0), (x0, y, z0), STONE, INFERRED)
            face = south(z0 + .024)
            face.quad(mesh, ((x0 + .03, y + a + .01, 0), (x1 - .03, y + a + .01, 0), (x1 - .03, y + a + f - .01, 0), (x0 + .03, y + a + f - .01, 0)), RED, HYPOTHETICAL)
    n, step = 23, (.030, .085)[lod]
    pitch = 2 * (HALF - .10) / n
    for i in range(n):
        x = -HALF + .10 + pitch * (i + .5)
        z = far if any(p <= x <= q for p, q in ((-HALF, -4.05), (-2.45, -1.55), (1.55, 2.45), (4.05, HALF))) else near
        w = min(pitch * .98, f * .97 / 1.2)
        sign = SKY[i // 2]
        shape = victory if i % 2 else lambda u, v, s=sign, k=i // 2: bust(u, v, s, beard=k in (1, 5, 11))
        relief(mesh, south(z + .03), x - w / 2, y + a + .008, w, f * .97, shape, (1.0, 1.2), step, CARVED, INFERRED)
    return path


def front(mesh, lod):
    face = south(0)
    way = hole(-DOOR[0], DOOR[0], .001, DOOR[1] + STEP, evidence=MEASURED)
    solid(mesh, face, -HALF, HALF, 0, BEAM_TOP, ENDS, STONE, [way], 1.0, INFERRED, lod=lod, courses=.5, cap=False)
    leaves(mesh, face, {**way, 'y0': STEP * .5}, WOOD, IRON, ENDS * 1.2)
    for a, b in ((-HALF - .15, -1.0), (1.0, HALF + .15)):       # moulded base under the front
        box(mesh, a, b, 0, STEP, -.3, .62, CARVED, MEASURED)
    box(mesh, -1.0, 1.0, 0, STEP * .5, -ENDS, .62, CARVED, MEASURED)
    for x in COLUMNS:
        engaged(mesh, x, .08, STEP, CAPITAL_TOP, R, lod, CARVED, .9)
        collar(mesh, x, .08, STEP + .42, R, lod)
    for s in (-1, 1):
        engaged(mesh, s * 4.42, .08, STEP, CAPITAL_TOP, R, lod, CARVED, .75)
        collar(mesh, s * 4.42, .08, STEP + .42, R, lod)
        mesh.lathe(s * 4.42, .08, [(2.7, R * .985), (5.6, R * .935)], CARVED, INFERRED, (72, 24)[lod], (18, 0)[lod], .07 if not lod else 0)
        pier(mesh, s * 4.78, s * (HALF + .02), -.8, .48, STEP, CAPITAL_TOP, STONE, CARVED, .9)
        # Door: a pilaster on each side carries a beam.
        for a, b, y0, y1, d, e in ((.86, 1.24, STEP, 1.1, .16, MEASURED), (.86, 1.24, 1.1, 3.72, .16, INFERRED), (.82, 1.30, 3.72, 3.80, .20, INFERRED), (.80, 1.36, 3.80, 3.90, .25, INFERRED), (.82, 1.32, STEP, STEP + .12, .22, MEASURED)):
            face.box(mesh, *sorted((s * a, s * b)), y0, y1, 0, d, CARVED, e)
    lo, hi = LINTEL
    face.box(mesh, -.86, .86, DOOR[1] + STEP, lo, 0, .06, STONE, INFERRED)
    for y0, y1, d, w in ((lo, lo + .22, .17, 1.28), (lo + .22, lo + .27, .21, 1.31), (lo + .27, hi - .20, .17, 1.28), (hi - .20, hi - .10, .28, 1.40), (hi - .10, hi, .38, 1.50)):
        face.box(mesh, -w, w, y0, y1, 0, d, CARVED, INFERRED)
    # Half-round field over the door with the goddess covered with leaves.
    r, n = FIELD, (24, 12)[lod]
    for i in range(n):
        t0, t1 = math.pi * i / n, math.pi * (i + 1) / n
        prism(mesh, ring((0, hi), r - .01, r + .07, t0, t1, 1), (0, 0, 0), (1, 0, 0), (0, 0, 1), 0, .26, CARVED, INFERRED)
        prism(mesh, ring((0, hi), r + .07, r + .14, t0, t1, 1), (0, 0, 0), (1, 0, 0), (0, 0, 1), 0, .36, CARVED, INFERRED)
    prism(mesh, [(r * math.cos(math.pi * i / n), hi + r * math.sin(math.pi * i / n)) for i in range(n + 1)], (0, 0, 0), (1, 0, 0), (0, 0, 1), 0, .08, STONE, INFERRED)
    relief(mesh, south(.082), -r, hi + .002, 2 * r, r, goddess, (2.0, 1.0), (.034, .11)[lod], CARVED, INFERRED)
    prism(mesh, [(-.16, hi + r + .12), (.16, hi + r + .12), (.28, 6.5), (-.28, 6.5)], (0, 0, 0), (1, 0, 0), (0, 0, 1), 0, .34, CARVED, INFERRED)
    entablature(mesh, lod)
    gable(mesh, HALF + .05, BEAM_TOP, GABLE_TOP - BEAM_TOP, .5, .5, lod, STONE, CARVED, birds=False)
    for y0, y1, w in ((GABLE_TOP - .12, GABLE_TOP + .10, .20), (GABLE_TOP + .10, GABLE_TOP + .22, .38)):       # base and eagle on the point of the gable
        box(mesh, -w, w, y0, y1, .12, .62, CARVED, INFERRED)
    relief(mesh, south(.37), -.25, GABLE_TOP + .22, .50, .64, eagle, (1.0, 1.3), (.022, .06)[lod], CARVED, INFERRED, back=True)
    solid(mesh, south(0), -HALF, HALF, BEAM_TOP, WALL_TOP, ENDS, STONE, (), None, INFERRED, lod=lod, courses=.5)
    closed(mesh, south(0), -HALF, HALF, 0, WALL_TOP, ENDS, 1.0, INFERRED)
    for y0, y1, d in ((WALL_TOP - .50, WALL_TOP - .44, .04), (WALL_TOP - .22, WALL_TOP - .12, .08), (WALL_TOP - .12, WALL_TOP + .02, .17)):
        box(mesh, -HALF - d, HALF + d, y0, y1, -ENDS - d, d, CARVED, INFERRED)


def enclosure(mesh, lod):
    e = HYPOTHETICAL
    for f, a, b, thick in ((east(HALF), DEEP, -ENDS, SIDE), (west(-HALF), DEEP, -ENDS, SIDE), (north(DEEP), -HALF, HALF, ENDS)):
        solid(mesh, f, a, b, 0, INNER, thick, STONE, (), 1.0, e, lod=lod, courses=.5)
        f.box(mesh, a - .16 * (thick == ENDS), b + .16 * (thick == ENDS), INNER - .3, INNER + .02, -.2, .16, CARVED, e)
    z, w, h = ALTAR                                 # altar tower inside, open to the sky
    g, spring, crown, deep = NICHE
    f = south(z + w)
    box(mesh, -w - .02, w + .02, 0, .12, z - w - .02, z + w + .12, CARVED, MEASURED)
    solid(mesh, f, -w + .13, w - .13, .12, 2.30, deep, STONE, [hole(-g, g, .20, crown, rise=crown - spring, shape='flat', evidence=INFERRED)], .5, INFERRED, lod=lod, inside=False, cap=False)
    box(mesh, -g - .05, g + .05, .15, crown + .02, z + w - deep - .05, z + w - deep, STONE, INFERRED)
    box(mesh, -w + .13, w - .13, .12, 2.30, z - w, z + w - deep - .01, STONE, INFERRED)
    for s in (-1, 1):                               # corner pilasters: base, panel with a vine, floral capital
        c = s * .93
        for y0, y1, k, d, q in ((.12, .20, .19, .10, MEASURED), (.20, .27, .165, .07, MEASURED), (.27, 2.08, .135, .04, INFERRED), (2.08, 2.12, .15, .06, INFERRED), (2.12, 2.24, .165, .08, INFERRED), (2.24, 2.30, .21, .13, INFERRED)):
            box(mesh, c - k, c + k, y0, y1, z - w * .6, z + w + d, CARVED, q)
        scrolls(mesh, south(z + w + .042), c - .085, c + .085, 1.0, 2.06, (.017, .05)[lod], CARVED, INFERRED, True, .022)
        for k in range(3):
            leaf(mesh, (c + (k - 1) * .10, 2.11, z + w + .08), (0, 0, 1), (1, 0, 0), .10, .13, .05, (4, 2)[lod], CARVED, INFERRED, .3)
    m = (14, 7)[lod]                                # raised band round the arch
    rad = (g * g + (crown - spring) ** 2) / (2 * (crown - spring))
    half = math.asin(g / rad)
    for i in range(m):
        t0, t1 = math.pi / 2 - half + 2 * half * i / m, math.pi / 2 - half + 2 * half * (i + 1) / m
        prism(mesh, ring((0, crown - rad), rad, rad + .13, t0, t1, 1), (0, 0, z + w), (1, 0, 0), (0, 0, 1), 0, .05, CARVED, INFERRED)
    prism(mesh, [(-.08, 2.0), (.08, 2.0), (.16, 2.08), (-.16, 2.08)], (0, 0, z + w), (1, 0, 0), (0, 0, 1), 0, .07, CARVED, INFERRED)
    box(mesh, -w + .06, w - .06, 2.30, 2.50, z - w + .06, z + w + .02, STONE, INFERRED)
    scrolls(mesh, south(z + w + .022), -w + .10, w - .10, 2.33, 2.48, (.018, .05)[lod], CARVED, INFERRED)
    for y0, y1, d in ((2.50, 2.55, .06), (2.55, h, .13)):
        box(mesh, -w - d, w + d, y0, y1, z - w - d, z + w + d, CARVED, INFERRED)
    back = south(z + w - deep + .001)
    step = (.024, .07)[lod]
    relief(mesh, back, -.62, .20, .60 * 1.03, 1.07, lambda u, v: seated(u, v, True), (1.5, 2.0), step, CARVED, INFERRED)
    relief(mesh, back, .01, .20, .60 * 1.01, 1.02, lambda u, v: seated(u, v, False), (1.5, 2.0), step, CARVED, INFERRED)
    relief(mesh, back, -.19, .82, .38, 1.02, bearer, (1.0, 2.6), step * .75, CARVED, INFERRED)
    for k in range(9):                              # stair on its left side (south)
        box(mesh, -w - .75, -w + .13, 0, h * (k + 1) / 10, z + w - .28 * (k + 1), z + w - .28 * k, PLAIN, INFERRED)
    x0, x1 = -HALF + SIDE, HALF - SIDE
    for i in range(4):
        for j in range(4):
            floor(mesh, x0 + (x1 - x0) * i / 4, x0 + (x1 - x0) * (i + 1) / 4, DEEP + ENDS + 10.4 * j / 4, DEEP + ENDS + 10.4 * (j + 1) / 4, .012, PAVING, MEASURED)


def court(mesh, lod):
    x0, x1, z0, z1 = COURT
    t, e = .75, HYPOTHETICAL
    solid(mesh, west(x0 - t), z0 - t, z1 + t, 0, COURT_WALL, t, STONE, (), .5, e, lod=lod, courses=.45)
    solid(mesh, east(x1 + t), z0 - t, z1 + t, 0, COURT_WALL, t, STONE, (), .5, e, lod=lod, courses=.45)
    solid(mesh, north(z0 - t), x0 - t, x1 + t, 0, COURT_WALL, t, STONE, (), .5, e, lod=lod, courses=.45)
    outer, gate = south(z1 + t), hole(-ENTRANCE, ENTRANCE, 0, 2.9, evidence=MEASURED)
    solid(mesh, outer, x0 - t, x1 + t, 0, COURT_WALL, t, STONE, [gate], .5, e, lod=lod, courses=.45)
    # Entrance front: half-columns and pilasters are on the plan, plain capitals and busts are in the text; heights are guesses.
    for s in (-1, 1):
        x, r, z = s * ENTRANCE_COLUMNS, .35, z1 + t + .02
        slab(mesh, (x, z), r * 1.4, r * 1.4, 0, .12, 0, CARVED, INFERRED)
        mesh.lathe(x, z, [(.12, r * 1.36), (.20, r * 1.4), (.28, r * 1.16), (.36, r * 1.2), (.42, r)], CARVED, INFERRED, (24, 12)[lod])
        mesh.lathe(x, z, [(.42, r), (3.35, r * .92)], CARVED, e, (24, 12)[lod])
        horned(mesh, x, z, 3.35, 3.80, r * .92, lod, CARVED, e)
        a, b = sorted((s * ENTRANCE_PIERS - .28, s * ENTRANCE_PIERS + .28))
        outer.box(mesh, a, b, 0, 3.4, 0, .2, CARVED, e)
        outer.box(mesh, a - .08, b + .08, 0, .3, 0, .28, CARVED, INFERRED)
        outer.box(mesh, a - .08, b + .08, 3.4, 3.8, 0, .28, CARVED, e)
        a, b = sorted((s * (ENTRANCE + .02), s * (ENTRANCE + .36)))
        outer.box(mesh, a, b, 0, 2.45, 0, .12, CARVED, INFERRED)
        outer.box(mesh, a - .04, b + .04, 2.45, 2.55, 0, .17, CARVED, INFERRED)
        outer.box(mesh, a - .02, b + .02, 2.55, 2.98, 0, .06, STONE, INFERRED)
        relief(mesh, south(z1 + t + .062), a + .01, 2.56, .34, .41, lambda u, v, s=s: bust(u, v, 'crown' if s < 0 else 'sceptre', beard=s > 0), (1.0, 1.2), (.026, .08)[lod], CARVED, INFERRED)
    outer.box(mesh, -ENTRANCE - .45, ENTRANCE + .45, 2.98, 3.2, 0, .24, CARVED, e)
    outer.box(mesh, -4.95, 4.95, 3.8, 4.08, 0, .30, STONE, e)
    outer.box(mesh, -5.05, 5.05, 4.08, COURT_WALL + .02, 0, .42, CARVED, e)
    for x, wall in zip(ROWS, (x0, x1)):
        for z in PLACES:
            found = any(abs(x - a) < .1 and abs(z - b) < .1 for a, b in FOUND)
            foot = MEASURED if found else e
            slab(mesh, (x, z), .33, .33, 0, .08, 0, CARVED, foot)
            mesh.lathe(x, z, [(.08, .32), (.14, .33), (.19, .28), (.24, .29), (.28, .24), (.6, .238)], CARVED, foot, (20, 10)[lod])
            mesh.lathe(x, z, [(.6, .238), (SMALL - .36, .218)], CARVED, e, (20, 10)[lod])
            horned(mesh, x, z, SMALL - .36, SMALL, .218, lod, CARVED, e)
        a, b = PLACES[0] - .4, PLACES[-1] + .4
        for i in range(8):
            p, q = a + (b - a) * i / 8, a + (b - a) * (i + 1) / 8
            box(mesh, x - .22, x + .22, SMALL, SMALL + .34, p, q, CARVED, e)
            u, v = sorted((wall, x - (.36 if wall > 0 else -.36)))
            box(mesh, u, v, SMALL + .34, SMALL + .58, p, q, ROOF, e)
        for z in np.arange(a + .3, b, .85 if lod == 0 else 1.7):
            u, v = sorted((wall, x))
            box(mesh, u, v, SMALL + .18, SMALL + .335, z - .07, z + .07, WOOD, e)
    n, m = 10, 14
    for i in range(n):
        for j in range(m):
            a, b, c, d = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n, z0 + (z1 - z0) * j / m, z0 + (z1 - z0) * (j + 1) / m
            floor(mesh, a, b, c, d, 0, PAVING, MEASURED)
    x, z, w = SMALL_ALTAR
    box(mesh, x - w, x + w, 0, .22, z - w, z + w, CARVED, MEASURED)
    box(mesh, x - w + .12, x + w - .12, .22, 1.25, z - w + .12, z + w - .12, STONE, e)
    box(mesh, x - w + .02, x + w - .02, 1.25, 1.45, z - w + .02, z + w - .02, CARVED, e)


def build(lod):
    mesh = Mesh()
    front(mesh, lod)
    enclosure(mesh, lod)
    court(mesh, lod)
    x0, x1, z0, z1 = COURT
    ground(mesh, (x0 - .75, x1 + .75, z0 - .75, z1 + .75), (-22, 22, -30, 32), -.05, EARTH)
    return finish(mesh, lod, ROUGHNESS, limit=(1.2, 3.4), light=150)


def check(v, n, c, f):
    real = v[c[:, 3] == MEASURED]
    for x, z in FOUND:
        near = real[(np.hypot(real[:, 0] - x, real[:, 2] - z) < .5) & (real[:, 1] > .02)]
        assert abs((near[:, 0].max() + near[:, 0].min()) / 2 - x) < .01
    assert abs(v[c[:, 3] >= HYPOTHETICAL][:, 1].max() - WALL_TOP) < .03


if __name__ == '__main__':
    save(OUT, build, check, 'Temple of Khirbet et-Tannur', Path(__file__).name)
