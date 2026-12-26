"""Build assets/ar/aqaba-wadi-ramm-temple-of-allat/model.glb: the first, open form of the temple at Wadi Rum, about 2000 years ago.

Plan: drawings after Kirkbride and after Horsfield and Savignac, measured from their scale bars. The full height of the
columns, their tops and the beam are not known: they are a proposal and are marked so.
Numbers and sources: docs/ar/research/aqaba-wadi-ramm-temple-of-allat.md
Usage: python tools/ar/build_aqaba_wadi_ramm_temple_of_allat.py
"""
from pathlib import Path
import math

import numpy as np

from church import HYPOTHETICAL, INFERRED, JOINTS, MEASURED, Face, Mesh, box, east, finish, floor, ground, hole, north, save, skirt, solid, south, west
from solids import slab

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'aqaba-wadi-ramm-temple-of-allat'

# Frame: middle of the back row of columns, on the temple floor. +X visitor's right (north-north-east), +Z towards the visitor (114 degrees).
ROWS, SIDES, FRONT = 5.0, (2.95, 5.9, 8.9), 11.9
MIDDLE = 1.70
RADIUS = .32
PLATFORM_X, PLATFORM_Z = 5.45, (-.5, 12.4)
# The size of the room is from the plan; its place was moved .30 m back after three features in the solved photograph (right side, door sill, left front stone).
SHRINE_X, SHRINE_Z, ROOM_X, ROOM_Z, DOOR = 2.28, (2.3, 7.05), 1.70, (3.0, 5.6), .875
# The stones of the right wall lie .15 m further in than the line read off the small plan. They are shown where the photograph has them;
# the rebuilt wall keeps the size of the plan. From, to, height; nothing is seen of the last 1.7 m.
RIGHT_WALL, RIGHT_X = ((2.3, 4.25, .88), (4.25, 5.35, .55)), 2.13
# Left wall: low stones on its line as far as z = 4.85, then sand, then one stone of the front wing. The loose block that lies askew in front of
# the right wing (x 1.0 to 1.8, z 6.2 to 6.95) is not part of a wall and is left out.
LEFT_WALL, WING = (2.3, 4.85, .25), (-1.98, -1.66, 6.35, 6.97, .17)
SILL = ((-1.72, -.92), (-.90, -.24), (-.22, .33), (.35, .79))       # row of white stones under the door, front at z = 6.28, .17 m high; their depth is not seen
STAIR = (12.4, 16.4, .80, .90, 7)
# Height that is still there, read from one visitor's photograph whose place was worked out from seven stumps; good to about 0.15 m.
# The front row was only partly found and is not in the picture: nothing of it is called measured.
STANDS = {(-MIDDLE, 0): 2.2, (MIDDLE, 0): 2.15, (-ROWS, 0): 2.45, (ROWS, 0): 2.15, (-ROWS, 2.95): 2.3, (-ROWS, 5.9): 2.0, (-ROWS, 8.9): 1.55,
          (ROWS, 2.95): 1.8, (ROWS, 5.9): 1.3, (ROWS, 8.9): .61}
CISTERN = (-3.75, -2.95, 4.6, 5.4, .5)          # x, x, z, z, depth: "small" and left of the room in the Florence text; size and exact place are a guess
# --- Proposal, from ordinary ancient proportions (8 to 10 times the thickness). ---
HEIGHT, CAPITAL, BEAM, STEP = 5.6, .55, .55, .15
SHRINE_TOP = 3.5

STONE, PLASTER, PALE, DRUM = (198, 146, 108), (230, 208, 176), (218, 178, 138), (196, 144, 104)
RED, BLUE, YELLOW = (172, 82, 62), (96, 124, 148), (212, 168, 92)
SLAB, GROUT, SAND, IDOL = (206, 180, 148), (170, 142, 112), (206, 158, 116), (200, 150, 112)
JOINTS[STONE] = (160, 112, 82)
ROUGHNESS = {STONE: .82, DRUM: .84, PLASTER: .6, PALE: .7, RED: .6, BLUE: .6, YELLOW: .6, SLAB: .7, GROUT: .9, SAND: .97, IDOL: .7, JOINTS[STONE]: .92}


