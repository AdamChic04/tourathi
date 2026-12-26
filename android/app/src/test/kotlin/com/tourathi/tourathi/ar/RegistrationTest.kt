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

class RegistrationTest {
    private val columns = listOf(-8.56, -3.53, 3.53, 8.56).mapIndexed { i, x -> Landmark("column-$i", x, 0.0, 0.0, 1.02) }

    /** Simulated visitor: stands at local (x, z) with the eye at [eye] m and aims with [sd] degrees of error. */
    private fun sight(truth: Placement, spots: List<Pair<Double, Double>>, sd: Double, seed: Long, eye: Double = -0.1,
                      columns: List<Landmark> = this.columns, foot: Int = 1): List<Sighting> {
        val random = Random(seed)
        fun ray(spot: Pair<Double, Double>, i: Int, floor: Boolean): Sighting {
            val m = columns[i]
            val ox = truth.worldX(spot.first, spot.second); val oz = truth.worldZ(spot.first, spot.second)
            val oy = truth.y + eye
            var qx = truth.worldX(m.x, m.z) - ox; var qz = truth.worldZ(m.x, m.z) - oz
            val reach = hypot(qx, qz)
            val qy = if (floor) (truth.y + m.y - oy) * reach / (reach - m.radius) else truth.y + 1.5 - oy
            val e = Math.toRadians(random.nextGaussian() * sd)
            val rx = qx * Math.cos(e) - qz * Math.sin(e); qz = qx * Math.sin(e) + qz * Math.cos(e); qx = rx
            val up = qy + reach * Math.toRadians(random.nextGaussian() * sd)
            val n = sqrt(qx * qx + up * up + qz * qz)
            return Sighting(i, floor, ox, oy, oz, qx / n, up / n, qz / n)
        }
        return spots.flatMap { s -> columns.indices.map { ray(s, it, false) } + ray(s, foot, true) }
    }

    /** The four front columns of the Temple of Hercules stand above the visitor's eye. */
    @Test fun `marking works at the Amman temple`() {
        val amman = listOf(-7.32, -2.61, 2.61, 7.32).mapIndexed { i, x -> Landmark("column-$i", x, 0.0, 0.0, 1.25) }
        val truth = Placement(-.7, 3.0, 2.4, -9.0)
        for (distance in listOf(18.0, 25.0, 35.0)) for (angle in listOf(0, 35)) {
            fun spot(shift: Double): Pair<Double, Double> {
                val a = Math.toRadians(angle.toDouble())
                return Pair(distance * Math.sin(a) + shift * Math.cos(a), distance * Math.cos(a) - shift * Math.sin(a))
            }
            for (spots in listOf(listOf(spot(0.0)), listOf(spot(0.0), spot(-8.0)))) {
                val runs = (0L until 80).mapNotNull { Registration.solve(amman, sight(truth, spots, .2, 400 + it, -2.5, amman, 3)) }
                val off = runs.map { r -> amman.maxOf { hypot(r.placement.worldX(it.x, it.z) - truth.worldX(it.x, it.z), r.placement.worldZ(it.x, it.z) - truth.worldZ(it.x, it.z)) } }.sorted()
                println("AMMAN %2.0f m %2d deg %d spot(s): median %.2f m, 90%% %.2f m, shown %d of 80, good %d".format(distance, angle, spots.size,
                    off[off.size / 2], off[off.size * 9 / 10], runs.count { it.fit != Fit.POOR }, runs.count { it.fit == Fit.GOOD }))
                assertEquals(80, runs.size)
                if (spots.size == 2 && distance <= 25) assertTrue(runs.count { it.fit != Fit.POOR } >= 72)
            }
        }
    }

