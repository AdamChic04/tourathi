"""Build assets/ar/mafraq-umm-al-jimal-barracks/model.glb: the Barracks of Umm al-Jimal.

The plan is the one Butler measured and published in 1913. Heights were measured on visitors'
photographs, because the heights he drew do not fit them. Shown as it was after the changes of
the 5th-6th century, when the towers, the present gate and the chapel were there.
See docs/ar/RECONSTRUCTION_EVIDENCE.md.
Usage: python tools/ar/build_mafraq_umm_al_jimal_barracks.py
"""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from build_great_temple import Mesh, shade, write_glb

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'mafraq-umm-al-jimal-barracks'
MEASURED, INFERRED, HYPOTHETICAL, PLATFORM, CONTEXT = 255, 170, 85, 40, 0

# Frame: middle of the east wall, on its outer face; the sill of the gate is 10 cm above 0.
# +X is the visitor's right (north), +Z points at the visitor (east).
# --- Butler's plan of 1913, 33.50 x 55.50 m. ---
HALF, WEST = 27.75, -33.5
THICK, INNER = .90, .75                     # outer wall (he gives 0.80-1.10 m) and the walls round the yard
NORTH_X, SOUTH_X = 21.77, -23.06            # fronts of the rooms on the north and south sides
EAST_Z, EAST_DEEP_Z, STEP_X = -5.36, -8.84, 7.27
WEST_Z, WEST_DEEP_Z = -24.04, -24.88
TOWER = 4.40
# --- Measured on 15 visitors' photographs that were located together with the plan. ---
ROOF = 5.05                                 # top of the ledge on the tower, level with the roofs
LEDGE = (4.78, 5.02)
TOWER_STANDS, TOWER_CORNICE = 13.45, 13.25
BLOCK_X, BLOCK_CORNICE, BLOCK_TOP = (-.50, 5.50), 9.20, 11.35     # high block on the west side
BALCONY = 4.00
GATE = (13.72, 14.65, 1.60)
GATE_BOX = (13.72, 14.54, 5.38, 6.88)
CHAPEL = (-13.20, -.25, 19.0)              # at its front; its two long walls do not stand square to the outer wall:
CHAPEL_ROOT = (-13.28, -1.18)               # where they meet it (photograph of 5 November 2025; Butler gives a width of about 12.1 m)
CHAPEL_CORNICE = 5.20
# --- Worked out: "3 m above the roofs" (Butler); the south wall still stands to 8.3 m. ---
WALL_TOP = 8.35
PARAPET, CHAPEL_TOP, UPPER_TOP, TOWER_TOP = 5.85, 5.95, 8.75, 14.15
UPPER_X = (-23.35, -12.4)                   # second storey beside the tower, from Butler's section

PLASTER = (224, 208, 178)                    # only inside the chapel, where Butler found it in three coats
SMOOTH = (112, 104, 97)                     # finely dressed basalt of the tower and the high block
BAND = (243, 231, 205)
BASALT = (92, 86, 81)
LATER = (91, 86, 81)                        # the chapel: the same stone in lower rows
TRIM = (100, 94, 89)                        # single long blocks: frames, ledges, corbels, slabs, steps
DARK = (42, 38, 36)
LETTER = (104, 52, 42)                      # cut letters; traces of red paint were found in them
ROOFING = (96, 90, 84)
PAVING = (170, 150, 124)
ROUGHNESS = {PLASTER: .56, SMOOTH: .50, BAND: .50, BASALT: .85, LATER: .85, TRIM: .8, DARK: .95, LETTER: .9, ROOFING: .95, PAVING: .97}

# What stands today: (position along the wall, height).
EAST_SOUTH = ((-23.35, 6.3), (-22.7, 7.1), (-21.5, 7.2), (-20.9, 7.45), (-19.87, 7.45), (-19.75, 7.29), (-19.06, 7.29), (-18.6, 7.1), (-18.45, 6.95), (-18.4, 6.7),
              (-18.13, 6.67), (-18.08, 6.55), (-17.86, 6.5), (-17.8, 6.2), (-17.0, 5.4), (-16.2, 5.2), (-15.2, 4.1), (-14.4, 3.7), (-13.0, 3.5))
EAST_NORTH = ((-1.18, 3.56), (-.5, 3.56), (0, 3.76), (1.0, 3.76), (1.2, 3.5), (1.9, 3.35), (3.3, 3.25), (4.97, 3.5), (6.9, 3.64), (8.7, 3.84), (8.8, 4.07), (10.95, 4.09),
              (11.1, 4.47), (11.3, 5.0), (11.9, 5.24), (12.0, 6.0), (12.24, 6.9), (12.45, 7.4), (15.55, 7.42), (15.75, 6.93), (15.9, 5.9), (16.03, 5.05), (16.3, 4.86),
              (16.57, 4.42), (16.72, 3.86), (16.82, 3.42), (22.4, 3.4), (22.8, 3.63), (23.54, 3.9), (23.62, 5.74), (23.95, 6.5), (23.97, 7.05), (24.3, 7.45), (25.66, 7.35),
              (27.06, 7.06), (27.75, 7.0))
SOUTH = ((4.4, 8.3), (11.0, 8.2), (12.0, 7.7), (14.0, 5.9), (15.5, 4.0), (17.5, 2.7), (18.5, 2.3), (33.5, 2.3))
NORTH = ((0, 6.9), (1.2, 6.5), (1.6, .3), (33.5, .3))         # only the corner is seen on the photographs
BLOCK_FRONT = ((-.5, 11.1), (.2, 11.0), (.35, 9.9), (1.3, 8.25), (4.1, 8.2), (4.5, 9.2), (4.9, 11.1), (5.5, 11.35))
# The chapel on the photograph of 5 November 2025; the south wall is seen from inside, over the low front.
CHAPEL_EAST = ((-13.2, 1.65), (-9.07, 1.6), (-9.05, 1.87), (-8.1, 1.93), (-5.32, 1.91), (-5.3, 2.2), (-5.06, 2.23), (-5.05, 2.81), (-4.76, 2.87), (-4.74, 3.14),
               (-4.41, 3.35), (-4.4, 4.13), (-4.18, 4.16), (-4.16, 4.36), (-3.17, 4.38), (-3.14, 4.6), (-2.1, 4.55), (-.85, 4.62), (-.25, 4.66))
