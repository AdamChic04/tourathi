package com.tourathi.tourathi.ar

import kotlin.math.sqrt

/**
 * Keeps the picture smooth on slower phones: first a lower drawing resolution, then the lighter model.
 * The camera gives 30 pictures a second, so a phone that needs more than 42 ms misses some of them.
 */
internal class Pace {
    /** Share of the screen's width and height at which the picture is drawn before Android enlarges it. */
    var sharpness = FULL
        private set
    var lighter = false
        private set
    private var frameMs = 33.0
    private var slowSince = 0L

    /** True when something changed. [seconds] is the time since the last picture. */
    fun update(now: Long, seconds: Double): Boolean {
        if (seconds in 0.001..0.5) frameMs += 0.05 * (seconds * 1000 - frameMs)
        if (frameMs <= 42) { slowSince = 0; return false }
        if (slowSince == 0L) slowSince = now
        if (now - slowSince <= 3000 || lighter) return false
        if (sharpness == FULL) sharpness = LOW else lighter = true
        frameMs = 33.0; slowSince = 0
        return true
    }

    companion object { const val FULL = .75f; const val LOW = .6f }
}

/** The lighter model from far away, where nobody can see the difference. The gap between the limits prevents flicker. */
internal class DetailByDistance {
    var far = false
        private set

    fun update(metres: Double) { far = if (far) metres > 30 else metres > 35 }

    companion object {
        /** Metres from a point to the nearest point of a box; 0 inside it. */
        fun toBox(point: DoubleArray, low: FloatArray, high: FloatArray): Double =
            sqrt((0..2).sumOf { val d = maxOf(low[it] - point[it], 0.0, point[it] - high[it]); d * d })
    }
}
