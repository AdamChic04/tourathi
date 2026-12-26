package com.tourathi.tourathi.ar

import kotlin.math.hypot
import kotlin.math.sqrt
import org.json.JSONArray
import org.json.JSONObject
import org.opencv.calib3d.Calib3d
import org.opencv.core.CvType
import org.opencv.core.Mat
import org.opencv.core.MatOfDMatch
import org.opencv.core.MatOfDouble
import org.opencv.core.MatOfKeyPoint
import org.opencv.core.MatOfPoint2f
import org.opencv.core.MatOfPoint3f
import org.opencv.core.Point
import org.opencv.core.Point3
import org.opencv.features2d.FlannBasedMatcher
import org.opencv.features2d.SIFT

/** One picture's worth of recognisable details with their positions on the monument. */
internal class LandmarkView(val points: List<Point3>, val descriptors: ByteArray, val learned: Boolean = false) {
    companion object {
        const val WIDTH = 128
        const val MAX_POINTS = 5000

        fun read(file: ByteArray, learned: Boolean, decode: (String) -> ByteArray): List<LandmarkView> {
            val refs = JSONObject(String(file, Charsets.UTF_8)).getJSONArray("references")
            require(refs.length() in 1..32)
            return (0 until refs.length()).map { i ->
                val ref = refs.getJSONObject(i)
                val xyz = ref.getJSONArray("xyz")
                val descriptors = decode(ref.getString("descriptors"))
                require(xyz.length() in 30..MAX_POINTS && descriptors.size == xyz.length() * WIDTH)
                LandmarkView((0 until xyz.length()).map { j ->
                    val p = xyz.getJSONArray(j)
                    Point3(p.getDouble(0), p.getDouble(1), p.getDouble(2))
                }, descriptors, learned)
            }
        }

        fun write(views: List<LandmarkView>, encode: (ByteArray) -> String): ByteArray {
            fun short(v: Double) = Math.round(v * 1000) / 1000.0
            val refs = JSONArray()
            for (v in views) refs.put(JSONObject().put("descriptors", encode(v.descriptors))
                .put("xyz", JSONArray().also { a -> v.points.forEach { a.put(JSONArray().put(short(it.x)).put(short(it.y)).put(short(it.z))) } }))
            return JSONObject().put("references", refs).toString().toByteArray()
        }
    }
}

/** Camera calibration for an image of a given size, in pixels. */
internal class Lens(val fx: Double, val fy: Double, val cx: Double, val cy: Double)

/** Details found in one camera image. */
internal class Features(val points: Array<Point>, val descriptors: Mat, val width: Int, val height: Int)

/**
 * Finds the camera's position from one image: SIFT features are matched to known 3D landmarks, then
 * a RANSAC perspective-n-point solve removes the false matches. Uses OpenCV only, so the same code
 * runs on the phone and in the desktop tests.
 */
internal class LandmarkMatcher(views: List<LandmarkView>) {
    /** Row-major rotation and translation from the monument to an OpenCV camera (x right, y down, z forward). */
    class Located(val rotation: DoubleArray, val translation: DoubleArray, val model: List<Point3>, val image: List<Point>,
                  val errorPixels: Double, val learned: Boolean)

    private val detector = SIFT.create(2200, 3, .018)
    private val references = ArrayList<Pair<LandmarkView, FlannBasedMatcher>>()

    init { views.forEach(::add) }

    fun add(view: LandmarkView) {
        val floats = floats(view.descriptors, view.points.size)
        references += view to FlannBasedMatcher.create().apply { add(listOf(floats)); train() }
    }

    val size get() = references.size

    /** Forgets what this phone learned by itself and keeps the map that came with the monument. */
    fun dropLearned() { references.filter { it.first.learned }.forEach { it.second.clear(); references.remove(it) } }

    fun describe(bytes: ByteArray, w: Int, h: Int): Features {
        val gray = Mat(h, w, CvType.CV_8UC1); val keys = MatOfKeyPoint(); val described = Mat(); val mask = Mat()
        gray.put(0, 0, bytes)
        detector.detectAndCompute(gray, mask, keys, described)
        val points = keys.toArray().map { it.pt }.toTypedArray()
        listOf(gray, keys, mask).forEach { it.release() }
        return Features(points, described, w, h)
    }

