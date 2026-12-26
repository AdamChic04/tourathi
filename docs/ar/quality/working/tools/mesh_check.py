"""Measures faults in the monument models. numpy only.
python -X utf8 mesh_check.py [ids...] [--root Q/base] [--jobs 4] [--out result.json] [--quick]
import mesh_check; mesh_check.check_mesh(v,n,c,f,eyes) for a mesh in memory.

Two kinds of measurement:
 geometric (whole model): degenerate, slivers, winding, duplicates, open edges, loose pieces, coplanar overlap
 seen (software depth buffer, from the visitor's places and from the app's orbit viewer): flicker pixels, back faces, unused triangles, LOD difference
Vertex colour alpha: 255/170/85 evidence, 40 platform, 0 viewer ground. Parts with alpha >= 80 are 'the building'.
"""
import json, math, os, struct, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


# ---------- file ----------
def read_glb(path):
    b = open(path, 'rb').read()
    n = struct.unpack_from('<I', b, 12)[0]
    g = json.loads(b[20:20 + n]); base = 28 + n
    kinds = {5120: 'i1', 5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}
    wide = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}

    def get(i):
        a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]
        t, w = np.dtype(kinds[a['componentType']]), wide[a['type']]
        at, step = base + v.get('byteOffset', 0) + a.get('byteOffset', 0), v.get('byteStride') or t.itemsize * w
        raw = np.frombuffer(b, 'u1', step * (a['count'] - 1) + t.itemsize * w, at)
        return np.lib.stride_tricks.as_strided(raw, (a['count'], t.itemsize * w), (step, 1)).copy().view(t).reshape(a['count'], w)
    out = []
    for m in g['meshes']:
        q = m['primitives'][0]; at = q['attributes']
        v = get(at['POSITION']).astype(float); f = get(q['indices']).reshape(-1, 3).astype(np.int64)
        if 'NORMAL' in at:
            nn = get(at['NORMAL'])[:, :3].astype(float) / 127
        else:
            nn = None
        c = get(at['COLOR_0']) if 'COLOR_0' in at else np.tile(np.array([200, 200, 200, 255], 'u1'), (len(v), 1))
        out.append((v, nn, c, f))
    return out


# ---------- drawing ----------
class Camera:
    def __init__(self, eye, target, fov=60, size=(900, 600)):
        self.e = np.array(eye, float); f = np.array(target, float) - self.e; f /= np.linalg.norm(f)
        s = np.cross(f, [0, 1, 0]); s /= np.linalg.norm(s); self.r = np.array([s, np.cross(s, f), -f])
        self.w, self.h = size; self.k = self.h / 2 / math.tan(math.radians(fov) / 2)

    def view(self, v): return (v - self.e) @ self.r.T

    def rays(self, pix):
        x, y = pix % self.w, pix // self.w
        return np.c_[(x + .5 - self.w / 2) / self.k, (self.h / 2 - y - .5) / self.k, np.full(len(pix), -1.0)]


NEAR = .15


def clipped(tri):
    """Triangles in camera space cut at the near plane: (corners, source index). Order is kept."""
    z = -tri[:, :, 2] - NEAR; inside = z > 0; k = inside.sum(1)
    idx = np.arange(len(tri)); out, src = [tri[k == 3]], [idx[k == 3]]
    for want in (1, 2):
        s = np.where(k == want)[0]
        if not len(s): continue
        first = inside[s].argmax(1) if want == 1 else (~inside[s]).argmax(1)
        r = np.stack([tri[s, (first + j) % 3] for j in range(3)], 1); q = np.stack([z[s, (first + j) % 3] for j in range(3)], 1)
        cut = lambda a, b: r[:, a] + (r[:, b] - r[:, a]) * (q[:, a] / (q[:, a] - q[:, b]))[:, None]
        p1, p2 = cut(0, 1), cut(0, 2)
        if want == 1: out.append(np.stack([r[:, 0], p1, p2], 1)); src.append(s)
        else: out += [np.stack([p1, r[:, 1], r[:, 2]], 1), np.stack([p1, r[:, 2], p2], 1)]; src += [s, s]
    return np.concatenate(out), np.concatenate(src)


