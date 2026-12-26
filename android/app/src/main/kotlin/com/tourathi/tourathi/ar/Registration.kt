package com.tourathi.tourathi.ar

import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.atan2
import kotlin.math.cos
import kotlin.math.exp
import kotlin.math.hypot
import kotlin.math.max
import kotlin.math.sin
import kotlin.math.sqrt

/**
 * Where a monument stands in the ARCore world. ARCore keeps +Y vertical, so only the
 * facing (yaw about +Y) and the position are unknown. Scale is always 1: models are in metres.
 */
internal data class Placement(val yaw: Double, val x: Double, val y: Double, val z: Double) {
    fun worldX(lx: Double, lz: Double) = cos(yaw) * lx + sin(yaw) * lz + x
    fun worldZ(lx: Double, lz: Double) = -sin(yaw) * lx + cos(yaw) * lz + z

    /** Column-major, as OpenGL expects. */
    fun toMatrix(out: FloatArray) {
        out.fill(0f)
        val c = cos(yaw).toFloat()
        val s = sin(yaw).toFloat()
        out[0] = c; out[2] = -s
        out[5] = 1f
        out[8] = s; out[10] = c
        out[12] = x.toFloat(); out[13] = y.toFloat(); out[14] = z.toFloat(); out[15] = 1f
    }

    /** The same place followed by [o], which is given in this placement's own frame. */
    fun then(o: Placement) = Placement(wrapAngle(yaw + o.yaw), worldX(o.x, o.z), y + o.y, worldZ(o.x, o.z))

    /** Where a world point lies in this placement's frame. */
    fun localOf(wx: Double, wy: Double, wz: Double): DoubleArray {
        val dx = wx - x; val dz = wz - z
        return doubleArrayOf(cos(yaw) * dx - sin(yaw) * dz, wy - y, sin(yaw) * dx + cos(yaw) * dz)
    }

    /** The way back: `p.inverse().then(q)` is where q stands as seen from p. */
    fun inverse(): Placement { val o = localOf(0.0, 0.0, 0.0); return Placement(-yaw, o[0], o[1], o[2]) }

    fun distanceTo(o: Placement) = sqrt((x - o.x) * (x - o.x) + (y - o.y) * (y - o.y) + (z - o.z) * (z - o.z))
}

internal fun wrapAngle(a: Double): Double {
    var r = (a + PI) % (2 * PI)
    if (r < 0) r += 2 * PI
    return r - PI
}

/** A surviving feature with a published position in the monument's own frame. */
internal data class Landmark(val id: String, val x: Double, val y: Double, val z: Double, val radius: Double = 0.0)

/** The visitor aimed the phone along this ray (ARCore world, metres) at a landmark. */
internal data class Sighting(
    val landmark: Int, val floor: Boolean,
    val ox: Double, val oy: Double, val oz: Double,
    val dx: Double, val dy: Double, val dz: Double
)

internal enum class Fit { GOOD, FAIR, POOR }

internal data class RegistrationResult(
    val placement: Placement, val fit: Fit,
    /** Disagreement between the sightings and the published plan. */
    val rmsDegrees: Double,
    /** Expected 1-sigma errors, from the geometry of the sightings. */
    val yawSdDegrees: Double, val positionSdMetres: Double,
    /** Nine in ten alignments are expected to be closer than this at every mark, if the aiming was careful. */
    val withinMetres: Double,
    /** Two different placements explain the sightings almost equally well. */
    val ambiguous: Boolean,
    /** The sighting with the largest disagreement, as an index of the list given to solve. It names the wrong mark reliably only
     * when the marks were taken from two spots: from one spot every mistake looks alike. */
    val worst: Int,
    /** How far apart in height the feet are that were aimed at, metres. 0 when only one was. */
    val heightGap: Double = 0.0
)

/**
 * Finds the placement from sightings of vertical column axes and of the floor beside them.
 *
 * Axes are used rather than column feet because rubble hides some feet at the site. An axis
 * constrains only the compass direction from the phone, so height comes from the floor sightings.
 * Sightings can come from several standing points; ARCore supplies the movement between them,
 * which is what makes facing and distance well determined.
 */
