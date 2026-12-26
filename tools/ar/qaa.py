"""Shared parts of the two Ayyubid reception halls (Karak, Shobak): fronts with three arches, vaulted halls and wall niches."""
import math

import numpy as np

from build_mafraq_umm_al_jimal_west_church import head
from church import HYPOTHETICAL, INFERRED, JOINTS, MEASURED, floor, grid, solid


def stones(mesh, face, h, wide, count, color, evidence, proud=.015):
    """Ring of wedge-shaped stones round the arch of an opening."""
    c, w = (h['a'] + h['b']) / 2, (h['b'] - h['a']) / 2
    n = count * 2
    us = [c - w * math.cos(math.pi * i / n) for i in range(n + 1)]
    line = np.array([(u, head(h, u)) for u in us])
    way = np.gradient(line, axis=0)
    out = np.stack([-way[:, 1], way[:, 0]], 1)
    out /= np.linalg.norm(out, axis=1, keepdims=True)
    far = line + out * wide
    for i in range(n):
        a, b, p, q = line[i], line[i + 1], far[i + 1], far[i]
        face.quad(mesh, ((*a, proud), (*b, proud), (*p, proud), (*q, proud)), color, evidence)
        face.quad(mesh, ((*q, proud), (*p, proud), (*p, 0), (*q, 0)), color, evidence)
        if i % 2 == 0:
            d = (b - a) / np.linalg.norm(b - a) * .009
            face.quad(mesh, ((*(a - d), proud + .004), (*(a + d), proud + .004), (*(q + d), proud + .004), (*(q - d), proud + .004)), JOINTS[color], evidence)


def vault(mesh, face, a, b, spring, crown, deep, shape, lod, color, evidence, start=0.0):
    """Barrel vault that runs from the face into the wall, seen from below."""
    h = dict(a=a, b=b, y0=0, y1=crown, rise=crown - spring, shape=shape)
    n, m = (18, 8)[lod], max(1, round(deep / 1.4))
    c, w = (a + b) / 2, (b - a) / 2
    us = [c - w * math.cos(math.pi * i / n) for i in range(n + 1)]
    ys = [head(h, u) for u in us]
    slope = np.gradient(np.array([us, ys]), axis=1)
    normal = np.stack([slope[1], -slope[0]], 1)
    normal /= np.linalg.norm(normal, axis=1, keepdims=True)
    points, normals = [], []
    for j in range(m + 1):
        d = -start - (deep - start) * j / m
        points.append([face.o + face.a * u + np.array([0, y, 0]) + face.n * d for u, y in zip(us, ys)])
        normals.append([face.a * k[0] + np.array([0, k[1], 0]) for k in normal])
    grid(mesh, points, normals, color, evidence)
    return lambda u: head(h, min(b, max(a, u)))


def hall(mesh, face, a, b, spring, crown, front, deep, shape, lod, color, stands=None, rest=INFERRED, holes=(), courses=0.0, roof=None, side_holes=((), ())):
    """Room behind an arch: two side walls, back wall and vault. front: thickness of the wall in front of it; roof None = open, walls up to crown."""
    from build_mafraq_umm_al_jimal_west_church import Face
    top = spring if roof is not None else crown
    left = Face(face.o + face.a * a - face.n * deep, face.n, face.a)
    right = Face(face.o + face.a * b - face.n * deep, face.n, -face.a)
    for f, ways in zip((left, right), side_holes):
        solid(mesh, f, 0, deep - front, 0, top, .5, color, ways, stands, rest, lod=lod, inside=False, cap=False, courses=courses)
    back = type(face)(face.o - face.n * deep, face.a, face.n)
    high = crown
    if roof is not None:
        high = vault(mesh, face, a, b, spring, crown, deep, shape, lod, color, roof, front)
    cuts = [(a + b) / 2 - (b - a) / 2 * math.cos(math.pi * i / 12) for i in range(13)]
    solid(mesh, back, a, b, 0, high, .5, color, holes, stands, rest, cuts, lod=lod, inside=False, cap=False, courses=courses)
    return back


def paving(mesh, x0, x1, z0, z1, y, color, evidence):
    n, m = max(1, round((x1 - x0) / 1.6)), max(1, round((z1 - z0) / 1.6))
    for i in range(n):
        for j in range(m):
            floor(mesh, x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n, z0 + (z1 - z0) * j / m, z0 + (z1 - z0) * (j + 1) / m, y, color, evidence)


def leaves(mesh, face, h, color, dark, thick):
    """Wooden door with two leaves, set back in the opening."""
    m, y = (h['a'] + h['b']) / 2, head(h, h['a']) - .02
    for a, b in ((h['a'] + .02, m - .01), (m + .01, h['b'] - .02)):
        face.box(mesh, a, b, h['y0'] + .02, y, -thick * .7, -thick * .7 + .06, color, HYPOTHETICAL, True)
        for t in (.12, .5, .86):
            face.box(mesh, a, b, h['y0'] + (y - h['y0']) * t, h['y0'] + (y - h['y0']) * t + .07, -thick * .7 + .06, -thick * .7 + .08, dark, HYPOTHETICAL)