CHAPEL_NORTH = ((0, 4.0), (7.6, 3.99), (9.8, 4.05), (10.9, 4.08), (11.0, 4.17), (15.1, 4.12), (15.5, 4.3), (15.9, 4.6), (16.9, 4.64), (17.3, 4.58), (18.4, 4.6), (19.1, 4.64))
CHAPEL_SOUTH = ((0, 4.8), (.85, 4.8), (.9, 5.05), (10.5, 5.0), (12.5, 4.9), (13.6, 4.75), (14.4, 4.7), (14.45, 4.3), (15.7, 4.2), (15.75, 3.85),
                (16.2, 3.85), (16.25, 3.5), (16.55, 3.5), (16.6, 3.2), (17.0, 3.2), (17.05, 2.8), (17.5, 2.8), (17.55, 2.4), (18.1, 2.35), (18.15, 1.65), (19.1, 1.65))


def level(x):
    """Ground outside the building today; it rises towards the tower and the chapel."""
    return float(np.interp(x, (-28, -13, 0, 4.4, 11.7, 19, 28), (.80, .72, .62, .55, .14, -.10, -.20)))


def front(x):
    """The same 19 m out, along the front of the chapel."""
    return float(np.interp(x, (-28, -13, -9, 0, 14, 28), (.10, .03, .18, .21, -.15, -.35)))


class Face:
    """One side of a wall: u runs along it, d comes out of it."""

    def __init__(self, origin, along, out):
        self.o, self.a, self.n = (np.asarray(v, float) for v in (origin, along, out))
        self.flip = np.cross(self.a, [0, 1, 0]) @ self.n < 0

    def quad(self, mesh, corners, color, evidence):
        """corners: four (u, y, d), anticlockwise when u points right."""
        q = [self.o + self.a * u + np.array([0, y, 0]) + self.n * d for u, y, d in corners]
        mesh.quad(*(q[::-1] if self.flip else q), color, evidence)

    def box(self, mesh, u0, u1, y0, y1, d0, d1, color, evidence, back=False):
        """Block on the wall; the side that touches the wall is left out."""
        sides = [((u0, y0, d1), (u1, y0, d1), (u1, y1, d1), (u0, y1, d1)), ((u1, y0, d1), (u1, y0, d0), (u1, y1, d0), (u1, y1, d1)),
                 ((u0, y0, d0), (u0, y0, d1), (u0, y1, d1), (u0, y1, d0)), ((u0, y1, d1), (u1, y1, d1), (u1, y1, d0), (u0, y1, d0)),
                 ((u0, y0, d0), (u1, y0, d0), (u1, y0, d1), (u0, y0, d1))]
        if back:
            sides.append(((u1, y0, d0), (u0, y0, d0), (u0, y1, d0), (u1, y1, d0)))
        for s in sides:
            self.quad(mesh, s, color, evidence)


def opening(u, width, y0, y1, door=False, deep=.42, frame=False):
    return dict(a=u - width / 2, b=u + width / 2, y0=y0, y1=y1, door=door, deep=deep, frame=frame or door)


def wall(mesh, face, u0, u1, base, top, color, stands=None, holes=(), thick=0.0, inside=None, finish=1.6, rest=INFERRED, core=0.0):
    """Outer face of a wall with openings. stands: height that is still there along the wall.
    With thick the top is closed, and inside gives the height from which the back is seen.
    core: thickness of the part that stands (thick, if not given): its broken top and its back are real too.
    An opening with 'inner' (a, b, y0, y1) is wider at the back; a 'bare' one gets no sides here."""
    core = (core or thick) if stands is not None else 0
    low = base if callable(base) else lambda u: base
    high = (lambda u: float(np.interp(u, *zip(*stands)))) if isinstance(stands, tuple) else (lambda u: stands)
    cuts = {u0, u1} | {h[k] for h in holes for k in 'ab'}
    if isinstance(stands, tuple):
        cuts |= {s[0] for s in stands if u0 < s[0] < u1}
    cuts = sorted(cuts)
    for a, b in zip(cuts, cuts[1:]):
        if b - a < 1e-6:
            continue
        count = max(1, int(np.ceil((b - a) / finish)))
        for i in range(count):
            p, q = a + (b - a) * i / count, a + (b - a) * (i + 1) / count
            m = (p + q) / 2
            here = [h for h in holes if h['a'] < m < h['b']]
            line = lambda t: min(high(t), top) if stands is not None else top
            rows = [(low, line, MEASURED), (line, lambda t: top, rest)] if stands is not None else [(low, lambda t: top, rest)]
            for f, g, evidence in rows:
                parts = [(f, g)]
                for h in here:
                    parts = [r for s, t in parts for r in ((s, lambda x, t=t, h=h: min(t(x), h['y0'])), (lambda x, s=s, h=h: max(s(x), h['y1']), t))]
                for s, t in parts:
                    if t(m) - s(m) > .01:
                        # Pieces overlap by 2 mm: where they only touch, light shows through as dots.
                        o = .002
                        corners = ((p - o, s(p) - o, 0), (q + o, s(q) - o, 0), (q + o, max(t(q), s(q)) + o, 0), (p - o, max(t(p), s(p)) + o, 0))
                        # Start at the taller end: where the piece runs out to a point its direction is not defined.
                        face.quad(mesh, corners if t(q) - s(q) > t(p) - s(p) else corners[3:] + corners[:3], color, evidence)
            if core and line(m) - low(m) > .02 and p < u1 - .08:
                y, z = line(p), line(q)
                if m < u1 - .002 and y + z < 2 * top - .02:
                    face.quad(mesh, ((p, y, 0), (q, z, 0), (min(q, u1 - .07), z, -core), (p, y, -core)), color, MEASURED)
                e, g = max(p, u0 + .04), min(q, u1 - .07)          # the long walls of the chapel meet its front at a slant
                back = sorted((h['inner'] for h in holes if 'inner' in h), key=lambda h: h[2])
                for i0, i1 in zip(stops := sorted({e, g} | {t for h in back for t in h[:2] if e < t < g}), stops[1:]):
                    c, floor = (i0 + i1) / 2, low
                    for f, t in [(None, None)] if not back else [(h, None) for h in back if h[0] < c < h[1]] + [(None, None)]:
                        up = line if f is None else (lambda x, f=f: min(line(x), f[2]))
                        if up(c) - floor(c) > .01:
                            face.quad(mesh, ((i1, floor(i1), -core), (i0, floor(i0), -core), (i0, max(up(i0), floor(i0)), -core), (i1, max(up(i1), floor(i1)), -core)), color, MEASURED)
                        floor = floor if f is None else (lambda x, f=f: f[3])
            if thick:
                face.quad(mesh, ((p, top, 0), (q, top, 0), (q, top, -thick), (p, top, -thick)), color, rest)
                if inside is not None:
                    e, g = max(p, u0 + .04), min(q, u1 - .04)      # must not cut through the wall round the corner
                    face.quad(mesh, ((g, inside, -thick), (e, inside, -thick), (e, top, -thick), (g, top, -thick)), color, rest)
    for h in holes:
        if h.get('bare'):
            continue
        evidence = MEASURED if stands is not None and 'plan' not in h and high((h['a'] + h['b']) / 2) >= h['y1'] else INFERRED
        a, b, c, e, d = h['a'], h['b'], h['y0'], h['y1'], h['deep']
        A, B, C, E = h.get('inner', (a, b, c, e))
        for q in (((a, c, 0), (A, C, -d), (A, E, -d), (a, e, 0)), ((B, C, -d), (b, c, 0), (b, e, 0), (B, E, -d)),
                  ((a, e, 0), (A, E, -d), (B, E, -d), (b, e, 0)), ((A, C, -d), (a, c, 0), (b, c, 0), (B, C, -d))):
            # Reveals look into the opening, so they run the other way round.
            face.quad(mesh, q, BASALT, evidence)
        if not h.get('open'):
            face.quad(mesh, ((a, c, -d), (b, c, -d), (b, e, -d), (a, e, -d)), TRIM if h['door'] and h['a'] == GATE[0] else DARK, evidence)
        if h['frame']:
            wide = min(.24, (b - a) * .3)
            face.box(mesh, a - wide, b + wide, e, e + .34, 0, .035, TRIM, evidence)
            for s, t in ((a - wide, a), (b, b + wide)):
                face.box(mesh, s, t, c, e, 0, .035, TRIM, evidence)


