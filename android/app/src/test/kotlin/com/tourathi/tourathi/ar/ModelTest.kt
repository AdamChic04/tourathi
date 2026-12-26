package com.tourathi.tourathi.ar

import java.io.File
import kotlin.math.abs
import kotlin.math.sqrt
import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/** Reads the files that ship in the app. */
class ModelTest {
    private val assets = generateSequence(File("").absoluteFile) { it.parentFile }.map { File(it, "assets/ar") }.first { it.isDirectory }
    private val catalog = JSONObject(File(assets, "catalog.json").readText()).getJSONArray("experiences")
    private fun monument(id: String) = (0 until catalog.length()).map { catalog.getJSONObject(it) }.first { it.getString("id") == id }

    @Test fun `every shipped monument opens`() {
        for (i in 0 until catalog.length()) for (arabic in listOf(false, true)) {
            val m = Monument(catalog.getJSONObject(i), arabic)
            val glb = Glb.parse(File(assets, "${m.id}/${m.modelFile}").readBytes())
            assertTrue(glb.lods.all { it.indexCount > 3000 })
            assertTrue(m.confidence.isNotBlank() && m.sources.isNotEmpty())
            m.landmarksFile?.let { assertTrue(File(assets, "${m.id}/$it").isFile) }
            m.textureFile?.let { assertTrue(File(assets, "${m.id}/$it").isFile) }
        }
    }

    @Test fun `temple shafts stand on the landmarks the visitor marks`() {
        val m = Monument(monument("petra-great-temple"), false)
        val lod = Glb.parse(File(assets, "${m.id}/${m.modelFile}").readBytes()).lods[0]
        val p = lod.position
        for (mark in m.landmarks) {
            // Shaft ring about 5 m up, above the base and below the capital.
            val ring = (0 until lod.vertexCount).map { i -> FloatArray(3) { k -> p.data.getFloat(i * p.stride + k * 4) } }
                .filter { it[1] in 0.8f..12f && abs(it[0] - mark.x) < 1.0 && abs(it[2] - mark.z) < 1.0 }
            assertTrue(ring.size > 20)
            assertEquals(mark.x, (ring.maxOf { it[0] } + ring.minOf { it[0] }) / 2.0, 0.02)
            assertEquals(mark.z, (ring.maxOf { it[2] } + ring.minOf { it[2] }) / 2.0, 0.02)
            assertEquals(1.5, (ring.maxOf { it[0] } - ring.minOf { it[0] }).toDouble(), 0.05)
        }
    }

