"""Buildings of any outline, placed from points read off a scaled plan."""
import math

import numpy as np

from build_mafraq_umm_al_jimal_west_church import Face


class Plan:
    """Turns points of a drawing (x right, y down) into metres. looking: compass direction in which the visitor looks."""

    def __init__(self, unit, zero, looking, north=0.0):
        t = math.radians(looking - north)
        self.unit, self.zero = unit, np.asarray(zero, float)
        self.right, self.towards = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])

    def __call__(self, p):
        d = (np.asarray(p, float) - self.zero) / self.unit
        return float(d @ self.right), float(d @ self.towards)


def edges(points, closed=True):
    """One wall face for every side of an outline that runs clockwise on the plan; outside is on the left of the way."""
    p = [np.array(q, float) for q in points]
    for a, b in zip(p, p[1:] + (p[:1] if closed else [])):
        d = b - a
        run = float(np.linalg.norm(d))
        d /= run
        yield Face((a[0], 0, a[1]), (d[0], 0, d[1]), (d[1], 0, -d[0])), run


def roof(mesh, points, y, color, evidence):
    """Flat roof over any outline, cut into triangles corner by corner."""
    p = [np.array(q, float) for q in points]
    cross = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    while len(p) > 2:
        for i in range(len(p)):
            a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]
            if cross(a, b, c) <= 1e-9:
                continue
            others = [q for k, q in enumerate(p) if k not in ((i - 1) % len(p), i, (i + 1) % len(p))]
            if any(cross(a, b, q) > 1e-9 and cross(b, c, q) > 1e-9 and cross(c, a, q) > 1e-9 for q in others):
                continue
            mesh.triangle((a[0], y, a[1]), (c[0], y, c[1]), (b[0], y, b[1]), color, evidence)
            del p[i]
            break
        else:
            raise ValueError('outline crosses itself')


def oval(centre, rx, ry, count, start=0, end=360):
    return [(centre[0] + rx * math.cos(math.radians(start + (end - start) * i / count)), centre[1] + ry * math.sin(math.radians(start + (end - start) * i / count)))
            for i in range(count + (end - start < 360))]