def fragments(cam, tri, chunk=1_500_000):
    """Yields (pixel, distance along the view axis, index into tri, pixels to the nearest edge)."""
    x = tri[:, :, 0] / -tri[:, :, 2] * cam.k + cam.w / 2; y = cam.h / 2 - tri[:, :, 1] / -tri[:, :, 2] * cam.k
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); d = np.einsum('ij,ij->i', n, tri[:, 0])
    lo = np.clip(np.ceil(y.min(1) - .5), 0, cam.h); hi = np.clip(np.floor(y.max(1) - .5), -1, cam.h - 1)
    ok = (hi >= lo) & (x.max(1) > 0) & (x.min(1) < cam.w) & (np.linalg.norm(n, axis=1) > 1e-14)
    ids = np.where(ok)[0]
    if not len(ids): return
    lo, rows = lo[ids].astype(int), (hi[ids] - lo[ids] + 1).astype(int)
    size = np.minimum(x[ids].max(1), cam.w) - np.maximum(x[ids].min(1), 0) + 1
    split = np.searchsorted(np.cumsum(rows * size), np.arange(chunk, (rows * size).sum() + chunk, chunk))
    a = 0
    for b in list(split) + [len(ids)]:
        b = min(max(b, a + 1), len(ids))
        if a >= len(ids): break
        i, m, l = ids[a:b], rows[a:b], lo[a:b]; a = b
        t = np.repeat(np.arange(len(i)), m); row = np.repeat(l, m) + np.arange(len(t)) - np.repeat(np.cumsum(m) - m, m)
        yy = row + .5; left, right = np.full(len(t), -1e18), np.full(len(t), 1e18)
        X, Y = x[i], y[i]; sign = np.sign((X[:, 1] - X[:, 0]) * (Y[:, 2] - Y[:, 0]) - (Y[:, 1] - Y[:, 0]) * (X[:, 2] - X[:, 0]))
        E = []
        for j in range(3):
            p, q = j, (j + 1) % 3
            A, B = -(Y[:, q] - Y[:, p]) * sign, (X[:, q] - X[:, p]) * sign
            L = np.maximum(np.hypot(A, B), 1e-12); A, B = A / L, B / L; C = -(A * X[:, p] + B * Y[:, p]); E.append((A, B, C))
            at, bt, ct = A[t], B[t] * yy + C[t], None
            with np.errstate(divide='ignore', invalid='ignore'): cross = -bt / at
            pos, neg, flat = at > 1e-9, at < -1e-9, abs(at) <= 1e-9
            left = np.where(pos, np.maximum(left, cross), left); right = np.where(neg, np.minimum(right, cross), right)
            right = np.where(flat & (bt < 0), -1e18, right)
        x0 = np.clip(np.ceil(left - .5 - 1e-7), 0, cam.w); x1 = np.clip(np.floor(right - .5 + 1e-7), -1, cam.w - 1)
        c = np.maximum(x1 - x0 + 1, 0).astype(int); keep = c > 0
        t, row, x0, c = t[keep], row[keep], x0[keep].astype(int), c[keep]
        if not len(t): continue
        u = np.repeat(np.arange(len(t)), c); xx = x0[u] + np.arange(len(u)) - np.repeat(np.cumsum(c) - c, c)
        tt, yy = t[u], row[u] + .5
        edge = np.min([E[j][0][tt] * (xx + .5) + E[j][1][tt] * yy + E[j][2][tt] for j in range(3)], 0)
        g = i[tt]; ray = np.stack([(xx + .5 - cam.w / 2) / cam.k, (cam.h / 2 - yy) / cam.k], 1)
        w = d[g] / (n[g, 0] * ray[:, 0] + n[g, 1] * ray[:, 1] - n[g, 2])
        good = np.isfinite(w) & (w > NEAR * .99)
        yield row[u][good] * cam.w + xx[good], w[good], g[good], edge[good]


def draw(cam, v, f, color=None, sep=.003, want_flicker=False):
    """depth, triangle id, back-facing mask; with want_flicker also a list (pixel, nearest triangle, other triangle, gap in m)."""
    tri, src = clipped(cam.view(v)[f]); depth = np.full(cam.w * cam.h, np.inf); ident = np.full(cam.w * cam.h, -1)
    for p, w, g, _ in fragments(cam, tri): np.minimum.at(depth, p, w)
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-30)
    margin = np.zeros(len(depth)); cand = []
    for p, w, g, e in fragments(cam, tri):
        near = w <= depth[p] * (1 + 1e-9); ident[p[near]] = g[near]; margin[p[near]] = e[near]
        if want_flicker:
            k = (e > .6) & (w < depth[p] + .4); cand.append((p[k], w[k], g[k]))
    hit = np.where(ident >= 0)[0]; back = np.zeros(len(depth), bool)
    back[hit] = np.einsum('ij,ij->i', n[ident[hit]], cam.rays(hit)) > 0
    fl = None
    if want_flicker and cand:
        p, w, g = (np.concatenate(k) for k in zip(*cand)); a = ident[p]; k = (g != a) & (margin[p] > .6)
        p, w, g, a = p[k], w[k], g[k], a[k]
        ray = cam.rays(p); gap = (w - depth[p]) * abs(np.einsum('ij,ij->i', n[a], ray)); flat = abs(np.einsum('ij,ij->i', n[a], n[g])) > .9995
        k = (gap < sep) & flat; fl = (p[k], src[a[k]], src[g[k]], gap[k])
    ident[hit] = src[ident[hit]]
    return depth, ident, back, fl


