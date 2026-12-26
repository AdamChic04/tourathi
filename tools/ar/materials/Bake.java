import java.io.*;
import java.nio.*;
import java.nio.channels.FileChannel;
import java.nio.file.*;
import java.util.*;
import java.util.stream.IntStream;

/**
 * Light that reaches every corner of a model, for one average clear day. No sun position is assumed.
 * For each vertex: how open it is (the share of directions in which nothing of the building stands), and the light
 * that comes back from walls and floors, compared with open level ground in full daylight.
 *
 * Run by finish.py: java Bake.java in.bin out.bin
 * in: vertices n, triangles m, then positions, normals (float), reflectance per vertex (float), indices (int),
 *     one byte per triangle: 1 when it blocks light. out: two floats per vertex.
 */
public class Bake {
    static final int RAYS = 144, BOUNCES = 4;
    static float[] p, n, albedo; static int[] tri; static int count;
    static int[] order, left, first, size; static float[] box; static int nodes;

    public static void main(String[] a) throws Exception {
        ByteBuffer b;
        try (FileChannel c = FileChannel.open(Path.of(a[0]))) { b = ByteBuffer.allocate((int) c.size()).order(ByteOrder.LITTLE_ENDIAN); while (b.hasRemaining() && c.read(b) > 0); }
        b.flip();
        int nv = b.getInt(), nt = b.getInt();
        p = floats(b, nv * 3); n = floats(b, nv * 3); albedo = floats(b, nv);
        int[] all = new int[nt * 3]; for (int i = 0; i < all.length; i++) all[i] = b.getInt();
        byte[] solid = new byte[nt]; b.get(solid);
        for (byte s : solid) count += s;
        tri = new int[count * 3];
        for (int i = 0, k = 0; i < nt; i++) if (solid[i] == 1) { System.arraycopy(all, i * 3, tri, k, 3); k += 3; }
        build();

        // Directions around a normal, denser where more light counts (cosine), the same for every vertex so that shading is smooth.
        float[][] dir = new float[RAYS][];
        for (int i = 0; i < RAYS; i++) {
            double r = Math.sqrt((i + .5) / RAYS), t = i * Math.PI * (3 - Math.sqrt(5));
            dir[i] = new float[]{(float) (r * Math.cos(t)), (float) (r * Math.sin(t)), (float) Math.sqrt(1 - r * r)};
        }
        List<float[]> suns = new ArrayList<>(); float level = 0;
        for (double height : new double[]{30, 55}) for (int i = 0; i < 6; i++) {
            double t = (i + (height > 40 ? .5 : 0)) * Math.PI / 3, h = Math.toRadians(height);
            suns.add(new float[]{(float) (Math.cos(h) * Math.cos(t)), (float) Math.sin(h), (float) (Math.cos(h) * Math.sin(t))}); level += (float) Math.sin(h);
        }
        // Vertices lie on the edges between surfaces; the probe is moved a little into its own surface and out of it.
        float[] at = new float[nv * 3]; int[] uses = new int[nv];
        for (int i = 0; i < nt; i++) for (int k = 0; k < 3; k++) { int v = all[i * 3 + k]; uses[v]++; for (int c = 0; c < 3; c++) at[v * 3 + c] += (p[all[i * 3] * 3 + c] + p[all[i * 3 + 1] * 3 + c] + p[all[i * 3 + 2] * 3 + c]) / 3; }
        float[] sky = new float[nv], direct = new float[nv]; int[] hits = new int[nv * RAYS]; boolean[] buried = new boolean[nv];
        final float open = level;
        IntStream.range(0, nv).parallel().forEach(v -> {
            float nx = n[v * 3], ny = n[v * 3 + 1], nz = n[v * 3 + 2]; float[] o = new float[3]; float len = 0;
            for (int c = 0; c < 3; c++) { o[c] = uses[v] > 0 ? at[v * 3 + c] / uses[v] - p[v * 3 + c] : 0; len += o[c] * o[c]; }
            len = (float) Math.sqrt(len); float in = len > 1e-6f ? Math.min(.04f, len * .5f) / len : 0;
            for (int c = 0; c < 3; c++) o[c] = p[v * 3 + c] + o[c] * in + n[v * 3 + c] * .02f;
            float s = nz >= 0 ? 1 : -1, q = -1 / (s + nz), w = nx * ny * q;
            float[] t = {1 + s * nx * nx * q, s * w, -s * nx}, u = {w, s + ny * ny * q, -ny};
            float seen = 0, up = 0; int inside = 0; float[] far = new float[1];
            for (int i = 0; i < RAYS; i++) {
                float[] d = dir[i];
                float x = t[0] * d[0] + u[0] * d[1] + nx * d[2], y = t[1] * d[0] + u[1] * d[1] + ny * d[2], z = t[2] * d[0] + u[2] * d[1] + nz * d[2];
                int h = trace(o[0], o[1], o[2], x, y, z, far);
                hits[v * RAYS + i] = h >= 0 ? h : y > 0 ? -1 : -2;
                if (h < 0) { seen++; if (y > 0) up++; }
                if (h >= 0 && far[0] < .6f) { int k = tri[h * 3]; if (n[k * 3] * x + n[k * 3 + 1] * y + n[k * 3 + 2] * z > 0) inside++; }
            }
            buried[v] = inside > RAYS / 3;
            sky[v] = seen / RAYS;
            float sun = 0;
            for (float[] d : suns) { float f = nx * d[0] + ny * d[1] + nz * d[2]; if (f > 0 && trace(o[0], o[1], o[2], d[0], d[1], d[2], far) < 0) sun += f; }
            direct[v] = .3f * up / RAYS + .1f * (seen - up) / RAYS + .7f * sun / open;
        });
        float[] back = new float[nv];
        for (int round = 0; round < BOUNCES; round++) {
            float[] was = back, now = new float[nv];
            IntStream.range(0, nv).parallel().forEach(v -> {
                float sum = 0;
                for (int i = 0; i < RAYS; i++) {
                    int h = hits[v * RAYS + i];
                    if (h >= 0) { float e = 0; for (int k = 0; k < 3; k++) { int c = tri[h * 3 + k]; e += albedo[c] * (direct[c] + was[c]); } sum += e / 3; }
                }
                now[v] = sum / RAYS;
            });
            back = now;
        }
        // A corner that is hidden inside a wall takes its light from its neighbours.
        for (int round = 0; round < 6; round++) {
            float[] s = new float[nv], l = new float[nv]; int[] c = new int[nv];
            for (int i = 0; i < nt; i++) for (int k = 0; k < 3; k++) { int v = all[i * 3 + k]; if (buried[v]) for (int j = 1; j < 3; j++) { int w = all[i * 3 + (k + j) % 3]; if (!buried[w]) { s[v] += sky[w]; l[v] += back[w]; c[v]++; } } }
            boolean more = false;
            for (int v = 0; v < nv; v++) if (buried[v] && c[v] > 0) { sky[v] = s[v] / c[v]; back[v] = l[v] / c[v]; buried[v] = false; more = true; }
            if (!more) break;
        }
        ByteBuffer r = ByteBuffer.allocate(nv * 8).order(ByteOrder.LITTLE_ENDIAN);
        for (int v = 0; v < nv; v++) r.putFloat(sky[v]).putFloat(back[v]);
        Files.write(Path.of(a[1]), r.array());
    }