    /** The stumps of Qasr al-Bint are uneven in spacing and their plinths stand below the porch floor. */
    @Test fun `marking works at Qasr al-Bint`() {
        val qasr = listOf(-8.57, -3.55, 3.20, 8.25).mapIndexed { i, x -> Landmark("stump-$i", x, -1.45, -.85, 1.0) }
        val truth = Placement(.4, -2.0, 1.7, 6.0)
        for (distance in listOf(25.0, 35.0, 45.0)) for (angle in listOf(0, 30)) {
            fun spot(shift: Double): Pair<Double, Double> {
                val a = Math.toRadians(angle.toDouble())
                return Pair(distance * Math.sin(a) + shift * Math.cos(a), distance * Math.cos(a) - shift * Math.sin(a))
            }
            for (spots in listOf(listOf(spot(0.0)), listOf(spot(0.0), spot(-10.0)))) {
                val runs = (0L until 80).mapNotNull { Registration.solve(qasr, sight(truth, spots, .2, 700 + it, -2.95, qasr, 3)) }
                val off = runs.map { r -> qasr.maxOf { hypot(r.placement.worldX(it.x, it.z) - truth.worldX(it.x, it.z), r.placement.worldZ(it.x, it.z) - truth.worldZ(it.x, it.z)) } }.sorted()
                val rise = runs.map { r -> abs(r.placement.y - truth.y) }.sorted()
                println("QASR %2.0f m %2d deg %d spot(s): median %.2f m, 90%% %.2f m, height 90%% %.2f m, shown %d of 80, good %d".format(distance, angle, spots.size,
                    off[off.size / 2], off[off.size * 9 / 10], rise[rise.size * 9 / 10], runs.count { it.fit != Fit.POOR }, runs.count { it.fit == Fit.GOOD }))
                assertEquals(80, runs.size)
                if (spots.size == 2 && distance <= 25) assertTrue(runs.count { it.fit != Fit.POOR } >= 72)
            }
        }
    }

    /** At the Barracks the visitor marks wall corners and the gate, spread over 51 m and not in one line. */
    @Test fun `marking works at the Barracks`() {
        val marks = listOf(Landmark("tower", -23.35, .8, 0.0), Landmark("chapel", -.25, .65, 19.0), Landmark("gate", 14.19, .1, 0.0), Landmark("north", 27.75, -.13, 0.0))
        val truth = Placement(1.1, -4.0, .8, 3.0)
        for (distance in listOf(30.0, 45.0, 60.0)) for (side in listOf(5.0, 20.0)) {
            for (spots in listOf(listOf(side to distance), listOf(side to distance, side - 8 to distance))) {
                val runs = (0L until 80).mapNotNull { Registration.solve(marks, sight(truth, spots, .2, 900 + it, 1.6, marks, 2)) }
                val off = runs.map { r -> marks.maxOf { hypot(r.placement.worldX(it.x, it.z) - truth.worldX(it.x, it.z), r.placement.worldZ(it.x, it.z) - truth.worldZ(it.x, it.z)) } }.sorted()
                val rise = runs.map { r -> abs(r.placement.y - truth.y) }.sorted()
                println("BARRACKS %2.0f m, %2.0f m to the right, %d spot(s): median %.2f m, 90%% %.2f m, height 90%% %.2f m, shown %d of 80, good %d".format(distance, side, spots.size,
                    off[off.size / 2], off[off.size * 9 / 10], rise[rise.size * 9 / 10], runs.count { it.fit != Fit.POOR }, runs.count { it.fit == Fit.GOOD }))
                assertEquals(80, runs.size)
                if (spots.size == 2 && distance <= 45) assertTrue(runs.count { it.fit != Fit.POOR } >= 72)
            }
        }
    }

    /** At the West Church the visitor marks three pillars and a corner; the level is a ledge 1.9 m up, just above the eye. */
    @Test fun `marking works at the West Church`() {
        val marks = listOf(Landmark("left", -6.38, 1.9, 0.0), Landmark("middle", -.46, 1.9, 0.0), Landmark("right", 5.33, 1.9, 0.0), Landmark("corner", 17.45, 0.0, 3.49))
        val truth = Placement(-.7, 3.0, .4, -2.0)
        for (distance in listOf(15.0, 25.0, 35.0)) for (side in listOf(0.0, 8.0)) {
            for (spots in listOf(listOf(side to distance), listOf(side to distance, side - 8 to distance))) {
                val runs = (0L until 80).mapNotNull { Registration.solve(marks, sight(truth, spots, .2, 1200 + it, 1.6, marks, 1)) }
                val off = runs.map { r -> marks.maxOf { hypot(r.placement.worldX(it.x, it.z) - truth.worldX(it.x, it.z), r.placement.worldZ(it.x, it.z) - truth.worldZ(it.x, it.z)) } }.sorted()
                val rise = runs.map { r -> abs(r.placement.y - truth.y) }.sorted()
                println("CHURCH %2.0f m, %2.0f m to the right, %d spot(s): median %.2f m, 90%% %.2f m, height 90%% %.2f m, shown %d of 80, good %d".format(distance, side, spots.size,
                    off[off.size / 2], off[off.size * 9 / 10], rise[rise.size * 9 / 10], runs.count { it.fit != Fit.POOR }, runs.count { it.fit == Fit.GOOD }))
                assertEquals(80, runs.size)
                if (spots.size == 2 && distance <= 25) assertTrue(runs.count { it.fit != Fit.POOR } >= 72)
            }
        }
    }

