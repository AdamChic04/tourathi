package com.tourathi.tourathi.ar

import android.content.Context
import android.opengl.GLES11Ext
import android.opengl.GLES30 as gl
import android.opengl.GLUtils
import android.opengl.Matrix
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.nio.FloatBuffer
import kotlin.math.PI
import kotlin.math.asin
import kotlin.math.atan2
import kotlin.math.cos
import kotlin.math.sin

internal fun floatBuffer(values: FloatArray): FloatBuffer =
    ByteBuffer.allocateDirect(values.size * 4).order(ByteOrder.nativeOrder()).asFloatBuffer().apply { put(values); position(0) }

internal fun glProgram(vertex: String, fragment: String): Int {
    fun shader(type: Int, source: String): Int {
        val id = gl.glCreateShader(type)
        gl.glShaderSource(id, source)
        gl.glCompileShader(id)
        val ok = IntArray(1)
        gl.glGetShaderiv(id, gl.GL_COMPILE_STATUS, ok, 0)
        check(ok[0] != 0) { gl.glGetShaderInfoLog(id) }
        return id
    }
    val v = shader(gl.GL_VERTEX_SHADER, vertex)
    val f = shader(gl.GL_FRAGMENT_SHADER, fragment)
    val p = gl.glCreateProgram()
    gl.glAttachShader(p, v); gl.glAttachShader(p, f); gl.glLinkProgram(p)
    val ok = IntArray(1)
    gl.glGetProgramiv(p, gl.GL_LINK_STATUS, ok, 0)
    check(ok[0] != 0) { gl.glGetProgramInfoLog(p) }
    gl.glDeleteShader(v); gl.glDeleteShader(f)
    return p
}

internal fun glTexture(target: Int, filter: Int): Int {
    val id = IntArray(1)
    gl.glGenTextures(1, id, 0)
    gl.glBindTexture(target, id[0])
    gl.glTexParameteri(target, gl.GL_TEXTURE_MIN_FILTER, filter)
    gl.glTexParameteri(target, gl.GL_TEXTURE_MAG_FILTER, filter)
    gl.glTexParameteri(target, gl.GL_TEXTURE_WRAP_S, gl.GL_CLAMP_TO_EDGE)
    gl.glTexParameteri(target, gl.GL_TEXTURE_WRAP_T, gl.GL_CLAMP_TO_EDGE)
    return id[0]
}

/** Per-frame appearance of the reconstruction. */
internal class Look {
    @Volatile var opacity = 1f
    /** Share of the picture's width, from the left, in which the past is drawn. */
    @Volatile var split = EVERYWHERE
    @Volatile var minEvidence = Evidence.HYPOTHETICAL
    /** Height in metres up to which the building has risen. */
    @Volatile var reveal = 1000f
    /** The part the visitor tapped, or null. */
    @Volatile var focus: Part? = null
    /** Direction to the sun in the monument's frame and in the world. */
    val sunLocal = floatArrayOf(.3f, .7f, .65f)
    val sun = floatArrayOf(.3f, .7f, .65f)
    val light = Lighting()
    /** Darken the real ground where the reconstruction would shade it. */
    var groundShadow = false
    /** While the visitor compares: only the stones that still stand, half see-through, whatever else is chosen. */
    @Volatile var comparing = false
    val drawnOpacity get() = if (comparing) .55f else opacity
    val drawnSplit get() = if (comparing) EVERYWHERE else split
    val drawnEvidence get() = if (comparing) Evidence.MEASURED else minEvidence
    val drawnReveal get() = if (comparing) 1000f else reveal
    val drawnFocus get() = if (comparing) null else focus

    companion object { const val EVERYWHERE = 2f }
}

/** Thresholds between the evidence levels stored in the model. */
internal object Evidence {
    const val EVERYTHING = -1f        // includes the ground, for the 3D viewer
    const val HYPOTHETICAL = 0.2f
    const val INFERRED = 0.5f
    const val MEASURED = 0.9f
}

/** Phone depth image for hiding the monument behind nearby people. */
internal class DepthMap {
    var texture = 0
        private set
    private var width = 0
    private var height = 0
    var valid = false
    val origin = FloatArray(2); val x = FloatArray(2); val y = FloatArray(2)