internal object Registration {
    const val AIM_SD_DEGREES = 0.2
    /** Careful marking stays below this at every monument; a mark on the wrong stone usually does not. Both rates: CatalogueTest. */
    const val MAX_RMS_DEGREES = 0.4
    /** Two feet that differ by more than this mean that one of them is probably buried or hidden. */
    const val MAX_HEIGHT_GAP = 0.15
    /** The 90% point is 1.65 for an error in one direction and 1.52 for one in two; the rest is for taking the worst of the marks (four, or six at Dharih). Checked in CatalogueTest. */
    private const val NINE_IN_TEN = 1.9

    fun solve(landmarks: List<Landmark>, sightings: List<Sighting>): RegistrationResult? {
        val axes = sightings.filter { !it.floor && hypot(it.dx, it.dz) > 0.05 }
        val floors = sightings.filter { it.floor && hypot(it.dx, it.dz) > 0.05 }
        if (axes.map { it.landmark }.distinct().size < 4 || floors.isEmpty()) return null
        if (sightings.any { it.landmark !in landmarks.indices }) return null

        val candidates = ArrayList<Pair<DoubleArray, Double>>()
        for (degrees in -180 until 180 step 10) {
            val p = refine(landmarks, axes, start(landmarks, axes, Math.toRadians(degrees.toDouble())) ?: continue)
                ?: continue
            if (!plausible(p, landmarks, axes)) continue
            candidates += p to rms(landmarks, axes, p)
        }
        candidates.sortBy { it.second }
        val (best, error) = candidates.firstOrNull() ?: return null
        val rival = candidates.firstOrNull { (p, _) ->
            abs(wrapAngle(p[0] - best[0])) > Math.toRadians(8.0) || hypot(p[1] - best[1], p[2] - best[2]) > 1.5
        }
        val noise = Math.toRadians(AIM_SD_DEGREES)
        val ambiguous = rival != null && rival.second < max(1.5 * error, 1.2 * noise)

        val covariance = covariance(landmarks, axes, best) ?: return null
        val sd = max(noise, error)
        val yawSd = Math.toDegrees(sd * sqrt(covariance[0]))
        val positionSd = sd * sqrt(covariance[4] + covariance[8])
        val within = NINE_IN_TEN * sd * landmarks.maxOf { sqrt(spread(covariance, best[0], it)) }
        // Each foot counts once, however many times it was aimed at.
        val heights = floors.groupBy { it.landmark }.values.map { same -> same.map { s ->
            val m = landmarks[s.landmark]
            val p = Placement(best[0], best[1], 0.0, best[2])
            // The visible foot of a round column is one radius closer than its axis.
            val reach = hypot(p.worldX(m.x, m.z) - s.ox, p.worldZ(m.x, m.z) - s.oz) - m.radius
            s.oy + reach * s.dy / hypot(s.dx, s.dz) - m.y
        }.average() }
        val rmsDegrees = Math.toDegrees(error)
        val fit = when {
            ambiguous || rmsDegrees > MAX_RMS_DEGREES || yawSd > 4 || positionSd > 0.8 -> Fit.POOR
            yawSd > 1.5 || positionSd > 0.3 -> Fit.FAIR
            else -> Fit.GOOD
        }
        val worst = sightings.indexOf(axes.maxByOrNull { abs(residual(landmarks, it, best)) }!!)
        return RegistrationResult(Placement(best[0], best[1], heights.average(), best[2]), fit,
            rmsDegrees, yawSd, positionSd, within, ambiguous, worst, heights.max() - heights.min())
    }

    private fun residual(marks: List<Landmark>, s: Sighting, p: DoubleArray): Double {
        val m = marks[s.landmark]
        val qx = cos(p[0]) * m.x + sin(p[0]) * m.z + p[1] - s.ox
        val qz = -sin(p[0]) * m.x + cos(p[0]) * m.z + p[2] - s.oz
        return wrapAngle(atan2(qx, -qz) - atan2(s.dx, -s.dz))
    }