    static float[] floats(ByteBuffer b, int k) { float[] f = new float[k]; for (int i = 0; i < k; i++) f[i] = b.getFloat(); return f; }

    /** Tree of boxes, split where the triangles' middles are half and half. */
    static void build() {
        order = new int[count]; float[] mid = new float[count * 3];
        for (int i = 0; i < count; i++) { order[i] = i; for (int c = 0; c < 3; c++) mid[i * 3 + c] = (p[tri[i * 3] * 3 + c] + p[tri[i * 3 + 1] * 3 + c] + p[tri[i * 3 + 2] * 3 + c]) / 3; }
        int most = Math.max(2, 2 * count); left = new int[most]; first = new int[most]; size = new int[most]; box = new float[most * 6]; nodes = 1;
        ArrayDeque<int[]> work = new ArrayDeque<>(); work.push(new int[]{0, 0, count});
        while (!work.isEmpty()) {
            int[] w = work.pop(); int node = w[0], from = w[1], to = w[2];
            float[] lo = {1e9f, 1e9f, 1e9f}, hi = {-1e9f, -1e9f, -1e9f}, a = lo.clone(), b = hi.clone();
            for (int i = from; i < to; i++) for (int c = 0; c < 3; c++) {
                float m = mid[order[i] * 3 + c]; a[c] = Math.min(a[c], m); b[c] = Math.max(b[c], m);
                for (int k = 0; k < 3; k++) { float q = p[tri[order[i] * 3 + k] * 3 + c]; lo[c] = Math.min(lo[c], q); hi[c] = Math.max(hi[c], q); }
            }
            System.arraycopy(lo, 0, box, node * 6, 3); System.arraycopy(hi, 0, box, node * 6 + 3, 3);
            int axis = 0; for (int c = 1; c < 3; c++) if (b[c] - a[c] > b[axis] - a[axis]) axis = c;
            if (to - from <= 4 || b[axis] - a[axis] < 1e-6f) { first[node] = from; size[node] = to - from; continue; }
            float cut = (a[axis] + b[axis]) / 2; int i = from, j = to - 1;
            while (i <= j) { if (mid[order[i] * 3 + axis] < cut) i++; else { int s = order[i]; order[i] = order[j]; order[j--] = s; } }
            if (i == from || i == to) i = (from + to) / 2;
            left[node] = nodes; nodes += 2;
            work.push(new int[]{left[node], from, i}); work.push(new int[]{left[node] + 1, i, to});
        }
    }

