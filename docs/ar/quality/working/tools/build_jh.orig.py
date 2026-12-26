"""Build assets/ar/maan-jabal-haroun-church/model.glb: the first monastery church and its chapel on Jabal Harun, late 5th century.

Plan: measured from the excavators' phase plan (Mikkola and others 2008) with the published sizes. Column height: from columns found fallen.
Eaves and roof: read off the excavators' own view of the church, good to about 0.7 m.
Numbers and sources: docs/ar/research/maan-jabal-harun-byzantine-church.md
Usage: python tools/ar/build_maan_jabal_haroun_church.py
"""
from pathlib import Path

import numpy as np

from basilica import footing, front, nave_roof, rows, sanctuary, side
from church import (HYPOTHETICAL, INFERRED, JOINTS, MEASURED, TILES, TIMBER, Mesh, apse, around, box, east, finish, floor, gable_end, gable_roof, ground,
                    hole, north, place, save, solid, south, west)

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'maan-jabal-haroun-church'

# +X runs along the nave towards the apse, +Z is south; 0 is the inner face of the west wall on the middle line.
XS, ROW, SHAFT, COLUMN = (2.4, 5.0, 7.4, 9.8, 12.3, 14.8, 17.2), 3.5, .275, 3.85
IN_Z, WALL = 6.55, .78
OUT_Z, OUT_W, MOUTH, OUT_E = IN_Z + WALL, -.78, 20.05, 23.7
APSE_R, THICK = 2.6, .56
LOW, HIGH, NAVE, RIDGE = 4.6, 5.9, 7.3, 8.3             # from the excavators' view
SPRING = 3.6
CH_W, CH_IN, CH_OUT, CH_MOUTH, CH_R = 6.8, 7.4, 13.8, 21.4, 1.45       # chapel: outside and inside of its west wall, north side, apse
CH_LOW, CH_RIDGE = 4.0, 5.3                             # not known
CH_MID = (OUT_Z + CH_OUT) / 2

STONE, PLASTER, DRUM = (186, 134, 104), (230, 218, 198), (196, 148, 118)
MARBLE, MARBLE2, BENCH = (224, 222, 218), (208, 208, 210), (212, 188, 162)
GROUND = (178, 138, 104)
JOINTS[STONE] = (146, 100, 78)
ROUGHNESS = {STONE: .88, PLASTER: .74, DRUM: .82, MARBLE: .35, MARBLE2: .35, BENCH: .8, GROUND: .96, TILES: .85, TIMBER: .8, JOINTS[STONE]: .92}
INNER = ROW + THICK / 2
DOOR = hole(15.9, 17.2, 0, 2.2, evidence=MEASURED)       # from the church to the chapel


def church(mesh, lod):
    e = HYPOTHETICAL
    lights = [around(x, .55, 6.05, 6.95, rise=.27) for x in (1.2, 4.9, 8.6, 12.3, 16.0, 19.0)]
    for s in (-1, 1):
        rows(mesh, lod, XS, s * ROW, SHAFT, COLUMN, .5, MOUTH, COLUMN + .95, NAVE, THICK, (DRUM, DRUM, PLASTER), (0,) * 7, lights, base=.3, capital=.45)
        box(mesh, 0, .5, 0, COLUMN, s * ROW - .3, s * ROW + .3, STONE, MEASURED)
        solid(mesh, west(0), *sorted((s * ROW - .28, s * ROW + .28)), COLUMN, NAVE, .5, PLASTER, (), None, e, lod=lod, cap=False)
        for x0, x1 in ((0, MOUTH - .3),) if s > 0 else ((0, DOOR['a'] - .1), (DOOR['b'] + .1, MOUTH - .3)):
            box(mesh, x0, x1, 0, .42, *sorted((s * (IN_Z - .45), s * IN_Z)), BENCH, MEASURED)
    nave_roof(mesh, lod, OUT_W, OUT_E, INNER, ROW, NAVE, RIDGE)
    front(mesh, lod, OUT_W, WALL, INNER, (OUT_Z, OUT_Z), NAVE, RIDGE, HIGH, LOW, [(-4.8, 1.2, 2.3), (.1, 1.75, 3.0), (4.6, 1.0, 2.2)], STONE, .8,
          [around(0, .8, 5.5, 6.3, rise=.4, evidence=e)], lining=PLASTER)
    small = [around(x, .5, 2.7, 3.5, rise=.25, evidence=e) for x in (3, 8, 13, 18)]
    side(mesh, lod, 1, OUT_W, OUT_E, OUT_Z, WALL, INNER, HIGH, LOW, STONE, 1.2, (), small, lining=PLASTER)
    side(mesh, lod, -1, OUT_W, OUT_E, OUT_Z, WALL, INNER, HIGH, LOW, STONE, 1.2, [DOOR], small[:1], lining=PLASTER)
    sanctuary(mesh, lod, MOUTH, .4, OUT_E, .7, INNER, (OUT_Z, OUT_Z), NAVE, RIDGE, HIGH, LOW, APSE_R - .15, SPRING, ((-4.65, 1.7, 2.3), (4.9, .95, 2.1)),
              STONE, PLASTER, (1.75, 1.6, 1.2))
    n = (20, 10)[lod]                                   # two steps of seats round the apse
    a = np.linspace(-np.pi / 2, np.pi / 2, n + 1)
    at = lambda q, t, y: (MOUTH + .4 + q * np.cos(t), y, q * np.sin(t))
    r = APSE_R - .15
    for p, q in zip(a, a[1:]):
        for k, r0 in enumerate((r - .8, r - .4)):
            y0, y1 = .38 * k, .38 * (k + 1)
            mesh.quad(at(r0, p, y0), at(r0, p, y1), at(r0, q, y1), at(r0, q, y0), BENCH, MEASURED)
            mesh.quad(at(r0, p, y1), at(r0 + .4, p, y1), at(r0 + .4, q, y1), at(r0, q, y1), BENCH, MEASURED)