    private fun jacobian(marks: List<Landmark>, s: Sighting, p: DoubleArray): DoubleArray {
        val m = marks[s.landmark]
        val c = cos(p[0]); val n = sin(p[0])
        val qx = c * m.x + n * m.z + p[1] - s.ox
        val qz = -n * m.x + c * m.z + p[2] - s.oz
        val r2 = max(qx * qx + qz * qz, 1e-6)
        val ax = -qz / r2; val az = qx / r2
        return doubleArrayOf(ax * (-n * m.x + c * m.z) + az * (-c * m.x - n * m.z), ax, az)
    }

    private fun rms(marks: List<Landmark>, axes: List<Sighting>, p: DoubleArray) =
        sqrt(axes.sumOf { val r = residual(marks, it, p); r * r } / axes.size)

    /** For a fixed facing, the position follows from a linear least-squares problem. */
    private fun start(marks: List<Landmark>, axes: List<Sighting>, yaw: Double): DoubleArray? {
        var aa = 0.0; var ab = 0.0; var bb = 0.0; var ra = 0.0; var rb = 0.0
        for (s in axes) {
            val h = hypot(s.dx, s.dz)
            val dx = s.dx / h; val dz = s.dz / h
            val m = marks[s.landmark]
            val qx = cos(yaw) * m.x + sin(yaw) * m.z - s.ox
            val qz = -sin(yaw) * m.x + cos(yaw) * m.z - s.oz
            val rhs = -(dz * qx - dx * qz)
            aa += dz * dz; ab += -dz * dx; bb += dx * dx
            ra += dz * rhs; rb += -dx * rhs
        }
        val det = aa * bb - ab * ab
        if (abs(det) < 1e-9) return null
        return doubleArrayOf(yaw, (bb * ra - ab * rb) / det, (aa * rb - ab * ra) / det)
    }

    /** Levenberg-Marquardt on the aiming angles. */
    private fun refine(marks: List<Landmark>, axes: List<Sighting>, start: DoubleArray): DoubleArray? {
        var p = start
        var cost = rms(marks, axes, p)
        var damping = 1e-3
        repeat(40) {
            val h = DoubleArray(9); val g = DoubleArray(3)
            for (s in axes) {
                val r = residual(marks, s, p); val j = jacobian(marks, s, p)
                for (a in 0..2) { g[a] -= j[a] * r; for (b in 0..2) h[a * 3 + b] += j[a] * j[b] }
            }
            for (a in 0..2) h[a * 4] = h[a * 4] * (1 + damping) + 1e-15
            val inverse = invert(h) ?: return null
            val step = DoubleArray(3) { a -> (0..2).sumOf { b -> inverse[a * 3 + b] * g[b] } }
            val next = doubleArrayOf(wrapAngle(p[0] + step[0]), p[1] + step[1], p[2] + step[2])
            val nextCost = rms(marks, axes, next)
            if (nextCost <= cost) {
                val done = abs(step[0]) < 1e-9 && abs(step[1]) < 1e-7 && abs(step[2]) < 1e-7
                p = next; cost = nextCost; damping = max(damping / 5, 1e-9)
                if (done) return p
            } else damping *= 8
        }
        return p.takeIf { v -> v.all { it.isFinite() } }
    }

    /**
     * Rejects mirror solutions: the visitor stands on the front side of the marks and faces them. Measured from the marks,
     * not from the model's origin, because inside a court the visitor can stand beside or behind the origin.
     */
    private fun plausible(p: DoubleArray, marks: List<Landmark>, axes: List<Sighting>) = axes.all { s ->
        val m = marks[s.landmark]
        val qx = cos(p[0]) * m.x + sin(p[0]) * m.z + p[1] - s.ox
        val qz = -sin(p[0]) * m.x + cos(p[0]) * m.z + p[2] - s.oz
        val inFront = sin(p[0]) * (s.ox - p[1]) + cos(p[0]) * (s.oz - p[2]) - marks.sumOf { it.z } / marks.size
        qx * s.dx + qz * s.dz > 0 && inFront > 1.0 && hypot(qx, qz) in 1.0..200.0
    }

