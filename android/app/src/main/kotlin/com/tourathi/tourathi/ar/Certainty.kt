package com.tourathi.tourathi.ar

import kotlin.math.sqrt

/** What can be said about the evidence for a piece of the building. The page tools/ar/app_demo_template.html uses the same limits. */
internal enum class Certainty {
    FOUND, PARTLY, WORKED_OUT, GUESS;

    companion object {
        /** The one surface that was tapped. */
        fun of(evidence: Float) = if (evidence > .9f) FOUND else if (evidence >= Evidence.INFERRED) WORKED_OUT else GUESS

        /** A whole part, from how much of its surface was measured, worked out and guessed. */
        fun of(measured: Double, inferred: Double, hypothetical: Double): Certainty {
            val all = measured + inferred + hypothetical
            return when {
                all <= 0 -> WORKED_OUT
                measured / all > .6 -> FOUND
                hypothetical / all > .5 -> GUESS
                // "Partly found" would be untrue when next to nothing was.
                measured / all < .05 -> WORKED_OUT
                else -> PARTLY
            }
        }

        /** Every triangle counts for the part that a tap on its middle would name. */
        fun ofParts(mesh: Glb.Mesh, parts: List<Part>): Map<Part, Certainty> {
            val p = mesh.position; val c = mesh.color ?: return emptyMap()
            val sums = parts.associateWith { DoubleArray(3) }
            val a = FloatArray(3); val e = FloatArray(3); val f = FloatArray(3)
            for (n in 0 until mesh.indexCount step 3) {
                val i = mesh.indices.getInt(n * 4)
                val level = c.data.get(i * c.stride + 3).toInt() and 255
                if (level < 80) continue
                val j = mesh.indices.getInt(n * 4 + 4); val k = mesh.indices.getInt(n * 4 + 8)
                for (x in 0..2) {
                    a[x] = p.data.getFloat(i * p.stride + x * 4)
                    e[x] = p.data.getFloat(j * p.stride + x * 4) - a[x]; f[x] = p.data.getFloat(k * p.stride + x * 4) - a[x]
                }
                val middle = Picker.Hit(a[0] + (e[0] + f[0]) / 3, a[1] + (e[1] + f[1]) / 3, a[2] + (e[2] + f[2]) / 3, 0f, 0f)
                val sum = sums[parts.firstOrNull { it.holds(middle) } ?: continue]!!
                val u = (e[1] * f[2] - e[2] * f[1]).toDouble(); val v = (e[2] * f[0] - e[0] * f[2]).toDouble(); val w = (e[0] * f[1] - e[1] * f[0]).toDouble()
                sum[if (level > 229) 0 else if (level >= 128) 1 else 2] += sqrt(u * u + v * v + w * w) / 2
            }
            return sums.filterValues { it.sum() > 0 }.mapValues { (_, s) -> of(s[0], s[1], s[2]) }
        }
    }
}