def chapel(mesh, lod):
    e, half = HYPOTHETICAL, (CH_OUT - OUT_Z) / 2
    low = [around(x, .5, 2.3, 3.1, rise=.25, evidence=e) for x in (10, 14, 18)]
    solid(mesh, north(-CH_OUT), CH_W, OUT_E, 0, CH_LOW, WALL, STONE, low, 1.6, e, lod=lod, cap=False, courses=.5)
    solid(mesh, west(CH_W), -CH_OUT, -OUT_Z, 0, CH_LOW, CH_IN - CH_W, STONE, (), 1.0, e, lod=lod, cap=False, courses=.5)
    solid(mesh, east(OUT_E), -CH_OUT, -OUT_Z, 0, CH_LOW, .4, STONE, (), 1.2, e, lod=lod, cap=False, courses=.5)
    for x, out in ((CH_W, -1), (OUT_E, 1)):
        gable_end(mesh, x, out, -CH_MID, half, CH_LOW, CH_RIDGE - .05, .6, STONE, e)
    gable_roof(mesh, CH_W - .3, OUT_E + .3, -CH_MID, half, CH_LOW, CH_RIDGE, lod, out=.02)
    solid(mesh, north(-CH_OUT + WALL), CH_IN, OUT_E - .4, 0, CH_LOW, .02, PLASTER, low, None, INFERRED, lod=lod, cap=False)
    solid(mesh, north(-OUT_Z - .02), CH_IN, OUT_E - .4, 0, CH_LOW, .015, PLASTER, [DOOR], None, INFERRED, lod=lod, cap=False)
    solid(mesh, west(CH_IN), -CH_OUT + WALL, -OUT_Z, 0, CH_LOW, .02, PLASTER, (), None, INFERRED, lod=lod, cap=False)
    z = -(CH_MID - .38)
    solid(mesh, west(CH_MOUTH), -(CH_OUT - WALL), -OUT_Z, 0, CH_LOW, .35, PLASTER, [hole(z - CH_R, z + CH_R, 0, 2.2 + CH_R, CH_R)], 1.6, e, lod=lod, cap=False)
    apse(mesh, CH_MOUTH + .35, z, CH_R, .3, 0, 0, 2.2, lod, PLASTER, PLASTER, 1.4, rest=e, shell=False)
    # The first font was cut as a cross into the floor.
    x = 10.2
    for w, d in ((.46, .16), (.16, .445)):
        floor(mesh, x - w, x + w, z - d, z + d, .012, STONE, MEASURED)


def floors(mesh, lod):
    floor(mesh, OUT_W - .1, OUT_E - .3, -OUT_Z + .02, IN_Z + .1, 0, MARBLE2, MEASURED)
    floor(mesh, CH_IN - .1, OUT_E - .3, -CH_OUT + .5, -OUT_Z + .02, 0, MARBLE2, MEASURED)
    if lod:
        return
    for i, x in enumerate(np.arange(.05, MOUTH - .9, 1.0)):     # size of the slabs is an example
        for j, z in enumerate(np.arange(-3.0, 2.9, .6)):
            if (i + j) % 2:
                floor(mesh, x, x + .98, z, z + .58, .005, MARBLE, INFERRED)


def build(lod):
    mesh = Mesh()
    church(mesh, lod)
    chapel(mesh, lod)
    floors(mesh, lod)
    # Skirt round the outline of both buildings; a side between them would show inside the chapel.
    footing(mesh, ((south(OUT_Z), OUT_W, OUT_E), (east(OUT_E), -CH_OUT, OUT_Z), (north(-CH_OUT), CH_W, OUT_E), (west(CH_W), -CH_OUT, -OUT_Z),
                   (north(-OUT_Z), OUT_W, CH_W), (west(OUT_W), -OUT_Z, OUT_Z)), STONE)
    ground(mesh, (OUT_W, OUT_E, -CH_OUT, OUT_Z), (-22, 42, -34, 28), -.05, GROUND)
    place(mesh, (17.65, 0, -10.2), 90)
    return finish(mesh, lod, ROUGHNESS, limit=(2.0, 4), light=205)


def check(v, n, c, f):
    assert abs(v[c[:, 3] >= HYPOTHETICAL][:, 1].max() - RIDGE) < .2
    real = v[c[:, 3] == MEASURED]
    assert abs(real[:, 0].min() - (10.2 - CH_OUT)) < .05 and abs(real[:, 0].max() - (10.2 + OUT_Z)) < .05


if __name__ == '__main__':
    save(OUT, build, check, 'Monastery church on Jabal Harun', Path(__file__).name)