EAST = Face((0, 0, 0), (1, 0, 0), (0, 0, 1))
SOUTH_SIDE = Face((-HALF, 0, 0), (0, 0, -1), (-1, 0, 0))        # u is -z
NORTH_SIDE = Face((HALF, 0, 0), (0, 0, -1), (1, 0, 0))
WEST_SIDE = Face((0, 0, WEST), (1, 0, 0), (0, 0, -1))


def outer_walls(mesh):
    slit = lambda u, y=2.35: opening(u, .20, y, y + .45)
    # East wall. Behind the tower and the chapel it is not seen from outside.
    upper = [opening(-20.60, .46, 4.87, 5.62), opening(-19.08, .44, 4.87, 5.62)]
    wall(mesh, EAST, -HALF + TOWER, CHAPEL[0], level, UPPER_TOP, BASALT, EAST_SOUTH, upper + [slit(-22.4, 3.0), slit(-17.5, 2.9)], THICK, ROOF)
    wall(mesh, EAST, CHAPEL[0], UPPER_X[1], CHAPEL_CORNICE, UPPER_TOP, BASALT, 0, (), THICK, ROOF)
    wall(mesh, EAST, UPPER_X[1], CHAPEL_ROOT[1], CHAPEL_CORNICE, WALL_TOP, BASALT, 0, (), THICK, ROOF)
    gate = dict(opening((GATE[0] + GATE[1]) / 2, GATE[1] - GATE[0], .10, GATE[2], True, .30))
    wall(mesh, EAST, CHAPEL_ROOT[1], HALF, level, WALL_TOP, BASALT, EAST_NORTH, [opening(12.65, .26, .62, .92), gate], THICK, ROOF)
    EAST.box(mesh, (GATE[0] + GATE[1]) / 2 - .02, (GATE[0] + GATE[1]) / 2 + .02, .15, GATE[2] - .05, -.31, -.28, DARK, MEASURED)
    south = [dict(slit(u), plan=True) for u in (5.8, 9.8, 13.7, 18.3, 22.2, 26.8, 30.9)]
    wall(mesh, SOUTH_SIDE, TOWER, -WEST, .85, WALL_TOP, BASALT, SOUTH, south, THICK, ROOF)
    sides = [slit(HALF - (p - 33) * .04039) for p in (200, 313, 415, 528, 645, 692, 787, 842, 935, 980)]
    wall(mesh, WEST_SIDE, -HALF, BLOCK_X[0], .5, WALL_TOP, BASALT, 3.0, [h for h in sides if h['b'] < BLOCK_X[0]], THICK, ROOF)
    wall(mesh, WEST_SIDE, *BLOCK_X, .5, BLOCK_TOP, BASALT, 6.0, [h for h in sides if BLOCK_X[0] < h['a'] and h['b'] < BLOCK_X[1]])
    wall(mesh, WEST_SIDE, BLOCK_X[1], HALF, .3, WALL_TOP, BASALT, 3.0, [h for h in sides if BLOCK_X[1] < h['a']], THICK, ROOF)
    wall(mesh, NORTH_SIDE, 0, -WEST, -.18, WALL_TOP, BASALT, NORTH, (), THICK, ROOF)


def cross(mesh, face, u, y, size, d, evidence):
    face.box(mesh, u - .018, u + .018, y - size, y + size * .8, d, d + .012, DARK, evidence)
    face.box(mesh, u - size * .62, u + size * .62, y + size * .12, y + size * .12 + .036, d, d + .012, DARK, evidence)


