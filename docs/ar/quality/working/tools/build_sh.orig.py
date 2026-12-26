"""Build assets/ar/maan-shobak-reception-hall/model.glb: the Ayyubid reception hall in Shobak Castle.

Plan: R. M. Brown 2016, fig. 2, with its scale bar. Heights: measured from photographs by solving the camera on the plan
(xorge, CC BY-SA 2.0, checked in Brown 2016, figs 3 and 6) and the survey picture in Drap et al. 2017 (CC BY 4.0); 5 to 10 percent uncertain.
Numbers and sources: docs/ar/research/maan-shobak-ayyubid-palace-hall.md
Usage: python tools/ar/build_maan_shobak_reception_hall.py
"""
from pathlib import Path

import numpy as np

from church import HYPOTHETICAL, INFERRED, JOINTS, MEASURED, Mesh, box, east, finish, hole, north, place, save, solid, south, west
from qaa import hall, leaves, paving, stones

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'maan-shobak-reception-hall'

# Plan frame: 0 is the middle of the court, +X north-east, +Z south-east (the entrance). The visitor looks south-east.
HALF, LONG = 3.375, 3.3
CENTRE, SIDES = (-.95, .95), ((-3.15, -2.15), (2.15, 3.05))
FRONT, SPRING, CROWN = 1.1, 4.05, 4.8
SIDE_SPRING, SIDE_TOP = 1.9, 2.35
HALL = (3.1, 5.5)                       # half width and length of the entrance hall
INNER, INNER_SIDES, INNER_THICK = (-.7, .7), ((-2.85, -1.95), (1.93, 2.87)), 1.0
INNER_SPRING, INNER_TOP, INNER_SIDE_SPRING, INNER_SIDE_TOP = 3.05, 3.7, 2.0, 2.55
VESTIBULE = 2.3
OUTER, OUTER_SIDES, OUTER_SPRING, OUTER_TOP = (-.58, .58), ((-2.89, -1.93), (1.88, 2.82)), 2.55, 3.15
NICHES = {1: (-1.1, 1.3), -1: (-1.25, 1.15)}
NICHE_DEEP, NICHE_SPRING, NICHE_TOP = 2.2, 4.1, 4.85
DOORS = ((-2.78, -1.81), (1.92, 2.89))
DOOR_TOP = 2.2
IWAN = (3.225, 1.18, 6.78)              # half width, thickness of its front, depth from the court
# --- Guesses ---
WALL_TOP, INNER_WALL, IWAN_SPRING, IWAN_TOP = 7.2, 6.2, 3.7, 6.7

STONE, ARCH, FLOOR, WOOD, IRON, ROOF = (222, 188, 134), (230, 198, 146), (204, 186, 152), (122, 86, 56), (84, 58, 38), (200, 180, 146)
JOINTS[STONE] = (176, 142, 94)
JOINTS[ARCH] = (170, 136, 90)
ROUGHNESS = {STONE: .8, ARCH: .78, FLOOR: .9, WOOD: .72, IRON: .78, ROOF: .95, JOINTS[STONE]: .9, JOINTS[ARCH]: .9}


def triple(mesh, face, half, centre, sides, spring, crown, side_spring, side_top, thick, top, stands, rest, lod, band=True):
    """Wall with a high arch between two low ones, as on three of the four sides."""
    middle = hole(*centre, 0, crown, crown - spring, shape='flat')
    low = [hole(a, b, 0, side_top, side_top - side_spring, shape='flat') for a, b in sides]
    solid(mesh, face, -half, half, 0, top, thick, STONE, [middle, *low], stands, rest, lod=lod, courses=.42)
    e = MEASURED if stands and not isinstance(stands, tuple) and stands > crown else rest
    stones(mesh, face, middle, .36, 8, ARCH, e)
    for h in low:
        stones(mesh, face, h, .3, 6, ARCH, e if stands else rest)
    if band:                                        # fine groove round the piers where the low arches begin
        for a, b in ((sides[0][1], centre[0]), (centre[1], sides[1][0])):
            face.box(mesh, a, b, side_spring - .035, side_spring + .035, 0, .006, JOINTS[STONE], e)
    return middle, low


