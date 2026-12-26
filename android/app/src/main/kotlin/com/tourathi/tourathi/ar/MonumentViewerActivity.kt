package com.tourathi.tourathi.ar

import android.app.Activity
import android.opengl.GLES30 as gl
import android.opengl.GLSurfaceView
import android.opengl.Matrix
import android.os.Bundle
import android.util.Log
import android.view.Gravity
import android.view.MotionEvent
import android.view.ScaleGestureDetector
import android.view.View
import android.view.ViewConfiguration
import android.widget.FrameLayout
import android.widget.LinearLayout
import javax.microedition.khronos.egl.EGLConfig
import javax.microedition.khronos.opengles.GL10
import kotlin.math.atan
import kotlin.math.cos
import kotlin.math.hypot
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sin
import kotlin.math.sqrt
import kotlin.math.tan
import org.json.JSONObject

/** Ordinary 3D model viewer for phones without AR and for exploring from home. It never opens the camera. */
class MonumentViewerActivity : Activity() {
    private lateinit var surface: GLSurfaceView
    private lateinit var orbit: Orbit
    private lateinit var part: PartPanel
    private lateinit var controls: View

    @android.annotation.SuppressLint("ClickableViewAccessibility")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val ui = Ui(this, intent.getBooleanExtra(MonumentArActivity.EXTRA_ARABIC, false))
        val monument = try {
            Monument(JSONObject(intent.getStringExtra(MonumentArActivity.EXTRA_MONUMENT)!!), ui.arabic)
        } catch (e: Exception) { Log.e(ArScene.TAG, "Unusable monument description", e); finish(); return }
        val files = PackageFiles(applicationContext, intent.getStringExtra(MonumentArActivity.EXTRA_FILES)!!)
        val status = ui.label(14f, text = ui.opening).apply { accessibilityLiveRegion = View.ACCESSIBILITY_LIVE_REGION_POLITE }
        orbit = Orbit(monument, files,
            { fine -> runOnUiThread { if (!isDestroyed) status.text = when {
                !fine -> ui.unreadable(files)
                monument.parts.isEmpty() -> ui.t("3D model, not AR. Drag to turn, pinch to zoom.",
                    "نموذج ثلاثي الأبعاد وليس واقعًا معززًا. اسحب للتدوير وباعد إصبعيك للتكبير.")
                else -> ui.t("3D model, not AR. Drag to turn, pinch to zoom, tap the building to learn about it.",
                    "نموذج ثلاثي الأبعاد وليس واقعًا معززًا. اسحب للتدوير، وباعد إصبعيك للتكبير، واضغط على المبنى لمعرفة المزيد عنه.")
            } } },
            { hit, evidence -> runOnUiThread { if (!isDestroyed) {
                if (hit == null) closePart() else open(hit, if (monument.hasEvidenceLevels) Certainty.of(evidence) else null)
            } } })
        surface = GLSurfaceView(this).apply {
            setEGLContextClientVersion(3)
            setEGLConfigChooser(SmoothEdges())
            setRenderer(orbit)
            preserveEGLContextOnPause = true
            renderMode = GLSurfaceView.RENDERMODE_WHEN_DIRTY
        }
        orbit.load()
        val scale = ScaleGestureDetector(this, object : ScaleGestureDetector.SimpleOnScaleGestureListener() {
            override fun onScale(d: ScaleGestureDetector): Boolean { orbit.zoom(1 / d.scaleFactor); surface.requestRender(); return true }
        })
        val slop = ViewConfiguration.get(this).scaledTouchSlop
        var x = 0f; var y = 0f; var downX = 0f; var downY = 0f; var still = false
        surface.setOnTouchListener { v, e ->
            scale.onTouchEvent(e)
            if (e.actionMasked == MotionEvent.ACTION_DOWN) { downX = e.x; downY = e.y; still = true }
            if (e.pointerCount > 1 || hypot(e.x - downX, e.y - downY) > slop) still = false
            if (e.actionMasked == MotionEvent.ACTION_MOVE && e.pointerCount == 1 && !scale.isInProgress && !still) {
                orbit.turn(e.x - x, e.y - y); surface.requestRender()
            }
            if (e.actionMasked == MotionEvent.ACTION_UP && still) {
                val across = e.x / v.width; val down = e.y / v.height
                surface.queueEvent { orbit.tap(across, down) }
            }
            if (e.pointerCount == 1) { x = e.x; y = e.y }
            true
        }
        val title = ui.label(18f, GOLD, monument.name)
        val exit = ui.button(ui.t("Exit", "خروج")) { finish() }
        val header = ui.row(title, exit)
        (exit.layoutParams as LinearLayout.LayoutParams).apply { width = -2; weight = 0f }
        val buttons = arrayListOf<View>(ui.button(ui.t("History", "التاريخ")) { ui.history(monument, orbit.certainty) })
        if (monument.parts.isNotEmpty()) buttons += ui.button(ui.t("Parts", "الأجزاء")) { ui.parts(monument) { open(it, orbit.certainty[it]) } }
        if (monument.hasEvidenceLevels) {
            lateinit var evidence: android.widget.Button
            evidence = ui.button(ui.t("Hide hypothetical parts", "إخفاء الأجزاء الافتراضية")) {
                val hide = orbit.look.minEvidence < 0
                orbit.look.minEvidence = if (hide) Evidence.INFERRED else Evidence.EVERYTHING
                evidence.text = if (hide) ui.t("Show all parts", "إظهار كل الأجزاء") else ui.t("Hide hypothetical parts", "إخفاء الأجزاء الافتراضية")
                surface.requestRender()
            }
            buttons += evidence
        }
        controls = ui.panel(ui.scroll(.5, ui.row(*buttons.toTypedArray())))
        part = PartPanel(ui) { closePart() }
        val root = FrameLayout(this)
        root.addView(surface, FrameLayout.LayoutParams(-1, -1))
        root.addView(ui.panel(header, ui.scroll(.4, status)), FrameLayout.LayoutParams(-1, -2, Gravity.TOP))
        for (p in listOf(controls, part.view)) root.addView(p, FrameLayout.LayoutParams(-1, -2, Gravity.BOTTOM))
        root.setOnApplyWindowInsetsListener { v, insets ->
            @Suppress("DEPRECATION")
            v.setPadding(insets.systemWindowInsetLeft, insets.systemWindowInsetTop, insets.systemWindowInsetRight, insets.systemWindowInsetBottom)
            insets
        }
        setContentView(root)
        ui.onBack(::back)
    }

    private fun open(chosen: Part, certainty: Certainty?) {
        orbit.look.focus = chosen; surface.requestRender()
        part.show(chosen, certainty); controls.visibility = View.GONE
    }

    private fun closePart() {
        orbit.look.focus = null; surface.requestRender()
        part.hide(); controls.visibility = View.VISIBLE
    }

    private fun back() { if (::part.isInitialized && part.open) closePart() else finish() }

    @Deprecated("Android 13 and later use the callback registered in onCreate")
    override fun onBackPressed() = back()

    override fun onResume() { super.onResume(); if (::surface.isInitialized) surface.onResume() }
    override fun onPause() { if (::surface.isInitialized) surface.onPause(); super.onPause() }

    private inner class Orbit(private val monument: Monument, files: PackageFiles, private val opened: (Boolean) -> Unit,
                              private val picked: (Part?, Float) -> Unit) : GLSurfaceView.Renderer {
        val look = Look().apply { minEvidence = Evidence.EVERYTHING
            floatArrayOf(-.45f, .62f, .64f).let { it.copyInto(sun); it.copyInto(sunLocal) }
        }
        @Volatile var certainty: Map<Part, Certainty> = emptyMap()
            private set
        private val loader = ModelLoader({ LoadedModel.read(applicationContext, monument, files) }) { surface.requestRender() }
        @Volatile private var yaw = 0.45f
        @Volatile private var pitch = 0.16f
        @Volatile private var distance = 1f
        private var mesh: MonumentMesh? = null
        private var picker: Picker? = null
        /** The building with its platform; the file also contains the ground around it. */
        private var frame: ViewerFrame? = null
        private var width = 1
        private var height = 1
        private val projection = FloatArray(16)
        private val view = FloatArray(16)
        private val identity = FloatArray(16).also { Matrix.setIdentityM(it, 0) }

        fun load() = loader.need()
        fun turn(dx: Float, dy: Float) { yaw -= dx * .005f; pitch = (pitch + dy * .004f).coerceIn(-.05f, 1.35f) }
        fun zoom(by: Float) { distance = (distance * by).coerceIn(.1f, 2f) }

        override fun onSurfaceCreated(g: GL10?, c: EGLConfig?) {
            gl.glClearColor(.80f, .84f, .87f, 1f)
            mesh = null
            loader.need()
        }

        private fun receive() {
            if (mesh != null) return
            if (loader.failed) return opened(false)
            val loaded = loader.take() ?: return
            try {
                val detailed = loaded.glb.lods[0]
                mesh = MonumentMesh(this@MonumentViewerActivity, loaded)
                certainty = loaded.certainty
                if (monument.parts.isNotEmpty()) picker = Picker(loaded.glb.lods.last())
                frame = detailed.box(Glb.STANDING).let { (low, high) -> ViewerFrame(low, high) }
                opened(true)
            } catch (e: Exception) { Log.e(ArScene.TAG, "Model could not be drawn", e); opened(false) }
        }

        /** Where the eye is; also fills in the matrices. */
        private fun eye(f: ViewerFrame): FloatArray {
            val away = distance * f.away(width.toFloat() / height)
            val eye = floatArrayOf(f.centre[0] + away * sin(yaw) * cos(pitch), f.centre[1] + away * sin(pitch), f.centre[2] + away * cos(yaw) * cos(pitch))
            Matrix.perspectiveM(projection, 0, ViewerFrame.DEGREES, width.toFloat() / height, .5f, max(600f, away + 3 * f.radius))
            Matrix.setLookAtM(view, 0, eye[0], eye[1], eye[2], f.centre[0], f.centre[1], f.centre[2], 0f, 1f, 0f)
            return eye
        }

        fun tap(across: Float, down: Float) {
            val from = eye(frame ?: return)
            val both = FloatArray(16); val back = FloatArray(16); val far = FloatArray(4)
            Matrix.multiplyMM(both, 0, projection, 0, view, 0)
            if (!Matrix.invertM(back, 0, both, 0)) return
            Matrix.multiplyMV(far, 0, back, 0, floatArrayOf(2 * across - 1, 1 - 2 * down, 1f, 1f), 0)
            val d = FloatArray(3) { far[it] / far[3] - from[it] }
            val n = sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2])
            val hit = picker?.pick(from, FloatArray(3) { d[it] / n }, look.minEvidence.coerceAtLeast(Evidence.HYPOTHETICAL))
            picked(hit?.let { h -> monument.parts.firstOrNull { it.holds(h) } }, hit?.evidence ?: 0f)
        }

        override fun onSurfaceChanged(g: GL10?, w: Int, h: Int) { width = w; height = h; gl.glViewport(0, 0, w, h) }

        override fun onDrawFrame(g: GL10?) {
            receive()
            mesh?.prepareShadows(0, look, width, height)
            gl.glClear(gl.GL_COLOR_BUFFER_BIT or gl.GL_DEPTH_BUFFER_BIT)
            val m = mesh ?: return
            eye(frame ?: return)
            m.draw(0, view, projection, identity, look, width, height, null)
        }
    }
}

/** How far to stand back so that the whole building fits, whichever way it is turned and the phone is held. */
internal class ViewerFrame(low: FloatArray, high: FloatArray) {
    val centre = FloatArray(3) { (low[it] + high[it]) / 2 }
    val radius = sqrt((0..2).sumOf { ((high[it] - low[it]) / 2.0).let { half -> half * half } }).toFloat()

    /** [aspect]: width of the picture divided by its height. */
    fun away(aspect: Float): Float {
        val half = DEGREES / 2 * (Math.PI / 180)
        val narrow = min(half, atan(tan(half) * aspect))
        return (radius / sin(narrow)).toFloat()
    }

    companion object { const val DEGREES = 45f }
}
