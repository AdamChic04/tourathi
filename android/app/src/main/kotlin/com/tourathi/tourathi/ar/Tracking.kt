package com.tourathi.tourathi.ar

import kotlin.math.abs
import kotlin.math.atan2
import kotlin.math.cos
import kotlin.math.hypot
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sin
import kotlin.math.sqrt

/** An automatic fix on the monument: where it stands and how sure that is (1 sigma, at the pivot). */
internal data class Fix(val placement: Placement, val sdMetres: Double, val sdDegrees: Double, val matches: Int, val errorDegrees: Double)

/** A recognised point: its position on the monument and the direction the camera saw it in (ARCore world, unit length). */
internal class Seen(val x: Double, val y: Double, val z: Double, val dx: Double, val dy: Double, val dz: Double)

/**
 * Turns recognised points into a placement. A free perspective solve has six unknowns, but ARCore
 * already knows which way is down, so only facing and position are left. Two fewer unknowns make
 * the answer steadier, above all for a flat facade seen from the front, where a small tilt and a
 * small sideways step look almost the same.
 */
internal object GravityFit {
    /** Sideways, up and depth errors are measured at this point of the monument. */
    fun solve(points: List<Seen>, ox: Double, oy: Double, oz: Double, start: Placement, pivot: DoubleArray): Fix? {
        if (points.size < 12) return null
        var p = doubleArrayOf(start.yaw, start.x, start.y, start.z)
        val soft = Math.toRadians(0.12)     // errors beyond this count less and less
        var cost = cost(points, ox, oy, oz, p, soft)
        var damping = 1e-3
        var normal = DoubleArray(16)
        repeat(40) {
            val h = DoubleArray(16); val g = DoubleArray(4)
            each(points, ox, oy, oz, p) { r, j ->
                val w = 1 / sqrt(1 + (r / soft) * (r / soft))
                for (a in 0..3) { g[a] -= w * j[a] * r; for (b in 0..3) h[a * 4 + b] += w * j[a] * j[b] }
            }
            normal = h.copyOf()
            for (a in 0..3) h[a * 5] = h[a * 5] * (1 + damping) + 1e-15
            val step = solve4(h, g) ?: return null
            val next = doubleArrayOf(wrapAngle(p[0] + step[0]), p[1] + step[1], p[2] + step[2], p[3] + step[3])
            val nextCost = cost(points, ox, oy, oz, next, soft)
            if (nextCost <= cost) {
                val done = abs(step[0]) < 1e-9 && (1..3).all { abs(step[it]) < 1e-6 }
                p = next; cost = nextCost; damping = max(damping / 5, 1e-9)
                if (done) return finish(points, ox, oy, oz, p, normal, pivot)
            } else damping *= 8
        }
        return finish(points, ox, oy, oz, p, normal, pivot)
    }

    private fun finish(points: List<Seen>, ox: Double, oy: Double, oz: Double, p: DoubleArray, normal: DoubleArray, pivot: DoubleArray): Fix? {
        if (p.any { !it.isFinite() }) return null
        val errors = ArrayList<Double>()
        each(points, ox, oy, oz, p) { r, _ -> errors += abs(r) }
        errors.sort()
        val typical = max(errors[errors.size / 2] * 1.48, Math.toRadians(0.03))
        // Neighbouring points share the same map error, so they are worth far fewer independent ones.
        val honest = typical * typical * 6
        val placement = Placement(p[0], p[1], p[2], p[3])
        fun variance(v: DoubleArray): Double { val s = solve4(normal, v) ?: return Double.NaN; return honest * (0..3).sumOf { v[it] * s[it] } }
        // How the pivot moves with each unknown.
        val c = cos(p[0]); val s = sin(p[0])
        val vx = variance(doubleArrayOf(-s * pivot[0] + c * pivot[2], 1.0, 0.0, 0.0))
        val vy = variance(doubleArrayOf(0.0, 0.0, 1.0, 0.0))
        val vz = variance(doubleArrayOf(-c * pivot[0] - s * pivot[2], 0.0, 0.0, 1.0))
        val yaw = variance(doubleArrayOf(1.0, 0.0, 0.0, 0.0))
        val metres = sqrt(vx + vy + vz); val degrees = Math.toDegrees(sqrt(yaw))
        if (!metres.isFinite() || !degrees.isFinite()) return null
        return Fix(placement, metres, degrees, points.size, Math.toDegrees(errors[errors.size / 2]))
    }

