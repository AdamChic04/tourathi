package com.tourathi.tourathi.ar

import java.util.Random
import kotlin.math.abs
import kotlin.math.hypot
import kotlin.math.sqrt
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/** Recognition geometry, drift correction, lighting and picking, checked against known answers. */
class TrackingTest {
    private val pivot = doubleArrayOf(0.0, 0.0, 0.0)

    /** Points on a facade 30 m wide and high with 4 m of relief, seen from [distance] metres with pointing noise. */
    private fun sight(truth: Placement, distance: Double, count: Int, noise: Double, r: Random, wrong: Int = 0): Triple<List<Seen>, DoubleArray, Placement> {
        val eye = doubleArrayOf(truth.worldX(6.0, distance), truth.y - 14, truth.worldZ(6.0, distance))
        val seen = (0 until count).map { i ->
            val x = r.nextDouble() * 28 - 14; val y = r.nextDouble() * 34 - 17; val z = r.nextDouble() * 4 - 2
            val off = if (i < wrong) 3.0 else 0.0
            val d = doubleArrayOf(truth.worldX(x + off, z) - eye[0], truth.y + y + off - eye[1], truth.worldZ(x + off, z) - eye[2])
            val n = sqrt(d.sumOf { it * it })
            for (k in 0..2) d[k] = d[k] / n + r.nextGaussian() * noise
            val m = sqrt(d.sumOf { it * it })
            Seen(x, y, z, d[0] / m, d[1] / m, d[2] / m)
        }
        return Triple(seen, eye, Placement(truth.yaw + .05, truth.x + 1, truth.y - .7, truth.z + 1.5))
    }

    private fun away(a: Placement, b: Placement) = hypot(hypot(a.x - b.x, a.y - b.y), a.z - b.z)

    @Test fun `exact points give the exact placement from any heading`() {
        for (heading in listOf(-3.0, -1.2, 0.0, 0.8, 2.6)) {
            val truth = Placement(heading, 4.0, 11.0, -40.0)
            val (seen, eye, start) = sight(truth, 45.0, 60, 0.0, Random(3))
            val fix = GravityFit.solve(seen, eye[0], eye[1], eye[2], start, pivot)!!
            assertTrue("$heading: ${away(fix.placement, truth)}", away(fix.placement, truth) < 1e-3)
            assertEquals(0.0, wrapAngle(fix.placement.yaw - heading), 1e-5)
        }
    }

    @Test fun `noise and wrong matches cost centimetres, and the stated error is not flattering`() {
        val r = Random(8); val truth = Placement(.7, 4.0, 11.0, -40.0)
        val errors = ArrayList<Double>(); var within = 0
        repeat(120) {
            val (seen, eye, start) = sight(truth, 45.0, 80, Math.toRadians(.08), r, wrong = 4)
            val fix = GravityFit.solve(seen, eye[0], eye[1], eye[2], start, pivot)!!
            errors += away(fix.placement, truth)
            if (errors.last() < 2.5 * fix.sdMetres) within++
        }
        errors.sort()
        println("Recognition at 45 m, 80 points, 0.08 deg noise: median %.3f m, 90%% %.3f m".format(errors[60], errors[108]))
        assertTrue(errors[108] < .25)
        assertTrue("Only $within of 120 within 2.5 sigma", within >= 114)
    }

    @Test fun `too few points are refused`() {
        val (seen, eye, start) = sight(Placement(0.0, 0.0, 0.0, 0.0), 45.0, 8, 0.0, Random(1))
        assertNull(GravityFit.solve(seen, eye[0], eye[1], eye[2], start, pivot))
    }

