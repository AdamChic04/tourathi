package com.tourathi.tourathi.ar

import android.util.Base64
import android.util.Log
import com.google.ar.core.Anchor
import com.google.ar.core.Frame
import com.google.ar.core.Pose
import com.google.ar.core.exceptions.NotYetAvailableException
import java.io.File
import java.util.concurrent.Executors
import java.util.concurrent.atomic.AtomicBoolean
import kotlin.math.atan2
import kotlin.math.sqrt
import org.opencv.android.OpenCVLoader

/**
 * Recognises a monument in the live camera image, off the drawing thread. The landmarks come with
 * the monument, or from a scan this phone made earlier. No image is stored or leaves the phone.
 */
internal class FacadeRecognizer(shipped: ByteArray?, private val scanFile: File, private val pivot: DoubleArray) {
    /**
     * [fix] gives the monument's place as seen from [near], an anchor beside the camera. Recognising takes up to a second and a half,
     * and ARCore may renumber its world meanwhile, so coordinates of an older picture must not be used as they are.
     */
    class Found(val fix: Fix, val time: Long, val learned: Boolean, val near: Anchor)

    private val worker = Executors.newSingleThreadExecutor { Thread(it, "monument-recognition").apply { priority = Thread.MIN_PRIORITY + 1 } }
    private val busy = AtomicBoolean(false)
    @Volatile private var closed = false
    @Volatile var ready = false
        private set
    /** There is something to recognise: a shipped map or an earlier scan. */
    @Volatile var knowsMonument = shipped != null || scanFile.isFile
        private set
    @Volatile var latest: Found? = null
        private set
    /** Spots recorded by the scan that is running, or -1. */
    @Volatile var scanned = -1
        private set
    private var lastSubmit = 0L
    @Volatile private var generation = 0
    private var matcher: LandmarkMatcher? = null
    private var scan: SiteScan? = null

    init {
        worker.execute {
            try {
                check(OpenCVLoader.initLocal()) { "OpenCV is unavailable" }
                val views = ArrayList<LandmarkView>()
                shipped?.let { views += LandmarkView.read(it, false) { s -> Base64.decode(s, Base64.DEFAULT) } }
                if (scanFile.isFile) try {
                    views += LandmarkView.read(scanFile.readBytes(), true) { s -> Base64.decode(s, Base64.DEFAULT) }
                } catch (e: Exception) { Log.w(TAG, "Earlier scan unusable", e); scanFile.delete(); knowsMonument = shipped != null }
                matcher = LandmarkMatcher(views)
                ready = true
            } catch (e: Exception) { Log.w(TAG, "Recognition unavailable", e); knowsMonument = false }
            catch (e: LinkageError) { Log.w(TAG, "Recognition unavailable", e); knowsMonument = false }
        }
    }

    fun startScan() = worker.execute { scan?.close(); scan = matcher?.let { SiteScan(it, SiteScan.Limits()) }; scanned = if (scan == null) -1 else 0 }

    /** Ends the scan. It is saved, and used at once, when enough was recorded. */
    fun finishScan(done: (Boolean) -> Unit) = worker.execute {
        val s = scan; scan = null; scanned = -1
        var saved = false
        if (s != null && s.views.size >= 2) try {
            scanFile.parentFile?.mkdirs()
            val part = File(scanFile.path + ".part")
            part.writeBytes(LandmarkView.write(s.views) { Base64.encodeToString(it, Base64.NO_WRAP) })
            saved = part.renameTo(scanFile) || (scanFile.delete() && part.renameTo(scanFile))
            if (saved) { s.views.forEach { matcher?.add(it) }; knowsMonument = true }
        } catch (e: Exception) { Log.w(TAG, "Scan not saved", e) }
        s?.close()
        done(saved)
    }

    /**
     * Call from the GL thread while ARCore is tracking. Copies the image and returns at once.
     * [monument] is where the monument stands now, needed only while scanning.
     */
    fun submit(frame: Frame, now: Long, intervalMs: Long, monument: Placement?, near: Anchor) {
        val scanning = scanned >= 0 && monument != null
        if (!ready || closed || (!knowsMonument && !scanning) || now - lastSubmit < (if (scanning) 500 else intervalMs) || !busy.compareAndSet(false, true)) return
        lastSubmit = now
        val asked = generation; val from = near.pose.upright()
        try {
            val camera = frame.camera.pose
            val focal = frame.camera.imageIntrinsics.focalLength
            val principal = frame.camera.imageIntrinsics.principalPoint
            val step: Int; val w: Int; val h: Int; val bytes: ByteArray
            frame.acquireCameraImage().use { image ->
                step = maxOf(1, Math.round(image.width / 960f))
                w = image.width / step; h = image.height / step
                val plane = image.planes[0]
                bytes = shrink(plane.buffer, plane.rowStride, plane.pixelStride, w, h, step)
            }
            // Pixel centres shift when pixels are averaged in blocks.
            val shift = (step - 1) / 2.0
            val lens = Lens(focal[0].toDouble() / step, focal[1].toDouble() / step, (principal[0] - shift) / step, (principal[1] - shift) / step)
            worker.execute {
                try { if (!closed) look(bytes, w, h, lens, camera, now, monument) { fix, learned ->
                    val found = Found(fix.copy(placement = from.inverse().then(fix.placement)), now, learned, near)
                    synchronized(this) { if (asked == generation) latest = found }
                } }
                catch (e: Exception) { Log.w(TAG, "Recognition failed", e) }
                finally { busy.set(false) }
            }
        } catch (_: NotYetAvailableException) { busy.set(false) }
        catch (e: Exception) { Log.w(TAG, "Camera image unavailable", e); busy.set(false) }
    }