# Strokes of the letters in the Greek inscriptions, on a square of 1 x 1.
GLYPHS = {'Α': ((0, 0, .5, 1), (.5, 1, 1, 0), (.2, .38, .8, .38)), 'Β': ((0, 0, 0, 1), (0, 1, .8, .78), (.8, .78, 0, .55), (0, .55, .9, .25), (.9, .25, 0, 0)),
          'Γ': ((0, 0, 0, 1), (0, 1, .8, 1)), 'Δ': ((0, 0, .5, 1), (.5, 1, 1, 0), (1, 0, 0, 0)), 'Ε': ((0, 0, 0, 1), (0, 1, .8, 1), (0, .5, .7, .5), (0, 0, .8, 0)),
          'Η': ((0, 0, 0, 1), (.8, 0, .8, 1), (0, .5, .8, .5)), 'Θ': ((.1, .1, .1, .9), (.1, .9, .8, .9), (.8, .9, .8, .1), (.8, .1, .1, .1), (.1, .5, .8, .5)),
          'Ι': ((.4, 0, .4, 1),), 'Κ': ((0, 0, 0, 1), (0, .45, .8, 1), (.2, .55, .8, 0)), 'Λ': ((0, 0, .5, 1), (.5, 1, 1, 0)),
          'Μ': ((0, 0, .1, 1), (.1, 1, .5, .3), (.5, .3, .9, 1), (.9, 1, 1, 0)), 'Ν': ((0, 0, 0, 1), (0, 1, .85, 0), (.85, 0, .85, 1)),
          'Ξ': ((0, 1, .8, 1), (.8, 1, .1, .55), (.1, .55, .8, .4), (.8, .4, 0, 0)), 'Ο': ((.1, .2, .1, .8), (.1, .8, .7, .8), (.7, .8, .7, .2), (.7, .2, .1, .2)),
          'Π': ((0, 0, 0, 1), (.8, 0, .8, 1), (0, 1, .8, 1)), 'Ρ': ((0, 0, 0, 1), (0, 1, .75, .8), (.75, .8, 0, .5)), 'Ϲ': ((0, 0, 0, 1), (0, 1, .7, 1), (0, 0, .7, 0)),
          'Τ': ((.4, 0, .4, 1), (0, 1, .8, 1)), 'Υ': ((.4, 0, .4, .5), (.4, .5, 0, 1), (.4, .5, .8, 1)), 'Ȣ': ((.1, 0, .8, 0), (.8, 0, .1, 1), (.8, 1, .1, 0)),
          'Φ': ((.4, 0, .4, 1), (.05, .3, .05, .7), (.05, .7, .8, .7), (.8, .7, .8, .3), (.8, .3, .05, .3)), 'Χ': ((0, 0, .85, 1), (0, 1, .85, 0)),
          'ω': ((0, 1, 0, .1), (0, .1, .45, 0), (.45, 0, .45, .8), (.45, 0, .95, .1), (.95, .1, .95, 1)), 's': ((.6, 1, 0, .6), (0, .6, .6, .4), (.6, .4, 0, 0)),
          '+': ((.4, -.15, .4, 1.15), (-.05, .5, .9, .5))}
NAMES = (('ΓΑΒ', 'ΡΙΗΛ'), ('ΡΑΦ', 'ΑΗΛ'), ('ΜΙΧ', 'ΑΗΛ'), ('ΟΥΡ', 'ΙΗΛ'))     # Gabriel east, Raphael south, Michael west, Uriel north


def letters(mesh, face, text, u0, u1, y, height, d, evidence, stroke=.016):
    """A line of cut letters between u0 and u1, read from the reader's left; y: foot of the letters."""
    way = -1 if face.flip else 1                                 # on some sides of the tower u runs to the reader's left
    left, step = u1 if face.flip else u0, (u1 - u0) / len(text)
    for i, letter in enumerate(text):
        for x0, y0, x1, y1 in GLYPHS[letter]:
            p, q = (np.array([(i + .12 + .72 * x) * step, y + t * height]) for x, t in ((x0, y0), (x1, y1)))
            run = (q - p) / np.linalg.norm(q - p) * stroke / 2
            side = np.array([-run[1], run[0]])
            corners = [(left + way * a, b, d) for a, b in (p - run - side, q + run - side, q + run + side, p - run + side)]
            face.quad(mesh, corners if way > 0 else corners[::-1], LETTER, evidence)


def inscriptions(mesh):
    """Lines that Littmann copied (Greek and Latin Inscriptions, 1913, nos. 249-253). The two on the east side can still be read from the ground."""
    c = -HALF
    north, west = Face((c + TOWER, 0, 0), (0, 0, -1), (1, 0, 0)), Face((0, 0, -TOWER), (1, 0, 0), (0, 0, -1))
    letters(mesh, EAST, 'ΚΕΟΘϹΔΙΚΑϹΕΤȢϹΑΔΙΚȢΝΤΑϹΗΜΑϹsΠΟΛΕΜΕϹΟΝΑΥΤȢϹΤΗϹΗΔΝΜ', c + .08, c + TOWER - .05, 7.90, .125, .006, MEASURED, .012)
    letters(mesh, EAST, 'ΤȢΤω+ΝΙΚΑsΒΟΗΘΙ', c + .10, c + 1.75, 6.80, .12, .006, MEASURED)
    letters(mesh, SOUTH_SIDE, '+', .08, .24, 6.80, .12, .006, MEASURED)
    letters(mesh, SOUTH_SIDE, 'ΔΞϹΟΘϹΑΒΡΜsΙϹΚsΙΑΚΟΒ', TOWER - 1.75, TOWER - .10, 6.80, .12, .006, INFERRED)
    letters(mesh, north, 'ΕΥΧΗΝȢΜΕΡΙΑΝȢsΙωΑΝΝȢΕΚΓΑϹΤΡΟϹΜΗΤΡΟϹΘϹΗΜωϹΥϹΙΜΕΝΚΑΤΑΛΙΠΗϹ+', .08, TOWER - .05, 7.90, .125, .006, INFERRED, .012)
    letters(mesh, west, 'ΕΜΜΑ+ΝȢΗΛ', c + TOWER - 1.40, c + TOWER - .10, 6.80, .13, .006, INFERRED)


