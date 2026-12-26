"""Build assets/ar/karak-castle-reception-hall/model.glb: the reception hall of the Ayyubid palace in Karak Castle.

Plan: R. M. Brown 2013, fig. 2, with its scale bar. Heights: estimated from photographs, about 10 percent uncertain.
Numbers and sources: docs/ar/research/karak-castle-palace-reception-hall.md
Usage: python tools/ar/build_karak_castle_reception_hall.py
"""
from pathlib import Path
import math

import numpy as np

from build_mafraq_umm_al_jimal_west_church import head, planks
from church import HYPOTHETICAL, INFERRED, JOINTS, MEASURED, Face, Mesh, around, box, east, finish, hole, north, save, solid, south, west
from qaa import hall, paving

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'ar' / 'karak-castle-reception-hall'

# 0 is the middle of the court on today's ground. +X east, +Z south. The visitor stands in the court and looks north.
HALF, LONG = 2.85, 3.0
PORTAL, SIDES = (-1.0, 1.1), ((-2.52, -1.55), (1.65, 2.62))
FRONT, PORTAL_TOP, STEP = .57, 4.15, .25
IWANS = {-1: (-2.5, 2.65, 4.92), 1: (-2.55, 2.65, 4.87)}     # left, right, depth from the court
NICHES = {1: (-1.12, 1.13, 2.1), -1: (-1.2, 1.1, 2.1)}        # east, west
NICHE_SPRING, NICHE_TOP = 4.0, 5.25
PASSAGES = ((-2.92, -1.74), (1.74, 2.92))
BLOCK = (-5.97, 7.15, -9.3, 8.5)
STANDS, STANDS_NORTH = 5.8, 6.2            # north front: measured from a photograph by solving its camera on the plan
# --- Guesses ---
SIDE_TOP, PASSAGE_TOP, WALL_TOP, VAULT_SPRING, VAULT_TOP = 2.15, 2.1, 6.4, 2.35, 5.0

COAT = .014                              # thickness of the plaster shell; the real one is not published
WEDGE = (200, 172, 126)
TONES = ((216, 186, 130), .20), ((204, 170, 124), .17), ((150, 134, 116), .05)      # single yellow, pink and dark grey stones, with their share of the wall
ROW = .22                                # height of the rows; the same number stands in the palette file
PLASTER, STONE, FLOOR, WOOD, IRON, ROOF = (232, 220, 196), (214, 184, 134), (206, 190, 160), (122, 86, 56), (84, 58, 38), (198, 180, 148)
JOINTS[STONE] = (164, 134, 92)
ROUGHNESS = {PLASTER: .82, STONE: .86, FLOOR: .9, WOOD: .72, IRON: .78, ROOF: .95, JOINTS[STONE]: .92, WEDGE: .86, **{color: .87 for color, _ in TONES}}


def shrink(h, t, move=0.0):
    """The same opening, narrower by the thickness of the plaster on each side."""
    return {**h, 'a': h['a'] + t + move, 'b': h['b'] - t + move, 'y1': h['y1'] - t, 'y0': h['y0'] + t if h['y0'] > .1 else h['y0'], 'evidence': INFERRED}


def arch_stones(mesh, face, h, wide, count, lod):
    """Small wedge stones round an arch, seen only when the plaster is hidden."""
    c, w = (h['a'] + h['b']) / 2, (h['b'] - h['a']) / 2
    n = count * (3, 1)[lod]
    line = np.array([(u, head(h, u)) for u in (c - w * math.cos(math.pi * i / n) for i in range(n + 1))])
    way = np.gradient(line, axis=0)
    out = np.stack([-way[:, 1], way[:, 0]], 1)
    out /= np.linalg.norm(out, axis=1, keepdims=True)
    step = n // count
    for k in range(count):
        for i in range(k * step, (k + 1) * step):
            p, q = line[i], line[i + 1]
            d = (q - p) / np.linalg.norm(q - p) * .008
            p, q = p + d * (i == k * step), q - d * (i == (k + 1) * step - 1)
            face.quad(mesh, ((*p, .007), (*q, .007), (*(q + out[i + 1] * wide), .007), (*(p + out[i] * wide), .007)), WEDGE, INFERRED)