    /** Two angular errors per point, across the line of sight, with their derivatives. */
    private inline fun each(points: List<Seen>, ox: Double, oy: Double, oz: Double, p: DoubleArray, use: (Double, DoubleArray) -> Unit) {
        val c = cos(p[0]); val s = sin(p[0]); val j = DoubleArray(4)
        for (m in points) {
            val qx = c * m.x + s * m.z + p[1] - ox; val qy = m.y + p[2] - oy; val qz = -s * m.x + c * m.z + p[3] - oz
            val along = qx * m.dx + qy * m.dy + qz * m.dz
            if (along < .5) { use(1.0, DoubleArray(4)); continue }
            val flat = max(hypot(m.dx, m.dz), 1e-6)
            // e1 is level, e2 completes the pair; both are perpendicular to the sight line.
            val e1x = -m.dz / flat; val e1z = m.dx / flat
            val e2x = m.dy * e1z; val e2y = m.dz * e1x - m.dx * e1z; val e2z = -m.dy * e1x
            val tx = -s * m.x + c * m.z; val tz = -c * m.x - s * m.z       // derivative with facing
            for (k in 0..1) {
                val ex = if (k == 0) e1x else e2x; val ey = if (k == 0) 0.0 else e2y; val ez = if (k == 0) e1z else e2z
                val r = (ex * qx + ey * qy + ez * qz) / along
                val gx = (ex - r * m.dx) / along; val gy = (ey - r * m.dy) / along; val gz = (ez - r * m.dz) / along
                j[0] = gx * tx + gz * tz; j[1] = gx; j[2] = gy; j[3] = gz
                use(r, j)
            }
        }
    }

    private fun cost(points: List<Seen>, ox: Double, oy: Double, oz: Double, p: DoubleArray, soft: Double): Double {
        var sum = 0.0
        each(points, ox, oy, oz, p) { r, _ -> sum += sqrt(1 + (r / soft) * (r / soft)) - 1 }
        return sum
    }

    /** Gaussian elimination with pivoting. */
    private fun solve4(a: DoubleArray, b: DoubleArray): DoubleArray? {
        val m = Array(4) { r -> DoubleArray(5) { if (it < 4) a[r * 4 + it] else b[r] } }
        for (c in 0..3) {
            val best = (c..3).maxByOrNull { abs(m[it][c]) }!!
            if (abs(m[best][c]) < 1e-18) return null
            val t = m[c]; m[c] = m[best]; m[best] = t
            for (r in 0..3) if (r != c) { val f = m[r][c] / m[c][c]; for (k in c..4) m[r][k] -= f * m[c][k] }
        }
        return DoubleArray(4) { m[it][4] / m[it][it] }
    }
}

/**
 * Blends repeated automatic fixes with ARCore's tracking (a Kalman filter on facing and position).
 * Between fixes the uncertainty grows with the distance walked, because that is how tracking drifts.
 * One wrong fix is ignored; three that agree with each other show that tracking itself has slipped.
 */
internal class PlacementFilter(private val pivot: DoubleArray) {
    enum class Outcome { USED, IGNORED, MOVED }
    private class Rival(val time: Long, val x: Double, val y: Double, val z: Double, val yaw: Double)

    private var metres2 = 0.0
    private var degrees2 = 0.0
    private val rivals = ArrayDeque<Rival>()
    private var lastLook = 0L
    /** The last looks as (fix - now) in units of their expected error: across, up, along, turn. */
    private val recent = ArrayDeque<DoubleArray>()
    private var drift2 = 0.0
    /** The part of the uncertainty that came from walking and lost tracking since the last check. An assumption, not a measurement. */
    val driftMetres get() = sqrt(drift2)
    val sdMetres get() = sqrt(metres2)
    val sdDegrees get() = sqrt(degrees2)

    fun start(sdMetres: Double, sdDegrees: Double) {
        metres2 = sdMetres * sdMetres; degrees2 = sdDegrees * sdDegrees; rivals.clear()
        recent.clear(); lastLook = 0; drift2 = 0.0
    }

    /** Allows for tracking drift of about 1% of the path walked, 20 cm after 20 m. */
    fun walked(distance: Double) {
        if (distance !in 0.0..5.0) return
        metres2 += 0.002 * distance
        degrees2 += 0.004 * distance
        drift2 += 0.002 * distance
    }

    /** Tracking was lost and came back. ARCore then may have found its place a little beside the old one; the longer, the likelier. */
    fun disturbed(seconds: Double) {
        val more = (.01 + .01 * seconds).coerceIn(.01, .09)
        metres2 += more; drift2 += more
        degrees2 += (.1 + .1 * seconds).coerceIn(.1, 1.0)
    }