    /** Horizontal variance at a mark: errors of facing and position combined, which partly cancel or add up. */
    private fun spread(c: DoubleArray, yaw: Double, m: Landmark): Double {
        val x = -sin(yaw) * m.x + cos(yaw) * m.z; val z = -cos(yaw) * m.x - sin(yaw) * m.z
        return max(0.0, x * x * c[0] + 2 * x * c[1] + c[4]) + max(0.0, z * z * c[0] + 2 * z * c[2] + c[8])
    }

    /** Inverse normal matrix of facing, x and z: variances per squared radian of aiming error. */
    private fun covariance(marks: List<Landmark>, axes: List<Sighting>, p: DoubleArray): DoubleArray? {
        val h = DoubleArray(9)
        for (s in axes) {
            val j = jacobian(marks, s, p)
            for (a in 0..2) for (b in 0..2) h[a * 3 + b] += j[a] * j[b]
        }
        val i = invert(h) ?: return null
        return i.takeIf { v -> v.all { it.isFinite() } && v[0] > 0 && v[4] > 0 && v[8] > 0 }
    }

    private fun invert(m: DoubleArray): DoubleArray? {
        val a = m[4] * m[8] - m[5] * m[7]
        val b = m[5] * m[6] - m[3] * m[8]
        val c = m[3] * m[7] - m[4] * m[6]
        val det = m[0] * a + m[1] * b + m[2] * c
        if (!det.isFinite() || abs(det) < 1e-30) return null
        return doubleArrayOf(
            a / det, (m[2] * m[7] - m[1] * m[8]) / det, (m[1] * m[5] - m[2] * m[4]) / det,
            b / det, (m[0] * m[8] - m[2] * m[6]) / det, (m[2] * m[3] - m[0] * m[5]) / det,
            c / det, (m[1] * m[6] - m[0] * m[7]) / det, (m[0] * m[4] - m[1] * m[3]) / det)
    }
}

/**
 * ARCore refines each anchor separately, and content more than about 8 m from its anchor can
 * swing. A 28 m facade therefore gets several anchors, and one rigid placement is fitted to them.
 */
internal object AnchorFusion {
    data class Point(val lx: Double, val ly: Double, val lz: Double, val wx: Double, val wy: Double, val wz: Double)
    data class Result(val placement: Placement, val spreadMetres: Double)

    fun fit(points: List<Point>): Result? {
        if (points.size < 2) return null
        val n = points.size
        val lx = points.sumOf { it.lx } / n; val ly = points.sumOf { it.ly } / n; val lz = points.sumOf { it.lz } / n
        val wx = points.sumOf { it.wx } / n; val wy = points.sumOf { it.wy } / n; val wz = points.sumOf { it.wz } / n
        var along = 0.0; var across = 0.0
        for (p in points) {
            val ax = p.lx - lx; val az = p.lz - lz; val bx = p.wx - wx; val bz = p.wz - wz
            along += ax * bx + az * bz
            across += az * bx - ax * bz
        }
        if (hypot(along, across) < 1e-6) return null
        val yaw = atan2(across, along)
        val turned = Placement(yaw, 0.0, 0.0, 0.0)
        val result = Placement(yaw, wx - turned.worldX(lx, lz), wy - ly, wz - turned.worldZ(lx, lz))
        val spread = sqrt(points.sumOf {
            val ex = result.worldX(it.lx, it.lz) - it.wx
            val ey = it.ly + result.y - it.wy
            val ez = result.worldZ(it.lx, it.lz) - it.wz
            ex * ex + ey * ey + ez * ez
        } / n)
        return Result(result, spread)
    }
}

/**
 * Eases small corrections of the monument, so it never twitches, and applies large ones at once.
 * What is kept is the distance still to go, in the monument's own frame. When ARCore renumbers its whole world, the camera
 * and the anchors move together and nothing must be seen: easing between world coordinates would drag the building off its place.
 */
internal class PlacementEasing(private val seconds: Double = 0.35) {
    private var rest = NONE

    fun reset() { rest = NONE }

    /** The monument is now known to stand at [to] instead of [from]; the picture goes there gently. */
    fun corrected(from: Placement, to: Placement) {
        val left = to.inverse().then(from.then(rest))
        rest = if (left.distanceTo(NONE) > 1.0 || abs(left.yaw) > Math.toRadians(5.0)) NONE else left
    }