# ---------- geometry ----------
def merged(v, eps=.001):
    _, inv = np.unique(np.round(v / eps).astype(np.int64), axis=0, return_inverse=True)
    return inv.reshape(-1)


def components(m, f):
    """Label of every triangle; triangles that share a merged vertex belong together."""
    lab = np.arange(m.max() + 1)
    while True:
        low = lab[m[f]].min(1); new = lab.copy(); np.minimum.at(new, m[f].ravel(), np.repeat(low, 3)); new = new[new]
        if (new == lab).all(): break
        lab = new
    _, out = np.unique(lab[m[f[:, 0]]], return_inverse=True)
    return out.reshape(-1)


def point_triangle(p, a, b, c):
    """Distance from points to triangles, row by row (Ericson)."""
    ab, ac, ap = b - a, c - a, p - a; dot = lambda x, y: np.einsum('ij,ij->i', x, y)
    d1, d2 = dot(ab, ap), dot(ac, ap); bp = p - b; d3, d4 = dot(ab, bp), dot(ac, bp); cp = p - c; d5, d6 = dot(ab, cp), dot(ac, cp)
    va, vb, vc = d3 * d6 - d5 * d4, d5 * d2 - d1 * d6, d1 * d4 - d3 * d2; den = va + vb + vc
    with np.errstate(divide='ignore', invalid='ignore'):
        s, t = vb / den, vc / den; q = a + ab * s[:, None] + ac * t[:, None]
        inside = (va >= 0) & (vb >= 0) & (vc >= 0) & (den > 1e-20)
    best = np.where(inside, np.linalg.norm(p - np.nan_to_num(q), axis=1), np.inf)
    for u, w in ((a, b), (b, c), (c, a)):
        e = w - u; k = np.clip(dot(p - u, e) / np.maximum(dot(e, e), 1e-20), 0, 1); best = np.minimum(best, np.linalg.norm(p - u - e * k[:, None], axis=1))
    return best


def near_pairs(cells, tri, p, near, skip):
    """Pairs (point, triangle) closer than near. skip(i, t): pairs to leave out."""
    lo, hi = tri.min(1) - near, tri.max(1) + near; n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-30); d = np.einsum('ij,ij->i', n, tri[:, 0]); I, T = [], []
    for i, t in cells.pairs(p):
        k = abs(p[i, 0] * n[t, 0] + p[i, 1] * n[t, 1] + p[i, 2] * n[t, 2] - d[t]) < near; i, t = i[k], t[k]
        k = (p[i, 0] > lo[t, 0]) & (p[i, 0] < hi[t, 0]) & (p[i, 1] > lo[t, 1]) & (p[i, 1] < hi[t, 1]) & (p[i, 2] > lo[t, 2]) & (p[i, 2] < hi[t, 2]); i, t = i[k], t[k]; k = ~skip(i, t); i, t = i[k], t[k]
        if len(i): k = point_triangle(p[i], *tri[t].transpose(1, 0, 2)) < near; I.append(i[k]); T.append(t[k])
    return (np.concatenate(I), np.concatenate(T)) if I else (np.zeros(0, int), np.zeros(0, int))