def corner_tower(mesh, lod):
    """Six storeys, the best preserved part of the building."""
    x0, x1, c = -HALF, -HALF + TOWER, -HALF + TOWER / 2
    faces = ((EAST, x0, c, 0), (SOUTH_SIDE, 0, TOWER / 2, .4), (Face((0, 0, -TOWER), (1, 0, 0), (0, 0, -1)), x0, c, 0),
             (Face((x1, 0, 0), (0, 0, -1), (1, 0, 0)), 0, TOWER / 2, .4))
    for k, (face, u0, m, up) in enumerate(faces):
        outside = k < 2
        low = .85 if outside else ROOF
        holes = [opening(m, .50, 11.78 + up, 12.95 + up), opening(m, .33, 9.58, 9.92)]
        if outside:
            holes.append(opening(m - .1, .16, 2.98, 3.25))
        wall(mesh, face, u0, u0 + TOWER, low, LEDGE[0], BASALT, 20, [h for h in holes if h['y1'] < LEDGE[0]]) if outside else None
        for a, b in ((LEDGE[1] if outside else ROOF, 7.52), (7.82, 10.82), (11.17, TOWER_STANDS)):
            wall(mesh, face, u0, u0 + TOWER, a, b, SMOOTH, 20, [h for h in holes if a < h['y0'] and h['y1'] < b])
        for a, b in zip(steps := np.linspace(u0, u0 + TOWER, 5), steps[1:]):          # its top is a closed ring of stone, not a thin edge
            face.quad(mesh, ((a, TOWER_STANDS, 0), (b, TOWER_STANDS, 0), (b, TOWER_STANDS, -.6), (a, TOWER_STANDS, -.6)), SMOOTH, MEASURED)
            face.quad(mesh, ((b, LEDGE[1], -.6), (a, LEDGE[1], -.6), (a, TOWER_STANDS, -.6), (b, TOWER_STANDS, -.6)), SMOOTH, MEASURED)
        wall(mesh, face, u0, u0 + TOWER, TOWER_STANDS, TOWER_TOP, SMOOTH, None, (), .5, TOWER_CORNICE, rest=HYPOTHETICAL)
        # Two bands of the durable stucco still show their colour on the outside.
        for a, b in ((7.52, 7.82), (10.82, 11.17)):
            face.box(mesh, u0 - .015, u0 + TOWER + .015, a, b, -.3, .015, BAND, MEASURED)
        if outside:
            face.box(mesh, u0 - .07, u0 + TOWER + .07 * (k == 1), *LEDGE, -.3, .07, TRIM, MEASURED)
        face.box(mesh, u0 - .08, u0 + TOWER + .08, TOWER_CORNICE, TOWER_CORNICE + .16, -.3, .08, TRIM, MEASURED)
        # Pair of lozenge holes with a cross between them.
        for s in (-1, 1):
            at = lambda a, b: (m + s * .31 + a, 7.13 + b, .012)
            face.quad(mesh, (at(0, -.12), at(.11, 0), at(0, .12), at(-.11, 0)), DARK, MEASURED if k == 0 else INFERRED)
        cross(mesh, face, m, 7.13, .13, 0, MEASURED if k == 0 else INFERRED)
        # Box on two corbels in front of the top opening. Only the corbels and some slabs are left.
        y, w, reach = 11.72 + up, .46, .62
        for s in (-1, 1):
            a, b = sorted((m + s * w, m + s * (w - .20)))
            face.box(mesh, a, b, y, y + .34, 0, reach, TRIM, MEASURED)
            a, b = sorted((m + s * w, m + s * (w - .13)))
            face.box(mesh, a, b, y + .34, y + 1.36, 0, reach, TRIM, INFERRED, True)
        face.box(mesh, m - w, m + w, y + .34, y + 1.36, reach - .13, reach, TRIM, INFERRED, True)
        cross(mesh, face, m, y + .84, .24, reach, INFERRED)
        if not lod:                                              # an archangel's name, half on each side of the cross
            first, last = NAMES[k][::-1] if face.flip else NAMES[k]
            letters(mesh, face, first, m - w + .02, m - .16, y + .83, .12, reach + .006, INFERRED)
            letters(mesh, face, last, m + .16, m + w - .02, y + .83, .12, reach + .006, INFERRED)
    for u in (c - 1.02, c + 1.02):                               # two narrow slots under the upper band
        EAST.quad(mesh, ((u - .035, 10.40, .006), (u + .035, 10.40, .006), (u + .035, 10.70, .006), (u - .035, 10.70, .006)), DARK, MEASURED)
    if not lod:
        inscriptions(mesh)
    mesh.box((x0 + .4, TOWER_CORNICE - .1, -TOWER + .4), (x1 - .4, TOWER_CORNICE + .02, -.4), ROOFING, INFERRED)


def flat_roof(mesh, x0, x1, z0, z1, y, color=ROOFING):
    mesh.box((x0, y - .28, z0), (x1, y, z1), color, INFERRED)


def yard_front(mesh, face, u0, u1, holes, top=PARAPET, stands=None, color=BASALT):
    """Front of a row of rooms: wall, the ends of the roof slabs as a thin cornice, low parapet."""
    wall(mesh, face, u0, u1, 0, top - .8, color, stands, holes, core=INNER)
    wall(mesh, face, u0, u1, top - .8, top, color, None, (), .45, top - .8, rest=HYPOTHETICAL)
    face.box(mesh, u0, u1, top - .98, top - .80, 0, .13, TRIM, INFERRED)