def pillar(mesh, x, z, lod):
    """Round sandstone column with a plain horned capital. The plaster and its paint are a thin skin of their own,
    because plaster and three colours were found but not where on the column they belong."""
    stands = STANDS.get((x, z), 0)
    known, sides, r, h = MEASURED if stands else INFERRED, (32, 14)[lod], RADIUS, HYPOTHETICAL
    top = HEIGHT - CAPITAL
    slab(mesh, (x, z), r * 1.38, r * 1.38, -.10, .012, 0, DRUM, INFERRED)     # square foot: under sand today, drawn level with the paving
    mesh.lathe(x, z, [(0, r * 1.34), (.07, r * 1.38), (.13, r * 1.3), (.16, r * 1.14), (.22, r * 1.12), (.25, r * 1.2), (.31, r * 1.17), (.34, r)], DRUM, known, sides)
    size = lambda y: r * (1 - .09 * (y / HEIGHT) ** 1.6)
    if stands:
        shaft = [(.34, size(.34))]
        if not lod:                                 # joints between the drums; about .45 m high in the photograph, not measured one by one
            for k in range(1, 6):
                y = .43 + .45 * k + .05 * math.sin(x * 3 + z * 5 + k * 2)
                if y < stands - .12:
                    shaft += [(y - .012, size(y)), (y - .003, size(y) - .012), (y + .003, size(y) - .012), (y + .012, size(y))]
        mesh.lathe(x, z, [*shaft, (stands - .012, size(stands)), (stands, size(stands) - .015), (stands + .002, .01)], DRUM, MEASURED, sides)
    # Red, blue and yellow were found on the plaster; how they were arranged is not known.
    for a, b, color in ((.34, 1.75, RED), (1.75, 1.87, YELLOW), (1.87, 1.99, BLUE), (1.99, top, PLASTER)):
        mesh.lathe(x, z, [(y, size(y) + .006) for y in np.linspace(a, b, 2 if b - a < 1 else (5, 2)[lod])], color, h, sides)
    q = size(top)
    mesh.lathe(x, z, [(top, q), (top + .03, q * 1.12), (top + .08, q * 1.12), (top + .1, q * 1.02), (top + .24, q * 1.12), (top + .34, q * 1.32)], PLASTER, h, sides)
    for turn in (math.pi / 4, -math.pi / 4):        # the four horns
        slab(mesh, (x, z), q * 1.95, q * .34, top + .30, top + .43, turn, PLASTER, h)
    slab(mesh, (x, z), q * 1.28, q * 1.28, top + .26, top + .44, 0, PLASTER, h)
    slab(mesh, (x, z), q * 1.5, q * 1.5, top + .43, HEIGHT, 0, PALE, h)
    for a in range(4):                              # a round knob in the middle of each side
        t = a * math.pi / 2
        slab(mesh, (x + math.sin(t) * q * 1.3, z + math.cos(t) * q * 1.3), q * .16, q * .16, top + .27, top + .41, 0, PLASTER, h)


def colonnade(mesh, lod):
    spots = [(x, z) for z in (0, FRONT) for x in (-ROWS, -MIDDLE, MIDDLE, ROWS)] + [(s * ROWS, z) for s in (-1, 1) for z in SIDES]
    for x, z in spots:
        pillar(mesh, x, z, lod)
    a, b, w = HEIGHT, HEIGHT + BEAM, .27
    for z in (0, FRONT):
        box(mesh, -ROWS - w, ROWS + w, a, b, z - w, z + w, PALE, HYPOTHETICAL)
        box(mesh, -ROWS - w - .08, ROWS + w + .08, b, b + .14, z - w - .08, z + w + .08, PLASTER, HYPOTHETICAL)
    for x in (-ROWS, ROWS):
        box(mesh, x - w, x + w, a, b, w, FRONT - w, PALE, HYPOTHETICAL)
        box(mesh, x - w - .08, x + w + .08, b, b + .14, w + .08, FRONT - w - .08, PLASTER, HYPOTHETICAL)