class Cells:
    """Triangles in cubes of a given size, for questions about what lies near a point."""
    def __init__(self, tri, size, grow):
        lo, hi = np.floor((tri.min(1) - grow) / size).astype(int), np.floor((tri.max(1) + grow) / size).astype(int)
        n = hi - lo + 1; m = n.prod(1); t = np.repeat(np.arange(len(tri)), m); k = np.arange(len(t)) - np.repeat(np.cumsum(m) - m, m)
        q = np.stack([lo[t, 0] + k % n[t, 0], lo[t, 1] + k // n[t, 0] % n[t, 1], lo[t, 2] + k // (n[t, 0] * n[t, 1])], 1)
        # Cubes of the bounding box that the flat triangle does not touch are dropped.
        nn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-30)
        off = abs(np.einsum('ij,ij->i', (q + .5) * size - tri[t, 0], nn[t])) <= size * abs(nn[t]).sum(1) / 2 + grow
        t, q = t[off], q[off]; self.size, key = size, self.key(q); o = np.argsort(key, kind='stable'); self.t, self.k = t[o], key[o]

    @staticmethod
    def key(q): return ((q[:, 0] + 4096) << 40) + ((q[:, 1] + 4096) << 20) + q[:, 2] + 4096

    def pairs(self, p, chunk=400000):
        key = self.key(np.floor(p / self.size).astype(int)); a, b = np.searchsorted(self.k, key, 'left'), np.searchsorted(self.k, key, 'right')
        n = b - a; c = np.cumsum(n); s = 0
        while s < len(p):
            e = max(s + 1, int(np.searchsorted(c, (c[s - 1] if s else 0) + chunk))); m = n[s:e]; i = np.repeat(np.arange(s, e), m)
            if len(i): yield i, self.t[np.repeat(a[s:e], m) + np.arange(len(i)) - np.repeat(np.cumsum(m) - m, m)]
            s = e


def edge_points(v, e, step):
    a, b = v[e[:, 0]], v[e[:, 1]]; n = np.maximum(1, np.ceil(np.linalg.norm(b - a, axis=1) / step)).astype(int)
    i = np.repeat(np.arange(len(e)), n); k = np.arange(len(i)) - np.repeat(np.cumsum(n) - n, n)
    return a[i] + (b[i] - a[i]) * ((k + .5) / n[i])[:, None], i, (np.linalg.norm(b - a, axis=1) / n)[i]


def loose(v, m, f, cells, tri, floor):
    """Pieces that touch neither the rest nor the ground. floor(points): height of the ground there."""
    comp = components(m, f); n = comp.max() + 1; root = np.arange(n + 1); small = np.bincount(comp, minlength=n + 1); small[n] = 1 << 40     # n is the ground

    def find(x):
        while root[x] != x: root[x] = root[root[x]]; x = root[x]
        return x

    def join(a, b):
        if not len(a): return
        for x, y in np.unique(np.stack([a, b], 1), axis=0):
            x, y = find(x), find(y)
            if x != y: root[min(x, y)] = max(x, y)
    corner = f.ravel(); who = np.repeat(comp, 3); on = v[corner, 1] < floor(v[corner]) + .03; join(who[on], np.full(on.sum(), n))
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); owner = np.tile(comp, 3); _, first = np.unique(np.sort(m[e], 1) @ np.array([1 << 32, 1]), return_index=True); e, owner = e[first], owner[first]
    for step in (1e9, .1, .025):
        lab = np.array([find(i) for i in range(n + 1)]); k = np.where(lab[owner] != lab[n])[0]
        if not len(k): break
        p, i, _ = edge_points(v, e[k], step); w = owner[k][i]; i, t = near_pairs(cells, tri, p, .015, lambda i, t: lab[comp[t]] == lab[w[i]]); join(w[i], comp[t])
        lab = np.array([find(i) for i in range(n + 1)]); rest = np.where(lab[comp] != lab[n])[0]           # edges of the rest that run through or touch the loose ones
        if not len(rest): break
        sub = tri[rest]; x, y = v[e[:, 0]], v[e[:, 1]]; k = np.where((np.maximum(x, y) > sub.min((0, 1)) - .1).all(1) & (np.minimum(x, y) < sub.max((0, 1)) + .1).all(1))[0]
        p, i, _ = edge_points(v, e[k], max(step, .05) if step < 1 else step); w = owner[k][i]; near = Cells(sub, .4, .03); i, t = near_pairs(near, sub, p, .015, lambda i, t: lab[comp[rest[t]]] == lab[w[i]]); join(w[i], comp[rest[t]])
    lab = np.array([find(i) for i in range(n + 1)]); main = lab[n]; lab = lab[comp]; ids, cnt = np.unique(lab, return_counts=True); out = []
    for i in ids[np.argsort(-cnt)]:
        if i != main: q = tri[lab == i]; out.append({'triangles': int((lab == i).sum()), 'lo': q.min((0, 1)).round(2).tolist(), 'hi': q.max((0, 1)).round(2).tolist(), '_ids': np.where(lab == i)[0]})
    return out, comp