    /** Binds the texture, and makes room for it only when the size of the depth image changes. */
    fun bind(w: Int, h: Int) {
        if (texture != 0 && w == width && h == height) return gl.glBindTexture(gl.GL_TEXTURE_2D, texture)
        if (texture != 0) gl.glDeleteTextures(1, intArrayOf(texture), 0)
        // Bytes must not be blended across pixels: that would mix high and low halves.
        texture = glTexture(gl.GL_TEXTURE_2D, gl.GL_NEAREST)
        gl.glTexStorage2D(gl.GL_TEXTURE_2D, 1, gl.GL_RG8, w, h)
        width = w; height = h
    }
}

/** Reconstruction on the GPU. All calls must be made on the GL thread. */
internal class MonumentMesh(context: Context, loaded: LoadedModel) {
    private class Level(val vao: Int, val count: Int, val ranges: IntArray?)
    private val program: Int
    private val shadowProgram: Int
    private val levels: List<Level>
    private val texture: Int
    private val grain: Int
    private val materials = IntArray(2)
    private val masonry = loaded.glb.masonry
    private val shadowTexture = IntArray(1)
    private val shadowBuffer = IntArray(1)
    private val textured = loaded.picture != null
    private val uniforms = HashMap<String, Int>()
    private val shadowMatrix = FloatArray(16)
    private val turn = FloatArray(9)
    private var shadowKey: List<Float>? = null
    private val shadowSun = FloatArray(3)
    private var shadows = false
    val min = loaded.glb.lods[0].min
    val max = loaded.glb.lods[0].max
    /** The building itself, without the ground and the platform around it. */
    val building = loaded.glb.lods[0].box(Glb.BUILDING)

    init {
        fun source(name: String) = context.assets.open("shaders/$name").bufferedReader().use { it.readText() }
        program = glProgram(source("monument.vert"), source("monument.frag"))
        shadowProgram = glProgram(source("shadow.vert"), source("shadow.frag"))
        levels = loaded.glb.lods.map(::upload)
        texture = glTexture(gl.GL_TEXTURE_2D, gl.GL_LINEAR)
        val bitmap = loaded.picture
        if (bitmap != null) {
            GLUtils.texImage2D(gl.GL_TEXTURE_2D, 0, bitmap, 0)
            gl.glGenerateMipmap(gl.GL_TEXTURE_2D)
            gl.glTexParameteri(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_MIN_FILTER, gl.GL_LINEAR_MIPMAP_LINEAR)
            bitmap.recycle()
        } else {
            val white = ByteBuffer.allocateDirect(4).apply { repeat(4) { put(-1) }; position(0) }
            gl.glTexImage2D(gl.GL_TEXTURE_2D, 0, gl.GL_RGBA, 1, 1, 0, gl.GL_RGBA, gl.GL_UNSIGNED_BYTE, white)
        }
        grain = grainTexture()
        for (i in 0..1) materials[i] = materialTexture(loaded.materials.getOrNull(i))
        if (!textured) createShadowMap()
    }

    /** A 32 pixel cube of noise that repeats. Filtering turns it into smooth stone grain at any scale. */
    private fun grainTexture(): Int {
        val id = glTexture(gl.GL_TEXTURE_3D, gl.GL_LINEAR)
        val random = java.util.Random(11)
        val cells = ByteBuffer.allocateDirect(GRAIN * GRAIN * GRAIN).apply { repeat(capacity()) { put(random.nextInt(256).toByte()) }; position(0) }
        gl.glPixelStorei(gl.GL_UNPACK_ALIGNMENT, 1)
        gl.glTexImage3D(gl.GL_TEXTURE_3D, 0, gl.GL_R8, GRAIN, GRAIN, GRAIN, 0, gl.GL_RED, gl.GL_UNSIGNED_BYTE, cells)
        gl.glPixelStorei(gl.GL_UNPACK_ALIGNMENT, 4)
        gl.glGenerateMipmap(gl.GL_TEXTURE_3D)
        gl.glTexParameteri(gl.GL_TEXTURE_3D, gl.GL_TEXTURE_MIN_FILTER, gl.GL_LINEAR_MIPMAP_LINEAR)
        for (axis in intArrayOf(gl.GL_TEXTURE_WRAP_S, gl.GL_TEXTURE_WRAP_T, gl.GL_TEXTURE_WRAP_R)) gl.glTexParameteri(gl.GL_TEXTURE_3D, axis, gl.GL_REPEAT)
        return id
    }

