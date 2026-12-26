"""Build assets/ar/maan-petra-byzantine-church/model.glb: the Petra Church as it was in the 6th century, with three apses.

Plan: Fiema and others 2001, fig. 4a, with the published inside size. Heights: axonometric views by C. Kanellopoulos in the same book.
Numbers and sources: docs/ar/research/maan-petra-byzantine-church.md
Usage: python tools/ar/build_maan_petra_byzantine_church.py
"""
import math
from pathlib import Path

import numpy as np

from basilica import footing, front, nave_roof, rows, screen, side, table
from church import (HYPOTHETICAL, INFERRED, JOINTS, MEASURED, TILES, TIMBER, Mesh, apse, around, box, carpet, east, finish, floor, gable_end, ground, hole, north, place,
                    save, solid, south, west)

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'maan-petra-byzantine-church'

# +X runs along the nave towards the apse, +Z is south; 0 is the inner face of the west wall on the middle line.
NORTH_ROW, SOUTH_ROW = (2.57, 5.23, 7.79, 10.45, 13.07, 15.87, 18.22, 20.83), (2.66, 5.38, 7.90, 10.66, 13.20, 16.05, 18.33, 20.94)
NORTH_UP, SOUTH_UP = (1.3, 1.24, .6, .96, 1.54, .5, 1.93, .6), (.6, .6, 1.6, 1.18, 1.26, .85, 2.08, 2.17)     # drums still standing
ROW_N, ROW_S, R, COLUMN = -3.97, 3.78, .325, 5.5
IN_Z, MOUTH, OUT_W, OUT_E = 7.675, 23.21, -.85, 27.1
OUT_N, OUT_S = 8.34, 8.56
CROWN, LOW, HIGH, NAVE, RIDGE = 6.5, 7.6, 10.2, 12.6, 15.2      # read off the axonometric views, good to about 0.5 m
APSE_R, SPRING, SIDE = 2.67, 5.4, ((-6.03, 1.27), (5.76, 1.33))
EAST_BLOCK = 9.9
BEMA, STEPS = .60, ((17.31, .25), (17.60, .50), (17.87, .60))
THICK, INNER = .56, 4.25

STONE, PLASTER, DRUM = (212, 162, 130), (250, 228, 202), (240, 212, 186)
MARBLE, MARBLE2, SEAT = (240, 212, 188), (232, 200, 174), (236, 206, 176)
MOSAIC = ((216, 196, 164), (104, 74, 62), (184, 118, 90), (134, 116, 104), (226, 210, 180))
GROUND = (200, 164, 136)
JOINTS[STONE] = (160, 116, 94)
ROUGHNESS = {STONE: .88, PLASTER: .74, DRUM: .82, MARBLE: .4, MARBLE2: .45, SEAT: .75, GROUND: .96, TILES: .85, TIMBER: .8, JOINTS[STONE]: .92, **{c: .7 for c in MOSAIC}}


def halls(mesh, lod):
    e = HYPOTHETICAL
    lights = [around(x, .7, 10.55, 11.8, rise=.35, evidence=e) for x in (1.6, 4.2, 6.8, 9.4, 12.0, 14.6, 17.2, 19.8)]
    for z, xs, up in ((ROW_N, NORTH_ROW, NORTH_UP), (ROW_S, SOUTH_ROW, SOUTH_UP)):
        rows(mesh, lod, xs, z, R, COLUMN, .15, MOUTH, CROWN, NAVE, THICK, (DRUM, DRUM, PLASTER), up, lights, base=.40, capital=.72, square=1.6)
        box(mesh, 0, .22, 0, COLUMN, z - .3, z + .3, STONE, MEASURED)
        solid(mesh, west(0), z - .28, z + .28, COLUMN, NAVE, .15, PLASTER, (), None, e, lod=lod, cap=False)
        box(mesh, MOUTH - .2, MOUTH, 0, 2.6, z - .34, z + .34, STONE, MEASURED)
        box(mesh, MOUTH - .2, MOUTH, 2.6, COLUMN, z - .34, z + .34, PLASTER, INFERRED)
    nave_roof(mesh, lod, OUT_W, MOUTH + .4, INNER, 4.0, NAVE, RIDGE, 7)
    gable = [around(z, .5, 10.9, 12.4 - .3 * abs(z), rise=.25, evidence=e) for z in (-.9, 0, .9)]
    front(mesh, lod, OUT_W, -OUT_W, INNER, (OUT_N, OUT_S), NAVE, RIDGE, HIGH, LOW, [(-5.9, 1.25, 2.4), (-.04, 2.54, 3.4), (5.84, 1.35, 2.4)], STONE, 1.5, gable, lining=PLASTER)
    small = [around(x, .6, 5.4, 6.5, rise=.3, evidence=e) for x in (3, 7.5, 12, 16.5, 21)]
    ways = [hole(5.13, 6.05, 0, 2.2, evidence=MEASURED), hole(15.92, 16.86, 0, 2.2, evidence=MEASURED)]
    side(mesh, lod, 1, OUT_W, MOUTH + .4, OUT_S, OUT_S - IN_Z, INNER, HIGH, LOW, STONE, 2.95, (), small, beams=7, lining=PLASTER)
    side(mesh, lod, -1, OUT_W, MOUTH + .4, OUT_N, OUT_N - IN_Z, INNER, HIGH, LOW, STONE, 2.85, ways, small, beams=7, lining=PLASTER)