def rooms(mesh):
    """Rooms round the yard with their doors and windows, after the plan and the two sections."""
    door = lambda u: opening(u, .85, 0, 1.65, True)
    pane = lambda u, y=2.0: opening(u, .42, y, y + .42)
    end = PARAPET - .8
    north = Face((NORTH_X, 0, 0), (0, 0, -1), (-1, 0, 0))
    yard_front(mesh, north, -EAST_Z, -WEST_Z, [door(7.3), door(12.4), door(21.3), pane(10.4), pane(14.3), pane(18.7)])
    flat_roof(mesh, NORTH_X + .1, HALF - THICK, WEST + THICK, -THICK, end)
    # East side: single rooms beside the gate passage, then two storeys of double rooms.
    east = Face((0, 0, EAST_Z), (1, 0, 0), (0, 0, -1))
    arch = (13.45, 15.95)
    yard_front(mesh, east, STEP_X, NORTH_X, [door(19.1), opening(sum(arch) / 2, 2.5, 0, 2.75, False, 4.2, True)])
    flat_roof(mesh, STEP_X, NORTH_X + .1, EAST_Z + .1, -THICK, end)
    deep = Face((0, 0, EAST_DEEP_Z), (1, 0, 0), (0, 0, -1))
    windows = [pane(u, 4.05) for u in (5.26, 2.67, -.81, -4.93, -7.48, -10.27)] + [pane(u) for u in (5.1, -1.1, -5.2, -10.7)]
    yard_front(mesh, deep, UPPER_X[1], STEP_X, [door(2.4), door(-3.1), door(-8.5)] + windows)
    flat_roof(mesh, UPPER_X[1], STEP_X, EAST_DEEP_Z + .1, -THICK, end)
    yard_front(mesh, Face((STEP_X, 0, 0), (0, 0, -1), (1, 0, 0)), -EAST_Z, -EAST_DEEP_Z, [])
    # Second storey beside the tower.
    above = [opening(-14.6, .85, ROOF + .05, ROOF + 1.70, True), opening(-19.9, .85, ROOF + .05, ROOF + 1.70, True)] + [pane(u, 6.35) for u in (-16.1, -18.8, -21.3)]
    wall(mesh, deep, SOUTH_X, UPPER_X[1], 0, UPPER_TOP, BASALT, None, [door(-13.3), door(-19.7), pane(-16.6), pane(-15.2, 4.05)] + above, .45, UPPER_TOP - .7)
    deep.box(mesh, SOUTH_X, UPPER_X[1], UPPER_TOP - .88, UPPER_TOP - .70, 0, .13, TRIM, INFERRED)
    wall(mesh, Face((UPPER_X[1], 0, 0), (0, 0, -1), (1, 0, 0)), THICK, -EAST_DEEP_Z, end, UPPER_TOP, BASALT, None, (), .45, UPPER_TOP - .7)
    wall(mesh, Face((SOUTH_X, 0, 0), (0, 0, -1), (-1, 0, 0)), TOWER, -EAST_DEEP_Z, end, UPPER_TOP, BASALT, None, (), .45, UPPER_TOP - .7)
    flat_roof(mesh, SOUTH_X, UPPER_X[1], EAST_DEEP_Z + .1, -THICK, UPPER_TOP - .7)
    # South side.
    south = Face((SOUTH_X, 0, 0), (0, 0, -1), (1, 0, 0))
    yard_front(mesh, south, -EAST_DEEP_Z, -WEST_DEEP_Z, [door(u) for u in (10.4, 13.8, 18.9, 22.8)])
    flat_roof(mesh, -HALF + THICK, SOUTH_X - .1, WEST + THICK, -TOWER, end)
    # West side.
    west = Face((0, 0, WEST_DEEP_Z), (1, 0, 0), (0, 0, 1))
    yard_front(mesh, west, SOUTH_X, BLOCK_X[0], [door(u) for u in (-6.1, -9.9, -19.0, -21.9)] + [pane(-4.1, 2.3), pane(-13.0, 2.3)], stands=1.6)
    flat_roof(mesh, SOUTH_X, BLOCK_X[0], WEST + THICK, WEST_DEEP_Z - .1, end)
    near = Face((0, 0, WEST_Z), (1, 0, 0), (0, 0, 1))
    yard_front(mesh, near, BLOCK_X[1], NORTH_X, [door(u) for u in (6.6, 10.6, 14.9, 19.1)] + [pane(u) for u in (8.4, 12.7, 17.0)], stands=1.6)
    flat_roof(mesh, BLOCK_X[1], NORTH_X + .1, WEST + THICK, WEST_Z - .1, end)


def west_block(mesh):
    """Two high rooms, one above the other, with a balcony and a stair."""
    (x0, x1), front = BLOCK_X, Face((0, 0, WEST_Z), (1, 0, 0), (0, 0, 1))
    holes = [opening(1.10, .88, 0, 1.67, True), opening(3.15, .62, 1.75, 2.75), opening(1.35, .90, BALCONY + .35, 6.32, True),
             opening(3.42, .58, 6.67, 7.32), opening(1.32, .24, 7.80, 8.08)]
    wall(mesh, front, x0, x1, 0, BLOCK_TOP, SMOOTH, BLOCK_FRONT, holes, .6, BLOCK_CORNICE)
    depth = WEST_Z - WEST
    for x, out in ((x1, 1), (x0, -1)):
        side = Face((x, 0, WEST_Z), (0, 0, -1), (out, 0, 0))
        stands = ((0, 11.3), (depth, 9.2)) if out > 0 else ((0, 11.0), (1.5, 7.0), (4, 5.4), (depth, 5.4))
        wall(mesh, side, 0, depth, 0, BLOCK_TOP, SMOOTH, stands, (), .6, BLOCK_CORNICE)
        side.box(mesh, -.10, depth, BLOCK_CORNICE, BLOCK_CORNICE + .20, 0, .10, TRIM, MEASURED if out > 0 else INFERRED)
    Face((x1, 0, WEST_Z), (0, 0, -1), (1, 0, 0)).box(mesh, 0, depth, 5.72, 5.90, 0, .45, TRIM, MEASURED)      # ledge above the roofs
    left, right = .64, 4.54                            # where BLOCK_FRONT passes the ledge: between the two corners it has fallen with the wall
    for a, b, sure in ((x0 - .10, left, MEASURED), (left, right, INFERRED), (right, x1 + .10, MEASURED)):
        front.box(mesh, a, b, BLOCK_CORNICE, BLOCK_CORNICE + .20, 0, .10, TRIM, sure)
    wall(mesh, Face((0, 0, WEST + .6), (1, 0, 0), (0, 0, 1)), x0 + .6, x1 - .6, BLOCK_CORNICE, BLOCK_TOP, SMOOTH)
    wall(mesh, WEST_SIDE, x0, x1, BLOCK_TOP - .02, BLOCK_TOP, SMOOTH, None, (), .6)
    flat_roof(mesh, x0 + .1, x1 - .1, WEST + .1, WEST_Z - .1, BLOCK_CORNICE + .1)
    # Balcony of long slabs on corbels; parts of it are still in place.
    front.box(mesh, x0 - .1, x1 + .15, BALCONY, BALCONY + .15, 0, 1.05, TRIM, MEASURED)
    for i in range(9):
        u = x0 + .1 + (x1 - x0 - .2) * i / 8
        front.box(mesh, u - .13, u + .13, BALCONY - .24, BALCONY, 0, .55, TRIM, MEASURED)
    front.box(mesh, x0 - 2.5, x0 - .1, BALCONY, BALCONY + .15, WEST_DEEP_Z - WEST_Z, .30, TRIM, MEASURED)       # it went on round the corner, over the stair
    # Steps let into the wall south of the block, up to the roofs.
    side = Face((0, 0, WEST_DEEP_Z), (1, 0, 0), (0, 0, 1))
    count = 20
    for i in range(count):
        u, y = x0 - .05 - .27 * i, (PARAPET - .8) * (i + 1) / count
        side.box(mesh, u - .30, u, y - .14, y, 0, .80, TRIM, INFERRED)