    /** Ten square pictures become the ten layers of a texture. Shared by all models. */
    private fun materialTexture(pictures: LoadedModel.Layers?): Int {
        val id = glTexture(gl.GL_TEXTURE_2D_ARRAY, gl.GL_LINEAR)
        val side = pictures?.side ?: 1; val layers = pictures?.count ?: LAYERS
        val pixels = pictures?.pixels ?: ByteBuffer.allocateDirect(4 * LAYERS).apply { repeat(capacity()) { put(-128) }; position(0) }
        gl.glTexImage3D(gl.GL_TEXTURE_2D_ARRAY, 0, gl.GL_RGBA8, side, side, layers, 0, gl.GL_RGBA, gl.GL_UNSIGNED_BYTE, pixels)
        gl.glGenerateMipmap(gl.GL_TEXTURE_2D_ARRAY)
        gl.glTexParameteri(gl.GL_TEXTURE_2D_ARRAY, gl.GL_TEXTURE_MIN_FILTER, gl.GL_LINEAR_MIPMAP_LINEAR)
        for (axis in intArrayOf(gl.GL_TEXTURE_WRAP_S, gl.GL_TEXTURE_WRAP_T)) gl.glTexParameteri(gl.GL_TEXTURE_2D_ARRAY, axis, gl.GL_REPEAT)
        return id
    }

    private fun createShadowMap() {
        shadowTexture[0] = glTexture(gl.GL_TEXTURE_2D, gl.GL_LINEAR)
        gl.glTexParameteri(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_COMPARE_MODE, gl.GL_COMPARE_REF_TO_TEXTURE)
        gl.glTexStorage2D(gl.GL_TEXTURE_2D, 1, gl.GL_DEPTH_COMPONENT24, SHADOW, SHADOW)
        gl.glGenFramebuffers(1, shadowBuffer, 0)
        gl.glBindFramebuffer(gl.GL_FRAMEBUFFER, shadowBuffer[0])
        gl.glFramebufferTexture2D(gl.GL_FRAMEBUFFER, gl.GL_DEPTH_ATTACHMENT, gl.GL_TEXTURE_2D, shadowTexture[0], 0)
        gl.glDrawBuffers(1, intArrayOf(gl.GL_NONE), 0)
        shadows = gl.glCheckFramebufferStatus(gl.GL_FRAMEBUFFER) == gl.GL_FRAMEBUFFER_COMPLETE
        gl.glBindFramebuffer(gl.GL_FRAMEBUFFER, 0)
    }

    private fun upload(mesh: Glb.Mesh): Level {
        val vao = IntArray(1)
        gl.glGenVertexArrays(1, vao, 0)
        gl.glBindVertexArray(vao[0])
        fun attribute(slot: Int, a: Glb.Attribute?, fallback: FloatArray) {
            if (a == null) {
                gl.glDisableVertexAttribArray(slot)
                return gl.glVertexAttrib4fv(slot, fallback, 0)
            }
            val id = IntArray(1)
            gl.glGenBuffers(1, id, 0)
            gl.glBindBuffer(gl.GL_ARRAY_BUFFER, id[0])
            gl.glBufferData(gl.GL_ARRAY_BUFFER, a.data.capacity(), a.data, gl.GL_STATIC_DRAW)
            gl.glEnableVertexAttribArray(slot)
            gl.glVertexAttribPointer(slot, a.size, a.type, a.normalized, a.stride, 0)
        }
        attribute(4, mesh.surface, floatArrayOf(0f, 0f, 0f, 0f))
        attribute(5, mesh.today, floatArrayOf(.9f, 0f, 0f, 0f))
        attribute(0, mesh.position, floatArrayOf(0f, 0f, 0f, 1f))
        attribute(1, mesh.normal, floatArrayOf(0f, 0f, 1f, 0f))
        attribute(2, mesh.color, floatArrayOf(1f, 1f, 1f, 1f))
        attribute(3, mesh.uv, floatArrayOf(1f, .8f, 0f, 0f))
        val index = IntArray(1)
        gl.glGenBuffers(1, index, 0)
        gl.glBindBuffer(gl.GL_ELEMENT_ARRAY_BUFFER, index[0])
        gl.glBufferData(gl.GL_ELEMENT_ARRAY_BUFFER, mesh.indexCount * 4, mesh.indices, gl.GL_STATIC_DRAW)
        gl.glBindVertexArray(0)
        return Level(vao[0], mesh.indexCount, mesh.ranges)
    }