    @Test fun `repeated recognition removes drift and beats a single look`() {
        val r = Random(5); val truth = Placement(.3, 1.0, 2.0, -30.0)
        val once = ArrayList<Double>(); val blended = ArrayList<Double>(); val untouched = ArrayList<Double>()
        repeat(60) {
            val filter = PlacementFilter(doubleArrayOf(0.0, 2.0, 0.0)); filter.start(.3, .5)
            var now = Placement(.3 + Math.toRadians(r.nextGaussian() * .5), 1 + r.nextGaussian() * .17, 2 + r.nextGaussian() * .17, -30 + r.nextGaussian() * .17)
            var free = now; var time = 0L
            repeat(25) {
                // Two metres of walking, with 1% drift, between looks.
                filter.walked(2.0)
                val dx = r.nextGaussian() * .02; val dz = r.nextGaussian() * .02
                now = now.copy(x = now.x + dx, z = now.z + dz); free = free.copy(x = free.x + dx, z = free.z + dz)
                val look = Placement(truth.yaw + Math.toRadians(r.nextGaussian() * .3), truth.x + r.nextGaussian() * .15, truth.y + r.nextGaussian() * .15, truth.z + r.nextGaussian() * .15)
                once += away(look, truth)
                time += 2500
                now = filter.update(time, now, Fix(look, .26, .3, 80, .05)).first
            }
            blended += away(now, truth); untouched += away(free, truth)
        }
        fun median(v: List<Double>) = v.sorted()[v.size / 2]
        println("After 50 m of walking: uncorrected %.2f m, one look %.2f m, corrected %.2f m".format(median(untouched), median(once), median(blended)))
        assertTrue(median(blended) < .6 * median(once))
        assertTrue(median(blended) < .5 * median(untouched))
    }

    /** The longer the visitor had looked, the slower a slip was corrected: 38 s after 20 looks and 106 s after 60. */
    @Test fun `a small slip is corrected quickly however long the visitor has looked`() {
        for (looks in listOf(5, 20, 60)) {
            val r = Random(4); val waits = ArrayList<Double>(); val steady = ArrayList<Double>(); val home = Placement(0.0, 0.0, 0.0, 0.0)
            repeat(100) {
                val filter = PlacementFilter(pivot); filter.start(.26, .3); var now = home; var time = 0L
                fun look() {
                    time += 2500
                    val seen = Placement(Math.toRadians(r.nextGaussian() * .3), r.nextGaussian() * .15, r.nextGaussian() * .15, r.nextGaussian() * .15)
                    now = filter.update(time, now, Fix(seen, .26, .3, 80, .05)).first
                }
                repeat(looks) { look() }
                steady += away(now, home)
                now = now.copy(x = now.x + .3); var n = 0
                while (away(now, home) > .18 && n < 100) { look(); n++ }
                waits += n * 2.5
            }
            waits.sort(); steady.sort()
            println("SLIP of 0.3 m after %d looks: gone to 60%% in %.0f s (9 in 10: %.0f s), steady error %.2f m".format(looks, waits[50], waits[90], steady[50]))
            assertTrue(waits[50] <= 15); assertTrue(steady[50] < .1)
        }
    }

    @Test fun `standing still is not walking and a renumbered world is not either`() {
        val steps = Footsteps(); val r = Random(2); var sum = 0.0
        repeat(5400) { sum += steps.at(r.nextGaussian() * .01, 1.5, r.nextGaussian() * .01) }
        assertEquals(0.0, sum, 1e-9)
        for (i in 1..300) sum += steps.at(i * .04, 1.5, 0.0)
        assertEquals(12.0, sum, .4)
        val before = sum
        sum += steps.at(20.0, 1.5, 0.0)
        assertEquals(before, sum, 1e-9)
        for (i in 1..100) sum += steps.at(20 + i * .04, 1.5, 0.0)
        assertEquals(before + 4, sum, .4)
    }