def mixed_stones(mesh, face, u0, u1, top, holes, seed):
    """Single stones of another colour on a standing wall. How many of each colour is counted in a photograph; which stone has which colour is not."""
    luck = np.random.default_rng(seed)
    for k in range(int((top - .05) / ROW)):
        u = u0 + luck.uniform(0, .3)
        while u < u1 - .12:
            v, pick = min(u + luck.uniform(.2, .48), u1), luck.random()
            y0, y1 = ROW * k + .007, ROW * (k + 1) - .007
            free = not any(h['a'] - .33 < v and u < h['b'] + .33 and y0 < h['y1'] + .33 and y1 > h['y0'] - .02 for h in holes)
            for color, share in TONES:
                if free and 0 <= pick < share:
                    face.quad(mesh, ((u, y0, .004), (v, y0, .004), (v, y1, .004), (u, y1, .004)), color, MEASURED)
                pick -= share
            u = v + .014


def hull(mesh, face, a, b, spring, crown, front, deep, shape, lod):
    """Back of the standing side walls and vault, half a metre and about a third of a metre thick. The real thickness of the vault is not
    published; without a back the sun shines through its edges and one looks through the inner doors when guesses are hidden."""
    c, w, n = (a + b) / 2, (b - a) / 2, (12, 6)[lod]
    h = dict(a=a, b=b, y0=0, y1=crown, rise=crown - spring, shape=shape)
    us = [c - w * math.cos(math.pi * i / n) for i in range(n + 1)]
    line = [(a - .5, 0), *((c + (u - c) * (w + .5) / w, spring + (head(h, u) - spring) * (1 + .35 / (crown - spring))) for u in us), (b + .5, 0)]
    near, far = .004 - front, -deep - (.5 if deep > 3 else .1)
    for (u0, y0), (u1, y1) in zip(line, line[1:]):
        face.quad(mesh, ((u0, y0, near), (u1, y1, near), (u1, y1, far), (u0, y0, far)), STONE, MEASURED)
        if u1 - u0 > 1e-6 and deep > 3:             # back wall
            face.quad(mesh, ((u1, 0, far), (u0, 0, far), (u0, y0, far), (u1, y1, far)), STONE, MEASURED)
    if deep < 3:                                    # the tall niche in the east has a door in its back wall: only the edge round it is closed
        inner = [(a, 0), *zip(us, (head(h, u) for u in us)), (b, 0)]
        for (u0, y0), (u1, y1), (p1, q1), (p0, q0) in zip(line, line[1:], inner[1:], inner):
            face.quad(mesh, ((u1, y1, far), (u0, y0, far), (p0, q0, far), (p1, q1, far)), STONE, MEASURED)


