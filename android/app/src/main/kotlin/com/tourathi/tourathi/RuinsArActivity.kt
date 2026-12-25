package com.tourathi.tourathi

import android.Manifest
import android.app.Activity
import android.app.AlertDialog
import android.content.pm.PackageManager
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.opengl.GLES11Ext
import android.opengl.GLES20
import android.opengl.GLSurfaceView
import android.opengl.Matrix
import android.os.Bundle
import android.speech.tts.TextToSpeech
import android.speech.tts.UtteranceProgressListener
import android.view.Gravity
import android.view.MotionEvent
import android.view.ScaleGestureDetector
import android.view.View
import android.view.ViewConfiguration
import android.view.WindowManager
import android.widget.Button
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.SeekBar
import android.widget.TextView
import com.google.ar.core.Anchor
import com.google.ar.core.ArCoreApk
import com.google.ar.core.Config
import com.google.ar.core.Coordinates2d
import com.google.ar.core.Plane
import com.google.ar.core.Pose
import com.google.ar.core.Session
import com.google.ar.core.TrackingState
import io.flutter.FlutterInjector
import org.json.JSONObject
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.nio.FloatBuffer
import java.util.Locale
import javax.microedition.khronos.egl.EGLConfig
import javax.microedition.khronos.opengles.GL10
import kotlin.math.atan2
import kotlin.math.hypot
import kotlin.math.max
import kotlin.math.min

/** Reconstruction data written by scripts/ar/build_artemis_model.py. */
class RuinsSite(json: JSONObject, val blob: ByteBuffer) {
    class Part(val layer: String, val vertexOffset: Int, val vertexCount: Int, val indexOffset: Int, val indexCount: Int)
    class Label(val id: String, val position: FloatArray, val layer: String,
                val titleEn: String, val titleAr: String, val detailEn: String, val detailAr: String)

    val stride = json.getInt("vertexStride")
    private fun text(o: JSONObject, key: String) = o.getJSONObject(key).let { it.getString("en") to it.getString("ar") }
    val name = text(json, "name")
    val place = text(json, "place")
    val origin = text(json, "origin")
    val viewpoint = text(json, "viewpoint")
    val tabletopScale = json.getDouble("tabletopScale").toFloat()
    val parts = json.getJSONArray("parts").let { a ->
        (0 until a.length()).map { i ->
            val p = a.getJSONObject(i)
            Part(p.getString("layer"), p.getInt("vertexOffset"), p.getInt("vertexCount"),
                p.getInt("indexOffset"), p.getInt("indexCount"))
        }
    }
    val labels = json.getJSONArray("labels").let { a ->
        (0 until a.length()).map { i ->
            val l = a.getJSONObject(i)
            val pos = l.getJSONArray("position")
            Label(l.getString("id"), floatArrayOf(pos.getDouble(0).toFloat(), pos.getDouble(1).toFloat(), pos.getDouble(2).toFloat()),
                l.getString("layer"), l.getJSONObject("title").getString("en"), l.getJSONObject("title").getString("ar"),
                l.getJSONObject("detail").getString("en"), l.getJSONObject("detail").getString("ar"))
        }
    }
    val guidePosition = json.getJSONObject("guide").getJSONArray("position").let {
        floatArrayOf(it.getDouble(0).toFloat(), it.getDouble(1).toFloat(), it.getDouble(2).toFloat())
    }
    val guideHeight = json.getJSONObject("guide").getDouble("height").toFloat()
    val scriptEn = json.getJSONObject("guide").getJSONObject("script").getJSONArray("en").let { a -> (0 until a.length()).map { a.getString(it) } }
    val scriptAr = json.getJSONObject("guide").getJSONObject("script").getJSONArray("ar").let { a -> (0 until a.length()).map { a.getString(it) } }
    val assumptions = json.getJSONArray("assumptions").let { a ->
        (0 until a.length()).map { a.getJSONObject(it).let { o -> o.getString("en") to o.getString("ar") } }
    }

    init {
        for (p in parts) {
            require(p.vertexOffset + p.vertexCount * stride <= blob.capacity() &&
                p.indexOffset + p.indexCount * 2 <= blob.capacity()) { "Model data is damaged" }
        }
    }

    companion object {
        private val siteIdPattern = Regex("^[a-z0-9-]{1,60}$")
        fun load(activity: Activity, siteId: String): RuinsSite {
            require(siteIdPattern.matches(siteId)) { "Unknown site" }
            val loader = FlutterInjector.instance().flutterLoader()
            fun open(file: String) = activity.assets.open(loader.getLookupKeyForAsset("assets/ar/$siteId/$file"))
            val json = open("model.json").use { JSONObject(it.readBytes().toString(Charsets.UTF_8)) }
            val bytes = open("model.bin").use { it.readBytes() }
            val blob = ByteBuffer.allocateDirect(bytes.size).order(ByteOrder.LITTLE_ENDIAN)
            blob.put(bytes).position(0)
            return RuinsSite(json, blob)
        }
    }
}

/**
 * Rebuilds a ruined site in AR. "onsite" overlays it at full size on the real
 * ruins, aligned by the visitor; "tabletop" places a scale model anywhere.
 */
class RuinsArActivity : Activity() {
    enum class Phase { PLACING, ALIGNING, EXPLORING }

    private lateinit var surface: GLSurfaceView
    private lateinit var renderer: RuinsRenderer
    private lateinit var status: TextView
    private lateinit var subtitle: TextView
    private lateinit var slider: SeekBar
    private lateinit var sliderRow: LinearLayout
    private lateinit var toggleRow: LinearLayout
    private lateinit var alignRow: LinearLayout
    private lateinit var realign: Button
    private lateinit var detailCard: LinearLayout
    private lateinit var detailTitle: TextView
    private lateinit var detailBody: TextView
    private lateinit var labelLayer: FrameLayout
    private val labelViews = mutableListOf<TextView>()
    private val toggles = mutableMapOf<String, Button>()

