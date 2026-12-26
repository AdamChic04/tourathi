package com.tourathi.tourathi.ar

import android.Manifest
import android.app.Activity
import android.content.Intent
import android.content.pm.PackageManager
import android.graphics.PixelFormat
import android.hardware.GeomagneticField
import android.hardware.Sensor
import android.hardware.SensorEvent
import android.hardware.SensorEventListener
import android.hardware.SensorManager
import android.net.Uri
import android.opengl.GLSurfaceView
import android.os.Bundle
import android.provider.Settings
import android.util.Log
import android.view.Gravity
import android.view.View
import android.view.WindowManager
import android.widget.Button
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.SeekBar
import android.widget.TextView
import com.google.ar.core.ArCoreApk
import com.google.ar.core.CameraConfig
import com.google.ar.core.CameraConfigFilter
import com.google.ar.core.Config
import com.google.ar.core.Session
import com.google.ar.core.TrackingFailureReason
import com.google.ar.core.exceptions.CameraNotAvailableException
import com.google.ar.core.exceptions.UnavailableApkTooOldException
import com.google.ar.core.exceptions.UnavailableArcoreNotInstalledException
import com.google.ar.core.exceptions.UnavailableException
import com.google.ar.core.exceptions.UnavailableUserDeclinedInstallationException
import kotlin.math.abs
import org.json.JSONObject

/** Live camera view with a historical reconstruction registered to a real monument. */
class MonumentArActivity : Activity(), SensorEventListener {
    private enum class Mode { PAST, COMPARE, TODAY }

    private lateinit var monument: Monument
    private lateinit var ui: Ui
    private lateinit var scene: ArScene
    private lateinit var surface: GLSurfaceView
    private lateinit var overlay: SplitOverlay
    private lateinit var status: TextView
    private lateinit var topPanel: View
    private lateinit var alignPanel: LinearLayout
    private lateinit var viewPanel: LinearLayout
    private lateinit var adjustPanel: LinearLayout
    private lateinit var markButton: Button
    private lateinit var undoButton: Button
    private lateinit var secondButton: Button
    private lateinit var scanPanel: LinearLayout
    private lateinit var scanButton: Button
    private lateinit var part: PartPanel
    private lateinit var helpPanel: LinearLayout
    private lateinit var marksHistory: Button
    private lateinit var cancelButton: Button
    private lateinit var againButton: Button
    private lateinit var fitsButton: Button
    private lateinit var teachButton: Button
    private lateinit var heightButton: Button
    /** Asks the visitor to compare the outline with the stones. */
    private lateinit var checkRow: View
    private lateinit var replayLabel: View
    private lateinit var recordings: Recordings
    private lateinit var files: PackageFiles
    private lateinit var modeButtons: List<Button>
    private var session: Session? = null
    private var resumed = false
    private var askedInstall = false
    private var askedCamera = false
    private var mode = Mode.PAST
    private var state = SceneState()
    private var compassHeading = Double.NaN
    private var headingOffset = Double.NaN
    private var warnedDirection = false
    /** AR cannot run now, and the screen says why and what to do. */
    private var explaining = false
    /** Share of the screen's size at which the picture is drawn; Android enlarges it. */
    private var sharpness = Pace.FULL
    private var drawn = 0 to 0
    private var ready = false
    /** The visitor tapped the picture to see the monument without controls. */
    private var clearView = false

