"""Shared parts of the two temples at Khirbet edh-Dharih and Khirbet et-Tannur, which the same workmen decorated.
The carvings are rounded shapes: they show where a figure was and what kind, not its detail."""
import math

import numpy as np

from church import INFERRED, MEASURED, box
from relief import EAGLE, carve
from solids import prism, ring, round_column, slab, sweep

# Head and shoulders in a frame of 1 x 1.2; a winged woman of 1.1 x 1.2.
BUST = {'size': (1.0, 1.2), 'round': [(.5, .82, .19, .25, .34), (.5, 1.0, .23, .15, .26), (.5, .30, .36, .34, .24), (.27, .78, .08, .20, .2), (.73, .78, .08, .20, .2)],
        'limbs': [((.5, .3), (.5, .6), .13, .24)]}
VICTORY = {'size': (1.1, 1.2), 'round': [(.55, 1.04, .10, .13, .28), (.55, .74, .15, .22, .24), (.55, .30, .20, .36, .2)],
           'limbs': [((.45, .86), (.16, 1.08), .11, .14), ((.16, 1.08), (.08, .55), .10, .11), ((.30, .9), (.24, .45), .10, .1), ((.65, .86), (.94, 1.08), .11, .14),
                     ((.94, 1.08), (1.02, .55), .10, .11), ((.80, .9), (.86, .45), .10, .1), ((.47, .05), (.63, .05), .06, .16)]}

ARCHITRAVE = [(0, 0), (0, .28), (.03, .30), (.03, .58), (.07, .62), (.07, .72), (.13, .80), (.13, 1)]
CORNICE = [(.02, 0), (.05, .10), (.05, .22), (.16, .30), (.16, .46), (.34, .54), (.34, .74), (.46, .90), (.46, 1)]


def engaged(mesh, x, z, y0, y1, r, lod, color, stands, evidence=INFERRED):
    """Column that is half inside the wall. stands: height still there."""
    round_column(mesh, x, z, y0, y1, r, lod, color, MEASURED, 0, (y0 + stands, evidence))


def pier(mesh, x0, x1, z0, z1, y0, y1, color, carved, stands, evidence=INFERRED):
    """Square corner pier with a moulded foot and a head as high as the capitals beside it."""
    a, b = min(x0, x1), max(x0, x1)
    w = b - a
    box(mesh, a - .10, b + .10, y0, y0 + .3, z0, z1 + .10, carved, MEASURED)
    box(mesh, a - .05, b + .05, y0 + .3, y0 + .5, z0, z1 + .05, carved, MEASURED)
    cap = y1 - 1.05 * w ** .5
    for p, q, e in ((y0 + .5, y0 + stands, MEASURED), (y0 + stands, cap, evidence)):
        n = max(1, round((q - p) / 1.6))
        for i in range(n):
            box(mesh, a, b, p + (q - p) * i / n, p + (q - p) * (i + 1) / n, z0, z1, color, e)
    for t0, t1, out in ((0, .12, .05), (.12, .74, .02), (.74, .86, .10), (.86, 1, .17)):
        box(mesh, a - out, b + out, cap + (y1 - cap) * t0, cap + (y1 - cap) * t1, z0, z1 + out, carved, evidence)


def beam(mesh, path, y0, heights, face, u0, u1, count, lod, color, carved, evidence=INFERRED):
    """Three-part beam: plain blocks, frieze with busts and Victories in turn, cornice."""
    a, f, c = heights
    sweep(mesh, path, [(o * a, y0 + t * a) for o, t in ARCHITRAVE], [color, color, color, carved, carved, carved, carved], evidence, caps=False)
    sweep(mesh, path, [(.02, y0 + a), (.02, y0 + a + f)], color, evidence, caps=False)
    sweep(mesh, path, [(o * c * 1.25, y0 + a + f + t * c) for o, t in CORNICE], carved, evidence, caps=False)
    top, out = y0 + a + f + c, CORNICE[-1][0] * c * 1.25
    for (xa, za), (xb, zb) in zip(path, path[1:]):
        if xb - xa > 1e-6:
            n = max(1, round((xb - xa) / 1.2))
            for i in range(n):
                p, q = xa + (xb - xa) * i / n, xa + (xb - xa) * (i + 1) / n
                mesh.quad((p, top, za + out), (q, top, za + out), (q, top, za - 1.0), (p, top, za - 1.0), carved, evidence)
    step = (u1 - u0) / count
    for i in range(count):
        shape = VICTORY if i % 2 else BUST
        w = min(step * .86, f * .94 * shape['size'][0] / shape['size'][1])
        carve(mesh, face, u0 + step * (i + .5) - w / 2, y0 + a + f * .03, w, shape, (.055, .16)[lod], carved, evidence)
    return top