def walls(mesh, lod, t):
    """All walls and vaults. t 0: the stone that still stands. t > 0: the lost plaster, as a thin shell of that thickness in front of it."""
    color, sure, roof = (PLASTER, INFERRED, INFERRED) if t else (STONE, MEASURED, MEASURED)      # the vaults still stand; their height is an estimate, like all heights
    near = lambda face: Face(face.o + face.n * t, face.a, face.n)
    cut = lambda holes, move=0.0: [shrink(h, t, move) for h in holes] if t else list(holes)
    top = WALL_TOP + .004 * bool(t)

    def room(face, a, b, spring, crown, thick, deep, shape, stands, holes=(), sides=((), ())):
        """hall() of qaa.py; its measured parts become inferred in the plaster."""
        back = hall(mesh, near(face), a + t, b - t, spring, crown - t, thick + 2 * t, deep, shape, lod, color, None if t else stands, INFERRED, cut(holes),
                    roof=roof, side_holes=[cut(w, -t) for w in sides])
        if not t:
            hull(mesh, face, a, b, spring, crown, thick, deep, shape, lod)
        if deep > 3 and not t:                      # outside of the vaulted hall
            # Flat top and outer sides: nobody has published them.
            p, q, y, near_, far = a - .52, b + .52, crown + .37, .004 - thick, -deep - .52
            face.quad(mesh, ((p, y, near_), (q, y, near_), (q, y, far), (p, y, far)), color, INFERRED)
            face.quad(mesh, ((q, 0, near_), (q, 0, far), (q, y, far), (q, y, near_)), color, INFERRED)
            face.quad(mesh, ((p, 0, far), (p, 0, near_), (p, y, near_), (p, y, far)), color, INFERRED)
            face.quad(mesh, ((q, 0, far), (p, 0, far), (p, y, far), (q, y, far)), color, INFERRED)
        # Closes the hairline between vault and back wall.
        h, c, w = dict(a=a, b=b, y0=0, y1=crown, rise=crown - spring, shape=shape), (a + b) / 2, (b - a) / 2
        us = [c - w * math.cos(math.pi * i / 12) for i in range(13)]
        line = [(c + (u - c) * (w + .1) / w, max(2.45, head(h, u) + .1)) for u in us]
        for (u0, y0), (u1, y1) in zip(line, line[1:]):
            back.quad(mesh, ((u0, 2.3, -.004), (u1, 2.3, -.004), (u1, y1, -.004), (u0, y0, -.004)), color, sure)
        return back

    for s, face in ((-1, south(-LONG)), (1, north(LONG))):
        portal = hole(*PORTAL, 0, PORTAL_TOP, .33, shape='flat')
        doors = [hole(a, b, 0, SIDE_TOP, evidence=MEASURED) for a, b in SIDES]
        solid(mesh, near(face), -HALF, HALF, 0, top, FRONT + 2 * t, color, cut([portal, *doors]), STANDS_NORTH if s < 0 else STANDS, HYPOTHETICAL, lod=lod, sure=sure)
        a, b, deep = IWANS[s]
        gates = [around(2.1, .95, 0, 1.95, evidence=MEASURED)]
        niche = [around(.05, .9, .9, 2.3, rise=.45, evidence=MEASURED)] if s < 0 else []
        back = room(face, a, b, VAULT_SPRING, VAULT_TOP, FRONT, deep, 'pointed', VAULT_TOP + .1, niche, (gates, gates))
        for h in niche:
            back.quad(mesh, ((h['a'], h['y0'], -.48), (h['b'], h['y0'], -.48), (h['b'], h['y1'], -.48), (h['a'], h['y1'], -.48)), color, sure)
        for u0, u1 in ((a - .2, a + t), (b - t, b + .2)):       # the doors are a hand wider than the hall behind them
            near(face).quad(mesh, ((u0, 0, -FRONT - t - .002), (u1, 0, -FRONT - t - .002), (u1, SIDE_TOP + .1, -FRONT - t - .002), (u0, SIDE_TOP + .1, -FRONT - t - .002)), color, sure)
        if not t:
            arch_stones(mesh, face, portal, .30, 17, lod)
            if not lod:
                mixed_stones(mesh, face, -HALF, HALF, STANDS_NORTH if s < 0 else STANDS, [portal, *doors], 5 + s)
    for s, face in ((1, west(HALF)), (-1, east(-HALF))):
        a, b, deep = NICHES[s]
        arch = hole(a, b, 0, NICHE_TOP, NICHE_TOP - NICHE_SPRING, shape='pointed')
        ways = [hole(p, q, 0, PASSAGE_TOP, evidence=MEASURED) for p, q in PASSAGES]
        solid(mesh, near(face), -LONG, LONG, 0, top, .6 + 2 * t, color, cut([arch, *ways]), STANDS, HYPOTHETICAL, lod=lod, sure=sure)
        small = [around(.05, .9, .0, 1.95, evidence=MEASURED)] if s > 0 else []
        back = room(face, a, b, NICHE_SPRING, NICHE_TOP, .6, deep, 'pointed', 5.3, small)
        for h in small:
            back.quad(mesh, ((h['a'], 0, -.48), (h['b'], 0, -.48), (h['b'], h['y1'], -.48), (h['a'], h['y1'], -.48)), color, INFERRED)
        for p, q in PASSAGES:
            hall(mesh, near(face), p + t, q - t, 2.4 - t, 2.4 - t, .6 + 2 * t, 2.2, 'flat', lod, color, None if t else 1.75, INFERRED)
            m0, m1 = sorted((s * (HALF + .6), s * (HALF + 2.2)))
            mesh.quad((m0, 2.4 - t, p), (m1, 2.4 - t, p), (m1, 2.4 - t, q), (m0, 2.4 - t, q), color, INFERRED)
        if not t:
            arch_stones(mesh, face, arch, .28, 21, lod)
            if not lod:
                mixed_stones(mesh, face, -LONG, LONG, STANDS, [arch, *ways], 9 + s)