    static final ThreadLocal<int[]> STACK = ThreadLocal.withInitial(() -> new int[128]);
    static final ThreadLocal<float[]> NEAR = ThreadLocal.withInitial(() -> new float[128]);

    /** Distance at which a ray enters a box, or 1e9 when it misses it. */
    static float enter(int node, float ox, float oy, float oz, float ix, float iy, float iz) {
        int b = node * 6;
        float x0 = (box[b] - ox) * ix, x1 = (box[b + 3] - ox) * ix, y0 = (box[b + 1] - oy) * iy, y1 = (box[b + 4] - oy) * iy, z0 = (box[b + 2] - oz) * iz, z1 = (box[b + 5] - oz) * iz;
        float in = Math.max(Math.max(Math.min(x0, x1), Math.min(y0, y1)), Math.min(z0, z1)), out = Math.min(Math.min(Math.max(x0, x1), Math.max(y0, y1)), Math.max(z0, z1));
        return out < 0 || in > out * 1.00001f + 1e-5f ? 1e9f : Math.max(in, 0);
    }

    /** Nearest triangle along a ray, or -1. */
    static int trace(float ox, float oy, float oz, float dx, float dy, float dz, float[] far) {
        float ix = 1 / (Math.abs(dx) < 1e-9f ? 1e-9f : dx), iy = 1 / (Math.abs(dy) < 1e-9f ? 1e-9f : dy), iz = 1 / (Math.abs(dz) < 1e-9f ? 1e-9f : dz), best = 1e9f;
        int found = -1, top = 0; int[] stack = STACK.get(); float[] near = NEAR.get();
        near[0] = enter(0, ox, oy, oz, ix, iy, iz); if (near[0] > 1e8f) { far[0] = best; return -1; } stack[top++] = 0;
        while (top > 0) {
            int k = stack[--top];
            if (near[top] > best) continue;
            if (size[k] == 0) {                 // the nearer half first: what lies behind a hit need not be looked at
                int l = left[k], r = l + 1; float a = enter(l, ox, oy, oz, ix, iy, iz), b = enter(r, ox, oy, oz, ix, iy, iz);
                if (a > b) { int t = l; l = r; r = t; float u = a; a = b; b = u; }
                if (b < 1e8f && b <= best) { stack[top] = r; near[top++] = b; }
                if (a < 1e8f && a <= best) { stack[top] = l; near[top++] = a; }
                continue;
            }
            for (int i = first[k]; i < first[k] + size[k]; i++) {
                int t = order[i], a = tri[t * 3] * 3, c = tri[t * 3 + 1] * 3, e = tri[t * 3 + 2] * 3;
                float e1x = p[c] - p[a], e1y = p[c + 1] - p[a + 1], e1z = p[c + 2] - p[a + 2], e2x = p[e] - p[a], e2y = p[e + 1] - p[a + 1], e2z = p[e + 2] - p[a + 2];
                float px = dy * e2z - dz * e2y, py = dz * e2x - dx * e2z, pz = dx * e2y - dy * e2x, det = e1x * px + e1y * py + e1z * pz;
                if (Math.abs(det) < 1e-12f) continue;
                float f = 1 / det, tx = ox - p[a], ty = oy - p[a + 1], tz = oz - p[a + 2], u = f * (tx * px + ty * py + tz * pz);
                if (u < 0 || u > 1) continue;
                float qx = ty * e1z - tz * e1y, qy = tz * e1x - tx * e1z, qz = tx * e1y - ty * e1x, v = f * (dx * qx + dy * qy + dz * qz);
                if (v < 0 || u + v > 1) continue;
                float d = f * (e2x * qx + e2y * qy + e2z * qz);
                if (d > 1e-4f && d < best) { best = d; found = t; }
            }
        }
        far[0] = best;
        return found;
    }
}
