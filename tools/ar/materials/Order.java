import java.nio.*;
import java.nio.file.*;
import java.util.Arrays;

/** Puts the triangles of each range in an order that lets a phone reuse the corners it has just worked out (Sander and others 2007, "Tipsify").
 *  in: vertices, triangles, ranges r, r end positions in triangles, indices. out: indices. */
public class Order {
    public static void main(String[] a) throws Exception {
        IntBuffer b = ByteBuffer.wrap(Files.readAllBytes(Path.of(a[0]))).order(ByteOrder.LITTLE_ENDIAN).asIntBuffer();
        int nv = b.get(), nt = b.get(), nr = b.get(); int[] ends = new int[nr]; b.get(ends); int[] f = new int[nt * 3]; b.get(f);
        ByteBuffer out = ByteBuffer.allocate(nt * 12).order(ByteOrder.LITTLE_ENDIAN); int from = 0;
        for (int end : ends) { for (int i : tipsify(Arrays.copyOfRange(f, from * 3, end * 3), nv, 16)) out.putInt(i); from = end; }
        Files.write(Path.of(a[1]), out.array());
    }

    static int[] tipsify(int[] f, int nv, int cache) {
        int nt = f.length / 3; int[] start = new int[nv + 1], live = new int[nv], when = new int[nv], out = new int[f.length], stack = new int[f.length + 1];
        for (int v : f) { start[v + 1]++; live[v]++; }
        for (int i = 0; i < nv; i++) start[i + 1] += start[i];
        int[] at = start.clone(), use = new int[f.length]; for (int i = 0; i < f.length; i++) use[at[f[i]]++] = i / 3;
        boolean[] done = new boolean[nt]; int time = cache + 1, cursor = 0, k = 0, top = 0, fan = nt > 0 ? f[0] : -1;
        while (fan >= 0) {
            int first = top;
            for (int i = start[fan]; i < start[fan + 1]; i++) { int t = use[i]; if (done[t]) continue; done[t] = true;
                for (int c = 0; c < 3; c++) { int v = f[t * 3 + c]; out[k++] = v; stack[top++] = v; live[v]--; if (time - when[v] > cache) when[v] = time++; } }
            int best = -1, score = -1;
            for (int i = first; i < top; i++) { int v = stack[i]; if (live[v] <= 0) continue; int p = time - when[v] + 2 * live[v] <= cache ? time - when[v] : 0; if (p > score) { score = p; best = v; } }
            if (best < 0) { while (top > 0 && best < 0) { int v = stack[--top]; if (live[v] > 0) best = v; } while (best < 0 && cursor < nv) { if (live[cursor] > 0) best = cursor; cursor++; } }
            fan = best;
        }
        return out;
    }
}