    private fun look(bytes: ByteArray, w: Int, h: Int, lens: Lens, camera: Pose, now: Long, monument: Placement?, found: (Fix, Boolean) -> Unit) {
        val m = matcher ?: return
        val features = m.describe(bytes, w, h)
        var keep = false
        try {
            val s = scan
            if (s != null && monument != null) {
                val stand = stand(camera, monument)
                if (s.wants(stand)) { keep = true; s.add(stand, lens, features); scanned = s.views.size }
                return
            }
            val located = m.locate(features, lens) ?: return
            val fix = fix(located, lens, camera) ?: return
            found(fix, located.learned)
        } finally { if (!keep) features.descriptors.release() }
    }

    private fun fix(l: LandmarkMatcher.Located, lens: Lens, camera: Pose): Fix? {
        val start = Upright.start(l.rotation, l.translation, camera) ?: return null
        val seen = l.model.indices.map { i ->
            val p = l.image[i]
            val x = (p.x - lens.cx) / lens.fx; val y = (p.y - lens.cy) / lens.fy; val n = sqrt(x * x + y * y + 1)
            val d = camera.rotateVector(floatArrayOf((x / n).toFloat(), (-y / n).toFloat(), (-1 / n).toFloat()))
            Seen(l.model[i].x, l.model[i].y, l.model[i].z, d[0].toDouble(), d[1].toDouble(), d[2].toDouble())
        }
        return GravityFit.solve(seen, camera.tx().toDouble(), camera.ty().toDouble(), camera.tz().toDouble(), start, pivot)
            ?.takeIf { it.errorDegrees < .35 && it.sdMetres < 1.5 && it.sdDegrees < 5 }
    }

    /** The phone's place and orientation in the monument frame, in OpenCV camera axes. */
    private fun stand(camera: Pose, m: Placement): SiteScan.Stand {
        val c = kotlin.math.cos(m.yaw); val s = kotlin.math.sin(m.yaw)
        fun back(x: Double, z: Double) = Pair(c * x - s * z, s * x + c * z)
        val (x, z) = back(camera.tx() - m.x, camera.tz() - m.z)
        val r = DoubleArray(9)
        for ((column, axis) in listOf(floatArrayOf(1f, 0f, 0f), floatArrayOf(0f, -1f, 0f), floatArrayOf(0f, 0f, -1f)).withIndex()) {
            val v = camera.rotateVector(axis); val (vx, vz) = back(v[0].toDouble(), v[2].toDouble())
            r[column] = vx; r[3 + column] = v[1].toDouble(); r[6 + column] = vz
        }
        return SiteScan.Stand(x, camera.ty() - m.y, z, r)
    }

    /** Also drops the answer to a picture that is still being looked at. */
    fun forget() = synchronized(this) { generation++; latest = null }

    fun deleteScan() = worker.execute {
        scanFile.delete()
        matcher?.let { it.dropLearned(); knowsMonument = it.size > 0 }
        latest = null
    }

    fun close() {
        closed = true
        worker.execute { scan?.close(); matcher?.close() }
        worker.shutdown()
    }

    companion object {
        const val TAG = "TouRathiAR"

        /** Averages blocks of pixels. Skipping pixels instead would add false detail and lose matches. */
        fun shrink(data: java.nio.ByteBuffer, rowStride: Int, pixelStride: Int, w: Int, h: Int, step: Int): ByteArray {
            val out = ByteArray(w * h); val row = ByteArray(minOf(rowStride, data.capacity())); val sums = IntArray(w)
            val view = data.duplicate()
            for (y in 0 until h) {
                sums.fill(0)
                for (k in 0 until step) {
                    val at = (y * step + k) * rowStride
                    view.position(at)
                    val length = minOf(row.size, view.remaining()); view.get(row, 0, length)
                    for (x in 0 until w) for (j in 0 until step) sums[x] += row[(x * step + j) * pixelStride].toInt() and 255
                }
                for (x in 0 until w) out[y * w + x] = (sums[x] / (step * step)).toByte()
            }
            return out
        }
    }
}

/** An anchor's or camera's place, without any lean. */
internal fun Pose.upright(): Placement {
    val right = rotateVector(floatArrayOf(1f, 0f, 0f))
    return Placement(atan2(-right[2].toDouble(), right[0].toDouble()), tx().toDouble(), ty().toDouble(), tz().toDouble())
}

/** Reads a level placement out of a free camera pose. */
internal object Upright {
    /** Null when the solution leans, which means the matches were wrong: monuments stand upright. */
    fun start(r: DoubleArray, t: DoubleArray, camera: Pose): Placement? {
        fun world(x: Double, y: Double, z: Double) = camera.rotateVector(floatArrayOf(x.toFloat(), (-y).toFloat(), (-z).toFloat()))
        val up = world(r[1], r[4], r[7])
        if (up[1] < cosLean) return null
        val right = world(r[0], r[3], r[6])
        val origin = world(t[0], t[1], t[2])
        return Placement(atan2(-right[2].toDouble(), right[0].toDouble()), (origin[0] + camera.tx()).toDouble(),
            (origin[1] + camera.ty()).toDouble(), (origin[2] + camera.tz()).toDouble())
    }
    private val cosLean = kotlin.math.cos(Math.toRadians(8.0)).toFloat()
}