def gate_box(mesh):
    """Box on corbels high above the gate. It still hangs there."""
    a, b, y0, y1 = GATE_BOX
    for s, t in ((a, a + .17), (b - .17, b)):
        EAST.box(mesh, s, t, y0 - .22, y0 + .12, 0, .75, TRIM, MEASURED)
        EAST.box(mesh, s, t - .02 if s == a else t, y0 + .12, y1, 0, .75, TRIM, MEASURED, True)
    EAST.box(mesh, a, b, y0 + .12, y1, .60, .76, TRIM, MEASURED, True)


def chapel(mesh, lod):
    """A small church of three bays against the outer wall. Butler (pp. 170-171, 190-191, ill. 144 and 170) saw its walls nearly whole, the piers
    of the nave and three arches at the altar end standing. Places: his plan, fitted to the outside as measured. Heights: his section, times .79,
    because everything he drew here is too tall by about that much."""
    from build_mafraq_umm_al_jimal_west_church import hole, solid
    x0, x1, z1 = CHAPEL
    r0, r1 = CHAPEL_ROOT
    thick, sill, end = .82, .50, CHAPEL_CORNICE - .22             # floor inside; underside of the roof slabs
    at = lambda k, z: CHAPEL_ROOT[k] + (CHAPEL[k] - CHAPEL_ROOT[k]) * z / z1

    def splayed(a, b, y0, y1, **more):
        """Small outside, wide inside, as on Butler's plan; a, b, y0, y1: inside."""
        return dict(opening((a + b) / 2, .38, max(y0, y1 - .45), y1 - .02, deep=thick), open=True, inner=(a, b, y0, y1), **more)

    def through(u, width, y0, y1, **more):
        return dict(opening(u, width, y0, y1, deep=thick, **more), open=True, inner=(u - width / 2, u + width / 2, y0, y1))

    # South wall: three windows and the top of the door are seen from inside. North wall: an opening over the door; no window up to the height that stands.
    south = [splayed(2.5, 3.1, 3.62, 4.12), splayed(7.95, 8.6, 3.43, 4.20), splayed(11.95, 12.6, 3.30, 4.08), splayed(16.05, 16.7, 3.40, 4.10, plan=True), through(5.6, .98, .55, 2.55, door=True)]
    north = [splayed(u - .32, u + .32, 4.20, 4.66, plan=True) for u in (2.7, 8.1, 11.9)] + [through(5.55, .92, .55, 2.10, door=True), through(5.55, .90, 2.45, 3.0)]
    face = Face((0, 0, z1), (1, 0, 0), (0, 0, 1))
    ends = [splayed(u - .32, u + .32, 3.45, 4.10, plan=True) for u in (-6.4, -10.3)]          # the third, near the north corner, is closed today: solid wall up to 4.6 m
    bare = lambda holes: [dict(a=h['inner'][0], b=h['inner'][1], y0=h['inner'][2], y1=h['inner'][3], door=False, deep=0, frame=False, bare=True) for h in holes]
    wall(mesh, face, x0, x1, front, CHAPEL_TOP, LATER, CHAPEL_EAST, ends, .5, CHAPEL_CORNICE, core=thick)
    for k, out, stands, high in ((0, -1, CHAPEL_SOUTH, south), (1, 1, CHAPEL_NORTH, north)):
        run = np.array([CHAPEL[k] - CHAPEL_ROOT[k], 0, z1])
        long = float(np.linalg.norm(run))
        run /= long
        normal = np.array([run[2], 0, -run[0]]) * out
        side = Face((CHAPEL_ROOT[k], 0, 0), run, normal)
        wall(mesh, side, 0, long, (lambda z, x=CHAPEL[k]: level(x) + (front(x) - level(x)) * z / z1), CHAPEL_TOP, LATER, stands, high, .5, CHAPEL_CORNICE, core=thick)
        side.box(mesh, 0, long + .10, CHAPEL_CORNICE - .05, CHAPEL_CORNICE + .12, 0, .10, TRIM, INFERRED)
        back = Face(side.o - normal * (thick + .015), run, -normal)
        wall(mesh, back, 0, z1 - thick, sill, end, PLASTER, None, bare(high))
        back.box(mesh, 0, z1 - thick, end - .22, end, 0, .28, TRIM, INFERRED)
    face.box(mesh, x0 - .10, x1 + .10, CHAPEL_CORNICE - .05, CHAPEL_CORNICE + .12, 0, .10, TRIM, INFERRED)
    wall(mesh, Face((0, 0, z1 - thick - .015), (1, 0, 0), (0, 0, -1)), x0 + thick, x1 - thick, sill, end, PLASTER, None, bare(ends))
    wall(mesh, Face((0, 0, .01), (1, 0, 0), (0, 0, 1)), r0 + thick, r1 - thick, sill, end, PLASTER)
    y = CHAPEL_CORNICE + .06
    a, b, c, d = (at(0, z1) + .1, z1 - .1), (at(1, z1) - .1, z1 - .1), (r1 - .1, .02), (r0 + .1, .02)
    mesh.quad(*((x, y, z) for x, z in (a, b, c, d)), ROOFING, INFERRED)
    mesh.quad(*((x, y - .28, z) for x, z in (d, c, b, a)), ROOFING, INFERRED)
    # Two rows of piers (south and north edge of each), then west and east end of each pier.
    rows = ((-9.15, -8.36), (-4.54, -3.76))
    piers, altar, east_pier, inner = ((0, .82), (4.26, 5.09), (8.79, 9.62), (13.42, 14.60)), (13.82, 14.60), 17.91, z1 - thick
    cap, more = 2.05, dict(lod=lod, cap=False)
    nave = [hole(a[1], b[0], sill, cap + (b[0] - a[1]) / 2, rise=(b[0] - a[1]) / 2) for a, b in zip(piers, piers[1:])]
    for k, (s, n) in enumerate(rows):
        arches = nave + [hole(piers[-1][1], east_pier, sill, 3.70, rise=1.65) if k == 0 else hole(16.05, 16.35, 2.0, 2.4)]
        solid(mesh, Face((n, 0, 0), (0, 0, 1), (1, 0, 0)), 0, inner, sill, end, n - s, PLASTER, arches, None, INFERRED, **more)
        for x, out in ((n, 1), (s, -1)):
            Face((x, 0, 0), (0, 0, 1), (out, 0, 0)).box(mesh, 0, inner, end - .22, end, 0, .28, TRIM, INFERRED)
        for a, b in (*piers, *(((east_pier, inner),) if k == 0 else ())):
            for y0, y1, wide in ((sill, sill + .26, .06), (cap - .20, cap, .09)):
                mesh.box((s - wide, y0, max(a - wide, .02)), (n + wide, y1, min(b + wide, inner - .01)), TRIM, INFERRED)
    # Across: the great arch before the altar, a lower one at the end of the south aisle, the wall and door of the small north room.
    (s0, s1), (n0, n1), (a, b) = *rows, altar
    across = Face((0, 0, a), (1, 0, 0), (0, 0, -1))
    solid(mesh, across, s1, n0, sill, end, b - a, PLASTER, [hole(s1 + .001, n0 - .001, sill, 4.40, rise=(n0 - s1) / 2)], None, INFERRED, **more)
    solid(mesh, across, at(0, b) + thick - .1, s0, sill, end, b - a, PLASTER, [hole(x0 + thick + .18, s0 - .001, sill, 3.26, rise=1.21)], None, INFERRED, **more)
    solid(mesh, across, n1, at(1, b) - thick + .1, sill, end, b - a, PLASTER, [hole(-2.75, -1.85, sill, 2.35)], None, INFERRED, **more)
    mesh.quad((x0 + thick, sill, inner), (x1 - thick, sill, inner), (r1 - thick, sill, 0), (r0 + thick, sill, 0), ROOFING, INFERRED)
    mesh.box((s1, sill, a), (n0, sill + .14, inner), TRIM, INFERRED)                 # the altar place lies one step higher