    private var site: RuinsSite? = null
    private var session: Session? = null
    private var resumed = false
    private var askedInstall = false
    private var tts: TextToSpeech? = null
    private var ttsReady = false
    private var narration = listOf<String>()
    private var narrationIndex = 0
    private var narrating = false
    private var detailIndex = 0

    var phase = Phase.PLACING
        private set
    val onsite by lazy { intent.getStringExtra("mode") == "onsite" }
    val arabic by lazy { intent.getBooleanExtra("arabic", false) }
    private var showLabels = true
    private var showPlanned = true
    private var showCourt = false
    private var showGhost = false

    fun t(en: String, ar: String) = if (arabic) ar else en
    private fun t(pair: Pair<String, String>) = if (arabic) pair.second else pair.first
    private fun dp(n: Int) = (n * resources.displayMetrics.density).toInt()

    private val gold = 0xFFF3CF87.toInt()
    private val green = 0xFF15392D.toInt()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        showCourt = onsite
        site = try {
            RuinsSite.load(this, intent.getStringExtra("siteId") ?: "")
        } catch (e: Exception) {
            null
        }
        val root = FrameLayout(this)
        root.layoutDirection = if (arabic) View.LAYOUT_DIRECTION_RTL else View.LAYOUT_DIRECTION_LTR
        renderer = RuinsRenderer(this, site)
        surface = GLSurfaceView(this).apply {
            setEGLContextClientVersion(2)
            setEGLConfigChooser(8, 8, 8, 8, 16, 0)
            preserveEGLContextOnPause = true
            setRenderer(renderer)
            renderMode = GLSurfaceView.RENDERMODE_CONTINUOUSLY
        }
        setupGestures()
        root.addView(surface, FrameLayout.LayoutParams(-1, -1))
        labelLayer = FrameLayout(this)
        root.addView(labelLayer, FrameLayout.LayoutParams(-1, -1))
        buildPanels(root)
        setContentView(root)
        site?.labels?.forEachIndexed { i, label ->
            val v = TextView(this).apply {
                text = if (arabic) label.titleAr else label.titleEn
                setTextColor(green)
                textSize = 13f
                setTypeface(typeface, Typeface.BOLD)
                setPadding(dp(10), dp(5), dp(10), dp(5))
                background = rounded(0xF0FAEBC7.toInt(), 12)
                visibility = View.GONE
                setOnClickListener { showDetail(i) }
            }
            labelLayer.addView(v, FrameLayout.LayoutParams(-2, -2))
            labelViews.add(v)
        }
        status.text = if (site == null) t("The reconstruction could not be loaded.", "تعذر تحميل المحاكاة.") else phaseHint()
        updateControls()
        renderer.updateLayers()
        tts = TextToSpeech(this) { code ->
            ttsReady = code == TextToSpeech.SUCCESS
            if (ttsReady) {
                tts?.setLanguage(if (arabic) Locale("ar") else Locale.US)
                tts?.setOnUtteranceProgressListener(object : UtteranceProgressListener() {
                    override fun onStart(id: String?) {}
                    @Deprecated("Required override")
                    override fun onError(id: String?) {}
                    override fun onDone(id: String?) {
                        if (id?.startsWith("guide-") == true) runOnUiThread {
                            if (narrating) { narrationIndex += 1; speakNext() }
                        }
                    }
                })
            }
        }
    }

    private fun rounded(color: Int, radius: Int) = GradientDrawable().apply {
        setColor(color); cornerRadius = dp(radius).toFloat()
    }

    private fun panel() = LinearLayout(this).apply {
        orientation = LinearLayout.VERTICAL
        setPadding(dp(14), dp(12), dp(14), dp(12))
        background = rounded(0xE0153A2D.toInt(), 18)
    }

    private fun button(label: String, action: () -> Unit) = Button(this).apply {
        text = label
        isAllCaps = false
        setTextColor(gold)
        setBackgroundColor(Color.TRANSPARENT)
        setOnClickListener { action() }
    }

    private fun buildPanels(root: FrameLayout) {
        val top = panel()
        val header = LinearLayout(this).apply { gravity = Gravity.CENTER_VERTICAL }
        header.addView(TextView(this).apply {
            text = site?.let { "${t(it.name)} · ${t(it.place)}" } ?: t("Temple of Artemis · Jerash", "معبد أرتميس · جرش")
            textSize = 18f
            setTextColor(gold)
            setTypeface(typeface, Typeface.BOLD)
        }, LinearLayout.LayoutParams(0, -2, 1f))
        header.addView(button(t("Info", "معلومات")) { showInfo() })
        header.addView(button(t("Exit", "خروج")) { finish() })
        top.addView(header)
        status = TextView(this).apply { setTextColor(Color.WHITE); textSize = 14f }
        top.addView(status)
        root.addView(top, FrameLayout.LayoutParams(-1, -2, Gravity.TOP).apply {
            setMargins(dp(12), dp(28), dp(12), 0)
        })

        val bottom = panel()
        subtitle = TextView(this).apply { setTextColor(Color.WHITE); textSize = 15f; visibility = View.GONE }
        bottom.addView(subtitle)
        detailCard = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; visibility = View.GONE }
        detailTitle = TextView(this).apply { setTextColor(gold); textSize = 16f; setTypeface(typeface, Typeface.BOLD) }
        detailBody = TextView(this).apply { setTextColor(Color.WHITE); textSize = 14f }
        detailCard.addView(detailTitle)
        detailCard.addView(detailBody)
        detailCard.addView(LinearLayout(this).apply {
            addView(button(t("Listen", "استمع")) {
                stopNarration()
                site?.labels?.getOrNull(detailIndex)?.let { speak(if (arabic) it.detailAr else it.detailEn, "detail") }
            })
            addView(button(t("Close", "إغلاق")) {
                detailCard.visibility = View.GONE
                if (!narrating) tts?.stop()
            })
        })
        bottom.addView(detailCard)

        sliderRow = LinearLayout(this).apply { gravity = Gravity.CENTER_VERTICAL }
        sliderRow.addView(TextView(this).apply { text = t("Today", "اليوم"); setTextColor(Color.WHITE) })
        slider = SeekBar(this).apply {
            max = 100
            progress = 100
            setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
                override fun onProgressChanged(bar: SeekBar?, value: Int, fromUser: Boolean) { renderer.updateLayers() }
                override fun onStartTrackingTouch(bar: SeekBar?) {}
                override fun onStopTrackingTouch(bar: SeekBar?) {}
            })
        }
        sliderRow.addView(slider, LinearLayout.LayoutParams(0, -2, 1f))
        sliderRow.addView(TextView(this).apply { text = t("Rebuilt", "المحاكاة"); setTextColor(Color.WHITE) })
        bottom.addView(sliderRow)

        toggleRow = LinearLayout(this)
        val items = mutableListOf(
            Triple("labels", "Labels", "التسميات"), Triple("planned", "Planned", "المخطط"),
            Triple("court", "Courtyard", "الساحة"), Triple("guide", "Guide", "المرشد"))
        if (onsite) items.add(2, Triple("ghost", "Today", "اليوم"))
        for ((id, en, ar) in items) {
            val b = Button(this).apply {
                text = t(en, ar)
                isAllCaps = false
                textSize = 12f
                setPadding(dp(4), 0, dp(4), 0)
                minHeight = dp(36); minimumHeight = dp(36)
                setOnClickListener { toggle(id) }
            }
            toggles[id] = b
            toggleRow.addView(b, LinearLayout.LayoutParams(0, dp(38), 1f).apply { setMargins(dp(3), dp(4), dp(3), 0) })
        }
        bottom.addView(toggleRow)

        alignRow = LinearLayout(this).apply { gravity = Gravity.CENTER }
        alignRow.addView(button(t("Lower", "أخفض")) { surface.queueEvent { renderer.nudge(-0.1f) } })
        alignRow.addView(button(t("Raise", "ارفع")) { surface.queueEvent { renderer.nudge(0.1f) } })
        alignRow.addView(button(t("Done aligning", "انتهت المحاذاة")) { setPhase(Phase.EXPLORING) })
        bottom.addView(alignRow)
        realign = button(if (onsite) t("Realign", "أعد المحاذاة") else t("Move model", "انقل النموذج")) {
            if (onsite) setPhase(Phase.ALIGNING) else {
                surface.queueEvent { renderer.clearPlacement() }
                setPhase(Phase.PLACING)
            }
        }
        bottom.addView(realign)
        root.addView(bottom, FrameLayout.LayoutParams(-1, -2, Gravity.BOTTOM).apply {
            setMargins(dp(12), 0, dp(12), dp(16))
        })
    }

    // Layer state read by the GL thread.
    val opacity get() = slider.progress / 100f
    val layerState get() = LayerState(onsite, phase, opacity, showPlanned, showCourt, showGhost)

    fun setPhase(next: Phase) {
        phase = next
        renderer.updateLayers()
        updateControls()
        status.text = phaseHint()
    }

    fun phaseHint(): String {
        val s = site ?: return ""
        return when (phase) {
            Phase.PLACING -> if (onsite) t(s.origin) else t("Point at a table or the floor, move slowly, then tap to place the model.",
                "وجّه الكاميرا نحو طاولة أو الأرض وتحرك ببطء، ثم اضغط لوضع النموذج.")
            Phase.ALIGNING -> t("Walk back until you see the whole temple. Drag to slide the outline and twist with two fingers until its columns sit on the real ones.",
                "عد إلى الخلف حتى ترى المعبد كاملًا. اسحب لتحريك المخطط، وأدر بإصبعين حتى تنطبق أعمدته على الأعمدة الحقيقية.")
            Phase.EXPLORING -> if (onsite) t(s.viewpoint) else t("Pinch to resize, twist to turn. Use the slider to compare today with the reconstruction.",
                "قرّب أو بعّد بإصبعين لتغيير الحجم وأدر لتدويره. استخدم المؤشر للمقارنة بين اليوم والمحاكاة.")
        }
    }

    fun report(en: String, ar: String) = runOnUiThread { status.text = t(en, ar) }
    fun restoreHint() = runOnUiThread { status.text = phaseHint() }

    private fun toggle(id: String) {
        when (id) {
            "labels" -> showLabels = !showLabels
            "planned" -> showPlanned = !showPlanned
            "court" -> showCourt = !showCourt
            "ghost" -> showGhost = !showGhost
            "guide" -> toggleNarration()
        }
        renderer.updateLayers()
        updateControls()
    }

    private fun updateControls() {
        fun mark(id: String, on: Boolean) = toggles[id]?.apply {
            background = rounded(if (on) gold else 0x24FFFFFF, 14)
            setTextColor(if (on) green else Color.WHITE)
        }
        mark("labels", showLabels); mark("planned", showPlanned); mark("court", showCourt)
        mark("ghost", showGhost); mark("guide", narrating)
        val placed = phase != Phase.PLACING
        alignRow.visibility = if (phase == Phase.ALIGNING) View.VISIBLE else View.GONE
        realign.visibility = if (phase == Phase.EXPLORING) View.VISIBLE else View.GONE
        val explore = if (placed && phase != Phase.ALIGNING) View.VISIBLE else View.GONE
        toggleRow.visibility = explore
        sliderRow.visibility = explore
        if (!showLabels || phase != Phase.EXPLORING) labelViews.forEach { it.visibility = View.GONE }
    }

    /** Called from the GL thread with screen positions; NaN hides a label. */
    fun placeLabels(xy: FloatArray, visible: BooleanArray) = runOnUiThread {
        val show = showLabels && phase == Phase.EXPLORING
        labelViews.forEachIndexed { i, v ->
            if (!show || !visible[i]) { v.visibility = View.GONE; return@forEachIndexed }
            v.visibility = View.VISIBLE
            v.translationX = xy[i * 2] - v.width / 2f
            v.translationY = xy[i * 2 + 1] - v.height / 2f
        }
    }

    fun labelLayerVisible(layer: String): Boolean = when (layer) {
        "today" -> true
        "restored" -> opacity > 0.15f
        "planned" -> showPlanned && opacity > 0.15f
        "sanctuary" -> showCourt && opacity > 0.15f
        else -> true
    }

    private fun showDetail(i: Int) {
        val label = site?.labels?.getOrNull(i) ?: return
        detailIndex = i
        detailTitle.text = if (arabic) label.titleAr else label.titleEn
        detailBody.text = if (arabic) label.detailAr else label.detailEn
        detailCard.visibility = View.VISIBLE
    }

    private fun showInfo() {
        val s = site ?: return
        val lines = s.assumptions.joinToString("\n") { "• " + t(it) }
        AlertDialog.Builder(this)
            .setTitle(t("About this reconstruction", "عن هذه المحاكاة"))
            .setMessage(t("This is a simplified reconstruction from published measurements and site photographs. Standing parts are shown as they are today; lost and never-built parts are interpretations.",
                "هذه محاكاة مبسطة مبنية على قياسات منشورة وصور للموقع. تظهر الأجزاء القائمة كما هي اليوم، أما الأجزاء المفقودة وغير المبنية فهي تفسيرات.") + "\n\n" + lines)
            .setPositiveButton(t("OK", "حسنًا"), null)
            .show()
    }

    // --- Narration -------------------------------------------------------

    fun toggleNarration() {
        if (narrating) { stopNarration(); return }
        val s = site ?: return
        if (!ttsReady) {
            status.text = t("Speech is not available on this device.", "النطق غير متاح على هذا الجهاز.")
            return
        }
        narration = if (arabic) s.scriptAr else s.scriptEn
        narrationIndex = 0
        narrating = true
        detailCard.visibility = View.GONE
        speakNext()
        updateControls()
    }

    private fun stopNarration() {
        narrating = false
        tts?.stop()
        subtitle.visibility = View.GONE
        updateControls()
    }

    private fun speakNext() {
        if (!narrating || narrationIndex >= narration.size) { stopNarration(); return }
        subtitle.text = narration[narrationIndex]
        subtitle.visibility = View.VISIBLE
        speak(narration[narrationIndex], "guide-$narrationIndex")
    }

    private fun speak(text: String, id: String) {
        if (ttsReady) tts?.speak(text, TextToSpeech.QUEUE_FLUSH, null, id)
    }

    // --- Gestures --------------------------------------------------------

    private fun setupGestures() {
        val slop = ViewConfiguration.get(this).scaledTouchSlop
        val scale = ScaleGestureDetector(this, object : ScaleGestureDetector.SimpleOnScaleGestureListener() {
            override fun onScale(d: ScaleGestureDetector): Boolean {
                val f = d.scaleFactor
                if (!onsite && phase == Phase.EXPLORING) surface.queueEvent { renderer.scaleBy(f) }
                return true
            }
        })
        var downX = 0f
        var downY = 0f
        var dragging = false
        var multi = false
        var lastAngle = Float.NaN
        surface.setOnTouchListener { v, e ->
            scale.onTouchEvent(e)
            val canMove = phase == Phase.ALIGNING || (!onsite && phase == Phase.EXPLORING)
            when (e.actionMasked) {
                MotionEvent.ACTION_DOWN -> {
                    downX = e.x; downY = e.y; dragging = false; multi = false; lastAngle = Float.NaN
                }
                MotionEvent.ACTION_POINTER_DOWN -> { multi = true; lastAngle = Float.NaN }
                MotionEvent.ACTION_MOVE -> {
                    if (e.pointerCount >= 2) {
                        val a = atan2(e.getY(1) - e.getY(0), e.getX(1) - e.getX(0))
                        if (!lastAngle.isNaN() && canMove) {
                            var d = a - lastAngle
                            if (d > Math.PI) d -= (2 * Math.PI).toFloat()
                            if (d < -Math.PI) d += (2 * Math.PI).toFloat()
                            val k = if (onsite) 0.35f else 1f
                            surface.queueEvent { renderer.rotateBy(-d * k) }
                        }
                        lastAngle = a
                    } else if (!multi) {
                        if (!dragging && hypot(e.x - downX, e.y - downY) > slop) {
                            dragging = true
                            val (x, y) = downX to downY
                            if (canMove) surface.queueEvent { renderer.beginDrag(x, y) }
                        }
                        if (dragging && canMove) {
                            val (x, y) = e.x to e.y
                            surface.queueEvent { renderer.drag(x, y) }
                        }
                    }
                }
                MotionEvent.ACTION_UP -> {
                    if (!dragging && !multi) {
                        val (x, y) = e.x to e.y
                        surface.queueEvent { renderer.tap(x, y) }
                        v.performClick()
                    }
                    surface.queueEvent { renderer.endDrag() }
                }
                MotionEvent.ACTION_CANCEL -> surface.queueEvent { renderer.endDrag() }
            }
            true
        }
    }

    // --- Lifecycle -------------------------------------------------------

    override fun onResume() {
        super.onResume()
        resumed = true
        startAr()
    }

    private fun startAr() {
        if (!resumed || site == null) return
        if (checkSelfPermission(Manifest.permission.CAMERA) != PackageManager.PERMISSION_GRANTED) {
            requestPermissions(arrayOf(Manifest.permission.CAMERA), 101)
            return
        }
        try {
            if (session == null) {
                val install = ArCoreApk.getInstance().requestInstall(this, !askedInstall)
                if (install == ArCoreApk.InstallStatus.INSTALL_REQUESTED) {
                    askedInstall = true
                    return
                }
                session = Session(this).also { s ->
                    s.configure(Config(s).apply {
                        planeFindingMode = Config.PlaneFindingMode.HORIZONTAL
                        updateMode = Config.UpdateMode.LATEST_CAMERA_IMAGE
                        focusMode = Config.FocusMode.AUTO
                    })
                }
            }
            session!!.resume()
            renderer.session = session
            surface.onResume()
        } catch (e: Exception) {
            status.text = t("AR is unavailable. Check device support and Google Play Services for AR.",
                "الواقع المعزز غير متاح. تحقق من دعم الجهاز وخدمات Google للواقع المعزز.")
        }
    }

    override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<String>, results: IntArray) {
        super.onRequestPermissionsResult(requestCode, permissions, results)
        if (requestCode == 101) {
            if (results.firstOrNull() == PackageManager.PERMISSION_GRANTED) startAr()
            else status.text = t("Camera permission is required. Exit and enable it in Settings.",
                "إذن الكاميرا مطلوب. اخرج وفعّله من الإعدادات.")
        }
    }

    override fun onPause() {
        resumed = false
        tts?.stop()
        surface.onPause()
        renderer.session = null
        session?.pause()
        super.onPause()
    }

    override fun onDestroy() {
        tts?.shutdown()
        session?.close()
        session = null
        super.onDestroy()
    }
}