    /** The best-supported position, or null when the evidence is weak. */
    fun locate(live: Features, lens: Lens): Located? {
        if (live.descriptors.rows() < 30) return null
        val k = Mat.eye(3, 3, CvType.CV_64F); val none = MatOfDouble()
        k.put(0, 0, lens.fx, 0.0, lens.cx, 0.0, lens.fy, lens.cy, 0.0, 0.0, 1.0)
        try {
            var best: Located? = null
            val pooled = LinkedHashMap<Int, Pair<Point3, Float>>()
            for ((view, matcher) in references) {
                val good = match(matcher, live.descriptors)
                // Views overlap, so every view may add support for the same picture.
                for (m in good) if ((pooled[m.queryIdx]?.second ?: 9e9f) > m.distance) pooled[m.queryIdx] = view.points[m.trainIdx] to m.distance
                if (good.size < 30) continue
                val found = solve(good.map { view.points[it.trainIdx] }, good.map { live.points[it.queryIdx] }, k, none, live, view.learned)
                if (found != null && found.model.size > (best?.model?.size ?: 0)) best = found
            }
            if (references.size > 1 && pooled.size >= 30) {
                val all = pooled.entries.toList()
                val found = solve(all.map { it.value.first }, all.map { live.points[it.key] }, k, none, live, references.all { it.first.learned })
                if (found != null && found.model.size > (best?.model?.size ?: 0)) best = found
            }
            return best
        } finally { k.release(); none.release() }
    }

    private fun solve(model: List<Point3>, image: List<Point>, k: Mat, distortion: MatOfDouble, live: Features, learned: Boolean): Located? {
        val points = MatOfPoint3f(*model.toTypedArray()); val pixels = MatOfPoint2f(*image.toTypedArray())
        val r = Mat(); val t = Mat(); val inliers = Mat(); val rotation = Mat(); val projected = MatOfPoint2f()
        var kept: MatOfPoint3f? = null; var keptPixels: MatOfPoint2f? = null
        val scale = live.width / 640f
        try {
            if (!Calib3d.solvePnPRansac(points, pixels, k, distortion, r, t, false, 300, 4f * scale.coerceAtMost(1.5f), .995, inliers, Calib3d.SOLVEPNP_SQPNP)) return null
            val count = inliers.rows()
            if (count < MIN_INLIERS || count < model.size * .35) return null
            val index = IntArray(count).also { inliers.get(0, 0, it) }
            // A cluster in one corner cannot fix a whole building.
            val xs = index.map { image[it].x }; val ys = index.map { image[it].y }
            if (xs.max() - xs.min() < live.width * .12 || ys.max() - ys.min() < live.height * .10) return null
            kept = MatOfPoint3f(*index.map { model[it] }.toTypedArray())
            keptPixels = MatOfPoint2f(*index.map { image[it] }.toTypedArray())
            Calib3d.solvePnPRefineLM(kept, keptPixels, k, distortion, r, t)
            Calib3d.projectPoints(kept, r, t, k, distortion, projected)
            val seen = projected.toArray()
            val error = index.indices.map { hypot(seen[it].x - image[index[it]].x, seen[it].y - image[index[it]].y) }.sorted()[count / 2]
            if (!error.isFinite() || error > 2.5 * scale.coerceAtMost(1.5f)) return null
            Calib3d.Rodrigues(r, rotation)
            val m = DoubleArray(9).also { rotation.get(0, 0, it) }; val v = DoubleArray(3).also { t.get(0, 0, it) }
            if (v.any { !it.isFinite() }) return null
            return Located(m, v, index.map { model[it] }, index.map { image[it] }, error, learned)
        } finally {
            listOf(points, pixels, r, t, inliers, rotation, projected).forEach { it.release() }
            kept?.release(); keptPixels?.release()
        }
    }

    fun close() { references.forEach { it.second.clear() }; references.clear(); detector.clear() }