def gable(mesh, half, y, rise, z, thick, lod, color, carved, evidence=INFERRED, arch=None, birds=True):
    """Triangular gable with raised edges. arch: (half width, height) of the round band inside it. Its middle stays empty."""
    prism(mesh, [(-half, y), (half, y), (0, y + rise - .3)], (0, 0, z), (1, 0, 0), (0, 0, 1), -thick, 0, color, evidence)
    k = rise / half
    n = 6
    for s in (1, -1):
        for i in range(n):
            p, q = half * i / n, half * (i + 1) / n
            line = lambda x, h: (s * x, y + rise - k * x - .34 + h)
            for h0, h1, out in ((0, .16, .16), (.16, .34, .40)):
                prism(mesh, [line(p, h0), line(q, h0), line(q, h1), line(p, h1)], (0, 0, z), (1, 0, 0), (0, 0, 1), -thick, out, carved, evidence)
    if arch:
        w, h = arch
        r = (w * w + h * h) / (2 * h)
        a = math.asin(w / r)
        c = (0, y + h - r)
        m = (20, 10)[lod]
        for i in range(m):
            t0, t1 = math.pi / 2 - a + 2 * a * i / m, math.pi / 2 - a + 2 * a * (i + 1) / m
            prism(mesh, ring(c, r - .34, r, t0, t1, 1), (0, 0, z), (1, 0, 0), (0, 0, 1), 0, .16, carved, evidence)
    if birds:
        from church import south
        wide = min(1.5, rise * .52)
        for s in (-1, 1):
            carve(mesh, south(z), s * half * .55 - wide / 2, y + .08, wide, EAGLE, (.06, .16)[lod], carved, evidence)


def door_frame(mesh, face, half, height, wide, color, carved, evidence, stands, y=0.0):
    """Moulded frame with a projecting lintel."""
    for s in (-1, 1):
        for a, b, d in ((0, wide * .45, .10), (wide * .45, wide, .18)):
            u, v = sorted((s * (half + a), s * (half + b)))
            face.box(mesh, u, v, y, y + min(stands, height), 0, d, carved, MEASURED)
            if stands < height:
                face.box(mesh, u, v, y + stands, y + height, 0, d, carved, evidence)
    w = half + wide
    face.box(mesh, -w, w, y + height, y + height + wide, 0, .16, color, evidence)
    face.box(mesh, -w - .12, w + .12, y + height + wide, y + height + wide * 1.5, 0, .34, carved, evidence)


def heart(mesh, x, z, sx, sz, r, y0, y1, lod, color, carved, stands, evidence):
    """Corner support made of a square pier with two half-columns. sx, sz: towards the outer corner."""
    for p, q, e in ((y0, y0 + stands, MEASURED), (y0 + stands, y1 - .5, evidence)):
        box(mesh, x - r, x + r, p, q, z - r, z + r, color, e)
        for cx, cz in ((x - sx * r, z), (x, z - sz * r)):
            mesh.lathe(cx, cz, [(p, r * .98), (q, r * .95)], color, e, (20, 10)[lod])
    x0, x1 = sorted((x + sx * (r + .08), x - sx * (2 * r + .08)))
    z0, z1 = sorted((z + sz * (r + .08), z - sz * (2 * r + .08)))
    box(mesh, x0, x1, y1 - .5, y1, z0, z1, carved, evidence)