def sanctuary(mesh, lod):
    e, w = HYPOTHETICAL, .35
    arches = [hole(-APSE_R, APSE_R, 0, SPRING + APSE_R, APSE_R), *(hole(z - r, z + r, 0, 3.5 + r, r) for z, r in SIDE)]
    solid(mesh, west(MOUTH), -INNER, INNER, 0, NAVE, w, PLASTER, arches[:1], 2.9, e, lod=lod, cap=False)
    for (a, b), h in zip(((-OUT_N, -INNER), (INNER, OUT_S)), arches[1:]):
        solid(mesh, west(MOUTH), a, b, 0, EAST_BLOCK, w, PLASTER, [h], 2.8, e, lod=lod, cap=False)
    gable_end(mesh, MOUTH + .4, 1, 0, INNER, NAVE, RIDGE - .05, .4, STONE, e)
    solid(mesh, east(MOUTH + .4), -INNER, INNER, EAST_BLOCK, NAVE, .04, STONE, (), None, e, lod=lod, cap=False, inside=False)
    apse(mesh, MOUTH + w, 0, APSE_R, .3, 0, 0, SPRING, lod, PLASTER, PLASTER, 2.9, rest=e, shell=False)
    for z, r in SIDE:
        apse(mesh, MOUTH + w, z, r, .3, 0, 0, 3.5, lod, PLASTER, PLASTER, 2.4, rest=e, shell=False)
    # One block of masonry holds the three apses.
    solid(mesh, east(OUT_E), -OUT_N, OUT_S, 0, EAST_BLOCK, .6, STONE, (), 3.4, e, lod=lod, courses=.5)
    for face in (south(OUT_S), north(-OUT_N)):
        solid(mesh, face, MOUTH + .4, OUT_E, 0, EAST_BLOCK, .6, STONE, (), 2.95, e, lod=lod, courses=.5)
    for i in range(6):
        a, b = -OUT_N + (OUT_N + OUT_S) * i / 6, -OUT_N + (OUT_N + OUT_S) * (i + 1) / 6
        box(mesh, MOUTH + .3, OUT_E - .5, EAST_BLOCK - .6, EAST_BLOCK - .4, a, b, STONE, e)
    # Raised floor with three steps, and its two wings in the aisles.
    n0, s0 = ROW_N + .3, ROW_S - .3
    for (x, y), end in zip(STEPS, (17.60, 17.87, MOUTH + w + .02)):
        for i in range(4):
            box(mesh, x, end, 0, y, n0 + (s0 - n0) * i / 4, n0 + (s0 - n0) * (i + 1) / 4, MARBLE, MEASURED)
    box(mesh, 18.3, 22.0, 0, BEMA, -4.55, n0, MARBLE, MEASURED)
    box(mesh, 18.0, 22.0, 0, BEMA, s0, 4.45, MARBLE, MEASURED)
    # Steps and seats for the clergy: the south half was found, the north half is its mirror image.
    n = (24, 12)[lod]
    c, back = MOUTH + w, APSE_R
    a = np.linspace(-np.pi / 2, np.pi / 2, n + 1)
    at = lambda q, t, y: (c + q * np.cos(t), y, q * np.sin(t))
    for p, q in zip(a, a[1:]):
        known = MEASURED if (p + q) / 2 > 0 else INFERRED
        for r0, r1, y0, y1 in ((1.10, 1.37, BEMA, 1.32), (1.37, back, 1.32, 1.59)):
            mesh.quad(at(r0, p, y0), at(r0, p, y1), at(r0, q, y1), at(r0, q, y0), SEAT, known)
            mesh.quad(at(r0, p, y1), at(r1, p, y1), at(r1, q, y1), at(r0, q, y1), SEAT, known)
    for x, y, half in ((22.7, .85, 1.9), (23.35, 1.03, 1.08)):
        for lo, hi, known in ((-half, 0, INFERRED), (0, half, MEASURED)):
            box(mesh, x, c + .55, BEMA, y, lo, hi, MARBLE2, known)
    box(mesh, c + 1.75, c + back - .05, 1.59, 1.98, -.42, .42, SEAT, e)
    box(mesh, c + 2.35, c + back - .02, 1.98, 2.75, -.42, .42, SEAT, e)
    table(mesh, 20.9, 0, BEMA, MARBLE, lod)
    x = 17.98
    screen(mesh, (((x, n0 + .1), (x, -.75)), ((x, .75), (x, s0 - .1)), ((x, n0 + .1), (22.0, n0 + .1)), ((x, s0 - .1), (22.0, s0 - .1))), BEMA, .95, MARBLE, INFERRED, lod)
    pulpit(mesh, 16.37, -3.05, lod)