    @Test fun `the stated accuracy gets worse with walking until the visitor or the camera checks it`() {
        val filter = PlacementFilter(pivot); filter.start(.1, .3)
        fun now() = Accuracy.within(.15, filter.driftMetres)
        assertEquals(15, Accuracy.centimetres(now()))
        filter.walked(5.0); filter.walked(5.0)
        assertTrue("${now()}", now() in .25..0.35); assertTrue(!Accuracy.doubtful(.15, now()))
        repeat(6) { filter.walked(5.0) }
        println("ESTIMATE after 40 m: ${Accuracy.centimetres(now())} cm")
        assertTrue("${now()}", now() in .5..0.6); assertTrue(Accuracy.doubtful(.15, now()))
        filter.checked()
        assertTrue(now() < .3)
        // A long loss counts for more than a short one.
        val short = PlacementFilter(pivot).apply { start(.1, .3); disturbed(.5) }; val long = PlacementFilter(pivot).apply { start(.1, .3); disturbed(60.0) }
        assertTrue(short.driftMetres < .15); assertEquals(.3, long.driftMetres, 1e-6); assertTrue(long.sdMetres > .3)
        // Recognition removes the doubt as well.
        val home = Placement(0.0, 0.0, 0.0, 0.0)
        for (i in 1L..3) long.update(i * 1000, home, Fix(home, .1, .2, 80, .05))
        assertTrue(long.driftMetres < .1)
        assertEquals(5, Accuracy.centimetres(.01)); assertEquals(40, Accuracy.centimetres(.31))
    }

    /** The answer comes a second later, and ARCore has renumbered its world meanwhile. */
    @Test fun `a late answer lands in the right place after the world was renumbered`() {
        val near = Placement(.3, 1.0, 1.4, 2.0); val fix = Placement(-.4, 6.0, .2, -24.0)
        val relative = near.inverse().then(fix)
        val moved = Placement(Math.toRadians(1.0), .3, 0.0, .1)
        val now = moved.then(near).then(relative); val truth = moved.then(fix)
        assertEquals(0.0, away(now, truth), 1e-9); assertEquals(0.0, wrapAngle(now.yaw - truth.yaw), 1e-9)
        assertTrue("without that it would be wrong", away(fix, truth) > .1)
    }

    @Test fun `one wrong recognition is ignored but a real jump is followed`() {
        val filter = PlacementFilter(pivot); filter.start(.1, .2)
        val home = Placement(0.0, 0.0, 0.0, -20.0)
        val off = home.copy(x = 5.0, yaw = .2)
        var (now, outcome) = filter.update(1000, home, Fix(off, .1, .2, 60, .05))
        assertEquals(PlacementFilter.Outcome.IGNORED, outcome); assertEquals(home, now)
        filter.update(3000, now, Fix(home, .1, .2, 60, .05)).also { now = it.first; assertEquals(PlacementFilter.Outcome.USED, it.second) }
        // Scattered mistakes never agree, so they never move it.
        for ((i, x) in listOf(6.0, -7.0, 14.0, -21.0).withIndex()) {
            assertEquals(PlacementFilter.Outcome.IGNORED, filter.update(4000L + i * 500, now, Fix(home.copy(x = x), .1, .2, 60, .05)).second)
        }
        // Tracking slipped: the same new place three times.
        val outcomes = (0..2).map { i -> filter.update(30_000L + i * 1000, now, Fix(off.copy(x = 5 + i * .05), .1, .2, 60, .05)).also { now = it.first }.second }
        assertEquals(PlacementFilter.Outcome.MOVED, outcomes.last())
        assertEquals(5.05, now.x, .06); assertEquals(.2, now.yaw, 1e-6)
    }

    @Test fun `a turn correction keeps the front of the building still`() {
        val filter = PlacementFilter(doubleArrayOf(0.0, 0.0, 10.0)); filter.start(.5, 1.0)
        val now = Placement(0.0, 0.0, 0.0, 0.0)
        val turned = Placement(.01, now.worldX(0.0, 10.0) - 10 * kotlin.math.sin(.01), 0.0, now.worldZ(0.0, 10.0) - 10 * kotlin.math.cos(.01))
        val better = filter.update(1, now, Fix(turned, .05, .1, 90, .05)).first
        assertTrue(better.yaw > .005)
        assertEquals(now.worldX(0.0, 10.0), better.worldX(0.0, 10.0), 1e-9)
        assertEquals(now.worldZ(0.0, 10.0), better.worldZ(0.0, 10.0), 1e-9)
    }