data class LayerState(
    val onsite: Boolean, val phase: RuinsArActivity.Phase, val opacity: Float,
    val planned: Boolean, val court: Boolean, val ghost: Boolean,
)

private fun floats(vararg values: Float): FloatBuffer =
    ByteBuffer.allocateDirect(values.size * 4).order(ByteOrder.nativeOrder()).asFloatBuffer()
        .apply { put(values); position(0) }

private class RuinsRenderer(
    private val activity: RuinsArActivity,
    private val site: RuinsSite?,
) : GLSurfaceView.Renderer {
    private class GpuPart(val layer: String, val vbo: Int, val ibo: Int, val count: Int)

    @Volatile var session: Session? = null
    @Volatile private var layers = LayerState(false, RuinsArActivity.Phase.PLACING, 1f, true, false, false)

    // Owned by the GL thread.
    private var anchor: Anchor? = null
    private val offset = FloatArray(3)
    private var yaw = 0f
    private var userScale = 1f
    private var dragStart: FloatArray? = null
    private var dragOffset = FloatArray(3)
    private var pendingTap: Pair<Float, Float>? = null

    private val gpu = mutableListOf<GpuPart>()
    private var cameraTexture = 0
    private var cameraProgram = 0
    private var meshProgram = 0
    private var width = 1
    private var height = 1
    private val screen = floats(-1f, -1f, 1f, -1f, -1f, 1f, 1f, 1f)
    private val uv = floats(0f, 0f, 1f, 0f, 0f, 1f, 1f, 1f)
    private val uvArray = FloatArray(8)
    private val projection = FloatArray(16)
    private val view = FloatArray(16)
    private val viewProjection = FloatArray(16)
    private val model = FloatArray(16)
    private val layerModel = FloatArray(16)
    private val mvp = FloatArray(16)
    private val tmp = FloatArray(16)
    private var frameCount = 0
    private var lastTracking = true

    fun updateLayers() { layers = activity.layerState }
    fun tap(x: Float, y: Float) { pendingTap = x to y }
    fun nudge(dy: Float) { offset[1] += dy }
    fun rotateBy(d: Float) { yaw += d }
    fun scaleBy(f: Float) { userScale = min(5f, max(0.3f, userScale * f)) }
    fun clearPlacement() { anchor?.detach(); anchor = null; offset.fill(0f); yaw = 0f; userScale = 1f }

    fun beginDrag(x: Float, y: Float) {
        dragStart = groundPoint(x, y)
        offset.copyInto(dragOffset)
    }
    fun drag(x: Float, y: Float) {
        val start = dragStart ?: return
        val p = groundPoint(x, y) ?: return
        offset[0] = dragOffset[0] + p[0] - start[0]
        offset[2] = dragOffset[2] + p[2] - start[2]
    }
    fun endDrag() { dragStart = null }

    /** Intersects a screen ray with the horizontal plane through the model's base. */
    private fun groundPoint(x: Float, y: Float, planeY: Float? = null): FloatArray? {
        val base = planeY ?: anchor?.pose?.ty()?.plus(offset[1]) ?: return null
        val inv = FloatArray(16)
        if (!Matrix.invertM(inv, 0, viewProjection, 0)) return null
        val nx = 2f * x / width - 1f
        val ny = 1f - 2f * y / height
        val near = FloatArray(4); val far = FloatArray(4)
        Matrix.multiplyMV(near, 0, inv, 0, floatArrayOf(nx, ny, -1f, 1f), 0)
        Matrix.multiplyMV(far, 0, inv, 0, floatArrayOf(nx, ny, 1f, 1f), 0)
        for (v in arrayOf(near, far)) { v[0] /= v[3]; v[1] /= v[3]; v[2] /= v[3] }
        val dy = far[1] - near[1]
        if (kotlin.math.abs(dy) < 1e-6f) return null
        val t = (base - near[1]) / dy
        if (t <= 0f) return null
        return floatArrayOf(near[0] + (far[0] - near[0]) * t, base, near[2] + (far[2] - near[2]) * t)
    }

    override fun onSurfaceCreated(gl: GL10?, config: EGLConfig?) {
        GLES20.glClearColor(0f, 0f, 0f, 1f)
        val textures = IntArray(1)
        GLES20.glGenTextures(1, textures, 0)
        cameraTexture = textures[0]
        GLES20.glBindTexture(GLES11Ext.GL_TEXTURE_EXTERNAL_OES, cameraTexture)
        for ((k, v) in listOf(GLES20.GL_TEXTURE_MIN_FILTER to GLES20.GL_LINEAR, GLES20.GL_TEXTURE_MAG_FILTER to GLES20.GL_LINEAR,
                GLES20.GL_TEXTURE_WRAP_S to GLES20.GL_CLAMP_TO_EDGE, GLES20.GL_TEXTURE_WRAP_T to GLES20.GL_CLAMP_TO_EDGE))
            GLES20.glTexParameteri(GLES11Ext.GL_TEXTURE_EXTERNAL_OES, k, v)
        cameraProgram = program(
            "attribute vec2 p; attribute vec2 uv; varying vec2 v; void main(){gl_Position=vec4(p,0.0,1.0);v=uv;}",
            "#extension GL_OES_EGL_image_external : require\nprecision mediump float; uniform samplerExternalOES tex; varying vec2 v; void main(){gl_FragColor=texture2D(tex,v);}"
        )
        // Lighting is computed in model space: the CPU rotates the light by -yaw.
        meshProgram = program(
            "attribute vec3 p; attribute vec3 n; attribute vec3 c; uniform mat4 mvp; uniform vec3 light; uniform vec3 ghost; varying vec3 vc;" +
                "void main(){float l=0.5+0.55*max(dot(n,light),0.0); vc=min(c*l+ghost,vec3(1.0)); gl_Position=mvp*vec4(p,1.0);}",
            "precision mediump float; varying vec3 vc; uniform float alpha; void main(){gl_FragColor=vec4(vc,alpha);}"
        )
        gpu.clear()
        val s = site ?: return
        for (part in s.parts) {
            val ids = IntArray(2)
            GLES20.glGenBuffers(2, ids, 0)
            val vb = s.blob.duplicate().order(ByteOrder.LITTLE_ENDIAN)
            vb.position(part.vertexOffset); vb.limit(part.vertexOffset + part.vertexCount * s.stride)
            GLES20.glBindBuffer(GLES20.GL_ARRAY_BUFFER, ids[0])
            GLES20.glBufferData(GLES20.GL_ARRAY_BUFFER, part.vertexCount * s.stride, vb.slice().order(ByteOrder.LITTLE_ENDIAN), GLES20.GL_STATIC_DRAW)
            val ib = s.blob.duplicate().order(ByteOrder.LITTLE_ENDIAN)
            ib.position(part.indexOffset); ib.limit(part.indexOffset + part.indexCount * 2)
            GLES20.glBindBuffer(GLES20.GL_ELEMENT_ARRAY_BUFFER, ids[1])
            GLES20.glBufferData(GLES20.GL_ELEMENT_ARRAY_BUFFER, part.indexCount * 2, ib.slice().order(ByteOrder.LITTLE_ENDIAN), GLES20.GL_STATIC_DRAW)
            gpu.add(GpuPart(part.layer, ids[0], ids[1], part.indexCount))
        }
        GLES20.glBindBuffer(GLES20.GL_ARRAY_BUFFER, 0)
        GLES20.glBindBuffer(GLES20.GL_ELEMENT_ARRAY_BUFFER, 0)
    }

    private fun program(vertex: String, fragment: String): Int {
        fun shader(type: Int, source: String): Int {
            val id = GLES20.glCreateShader(type)
            GLES20.glShaderSource(id, source)
            GLES20.glCompileShader(id)
            val ok = IntArray(1)
            GLES20.glGetShaderiv(id, GLES20.GL_COMPILE_STATUS, ok, 0)
            check(ok[0] != 0) { GLES20.glGetShaderInfoLog(id) }
            return id
        }
        val v = shader(GLES20.GL_VERTEX_SHADER, vertex)
        val f = shader(GLES20.GL_FRAGMENT_SHADER, fragment)
        val p = GLES20.glCreateProgram()
        GLES20.glAttachShader(p, v); GLES20.glAttachShader(p, f); GLES20.glLinkProgram(p)
        val ok = IntArray(1)
        GLES20.glGetProgramiv(p, GLES20.GL_LINK_STATUS, ok, 0)
        check(ok[0] != 0) { GLES20.glGetProgramInfoLog(p) }
        GLES20.glDeleteShader(v); GLES20.glDeleteShader(f)
        return p
    }

    override fun onSurfaceChanged(gl: GL10?, w: Int, h: Int) {
        width = w; height = h
        GLES20.glViewport(0, 0, w, h)
    }

    override fun onDrawFrame(gl: GL10?) {
        GLES20.glClear(GLES20.GL_COLOR_BUFFER_BIT or GLES20.GL_DEPTH_BUFFER_BIT)
        val s = session ?: return
        val data = site ?: return
        try {
            s.setCameraTextureName(cameraTexture)
            @Suppress("DEPRECATION")
            s.setDisplayGeometry(activity.windowManager.defaultDisplay.rotation, width, height)
            val frame = s.update()
            if (frame.timestamp == 0L) return
            drawCamera(frame)
            val camera = frame.camera
            if (camera.trackingState != TrackingState.TRACKING) {
                pendingTap = null
                if (lastTracking) activity.report("Point at textured ground or stone and move slowly.",
                    "وجّه الكاميرا نحو أرض أو حجارة واضحة وتحرك ببطء.")
                lastTracking = false
                return
            }
            if (!lastTracking) { lastTracking = true; activity.restoreHint() }
            // A 16-bit depth buffer: keep the near/far ratio no larger than each mode needs.
            if (layers.onsite) camera.getProjectionMatrix(projection, 0, 0.3f, 400f)
            else camera.getProjectionMatrix(projection, 0, 0.05f, 30f)
            camera.getViewMatrix(view, 0)
            Matrix.multiplyMM(viewProjection, 0, projection, 0, view, 0)

            pendingTap?.let { (x, y) ->
                pendingTap = null
                handleTap(frame, x, y)
            }
            val a = anchor ?: return
            if (a.trackingState != TrackingState.TRACKING) return

            // model = translate(anchor + offset) * rotateY(yaw) * scale
            val p = a.pose
            Matrix.setIdentityM(model, 0)
            Matrix.translateM(model, 0, p.tx() + offset[0], p.ty() + offset[1], p.tz() + offset[2])
            Matrix.rotateM(model, 0, Math.toDegrees(yaw.toDouble()).toFloat(), 0f, 1f, 0f)
            val sc = if (layers.onsite) 1f else data.tabletopScale * userScale
            Matrix.scaleM(model, 0, sc, sc, sc)
            drawLayers(data)
            if (++frameCount % 2 == 0) projectLabels(data)
        } catch (e: Exception) {
            activity.report("Tracking interrupted. Move slowly or reopen AR.", "توقف التتبع. تحرك ببطء أو أعد فتح الواقع المعزز.")
        }
    }

    private fun handleTap(frame: com.google.ar.core.Frame, x: Float, y: Float) {
        if (activity.phase == RuinsArActivity.Phase.PLACING) {
            val hit = frame.hitTest(x, y).firstOrNull {
                val plane = it.trackable as? Plane
                plane != null && plane.type == Plane.Type.HORIZONTAL_UPWARD_FACING &&
                    (plane.isPoseInPolygon(it.hitPose) || plane.isPoseInExtents(it.hitPose))
            }
            val cam = frame.camera.pose
            val pose = when {
                hit != null -> Pose.makeTranslation(hit.hitPose.tx(), hit.hitPose.ty(), hit.hitPose.tz())
                activity.onsite -> {
                    // No plane yet: assume the phone is held about 1.4 m above the ground.
                    val g = groundPoint(x, y, cam.ty() - 1.4f) ?: return
                    Pose.makeTranslation(g[0], g[1], g[2])
                }
                else -> {
                    activity.report("No surface found. Move slowly and tap again.", "لم يُعثر على سطح. تحرك ببطء واضغط مجددًا.")
                    return
                }
            }
            anchor?.detach()
            anchor = hit?.trackable?.createAnchor(pose) ?: session?.createAnchor(pose) ?: return
            offset.fill(0f)
            // Face the model's front (+z) toward the visitor.
            val z = cam.zAxis
            yaw = atan2(z[0], z[2])
            activity.runOnUiThread {
                activity.setPhase(if (activity.onsite) RuinsArActivity.Phase.ALIGNING else RuinsArActivity.Phase.EXPLORING)
            }
            return
        }
        // Tapping the guide starts or stops the narration.
        val data = site ?: return
        val g = project(data.guidePosition[0], data.guidePosition[1] + data.guideHeight * 0.6f, data.guidePosition[2], guide = true)
        if (g != null && hypot(g[0] - x, g[1] - y) < 90f) activity.runOnUiThread { activity.toggleNarration() }
    }

    private fun drawCamera(frame: com.google.ar.core.Frame) {
        frame.transformCoordinates2d(Coordinates2d.OPENGL_NORMALIZED_DEVICE_COORDINATES,
            floatArrayOf(-1f, -1f, 1f, -1f, -1f, 1f, 1f, 1f), Coordinates2d.TEXTURE_NORMALIZED, uvArray)
        uv.position(0); uv.put(uvArray); uv.position(0)
        GLES20.glDisable(GLES20.GL_DEPTH_TEST)
        GLES20.glDisable(GLES20.GL_BLEND)
        GLES20.glUseProgram(cameraProgram)
        GLES20.glActiveTexture(GLES20.GL_TEXTURE0)
        GLES20.glBindTexture(GLES11Ext.GL_TEXTURE_EXTERNAL_OES, cameraTexture)
        GLES20.glUniform1i(GLES20.glGetUniformLocation(cameraProgram, "tex"), 0)
        val cp = GLES20.glGetAttribLocation(cameraProgram, "p")
        val cu = GLES20.glGetAttribLocation(cameraProgram, "uv")
        screen.position(0)
        GLES20.glEnableVertexAttribArray(cp); GLES20.glVertexAttribPointer(cp, 2, GLES20.GL_FLOAT, false, 0, screen)
        GLES20.glEnableVertexAttribArray(cu); GLES20.glVertexAttribPointer(cu, 2, GLES20.GL_FLOAT, false, 0, uv)
        GLES20.glDrawArrays(GLES20.GL_TRIANGLE_STRIP, 0, 4)
        GLES20.glDisableVertexAttribArray(cp); GLES20.glDisableVertexAttribArray(cu)
    }

    /** Opacity of a layer, or 0 when hidden. */
    private fun alphaOf(layer: String): Float {
        val st = layers
        val aligning = st.phase == RuinsArActivity.Phase.ALIGNING
        return when (layer) {
            // On site the real ruins are "today", so it shows only to align or on request.
            "today" -> if (!st.onsite) 1f else if (aligning || st.ghost) 0.55f else 0f
            "restored" -> if (aligning) 0f else st.opacity
            "planned" -> if (aligning || !st.planned) 0f else st.opacity * 0.75f
            "sanctuary" -> if (aligning || !st.court) 0f else st.opacity * 0.85f
            "guide" -> if (aligning) 0f else 1f
            else -> 0f
        }
    }

    private fun drawLayers(data: RuinsSite) {
        GLES20.glEnable(GLES20.GL_DEPTH_TEST)
        GLES20.glDepthMask(true)
        GLES20.glEnable(GLES20.GL_CULL_FACE)
        GLES20.glCullFace(GLES20.GL_BACK)
        GLES20.glUseProgram(meshProgram)
        val light = floatArrayOf(0.45f, 0.8f, 0.4f).let { l ->
            val n = kotlin.math.sqrt(l[0] * l[0] + l[1] * l[1] + l[2] * l[2]); l.map { it / n }
        }
        val c = kotlin.math.cos(-yaw); val sn = kotlin.math.sin(-yaw)
        GLES20.glUniform3f(GLES20.glGetUniformLocation(meshProgram, "light"),
            c * light[0] + sn * light[2], light[1], -sn * light[0] + c * light[2])
        val pLoc = GLES20.glGetAttribLocation(meshProgram, "p")
        val nLoc = GLES20.glGetAttribLocation(meshProgram, "n")
        val cLoc = GLES20.glGetAttribLocation(meshProgram, "c")
        val mvpLoc = GLES20.glGetUniformLocation(meshProgram, "mvp")
        val alphaLoc = GLES20.glGetUniformLocation(meshProgram, "alpha")
        val ghostLoc = GLES20.glGetUniformLocation(meshProgram, "ghost")
        // Opaque layers first, then the faded ones.
        for (opaquePass in listOf(true, false)) {
            for (part in gpu) {
                val alpha = alphaOf(part.layer)
                if (alpha <= 0.01f || (alpha >= 0.99f) != opaquePass) continue
                if (opaquePass) GLES20.glDisable(GLES20.GL_BLEND) else {
                    GLES20.glEnable(GLES20.GL_BLEND)
                    GLES20.glBlendFunc(GLES20.GL_SRC_ALPHA, GLES20.GL_ONE_MINUS_SRC_ALPHA)
                }
                layerMatrix(part.layer, data)
                Matrix.multiplyMM(mvp, 0, viewProjection, 0, layerModel, 0)
                GLES20.glUniformMatrix4fv(mvpLoc, 1, false, mvp, 0)
                GLES20.glUniform1f(alphaLoc, alpha)
                val ghost = layers.onsite && part.layer == "today"
                GLES20.glUniform3f(ghostLoc, if (ghost) 0.1f else 0f, if (ghost) 0.4f else 0f, if (ghost) 0.5f else 0f)
                GLES20.glBindBuffer(GLES20.GL_ARRAY_BUFFER, part.vbo)
                GLES20.glEnableVertexAttribArray(pLoc)
                GLES20.glVertexAttribPointer(pLoc, 3, GLES20.GL_FLOAT, false, data.stride, 0)
                GLES20.glEnableVertexAttribArray(nLoc)
                GLES20.glVertexAttribPointer(nLoc, 3, GLES20.GL_FLOAT, false, data.stride, 12)
                GLES20.glEnableVertexAttribArray(cLoc)
                GLES20.glVertexAttribPointer(cLoc, 3, GLES20.GL_FLOAT, false, data.stride, 24)
                GLES20.glBindBuffer(GLES20.GL_ELEMENT_ARRAY_BUFFER, part.ibo)
                // Acanthus leaves are two-sided strips; culling keeps walls fast.
                GLES20.glDrawElements(GLES20.GL_TRIANGLES, part.count, GLES20.GL_UNSIGNED_SHORT, 0)
            }
        }
        GLES20.glDisableVertexAttribArray(pLoc); GLES20.glDisableVertexAttribArray(nLoc); GLES20.glDisableVertexAttribArray(cLoc)
        GLES20.glBindBuffer(GLES20.GL_ARRAY_BUFFER, 0)
        GLES20.glBindBuffer(GLES20.GL_ELEMENT_ARRAY_BUFFER, 0)
        GLES20.glDisable(GLES20.GL_CULL_FACE)
        GLES20.glDisable(GLES20.GL_BLEND)
    }

    /** The guide grows around its feet in a tabletop model so it stays visible. */
    private fun layerMatrix(layer: String, data: RuinsSite) {
        if (layer != "guide" || layers.onsite) { model.copyInto(layerModel); return }
        val g = data.guidePosition
        Matrix.setIdentityM(tmp, 0)
        Matrix.translateM(tmp, 0, g[0], g[1], g[2])
        Matrix.scaleM(tmp, 0, 6f, 6f, 6f)
        Matrix.translateM(tmp, 0, -g[0], -g[1], -g[2])
        Matrix.multiplyMM(layerModel, 0, model, 0, tmp, 0)
    }

    private fun project(x: Float, y: Float, z: Float, guide: Boolean = false): FloatArray? {
        if (anchor == null) return null
        val data = site ?: return null
        if (guide) layerMatrix("guide", data) else model.copyInto(layerModel)
        Matrix.multiplyMM(mvp, 0, viewProjection, 0, layerModel, 0)
        val out = FloatArray(4)
        Matrix.multiplyMV(out, 0, mvp, 0, floatArrayOf(x, y, z, 1f), 0)
        if (out[3] <= 0.01f) return null
        val nx = out[0] / out[3]; val ny = out[1] / out[3]
        if (nx < -1.1f || nx > 1.1f || ny < -1.1f || ny > 1.1f) return null
        return floatArrayOf((nx + 1f) / 2f * width, (1f - ny) / 2f * height)
    }

    private fun projectLabels(data: RuinsSite) {
        val n = data.labels.size
        val xy = FloatArray(n * 2)
        val visible = BooleanArray(n)
        data.labels.forEachIndexed { i, l ->
            val p = if (activity.labelLayerVisible(l.layer)) project(l.position[0], l.position[1], l.position[2]) else null
            if (p != null) { xy[i * 2] = p[0]; xy[i * 2 + 1] = p[1]; visible[i] = true }
        }
        activity.placeLabels(xy, visible)
    }
}
