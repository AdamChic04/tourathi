"""Build assets/ar/mafraq-dayr-al-kahf-fort/model.glb: the Roman fort of Dayr al-Kahf as enlarged in AD 306.

Plan: figures printed on the dimensioned phase plan on Wikimedia Commons, which combines Butler (1909) and Arce (2010).
Heights: worked out from Qasr Bshir, a fort of the same time and type; nobody has published them for this one.
What stands of the north-east tower and the wall beside it: read off one photograph of 2013.
Numbers and sources: docs/ar/research/mafraq-dayr-al-kahf-fort.md
Usage: python tools/ar/build_mafraq_dayr_al_kahf_fort.py
"""
from pathlib import Path

import numpy as np

from church import HYPOTHETICAL, INFERRED, MEASURED, TIMBER, Mesh, around, box, east, finish, floor, ground, hole, north, place, save, solid, south, west
from fort import battlement, curtain, faces, flat, rooms

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'mafraq-dayr-al-kahf-fort'

# 0 is the outer north-west corner; +X plan east, +Z plan south. True bearing of plan east: 107 degrees.
NORTH, EAST, SOUTH, WEST = 1.35, 61.2, 60.1, 2.3
TOWERS = {'nw': (0, 8.9, 0, 8.9), 'n': (27.5, 36.1, 0, 8.7), 'ne': (53.35, 62.5, 0, 8.6), 'w': (1.0, 10.5, 26.1, 34.4), 'sw': (1.5, 10.7, 52.0, 60.9)}
SE = (61.2, 62.5, 45.8, 50.8, 60.9)             # the thickened corner that takes the place of a fourth corner tower
THICK, TOWER_THICK = 1.45, 1.35
GATE, GATE_IN, PASSAGE = (28.5, 30.9), (28.3, 31.3), (27.3, 32.45)
YARD = (10.0, 52.9, 8.9, 52.0)
CISTERN = (39.3, 45.9, 35.9, 41.4)               # older tank in the yard, outside
OPENING = (5.87, .95, 1.0, 2.7)                 # in the front of the NE tower, worked out from a photograph: from its left corner, width, sill, top
# Worked out from Qasr Bshir: curtain 6.5 m to the top of its battlements, three-storey towers 10.1 m.
WALK, PARAPET, MERLON, TOWER_TOP = 4.9, 5.75, .75, 9.35

BASALT, DARK, ROOF, YARD_COLOR, GROUND = (120, 106, 92), (84, 76, 70), (132, 120, 104), (164, 146, 118), (168, 148, 116)
FINE, WEDGE = (116, 104, 92), (108, 96, 84)          # FINE: closely fitted blocks of the small older fort, reused in the south-east
IRON = (72, 64, 58)
ROUGHNESS = {BASALT: .82, DARK: .85, ROOF: .92, YARD_COLOR: .97, GROUND: .97, FINE: .75, WEDGE: .8, IRON: .6, TIMBER: .8}
MERLONS = (MERLON, 1.05, .70)


FOOT = .05                                      # the plan shows this wall as standing, but nobody gives its height: only its foot counts as measured
OLD = (32.5, 35.4)                              # the older masonry: from this place on the east side (z) and on the south side (x) up to the corner
WINDOW = (56.74, 57.48, 4.2, 4.95)              # opening with a stone frame in the south side of the north-east tower, from the photograph
NE = {'n': FOOT, 'e': ((0, 6.9), (1.86, 6.95), (1.95, 7.32), (4.2, 7.3), (4.35, 7.05), (5.3, 6.85), (6.4, 6.4), (6.6, 6.06), (8.6, 6.15)), 'w': FOOT,
      's': ((53.35, 4.6), (54.35, 5.1), (54.84, 5.8), (56.04, 6.5), (57.9, 6.65), (58.96, 5.94), (59.9, 5.4), (61.15, 5.4), (61.25, 6.12), (62.5, 6.17))}
WALL_LINE = ((8.6, 4.7), (9.5, 4.45), (11.1, 4.0), (12.0, 3.5), (14.5, 3.2), (15.9, 2.4), (18.0, 1.65), (18.6, 1.1), (20.0, FOOT), (OLD[0], FOOT))


