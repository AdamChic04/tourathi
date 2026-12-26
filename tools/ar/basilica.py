"""The usual parts of a church with three aisles, as functions with the measurements of each church as arguments.
Frame of church.py: +X runs towards the apse, +Z is south, 0 is on the middle line of the nave."""
import numpy as np

from church import (HYPOTHETICAL, INFERRED, MEASURED, PLATFORM, TIMBER, apse, arcade, around, box, column, east, floor, gable_end, gable_roof, hole, north, shed_roof,
                    solid, south, west)


def rows(mesh, lod, xs, z, r, tall, x0, x1, crown, top, thick, colors, stands, windows=(), base=.36, capital=.55, square=1.5, style='basket', known=None):
    """One row of columns with arches and the wall of the nave above. stands: height of each column that is really there."""
    shaft, cap, wall = colors
    for x, s in zip(xs, stands):
        column(mesh, x, z, 0, tall, r, lod, shaft, MEASURED if s else INFERRED, cap=cap, stands=s or None, base=base, capital=capital, square=square, style=style, known=known)
    arcade(mesh, x0, x1, xs, z, thick, tall, crown, top, r, lod, wall, None, HYPOTHETICAL, windows)


def slope(z, inner, outer, high, low):
    fall = (high - low) / (outer - inner)
    return high - (abs(z) - inner) * fall - .13 * float(np.hypot(1, fall))        # stays below the roof boards


def front(mesh, lod, x, thick, inner, outer, nave, ridge, high, low, doors, color, stands, windows=(), courses=.5, known=MEASURED, lining=None):
    """West wall with its doors: (z, width, height). outer: (north, south) distance to the outsides of the aisle walls."""
    ways = [around(z, w, 0, h, evidence=known) for z, w, h in doors]
    for w in ways:                              # threshold
        box(mesh, x - .03, x + thick, -.05, .034, w['a'], w['b'], color, known)
    solid(mesh, west(x), -inner, inner, 0, nave, thick, color, [w for w in ways if abs((w['a'] + w['b']) / 2) < inner] + list(windows), stands, HYPOTHETICAL, lod=lod, courses=courses)
    gable_end(mesh, x, -1, 0, inner, nave, ridge - .15, thick, color, HYPOTHETICAL, lining)
    if lining:                                  # plaster on the inside
        solid(mesh, west(x + thick), -inner, inner, 0, nave, .02, lining, [w for w in ways if abs((w['a'] + w['b']) / 2) < inner] + list(windows), stands, HYPOTHETICAL, lod=lod, cap=False, sure=INFERRED)     # no surer than the stone behind it
    for a, b, out in ((-outer[0], -inner, outer[0]), (inner, outer[1], outer[1])):
        solid(mesh, west(x), a, b, 0, lambda z, out=out: slope(z, inner, out, high, low), thick, color, [w for w in ways if a < (w['a'] + w['b']) / 2 < b], stands, HYPOTHETICAL, lod=lod, courses=courses)
        if lining:
            solid(mesh, west(x + thick), a, b, 0, lambda z, out=out: slope(z, inner, out, high, low), .02, lining, [w for w in ways if a < (w['a'] + w['b']) / 2 < b], stands, HYPOTHETICAL, lod=lod, cap=False, sure=INFERRED)     # no surer than the stone behind it


def side(mesh, lod, s, x0, x1, outer, thick, inner, high, low, color, stands, ways=(), windows=(), courses=.5, beams=9, lining=None):
    """Outer wall of an aisle and its sloping roof. s: +1 south, -1 north."""
    face = south(outer) if s > 0 else north(-outer)
    solid(mesh, face, x0, x1, 0, low, thick, color, [*ways, *windows], stands, HYPOTHETICAL, lod=lod, cap=False, courses=courses)
    for w in ways:
        box(mesh, w['a'], w['b'], -.05, .034, *sorted((s * (outer + .03), s * (outer - thick))), color, MEASURED)
    if lining:
        inside = south(outer - thick) if s > 0 else north(thick - outer)
        solid(mesh, inside, x0 + .5, x1 - .4, 0, low, .02, lining, [*ways, *windows], stands, HYPOTHETICAL, lod=lod, cap=False, sure=INFERRED)     # no surer than the stone behind it
    shed_roof(mesh, x0 - .2, x1 + .2, (high, s * inner), (low, s * (outer + .1)), lod)
    for x in () if lod else np.linspace(x0 + 1.4, x1 - 1.4, beams):
        box(mesh, x - .08, x + .08, low - .22, low - .05, s * inner, s * (outer - thick), TIMBER, HYPOTHETICAL)