def closed(mesh, face, u0, u1, top, thick, color, evidence):
    """The two narrow ends of a wall."""
    for u, side in ((u0, -1), (u1, 1)):
        Face(face.o + face.a * u, face.n, face.a * side).quad(mesh, ((-thick, 0, 0), (0, 0, 0), (0, top, 0), (-thick, top, 0)), color, evidence)


def plastered(mesh, face, u0, u1, top, thick, holes, stands, lod, ends=False):
    """Wall of the room: sandstone blocks as far as they stand, under a coat of plaster that nobody has reported."""
    marks = [u0, *(h[k] for h in holes for k in 'ab'), u1]
    for a, b, high in stands if isinstance(stands, list) else [(a, b, stands) for a, b in zip(marks[::2], marks[1::2])]:
        solid(mesh, face, a, b, 0, high, thick, STONE, (), high, HYPOTHETICAL, lod=lod)
        if ends or holes:
            closed(mesh, face, a, b, high, thick, STONE, MEASURED)
    holes = [{**h, 'a': h['a'] + .012, 'b': h['b'] - .012} for h in holes]
    out = Face(face.o + face.n * .012, face.a, face.n)
    solid(mesh, out, u0 - .012, u1 + .012, 0, top, thick + .024, PLASTER, holes, None, HYPOTHETICAL, lod=lod, cap=False)
    if ends:
        closed(mesh, out, u0 - .012, u1 + .012, top, thick + .024, PLASTER, HYPOTHETICAL)


def shrine(mesh, lod):
    """A small room in the middle; only its lower walls are there."""
    e, x, (z0, z1), r, (a, b) = HYPOTHETICAL, SHRINE_X, SHRINE_Z, ROOM_X, ROOM_Z
    door = hole(-DOOR, DOOR, 0, 2.45)
    plastered(mesh, north(z0), -x, x, SHRINE_TOP, a - z0, (), 1.2, lod)
    for s, face in ((1, east(x)), (-1, west(-x))):
        plastered(mesh, face, z0, z1, SHRINE_TOP, x - r, (), [] if s > 0 else [LEFT_WALL], lod, True)
    for p, q, high in RIGHT_WALL:
        solid(mesh, east(RIGHT_X), p, q, 0, high, RIGHT_X - r, STONE, (), high, HYPOTHETICAL, lod=lod)
        closed(mesh, east(RIGHT_X), p, q, high, RIGHT_X - r, STONE, MEASURED)
    plastered(mesh, south(b + .7), -r, r, SHRINE_TOP, .7, [door], [], lod)
    for p, q in SILL:
        box(mesh, p, q, 0, .17, b + .33, b + .68, STONE, MEASURED)
    p, q, near, far, high = WING
    box(mesh, p, q, 0, high, near, far, STONE, MEASURED)
    box(mesh, -x - .08, x + .08, SHRINE_TOP, SHRINE_TOP + .22, z0 - .08, z1 + .08, PALE, e)
    for u, v in ((-DOOR - .22, -DOOR), (DOOR, DOOR + .22)):
        south(b + .7).box(mesh, u, v, 0, 2.45, 0, .06, RED, e)
    south(b + .7).box(mesh, -DOOR - .3, DOOR + .3, 2.45, 2.75, 0, .10, RED, e)
    floor(mesh, -r, r, a, b, .02, SLAB, INFERRED)
    box(mesh, -.55, .55, .02, .55, a + .25, a + 1.0, PALE, e)      # base with a plain sacred stone; such stones were found here
    box(mesh, -.24, .24, .55, 1.45, a + .45, a + .75, IDOL, e)