def lost(x, z):
    """Behind the thickened south-east corner. Its walls are a guess, so roof, ceiling and floor there are one too; else they would hang in the air when guesses are hidden."""
    return HYPOTHETICAL if x > SE[2] and z > YARD[3] + .7 or z > SE[3] and x > YARD[1] + .7 else INFERRED


def frame(mesh, face, a, b, low, high, evidence):
    """Four long stones round a small opening, as in the north-east tower."""
    for u0, u1, y0, y1 in ((a - .3, b + .3, high, high + .28), (a - .3, b + .3, low - .2, low), (a - .3, a, low, high), (b, b + .3, low, high)):
        face.box(mesh, u0, u1, y0, y1, -.05, .02, DARK, evidence)


def wedges(mesh, face, a, b, crown, rise, long, lod, evidence, off=.012):
    """Wedge stones of an arch from a to b, every second one a little darker."""
    c, w, n = (a + b) / 2, (b - a) / 2, (13, 7)[lod]
    at = lambda k, q: (c - (w + q) * np.cos(k), crown - rise + (rise + q) * np.sin(k), off)
    for i in range(n):
        for j in range(m := (2, 1)[lod]):
            s, t = np.pi * (i + j / m) / n, np.pi * (i + (j + 1) / m) / n
            face.quad(mesh, (at(s, 0), at(t, 0), at(t, long), at(s, long)), (BASALT, WEDGE)[i % 2], evidence)


def tower(mesh, x0, x1, z0, z1, stands, holes, lod):
    """Like fort.tower(), but the inner side of the thick wall ends at the roof and only the thin parapet goes on above it."""
    y, p = TOWER_TOP - 1.0, .5
    for name, face, u0, u1 in faces(x0, x1, z0, z1):
        u0, u1 = u0 + .0021, u1 - .0021            # the pieces of a wall overlap by 2 mm: without this the inner side would look out at the corners
        solid(mesh, face, u0, u1, 0, y, TOWER_THICK, BASALT, holes[name], stands.get(name) if isinstance(stands, dict) else stands, INFERRED, lod=lod, cap=False)
        solid(mesh, face, u0, u1, y, TOWER_TOP, p, BASALT, (), None, INFERRED, lod=lod)
        battlement(mesh, face, u0, u1, TOWER_TOP, *MERLONS, p, BASALT)
    flat(mesh, x0 + p, x1 - p, z0 + p, z1 - p, y, ROOF, INFERRED)


def towers(mesh, lod):
    for name, (x0, x1, z0, z1) in TOWERS.items():
        real = NE if name == 'ne' else FOOT
        x, z = (x0 + x1) / 2, (z0 + z1) / 2
        holes = {k: [] for k in 'nsew'}
        side, u = {'nw': ('s', x), 'n': ('s', x), 'w': ('e', z), 'sw': ('n', x), 'ne': ('s', (WINDOW[0] + WINDOW[1]) / 2)}[name]
        wide, sill, top = (WINDOW[1] - WINDOW[0], *WINDOW[2:]) if name == 'ne' else (.74, 5.6, 6.35)       # the others are like the one that is left, above the roofs
        known = MEASURED if name == 'ne' else HYPOTHETICAL
        holes[side].append(hole(u - wide / 2, u + wide / 2, sill, top, evidence=known))
        if not lod or name != 'ne':
            frame(mesh, {'s': south(z1), 'n': north(z0), 'e': east(x1)}[side], u - wide / 2, u + wide / 2, sill, top, known)
        if name == 'ne':
            at = z1 - OPENING[0]
            holes['e'] = [hole(at - OPENING[1] / 2, at + OPENING[1] / 2, *OPENING[2:], evidence=MEASURED)]
        door = {'nw': ('s', 6.2), 'n': ('s', 32.7), 'ne': ('s', 57.2), 'w': ('e', 30.3), 'sw': ('e', 54.6)}[name]
        if name in ('n', 'w'):
            holes[door[0]].append(around(door[1], .9, 0, 1.9))
        tower(mesh, x0, x1, z0, z1, real, holes, lod)