def build(lod):
    mesh = Mesh()
    # Front of the entrance hall: the best preserved part.
    triple(mesh, north(LONG), HALF, CENTRE, SIDES, SPRING, CROWN, SIDE_SPRING, SIDE_TOP, FRONT, WALL_TOP, 7.0, INFERRED, lod)
    z0, z1 = LONG + FRONT, LONG + FRONT + HALL[1]
    for s, f in ((1, west(HALL[0])), (-1, east(-HALL[0]))):
        ways = [hole(z0 + 2.2, z0 + 3.16, 0, 2.2, .35, shape='flat', evidence=INFERRED)]
        solid(mesh, f, z0, z1, 0, INNER_WALL, .9, STONE, ways, 5.0, INFERRED, lod=lod, inside=False, courses=.42)
        f.quad(mesh, ((ways[0]['a'], 0, -.7), (ways[0]['b'], 0, -.7), (ways[0]['b'], 2.2, -.7), (ways[0]['a'], 2.2, -.7)), IRON if s < 0 else STONE, INFERRED)
    triple(mesh, north(z1), HALL[0], INNER, INNER_SIDES, INNER_SPRING, INNER_TOP, INNER_SIDE_SPRING, INNER_SIDE_TOP, INNER_THICK, INNER_WALL, 5.3, INFERRED, lod)
    z2, z3 = z1 + INNER_THICK, z1 + INNER_THICK + VESTIBULE
    for f in (west(HALL[0]), east(-HALL[0])):
        solid(mesh, f, z2, z3, 0, 5.2, .9, STONE, (), 3.6, INFERRED, lod=lod, inside=False, courses=.42)
    middle, low = triple(mesh, north(z3), HALL[0], OUTER, OUTER_SIDES, OUTER_SPRING, OUTER_TOP, 1.75, 2.15, 1.2, 5.2, 3.6, INFERRED, lod, False)
    leaves(mesh, north(z3), middle, WOOD, IRON, 1.2)
    for h in low:
        leaves(mesh, north(z3), h, WOOD, IRON, 1.2)
    paving(mesh, -HALL[0], HALL[0], z0, z3 + 1.2, .012, FLOOR, INFERRED)
    paving(mesh, -HALF, HALF, LONG, z0, .012, FLOOR, INFERRED)
    for s in (-1, 1):
        box(mesh, s * HALL[0], s * (HALL[0] + .9), 0, INNER_WALL, z1, z2, STONE, INFERRED)
        box(mesh, s * HALL[0], s * (HALL[0] + .9), 0, 5.2, z3, z3 + 1.2, STONE, INFERRED)
    # Sides of the court with the vaulted niches. Only the north-east one is known from photographs.
    for s, face in ((1, west(HALF)), (-1, east(-HALF))):
        a, b = NICHES[s]
        arch = hole(a, b, 0, NICHE_TOP, NICHE_TOP - NICHE_SPRING, shape='flat')
        ways = [hole(p, q, 0, DOOR_TOP, .35, shape='flat') for p, q in DOORS]
        stands = 6.9 if s > 0 else 1.0
        # The south-west wall is seen in photographs only beside the entrance front, where it still stands at least 5 metres high.
        solid(mesh, face, -LONG, LONG, 0, WALL_TOP, 1.0, STONE, [arch, *ways], stands if s > 0 else ((-LONG, 1.0), (2.65, 1.0), (2.7, 5.0), (LONG, 5.0)), INFERRED, lod=lod, courses=.42)
        e = MEASURED if s > 0 else INFERRED
        stones(mesh, face, arch, .34, 9, ARCH, e)
        hall(mesh, face, a, b, NICHE_SPRING, NICHE_TOP, 1.0, NICHE_DEEP, 'flat', lod, STONE, stands, INFERRED, courses=.42, roof=e)
        paving(mesh, *sorted((s * HALF, s * (HALF + NICHE_DEEP))), a, b, .012, FLOOR, INFERRED)
        for h, (p, q) in zip(ways, DOORS):
            stones(mesh, face, h, .28, 6, ARCH, e)
            leaves(mesh, face, h, WOOD, IRON, .5)
            paving(mesh, *sorted((s * HALF, s * (HALF + 1.0))), p, q, .012, FLOOR, INFERRED)
    paving(mesh, -HALF, HALF, -LONG, LONG, .012, FLOOR, HYPOTHETICAL)
    # Hall of the ruler: its front repeats the opposite one; depth and vault are guesses.
    half, thick, deep = IWAN
    face = south(-LONG)
    triple(mesh, face, HALF, CENTRE, SIDES, SPRING, CROWN, SIDE_SPRING, SIDE_TOP, thick, WALL_TOP, 2.4, INFERRED, lod)
    hall(mesh, face, -half, half, IWAN_SPRING, IWAN_TOP, thick, deep, 'oval', lod, STONE, None, HYPOTHETICAL, courses=.42, roof=HYPOTHETICAL)
    paving(mesh, -half, half, -LONG - deep, -LONG, .012, FLOOR, HYPOTHETICAL)
    for sx in (-1, 1):
        for a, b in ((LONG, LONG + FRONT), (-LONG - thick, -LONG)):
            box(mesh, sx * HALF, sx * (HALF + 1.0), 0, WALL_TOP, a, b, STONE, HYPOTHETICAL)
    # Roof over the rooms beside and behind, seen only from above.
    x0, x1, back = -HALF - 2.7, HALF + 2.7, -LONG - deep - .5
    paving(mesh, -HALF, HALF, back, -LONG - thick, WALL_TOP - .02, ROOF, HYPOTHETICAL)
    paving(mesh, x0, -HALF - 1, -LONG - thick, LONG + FRONT, WALL_TOP - .02, ROOF, HYPOTHETICAL)
    paving(mesh, HALF + 1, x1, -LONG - thick, LONG + FRONT, WALL_TOP - .02, ROOF, HYPOTHETICAL)
    for f, a, b in ((east(x1), -LONG - thick, LONG + FRONT), (west(x0), -LONG - thick, LONG + FRONT), (north(back), -HALF, HALF), (east(HALF), back, -LONG - thick), (west(-HALF), back, -LONG - thick)):
        solid(mesh, f, a, b, 0, WALL_TOP, .4, STONE, (), None, HYPOTHETICAL, lod=1, inside=False)
    for f, a, b in ((north(-LONG - thick), x0, -HALF), (north(-LONG - thick), HALF, x1), (south(LONG + FRONT), x0, -HALL[0] - .9), (south(LONG + FRONT), HALL[0] + .9, x1)):
        solid(mesh, f, a, b, 0, WALL_TOP, .4, STONE, (), None, HYPOTHETICAL, lod=1, inside=False)
    for f, high in ((east(HALL[0] + .9), INNER_WALL), (west(-HALL[0] - .9), INNER_WALL)):
        solid(mesh, f, z0, z3 + 1.2, 0, 5.2, .02, STONE, (), None, HYPOTHETICAL, lod=1, inside=False)
        solid(mesh, f, z0, z2, 5.2, high, .02, STONE, (), None, HYPOTHETICAL, lod=1, inside=False)
    place(mesh, (0, 0, 0), 180)
    return finish(mesh, lod, ROUGHNESS, limit=(1.0, 2.8), light=210)


def check(v, n, c, f):
    real = v[c[:, 3] == MEASURED]
    for x, z in ((-.95, -3.3), (.95, -3.3), (-3.375, 1.1), (-3.375, -1.3)):
        assert (np.hypot(real[:, 0] - x, real[:, 2] - z) < .01).any(), (x, z)


if __name__ == '__main__':
    save(OUT, build, check, 'Reception hall in Shobak Castle', Path(__file__).name)