    private fun at(name: String) = uniforms.getOrPut(name) { gl.glGetUniformLocation(program, name) }

    /**
     * Sun and building do not move against each other, so the shadow map is redrawn only when something changes.
     * Call before anything of the frame is drawn: changing the target halfway makes the phone store and reload the picture.
     */
    fun prepareShadows(lod: Int, look: Look, width: Int, height: Int) {
        if (!shadows) return
        val level = levels[lod.coerceIn(levels.indices)]
        val evidence = look.drawnEvidence.coerceAtLeast(Evidence.HYPOTHETICAL)
        val key = listOf(evidence, level.count.toFloat())
        val s = look.sunLocal
        // Without a known sun the direction is the camera's guess, which trembles; a degree and a half makes no visible difference.
        val moved = s[0] * shadowSun[0] + s[1] * shadowSun[1] + s[2] * shadowSun[2] < .99966f * Matrix.length(s[0], s[1], s[2]) * Matrix.length(shadowSun[0], shadowSun[1], shadowSun[2])
        if (key == shadowKey && !moved) return
        shadowKey = key
        s.copyInto(shadowSun)
        // Only the building throws shadows, so the map covers the building and no empty ground.
        ShadowView.fit(s, building.first, building.second, shadowMatrix)
        gl.glBindFramebuffer(gl.GL_FRAMEBUFFER, shadowBuffer[0])
        gl.glViewport(0, 0, SHADOW, SHADOW)
        gl.glEnable(gl.GL_DEPTH_TEST); gl.glDepthMask(true); gl.glDepthFunc(gl.GL_LEQUAL); gl.glDisable(gl.GL_BLEND)
        gl.glClear(gl.GL_DEPTH_BUFFER_BIT)
        gl.glUseProgram(shadowProgram)
        gl.glUniformMatrix4fv(gl.glGetUniformLocation(shadowProgram, "uShadowMatrix"), 1, false, shadowMatrix, 0)
        gl.glUniform1f(gl.glGetUniformLocation(shadowProgram, "uMinEvidence"), evidence)
        gl.glBindVertexArray(level.vao)
        gl.glDrawElements(gl.GL_TRIANGLES, level.ranges?.get(2) ?: level.count, gl.GL_UNSIGNED_INT, 0)
        gl.glBindVertexArray(0)
        gl.glBindFramebuffer(gl.GL_FRAMEBUFFER, 0)
        gl.glViewport(0, 0, width, height)
    }