def walls(mesh, lod):
    run = lambda face, a, b, holes=(), stands=FOOT, color=BASALT: curtain(mesh, face, a, b, 0, WALK, PARAPET, THICK, color, lod, stands, INFERRED, holes, 0.0, MERLONS)
    t = TOWERS
    run(north(NORTH), t['nw'][1], t['n'][0])
    run(north(NORTH), t['n'][1], t['ne'][0])
    run(west(WEST), t['nw'][3], t['w'][2])
    run(west(WEST), t['w'][3], t['sw'][2])
    run(south(SOUTH), t['sw'][1], OLD[1]), run(south(SOUTH), OLD[1], SE[2], color=FINE)
    gate = hole(*GATE, 0, 3.1, rise=1.2)
    run(east(EAST), t['ne'][3], OLD[0], [gate], WALL_LINE), run(east(EAST), OLD[0], SE[3], color=FINE)
    wedges(mesh, east(EAST), *GATE, 3.1, 1.2, .5, lod, INFERRED)
    # The thickened south-east corner: how it looked above the ground is not known.
    x_in, x_out, z_mid, x_mid, z_out = EAST, SE[1], SE[3], SE[2], SE[4]
    curtain(mesh, east(x_out), z_mid, z_out, 0, WALK, PARAPET, x_out - x_in + THICK, BASALT, lod, FOOT, HYPOTHETICAL, (), 0.0, MERLONS)
    curtain(mesh, south(z_out), x_mid, x_out, 0, WALK, PARAPET, z_out - SOUTH + THICK, BASALT, lod, FOOT, HYPOTHETICAL, (), 0.0, MERLONS)
    box(mesh, x_mid - .1, x_mid + .01, WALK - .05, PARAPET + .003, SOUTH - .503, SOUTH + .003, FINE, HYPOTHETICAL)      # ends of the two parapets
    box(mesh, EAST - .503, EAST + .003, WALK - .05, PARAPET + .003, z_mid - .1, z_mid + .01, FINE, HYPOTHETICAL)
    solid(mesh, north(z_mid), x_in, x_out, 0, PARAPET, .5, BASALT, (), FOOT, HYPOTHETICAL, ends=True, lod=lod)
    solid(mesh, west(x_mid), SOUTH, z_out, 0, PARAPET, .5, BASALT, (), FOOT, HYPOTHETICAL, ends=True, lod=lod)