    @Test fun `exact sightings recover the placement from any session heading`() {
        for (degrees in -170..180 step 35) for (spot in listOf(0.0 to 15.0, 12.6 to 36.0, -9.0 to 20.0)) {
            val truth = Placement(Math.toRadians(degrees.toDouble()), 4.0, -0.7, -22.0)
            val r = Registration.solve(columns, sight(truth, listOf(spot), 0.0, 1))
            assertNotNull("heading $degrees", r)
            assertEquals(0.0, r!!.placement.distanceTo(truth), 1e-3)
            assertEquals(0.0, wrapAngle(r.placement.yaw - truth.yaw), 1e-5)
        }
    }

    @Test fun `a second viewpoint halves the facing error and earns a good fit`() {
        val truth = Placement(0.4, 1.0, 0.3, -25.0)
        fun trial(spots: List<Pair<Double, Double>>): Triple<Double, Double, Int> {
            val yaw = ArrayList<Double>(); val metres = ArrayList<Double>(); var good = 0
            for (seed in 0 until 150L) {
                val r = Registration.solve(columns, sight(truth, spots, 0.2, seed)) ?: continue
                yaw += Math.toDegrees(abs(wrapAngle(r.placement.yaw - truth.yaw))); metres += r.placement.distanceTo(truth)
                if (r.fit == Fit.GOOD) good++
            }
            yaw.sort(); metres.sort()
            return Triple(yaw[yaw.size / 2], metres[metres.size * 9 / 10], good)
        }
        val one = trial(listOf(0.0 to 25.0)); val two = trial(listOf(-5.0 to 25.0, 5.0 to 25.0))
        println("ACCURACY one spot: median facing ${one.first} deg, 90% position ${one.second} m, good ${one.third}/150")
        println("ACCURACY two spots: median facing ${two.first} deg, 90% position ${two.second} m, good ${two.third}/150")
        assertTrue(two.first < one.first * 0.65)
        assertTrue(two.second < 0.35)
        assertTrue("one spot at 25 m must ask for another", one.third < 15)
        assertTrue(two.third > 120)
    }

    @Test fun `stated uncertainty is honest`() {
        val truth = Placement(-1.2, 0.0, 0.0, -20.0)
        var inside = 0; var n = 0
        for (seed in 0 until 200L) {
            val r = Registration.solve(columns, sight(truth, listOf(-4.0 to 22.0, 4.0 to 22.0), 0.2, seed)) ?: continue
            n++
            if (Math.toDegrees(abs(wrapAngle(r.placement.yaw - truth.yaw))) < 2 * r.yawSdDegrees) inside++
        }
        println("ACCURACY within two stated sigmas: $inside of $n")
        assertTrue(inside > n * 0.88)
    }

    @Test fun `real photo of the porch fits the published plan`() {
        // Axis positions read from "Petra Great Temple 2392.jpg" (Dosseman, Wikimedia Commons, CC BY-SA 4.0), 26 mm lens.
        val focal = 26.0 / 36.0 * 3840
        val rays = listOf(1517.0, 1831.0, 2323.0, 2705.0).mapIndexed { i, u ->
            Sighting(i, false, 0.0, 0.0, 0.0, u - 1920, 0.0, -focal)
        }
        val r = Registration.solve(columns, rays + Sighting(1, true, 0.0, 0.0, 0.0, 1831.0 - 1920, 0.0, -focal))
        assertNotNull(r)
        println("ACCURACY photo: rms ${r!!.rmsDegrees} deg, fit ${r.fit}")
        assertTrue(r.rmsDegrees < 0.3)
        // Independent check: 1.5 m shafts measured 98, 107, 112 and 121 px wide.
        listOf(98, 107, 112, 121).forEachIndexed { i, px ->
            val byWidth = focal * 1.5 / px
            val byPlan = hypot(r.placement.worldX(columns[i].x, 0.0), r.placement.worldZ(columns[i].x, 0.0))
            println("ACCURACY photo column $i: plan $byPlan m, width $byWidth m")
            assertTrue(abs(byPlan - byWidth) / byWidth < 0.10)
        }
    }