def coplanar(tri, c0, sep=.003, cell=.05):
    """Area where two differently coloured surfaces lie in one plane (within sep). Returns area and the pairs."""
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); area = np.linalg.norm(n, axis=1) / 2; ok = area > 2e-5; idx = np.where(ok)[0]
    n = n[ok] / area[ok, None] / 2; axis = abs(n).argmax(1); n *= np.sign(n[np.arange(len(n)), axis])[:, None]; d = np.einsum('ij,ij->i', n, tri[ok].mean(1))
    # In-plane grid: the two coordinates other than the main axis; plane key: coarse direction, and position by the value on the main axis per cell.
    A, B = (axis + 1) % 3, (axis + 2) % 3; r = np.arange(len(n)); T = tri[ok]
    q = np.stack([np.take_along_axis(T, A[:, None, None].repeat(3, 1), 2)[:, :, 0], np.take_along_axis(T, B[:, None, None].repeat(3, 1), 2)[:, :, 0]], 2) / cell
    lo, hi = np.floor(q.min(1)), np.floor(q.max(1)); rows, cols = (hi[:, 1] - lo[:, 1] + 1).astype(int), (hi[:, 0] - lo[:, 0] + 1).astype(int)
    m = rows * cols; big = m > 40000; m = np.where(big, 0, m); t = np.repeat(r, m); k = np.arange(len(t)) - np.repeat(np.cumsum(m) - m, m)
    u, w = lo[t, 0] + k % np.maximum(cols[t], 1) + .5, lo[t, 1] + k // np.maximum(cols[t], 1) + .5
    s = np.sign((q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 1, 1] - q[:, 0, 1]) * (q[:, 2, 0] - q[:, 0, 0])); inside = np.ones(len(t), bool)
    for j in range(3):
        a, b = q[:, j], q[:, (j + 1) % 3]; ex, ey = (b - a)[:, 0] * s, (b - a)[:, 1] * s; L = np.maximum(np.hypot(ex, ey), 1e-12)
        inside &= (ex[t] * (w - a[t, 1]) - ey[t] * (u - a[t, 0])) / L[t] > 1e-4
    t, u, w = t[inside], u[inside], w[inside]; x = axis[t]
    height = (d[t] - n[t, A[t]] * u * cell - n[t, B[t]] * w * cell) / n[t, x]
    key = np.lexsort((height, w, u, x)); t, u, w, x, height = t[key], u[key], w[key], x[key], height[key]; pairs = []
    for step in (1, 2, 3, 4):
        same = (u[step:] == u[:-step]) & (w[step:] == w[:-step]) & (x[step:] == x[:-step]) & (abs(height[step:] - height[:-step]) * n[t[step:], x[step:]] < sep)
        i, j = t[:-step][same], t[step:][same]; flat = abs(np.einsum('ij,ij->i', n[i], n[j])) > .9995
        pairs.append((i[flat], j[flat], (abs(height[step:] - height[:-step]) * n[t[step:], x[step:]])[same][flat], cell * cell / n[i[flat], axis[i[flat]]]))
    i, j, gap, a = (np.concatenate(k) for k in zip(*pairs))
    return idx[i], idx[j], gap, a


def groups(points, weight, info, size=1.0, top=6):
    """Clusters of hits: place, amount and an example."""
    if not len(points): return []
    key = np.round(points / size).astype(int); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.reshape(-1); s = np.bincount(inv, weight)
    return [{'at': np.average(points[inv == g], axis=0, weights=weight[inv == g]).round(2).tolist(), 'amount': round(float(s[g]), 3), **info(np.where(inv == g)[0])} for g in np.argsort(-s)[:top] if s[g] > 0]