def build(lod):
    mesh = Mesh()
    walls(mesh, lod, 0)
    walls(mesh, lod, COAT)
    for s, face in ((-1, south(-LONG)), (1, north(LONG))):
        a, b, deep = IWANS[s]
        low, high = sorted((s * (LONG + FRONT), s * (LONG + deep)))
        for d in SIDES:
            planks(mesh, face, hole(d[0] + COAT, d[1] - COAT, .012, SIDE_TOP - COAT), FRONT, WOOD, IRON, HYPOTHETICAL, lod)
            paving(mesh, *d, *sorted((s * LONG, s * (LONG + FRONT))), .012, FLOOR, INFERRED)
        for x, f in ((a, east(a - .45)), (b, west(b + .45))):                 # dark rooms behind the inner doors
            z = s * (LONG + deep) + (2.1 if s < 0 else -2.1)
            f.quad(mesh, ((z - .6, 0, 0), (z + .6, 0, 0), (z + .6, 2.1, 0), (z - .6, 2.1, 0)), IRON, INFERRED)
        paving(mesh, a, b, low, high, STEP, FLOOR, INFERRED)
        # Two steps, both inside the doorway (Brown 2013, fig. 7). In the north the edge of the upper one is seen .3 m behind the front;
        # the lower one is worn down. In the south both lie under soil today.
        for k, high in enumerate((.11, STEP)):
            z0, z1 = sorted((s * (LONG + (.02, .3)[k]), s * (LONG + FRONT)))
            box(mesh, *PORTAL, .002, high, z0, z1, WEDGE, MEASURED if s < 0 and k else INFERRED)
    for s in (1, -1):
        a, b, deep = NICHES[s]
        paving(mesh, *sorted((s * HALF, s * (HALF + deep))), a, b, .012, FLOOR, INFERRED)
        if s > 0:
            paving(mesh, HALF + deep, HALF + deep + .5, -.4, .5, .012, FLOOR, INFERRED)
        for p, q in PASSAGES:
            paving(mesh, *sorted((s * HALF, s * (HALF + 2.2))), p, q, .012, FLOOR, INFERRED)
    # Low rim where a fountain may have been: Brown (2016, p. 552) calls one likely; nothing of it was found.
    r = .62
    for x0, x1, z0, z1 in ((-r, r, -r, -r + .14), (-r, r, r - .14, r), (-r, -r + .14, -r + .14, r - .14), (r - .14, r, -r + .14, r - .14)):
        box(mesh, x0, x1, .01, .13, z0, z1, STONE, HYPOTHETICAL)
    paving(mesh, -HALF, HALF, -LONG, LONG, .012, FLOOR, INFERRED)
    # Outside: roof of the block and its outer walls, only to close the picture in the 3D viewer.
    for sx in (-1, 1):
        for sz in (-1, 1):
            box(mesh, sx * HALF, sx * (HALF + .6), 2.4, WALL_TOP, sz * LONG, sz * (LONG + .57), STONE, HYPOTHETICAL)
    x0, x1, z0, z1 = BLOCK
    for a, b, c, d in ((x0, x1, z0, -LONG - .57), (x0, x1, LONG + .57, z1), (x0, -HALF - .6, -LONG - .57, LONG + .57), (HALF + .6, x1, -LONG - .57, LONG + .57)):
        paving(mesh, a, b, c, d, WALL_TOP - .02, ROOF, HYPOTHETICAL)
    for f, a, b in ((south(z1), x0, x1), (north(z0), x0, x1), (east(x1), z0, z1), (west(x0), z0, z1)):
        solid(mesh, f, a, b, 0, WALL_TOP, .5, STONE, (), None, HYPOTHETICAL, lod=1, inside=False)
    return finish(mesh, lod, ROUGHNESS, limit=(.8, 2.4), light=210)


def check(v, n, c, f):
    real = v[c[:, 3] == MEASURED]
    for x, z in ((-1.0, -3), (1.1, -3), (2.85, -1.12), (2.85, 1.13), (-2.85, -1.2), (-1.0, 3)):
        assert (np.hypot(real[:, 0] - x, real[:, 2] - z) < .01).any(), (x, z)


if __name__ == '__main__':
    save(OUT, build, check, 'Reception hall in Karak Castle', Path(__file__).name)