    companion object {
        const val MIN_INLIERS = 32
        private const val RATIO = .76f

        fun floats(bytes: ByteArray, rows: Int): Mat {
            val packed = Mat(rows, LandmarkView.WIDTH, CvType.CV_8U); packed.put(0, 0, bytes)
            return Mat().also { packed.convertTo(it, CvType.CV_32F); packed.release() }
        }

        /** Matches that are clearly better than the runner-up, each landmark used once. */
        fun match(matcher: FlannBasedMatcher, live: Mat): List<org.opencv.core.DMatch> {
            val pairs = ArrayList<MatOfDMatch>()
            matcher.knnMatch(live, pairs, 2)
            val good = pairs.map { it.toArray() }.filter { it.size == 2 && it[0].distance < RATIO * it[1].distance }
                .map { it[0] }.sortedBy { it.distance }.distinctBy { it.trainIdx }
            pairs.forEach { it.release() }
            return good
        }
    }
}

/**
 * Learns what a site looks like while it is correctly aligned, so that later the phone recognises it
 * without any marking. A detail seen from two places is given its 3D position by triangulation.
 * Only these points and their numeric descriptions are kept, never a picture.
 */
internal class SiteScan(private val detector: LandmarkMatcher, private val limits: Limits) {
    /** Box in the monument frame outside which points are ignored. */
    class Limits(val side: Double = 60.0, val below: Double = 12.0, val above: Double = 45.0)
    /** Camera position and row-major rotation (camera to monument), in OpenCV camera axes. */
    class Stand(val x: Double, val y: Double, val z: Double, val rotation: DoubleArray)
    private class Frame(val stand: Stand, val lens: Lens, val features: Features)

    private val frames = ArrayDeque<Frame>()
    val views = ArrayList<LandmarkView>()
    val points get() = views.sumOf { it.points.size }

    /** A useful new spot is far enough from the last one for triangulation, but still overlaps it. */
    fun wants(stand: Stand): Boolean {
        val last = frames.lastOrNull() ?: return true
        return apart(last.stand, stand) >= STEP && views.size < MAX_VIEWS
    }

    fun add(stand: Stand, lens: Lens, features: Features): Boolean {
        val frame = Frame(stand, lens, features)
        val matched = HashMap<Int, DoubleArray>()
        for (old in frames) {
            val matcher = FlannBasedMatcher.create().apply { add(listOf(old.features.descriptors)); train() }
            for (m in LandmarkMatcher.match(matcher, features.descriptors)) {
                if (m.queryIdx in matched) continue
                val p = Triangulate.point(ray(frame, m.queryIdx), ray(old, m.trainIdx)) ?: continue
                if (kotlin.math.abs(p[0]) < limits.side && kotlin.math.abs(p[2]) < limits.side && p[1] in -limits.below..limits.above) matched[m.queryIdx] = p
            }
            matcher.clear()
        }
        frames.addLast(frame)
        if (frames.size > KEEP) frames.removeFirst().features.descriptors.release()
        if (matched.size < MIN_POINTS) return false
        val rows = matched.keys.sorted().take(LandmarkView.MAX_POINTS)
        val bytes = ByteArray(rows.size * LandmarkView.WIDTH); val row = FloatArray(LandmarkView.WIDTH)
        rows.forEachIndexed { i, r ->
            features.descriptors.get(r, 0, row)
            for (c in row.indices) bytes[i * LandmarkView.WIDTH + c] = row[c].toInt().coerceIn(0, 255).toByte()
        }
        views += LandmarkView(rows.map { val p = matched[it]!!; Point3(p[0], p[1], p[2]) }, bytes, true)
        return true
    }

    private fun ray(f: Frame, i: Int): Triangulate.Ray {
        val p = f.features.points[i]
        val x = (p.x - f.lens.cx) / f.lens.fx; val y = (p.y - f.lens.cy) / f.lens.fy
        val n = sqrt(x * x + y * y + 1); val r = f.stand.rotation
        return Triangulate.Ray(f.stand.x, f.stand.y, f.stand.z,
            (r[0] * x + r[1] * y + r[2]) / n, (r[3] * x + r[4] * y + r[5]) / n, (r[6] * x + r[7] * y + r[8]) / n)
    }

    private fun apart(a: Stand, b: Stand) = sqrt((a.x - b.x) * (a.x - b.x) + (a.y - b.y) * (a.y - b.y) + (a.z - b.z) * (a.z - b.z))

    fun close() { frames.forEach { it.features.descriptors.release() }; frames.clear() }

    companion object {
        const val STEP = 1.5
        const val MIN_POINTS = 60
        const val MAX_VIEWS = 14
        private const val KEEP = 4
    }
}
