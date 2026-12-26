package com.tourathi.tourathi.ar

import java.io.File
import java.util.Random
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.hypot
import kotlin.math.sin
import kotlin.math.sqrt
import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/** Checks that hold for every monument, so that a new one cannot ship without them. */
class CatalogueTest {
    private val assets = generateSequence(File("").absoluteFile) { it.parentFile }.map { File(it, "assets/ar") }.first { it.isDirectory }
    private val all = JSONObject(File(assets, "catalog.json").readText()).getJSONArray("experiences").let { a -> (0 until a.length()).map { a.getJSONObject(it) } }
    private fun model(m: Monument) = Glb.parse(File(assets, "${m.id}/${m.modelFile}").readBytes())
    private fun vertices(lod: Glb.Mesh, level: (Int) -> Boolean): List<FloatArray> {
        val p = lod.position; val c = lod.color!!
        return (0 until lod.vertexCount).filter { level(c.data.get(it * c.stride + 3).toInt() and 255) }
            .map { i -> FloatArray(3) { a -> p.data.getFloat(i * p.stride + a * 4) } }
    }

    @Test fun `every surface a visitor can tap has a description`() {
        for (json in all.filter { it.getJSONObject("model").optBoolean("evidenceLevels") }) {
            val m = Monument(json, false)
            val lost = vertices(model(m).lods[0]) { it >= 80 }.filter { v -> m.parts.none { it.holds(Picker.Hit(v[0], v[1], v[2], 1f, 1f)) } }
            assertTrue("${m.id}: ${lost.size} vertices, first ${lost.firstOrNull()?.toList()}", lost.isEmpty())
        }
    }

    @Test fun `every mark lies on stone that is really there`() {
        for (m in all.map { Monument(it, false) }.filter { it.tracking == Monument.Tracking.COLUMNS }) {
            val real = vertices(model(m).lods[0]) { it == 255 || it == 40 }
            for (mark in m.landmarks) {
                val near = real.minOf { hypot(it[0] - mark.x, it[2] - mark.z) }
                assertTrue("${m.id} ${mark.id}: nearest stone %.2f m away".format(near), near <= mark.radius * 1.5 + .03)
            }
        }
    }

    @Test fun `marks can be told apart and are not all in one line of sight`() {
        for (m in all.map { Monument(it, false) }.filter { it.tracking == Monument.Tracking.COLUMNS }) {
            assertEquals("${m.id}: names repeat", m.landmarks.size, m.landmarkNames.toSet().size)
            for (i in m.landmarks.indices) for (j in 0 until i) assertTrue("${m.id}: ${m.landmarks[i].id} and ${m.landmarks[j].id} are too close",
                hypot(m.landmarks[i].x - m.landmarks[j].x, m.landmarks[i].z - m.landmarks[j].z) > 1.0)
        }
    }

    /** Aiming errors of about 0.2 degrees, as in the other simulations. The table goes into docs/ar/TEST_REPORT.md. */
    @Test fun `marking works at every monument`() {
        val promises = ArrayList<Int>()
        for (json in all) {
            val m = Monument(json, false); if (m.tracking != Monument.Tracking.COLUMNS) continue
            val view = json.getJSONObject("viewing"); val near = view.getDouble("minMetres"); val far = view.getDouble("maxMetres")
            val truth = Placement(-.7, 3.0, .4, -2.0)
            val front = m.landmarks.maxOf { it.z }; val middle = (m.landmarks.maxOf { it.x } + m.landmarks.minOf { it.x }) / 2
            for (distance in listOf(near, near + (far - near) * .35)) {
                // The visitor walks as far as the app says, in steps of about 70 cm.
                val step = m.sideSteps * .7
                val spots = listOf(middle + step / 2 to front + distance, middle - step / 2 to front + distance)
                val runs = (0L until 80).mapNotNull { Registration.solve(m.landmarks, sight(truth, spots, .2, 9000 + it, m)) }
                val off = runs.map { r -> m.landmarks.maxOf { hypot(r.placement.worldX(it.x, it.z) - truth.worldX(it.x, it.z), r.placement.worldZ(it.x, it.z) - truth.worldZ(it.x, it.z)) } }.sorted()
                val rise = runs.map { abs(it.placement.y - truth.y) }.sorted()
                val shown = runs.count { it.fit != Fit.POOR }
                println("MARKING %-34s %3.0f m: median %.2f m, 90%% %.2f m, height 90%% %.2f m, shown %d of 80".format(m.id, distance, off[off.size / 2], off[off.size * 9 / 10], rise[rise.size * 9 / 10], shown))
                assertEquals(m.id, 80, runs.size)
                assertTrue("${m.id} at $distance m: only $shown of 80 are good enough to show", shown >= 72)
                val kept = runs.count { r -> m.landmarks.maxOf { hypot(r.placement.worldX(it.x, it.z) - truth.worldX(it.x, it.z), r.placement.worldZ(it.x, it.z) - truth.worldZ(it.x, it.z)) } <= r.withinMetres }
                println("STATED  %-34s %3.0f m: typical %.2f m, true in %d of 80".format(m.id, distance, runs.map { it.withinMetres }.sorted()[40], kept))
                promises += kept
            }
        }
        // The app says "usually within X cm": that has to be true for about nine in ten visitors, and at no monument for far fewer.
        val share = promises.average() / 80
        println("STATED  accuracy is true in %.0f%% of all runs, worst case %d of 80".format(share * 100, promises.min()))
        assertTrue("share $share", share in 0.85..0.99)
        assertTrue("worst ${promises.min()}", promises.min() >= 64)
    }