    private fun t(en: String, ar: String) = ui.t(en, ar)

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val arabic = intent.getBooleanExtra(EXTRA_ARABIC, false)
        ui = Ui(this, arabic)
        try {
            monument = Monument(JSONObject(intent.getStringExtra(EXTRA_MONUMENT)!!), arabic)
        } catch (e: Exception) {
            Log.e(ArScene.TAG, "Unusable monument description", e)
            finish()
            return
        }
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        recordings = Recordings(applicationContext, monument.id)
        files = PackageFiles(applicationContext, intent.getStringExtra(EXTRA_FILES)!!)
        @Suppress("DEPRECATION")
        scene = ArScene(applicationContext, monument, files,
            { windowManager.defaultDisplay.rotation }, { s -> runOnUiThread { if (!isDestroyed) show(s) } },
            { part, evidence -> runOnUiThread { if (!isDestroyed) tapped(part, evidence) } },
            { share -> runOnUiThread { sharpness = share; resize() } })
        scene.load()
        surface = GLSurfaceView(this).apply {
            setEGLContextClientVersion(3)
            preserveEGLContextOnPause = true
            setEGLConfigChooser(SmoothEdges())
            holder.setFormat(PixelFormat.OPAQUE)
            setRenderer(scene)
            renderMode = GLSurfaceView.RENDERMODE_CONTINUOUSLY
            addOnLayoutChangeListener { _, _, _, _, _, _, _, _, _ -> resize() }
        }
        overlay = SplitOverlay(this, t("Past", "الماضي") to t("Today", "اليوم"), monument.landmarks.size,
            t("Past and today", "الماضي واليوم"))
        overlay.onTap = { x, y -> if (state.health == Health.ALIGNED && state.nextSighting < 0 || clearView) scene.tap(x, y) }
        overlay.onSplit = { if (mode == Mode.COMPARE) scene.look.split = it }
        status = ui.label(15f).apply { accessibilityLiveRegion = View.ACCESSIBILITY_LIVE_REGION_POLITE }
        val root = FrameLayout(this)
        root.addView(surface, FrameLayout.LayoutParams(-1, -1))
        root.addView(overlay, FrameLayout.LayoutParams(-1, -1))
        topPanel = buildTopPanel()
        root.addView(topPanel)
        alignPanel = buildAlignPanel(); viewPanel = buildViewPanel(); adjustPanel = buildAdjustPanel()
        scanPanel = buildScanPanel(); part = PartPanel(ui) { closePart() }
        helpPanel = ui.panel().apply { visibility = View.GONE }
        for (p in panels()) root.addView(p)
        for (p in listOf(topPanel, viewPanel)) p.addOnLayoutChangeListener { _, _, _, _, _, _, _, _, _ -> trimLine() }
        arrange()
        root.setOnApplyWindowInsetsListener { v, insets ->
            @Suppress("DEPRECATION")
            v.setPadding(insets.systemWindowInsetLeft, insets.systemWindowInsetTop, insets.systemWindowInsetRight, insets.systemWindowInsetBottom)
            insets
        }
        setContentView(root)
        ready = true
        choose(Mode.PAST)
        show(state)
        ui.onBack(::back)
    }

    private fun panels() = listOf(alignPanel, viewPanel, adjustPanel, scanPanel, part.view, helpPanel)

    /** Fewer pixels than the screen has: the camera picture is not sharper than this either. */
    private fun resize() {
        val size = (surface.width * sharpness).toInt() to (surface.height * sharpness).toInt()
        if (size.first == 0 || size.second == 0 || size == drawn) return
        drawn = size
        surface.post { surface.holder.setFixedSize(size.first, size.second) }
    }

    /** The before/after line ends at the panels when they go across the whole width. */
    private fun trimLine() {
        val across = topPanel.width >= overlay.width
        overlay.lineTop = if (across && topPanel.visibility == View.VISIBLE) (topPanel.bottom - overlay.top).toFloat() else 0f
        overlay.lineBottom = if (across && viewPanel.visibility == View.VISIBLE) (viewPanel.top - overlay.top).toFloat() else Float.MAX_VALUE
        overlay.invalidate()
    }

    /** One step back at a time: the open note, the adjustment, the hidden controls, and only then the way out. */
    private fun back() {
        when {
            !ready || explaining -> finish()
            part.open -> closePart()
            adjustPanel.visibility == View.VISIBLE -> { adjustPanel.visibility = View.GONE; show(state) }
            clearView -> { clearView = false; show(state) }
            // Marks that have been taken are lost as well, not only a finished alignment.
            state.health != Health.SEARCHING || state.nextSighting != 0 -> android.app.AlertDialog.Builder(this)
                .setMessage(t("Leave AR? The alignment will be lost.", "هل تريد الخروج من الواقع المعزز؟ ستفقد المحاذاة."))
                .setPositiveButton(t("Leave", "خروج")) { _, _ -> finish() }
                .setNegativeButton(t("Stay", "البقاء"), null).show()
            else -> finish()
        }
    }

    @Deprecated("Android 13 and later use the callback registered in onCreate")
    override fun onBackPressed() = back()

    /** Upright: panels across the top and bottom. Sideways: opposite corners, so the middle stays clear. */
    private fun arrange() {
        val size = resources.displayMetrics
        val sideways = size.widthPixels > size.heightPixels
        val width = if (sideways) minOf(ui.dp(360), size.widthPixels / 2 - ui.dp(8)) else -1
        topPanel.layoutParams = FrameLayout.LayoutParams(width, -2, Gravity.TOP or Gravity.LEFT)
        for (p in panels()) {
            p.layoutParams = FrameLayout.LayoutParams(width, -2, Gravity.BOTTOM or Gravity.RIGHT)
        }
    }

    override fun onConfigurationChanged(newConfig: android.content.res.Configuration) {
        super.onConfigurationChanged(newConfig)
        if (ready) arrange()
    }

    private fun buildTopPanel(): View {
        val title = ui.label(18f, GOLD, monument.name)
        val exit = ui.button(t("Exit", "خروج")) { finish() }
        val header = ui.row(title, exit)
        (exit.layoutParams as LinearLayout.LayoutParams).apply { width = -2; weight = 0f }
        val panel = ui.panel(header, ui.scroll(.4, status))
        if (intent.getBooleanExtra(EXTRA_TEST, false)) {
            panel.addView(ui.label(13f, 0xFFFFB4A2.toInt(),
                t("TEST MODE · you are not at this monument, so the alignment means nothing",
                    "وضع الاختبار · أنت لست عند هذا المعلم، لذا لا معنى للمحاذاة")))
        }
        // Old pictures must never be taken for the live camera.
        replayLabel = ui.label(13f, 0xFFFFB4A2.toInt(), t("REPLAY OF A RECORDING · not the live camera", "إعادة تسجيل · ليست الكاميرا المباشرة")).apply { visibility = View.GONE }
        panel.addView(replayLabel)
        return panel
    }

    private fun buildAlignPanel(): LinearLayout {
        markButton = ui.button("") { scene.mark() }.apply {
            background = ui.shape(GOLD); setTextColor(0xFF15392D.toInt())
        }
        undoButton = ui.button(t("Undo", "تراجع")) { scene.undo() }
        marksHistory = ui.button(t("History", "التاريخ")) { ui.history(monument, scene.certainty) }
        cancelButton = ui.button(t("Cancel", "إلغاء")) { scene.cancelMarks() }
        val row = ui.row(undoButton, markButton, marksHistory, cancelButton)
        (markButton.layoutParams as LinearLayout.LayoutParams).weight = 1.6f
        return ui.panel(ui.scroll(.5, row))
    }

    private fun buildViewPanel(): LinearLayout {
        modeButtons = listOf(
            ui.button(t("Past", "الماضي")) { choose(Mode.PAST) },
            ui.button(t("Compare", "قارن")) { choose(Mode.COMPARE) },
            ui.button(t("Today", "اليوم")) { choose(Mode.TODAY) })
        val opacity = SeekBar(this).apply {
            max = 100; progress = 100
            contentDescription = t("Reconstruction transparency", "شفافية إعادة البناء")
            setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
                override fun onProgressChanged(bar: SeekBar?, value: Int, fromUser: Boolean) { scene.look.opacity = value / 100f }
                override fun onStartTrackingTouch(bar: SeekBar?) {}
                override fun onStopTrackingTouch(bar: SeekBar?) {}
            })
        }
        val seeThrough = ui.row(ui.label(13f, text = t("See-through", "شفاف")), opacity, ui.label(13f, text = t("Solid", "معتم")))
        for (i in listOf(0, 2)) (seeThrough.getChildAt(i).layoutParams as LinearLayout.LayoutParams).apply { width = -2; weight = 0f }
        secondButton = ui.button(t("Improve: mark again from another spot", "حسّن الدقة: حدّد من مكان آخر")) { scene.addViewpoint() }
        val more = ui.button(t("More", "المزيد")) { menu() }
        val history = ui.button(t("History", "التاريخ")) { ui.history(monument, scene.certainty) }
        val realign = ui.button(t("Realign", "إعادة المحاذاة")) { scene.realign() }
        againButton = ui.button(t("Mark again", "حدّد من جديد")) { scene.remark() }
        fitsButton = ui.button(t("It fits", "مطابق")) { scene.fits() }
        checkRow = ui.row(fitsButton, againButton)
        teachButton = ui.button(t("Teach this phone to recognise the site", "علّم هذا الهاتف التعرف على الموقع")) { scene.startScan() }
        heightButton = ui.button(t("Check the height at a second place", "تحقق من الارتفاع عند موضع ثانٍ")) { scene.checkHeight() }
        return ui.panel(ui.scroll(.7, checkRow, ui.row(*modeButtons.toTypedArray()), seeThrough, secondButton, heightButton, teachButton,
            ui.row(history, realign, more)))
    }

    private fun buildAdjustPanel(): LinearLayout {
        fun move(yaw: Double = 0.0, x: Double = 0.0, y: Double = 0.0) {
            scene.adjust(yaw, x, y)
        }
        fun named(symbol: String, name: String, action: () -> Unit) = ui.button(symbol, action).apply { contentDescription = name }
        fun three(vararg views: View) = ui.row(*views).apply { layoutDirection = View.LAYOUT_DIRECTION_LTR }
        return ui.panel(ui.scroll(.5,
            ui.label(13f, text = t("Move the reconstruction until it matches the real stones. Steps are 5 cm and a quarter degree.",
                "حرّك إعادة البناء حتى تتطابق مع الحجارة الحقيقية. كل خطوة ٥ سم أو ربع درجة.")),
            three(named("←", t("Left", "يسار")) { move(x = -.05) }, named("→", t("Right", "يمين")) { move(x = .05) },
                named("↺", t("Turn left", "أدر يسارًا")) { move(yaw = .25) }),
            three(named("↑", t("Up", "أعلى")) { move(y = .05) }, named("↓", t("Down", "أسفل")) { move(y = -.05) },
                named("↻", t("Turn right", "أدر يمينًا")) { move(yaw = -.25) })),
            ui.button(t("Done", "تم")) { adjustPanel.visibility = View.GONE; show(state) }).apply { visibility = View.GONE }
    }

    private fun closePart() { scene.look.focus = null; part.hide(); show(state) }

    /** A tap on the building explains that piece; a tap beside it hides or shows the controls. */
    private fun tapped(hit: Part?, evidence: Float) {
        if (hit == null) {
            if (part.open) return closePart()
            clearView = !clearView
        } else part.show(hit, if (monument.hasEvidenceLevels) Certainty.of(evidence) else null)
        show(state)
    }

    /** Chosen from the list instead of tapped: the evidence is that of the whole part. */
    private fun chosen(p: Part) {
        choose(Mode.PAST)
        scene.look.focus = p
        part.show(p, scene.certainty[p])
        show(state)
    }

    private fun buildScanPanel(): LinearLayout {
        scanButton = ui.button(t("Finish", "إنهاء")) { endScan() }
        return ui.panel(ui.label(13f, text = t(
            "Walk slowly along the front, keeping the ruins in view. Only points and numbers are saved, on this phone. No photos are kept.",
            "امشِ ببطء على طول الواجهة مع إبقاء الآثار ظاهرة. تُحفظ نقاط وأرقام فقط على هذا الهاتف، ولا تُحفظ أي صور.")), scanButton)
            .apply { visibility = View.GONE }
    }

    private fun endScan() {
        scanButton.isEnabled = false
        scene.finishScan { saved -> runOnUiThread {
            if (isDestroyed) return@runOnUiThread
            scanButton.isEnabled = true
            android.widget.Toast.makeText(this,
                if (saved) t("Saved. This phone will look for the site by itself next time.", "تم الحفظ. سيبحث هذا الهاتف عن الموقع تلقائيًا في المرة القادمة.")
                else t("Not enough was recorded. Walk a little further next time.", "لم يُسجَّل ما يكفي. امشِ مسافة أطول في المرة القادمة."),
                android.widget.Toast.LENGTH_LONG).show()
        } }
    }

    private fun menu() {
        val items = ArrayList<Pair<String, () -> Unit>>()
        if (monument.parts.isNotEmpty()) items += t("Parts", "الأجزاء") to { ui.parts(monument, ::chosen) }
        items += t("Watch it being rebuilt", "شاهد إعادة البناء") to { choose(Mode.PAST); scene.rebuild() }
        if (state.canScan) items += t("Teach this phone to recognise the site", "علّم هذا الهاتف التعرف على الموقع") to { scene.startScan() }
        if (ArScene.scanFile(this, monument.id).isFile) items += t("Forget the saved scan", "حذف المسح المحفوظ") to { scene.deleteScan() }
        items += t("Fine adjustment", "ضبط دقيق") to { adjustPanel.visibility = View.VISIBLE; viewPanel.visibility = View.GONE }
        if (monument.hasEvidenceLevels) {
            val hidden = scene.look.minEvidence >= Evidence.INFERRED
            items += (if (hidden) t("Show the hypothetical parts", "إظهار الأجزاء الافتراضية")
                else t("Hide the hypothetical parts", "إخفاء الأجزاء الافتراضية")) to
                { scene.look.minEvidence = if (hidden) Evidence.HYPOTHETICAL else Evidence.INFERRED }
        }
        if (recordings.allowed) session?.let { s ->
            items += if (recordings.running(s)) t("Developer: stop recording", "للمطوّر: إيقاف التسجيل") to { developer { s.stopRecording() } }
                else t("Developer: record this walk on the phone", "للمطوّر: تسجيل هذه الجولة على الهاتف") to { developer { recordings.start(s) } }
            recordings.latest?.let { items += t("Developer: replay the last recording", "للمطوّر: إعادة تشغيل آخر تسجيل") to { developer { replay(s, it) } } }
        }
        android.app.AlertDialog.Builder(this).setItems(items.map { it.first }.toTypedArray()) { _, i -> items[i].second() }.show()
    }

    private fun developer(action: () -> Unit) {
        try { action() } catch (e: Exception) {
            Log.w(ArScene.TAG, "Recording failed", e)
            android.widget.Toast.makeText(this, t("That did not work: ${e.message}", "تعذر ذلك: ${e.message}"), android.widget.Toast.LENGTH_LONG).show()
        }
    }

    private fun replay(s: Session, file: java.io.File) {
        surface.onPause()
        scene.session = null
        s.pause()
        recordings.replay(s, file)
        s.resume()
        scene.realign()
        scene.session = s
        surface.onResume()
        replayLabel.visibility = View.VISIBLE
    }

    private fun choose(next: Mode) {
        mode = next
        ui.select(modeButtons, next.ordinal)
        overlay.comparing = next == Mode.COMPARE
        scene.look.split = when (next) {
            Mode.PAST -> Look.EVERYWHERE
            Mode.TODAY -> 0f
            Mode.COMPARE -> overlay.fraction
        }
    }

    private fun show(next: SceneState) {
        val before = state.result
        if (next.doubt != Doubt.NONE && state.doubt == Doubt.NONE) clearView = false
        state = next
        if (explaining) return
        if (next.error) {
            alignPanel.visibility = View.GONE; viewPanel.visibility = View.GONE
            status.text = ui.unreadable(files)
            return
        }
        val placed = next.health != Health.SEARCHING
        val guided = monument.tracking == Monument.Tracking.COLUMNS
        val marking = guided && next.nextSighting >= 0
        val adjusting = adjustPanel.visibility == View.VISIBLE
        // Anything the visitor needs to act on brings the controls back.
        val scanning = next.scanned >= 0
        if (next.health != Health.ALIGNED || marking || scanning) {
            clearView = false
            if (part.open) { scene.look.focus = null; part.hide() }
        }
        val reading = part.open
        scanPanel.visibility = if (scanning) View.VISIBLE else View.GONE
        topPanel.visibility = if (clearView && !intent.getBooleanExtra(EXTRA_TEST, false)) View.GONE else View.VISIBLE
        if (marking) adjustPanel.visibility = View.GONE
        overlay.target = if (marking && next.tracking) next.nextSighting else -1
        alignPanel.visibility = if (marking || !placed) View.VISIBLE else View.GONE
        viewPanel.visibility = if (placed && !marking && !adjusting && !clearView && !scanning && !reading) View.VISIBLE else View.GONE
        overlay.comparing = mode == Mode.COMPARE && viewPanel.visibility == View.VISIBLE
        overlay.turn = next.turn
        val needsSpot = guided && !marking && !placed
        markButton.visibility = if (guided) View.VISIBLE else View.GONE
        undoButton.visibility = if (guided) View.VISIBLE else View.GONE
        // While a building is showing, marking can be given up.
        cancelButton.visibility = if (marking && placed) View.VISIBLE else View.GONE
        marksHistory.visibility = if (marking && placed) View.GONE else View.VISIBLE
        undoButton.isEnabled = next.nextSighting in 1..monument.landmarks.size && !next.again
        undoButton.alpha = if (undoButton.isEnabled) 1f else .4f
        markButton.isEnabled = next.tracking && !next.measuring && !next.loading
        markButton.text = when {
            next.measuring -> t("Hold still…", "ثبّت الهاتف…")
            needsSpot -> t("Start here", "ابدأ من هنا")
            else -> t("Mark", "حدّد")
        }
        markButton.setOnClickListener { if (needsSpot) scene.addViewpoint() else scene.mark() }
        secondButton.visibility = if (guided && next.result?.fit == Fit.FAIR) View.VISIBLE else View.GONE
        // One extra button at a time: first the check, then better marks, then the height, and last the scan.
        checkRow.visibility = if (next.doubt != Doubt.NONE && next.health == Health.ALIGNED) View.VISIBLE else View.GONE
        fitsButton.text = if (next.doubt == Doubt.MARKED) t("It fits", "مطابق") else t("It still fits", "ما زال مطابقًا")
        againButton.visibility = if (guided) View.VISIBLE else View.GONE
        if (checkRow.visibility == View.VISIBLE) secondButton.visibility = View.GONE
        val calm = checkRow.visibility == View.GONE && secondButton.visibility == View.GONE
        heightButton.visibility = if (calm && next.canCheckHeight) View.VISIBLE else View.GONE
        // Without a map nothing corrects drift, so the scan is offered as soon as the marks are good.
        teachButton.visibility = if (calm && heightButton.visibility == View.GONE && next.canScan && !next.automatic) View.VISIBLE else View.GONE
        status.text = message(next, marking, needsSpot)
        val result = next.result
        if (result != null && result != before && placed) checkDirection(result)
    }

    private fun message(s: SceneState, marking: Boolean, needsSpot: Boolean): String {
        if (s.loading) return ui.opening
        if (s.scanned >= 0 && s.tracking) return t("Learning the site: ${s.scanned} of about 8 spots recorded.", "يتعرف الهاتف على الموقع: سُجّل ${s.scanned} من نحو ٨ مواضع.")
        if (!s.tracking) return when (s.problem) {
            TrackingFailureReason.INSUFFICIENT_LIGHT -> t("Too dark for the camera to follow. Try with more light.", "الإضاءة غير كافية للتتبع. جرّب في إضاءة أفضل.")
            TrackingFailureReason.EXCESSIVE_MOTION -> t("Moving too fast. Hold the phone steadier.", "الحركة سريعة جدًا. ثبّت الهاتف أكثر.")
            TrackingFailureReason.INSUFFICIENT_FEATURES -> t("Point at stonework, not at the sky or plain ground.", "وجّه الكاميرا نحو الحجارة، لا نحو السماء أو أرض خالية من التفاصيل.")
            TrackingFailureReason.CAMERA_UNAVAILABLE -> t("Another app is using the camera. Close it and come back.", "تطبيق آخر يستخدم الكاميرا. أغلقه ثم عُد.")
            else -> if (s.health == Health.REALIGN) t("Tracking was lost for too long. Tap Realign.", "انقطع التتبع مدة طويلة. اضغط إعادة المحاذاة.")
                else if (s.health == Health.LOST) t("Finding our place again. Point back at the monument.", "نستعيد الموضع. وجّه الكاميرا نحو المعلم مجددًا.")
                else t("Move the phone slowly from side to side.", "حرّك الهاتف ببطء من جانب إلى آخر.")
        }
        if (marking) {
            val names = monument.landmarkNames
            val step = "${s.nextSighting + 1}/${names.size + 1}"
            if (s.shaky) return t("$step · The phone moved. Hold it still and tap Mark again.", "$step · تحرك الهاتف. ثبّته واضغط حدّد مرة أخرى.")
            if (s.again) return t("One mark does not fit the others: ${names[s.nextSighting]}. Mark it again from where you stand.",
                "علامة واحدة لا تتفق مع البقية: ${names[s.nextSighting]}. حدّدها مرة أخرى من مكانك.")
            if (s.nextSighting > names.size) {
                val place = monument.secondLevelName
                return if (place != null) t("Put the level line on $place, then tap Mark.", "ضع الخط الأفقي على $place ثم اضغط حدّد.")
                else t("Put the level line where ${names[monument.secondFloorLandmark]} meets the ground, then tap Mark.",
                    "ضع الخط الأفقي عند نقطة التقاء ${names[monument.secondFloorLandmark]} بالأرض ثم اضغط حدّد.")
            }
            if (s.nextSighting == 0 && s.anotherSpot) return sideways()
            if (s.nextSighting == 0 && s.rejected) return t(
                "Those marks don't fit the building's plan. Start again: first ${names[0]}, then each place in the order the app names it.",
                "لا تتطابق العلامات مع مخطط المبنى. ابدأ من جديد: أولًا ${names[0]}، ثم كل موضع بالترتيب الذي يذكره التطبيق.")
            if (s.nextSighting == 0 && s.automatic && s.result == null) return t(
                "Looking for the ruins. Point the camera at them, or mark the columns yourself: line up the upright line with the middle of ${names[0]}, then tap Mark.",
                "نبحث عن الآثار. وجّه الكاميرا نحوها، أو حدّد الأعمدة بنفسك: طابق الخط العمودي مع منتصف ${names[0]} ثم اضغط حدّد.")
            if (s.nextSighting == names.size) monument.levelName?.let { return t("$step · Put the level line on $it, then tap Mark.",
                "$step · ضع الخط الأفقي على $it ثم اضغط حدّد.") }
            if (monument.marksEdges) return if (s.nextSighting < names.size) t("$step · Line up the upright line with ${names[s.nextSighting]}, then tap Mark.",
                "$step · طابق الخط العمودي مع ${names[s.nextSighting]} ثم اضغط حدّد.")
            else t("$step · Put the level line where ${names[monument.floorLandmark]} meets the ground, then tap Mark.",
                "$step · ضع الخط الأفقي عند نقطة التقاء ${names[monument.floorLandmark]} بالأرض ثم اضغط حدّد.")
            return if (s.nextSighting < names.size) t("$step · Line up the upright line with the middle of ${names[s.nextSighting]}, then tap Mark.",
                "$step · طابق الخط العمودي مع منتصف ${names[s.nextSighting]} ثم اضغط حدّد.")
            else t("$step · Put the level line where ${names[monument.floorLandmark]} meets the floor, then tap Mark.",
                "$step · ضع الخط الأفقي عند نقطة التقاء ${names[monument.floorLandmark]} بالأرضية ثم اضغط حدّد.")
        }
        if (needsSpot) return sideways()
        return when (s.health) {
            Health.SEARCHING -> if (!s.recognizerReady) t("Getting ready…", "جارٍ التحضير…")
                else t("Fit the whole façade in the picture and hold steady.", "أظهر الواجهة كاملة في الصورة وثبّت الهاتف.")
            Health.LOST -> t("Finding our place again. Point back at the monument.", "نستعيد الموضع. وجّه الكاميرا نحو المعلم مجددًا.")
            Health.REALIGN -> t("The match was lost. Tap Realign.", "فُقدت المحاذاة. اضغط إعادة المحاذاة.")
            Health.CHECK -> if (s.result == null) t("Point at the whole façade for a moment to check the match.", "وجّه الكاميرا نحو الواجهة كاملة للحظة للتحقق من المحاذاة.")
                else t("The match may have drifted. Check it against the stones, or tap Realign.", "ربما انحرفت المحاذاة. قارنها بالحجارة أو اضغط إعادة المحاذاة.")
            Health.ALIGNED -> if (s.beside && s.doubt == Doubt.NONE) t("From the side this model is not reliable: it was made from the front. Go back to the open space facing the monument.",
                "لا يُعتمد على هذا النموذج من الجانب لأنه صُنع من الأمام. عُد إلى الساحة المقابلة للمعلم.") else aligned(s)
        }
    }

    private fun sideways() = if (monument.marksEdges) t("Good. One more spot is needed. If it is safe, walk about ${monument.sideSteps} steps to one side. Watch the ground, not the screen, and stay on the path, away from edges. Then mark the same places again.",
        "جيد. نحتاج إلى موضع آخر. إن كان المكان آمنًا فامشِ نحو ${monument.sideSteps} خطوات إلى أحد الجانبين. انظر إلى الأرض لا إلى الشاشة، وابقَ على المسار بعيدًا عن الحواف، ثم حدّد المواضع نفسها مرة أخرى.")
    else t("Good. One more spot is needed. If it is safe, walk about ${monument.sideSteps} steps to one side. Watch the ground, not the screen, and stay on the path, away from edges. Then mark the columns again.",
        "جيد. نحتاج إلى موضع آخر. إن كان المكان آمنًا فامشِ نحو ${monument.sideSteps} خطوات إلى أحد الجانبين. انظر إلى الأرض لا إلى الشاشة، وابقَ على المسار بعيدًا عن الحواف، ثم حدّد الأعمدة مرة أخرى.")

    /** Nothing measures drift without a map, so these say what is only estimated and leave the judgement to the visitor. */
    private fun doubtful(s: SceneState): String? {
        val gap = Math.round((s.result?.heightGap ?: 0.0) * 20) * 5
        if (s.doubt == Doubt.HEIGHT) return t("The two places give heights about $gap cm apart. One of them may be buried or hidden. Does the building stand at the right height?",
            "يعطي الموضعان ارتفاعين يختلفان بنحو $gap سم. ربما كان أحدهما مطمورًا أو مخفيًا. هل يقف المبنى على الارتفاع الصحيح؟")
        if (s.doubt == Doubt.MARKED) return t("Check: only the stones that still stand are shown, half see-through. Do their edges lie on the real ones? If not, mark again.",
            "تحقق: تظهر الآن الحجارة التي ما زالت قائمة فقط، وهي نصف شفافة. هل تقع حوافها على الحجارة الحقيقية؟ إن لم تكن كذلك فحدّد من جديد.")
        if (s.doubt != Doubt.NONE && s.automatic) return t("Point at the whole façade for a moment to check the match.", "وجّه الكاميرا نحو الواجهة كاملة للحظة للتحقق من المحاذاة.")
        return when (s.doubt) {
            Doubt.INTERRUPTED -> t("AR was interrupted. Compare the outline with the stones: does it still fit?",
                "انقطع الواقع المعزز. قارن حدود المبنى بالحجارة: هل ما زال مطابقًا؟")
            Doubt.WALKED -> if (s.withinCentimetres > 0) t("You have walked a long way. By our estimate the building may now be up to about ${s.withinCentimetres} cm off. Compare the outline with the stones: does it still fit?",
                "مشيت مسافة طويلة. نقدّر أن المبنى قد يكون منحرفًا الآن حتى نحو ${s.withinCentimetres} سم. قارن حدوده بالحجارة: هل ما زال مطابقًا؟")
            else t("You have walked a long way. Compare the outline with the stones: does it still fit?",
                "مشيت مسافة طويلة. قارن حدود المبنى بالحجارة: هل ما زال مطابقًا؟")
            else -> null
        }
    }

    private fun aligned(s: SceneState): String {
        when (s.turn) {
            Turn.LEFT -> return t("The monument is to your left.", "المعلم إلى يسارك.")
            Turn.RIGHT -> return t("The monument is to your right.", "المعلم إلى يمينك.")
            Turn.UP -> return t("Tilt the phone up to see the monument.", "ارفع الهاتف لرؤية المعلم.")
            Turn.DOWN -> return t("Tilt the phone down to see the monument.", "اخفض الهاتف لرؤية المعلم.")
            Turn.NONE -> {}
        }
        doubtful(s)?.let { return it }
        val r = s.result ?: return t("Recognised and aligned. Walk slowly and look around. Tap the building to learn about it, or beside it to hide the controls.", "تم التعرف على المعلم ومحاذاته. تحرك ببطء وانظر حولك. اضغط على المبنى لمعرفة المزيد عنه، أو بجانبه لإخفاء الأزرار.")
        if (s.rejected) return t("The new marks didn't fit the building's plan, so the earlier alignment was kept.",
            "لم تتطابق العلامات الجديدة مع مخطط المبنى، لذا بقيت المحاذاة السابقة.")
        // Rounded up: the figure is an estimate and should not look like a measurement.
        val cm = s.withinCentimetres
        if (cm > Accuracy.centimetres(r.withinMetres)) return t("Aligned. After the walking since then we estimate about $cm cm. Tap the building to learn about it, or beside it to hide the controls.",
            "تمت المحاذاة. بعد المشي منذ ذلك الحين نقدّر الفرق بنحو $cm سم. اضغط على المبنى لمعرفة المزيد عنه، أو بجانبه لإخفاء الأزرار.")
        return if (r.fit == Fit.GOOD) t("Aligned, usually to within $cm cm. Walk slowly and look around. Tap the building to learn about it, or beside it to hide the controls.", "تمت المحاذاة، والفرق عادةً أقل من $cm سم. تحرك ببطء وانظر حولك. اضغط على المبنى لمعرفة المزيد عنه، أو بجانبه لإخفاء الأزرار.")
        else t("Roughly aligned, usually to within $cm cm. Marking again from another spot will steady it.", "محاذاة تقريبية، والفرق عادةً أقل من $cm سم. التحديد من مكان آخر يزيد الدقة.")
    }

    /** The compass is too coarse to place anything, but it can catch marking the wrong building. */
    private fun checkDirection(r: RegistrationResult) {
        // Somewhere else than at the monument every direction is wrong.
        if (intent.getBooleanExtra(EXTRA_TEST, false) || warnedDirection || monument.facing.isNaN() || headingOffset.isNaN()) return
        val worldFacing = Math.toDegrees(kotlin.math.atan2(kotlin.math.sin(r.placement.yaw), -kotlin.math.cos(r.placement.yaw)))
        val difference = abs(Math.toDegrees(wrapAngle(Math.toRadians(worldFacing + headingOffset - monument.facing))))
        Log.i(ArScene.TAG, "Compass differs from the known facing by $difference degrees")
        if (difference < 60) return
        warnedDirection = true
        android.app.AlertDialog.Builder(this)
            .setTitle(t("Is this the right building?", "هل هذا هو المبنى الصحيح؟"))
            .setMessage(t("The compass suggests this building faces another way than ${monument.name}. Compasses are often wrong near metal, so trust what you see.",
                "تشير البوصلة إلى أن هذا المبنى يواجه اتجاهًا مختلفًا عن ${monument.name}. قد تخطئ البوصلة قرب المعادن، فاعتمد على ما تراه."))
            .setPositiveButton(t("Keep it", "إبقاء"), null)
            .setNegativeButton(t("Realign", "إعادة المحاذاة")) { _, _ -> scene.realign() }.show()
    }

    override fun onSensorChanged(event: SensorEvent) {
        // A compass that needs calibrating must not raise doubts about the building.
        if (event.accuracy < SensorManager.SENSOR_STATUS_ACCURACY_MEDIUM) { headingOffset = Double.NaN; return }
        val r = FloatArray(9); val upright = FloatArray(9); val angles = FloatArray(3)
        SensorManager.getRotationMatrixFromVector(r, event.values)
        SensorManager.remapCoordinateSystem(r, SensorManager.AXIS_X, SensorManager.AXIS_Z, upright)
        SensorManager.getOrientation(upright, angles)
        val declination = GeomagneticField(monument.latitude.toFloat(), monument.longitude.toFloat(), 900f, System.currentTimeMillis()).declination
        compassHeading = Math.toDegrees(angles[0].toDouble()) + declination
        val camera = scene.cameraHeading
        if (!camera.isNaN()) headingOffset = compassHeading - camera
    }
    override fun onAccuracyChanged(sensor: Sensor?, accuracy: Int) {
        if (accuracy < SensorManager.SENSOR_STATUS_ACCURACY_MEDIUM) headingOffset = Double.NaN
    }

    override fun onResume() {
        super.onResume()
        if (!ready) return
        resumed = true
        scene.resumed()
        startAr()
    }

    private fun startAr() {
        if (!resumed) return
        if (checkSelfPermission(Manifest.permission.CAMERA) != PackageManager.PERMISSION_GRANTED) {
            // Closing the dialog resumes this activity, so ask only once.
            if (askedCamera) return if (shouldShowRequestPermissionRationale(Manifest.permission.CAMERA))
                explain(t("AR needs the camera to line the building up with the ruins. The pictures stay on this phone.",
                    "يحتاج الواقع المعزز إلى الكاميرا لمطابقة المبنى مع الآثار. تبقى الصور على هذا الهاتف."),
                    t("Allow camera", "السماح بالكاميرا") to ::askCamera)
            else explain(t("AR needs the camera. Allow it in the phone's Settings, then come back.",
                "يحتاج الواقع المعزز إلى الكاميرا. اسمح بها من إعدادات الهاتف ثم عُد."),
                t("Open settings", "فتح الإعدادات") to ::openSettings)
            askedCamera = true
            return askCamera()
        }
        try {
            val current = session ?: run {
                if (ArCoreApk.getInstance().requestInstall(this, !askedInstall) == ArCoreApk.InstallStatus.INSTALL_REQUESTED) {
                    askedInstall = true
                    return
                }
                Session(this).also { s ->
                    s.cameraConfig = sharpest(s)
                    val depth = s.isDepthModeSupported(Config.DepthMode.AUTOMATIC)
                    s.configure(s.config.apply {
                        updateMode = Config.UpdateMode.BLOCKING     // one drawing for each camera picture, not two
                        focusMode = Config.FocusMode.AUTO
                        lightEstimationMode = Config.LightEstimationMode.ENVIRONMENTAL_HDR
                        planeFindingMode = Config.PlaneFindingMode.DISABLED
                        depthMode = if (depth) Config.DepthMode.AUTOMATIC else Config.DepthMode.DISABLED
                    })
                    scene.depthSupported = depth
                    session = s
                }
            }
            current.resume()
            if (explaining) { explaining = false; helpPanel.visibility = View.GONE; show(state) }
            scene.session = current
            surface.onResume()
            val sensors = getSystemService(SENSOR_SERVICE) as SensorManager
            sensors.getDefaultSensor(Sensor.TYPE_ROTATION_VECTOR)?.let { sensors.registerListener(this, it, SensorManager.SENSOR_DELAY_UI) }
        } catch (e: CameraNotAvailableException) {
            closeSession()
            explain(t("The camera is busy. Close other camera apps and come back.", "الكاميرا مشغولة. أغلق تطبيقات الكاميرا الأخرى ثم عُد."))
        } catch (e: UnavailableUserDeclinedInstallationException) {
            explain(t("AR needs Google Play Services for AR. Install it, or explore the 3D model.",
                "يحتاج الواقع المعزز إلى خدمات Google للواقع المعزز. ثبّتها أو استكشف النموذج ثلاثي الأبعاد."), install)
        } catch (e: UnavailableException) {
            Log.w(ArScene.TAG, "ARCore unavailable", e)
            val text = t("This phone can't run AR, or Google Play Services for AR is missing. You can still explore the 3D model.",
                "لا يدعم هذا الهاتف الواقع المعزز، أو أن خدمات Google للواقع المعزز غير مثبتة. ما زال بإمكانك استكشاف النموذج ثلاثي الأبعاد.")
            // Installing helps only when the service is missing or old, not when the phone itself is unsuitable.
            if (e is UnavailableArcoreNotInstalledException || e is UnavailableApkTooOldException) explain(text, install) else explain(text)
        } catch (e: Exception) {
            Log.e(ArScene.TAG, "AR could not start", e)
            explain(t("AR could not start. Close the screen and try again.", "تعذر بدء الواقع المعزز. أغلق الشاشة وحاول مجددًا."))
        }
    }

    /** Recognition needs fine detail, so ask for camera images at least 960 pixels wide when the phone has them. */
    private fun sharpest(s: Session): CameraConfig {
        val wanted = CameraConfigFilter(s).setFacingDirection(CameraConfig.FacingDirection.BACK)
            .setTargetFps(java.util.EnumSet.of(CameraConfig.TargetFps.TARGET_FPS_30))
        val all = s.getSupportedCameraConfigs(wanted)
        val biggest = all.maxOfOrNull { it.textureSize.width } ?: return s.cameraConfig
        val sharp = all.filter { it.textureSize.width == biggest }
        return sharp.filter { it.imageSize.width >= 960 }.minByOrNull { it.imageSize.width } ?: sharp.maxByOrNull { it.imageSize.width } ?: s.cameraConfig
    }

    private val install get() = t("Install", "تثبيت") to { askedInstall = false; startAr() }

    private fun askCamera() = requestPermissions(arrayOf(Manifest.permission.CAMERA), 101)

    private fun openSettings() = startActivity(Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.fromParts("package", packageName, null)))

    /** Says why AR cannot run, with a button that helps and always the 3D model as another way on. */
    private fun explain(text: String, vararg ways: Pair<String, () -> Unit>) {
        explaining = true
        status.text = text
        for (p in panels()) p.visibility = View.GONE
        topPanel.visibility = View.VISIBLE
        overlay.target = -1; overlay.comparing = false
        helpPanel.removeAllViews()
        for ((name, action) in ways.toList() + (t("Open 3D model", "افتح النموذج ثلاثي الأبعاد") to ::openViewer)) {
            helpPanel.addView(ui.button(name, action), LinearLayout.LayoutParams(-1, -2).apply { topMargin = ui.dp(4); bottomMargin = ui.dp(4) })
        }
        helpPanel.visibility = View.VISIBLE
    }

    private fun openViewer() = startActivity(Intent(this, MonumentViewerActivity::class.java).putExtras(intent))

    /** The drawing thread must not touch a closed session, and closing takes seconds on some phones. */
    private fun closeSession() {
        val old = session ?: return
        scene.session = null; session = null
        Thread { old.close() }.start()
    }

    override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<String>, results: IntArray) {
        super.onRequestPermissionsResult(requestCode, permissions, results)
        if (requestCode == 101 && results.isNotEmpty()) startAr()
    }

    override fun onPause() {
        resumed = false
        if (ready) {
            (getSystemService(SENSOR_SERVICE) as SensorManager).unregisterListener(this)
            surface.onPause()          // Stops the GL thread before the session is paused.
            scene.session = null
            session?.pause()
        }
        super.onPause()
    }

    override fun onDestroy() {
        if (ready) scene.close()
        closeSession()
        super.onDestroy()
    }

    companion object {
        const val EXTRA_MONUMENT = "monument"
        const val EXTRA_FILES = "files"
        const val EXTRA_ARABIC = "arabic"
        const val EXTRA_TEST = "test"
    }
}

/** 4x multisampling where the GPU offers it. */
internal class SmoothEdges : GLSurfaceView.EGLConfigChooser {
    override fun chooseConfig(egl: javax.microedition.khronos.egl.EGL10, display: javax.microedition.khronos.egl.EGLDisplay): javax.microedition.khronos.egl.EGLConfig {
        // Fine depth first: with 16 bits, distant surfaces close together would flicker.
        for (bits in intArrayOf(24, 16)) for (samples in intArrayOf(4, 2, 0)) {
            val wanted = intArrayOf(0x3024, 8, 0x3023, 8, 0x3022, 8, 0x3021, 8, 0x3025, bits, 0x3040, 0x40,
                0x3032, if (samples > 0) 1 else 0, 0x3031, samples, 0x3038)
            val found = arrayOfNulls<javax.microedition.khronos.egl.EGLConfig>(1); val count = IntArray(1)
            if (egl.eglChooseConfig(display, wanted, found, 1, count) && count[0] > 0) return found[0]!!
        }
        throw IllegalStateException("No OpenGL ES 3 display configuration")
    }
}
