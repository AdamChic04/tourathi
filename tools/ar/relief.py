"""Animals in raised stone, as rounded shapes. They show where a carving is and what it is, not its detail."""
import numpy as np

# Each part: (x, y, half width, half height, how far it stands out) or two ends and a thickness for legs, tail and wings.
LION = {'size': (3.05, 1.95), 'round': [(1.55, 1.12, 1.05, .36, .26), (.88, 1.18, .46, .52, .33), (.50, 1.50, .40, .43, .40), (.17, 1.40, .20, .17, .36), (.33, 1.86, .10, .10, .3), (.66, 1.88, .10, .10, .3),
                                        (2.36, 1.10, .42, .44, .30)],
        'limbs': [((.74, .95), (.52, .12), .15, .26), ((.52, .10), (.34, .09), .10, .24), ((1.05, .9), (1.20, .12), .14, .18), ((1.20, .10), (1.03, .08), .09, .18),
                  ((2.30, .95), (2.02, .52), .18, .22), ((2.02, .52), (2.10, .12), .12, .2), ((2.10, .10), (1.92, .08), .09, .2),
                  ((2.52, .9), (2.70, .50), .17, .26), ((2.70, .50), (2.60, .12), .12, .24), ((2.60, .10), (2.42, .08), .09, .24),
                  ((2.70, 1.28), (2.95, .95), .06, .12), ((2.95, .95), (2.93, .42), .06, .12), ((2.93, .42), (2.86, .30), .10, .14)]}
EAGLE = {'size': (1.7, 1.45), 'round': [(.85, .72, .23, .42, .30), (.85, 1.20, .14, .16, .30), (.97, 1.19, .10, .06, .28), (.85, .22, .22, .22, .16)],
         'limbs': [((.80, .98), (.38, 1.22), .17, .18), ((.38, 1.22), (.16, .78), .16, .13), ((.55, .95), (.34, .50), .15, .12), ((.90, .98), (1.32, 1.22), .17, .18), ((1.32, 1.22), (1.54, .78), .16, .13),
                   ((1.15, .95), (1.36, .50), .15, .12)]}


def heights(shape, u, v):
    """How far the carving stands out at each point."""
    out = np.zeros_like(u)
    for x, y, a, b, deep in shape['round']:
        out = np.maximum(out, deep * np.sqrt(np.clip(1 - ((u - x) / a) ** 2 - ((v - y) / b) ** 2, 0, None)))
    for (x0, y0), (x1, y1), r, deep in shape['limbs']:
        d = np.array([x1 - x0, y1 - y0])
        t = np.clip(((u - x0) * d[0] + (v - y0) * d[1]) / (d @ d), 0, 1)
        out = np.maximum(out, deep * np.sqrt(np.clip(1 - np.hypot(u - x0 - t * d[0], v - y0 - t * d[1]) ** 2 / r ** 2, 0, None)))
    return out


def carve(mesh, face, u, y, width, shape, step, color, evidence, mirror=False):
    """Puts the carving on a wall. u, y: its lower left corner; width: its length; mirror: looks to the other side."""
    w, h = shape['size']
    k = width / w
    nu, nv = max(6, round(width / step)), max(5, round(h * k / step))
    a, b = np.meshgrid(np.linspace(0, w, nu + 1), np.linspace(0, h, nv + 1), indexing='ij')
    z = heights(shape, a, b)
    dz_a, dz_b = np.gradient(z, a[:, 0], b[0])
    if mirror:
        a, dz_a = w - a, -dz_a
    along, out = np.asarray(face.a, float), np.asarray(face.n, float)
    up = np.array([0, 1.0, 0])
    points = np.asarray(face.o, float) + (u + a * k)[..., None] * along + (y + b * k)[..., None] * up + (z * k)[..., None] * out
    normals = -dz_a[..., None] * along - dz_b[..., None] * up + out
    ids = -np.ones(z.shape, int)
    faces, verts, norms = [], [], []
    flip = (np.cross(along, up) @ out > 0) == mirror
    for i in range(nu):
        for j in range(nv):
            corner = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if max(z[c] for c in corner) <= 0:
                continue
            q = []
            for c in corner:
                if ids[c] < 0:
                    ids[c] = len(verts)
                    verts.append(points[c])
                    norms.append(normals[c])
                q.append(ids[c])
            q = q[::-1] if flip else q
            faces += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    mesh.add(verts, norms, faces, color, evidence)