    /** The visitor compared the outline with the stones. By eye that shows about 10 cm at best. */
    fun checked() { drift2 = min(drift2, .01) }

    /** Returns the improved placement. [now] is where the anchors currently put the monument. */
    fun update(time: Long, now: Placement, fix: Fix): Pair<Placement, Outcome> {
        val f = fix.placement
        val dx = point(f, 0) - point(now, 0); val dy = point(f, 1) - point(now, 1); val dz = point(f, 2) - point(now, 2)
        val turn = wrapAngle(f.yaw - now.yaw)
        val away = sqrt(dx * dx + dy * dy + dz * dz)
        val r = max(fix.sdMetres, .03).let { it * it }; val q = max(fix.sdDegrees, .05).let { it * it }
        // Tracking is never perfect, so new looks must always keep some weight, however many came before.
        val seconds = if (lastLook == 0L) 0.0 else ((time - lastLook) / 1000.0).coerceIn(0.0, 60.0)
        lastLook = time
        metres2 = max(metres2 + .0004 * seconds, .0025); degrees2 = max(degrees2 + .001 * seconds, .01)
        val limit = 3.5 * sqrt(metres2 + r) + .10; val limitTurn = 3.5 * sqrt(degrees2 + q) + .3
        if (away <= limit && abs(Math.toDegrees(turn)) <= limitTurn) {
            // Three looks in a row that all point the same way are not chance: the building has slipped a little.
            // Only looks that are believed count here, or one wild mistake would open the door for the next.
            val each = sqrt(r / 3)
            recent.addLast(doubleArrayOf(dx / each, dy / each, dz / each, Math.toDegrees(turn) / sqrt(q)))
            if (recent.size > 3) recent.removeFirst()
            if (recent.size == 3) {
                val mean = DoubleArray(4) { i -> recent.sumOf { it[i] } / 3 }
                if (sqrt(3 * (mean[0] * mean[0] + mean[1] * mean[1] + mean[2] * mean[2])) > 3.8) { metres2 = max(metres2, away * away / 3); recent.clear() }
                else if (sqrt(3.0) * abs(mean[3]) > 3) { degrees2 = max(degrees2, Math.toDegrees(turn).let { it * it } / 2); recent.clear() }
            }
            val k = metres2 / (metres2 + r); val kt = degrees2 / (degrees2 + q)
            metres2 *= 1 - k; degrees2 *= 1 - kt; drift2 *= 1 - k
            rivals.clear()
            return moved(now, k * dx, k * dy, k * dz, kt * turn) to Outcome.USED
        }
        rivals.addLast(Rival(time, dx, dy, dz, turn))
        while (rivals.isNotEmpty() && time - rivals.first().time > 12_000) rivals.removeFirst()
        val agree = rivals.filter { hypot(hypot(it.x - dx, it.y - dy), it.z - dz) < 3 * fix.sdMetres + .4 && abs(Math.toDegrees(it.yaw - turn)) < 3 * fix.sdDegrees + 1 }
        if (agree.size < 3) return now to Outcome.IGNORED
        val n = agree.size
        val to = moved(now, agree.sumOf { it.x } / n, agree.sumOf { it.y } / n, agree.sumOf { it.z } / n, agree.sumOf { it.yaw } / n)
        start(max(fix.sdMetres, .1), max(fix.sdDegrees, .3))
        return to to Outcome.MOVED
    }

    private fun point(p: Placement, axis: Int) = when (axis) {
        0 -> p.worldX(pivot[0], pivot[2]); 1 -> p.y + pivot[1]; else -> p.worldZ(pivot[0], pivot[2])
    }

    /** Shift the pivot and turn about it, so a facing correction does not swing the front of the building. */
    private fun moved(from: Placement, dx: Double, dy: Double, dz: Double, turn: Double): Placement {
        val turned = Placement(wrapAngle(from.yaw + turn), 0.0, 0.0, 0.0)
        return Placement(turned.yaw, point(from, 0) + dx - turned.worldX(pivot[0], pivot[2]), from.y + dy,
            point(from, 2) + dz - turned.worldZ(pivot[0], pivot[2]))
    }
}

/** Counts the metres walked. The small movements of a hand while standing still are not walking, and neither is a corrected map. */
internal class Footsteps {
    private var counted: DoubleArray? = null
    private var last: DoubleArray? = null

    fun reset() { counted = null; last = null }

    /** Metres to add for the camera now being at this place. */
    fun at(x: Double, y: Double, z: Double): Double {
        val here = doubleArrayOf(x, y, z); val before = last; val from = counted
        last = here
        if (before == null || from == null) { counted = here; return 0.0 }
        if (apart(before, here) > 1) {
            // Nobody moves a metre between two pictures: ARCore renumbered its world.
            counted = DoubleArray(3) { from[it] + here[it] - before[it] }
            return 0.0
        }
        val d = apart(from, here)
        if (d < .25) return 0.0
        counted = here
        return d
    }