def nave_roof(mesh, lod, x0, x1, inner, row, nave, ridge, beams=9):
    gable_roof(mesh, x0 - .3, x1 + .3, 0, inner, nave, ridge, lod)
    for x in () if lod else np.linspace(x0 + 1.4, x1 - 1.4, beams):
        box(mesh, x - .1, x + .1, nave - .12, nave + .10, -row, row, TIMBER, HYPOTHETICAL)


def screen(mesh, runs, y, height, color, evidence, lod, post=.09, gap=1.3):
    """Chancel screen: posts with plain slabs between them. runs: ((x, z), (x, z)) along one axis."""
    for (ax, az), (bx, bz) in runs:
        n = max(1, round(max(abs(bx - ax), abs(bz - az)) / gap))
        for i in range(n + 1):
            x, z = ax + (bx - ax) * i / n, az + (bz - az) * i / n
            box(mesh, x - post, x + post, y, y + height + .1, z - post, z + post, color, evidence)
        w = .035
        dx, dz = (w, 0) if ax == bx else (0, w)
        box(mesh, ax - dx, bx + dx, y, y + height, az - dz, bz + dz, color, evidence)


def table(mesh, x, z, y, color, lod, half=(.42, .7)):
    for a in (-half[0], half[0]):
        for b in (-half[1], half[1]):
            mesh.lathe(x + a, z + b, [(y, .06), (y + .9, .06)], color, HYPOTHETICAL, (12, 6)[lod])
    box(mesh, x - half[0] - .16, x + half[0] + .16, y + .9, y + 1.0, z - half[1] - .18, z + half[1] + .18, color, HYPOTHETICAL)


def sanctuary(mesh, lod, x, wall, out, back, inner, outer, nave, ridge, high, low, r, spring, rooms, stone, plaster, stands, lift=0, windows=(), courses=.5):
    """East end: a round apse hidden inside a straight wall, with a room on each side.
    x: wall with the apse mouth, wall: its thickness; out: outside of the east wall, back: its thickness.
    rooms: (north, south) doorways as (z, width, height); stands: heights still there, (mouth wall, apse, outer walls)."""
    e = HYPOTHETICAL
    solid(mesh, west(x), -inner, inner, 0, nave, wall, plaster, [hole(-r, r, 0, spring + r, r)], stands[0], e, lod=lod, cap=False)
    solid(mesh, east(out), -inner, inner, 0, nave, back, stone, (), stands[2], e, lod=lod, cap=False, courses=courses)
    gable_end(mesh, out, 1, 0, inner, nave, ridge - .05, back, stone, e)
    apse(mesh, x + wall, 0, r, .3, 0, lift, spring, lod, plaster, plaster, stands[1], rest=e, shell=False, windows=windows)
    for s, (z, w, h), far in ((-1, rooms[0], outer[0]), (1, rooms[1], outer[1])):
        a, b = sorted((s * inner, s * far))
        top = lambda q, far=far: slope(q, inner, far, high, low)
        solid(mesh, west(x), a, b, 0, top, wall, plaster, [around(z, w, 0, h, evidence=MEASURED)], stands[0], e, lod=lod, cap=False)
        solid(mesh, east(out), a, b, 0, top, back, stone, (), stands[2], e, lod=lod, cap=False, courses=courses)
        box(mesh, x + wall, out - back, 0, low, *sorted((s * (inner - .3), s * inner)), plaster, HYPOTHETICAL)


def footing(mesh, runs, color):
    """church.skirt() for an outline that is not a rectangle. runs: (face, from, to)."""
    for face, u0, u1 in runs:
        cuts = np.linspace(u0, u1, max(2, round((u1 - u0) / 3)) + 1)
        for a, b in zip(cuts, cuts[1:]):
            face.quad(mesh, ((a, -1, -.02), (b, -1, -.02), (b, .03, -.02), (a, .03, -.02)), color, PLATFORM)