    /** [prepareShadows] comes first. */
    fun draw(lod: Int, modelView: FloatArray, projection: FloatArray, model: FloatArray, look: Look,
             width: Int, height: Int, depth: DepthMap?) {
        if (look.drawnOpacity <= 0.01f || look.drawnSplit <= 0f) return
        val level = levels[lod.coerceIn(levels.indices)]
        gl.glUseProgram(program)
        gl.glUniformMatrix4fv(at("uModelView"), 1, false, modelView, 0)
        gl.glUniformMatrix4fv(at("uProjection"), 1, false, projection, 0)
        gl.glUniformMatrix4fv(at("uModel"), 1, false, model, 0)
        gl.glUniformMatrix4fv(at("uShadowMatrix"), 1, false, shadowMatrix, 0)
        gl.glUniform1f(at("uTextured"), if (textured) 1f else 0f)
        gl.glUniform1f(at("uMinEvidence"), look.drawnEvidence)
        gl.glUniform1f(at("uOpacity"), look.drawnOpacity)
        gl.glUniform1f(at("uSplit"), look.drawnSplit * width)
        gl.glUniform1f(at("uReveal"), look.drawnReveal)
        val f = look.drawnFocus
        gl.glUniform4f(at("uFocus"), f?.low ?: 0f, f?.high ?: 0f, f?.inner ?: 0f, f?.outer ?: 0f)
        gl.glUniform3f(at("uFocusDepth"), f?.back ?: 0f, f?.front ?: 0f, f?.side ?: 0f)
        gl.glUniform4f(at("uFocusPlace"), f?.x ?: 0f, f?.z ?: 0f, f?.along ?: 1f, f?.across ?: 0f)
        gl.glUniform3fv(at("uSun"), 1, look.sun, 0)
        gl.glUniform3fv(at("uSunLight"), 1, look.light.sun, 0)
        gl.glUniform3fv(at("uSky"), 9, look.light.sky, 0)
        gl.glUniform3fv(at("uLight"), 1, look.light.tint, 0)
        for (c in 0..2) for (r in 0..2) turn[c * 3 + r] = model[c * 4 + r]
        gl.glUniformMatrix3fv(at("uTurn"), 1, false, turn, 0)
        gl.glUniform4fv(at("uMasonry"), Glb.MASONRY, masonry, 0)
        gl.glUniform1f(at("uShadows"), if (shadows) 1f else 0f)
        gl.glUniform2f(at("uViewport"), width.toFloat(), height.toFloat())
        val useDepth = depth?.valid == true
        gl.glUniform1f(at("uUseDepth"), if (useDepth) 1f else 0f)
        if (useDepth) {
            gl.glUniform2fv(at("uDepthOrigin"), 1, depth!!.origin, 0)
            gl.glUniform2fv(at("uDepthX"), 1, depth.x, 0)
            gl.glUniform2fv(at("uDepthY"), 1, depth.y, 0)
        }
        // Samplers of different kinds must never share a unit, even when unused.
        for (i in 0..1) {
            gl.glActiveTexture(gl.GL_TEXTURE4 + i)
            gl.glBindTexture(gl.GL_TEXTURE_2D_ARRAY, materials[i])
        }
        gl.glUniform1i(at("uColors"), 4)
        gl.glUniform1i(at("uSurfaces"), 5)
        gl.glActiveTexture(gl.GL_TEXTURE3)
        gl.glBindTexture(gl.GL_TEXTURE_2D, shadowTexture[0])
        gl.glUniform1i(at("uShadow"), 3)
        gl.glActiveTexture(gl.GL_TEXTURE2)
        gl.glBindTexture(gl.GL_TEXTURE_3D, grain)
        gl.glUniform1i(at("uGrain"), 2)
        gl.glActiveTexture(gl.GL_TEXTURE1)
        gl.glBindTexture(gl.GL_TEXTURE_2D, if (useDepth) depth!!.texture else texture)
        gl.glUniform1i(at("uDepth"), 1)
        gl.glActiveTexture(gl.GL_TEXTURE0)
        gl.glBindTexture(gl.GL_TEXTURE_2D, texture)
        gl.glUniform1i(at("uTexture"), 0)

        gl.glBindVertexArray(level.vao)
        gl.glEnable(gl.GL_DEPTH_TEST)
        gl.glDepthFunc(gl.GL_LEQUAL)
        gl.glBlendFunc(gl.GL_SRC_ALPHA, gl.GL_ONE_MINUS_SRC_ALPHA)
        fun pass(kind: Float) {
            gl.glUniform1f(at("uPass"), kind)
            fun part(from: Int, to: Int) { if (to > from) gl.glDrawElements(gl.GL_TRIANGLES, to - from, gl.GL_UNSIGNED_INT, from * 4) }
            // The triangles are sorted from the surest evidence to the ground, so each pass draws only what it needs.
            val r = level.ranges ?: return part(0, level.count)
            val end = when { look.drawnEvidence > .7f -> r[0]; look.drawnEvidence > .35f -> r[1]; look.drawnEvidence > .1f -> r[2]; else -> r[4] }
            when {
                kind > 1.5f -> part(r[3], r[4])
                kind > .5f && end < r[3] -> { part(0, end); part(r[2], r[3]) }
                else -> part(0, end)
            }
        }
        // Depth first, then colour, so a see-through building shows only its outer surface
        // and the surviving platform hides whatever stands behind it.
        val blended = look.drawnOpacity < 0.999f || useDepth
        gl.glDisable(gl.GL_BLEND)
        gl.glDepthMask(true)
        if (look.groundShadow && !look.comparing && shadows && look.drawnReveal > 90f) {
            // The nearest ground surface only, so overlapping steps are not darkened twice. Its depth is
            // then thrown away: the modelled steps are approximate and must not cut into the building.
            gl.glColorMask(false, false, false, false)
            pass(3f)
            gl.glColorMask(true, true, true, true)
            gl.glEnable(gl.GL_BLEND)
            gl.glDepthMask(false)
            pass(2f)
            gl.glDisable(gl.GL_BLEND)
            gl.glDepthMask(true)
            gl.glClear(gl.GL_DEPTH_BUFFER_BIT)
        }
        if (blended || !textured) {
            gl.glColorMask(false, false, false, false)
            pass(1f)
            gl.glColorMask(true, true, true, true)
        }
        if (blended) gl.glEnable(gl.GL_BLEND) else gl.glDisable(gl.GL_BLEND)
        pass(0f)
        gl.glDisable(gl.GL_BLEND)
        gl.glBindVertexArray(0)
    }

