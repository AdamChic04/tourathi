package com.tourathi.tourathi.ar

import java.nio.Buffer
import java.nio.ByteBuffer
import java.nio.ByteOrder
import org.json.JSONArray
import org.json.JSONObject

/**
 * Reads the subset of glTF 2.0 binary that tools/ar writes: one primitive per mesh, meshes ordered
 * from most to least detailed. Everything is bounds-checked because models can be downloaded.
 */
internal class Glb private constructor(val lods: List<Mesh>, val masonry: FloatArray) {
    class Attribute(val data: ByteBuffer, val size: Int, val type: Int, val normalized: Boolean, val stride: Int)
    /** ranges: number of indices up to the end of the measured, inferred and hypothetical parts, the platform and the ground. */
    class Mesh(val position: Attribute, val normal: Attribute?, val color: Attribute?, val uv: Attribute?, val surface: Attribute?, val today: Attribute?, val ranges: IntArray?,
               val indices: ByteBuffer, val indexCount: Int, val vertexCount: Int,
               val min: FloatArray, val max: FloatArray) {
        /** Corners of the box round everything with at least this evidence level (0 to 255); the whole model when it has no levels. */
        fun box(level: Int): Pair<FloatArray, FloatArray> {
            val c = color ?: return min to max
            val low = FloatArray(3) { Float.MAX_VALUE }; val high = FloatArray(3) { -Float.MAX_VALUE }
            for (i in 0 until vertexCount) {
                if ((c.data.get(i * c.stride + 3).toInt() and 255) < level) continue
                for (k in 0..2) { val v = position.data.getFloat(i * position.stride + k * 4); if (v < low[k]) low[k] = v; if (v > high[k]) high[k] = v }
            }
            return if (low[0] > high[0]) min to max else low to high
        }
    }

    companion object {
        private const val MAX_BYTES = 64 * 1024 * 1024
        const val BYTE = 5120
        const val UNSIGNED_BYTE = 5121
        const val UNSIGNED_INT = 5125
        const val FLOAT = 5126
        const val MASONRY = 7
        /** Lowest evidence levels, as stored: the building's own parts, and the surviving platform with them. */
        const val BUILDING = 80
        const val STANDING = 40

        fun parse(bytes: ByteArray): Glb {
            require(bytes.size in 28..MAX_BYTES) { "Unexpected model size" }
            val input = ByteBuffer.wrap(bytes).order(ByteOrder.LITTLE_ENDIAN)
            require(input.int == 0x46546C67 && input.int == 2 && input.int == bytes.size) { "Not a glTF 2 binary" }
            val jsonLength = input.int
            require(input.int == 0x4E4F534A && jsonLength in 2..bytes.size - 28) { "Missing glTF description" }
            val root = JSONObject(String(bytes, 20, jsonLength, Charsets.UTF_8))
            input.position(20 + jsonLength)
            val binaryLength = input.int
            require(input.int == 0x004E4942 && binaryLength in 4..bytes.size - 28 - jsonLength) { "Missing glTF data" }
            // One copy outside the Java heap; every attribute is a window on it.
            val whole = ByteBuffer.allocateDirect(binaryLength).order(ByteOrder.nativeOrder())
            whole.put(bytes, 28 + jsonLength, binaryLength)

            val views = root.getJSONArray("bufferViews")
            val accessors = root.getJSONArray("accessors")
            fun components(a: JSONObject) = when (a.getString("type")) {
                "SCALAR" -> 1; "VEC2" -> 2; "VEC3" -> 3; "VEC4" -> 4
                else -> throw IllegalArgumentException("Unsupported accessor")
            }
            fun width(type: Int) = when (type) {
                BYTE, UNSIGNED_BYTE -> 1
                5122, 5123 -> 2
                UNSIGNED_INT, FLOAT -> 4
                else -> throw IllegalArgumentException("Unsupported component type")
            }
            fun attribute(index: Int): Attribute {
                val a = accessors.getJSONObject(index)
                val v = views.getJSONObject(a.getInt("bufferView"))
                val size = components(a); val type = a.getInt("componentType")
                val stride = v.optInt("byteStride", size * width(type))
                val offset = v.optInt("byteOffset") + a.optInt("byteOffset")
                val count = a.getInt("count")
                val length = (count - 1).toLong() * stride + size * width(type)
                require(count > 0 && stride in 1..252 && offset >= 0 && length > 0 && offset + length <= binaryLength) { "Model data out of range" }
                val window: Buffer = whole.duplicate()
                window.clear(); window.position(offset); window.limit(offset + length.toInt())
                return Attribute((window as ByteBuffer).slice().order(ByteOrder.nativeOrder()), size, type, a.optBoolean("normalized"), stride)
            }
            fun JSONArray.floats() = FloatArray(length()) { getDouble(it).toFloat() }

            val extras = root.optJSONObject("asset")?.optJSONObject("extras")
            // Up to seven kinds of masonry: height of a row, length of a block, level of the first joint, strength of the joints.
            val masonry = FloatArray(MASONRY * 4)
            extras?.optJSONArray("masonry")?.let { all ->
                for (i in 0 until minOf(all.length(), MASONRY)) for (k in 0..3) masonry[i * 4 + k] = all.getJSONArray(i).getDouble(k).toFloat()
            }
            for (i in 0 until MASONRY) if (masonry[i * 4] < .05f || masonry[i * 4 + 1] < .05f) { masonry[i * 4] = .5f; masonry[i * 4 + 1] = 1f }
            val meshes = root.getJSONArray("meshes")
            require(meshes.length() in 1..8)
            return Glb(masonry = masonry, lods = (0 until meshes.length()).map { i ->
                val p = meshes.getJSONObject(i).getJSONArray("primitives").getJSONObject(0)
                val names = p.getJSONObject("attributes")
                fun optional(name: String) = if (names.has(name)) attribute(names.getInt(name)) else null
                val positionInfo = accessors.getJSONObject(names.getInt("POSITION"))
                val indexInfo = accessors.getJSONObject(p.getInt("indices"))
                val position = attribute(names.getInt("POSITION"))
                val indices = attribute(p.getInt("indices"))
                val vertices = positionInfo.getInt("count")
                val count = indexInfo.getInt("count")
                require(position.type == FLOAT && position.size == 3 && indices.type == UNSIGNED_INT && count % 3 == 0)
                for (k in 0 until count) require(indices.data.getInt(k * 4) in 0 until vertices) { "Bad vertex index" }
                val ends = extras?.optJSONArray("ranges")?.optJSONArray(i)?.let { r -> IntArray(r.length()) { r.getInt(it) } }
                if (ends != null) require(ends.size == 5 && ends[0] >= 0 && ends[4] == count && ends.all { it % 3 == 0 } && (1..4).all { ends[it] >= ends[it - 1] }) { "Bad draw ranges" }
                Mesh(position, optional("NORMAL"), optional("COLOR_0"), optional("TEXCOORD_0"), optional("_SURFACE"), optional("_TODAY"), ends, indices.data, count,
                    vertices, positionInfo.getJSONArray("min").floats(), positionInfo.getJSONArray("max").floats())
            })
        }
    }
}