def pulpit(mesh, x, z, lod):
    """Six-sided stand for reading, on small columns."""
    ring = lambda r: [(x + r * math.cos(math.pi / 3 * k), z + r * math.sin(math.pi / 3 * k)) for k in range(6)]
    for r, y0, y1 in ((.72, 0, .22), (.72, 1.95, 2.15)):
        p = ring(r)
        for (ax, az), (bx, bz) in zip(p, p[1:] + p[:1]):
            mesh.quad((bx, y0, bz), (ax, y0, az), (ax, y1, az), (bx, y1, bz), MARBLE, INFERRED)
            mesh.triangle((ax, y1, az), (x, y1, z), (bx, y1, bz), MARBLE, INFERRED)
            mesh.triangle((bx, y0, bz), (x, y0, z), (ax, y0, az), MARBLE, INFERRED)
    for ax, az in ring(.55):
        mesh.lathe(ax, az, [(.22, .1), (.3, .1), (.34, .07), (1.8, .065), (1.86, .1), (1.95, .1)], MARBLE, INFERRED, (10, 6)[lod])
    p, q = ring(.68), ring(.60)
    for i in range(6):
        if i in (0, 5):                                 # open towards the bridge from the raised floor
            continue
        (ax, az), (bx, bz), (cx, cz), (dx, dz) = p[i], p[(i + 1) % 6], q[i], q[(i + 1) % 6]
        mesh.quad((bx, 2.15, bz), (ax, 2.15, az), (ax, 3.15, az), (bx, 3.15, bz), MARBLE, INFERRED)
        mesh.quad((cx, 2.15, cz), (dx, 2.15, dz), (dx, 3.15, dz), (cx, 3.15, cz), MARBLE, INFERRED)
        mesh.quad((ax, 3.15, az), (cx, 3.15, cz), (dx, 3.15, dz), (bx, 3.15, bz), MARBLE, INFERRED)


def floors(mesh, lod):
    for i in range(6):
        floor(mesh, OUT_W + (MOUTH + 1 - OUT_W) * i / 6, OUT_W + (MOUTH + 1 - OUT_W) * (i + 1) / 6, -OUT_N + .1, OUT_S - .1, 0, MARBLE2, MEASURED)
    for z0, z1 in ((-IN_Z + .1, ROW_N - .4), (ROW_S + .4, IN_Z - .1)):
        for x0, x1, n in ((.25, 9.0, 10), (9.1, 18.0, 10), (22.1, 23.1, 1)):
            carpet(mesh, x0, x1, z0, z1, .002, MOSAIC, n if not lod else max(1, n // 2), 3 if not lod else 2, INFERRED, border=.32)
    if lod:
        return
    for i, x in enumerate(np.arange(.1, 17.0, .95)):    # size of the slabs is an example
        for j, z in enumerate(np.arange(-3.4, 3.2, .74)):
            if (i + j) % 2:
                floor(mesh, x, x + .93, z, z + .72, .005, MARBLE, INFERRED)


def build(lod):
    mesh = Mesh()
    halls(mesh, lod)
    sanctuary(mesh, lod)
    floors(mesh, lod)
    footing(mesh, ((south(OUT_S), OUT_W, OUT_E), (east(OUT_E), -OUT_N, OUT_S), (north(-OUT_N), OUT_W, OUT_E), (west(OUT_W), -OUT_N, OUT_S)), STONE)
    ground(mesh, (OUT_W, OUT_E, -OUT_N, OUT_S), (-24, 46, -30, 30), -.05, GROUND)
    place(mesh, (0, 0, 0), 90)
    return finish(mesh, lod, ROUGHNESS, limit=(2.2, 4.5), light=240)


def check(v, n, c, f):
    assert abs(v[c[:, 3] >= HYPOTHETICAL][:, 1].max() - RIDGE) < .2
    real = v[c[:, 3] == MEASURED]
    for z, xs in ((ROW_N, NORTH_ROW), (ROW_S, SOUTH_ROW)):
        for x in xs[1:5]:
            near = real[(np.hypot(real[:, 0] - z, real[:, 2] + x) < R * 1.1) & (real[:, 1] > .45)]
            assert abs((near[:, 0].max() + near[:, 0].min()) / 2 - z) < .04, (x, z)


if __name__ == '__main__':
    save(OUT, build, check, 'Byzantine church, Petra', Path(__file__).name)