    @Test fun `wrong columns are refused`() {
        val s = sight(Placement(0.0, 0.0, 0.0, -20.0), listOf(-4.0 to 22.0, 4.0 to 22.0), 0.0, 1)
        val swapped = s.map { if (it.floor) it else it.copy(landmark = when (it.landmark) { 0 -> 1; 1 -> 0; else -> it.landmark }) }
        val r = Registration.solve(columns, swapped)
        assertTrue(r == null || r.fit == Fit.POOR)
        assertNull(Registration.solve(columns, s.filter { it.landmark != 2 }))
        assertNull(Registration.solve(columns, s.filter { !it.floor }))
    }

    private fun anchors(p: Placement, shift: (Int) -> Double = { 0.0 }) = columns.mapIndexed { i, m ->
        AnchorFusion.Point(m.x, m.y, m.z, p.worldX(m.x, m.z) + shift(i), p.y + m.y, p.worldZ(m.x, m.z))
    }

    @Test fun `anchors give one rigid placement and expose disagreement`() {
        val truth = Placement(2.1, -3.0, 0.5, 9.0)
        val exact = AnchorFusion.fit(anchors(truth))!!
        assertEquals(0.0, exact.placement.distanceTo(truth), 1e-9)
        assertEquals(0.0, wrapAngle(exact.placement.yaw - truth.yaw), 1e-9)
        assertEquals(0.0, exact.spreadMetres, 1e-9)
        val drifted = AnchorFusion.fit(anchors(truth) { if (it == 3) 0.8 else 0.0 })!!
        assertTrue("one bad anchor is averaged down", drifted.placement.distanceTo(truth) < 0.45)
        assertTrue(drifted.spreadMetres > 0.1)
        assertNull(AnchorFusion.fit(anchors(truth).take(1)))
    }

    private fun matrix(p: Placement) = FloatArray(16).also(p::toMatrix)

    @Test fun `small corrections ease in and large ones jump`() {
        val s = PlacementEasing()
        val a = Placement(0.0, 0.0, 0.0, 0.0); val near = Placement(0.01, 0.2, 0.0, 0.0)
        assertEquals(a, s.step(a, 0.033))
        s.corrected(a, near)
        val first = s.step(near, 0.033)
        assertTrue(first.x > 0 && first.x < 0.05)
        repeat(90) { s.step(near, 0.033) }
        assertEquals(0.2, s.step(near, 0.033).x, 0.002)
        // A second correction before the first has finished continues from what is on the screen.
        s.corrected(near, a); val shown = s.step(a, 0.033).x
        s.corrected(a, Placement(0.0, 0.1, 0.0, 0.0))
        assertEquals(shown, s.step(Placement(0.0, 0.1, 0.0, 0.0), 0.0).x, 1e-9)
        val far = Placement(0.0, 5.0, 0.0, 0.0)
        s.corrected(a, far)
        assertEquals(far, s.step(far, 0.033))
    }

    /** ARCore renumbers its world: camera and anchors move together, so the building must not move in the picture. */
    @Test fun `a corrected ARCore world does not move the building in the picture`() {
        for (moved in listOf(Placement(0.0, .3, 0.0, 0.0), Placement(Math.toRadians(4.9), .6, -.1, .4), Placement(1.2, 7.0, 0.0, -3.0))) for (easing in listOf(false, true)) {
            val s = PlacementEasing(); var camera = Placement(.2, 1.0, 1.5, 0.0); var building = Placement(.4, 2.0, 0.0, -25.0)
            if (easing) s.corrected(building.then(Placement(.02, .3, 0.0, 0.0)), building)
            val before = camera.inverse().then(s.step(building, 0.0))
            camera = moved.then(camera); building = moved.then(building)
            val after = camera.inverse().then(s.step(building, 0.0))
            for ((a, b) in matrix(before).zip(matrix(after))) assertEquals(a, b, 1e-4f)
        }
    }