    companion object {
        private const val SHADOW = 2048
        private const val GRAIN = 32
        const val LAYERS = 10
    }
}

/** Draws the live camera image behind everything else. */
internal class CameraBackground {
    val texture = glTexture(GLES11Ext.GL_TEXTURE_EXTERNAL_OES, gl.GL_LINEAR)
    private val program = glProgram(
        "#version 300 es\nlayout(location=0) in vec2 p; layout(location=1) in vec2 uv; out vec2 v; void main(){gl_Position=vec4(p,0.0,1.0);v=uv;}",
        "#version 300 es\n#extension GL_OES_EGL_image_external_essl3 : require\nprecision mediump float; uniform samplerExternalOES tex; in vec2 v; out vec4 c; void main(){c=vec4(texture(tex,v).rgb,1.0);}")
    private val corners = floatBuffer(floatArrayOf(-1f, -1f, 1f, -1f, -1f, 1f, 1f, 1f))

    fun draw(uv: FloatBuffer) {
        gl.glDisable(gl.GL_DEPTH_TEST); gl.glDisable(gl.GL_BLEND); gl.glDepthMask(false)
        gl.glUseProgram(program)
        gl.glActiveTexture(gl.GL_TEXTURE0)
        gl.glBindTexture(GLES11Ext.GL_TEXTURE_EXTERNAL_OES, texture)
        gl.glBindVertexArray(0)
        gl.glBindBuffer(gl.GL_ARRAY_BUFFER, 0)
        gl.glEnableVertexAttribArray(0); gl.glEnableVertexAttribArray(1)
        gl.glVertexAttribPointer(0, 2, gl.GL_FLOAT, false, 0, corners)
        gl.glVertexAttribPointer(1, 2, gl.GL_FLOAT, false, 0, uv)
        gl.glDrawArrays(gl.GL_TRIANGLE_STRIP, 0, 4)
        gl.glDisableVertexAttribArray(0); gl.glDisableVertexAttribArray(1)
        gl.glDepthMask(true)
    }
}

/** Sun direction, so the reconstruction is lit from the same side as the real ruins. */
internal object Sun {
    /** Degrees: height above the horizon, and compass direction. NOAA low-precision formula. */
    fun position(epochMillis: Long, latitude: Double, longitude: Double): Pair<Double, Double> {
        val rad = PI / 180
        val d = epochMillis / 86400000.0 - 10957.5
        val g = (357.529 + 0.98560028 * d) * rad
        val q = 280.459 + 0.98564736 * d
        val l = (q + 1.915 * sin(g) + 0.020 * sin(2 * g)) * rad
        val e = (23.439 - 0.00000036 * d) * rad
        val declination = asin(sin(e) * sin(l))
        val ascension = atan2(cos(e) * sin(l), cos(l))
        val sidereal = (280.46061837 + 360.98564736629 * d + longitude) * rad
        val hour = sidereal - ascension
        val phi = latitude * rad
        val height = asin(sin(phi) * sin(declination) + cos(phi) * cos(declination) * cos(hour))
        val azimuth = atan2(-sin(hour), cos(phi) * Math.tan(declination) - sin(phi) * cos(hour))
        return height / rad to ((azimuth / rad) % 360 + 360) % 360
    }

    /** Unit vector in the monument's frame, given the direction its facade faces. */
    fun inModelFrame(epochMillis: Long, latitude: Double, longitude: Double, facing: Double): FloatArray? {
        val (height, azimuth) = position(epochMillis, latitude, longitude)
        if (height < 5 || facing.isNaN()) return null
        val a = (azimuth - facing) * PI / 180
        val h = height * PI / 180
        // +Z faces the visitor and +X is the visitor's right, which is anticlockwise from the facade direction.
        return floatArrayOf((-sin(a) * cos(h)).toFloat(), sin(h).toFloat(), (cos(a) * cos(h)).toFloat())
    }
}