def check_mesh(v, n, c, f, views, orbit=(), quick=False):
    """views, orbit: (eye, target, fov). Returns a dict of measurements."""
    out = {'triangles': len(f)}; a = c[f[:, 0], 3]; solid = a >= 80; tri = v[f]; nn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); area = np.linalg.norm(nn, axis=1) / 2
    L = np.stack([np.linalg.norm(tri[:, (i + 1) % 3] - tri[:, i], axis=1) for i in range(3)], 1).max(1); height = 2 * area / np.maximum(L, 1e-12)
    out['degenerate'] = int((area < 1e-8).sum()); out['slivers'] = int(((height < .004) & (L > .8) & (area >= 1e-8)).sum()); out['sliverRatio300'] = int(((L > 300 * height) & (area >= 1e-8)).sum())
    out['area'] = round(float(area[solid].sum()), 1); out['min'], out['max'] = v[c[:, 3] >= 80].min(0).round(3).tolist(), v[c[:, 3] >= 80].max(0).round(3).tolist()
    if n is not None:
        bad = (np.einsum('ij,ij->i', nn, n[f].mean(1)) < 0) & (area > 1e-6); out['againstWinding'] = int(bad.sum()); out['againstWindingWhere'] = groups(tri[bad].mean(1), area[bad], lambda k: {})
        cos = np.einsum('ij,ij->i', nn, n[f].mean(1)) / np.maximum(2 * area * np.linalg.norm(n[f].mean(1), axis=1), 1e-12); out['normalsOver60deg'] = int(((cos < .5) & (area > 1e-5)).sum())
    m = merged(v); key = np.sort(m[f], 1); _, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True); dup = cnt[inv.reshape(-1)] > 1; dup &= area > 1e-7
    out['duplicateTriangles'] = int(dup.sum()); out['duplicateWhere'] = groups(tri[dup].mean(1), area[dup], lambda k: {})
    # coplanar overlap of the building with anything
    use = np.where(a >= 30)[0]; i, j, gap, w = coplanar(tri[use], None); i, j = use[i], use[j]; ci, cj = c[f[i, 0]].astype(int), c[f[j, 0]].astype(int); paint = abs(ci[:, :3] - cj[:, :3]).max(1) > 10; level = ci[:, 3] != cj[:, 3]
    out['coplanar'] = {'otherColour_m2': round(float(w[paint].sum()), 2), 'otherColourUnder1mm_m2': round(float(w[paint & (gap < .001)].sum()), 2), 'otherEvidence_m2': round(float(w[level & ~paint].sum()), 2), 'same_m2': round(float(w[~level & ~paint].sum()), 2)}
    # seen from the visitor's places and in the orbit viewer
    shots = []; body = np.where(a >= 30)[0]
    pts = np.stack([tri[body].mean(1)] + [tri[body, k] * .8 + tri[body].mean(1) * .2 for k in range(3)], 1); seenin = {}
    for name, group in (('visitor', views), ('orbit', orbit)):
        fp = bp = tot = 0; F, B = [], []; vis = np.zeros(len(body), bool)
        for q, (eye, target, fov) in enumerate(group):
            cam = Camera(eye, target, fov, (900, 600) if q == 0 else (600, 400))
            depth, ident, back, fl = draw(cam, v, f[body], want_flicker=True); shots.append((cam, depth)); building = ident >= 0; building[building] = a[body][ident[building]] >= 80; tot += building.sum()
            if fl is not None and len(fl[0]):
                p, x, y, gap = fl; x, y = body[x], body[y]; cx, cy = c[f[x, 0]].astype(int), c[f[y, 0]].astype(int); k = (abs(cx[:, :3] - cy[:, :3]).max(1) > 10) & (gap < .0015)
                p, x, y, gap = p[k], x[k], y[k], gap[k]; _, one = np.unique(p, return_index=True); fp += len(one); at = cam.e + (cam.rays(p[one]) * depth[p[one]][:, None]) @ cam.r; F.append((at, x[one], y[one], gap[one], np.full(len(one), q)))
            k = np.where(back & building)[0]; bp += len(k); at = cam.e + (cam.rays(k) * depth[k][:, None]) @ cam.r; B.append((at, body[ident[k]], np.full(len(k), q)))
            s = cam.view(pts.reshape(-1, 3)); z = -s[:, 2]; good = z > NEAR; X = np.where(good, s[:, 0] / np.maximum(z, 1e-9) * cam.k + cam.w / 2, -1); Y = np.where(good, cam.h / 2 - s[:, 1] / np.maximum(z, 1e-9) * cam.k, -1)
            good &= (X >= 1) & (X < cam.w - 1) & (Y >= 1) & (Y < cam.h - 1); px = np.where(good, X, 0).astype(int), np.where(good, Y, 0).astype(int); D = np.max([depth[(px[1] + dy) * cam.w + px[0] + dx] for dx in (-1, 0, 1) for dy in (-1, 0, 1) if abs(dx) + abs(dy) < 2], 0) if good.any() else depth[:1]
            vis |= (good & (z < D + .02 + .002 * z)).reshape(-1, 4).any(1)
        rgb = lambda t: c[f[t, 0]].tolist()
        r = {'flickerShare': round(fp / max(tot, 1), 5), 'backShare': round(bp / max(tot, 1), 5)}
        if F: at, x, y, gap, q = (np.concatenate(k) for k in zip(*F)); r['flickerWhere'] = groups(at, np.ones(len(at)), lambda k: {'colours': [rgb(x[k[0]]), rgb(y[k[0]])], 'gap_mm': round(float(np.median(gap[k]) * 1000), 2), 'view': int(q[k[0]])})
        if B: at, x, q = (np.concatenate(k) for k in zip(*B)); r['backWhere'] = groups(at, np.ones(len(at)), lambda k: {'colour': rgb(x[k[0]]), 'view': int(q[k[0]])})
        own = a[body] >= 80; r['neverSeenShare'] = round(float(1 - vis[own].mean()), 3); out[name] = r; seenin[name] = vis
    anywhere = seenin['visitor'] | seenin['orbit']; out['neverSeenAnywhereShare'] = round(float(1 - anywhere[a[body] >= 80].mean()), 3)
    if quick: return out
    # open edges: an edge with one triangle and nothing else within 5 mm of its middle
    bt = tri[body]; cells = Cells(bt, .4, .03); bf = f[body]; bm = m[bf]
    e = np.concatenate([bm[:, [0, 1]], bm[:, [1, 2]], bm[:, [2, 0]]]); r = np.concatenate([bf[:, [0, 1]], bf[:, [1, 2]], bf[:, [2, 0]]]); own = np.tile(np.arange(len(bf)), 3)
    k = (e[:, 0] != e[:, 1]); _, inv, cnt = np.unique(np.sort(e, 1), axis=0, return_inverse=True, return_counts=True); k &= (cnt[inv.reshape(-1)] == 1) & (a[body][own] >= 80); e, r, own = e[k], r[k], own[k]
    p, i, w = edge_points(v, r, .5); mine = own[i]; free = np.ones(len(p), bool)
    free[near_pairs(cells, bt, p, .005, lambda s, t: t == mine[s])[0]] = False
    free &= p[:, 1] > .06; p, w, mine = p[free], w[free], mine[free]
    vis = np.zeros(len(p), bool)
    for cam, depth in shots:
        s = cam.view(p); z = -s[:, 2]; g = z > NEAR; X = np.where(g, s[:, 0] / np.maximum(z, 1e-9) * cam.k + cam.w / 2, -1); Y = np.where(g, cam.h / 2 - s[:, 1] / np.maximum(z, 1e-9) * cam.k, -1)
        g &= (X >= 0) & (X < cam.w) & (Y >= 0) & (Y < cam.h); vis |= g & (z < depth[np.where(g, Y, 0).astype(int) * cam.w + np.where(g, X, 0).astype(int)] + .05 + .003 * z)
    out['openEdges_m'] = round(float(w.sum()), 1); out['openEdgesSeen_m'] = round(float(w[vis].sum()), 1)
    out['openWhere'] = groups(p[vis], w[vis], lambda k: {'colour': c[bf[mine[vis][k[0]], 0]].tolist()}, 1.5, 8)
    # loose pieces, buried pieces
    g = tri[a < 80]; field, corner, size = None, None, .5
    if len(g):
        corner = np.floor(v[:, [0, 2]].min(0) / size).astype(int); span = np.floor(v[:, [0, 2]].max(0) / size).astype(int) - corner + 1; field = np.full(span, -1e9)
        for q in g[np.linalg.norm(np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]), axis=1) > 1e-6]:
            l, h = np.floor(q[:, [0, 2]].min(0) / size).astype(int) - corner, np.floor(q[:, [0, 2]].max(0) / size).astype(int) - corner + 1; part = field[l[0]:h[0], l[1]:h[1]]; np.maximum(part, q[:, 1].max(), out=part)
    level = lambda p: field[tuple((np.floor(p[:, [0, 2]] / size).astype(int) - corner).T)] if field is not None else np.zeros(len(p))
    bits, comp = loose(v, m, bf, cells, bt, level)
    for b in bits: k = b.pop('_ids'); b['colour'] = c[bf[k[0], 0]].tolist(); b['seen'] = bool(anywhere[k].any())
    bits = [b for b in bits if b['colour'][3] >= 80]; out['loosePieces'] = len(bits); out['loose'] = bits[:12]
    top = np.full(comp.max() + 1, -1e9); np.maximum.at(top, comp, bt[:, :, 1].max(1)); buried = (top[comp] < level(bt.mean(1)) - .05) & (a[body] >= 80); out['buriedTriangles'] = int(buried.sum())
    out['belowGround_m'] = round(float(min(0, v[c[:, 3] >= 80][:, 1].min())), 2)
    return out