    @Test fun `a phone call does not use up the time for finding the place again`() {
        val m = AlignmentMonitor()
        assertEquals(Health.LOST, m.update(1_000, true, false, 0, 0, 5, 0.0))
        m.resumed()                                 // two minutes later
        assertEquals(Health.LOST, m.update(121_000, true, false, 0, 0, 5, 0.0))
        assertEquals(Health.LOST, m.update(160_000, true, false, 0, 0, 5, 0.0))
        assertEquals(Health.REALIGN, m.update(167_000, true, false, 0, 0, 5, 0.0))
        // Even then the anchors are kept, and the building returns when ARCore finds them.
        assertEquals(Health.ALIGNED, m.update(200_000, true, true, 5, 0, 5, 0.0))
    }

    @Test fun `a mark uses the camera pictures from before the tap`() {
        fun aim(degrees: Double) = floatArrayOf(Math.sin(Math.toRadians(degrees)).toFloat(), 0f, -Math.cos(Math.toRadians(degrees)).toFloat())
        val at = floatArrayOf(0f, 1.5f, 0f); val k = AimKeeper()
        for (i in 1..10) k.add(i * 33L, at, aim(10.0))
        assertNull(k.take())
        repeat(5) { k.add(330, at, aim(10.0)) }     // the same picture drawn again is not another one
        assertNull(k.take())
        for (i in 11..12) k.add(i * 33L, at, aim(10.0))
        for (i in 13..15) k.add(i * 33L, at, aim(12.0))   // the tap shakes the phone
        val aim = k.take()!!
        assertTrue(aim.steady); assertEquals(aim(10.0)[0], aim.direction[0], 1e-5f); assertEquals(1.5f, aim.origin[1], 1e-6f)
        assertNull("used once", k.take())
        for (i in 20..40) k.add(i * 33L, at, aim(10 + i * .15))
        assertFalse(k.take()!!.steady)
    }

    /** One foot is buried 40 cm deeper than the visitor thinks: only a second one can reveal it. */
    @Test fun `a second foot reveals a hidden one`() {
        val truth = Placement(.4, 1.0, .5, -20.0); val spots = listOf(-4.0 to 14.0, 4.0 to 14.0)
        fun second(seed: Long, sd: Double, marks: List<Landmark>) = sight(truth, spots.take(1), sd, seed, 1.6, marks, 3).last()
        val one = Registration.solve(columns, sight(truth, spots, 0.0, 1, 1.6))!!
        assertEquals(0.0, one.heightGap, 1e-9)
        val both = Registration.solve(columns, sight(truth, spots, 0.0, 1, 1.6) + second(1, 0.0, columns))!!
        assertEquals(0.0, both.heightGap, 1e-3); assertEquals(truth.y, both.placement.y, 1e-3)
        // The rubble beside column 3 is 40 cm high, so its foot is seen too high.
        val buried = columns.mapIndexed { i, m -> if (i == 3) m.copy(y = .4) else m }
        val wrong = Registration.solve(columns, sight(truth, spots, 0.0, 1, 1.6) + second(1, 0.0, buried))!!
        assertEquals(.4, wrong.heightGap, .02); assertEquals("average of the two", truth.y + .2, wrong.placement.y, .02)
        for (distance in listOf(8.0, 14.0, 25.0, 35.0)) {
            fun gaps(marks: List<Landmark>) = (0L until 400).count { seed ->
                val near = listOf(-4.0 to distance, 4.0 to distance)
                Registration.solve(columns, sight(truth, near, .2, seed, 1.6) + sight(truth, near.take(1), .2, 5000 + seed, 1.6, marks, 3).last())!!.heightGap > Registration.MAX_HEIGHT_GAP
            } / 4.0
            val calm = gaps(columns); val warned = gaps(buried)
            println("SECOND FOOT %2.0f m: warned without reason %.0f%%, with a foot 40 cm under rubble %.0f%%".format(distance, calm, warned))
            if (distance <= 14) { assertTrue(calm < 5); assertTrue(warned > 95) }
        }
    }