    /** The limit for refusing marks. It must let careful visitors pass and stop as many wrong marks as possible. */
    @Test fun `careful marks pass the limit and wrong ones mostly do not`() {
        val sites = all.map { it to Monument(it, false) }.filter { it.second.tracking == Monument.Tracking.COLUMNS }
        val truth = Placement(-.7, 3.0, .4, -2.0)
        /** Share accepted at the old limit and at the new one, over all monuments, and the lowest share of any monument at the new one. */
        fun rates(sd: Double, beside: Double): Triple<Double, Double, Double> {
            var old = 0; var new = 0; var n = 0; var worst = 1.0
            for ((json, m) in sites) {
                val view = json.getJSONObject("viewing"); val near = view.getDouble("minMetres"); val distance = near + (view.getDouble("maxMetres") - near) * .35
                val z = m.landmarks.maxOf { it.z } + distance; val x = (m.landmarks.maxOf { it.x } + m.landmarks.minOf { it.x }) / 2; val step = m.sideSteps * .7
                var here = 0; val runs = 32
                for (seed in 0 until runs) {
                    val s = sight(truth, listOf(x + step / 2 to z, x - step / 2 to z), sd, 500L + seed, m).toMutableList()
                    // The same wrong stone beside the right one, from both spots.
                    val wrong = seed % m.landmarks.size
                    if (beside > 0) for (i in s.indices) if (s[i].landmark == wrong && !s[i].floor) {
                        val l = m.landmarks[wrong]; val reach = hypot(truth.worldX(l.x, l.z) - s[i].ox, truth.worldZ(l.x, l.z) - s[i].oz)
                        val a = kotlin.math.atan2(if (seed / m.landmarks.size % 2 == 0) beside else -beside, reach)
                        s[i] = s[i].copy(dx = s[i].dx * cos(a) - s[i].dz * sin(a), dz = s[i].dx * sin(a) + s[i].dz * cos(a))
                    }
                    val rms = Registration.solve(m.landmarks, s)?.rmsDegrees ?: 9.0
                    if (rms <= .8) old++
                    if (rms <= Registration.MAX_RMS_DEGREES) { new++; here++ }
                    n++
                }
                worst = minOf(worst, here / runs.toDouble())
            }
            return Triple(old / n.toDouble(), new / n.toDouble(), worst)
        }
        for ((name, sd, beside) in listOf(Triple("careful, 0.2 deg", .2, 0.0), Triple("less careful, 0.3 deg", .3, 0.0), Triple("careless, 0.4 deg", .4, 0.0),
            Triple("one mark 0.5 m off", .2, .5), Triple("one mark 1 m off", .2, 1.0))) {
            val (old, new, worst) = rates(sd, beside)
            println("LIMIT %-22s accepted: %.1f%% at 0.8 deg, %.1f%% at %.1f deg, lowest monument %.0f%%".format(name, old * 100, new * 100, Registration.MAX_RMS_DEGREES, worst * 100))
            if (name.startsWith("careful")) assertTrue(new > .99 && worst > .95)
            if (beside > 0) assertTrue(new < old)
        }
    }

    private fun sight(truth: Placement, spots: List<Pair<Double, Double>>, sd: Double, seed: Long, m: Monument): List<Sighting> {
        val random = Random(seed); val out = ArrayList<Sighting>()
        val foot = m.landmarks[m.floorLandmark]; val ground = m.landmarks.minOf { it.y }
        // Visitors look up at these two: their platforms are higher than the ground in front.
        val raised = mapOf("petra-great-temple" to 1.6, "amman-temple-of-hercules" to 4.1)[m.id] ?: 0.0
        for ((sx, sz) in spots) {
            val eye = (if (m.levelName == null) foot.y else ground) + 1.6 - raised
            val ox = truth.worldX(sx, sz); val oy = truth.y + eye; val oz = truth.worldZ(sx, sz)
            fun aim(k: Int, y: Double, floor: Boolean) {
                val l = m.landmarks[k]
                val dx = truth.worldX(l.x, l.z) - ox; val dz = truth.worldZ(l.x, l.z) - oz
                val reach = hypot(dx, dz); val dy = (truth.y + y - oy) * (if (floor) reach / (reach - l.radius) else 1.0)
                val turn = Math.toRadians(random.nextGaussian() * sd); val lift = Math.toRadians(random.nextGaussian() * sd)
                val x = cos(turn) * dx + sin(turn) * dz; val z = -sin(turn) * dx + cos(turn) * dz
                val flat = hypot(x, z); val up = kotlin.math.atan2(dy, flat) + lift; val n = sqrt(x * x + z * z)
                out += Sighting(k, floor, ox, oy, oz, x / n * cos(up), sin(up), z / n * cos(up))
            }
            for (k in m.landmarks.indices) aim(k, m.landmarks[k].y + 1, false)
            aim(m.floorLandmark, foot.y, true)
        }
        return out
    }
}
