package com.tourathi.tourathi.ar

import android.content.Context
import io.flutter.FlutterInjector
import java.io.File
import org.json.JSONObject

/** One AR monument, as described by an entry of assets/ar/catalog.json. */
internal class Monument(private val json: JSONObject, val arabic: Boolean) {
    enum class Tracking { COLUMNS, FACADE }

    val id: String = json.getString("id")
    val name = text("name")
    val period = text("period")
    val summary = text("summary")
    val confidence = text("confidenceNote")
    val latitude = json.getDouble("latitude")
    val longitude = json.getDouble("longitude")
    val tracking = when (json.getString("tracking")) {
        "guided_columns" -> Tracking.COLUMNS
        "facade_recognition" -> Tracking.FACADE
        else -> throw IllegalArgumentException("Unknown tracking method")
    }
    val modelFile: String = json.getJSONObject("model").getString("file")
    val textureFile: String? = json.getJSONObject("model").optString("texture").ifBlank { null }
    val landmarksFile: String? = json.optJSONObject("calibration")?.optString("landmarksFile")?.ifBlank { null }
    /** Normal steps to walk sideways for a second marking: few in a small court, more where there is room. */
    val sideSteps = json.getJSONObject("viewing").getDouble("maxMetres").let { if (it <= 10) 3 else if (it <= 25) 5 else 8 }
    /** Optional `viewing.maxSideDegrees`: from further to the side the model does not hold up, because it is a scan made from the front. */
    val maxSideDegrees = json.getJSONObject("viewing").optDouble("maxSideDegrees", 90.0)
    val hasEvidenceLevels = json.getJSONObject("model").optBoolean("evidenceLevels")
    /** Direction the facade faces, degrees clockwise from true north. NaN when unknown. */
    val facing = json.optDouble("facadeBearing", Double.NaN)
    val landmarks: List<Landmark>
    val landmarkNames: List<String>
    /** The marks are corners and openings of walls, not columns: the wording differs. */
    val marksEdges: Boolean
    /** Index of the landmark whose floor the visitor aims at. */
    val floorLandmark: Int
    /** Optional `calibration.secondFloorLandmark`: another landmark with a visible foot, to check the height with. -1 without one. */
    val secondFloorLandmark: Int
    /** Optional `calibration.secondLevel`: what to aim at there; null for the ground itself. */
    val secondLevelName: String?
    /** What to aim the level line at when the ground is hidden by rubble; null for the ground itself. */
    val levelName: String?
    /** Points spread over the building, where ARCore anchors are placed. */
    val anchorPoints: List<DoubleArray>
    /** Middle of the visible front: alignment errors are measured and corrected here. */
    val pivot: DoubleArray
    val parts: List<Part>
    val timeline: List<Pair<String, String>>
    val sources: List<Pair<String, String>>

    init {
        val c = json.optJSONObject("calibration")
        val list = c?.optJSONArray("landmarks")
        val marks = ArrayList<Landmark>(); val names = ArrayList<String>()
        for (i in 0 until (list?.length() ?: 0)) {
            val m = list!!.getJSONObject(i)
            marks += Landmark(m.getString("id"), m.getDouble("x"), m.getDouble("y"), m.getDouble("z"), m.optDouble("radius", 0.0))
            names += m.getJSONObject("name").getString(if (arabic) "ar" else "en")
        }
        landmarks = marks; landmarkNames = names
        marksEdges = c?.optString("marks") == "edges"
        floorLandmark = c?.optInt("floorLandmark") ?: 0
        levelName = c?.optJSONObject("level")?.getString(if (arabic) "ar" else "en")
        secondLevelName = c?.optJSONObject("secondLevel")?.getString(if (arabic) "ar" else "en")
        // The same foot twice would check nothing.
        secondFloorLandmark = (c?.optInt("secondFloorLandmark", -1) ?: -1).takeIf { it in marks.indices && it != floorLandmark } ?: -1
        if (tracking == Tracking.COLUMNS) require(marks.size >= 4 && floorLandmark in marks.indices)
        fun triple(a: org.json.JSONArray) = DoubleArray(3) { a.getDouble(it) }
        val spots = c?.optJSONArray("anchors")
        anchorPoints = if (spots != null) (0 until spots.length()).map { triple(spots.getJSONArray(it)) }
            else marks.map { doubleArrayOf(it.x, it.y, it.z) }
        require(anchorPoints.size >= 3) { "Too few anchor points" }
        pivot = DoubleArray(3) { k -> anchorPoints.sumOf { it[k] } / anchorPoints.size }
        fun <T> each(key: String, read: (JSONObject) -> T): List<T> {
            val a = json.optJSONArray(key) ?: return emptyList()
            return (0 until a.length()).map { read(a.getJSONObject(it)) }
        }
        fun local(o: JSONObject, key: String) = o.getJSONObject(key).getString(if (arabic) "ar" else "en")
        parts = each("parts") {
            Part(local(it, "name"), local(it, "note"), it.getDouble("low").toFloat(), it.getDouble("high").toFloat(),
                it.optDouble("inner", 0.0).toFloat(), it.optDouble("outer", 1000.0).toFloat(),
                it.optDouble("back", -1000.0).toFloat(), it.optDouble("front", 1000.0).toFloat(), it.optDouble("side", 0.0).toFloat(),
                it.optDouble("x", 0.0).toFloat(), it.optDouble("z", 0.0).toFloat(), it.optDouble("turn", 0.0))
        }
        timeline = each("timeline") { local(it, "date") to local(it, "text") }
        val s = json.getJSONArray("sources")
        sources = (0 until s.length()).map { s.getJSONObject(it).getString("title") to s.getJSONObject(it).optString("url") }
    }

    private fun text(key: String): String {
        val o = json.optJSONObject(key) ?: return ""
        return o.optString(if (arabic) "ar" else "en").ifBlank { o.optString("en") }
    }
}

/** Reads a monument's files from the app bundle or from its verified download folder. */
internal class PackageFiles(private val context: Context, private val location: String) {
    val bundled = location.startsWith("assets/")

    fun read(name: String): ByteArray {
        require(name.matches(Regex("[A-Za-z0-9._-]+")) && !name.contains("..")) { "Unexpected file name" }
        if (bundled) {
            val key = FlutterInjector.instance().flutterLoader().getLookupKeyForAsset("$location/$name")
            return context.assets.open(key).use { it.readBytes() }
        }
        val folder = File(location).canonicalFile
        require(folder.path.startsWith(context.filesDir.canonicalFile.parentFile!!.path)) { "Unexpected folder" }
        return File(folder, name).readBytes()
    }
}
