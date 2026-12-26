package com.tourathi.tourathi.ar

import java.io.File
import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/** Texts, speed steps, evidence labels and framing. */
class AppLogicTest {
    private val assets = generateSequence(File("").absoluteFile) { it.parentFile }.map { File(it, "assets/ar") }.first { it.isDirectory }

    @Test fun `Arabic texts use Arabic digits and decimal marks`() {
        assertEquals("٢/٥ · امشِ ٣ خطوات", arabicDigits("2/5 · امشِ 3 خطوات"))
        assertEquals("١٢٫٥ م.", arabicDigits("12.5 م."))
        assertEquals("نحو ٨ مواضع. ٣", arabicDigits("نحو ٨ مواضع. 3"))
        assertEquals("٣٫٧", arabicDigits("٣.٧"))
    }

    @Test fun `a slow phone first loses sharpness and then detail`() {
        val pace = Pace(); var now = 0L; val steps = ArrayList<Pair<Float, Boolean>>()
        fun run(ms: Long, seconds: Int) { val end = now + seconds * 1000; while (now < end) { now += ms; if (pace.update(now, ms / 1000.0)) steps += pace.sharpness to pace.lighter } }
        run(33, 20); assertTrue(steps.isEmpty())
        run(60, 1); run(33, 5); assertTrue("a short stutter changes nothing", steps.isEmpty())
        run(60, 30)
        assertEquals(listOf(Pace.LOW to false, Pace.LOW to true), steps)
    }

    @Test fun `the lighter model comes at 35 metres and goes at 30`() {
        val detail = DetailByDistance()
        fun at(m: Double): Boolean { detail.update(m); return detail.far }
        assertFalse(at(34.0)); assertTrue(at(35.5)); assertTrue(at(31.0)); assertFalse(at(29.9)); assertFalse(at(34.0))
        val low = floatArrayOf(-10f, 0f, -5f); val high = floatArrayOf(10f, 12f, 5f)
        assertEquals(0.0, DetailByDistance.toBox(doubleArrayOf(1.0, 2.0, 3.0), low, high), 1e-9)
        assertEquals(30.0, DetailByDistance.toBox(doubleArrayOf(0.0, 1.6, 35.0), low, high), 1e-9)
        assertEquals(5.0, DetailByDistance.toBox(doubleArrayOf(13.0, 1.6, 9.0), low, high), 1e-9)
    }

    @Test fun `while the visitor compares only standing stones are drawn whatever was chosen`() {
        val look = Look().apply { opacity = 0f; split = 0f; reveal = 2f; minEvidence = Evidence.HYPOTHETICAL }
        look.comparing = true
        assertEquals(Evidence.MEASURED, look.drawnEvidence, 0f); assertEquals(.55f, look.drawnOpacity, 0f)
        assertEquals(Look.EVERYWHERE, look.drawnSplit, 0f); assertEquals(1000f, look.drawnReveal, 0f)
        look.comparing = false
        assertEquals("the visitor's own choice comes back", 0f, look.drawnOpacity, 0f); assertEquals(2f, look.drawnReveal, 0f)
        assertEquals(Evidence.HYPOTHETICAL, look.drawnEvidence, 0f)
    }

    /** Without standing stones there would be nothing to compare after marking. */
    @Test fun `every monument that is marked has standing stones to compare`() {
        val list = JSONObject(File(assets, "catalog.json").readText()).getJSONArray("experiences")
        for (i in 0 until list.length()) {
            val id = list.getJSONObject(i).getString("id")
            if (id == "petra-treasury") continue      // photographed surface, recognised by the camera
            val ranges = Glb.parse(File(assets, "$id/model.glb").readBytes()).lods.map { it.ranges!! }
            assertTrue(id, ranges.all { it[0] >= 300 })
        }
    }

    @Test fun `a part is called found only when most of it was found`() {
        assertEquals(Certainty.FOUND, Certainty.of(.7, .3, 0.0))
        assertEquals(Certainty.PARTLY, Certainty.of(.3, .7, 0.0))
        assertEquals(Certainty.PARTLY, Certainty.of(.4, .2, .4))
        assertEquals(Certainty.WORKED_OUT, Certainty.of(.02, .9, .08))
        assertEquals(Certainty.GUESS, Certainty.of(.2, .2, .6))
        assertEquals(Certainty.FOUND, Certainty.of(1f)); assertEquals(Certainty.WORKED_OUT, Certainty.of(.667f)); assertEquals(Certainty.GUESS, Certainty.of(.333f))
    }

    @Test fun `the building's own box leaves the ground out and the viewer shows all of it`() {
        val all = JSONObject(File(assets, "catalog.json").readText()).getJSONArray("experiences").let { a -> (0 until a.length()).map { a.getJSONObject(it) } }
        for (json in all) {
            val m = Monument(json, false)
            val mesh = Glb.parse(File(assets, "${m.id}/${m.modelFile}").readBytes()).lods[0]
            val (low, high) = mesh.box(Glb.BUILDING); val (standLow, standHigh) = mesh.box(Glb.STANDING)
            for (i in 0..2) {
                assertTrue(m.id, low[i] < high[i])
                assertTrue(m.id, mesh.min[i] <= standLow[i] && standLow[i] <= low[i] && high[i] <= standHigh[i] && standHigh[i] <= mesh.max[i])
            }
            val frame = ViewerFrame(standLow, standHigh)
            for (aspect in listOf(9f / 20, 1f, 20f / 9)) {
                val half = Math.toRadians(ViewerFrame.DEGREES / 2.0); val narrow = minOf(half, Math.atan(Math.tan(half) * aspect))
                // The sphere around the building fits between the edges of the picture.
                assertTrue(m.id, Math.asin(frame.radius.toDouble() / frame.away(aspect)) <= narrow + 1e-4)
            }
            if (m.hasEvidenceLevels) assertEquals("${m.id}: every part has an evidence label", m.parts.toSet(), Certainty.ofParts(mesh, m.parts).keys)
        }
    }

    @Test fun `alerts speak the language of the app and old ones still work`() {
        val site = JSONObject("""{"title":{"en":"AR here","ar":"واقع معزز"},"body":"old text"}""")
        assertEquals("AR here", SiteAlerts.text(site, "title", false)); assertEquals("واقع معزز", SiteAlerts.text(site, "title", true))
        assertEquals("old text", SiteAlerts.text(site, "body", true))
    }

    @Test fun `the second foot is optional and must be another one`() {
        val json = JSONObject(File(assets, "catalog.json").readText()).getJSONArray("experiences").let { a -> (0 until a.length()).map { a.getJSONObject(it) } }
            .first { it.getString("tracking") == "guided_columns" }
        val c = json.getJSONObject("calibration"); val first = c.getInt("floorLandmark")
        c.remove("secondFloorLandmark"); assertEquals(-1, Monument(json, false).secondFloorLandmark)
        c.put("secondFloorLandmark", first); assertEquals(-1, Monument(json, false).secondFloorLandmark)
        c.put("secondFloorLandmark", (first + 1) % 4); assertEquals((first + 1) % 4, Monument(json, false).secondFloorLandmark)
    }
}