    /** Where to draw a monument that stands at [now]. */
    fun step(now: Placement, dt: Double): Placement {
        val k = exp(-dt.coerceIn(0.0, 0.25) / seconds)
        rest = Placement(rest.yaw * k, rest.x * k, rest.y * k, rest.z * k)
        return now.then(rest)
    }

    private companion object { val NONE = Placement(0.0, 0.0, 0.0, 0.0) }
}

/** A direction the visitor aimed the phone in, averaged over a moment. */
internal class Aim(val origin: FloatArray, val direction: FloatArray, val steady: Boolean)

/**
 * Remembers where the phone pointed in the last camera pictures, so that a mark uses the moment before the tap:
 * the tap itself shakes the phone.
 */
internal class AimKeeper {
    private class Sample(val o: FloatArray, val d: FloatArray)
    private val kept = ArrayDeque<Sample>()
    private var last = 0L

    fun clear() { kept.clear() }

    /** [time] is the camera picture's own time: fast screens draw the same picture more than once. */
    fun add(time: Long, origin: FloatArray, direction: FloatArray) {
        if (time == last) return
        last = time
        kept.addLast(Sample(origin, direction))
        while (kept.size > SHAKEN + USED) kept.removeFirst()
    }

    /** Null until enough pictures have been seen. */
    fun take(): Aim? {
        if (kept.size < SHAKEN + USED) return null
        val used = kept.take(USED)
        fun mean(of: (Sample) -> FloatArray) = FloatArray(3) { i -> used.map { of(it)[i] }.average().toFloat() }
        val d = mean { it.d }; val n = sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2])
        for (i in 0..2) d[i] /= n
        // A swinging phone would record a direction the visitor never aimed at.
        val steady = used.all { it.d[0] * d[0] + it.d[1] * d[1] + it.d[2] * d[2] > STEADY }
        kept.clear()
        return Aim(mean { it.o }, d, steady)
    }

    private companion object {
        const val USED = 8
        /** The last tenth of a second before the tap is noticed. */
        const val SHAKEN = 3
        /** The cosine of 0.35 degrees. */
        const val STEADY = 0.99998f
    }
}

/** Why the visitor is asked to compare the outline with the real stones. */
internal enum class Doubt {
    NONE,
    /** Marks were just set. A mark on the wrong stone cannot always be told from the numbers, so the visitor looks. */
    MARKED,
    /** The estimated drift since the last check has become large. */
    WALKED,
    /** A phone call, a locked screen or a long loss of tracking. */
    INTERRUPTED,
    /** The two feet that were aimed at do not agree. */
    HEIGHT
}

/** What the visitor is told about alignment. */
internal enum class Health { SEARCHING, ALIGNED, CHECK, LOST, REALIGN }

/**
 * Decides when an overlay may be shown. It is hidden as soon as tracking stops, because a frozen
 * overlay would slide over the monument, and returns when ARCore recovers.
 */
internal class AlignmentMonitor(private val lostLimitMs: Long = 45_000) {
    private var lostAt = 0L
    private var spreadHighSince = 0L

    fun reset() { lostAt = 0; spreadHighSince = 0 }

    /** After a phone call or a locked screen. Only time in which ARCore could look for its place counts as lost. */
    fun resumed() = reset()

    fun update(now: Long, placed: Boolean, tracking: Boolean, anchorsTracking: Int, anchorsStopped: Int,
               anchorTotal: Int, spreadMetres: Double): Health {
        if (!placed) return Health.SEARCHING
        val needed = if (anchorTotal > 1) 2 else 1
        if (anchorTotal - anchorsStopped < needed) return Health.REALIGN
        if (!tracking || anchorsTracking < needed) {
            if (lostAt == 0L) lostAt = now
            return if (now - lostAt > lostLimitMs) Health.REALIGN else Health.LOST
        }
        lostAt = 0
        if (spreadMetres > 0.5) {
            if (spreadHighSince == 0L) spreadHighSince = now
            if (now - spreadHighSince > 2000) return Health.CHECK
        } else spreadHighSince = 0
        return Health.ALIGNED
    }
}
