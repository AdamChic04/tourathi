"""Known good and bad small cases for mesh_check.py"""
import sys, os
import numpy as np
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'base', 'tools', 'ar')]
sys.dont_write_bytecode = True
import mesh_check as M
from build_great_temple import Mesh, subdivide
A, B = (200, 180, 150), (150, 60, 50)
view = [((3, 2, 9), (0, 1, 0), 60), ((-3, 2, 9), (0, 1, 0), 60)]; orbit = [((9, 6, 3), (0, 1, 0), 50), ((-9, 5, -4), (0, 1, 0), 50)]


def run(build, cut=1.2):
    m = Mesh(); build(m); v, n, c, f = (np.concatenate(a) for a in (m.v, m.n, m.c, m.f)); v, n, c, f = subdivide(v, n, c, f, cut)
    return M.check_mesh(v.astype('f4').astype(float), n, c.astype('u1'), f, view, orbit)


def base(m): m.box((-2, 0, -1), (2, 2, 1), A, 255)
def flick(m, gap):
    base(m); y = 1.0; m.quad((-1, .5, y + gap), (1, .5, y + gap), (1, 1.5, y + gap), (-1, 1.5, y + gap), B, 255)
def floating(m, gap): base(m); m.box((-.3, 2 + gap, -.3), (.3, 2.5 + gap, .3), B, 170)
def hole(m):
    m.quad((-2, 0, 1), (2, 0, 1), (2, 2, 1), (-2, 2, 1), A, 255); m.quad((2, 0, 1), (2, 0, -1), (2, 2, -1), (2, 2, 1), A, 255); m.quad((-2, 2, 1), (2, 2, 1), (2, 2, -1), (-2, 2, -1), A, 255)
def flipped(m): base(m); p = [(-1, .5, 1.02), (1, .5, 1.02), (1, 1.5, 1.02), (-1, 1.5, 1.02)]; m.add(p, np.tile((0, 0, 1), (4, 1)), [(0, 2, 1), (0, 3, 2)], B, 255)
def crossing(m): base(m); m.box((-.1, .9, -3), (.1, 1.1, 3), B, 170)
def twice(m): base(m); base(m)

r = {k: run(f) for k, f in dict(good=base, fl0=lambda m: flick(m, 0), fl1=lambda m: flick(m, .0008), fl4=lambda m: flick(m, .004), fl_1=lambda m: flick(m, .02), air=lambda m: floating(m, .1), rest=lambda m: floating(m, 0), rest5=lambda m: floating(m, .005), hole=hole, flipped=flipped, crossing=crossing, twice=twice).items()}
def show(k): x = r[k]; return (k, 'flick', x['visitor']['flickerShare'], 'cop', x['coplanar']['otherColour_m2'], 'same', x['coplanar']['same_m2'], 'back', x['visitor']['backShare'], x['orbit']['backShare'], 'open', x['openEdges_m'], x['openEdgesSeen_m'], 'loose', x['loosePieces'], 'wind', x['againstWinding'], 'dup', x['duplicateTriangles'], 'unseen', x['neverSeenAnywhereShare'])
for k in r: print(*show(k))
g = r['good']; assert g['visitor']['flickerShare'] == 0 and g['visitor']['backShare'] == 0 and g['openEdges_m'] == 0 and g['loosePieces'] == 0 and g['duplicateTriangles'] == 0 and g['coplanar']['otherColour_m2'] == 0
assert r['fl0']['visitor']['flickerShare'] > .05 and abs(r['fl0']['coplanar']['otherColour_m2'] - 2) < .3 and r['fl1']['visitor']['flickerShare'] > .05
assert r['fl4']['visitor']['flickerShare'] == 0 and r['fl4']['coplanar']['otherColour_m2'] == 0 and r['fl_1']['visitor']['flickerShare'] == 0
assert r['air']['loosePieces'] == 1 and r['rest']['loosePieces'] == 0 and r['rest5']['loosePieces'] == 0 and r['crossing']['loosePieces'] == 0
assert r['hole']['openEdges_m'] > 5 and r['hole']['orbit']['backShare'] > .05 and r['flipped']['againstWinding'] >= 2 and r['flipped']['visitor']['backShare'] > .05 and r['twice']['duplicateTriangles'] > 20
# real modules: a wall with an arch made by solid() must be closed, and the same wall without its end faces open
from build_mafraq_umm_al_jimal_west_church import solid, hole as way, Face
F = Face((0, 0, 0), (1, 0, 0), (0, 0, 1))
def wall(m, ends): solid(m, F, -2, 2, 0, 3, .5, (103, 97, 90), [way(-.6, .6, 0, 2, .6)], ends=ends)
for ends in (True, False):
    x = run(lambda m: wall(m, ends)); print('solid wall, ends', ends, 'open', x['openEdges_m'], 'back', x['orbit']['backShare'], 'flick', x['visitor']['flickerShare'], 'loose', x['loosePieces']); assert (x['openEdges_m'] < .3) == ends
    # found with this test: the end faces of solid(ends=True) are inside out in the frozen copy, so back faces show from the side
print('checker agrees with the known cases')