    @Test fun `placements combine and invert`() {
        val p = Placement(.7, 3.0, 1.0, -9.0)
        val l = p.localOf(p.worldX(2.0, 5.0), 1.0 + 4.0, p.worldZ(2.0, 5.0))
        assertEquals(2.0, l[0], 1e-9); assertEquals(4.0, l[1], 1e-9); assertEquals(5.0, l[2], 1e-9)
        val o = Placement(.2, .5, .1, -.3); val both = p.then(o)
        val q = both.worldX(2.0, 5.0); val inner = p.worldX(o.worldX(2.0, 5.0), o.worldZ(2.0, 5.0))
        assertEquals(inner, q, 1e-9)
    }

    @Test fun `points off screen say which way to turn`() {
        fun p(x: Float, y: Float, w: Float) = floatArrayOf(x, y, w)
        assertEquals(Turn.NONE, OffScreen.turn(listOf(p(0f, 0f, 5f), p(9f, 0f, 5f))))
        assertEquals(Turn.RIGHT, OffScreen.turn(listOf(p(9f, 0f, 5f), p(12f, 1f, 5f))))
        assertEquals(Turn.LEFT, OffScreen.turn(listOf(p(-9f, 0f, 5f))))
        assertEquals(Turn.UP, OffScreen.turn(listOf(p(1f, 9f, 5f))))
        assertEquals(Turn.LEFT, OffScreen.turn(listOf(p(-3f, 0f, -5f))))
        assertEquals("fills the picture", Turn.NONE, OffScreen.turn(listOf(p(-9f, 0f, 5f), p(9f, 0f, 5f))))
    }

    @Test fun `two sightings give a position, and bad pairs are refused`() {
        fun ray(ox: Double, target: DoubleArray): Triangulate.Ray {
            val d = doubleArrayOf(target[0] - ox, target[1], target[2]); val n = sqrt(d.sumOf { it * it })
            return Triangulate.Ray(ox, 0.0, 0.0, d[0] / n, d[1] / n, d[2] / n)
        }
        val target = doubleArrayOf(3.0, 4.0, -30.0)
        val p = Triangulate.point(ray(0.0, target), ray(3.0, target))
        assertNotNull(p); for (i in 0..2) assertEquals(target[i], p!![i], 1e-6)
        assertNull("no walking between", Triangulate.point(ray(0.0, target), ray(.1, target)))
        assertNull("different details", Triangulate.point(ray(0.0, target), ray(3.0, doubleArrayOf(3.0, 5.0, -30.0))))
    }

    @Test fun `the shadow view covers the building for any sun`() {
        val low = floatArrayOf(-15f, 0f, -13f); val high = floatArrayOf(15f, 19f, 3f); val m = FloatArray(16)
        for (sun in listOf(floatArrayOf(.3f, .7f, .6f), floatArrayOf(-.9f, .1f, .2f), floatArrayOf(0f, 1f, 0f))) {
            ShadowView.fit(sun, low, high, m)
            for (c in 0..7) {
                val p = FloatArray(3) { if (c shr it and 1 == 0) low[it] else high[it] }
                for (row in 0..2) assertTrue(abs(m[row] * p[0] + m[4 + row] * p[1] + m[8 + row] * p[2] + m[12 + row]) <= 1.0001f)
            }
            // Farther from the sun must mean deeper in the shadow map.
            fun depth(k: Float) = m[2] * sun[0] * k + m[6] * sun[1] * k + m[10] * sun[2] * k
            assertTrue(depth(1f) < depth(0f))
        }
    }

    @Test fun `light follows the camera estimate and ignores broken ones`() {
        val light = Lighting(); val before = light.sun.copyOf()
        light.update(floatArrayOf(Float.NaN, 1f, 1f), FloatArray(27)); light.update(floatArrayOf(1f), FloatArray(27))
        assertTrue(before.contentEquals(light.sun))
        light.update(floatArrayOf(.4f, .4f, .4f), FloatArray(27) { if (it < 3) .5f else 0f })
        assertEquals(.4f, light.sun[0], 1e-5f); assertEquals(.5f * .282095f, light.sky[0], 1e-5f)
        light.update(floatArrayOf(4f, 4f, 4f), FloatArray(27))
        assertTrue("eases, no flicker", light.sun[0] in .41f..1f)
        assertTrue(light.tint.all { it in .5f..1.15f })
    }