    @Test fun `from two spots the wrong mark is named`() {
        val truth = Placement(.4, 1.0, .5, -20.0); var right = 0; var n = 0
        for (seed in 0L until 60) for (k in 0..3) {
            val good = sight(truth, listOf(-4.0 to 22.0, 4.0 to 22.0), .1, seed)
            val a = Math.toRadians(2.0); val s = good[5 + k]
            val wrong = good.toMutableList().also { it[5 + k] = s.copy(dx = s.dx * Math.cos(a) - s.dz * Math.sin(a), dz = s.dx * Math.sin(a) + s.dz * Math.cos(a)) }
            val r = Registration.solve(columns, wrong) ?: continue
            if (r.rmsDegrees <= Registration.MAX_RMS_DEGREES) continue; n++
            if (r.worst == 5 + k) right++
        }
        println("WRONG MARK named correctly in $right of $n")
        assertTrue(right > n * .9)
    }

    @Test fun `overlay hides when tracking stops and recovers or asks to realign`() {
        val m = AlignmentMonitor(1000)
        assertEquals(Health.SEARCHING, m.update(0, false, true, 0, 0, 0, 0.0))
        assertEquals(Health.ALIGNED, m.update(10, true, true, 4, 0, 4, 0.02))
        assertEquals(Health.LOST, m.update(20, true, false, 0, 0, 4, 0.0))
        assertEquals(Health.ALIGNED, m.update(500, true, true, 4, 0, 4, 0.02))
        assertEquals(Health.LOST, m.update(600, true, true, 1, 0, 4, 0.0))
        assertEquals(Health.REALIGN, m.update(1700, true, true, 1, 0, 4, 0.0))
        m.reset()
        assertEquals(Health.ALIGNED, m.update(2000, true, true, 4, 0, 4, 0.9))
        assertEquals(Health.CHECK, m.update(4100, true, true, 4, 0, 4, 0.9))
        assertEquals(Health.REALIGN, m.update(4200, true, true, 1, 3, 4, 0.0))
    }

    @Test fun `matrix matches the placement`() {
        val p = Placement(0.7, 1.0, 2.0, 3.0); val m = FloatArray(16); p.toMatrix(m)
        val x = m[0] * 4 + m[8] * -5 + m[12]; val z = m[2] * 4 + m[10] * -5 + m[14]
        assertEquals(p.worldX(4.0, -5.0), x.toDouble(), 1e-5)
        assertEquals(p.worldZ(4.0, -5.0), z.toDouble(), 1e-5)
        assertFalse(m[15] != 1f)
    }

    /** Where the visitor stands matters while marking. Prints the table used in the documentation. */
    @Test fun `marking works from the side as well as from the front`() {
        val truth = Placement(.4, 2.0, -1.0, -3.0)
        for (distance in listOf(12.0, 18.0, 25.0, 35.0)) for (angle in listOf(0, 30, 50)) {
            fun spot(shift: Double): Pair<Double, Double> {
                val a = Math.toRadians(angle.toDouble())
                return Pair(distance * Math.sin(a) + shift * Math.cos(a), distance * Math.cos(a) - shift * Math.sin(a))
            }
            for (spots in listOf(listOf(spot(0.0)), listOf(spot(0.0), spot(-8.0)))) {
                val runs = (0L until 80).mapNotNull { Registration.solve(columns, sight(truth, spots, .2, 900 + it)) }
                // Largest error of any column foot, which is what the visitor sees.
                val off = runs.map { r -> columns.maxOf { hypot(r.placement.worldX(it.x, it.z) - truth.worldX(it.x, it.z), r.placement.worldZ(it.x, it.z) - truth.worldZ(it.x, it.z)) } }.sorted()
                println("MARK %2.0f m %2d deg %d spot(s): median %.2f m, 90%% %.2f m, shown %d of 80, good %d".format(distance, angle, spots.size,
                    off[off.size / 2], off[off.size * 9 / 10], runs.count { it.fit != Fit.POOR }, runs.count { it.fit == Fit.GOOD }))
                assertEquals(80, runs.size)
                if (spots.size == 2 && distance <= 25) assertTrue(runs.count { it.fit != Fit.POOR } >= 72)
            }
        }
    }
}