def ranges(mesh, lod):
    """Two-storey barracks: rooms and doors from the plan, floors and roofs of basalt slabs."""
    x0, x1, z0, z1 = YARD
    t = TOWERS

    def row(face, a, b, doors, stands=None):                  # most of these walls are only restored on the plan
        rooms(mesh, face, a, b, WALK, doors, BASALT, lod, stands, storeys=2, frame=DARK)
        face.quad(mesh, ((a, WALK + .503, 0), (b, WALK + .503, 0), (b, WALK + .503, -.7), (a, WALK + .503, -.7)), BASALT, INFERRED)
        for u in (a, b - .01):                                # closed ends
            face.box(mesh, u, u + .01, 0, WALK + .5, -.7, -.001, BASALT, INFERRED)
        for u in () if lod else doors:                        # narrow bands that close the far edges of the openings
            for w, low, high, sure in ((.95, 0, 1.9, INFERRED), (.5, WALK / 2 + 1.1, WALK / 2 + 1.7, HYPOTHETICAL)):
                l, e, d = u - w / 2, u + w / 2, -.688
                for q in ((l, l + .008, low, high), (e - .008, e, low, high), (l + .008, e - .008, high - .008, high)):
                    face.quad(mesh, ((q[0], q[2], d), (q[1], q[2], d), (q[1], q[3], d), (q[0], q[3], d)), BASALT, sure)

    box(mesh, x1 - .01, x1 + .705, 0, WALK + .505, z1 - .01, z1 + .705, BASALT, INFERRED)      # corner where the two rows without a tower meet
    row(south(z0), t['nw'][1], t['n'][0], (12.3, 18.9, 25.3))
    row(south(z0), t['n'][1], t['ne'][0], (39.0, 44.8, 50.7))
    row(east(x0), t['nw'][3], t['w'][2], (11.5, 17.3, 23.3))
    row(east(x0), t['w'][3], 40.2, (37.4,), FOOT), row(east(x0), 40.2, z1, (43.4, 49.4))
    row(west(x1), z0, PASSAGE[0], (11.3, 17.3, 23.4))
    row(west(x1), PASSAGE[1], 45.7, (36.6, 42.6), FOOT), row(west(x1), 45.7, z1, (48.5,))
    row(north(z1), x0, x1, (17.3, 23.8, 30.7))
    solid(mesh, west(x1), *PASSAGE, 0, WALK + .5, 1.0, BASALT, [hole(*GATE_IN, 0, 3.3, rise=1.5)], FOOT, INFERRED, ends=True, lod=lod)
    y = WALK
    e = .7
    for a, b, c, d in ((t['nw'][1], t['n'][0], NORTH + THICK, z0 - e), (t['n'][1], t['ne'][0], NORTH + THICK, z0 - e), (WEST + THICK, x0 - e, t['nw'][3], t['w'][2]),
                       (WEST + THICK, x0 - e, t['w'][3], t['sw'][2]), (x1 + e, EAST - THICK, t['ne'][3], z1 + e), (t['sw'][1], EAST - THICK, z1 + e, SOUTH - THICK)):
        along = b - a > d - c
        g, h, cut = (a, b, SE[2]) if along else (c, d, SE[3])
        marks = sorted({*np.linspace(g, h, max(1, round((h - g) / 3)) + 1).tolist(), *([cut] if g < cut < h and h > 50 and max(b, d) > 52 else [])})
        for p, q in zip(marks, marks[1:]):
            r = (p, q, c, d) if along else (a, b, p, q)
            mesh.quad((r[0], y, r[3]), (r[1], y, r[3]), (r[1], y, r[2]), (r[0], y, r[2]), ROOF, lost((r[0] + r[1]) / 2, (r[2] + r[3]) / 2))
    # Gate passage: side walls, ceiling and a wooden gate standing open.
    for z, face in ((PASSAGE[0], south(PASSAGE[0])), (PASSAGE[1], north(PASSAGE[1]))):
        face.quad(mesh, ((x1 + .9, 0, 0), (EAST - THICK, 0, 0), (EAST - THICK, 3.5, 0), (x1 + .9, 3.5, 0)), BASALT, INFERRED)
    mesh.quad((x1 + .9, 3.5, PASSAGE[0]), (EAST - THICK, 3.5, PASSAGE[0]), (EAST - THICK, 3.5, PASSAGE[1]), (x1 + .9, 3.5, PASSAGE[1]), DARK, INFERRED)
    for z, side in ((GATE[0] - .12, 1), (GATE[1] + .04, -1)):
        box(mesh, EAST - THICK - 1.25, EAST - THICK - .02, .005, 3.05, z, z + .08, TIMBER, HYPOTHETICAL)
        for y in (.5, 1.5, 2.5):
            box(mesh, EAST - THICK - 1.24, EAST - THICK - .03, y, y + .09, *((z + .08, z + .09) if side > 0 else (z - .01, z)), IRON, HYPOTHETICAL)