def footing(mesh):
    """The walls go on below today's ground. Without this the rooms behind would show under their edge."""
    x0, x1, z1 = CHAPEL
    side = lambda x: lambda z: level(x) + (front(x) - level(x)) * z / z1
    faces = [(EAST, -HALF, x0, level), (EAST, CHAPEL_ROOT[1], HALF, level), (SOUTH_SIDE, 0, -WEST, lambda u: .85), (NORTH_SIDE, 0, -WEST, lambda u: -.18),
             (WEST_SIDE, -HALF, HALF, lambda u: .5), (Face((0, 0, z1), (1, 0, 0), (0, 0, 1)), x0, x1, front),
             *((Face((r, 0, 0), ((x - r) / z1, 0, 1), (out, 0, -out * (x - r) / z1)), 0, z1, side(x)) for r, x, out in zip(CHAPEL_ROOT, (x0, x1), (-1, 1)))]
    for face, u0, u1, top in faces:
        cuts = np.linspace(u0, u1, 25)
        for a, b in zip(cuts, cuts[1:]):
            face.quad(mesh, ((a, -1.6, -.02), (b, -1.6, -.02), (b, top(b) + .03, -.02), (a, top(a) + .03, -.02)), BASALT, PLATFORM)


def ground(mesh):
    """Shown only in the 3D viewer: at the site the real ground is there."""
    xs = [-42, -28, -13, 0, 14, 28, 42]
    for a, b in zip(xs, xs[1:]):
        for (z, near), (far, back) in (((36, front), (19, front)), ((19, front), (0, level))):
            mesh.quad((a, near(a) - .01, z), (b, near(b) - .01, z), (b, back(b) - .01, far), (a, back(a) - .01, far), PAVING, CONTEXT)
    for x0, x1, z0, z1 in ((-42, -HALF, -46, 0), (HALF, 42, -46, 0), (-HALF, HALF, -46, WEST)):
        y = .84 if x1 <= -HALF else -.19 if x0 >= HALF else .3
        mesh.quad((x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0), PAVING, CONTEXT)
    mesh.quad((SOUTH_X, -.01, -4), (NORTH_X, -.01, -4), (NORTH_X, -.01, -26), (SOUTH_X, -.01, -26), PAVING, INFERRED)


def build(lod):
    mesh = Mesh()
    outer_walls(mesh)
    corner_tower(mesh, lod)
    rooms(mesh)
    west_block(mesh)
    gate_box(mesh)
    chapel(mesh, lod)
    footing(mesh)
    ground(mesh)
    return shade(mesh, (1.5, 4.0)[lod], ROUGHNESS)


def check(v, n, c, f):
    assert np.isfinite(v).all() and f.max() < len(v)
    tri = v[f]
    face = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    flipped = (np.einsum('ij,ij->i', face, n[f].mean(1)) < 0) & (np.linalg.norm(face, axis=1) > 1e-7)
    assert flipped.mean() < .002, f'{flipped.sum()} triangles face the wrong way'
    # What stands today must stay where it was measured.
    solid = v[c[:, 3] == MEASURED]
    tower = solid[(solid[:, 0] < -23.2) & (solid[:, 2] > -4.6) & (solid[:, 1] > 5.2) & (solid[:, 1] < 11)]
    assert abs(tower[:, 0].min() + HALF) < .05 and abs(tower[:, 2].max()) < .05
    assert abs(v[c[:, 3] >= HYPOTHETICAL][:, 1].max() - TOWER_TOP) < .01


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(2) as pool:
        lods = list(pool.map(build, (0, 1)))
    for item in lods:
        check(*item[:4])
    write_glb(OUT / 'model.glb', lods, {
        'license': 'Original geometry for TouRathi, from published measurements and openly licensed photographs',
        'evidence': 'COLOR_0 alpha: 255 measured, 170 inferred, 85 hypothetical, 40 surviving platform, 0 viewer-only ground',
        'detail': 'TEXCOORD_0: x ambient occlusion, y roughness'}, 'The Barracks, Umm al-Jimal', 'build_mafraq_umm_al_jimal_barracks.py')
    print('model.glb', (OUT / 'model.glb').stat().st_size, 'bytes; triangles', [len(x[3]) for x in lods], 'vertices', [len(x[0]) for x in lods])