def paving(mesh, lod):
    (z0, z1), x = PLATFORM_Z, PLATFORM_X
    c0, c1, d0, d1, deep = CISTERN
    xs = sorted({*np.linspace(-x, x, 5), c0, c1})
    zs = sorted({*np.linspace(z0, z1, 6), d0, d1})
    for i, j in zip(xs, xs[1:]):
        for k, m in zip(zs, zs[1:]):
            if not (c0 <= i and j <= c1 and d0 <= k and m <= d1):
                floor(mesh, i, j, k, m, 0, GROUT, MEASURED)
    for face, u0, u1 in ((south(d0), c0, c1), (north(d1), c0, c1), (east(c0), d0, d1), (west(c1), d0, d1)):
        face.quad(mesh, ((u0, -deep, 0), (u1, -deep, 0), (u1, 0, 0), (u0, 0, 0)), STONE, HYPOTHETICAL)
    floor(mesh, c0, c1, d0, d1, -deep, GROUT, HYPOTHETICAL)
    if lod:                                         # the same colours from far away
        for a, b, c, d in ((-4.4, 4.4, 7.55, 11.4), (-4.55, c0, .5, 7.3), (c1, -2.5, .5, 7.3), (2.5, 4.55, .5, 7.3), (-2.4, 2.4, .5, 2.5)):
            floor(mesh, a, b, c, d, .008, SLAB, INFERRED)
    else:
        size, gap = .30, .015                       # six-sided slabs in front of the shrine, as found
        step_x, step_z = size * 1.5, size * math.sqrt(3)
        for i in range(-10, 11):
            for j in range(9):
                cx, cz = i * step_x, 7.75 + (j + (i % 2) / 2) * step_z
                if abs(cx) > 4.4 or cz > 11.25:
                    continue
                p = [(cx + (size - gap) * math.cos(k * math.pi / 3), .008, cz + (size - gap) * math.sin(k * math.pi / 3)) for k in range(6)]
                for k in range(1, 5):
                    mesh.triangle(p[0], p[k + 1], p[k], SLAB, INFERRED)
        for u0, u1, v0, v1 in ((-4.55, -2.5, .5, 7.3), (2.5, 4.55, .5, 7.3), (-2.4, 2.4, .5, 2.5)):
            nx, nz = max(1, round((u1 - u0) / .62)), max(1, round((v1 - v0) / .9))
            for i in range(nx):
                for j in range(nz):
                    a, b = (u1 - u0) / nx, (v1 - v0) / nz
                    if u0 + i * a < c1 and u0 + (i + 1) * a > c0 and v0 + j * b < d1 and v0 + (j + 1) * b > d0:
                        continue
                    floor(mesh, u0 + i * a + .01, u0 + (i + 1) * a - .01, v0 + j * b + .01, v0 + (j + 1) * b - .01, .008, SLAB, INFERRED)
    low = -STAIR[4] * STEP
    for face, u0, u1 in ((south(z1), -x, x), (north(z0), -x, x), (east(x), z0, z1), (west(-x), z0, z1)):
        solid(mesh, face, u0, u1, low, 0, .3, STONE, (), None, INFERRED, lod=lod, cap=False, inside=False, courses=.35)
    a, b, w0, w1, n = STAIR
    for k in range(n - 1):
        p, q = a + (b - a) * k / (n - 1), a + (b - a) * (k + 1) / (n - 1)
        w = w0 + (w1 - w0) * (k + 1) / (n - 1)
        box(mesh, -w, w, low - .1, -STEP * (k + 1), p, q, PALE, INFERRED)


def build(lod):
    mesh = Mesh()
    colonnade(mesh, lod)
    shrine(mesh, lod)
    paving(mesh, lod)
    ground(mesh, (-PLATFORM_X, PLATFORM_X, *PLATFORM_Z), (-24, 24, -14, 32), -STAIR[4] * STEP, SAND)
    return finish(mesh, lod, ROUGHNESS, limit=(.8, 2.4), light=170)


def check(v, n, c, f):
    real = v[c[:, 3] == MEASURED]
    for x, z in STANDS:
        near = real[np.hypot(real[:, 0] - x, real[:, 2] - z) < RADIUS * 1.6]
        assert abs((near[:, 0].max() + near[:, 0].min()) / 2 - x) < .01 and abs(near[:, 1].max() - STANDS[x, z]) < .02
    assert not any(((c[:, :3] == k).all(1) & (c[:, 3] == MEASURED)).any() for k in (RED, BLUE, YELLOW, PLASTER)), 'finishes that are gone are not measured'


if __name__ == '__main__':
    save(OUT, build, check, 'Temple of Allat, Wadi Rum', Path(__file__).name)