def inner_rooms(mesh, lod):
    """Walls between the rooms, the lower ceiling of stone slabs, and in the east rooms the arches that carried it. From the plan; heights inferred."""
    x0, x1, z0, z1 = YARD
    t, low, high, thick = TOWERS, 2.3, 2.45, .6
    k = dict(lod=lod, cap=False)
    ranges = ((True, t['nw'][1], t['n'][0], NORTH + THICK, z0 - .7, (12.3, 18.9, 25.3), (15.9, 22.2)), (True, t['n'][1], t['ne'][0], NORTH + THICK, z0 - .7, (39.0, 44.8, 50.7), (41.9, 47.8)),
              (True, 14.3, 35.4, z1 + .7, SOUTH - THICK, (17.3, 23.8, 30.7), (20.6, 27.0)),
              (False, t['nw'][3], t['w'][2], WEST + THICK, x0 - .7, (17.3, 23.4), (14.4, 20.4)), (False, t['w'][3], z1, WEST + THICK, x0 - .7, (37.4, 43.4, 49.4), (40.2, 46.4)),
              (False, t['ne'][3], PASSAGE[0], x1 + .7, EAST - THICK, (12.5, 17.3, 22.3), (14.5, 20.3)), (False, PASSAGE[1], z1, x1 + .7, EAST - THICK, (37.5, 43.0, 48.7), (39.5, 45.2)))
    for lengthwise, a, b, c, d, doors, cross in ranges:
        m = (c + d) / 2
        r = (a, b, c, d) if lengthwise else (c, d, a, b)
        if not lengthwise and c > x1 and b > SE[3]:
            flat(mesh, c, d, a, SE[3], high, DARK, INFERRED, high - low), flat(mesh, c, d, SE[3], b, high, DARK, HYPOTHETICAL, high - low)
        else:
            flat(mesh, *r, high, DARK, INFERRED, high - low)
        if lod:
            continue
        solid(mesh, south(m + thick / 2) if lengthwise else east(m + thick / 2), a, b, 0, low, thick, BASALT, [hole(u - .4, u + .4, 0, 1.85) for u in doors if a < u < b], None, INFERRED, **k)
        for u in cross:
            for e, f in ((c, m - thick / 2), (m + thick / 2, d)):
                solid(mesh, east(u + .3) if lengthwise else south(u + .3), e, f, 0, low, thick, BASALT, (), None, INFERRED, **k)
        if c > x1 and not lengthwise:                        # east side: one arch along every room
            ends = (a, *cross, b)
            for p, q in zip(ends, ends[1:]):
                p, q = p + .3, q - .3
                for x in ((c + m - thick / 2) / 2, (m + thick / 2 + d) / 2):
                    solid(mesh, east(x + .3), p, q, 0, low, .6, BASALT, [hole(p + .35, q - .35, 0, 2.05, rise=1.45)], None, INFERRED, **k)
                    for face in (east(x + .3), west(x - .3)):
                        wedges(mesh, face, p + .35, q - .35, 2.05, 1.45, .24, lod, INFERRED)


def cistern(mesh, lod):
    """Water tank in the yard, older than the fort: its outline is on the plan, its height and cover are not recorded."""
    x0, x1, z0, z1 = CISTERN
    box(mesh, x0, x1, 0, FOOT, z0, z1, FINE, MEASURED), box(mesh, x0, x1, FOOT, .45, z0, z1, FINE, INFERRED)
    n = 1 if lod else 9
    for i in range(n):                                       # long slabs, laid side by side
        a, b = x0 - .05 + (x1 - x0 + .1) * i / n, x0 - .05 + (x1 - x0 + .1) * (i + 1) / n
        if i != 6:                                           # one is left out to draw water
            box(mesh, a, b - (.02 if n > 1 else 0), .45, .62, z0 - .05, z1 + .05, ROOF, INFERRED)
        else:
            floor(mesh, a, b, z0, z1, .455, IRON, INFERRED)


def build(lod):
    mesh = Mesh()
    towers(mesh, lod)
    walls(mesh, lod)
    ranges(mesh, lod)
    inner_rooms(mesh, lod)
    cistern(mesh, lod)
    xs, zs = (sorted({*np.linspace(.8, end, 9).tolist(), *cuts}) for end, cuts in ((61.8, (SE[2], YARD[1] + .7)), (59.8, (SE[3], YARD[3] + .7))))
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(zs, zs[1:]):
            floor(mesh, a, b, c, d, .0, YARD_COLOR, lost((a + b) / 2, (c + d) / 2))
    ground(mesh, (0, 62.5, 0, 60.9), (-22, 92, -30, 82), -.05, GROUND)
    place(mesh, (62.5, 0, 0), 225)
    return finish(mesh, lod, ROUGHNESS, limit=(2.2, 5))


def check(v, n, c, f):
    real = v[c[:, 3] == MEASURED]
    s = .5 ** .5
    for x, z in ((0, 0), (0, 8.6), (-9.15, 0)):
        at = ((x * -s) + z * -s, x * s - z * s)
        assert (((real[:, 0] - at[0]) ** 2 + (real[:, 2] - at[1]) ** 2) ** .5).min() < .02, (x, z, at)
    assert abs(v[c[:, 3] >= HYPOTHETICAL][:, 1].max() - TOWER_TOP - MERLON) < .02


if __name__ == '__main__':
    save(OUT, build, check, 'Roman fort, Dayr al-Kahf', Path(__file__).name)
