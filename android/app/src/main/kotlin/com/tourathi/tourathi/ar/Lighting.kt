package com.tourathi.tourathi.ar

import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.max
import kotlin.math.pow
import kotlin.math.sin
import kotlin.math.sqrt

/**
 * Linear light on the reconstruction. Starts as clear daylight and follows ARCore's
 * Environmental HDR estimate, which is already relative to the camera's exposure.
 */
internal class Lighting {
    val sun = floatArrayOf(2.55f, 2.35f, 1.95f)
    /** Nine RGB spherical harmonics, multiplied by their constants. */
    val sky = FloatArray(27).also { s ->
        floatArrayOf(.235f, .25f, .275f).copyInto(s, 0)      // average
        floatArrayOf(.015f, .045f, .09f).copyInto(s, 3)      // more and bluer from above
    }
    /** For models whose photo texture already contains shading. */
    val tint = floatArrayOf(1f, 1f, 1f)
    private var measured = false

    fun update(intensity: FloatArray, harmonics: FloatArray) {
        if (intensity.size < 3 || harmonics.size < 27 || (intensity + harmonics).any { !it.isFinite() }) return
        // Follow quickly at first, then slowly: light estimates flicker as the camera turns.
        val k = if (measured) .06f else 1f
        measured = true
        for (i in 0..2) sun[i] += k * (intensity[i].coerceIn(0f, 12f) - sun[i])
        for (i in 0 until 27) sky[i] += k * (harmonics[i] * FACTORS[i / 3] - sky[i])
        for (i in 0..2) {
            val now = sun[i] * .45f / Math.PI.toFloat() + sky[i]
            val wanted = (max(now, .01f) / DAYLIGHT[i]).pow(.45f).coerceIn(.5f, 1.15f)
            tint[i] += k * (wanted - tint[i])
        }
    }

    companion object {
        /** From Google's hello_ar sample: basis constants, Lambert's 1/pi and the cosine convolution. */
        private val FACTORS = floatArrayOf(.282095f, -.325735f, .325735f, -.325735f, .273137f, -.273137f, .078848f, -.273137f, .136569f)
        private val DAYLIGHT = floatArrayOf(.600f, .587f, .554f)
    }
}

/** Orthographic view from the sun that covers the building, for the shadow map. */
internal object ShadowView {
    /** Column-major matrix from the monument frame to clip space. */
    fun fit(sun: FloatArray, low: FloatArray, high: FloatArray, out: FloatArray) {
        val n = sqrt(sun[0] * sun[0] + sun[1] * sun[1] + sun[2] * sun[2])
        val z = FloatArray(3) { sun[it] / n }
        val up = if (abs(z[1]) > .9f) floatArrayOf(0f, 0f, 1f) else floatArrayOf(0f, 1f, 0f)
        val x = cross(up, z)
        val length = sqrt(x[0] * x[0] + x[1] * x[1] + x[2] * x[2])
        for (i in 0..2) x[i] /= length
        val axes = arrayOf(x, cross(z, x), z)
        out.fill(0f); out[15] = 1f
        for (row in 0..2) {
            var from = Float.MAX_VALUE; var to = -Float.MAX_VALUE
            for (corner in 0..7) {
                var d = 0f
                for (i in 0..2) d += axes[row][i] * (if (corner shr i and 1 == 0) low[i] else high[i])
                from = minOf(from, d); to = maxOf(to, d)
            }
            // Sideways a small margin; along the light, room for the ground that receives the shadow.
            val margin = if (row == 2) 40f else 1f
            from -= margin; to += margin
            // Clip-space depth grows away from the sun.
            val scale = (if (row == 2) -2f else 2f) / (to - from)
            for (i in 0..2) out[i * 4 + row] = axes[row][i] * scale
            out[12 + row] = -(to + from) / 2 * scale
        }
    }

    private fun cross(a: FloatArray, b: FloatArray) = floatArrayOf(a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
}

/**
 * A piece of the building the visitor can tap to read about. Limits are metres in the monument frame:
 * height, distance from the middle to either side, and distance towards the visitor.
 * [side] is -1 or 1 for a piece that is only on the visitor's left or right.
 * With [x], [z] and [turn] (degrees) the limits are measured from another point and along other axes.
 */
internal class Part(
    val name: String, val note: String, val low: Float, val high: Float, val inner: Float, val outer: Float,
    val back: Float, val front: Float, val side: Float = 0f, val x: Float = 0f, val z: Float = 0f, turn: Double = 0.0
) {
    val along = cos(Math.toRadians(turn)).toFloat()
    val across = sin(Math.toRadians(turn)).toFloat()

    fun holds(hit: Picker.Hit): Boolean {
        val u = (hit.x - x) * along + (hit.z - z) * across
        val v = (hit.z - z) * along - (hit.x - x) * across
        return hit.y in low..high && abs(u) in inner..outer && v in back..front && u * side >= 0f
    }
}

/** Finds what the visitor tapped, by following the ray into the model's own triangles. */
internal class Picker(private val mesh: Glb.Mesh) {
    class Hit(val x: Float, val y: Float, val z: Float, val distance: Float, val evidence: Float)

    private fun position(i: Int, k: Int) = mesh.position.data.getFloat(i * mesh.position.stride + k * 4)
    private fun evidence(i: Int) = mesh.color?.let { (it.data.get(i * it.stride + 3).toInt() and 255) / 255f } ?: 1f

    /** Moller-Trumbore over every triangle; a tap is rare enough that no search tree is needed. */
    fun pick(origin: FloatArray, direction: FloatArray, minEvidence: Float): Hit? {
        var best: Hit? = null
        val a = FloatArray(3); val e = FloatArray(3); val f = FloatArray(3); val t = FloatArray(3)
        for (n in 0 until mesh.indexCount step 3) {
            val i = mesh.indices.getInt(n * 4)
            val level = evidence(i)
            if (level < minEvidence) continue
            val j = mesh.indices.getInt(n * 4 + 4); val k = mesh.indices.getInt(n * 4 + 8)
            for (c in 0..2) { a[c] = position(i, c); e[c] = position(j, c) - a[c]; f[c] = position(k, c) - a[c]; t[c] = origin[c] - a[c] }
            val px = direction[1] * f[2] - direction[2] * f[1]; val py = direction[2] * f[0] - direction[0] * f[2]; val pz = direction[0] * f[1] - direction[1] * f[0]
            val det = e[0] * px + e[1] * py + e[2] * pz
            if (abs(det) < 1e-9f) continue
            val u = (t[0] * px + t[1] * py + t[2] * pz) / det
            if (u < 0 || u > 1) continue
            val qx = t[1] * e[2] - t[2] * e[1]; val qy = t[2] * e[0] - t[0] * e[2]; val qz = t[0] * e[1] - t[1] * e[0]
            val v = (direction[0] * qx + direction[1] * qy + direction[2] * qz) / det
            if (v < 0 || u + v > 1) continue
            val d = (f[0] * qx + f[1] * qy + f[2] * qz) / det
            if (d > .1f && d < (best?.distance ?: Float.MAX_VALUE)) {
                best = Hit(origin[0] + d * direction[0], origin[1] + d * direction[1], origin[2] + d * direction[2], d, level)
            }
        }
        return best
    }
}