    @Test fun `the shipped facade map is complete and survives saving`() {
        val fountain = LandmarkView.read(java.io.File("../../assets/ar/jerash-nymphaeum/landmarks.json").readBytes(), false) { java.util.Base64.getDecoder().decode(it) }
        assertTrue(fountain.size >= 3 && fountain.sumOf { it.points.size } > 5000)
        for (v in fountain) {
            assertEquals(v.points.size * 128, v.descriptors.size)
            assertTrue("on the fountain", v.points.all { abs(it.x) < 14 && it.y > -3.5 && it.y < 16 && it.z > -8.5 && it.z < 13.5 })
        }
        val temple = LandmarkView.read(java.io.File("../../assets/ar/amman-temple-of-hercules/landmarks.json").readBytes(), false) { java.util.Base64.getDecoder().decode(it) }
        assertTrue(temple.size >= 5 && temple.sumOf { it.points.size } > 15000)
        for (v in temple) assertTrue("around the temple", v.points.all { abs(it.x) <= 16.1 && it.y > -4.7 && it.y < 16.1 && it.z > -45.1 && it.z < 22.1 })
        val qasr = LandmarkView.read(java.io.File("../../assets/ar/petra-qasr-al-bint/landmarks.json").readBytes(), false) { java.util.Base64.getDecoder().decode(it) }
        assertTrue(qasr.size >= 6 && qasr.sumOf { it.points.size } > 15000)
        for (v in qasr) assertTrue("around Qasr al-Bint", v.points.all { abs(it.x) <= 17.1 && it.y > -1.7 && it.y < 19.1 && it.z > -30.1 && it.z < 2.1 })
        val file = java.io.File("../../assets/ar/petra-treasury/landmarks.json").readBytes()
        val views = LandmarkView.read(file, false) { java.util.Base64.getDecoder().decode(it) }
        assertTrue(views.size >= 3)
        for (v in views) {
            assertEquals(v.points.size * 128, v.descriptors.size); assertTrue(v.points.size >= 1000)
            assertTrue("on the facade", v.points.all { abs(it.x) < 16 && it.y > -19 && it.y < 21 && abs(it.z) < 6 })
        }
        val again = LandmarkView.read(LandmarkView.write(views) { java.util.Base64.getEncoder().encodeToString(it) }, true) { java.util.Base64.getDecoder().decode(it) }
        assertEquals(views.size, again.size); assertTrue(again.all { it.learned })
        assertTrue(views[0].descriptors.contentEquals(again[0].descriptors)); assertEquals(views[0].points[5].y, again[0].points[5].y, 1e-9)
    }

    @Test fun `camera pictures are averaged when shrunk, whatever the row padding`() {
        val stride = 12; val data = java.nio.ByteBuffer.allocate(stride * 4)
        for (y in 0 until 4) for (x in 0 until stride) data.put(y * stride + x, if (x < 8) ((x + y) % 2 * 200).toByte() else 99)
        val small = FacadeRecognizer.shrink(data, stride, 1, 4, 2, 2)
        assertTrue(small.all { (it.toInt() and 255) in 99..101 })
    }

    @Test fun aVisitorBesideAScanMadeFromTheFrontIsTold() {
        val pivot = doubleArrayOf(0.0, 5.0, 1.0)
        fun at(degrees: Double) = Math.toRadians(degrees).let { doubleArrayOf(40 * kotlin.math.sin(it), 1.6, 1 + 40 * kotlin.math.cos(it)) }
        assertFalse(isBeside(at(0.0), pivot, 25.0, false))
        assertFalse(isBeside(at(24.0), pivot, 25.0, false))
        for (side in listOf(-1, 1)) assertTrue(isBeside(at(side * 26.0), pivot, 25.0, false))
        assertTrue("No flicker at the limit", isBeside(at(24.0), pivot, 25.0, true))
        assertFalse(isBeside(at(21.0), pivot, 25.0, true))
        assertTrue("Behind the front", isBeside(at(170.0), pivot, 25.0, false))
        assertFalse("Full buildings have no limit", isBeside(at(80.0), pivot, 90.0, false))
    }
}