def compare(A, B, views):
    """How different the simple level looks: outline and distance, building only."""
    out = []
    for eye, target, fov in views:
        cam = Camera(eye, target, fov, (600, 400)); D = []
        for v, _, c, f in (A, B):
            f = f[c[f[:, 0], 3] >= 80]; d, i = draw(cam, v, f)[:2]; D.append((d, np.where(i >= 0, c[f[i, 0], 0].astype(int) * 3 // 10 + c[f[i, 0], 1].astype(int) * 6 // 10 + c[f[i, 0], 2].astype(int) // 10, -1)))
        (d0, c0), (d1, c1) = D; m0, m1 = np.isfinite(d0), np.isfinite(d1); both = m0 & m1; gap = abs(d0[both] - d1[both])
        out.append({'outline': round(float((m0 ^ m1).sum() / max(m0.sum(), 1)), 4), 'over10cm': round(float((gap > .1).mean()) if len(gap) else 1, 4), 'p95_m': round(float(np.percentile(gap, 95)) if len(gap) else 9, 3), 'colourChanged': round(float((abs(c0 - c1)[both] > 14).mean()) if len(gap) else 1, 4)})
    return out


# ---------- views ----------
def places(e, lo, hi, shots):
    """Eye points: the gallery's visitor place, then nearer, farther, left and right within the viewing area; and the orbit viewer."""
    name, marks, V = e['id'], (e.get('calibration') or {}).get('landmarks') or [], e['viewing']; s = shots.get(name, {}); near, far = V['minMetres'], V['maxMetres']
    way = near + .4 * (far - near); front = max([m['z'] for m in marks], default=hi[2]); x = float(np.mean([m['x'] for m in marks])) if marks else 0; y = float(np.mean([m['y'] for m in marks])) if marks else 0
    if 'visitor' in s: eye, target = (np.array([float(k) for k in p.split(',')]) for p in s['visitor'].split('>'))
    else: eye, target = np.array([x, y + 1.65, front + way]), np.array([x, y + min(4, .3 * (hi[1] - y)), min(m['z'] for m in marks) if marks else 0.0])
    fov = s.get('fov', 60); d = eye - target; flat = math.hypot(d[0], d[2]); r = flat - way + near; views = [(eye, target, fov)]
    side = np.array([d[2], 0, -d[0]]) / max(flat, 1e-9)
    for dist, off in ((way, -.45), (way, .45), (near, 0), (near, .4), (far, 0)):
        q = eye + d * np.array([1, 0, 1]) / flat * (dist - way) + side * off * max(dist, 2) ; views.append((q, target + np.array([0, min(3, hi[1] * .15) if dist == near else 0, 0]), 75))
    mid, R = (lo + hi) / 2, float(np.linalg.norm(hi - lo)); orbit = []
    for k in range(4):
        t = math.radians(k * 90 + 35); orbit.append((mid + np.array([math.sin(t) * .85 * R, (.18, .5)[k % 2] * R, math.cos(t) * .85 * R]), mid, 50))
    return views, orbit


def one(args):
    root, e, shots, quick = args; t = time.time(); levels = read_glb(f"{root}/assets/ar/{e['id']}/model.glb"); v, _, c, _ = levels[0]; q = v[c[:, 3] >= 80]
    views, orbit = places(e, q.min(0), q.max(0), shots); out = {'id': e['id'], 'eye': views[0][0].round(2).tolist(), 'target': views[0][1].round(2).tolist(), 'fov': views[0][2]}
    for i, l in enumerate(levels): out[f'lod{i}'] = check_mesh(*l, views if i == 0 else views[:3], orbit if i == 0 else orbit[:2], quick)
    if len(levels) > 1: out['lodDifference'] = compare(levels[0], levels[1], [views[0], views[3], views[5], orbit[0]])
    out['seconds'] = round(time.time() - t, 1); return out


def main():
    from concurrent.futures import ProcessPoolExecutor
    import argparse
    p = argparse.ArgumentParser(); p.add_argument('ids', nargs='*'); p.add_argument('--root', default=os.path.join(HERE, '..', 'base')); p.add_argument('--jobs', type=int, default=4); p.add_argument('--out', default=os.path.join(HERE, 'mesh_check.json')); p.add_argument('--quick', action='store_true'); o = p.parse_args()
    items = json.load(open(f'{o.root}/assets/ar/catalog.json', encoding='utf8'))['experiences']; shots = json.load(open(f'{o.root}/tools/ar/gallery_views.json', encoding='utf8')); items = [e for e in items if not o.ids or e['id'] in o.ids]
    items.sort(key=lambda e: -os.path.getsize(f"{o.root}/assets/ar/{e['id']}/model.glb")); res = {}
    with ProcessPoolExecutor(min(6, o.jobs)) as pool:
        for r in pool.map(one, [(o.root, e, shots, o.quick) for e in items]): res[r['id']] = r; print(r['id'], r['seconds'], 's', flush=True)
    json.dump(res, open(o.out, 'w', encoding='utf8'), indent=1)


if __name__ == '__main__':
    os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); main()