    private fun apart(a: DoubleArray, b: DoubleArray) = sqrt((0..2).sumOf { (a[it] - b[it]) * (a[it] - b[it]) })
}

/** How close the alignment probably still is. After marking nothing measures this, so it is an estimate and is called one. */
internal object Accuracy {
    /** [marked]: nine in ten alignments were closer than this at first. [drift]: 1 sigma of the drift assumed since. */
    fun within(marked: Double, drift: Double) = hypot(marked, 1.9 * drift)

    /** Time to ask the visitor to look again. */
    fun doubtful(marked: Double, now: Double) = now > max(.5, 2 * marked)

    /** Rounded up, more coarsely when large, so that it does not look like a measurement. */
    fun centimetres(metres: Double): Int {
        val step = if (metres <= .3) 5 else 10
        return max(5, kotlin.math.ceil(metres * 100 / step - 1e-6).toInt() * step)
    }
}

/** Tells the visitor which way to turn when the monument is out of the picture. */
internal enum class Turn { NONE, LEFT, RIGHT, UP, DOWN }

internal object OffScreen {
    /** [clip] holds clip-space positions (x, y, w) of points on the monument. */
    fun turn(clip: List<FloatArray>): Turn {
        if (clip.isEmpty() || clip.any { it[2] > 0 && abs(it[0]) < it[2] && abs(it[1]) < it[2] }) return Turn.NONE
        val x = clip.sumOf { it[0].toDouble() } / clip.size
        if (clip.all { it[2] <= 0 }) return if (x < 0) Turn.LEFT else Turn.RIGHT
        val front = clip.filter { it[2] > 0 }
        // Points on both sides mean the monument fills the picture.
        if (front.any { it[0] < -it[2] } && front.any { it[0] > it[2] }) return Turn.NONE
        val nx = front.map { it[0] / it[2] }.minByOrNull { abs(it) }!!; val ny = front.map { it[1] / it[2] }.minByOrNull { abs(it) }!!
        return if (abs(nx) >= abs(ny)) (if (nx < 0) Turn.LEFT else Turn.RIGHT) else (if (ny < 0) Turn.DOWN else Turn.UP)
    }
}

/** Finds 3D points from two sightings of the same detail, for scanning a site. */
internal object Triangulate {
    class Ray(val ox: Double, val oy: Double, val oz: Double, val dx: Double, val dy: Double, val dz: Double)

    /** Midpoint of the closest approach, or null when the rays are too parallel or miss each other. */
    fun point(a: Ray, b: Ray, minAngle: Double = Math.toRadians(1.2), maxMiss: Double = Math.toRadians(0.15)): DoubleArray? {
        val dot = min(1.0, a.dx * b.dx + a.dy * b.dy + a.dz * b.dz)
        val sin2 = 1 - dot * dot
        if (dot <= 0 || sin2 < sin(minAngle) * sin(minAngle)) return null
        val wx = a.ox - b.ox; val wy = a.oy - b.oy; val wz = a.oz - b.oz
        val da = a.dx * wx + a.dy * wy + a.dz * wz; val db = b.dx * wx + b.dy * wy + b.dz * wz
        val s = (dot * db - da) / sin2; val t = (db - dot * da) / sin2
        if (s !in 1.5..250.0 || t !in 1.5..250.0) return null
        val p = doubleArrayOf(a.ox + s * a.dx, a.oy + s * a.dy, a.oz + s * a.dz)
        val q = doubleArrayOf(b.ox + t * b.dx, b.oy + t * b.dy, b.oz + t * b.dz)
        val miss = sqrt((0..2).sumOf { (p[it] - q[it]) * (p[it] - q[it]) })
        if (atan2(miss / 2, min(s, t)) > maxMiss) return null
        return DoubleArray(3) { (p[it] + q[it]) / 2 }
    }
}

/** Whether [eye], in the monument's own frame, is more than [limit] degrees away from straight in front of [pivot]. [before] keeps the answer from flickering. */
internal fun isBeside(eye: DoubleArray, pivot: DoubleArray, limit: Double, before: Boolean): Boolean {
    if (limit >= 90) return false
    val degrees = Math.toDegrees(kotlin.math.atan2(kotlin.math.abs(eye[0] - pivot[0]), eye[2] - pivot[2]))
    return degrees > if (before) limit - 3 else limit
}