    @Test fun `tapping the fountain names the part in front`() {
        val m = Monument(monument("jerash-nymphaeum"), false)
        val picker = Picker(Glb.parse(File(assets, "${m.id}/${m.modelFile}").readBytes()).lods.last())
        fun at(x: Float, y: Float, z: Float, towards: FloatArray, min: Float = .2f): String? {
            val d = FloatArray(3) { towards[it] - floatArrayOf(x, y, z)[it] }; val n = sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2])
            val hit = picker.pick(floatArrayOf(x, y, z), FloatArray(3) { d[it] / n }, min) ?: return null
            return m.parts.firstOrNull { it.holds(hit) }?.name
        }
        // From the street the porch column hides the wing; between the columns the same spot is the wall.
        assertEquals("Tall porch columns", at(10.64f, 1f, 22f, floatArrayOf(10.64f, 3f, 0f)))
        assertEquals("Marble storey", at(8f, 1f, 8f, floatArrayOf(8f, 3f, 0f)))
        assertEquals("Red granite bowl", at(0f, 1f, 12f, floatArrayOf(0f, -1.4f, 5.5f)))
        assertEquals("Basin and lion heads", at(1.4f, 0f, 12f, floatArrayOf(4f, -.8f, 3f)))
        assertEquals("Painted storey", at(0f, 0f, 8f, floatArrayOf(1.6f, 8f, -5f)))
        assertEquals("Half-dome", at(0f, 0f, 8f, floatArrayOf(.3f, 13f, -4f)))
        assertEquals("Porch roof", at(8.4f, 0f, 25f, floatArrayOf(8.4f, 11f, 10f)))
        // The roof over the porch is a guess, so hiding guesses must remove it.
        assertTrue(at(8.4f, 0f, 25f, floatArrayOf(8.4f, 11f, 10f), .5f) != "Porch roof")
    }

    @Test fun `Amman temple stands on the marks and shows real stone where it stands`() {
        val m = Monument(monument("amman-temple-of-hercules"), false)
        val lod = Glb.parse(File(assets, "${m.id}/${m.modelFile}").readBytes()).lods[0]
        val p = lod.position; val c = lod.color!!
        val heights = listOf(7.65, 5.1, 13.38, 13.38)     // what is upright today
        m.landmarks.forEachIndexed { k, mark ->
            val shaft = (0 until lod.vertexCount).filter { (c.data.get(it * c.stride + 3).toInt() and 255) == 255 }
                .map { i -> FloatArray(3) { a -> p.data.getFloat(i * p.stride + a * 4) } }
                .filter { it[1] > 1.5f && it[1] < 13.39f && abs(it[0] - mark.x) < 1.2 && abs(it[2] - mark.z) < 1.2 }
            val round = shaft.filter { it[1] < 11.7f }     // below the capital and the beam
            assertEquals(mark.x, (round.maxOf { it[0] } + round.minOf { it[0] }) / 2.0, 0.03)
            assertEquals(mark.z, (round.maxOf { it[2] } + round.minOf { it[2] }) / 2.0, 0.03)
            assertEquals(heights[k], shaft.maxOf { it[1] }.toDouble(), 0.05)
        }
        val picker = Picker(Glb.parse(File(assets, "${m.id}/${m.modelFile}").readBytes()).lods.last())
        fun at(x: Float, y: Float, z: Float, to: FloatArray): String? {
            val d = FloatArray(3) { to[it] - floatArrayOf(x, y, z)[it] }; val n = sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2])
            val hit = picker.pick(floatArrayOf(x, y, z), FloatArray(3) { d[it] / n }, .2f) ?: return null
            return m.parts.firstOrNull { it.holds(hit) }?.name
        }
        assertEquals("Porch columns", at(2.61f, -2.4f, 28f, floatArrayOf(2.61f, 6f, 0f)))
        assertEquals("Inscribed beam", at(5f, -2.4f, 28f, floatArrayOf(5f, 13.9f, .7f)))
        assertEquals("Gable", at(0f, -2.4f, 32f, floatArrayOf(0f, 18.5f, .5f)))
        assertEquals("Front steps", at(0f, -2.4f, 28f, floatArrayOf(0f, -2.4f, 5f)))
        assertEquals("Inner room", at(0f, 1f, 6f, floatArrayOf(.8f, 3f, -13f)))
        assertEquals("Inner room", at(40f, 2f, -20f, floatArrayOf(8f, 6f, -22f)))
        assertEquals("Roof", at(30f, 30f, -20f, floatArrayOf(3f, 20.5f, -22f)))
    }

    @Test fun `Qasr al-Bint stands on its stumps and shows real stone where it stands`() {
        val m = Monument(monument("petra-qasr-al-bint"), false)
        val lod = Glb.parse(File(assets, "${m.id}/${m.modelFile}").readBytes()).lods[0]
        val p = lod.position; val c = lod.color!!
        val heights = listOf(1.5, 2.1, .85, 3.35)         // what is upright today
        m.landmarks.forEachIndexed { k, mark ->
            assertEquals(-1.45, mark.y, 1e-6)             // the plinths stand below the porch floor
            val stump = (0 until lod.vertexCount).filter { (c.data.get(it * c.stride + 3).toInt() and 255) == 255 }
                .map { i -> FloatArray(3) { a -> p.data.getFloat(i * p.stride + a * 4) } }
                .filter { it[1] > .25f && abs(it[0] - mark.x) < 1.0 && abs(it[2] - mark.z) < 1.0 }
            assertEquals(mark.x, (stump.maxOf { it[0] } + stump.minOf { it[0] }) / 2.0, 0.03)
            assertEquals(mark.z, (stump.maxOf { it[2] } + stump.minOf { it[2] }) / 2.0, 0.03)
            assertEquals(heights[k], stump.maxOf { it[1] }.toDouble(), 0.05)
        }
        val picker = Picker(Glb.parse(File(assets, "${m.id}/${m.modelFile}").readBytes()).lods.last())
        fun at(x: Float, y: Float, z: Float, to: FloatArray): String? {
            val d = FloatArray(3) { to[it] - floatArrayOf(x, y, z)[it] }; val n = sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2])
            val hit = picker.pick(floatArrayOf(x, y, z), FloatArray(3) { d[it] / n }, .2f) ?: return null
            return m.parts.firstOrNull { it.holds(hit) }?.name
        }
        assertEquals("Giant columns", at(3.2f, -2.9f, 35f, floatArrayOf(3.2f, 6f, -.8f)))
        assertEquals("Corner piers", at(-13f, -2.9f, 35f, floatArrayOf(-13.1f, 7f, 0f)))
        assertEquals("Frieze and cornice", at(0f, -2.9f, 35f, floatArrayOf(0f, 15.8f, 0f)))
        assertEquals("Gable", at(0f, -2.9f, 45f, floatArrayOf(0f, 19f, 0f)))
        assertEquals("the doorway is open", "Sanctuary", at(0f, 1f, 8f, floatArrayOf(1f, 4f, -10.2f)))
        assertEquals("Great door", at(0f, 1f, 8f, floatArrayOf(3.1f, 4f, -9.6f)))
        assertEquals("Marble stairs", at(0f, -2.9f, 35f, floatArrayOf(0f, -3f, 8f)))
        assertEquals("Side walls", at(-45f, 0f, -10f, floatArrayOf(-13.9f, 11f, -10f)))
        assertEquals("Roof", at(-30f, 40f, -15f, floatArrayOf(-4f, 20f, -15f)))
    }

    @Test fun `the Barracks marks lie on real stone and one-sided parts stay on their side`() {
        val m = Monument(monument("mafraq-umm-al-jimal-barracks"), false)
        assertTrue(m.marksEdges)
        val lod = Glb.parse(File(assets, "${m.id}/${m.modelFile}").readBytes()).lods[0]
        val p = lod.position; val c = lod.color!!
        val real = (0 until lod.vertexCount).filter { (c.data.get(it * c.stride + 3).toInt() and 255) == 255 }
            .map { i -> FloatArray(3) { a -> p.data.getFloat(i * p.stride + a * 4) } }
        fun right(low: Float, high: Float, from: Double, to: Double, z: Double) =
            real.filter { it[1] in low..high && it[0] > from && it[0] < to && abs(it[2] - z) < .02 }.maxOf { it[0] }.toDouble()
        val (tower, chapel, gate, north) = m.landmarks
        assertEquals(right(8f, 12f, -29.0, -23.0, 0.0), tower.x, .02)
        assertEquals(right(.9f, 4f, -5.0, .5, 19.0), chapel.x, .02); assertEquals(19.0, chapel.z, 0.0)
        assertEquals(right(0f, 6f, 20.0, 29.0, 0.0), north.x, .02)
        val opening = real.filter { abs(it[0] - gate.x) < 1.0 && it[1] > .05f && it[1] < 1.58f && abs(it[2] + .30) < .01 }
        assertEquals(gate.x, (opening.maxOf { it[0] } + opening.minOf { it[0] }) / 2.0, .02)
        assertEquals(.93, (opening.maxOf { it[0] } - opening.minOf { it[0] }).toDouble(), .02)
        val picker = Picker(Glb.parse(File(assets, "${m.id}/${m.modelFile}").readBytes()).lods.last())
        fun at(x: Float, y: Float, z: Float, to: FloatArray): String? {
            val d = FloatArray(3) { to[it] - floatArrayOf(x, y, z)[it] }; val n = sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2])
            val hit = picker.pick(floatArrayOf(x, y, z), FloatArray(3) { d[it] / n }, .2f) ?: return null
            return m.parts.firstOrNull { it.holds(hit) }?.name
        }
        val eye = floatArrayOf(6f, 1.6f, 45f)
        fun seen(vararg to: Float) = at(eye[0], eye[1], eye[2], to)
        assertEquals("Corner tower", seen(-25.5f, 10f, 0f))
        assertEquals("Boxes on the tower", seen(-25.5f, 12.6f, .6f))
        assertEquals("Outer wall", seen(25.5f, 7f, 0f))
        assertEquals("Gate", seen(14.2f, 1f, -.2f))
        assertEquals("Box above the gate", seen(14.1f, 6.2f, .75f))
        assertEquals("Chapel", seen(-6f, 3f, 19f))
        assertEquals("Outer wall", at(-14.2f, 1.6f, 12f, floatArrayOf(-14.2f, 1.5f, 0f)))
        assertEquals("High west block", at(2f, 1.6f, -12f, floatArrayOf(2f, 7.8f, -24f)))
        assertEquals("Balcony", at(2f, 2f, -12f, floatArrayOf(2f, 4.05f, -23f)))
        assertEquals("Rooms around the yard", at(0f, 1.6f, -16f, floatArrayOf(22f, 3f, -16f)))
        assertEquals("Upper floor", at(-16f, 7f, 20f, floatArrayOf(-16f, 7f, 0f)))
        assertEquals("Yard", at(0f, 12f, -14f, floatArrayOf(1f, 0f, -14f)))
    }

    @Test fun `the West Church marks lie on real stone and its parts are told apart`() {
        val m = Monument(monument("mafraq-umm-al-jimal-west-church"), false)
        assertTrue(m.marksEdges && m.levelName!!.contains("ledge"))
        for (id in listOf("petra-great-temple", "mafraq-umm-al-jimal-barracks")) assertNull(Monument(monument(id), false).levelName)
        val lod = Glb.parse(File(assets, "${m.id}/${m.modelFile}").readBytes()).lods[0]
        val p = lod.position; val c = lod.color!!
        val real = (0 until lod.vertexCount).filter { (c.data.get(it * c.stride + 3).toInt() and 255) == 255 }
            .map { i -> FloatArray(3) { a -> p.data.getFloat(i * p.stride + a * 4) } }
        val piers = m.landmarks.take(3); val corner = m.landmarks[3]
        for (mark in piers) {
            // Shaft of the pillar below its ledge, on the side towards the visitor.
            val shaft = real.filter { it[1] < 1.6f && abs(it[2]) < .02 && it[0] > mark.x - 1 && it[0] < mark.x + .6 }
            assertEquals(mark.id, mark.x, shaft.minOf { it[0] }.toDouble(), .02)
            val ledge = real.filter { it[1] < 1.95f && it[2] > .1f && it[2] < .15f && abs(it[0] - mark.x) < 1.2 }
            assertEquals(mark.y, ledge.maxOf { it[1] }.toDouble(), .01)
        }
        assertEquals(corner.x, real.maxOf { it[0] }.toDouble(), .02); assertEquals(corner.z, real.maxOf { it[2] }.toDouble(), .02)
        val picker = Picker(Glb.parse(File(assets, "${m.id}/${m.modelFile}").readBytes()).lods.last())
        fun at(x: Float, y: Float, z: Float, to: FloatArray): String? {
            val d = FloatArray(3) { to[it] - floatArrayOf(x, y, z)[it] }; val n = sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2])
            val hit = picker.pick(floatArrayOf(x, y, z), FloatArray(3) { d[it] / n }, .2f) ?: return null
            return m.parts.firstOrNull { it.holds(hit) }?.name
        }
        fun seen(vararg to: Float) = at(3f, 1.6f, 22f, to)
        assertEquals("Side walls", seen(-6f, 4f, 3.49f))
        assertEquals("West towers", seen(-15f, 8f, 3.49f))
        assertEquals("East end", seen(17f, 4f, 3.49f))
        assertEquals("Upper windows", seen(0f, 8f, 0f))
        assertEquals("Main roof", at(0f, 25f, 20f, floatArrayOf(0f, 9.6f, -2f)))
        assertEquals("Porch", at(-35f, 1.6f, -4.3f, floatArrayOf(-17.5f, 5.2f, -4.3f)))
        assertEquals("West front", at(-35f, 9f, -4.3f, floatArrayOf(-12.8f, 9f, -4.3f)))
        val inside = floatArrayOf(-8f, 1.6f, -4.3f)
        assertEquals("Rows of arches", at(inside[0], inside[1], inside[2], floatArrayOf(-5.9f, 3.5f, -.91f)))
        assertEquals("Mosaic floor", at(inside[0], inside[1], inside[2], floatArrayOf(-3f, 0f, -4.3f)))
        assertEquals("Apse", at(inside[0], inside[1], inside[2], floatArrayOf(16.6f, 3f, -4.3f)))
        assertEquals("Side roofs", at(-8f, 1.6f, 1.3f, floatArrayOf(-6f, 5.5f, 1.3f)))
    }

    @Test fun `every part of the fountain has a description`() {
        for (id in listOf("jerash-nymphaeum", "petra-great-temple", "amman-temple-of-hercules", "petra-qasr-al-bint", "mafraq-umm-al-jimal-barracks", "mafraq-umm-al-jimal-west-church")) {
            val m = Monument(monument(id), false)
            val lod = Glb.parse(File(assets, "$id/${m.modelFile}").readBytes()).lods[0]
            val c = lod.color!!; val p = lod.position; var missing = 0
            for (i in 0 until lod.vertexCount) {
                if ((c.data.get(i * c.stride + 3).toInt() and 255) < 80) continue
                fun v(k: Int) = p.data.getFloat(i * p.stride + k * 4)
                if (m.parts.none { it.holds(Picker.Hit(v(0), v(1), v(2), 1f, 1f)) }) missing++
            }
            assertEquals(id, 0, missing)
        }
    }

    @Test fun `damaged models are refused`() {
        val good = File(assets, "petra-great-temple/model.glb").readBytes()
        val bad = listOf(good.copyOf(100), good.copyOf(good.size - 8), ByteArray(64), good.copyOf().also { it[0] = 0 },
            good.copyOf().also { b -> for (i in b.size - 400 until b.size) b[i] = -1 })
        for (b in bad) try { Glb.parse(b); throw AssertionError("accepted") } catch (_: IllegalArgumentException) { } catch (_: org.json.JSONException) { }
    }

    @Test fun `sun is where the almanac puts it`() {
        // Petra, 21 June 2024 near solar noon: declination 23.44, so height = 90 - 30.33 + 23.44 = 83.1.
        val (noon, _) = Sun.position(1718962800000, 30.3285, 35.4423)
        assertEquals(83.1, noon, 0.6)
        val (morning, east) = Sun.position(1718962800000 - 4 * 3600_000, 30.3285, 35.4423)
        assertTrue(morning in 25.0..45.0 && east in 60.0..100.0)
        // The facade faces north and the visitor looks south, so a morning sun is on the left.
        val v = Sun.inModelFrame(1718962800000 - 4 * 3600_000, 30.3285, 35.4423, 0.0)
        assertNotNull(v); assertTrue(v!![0] < -0.5f && v[1] > 0.4f)
        assertEquals(1f, sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]), 1e-3f)
        assertNull(Sun.inModelFrame(1718962800000 + 10 * 3600_000, 30.3285, 35.4423, 0.0))
    }
}
