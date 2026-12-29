package com.tourathi.tourathi.ar

import android.content.Context
import android.opengl.GLES30 as gl
import android.opengl.GLSurfaceView
import android.opengl.Matrix
import android.os.SystemClock
import android.util.Log
import com.google.ar.core.Anchor
import com.google.ar.core.Coordinates2d
import com.google.ar.core.Frame
import com.google.ar.core.LightEstimate
import com.google.ar.core.Pose
import com.google.ar.core.Session
import com.google.ar.core.TrackingFailureReason
import com.google.ar.core.TrackingState
import com.google.ar.core.exceptions.NotYetAvailableException
import javax.microedition.khronos.egl.EGLConfig
import javax.microedition.khronos.opengles.GL10
import kotlin.math.abs
import kotlin.math.atan2
import kotlin.math.hypot
import kotlin.math.sqrt

/** What the screen should currently tell the visitor. */
internal data class SceneState(
    val health: Health = Health.SEARCHING,
    val tracking: Boolean = false,
    val problem: TrackingFailureReason = TrackingFailureReason.NONE,
    /** Next sighting to take: a landmark index, landmarks.size for the floor, one more for the second foot, or -1 when done. */
    val nextSighting: Int = 0,
    val measuring: Boolean = false,
    /** The last sighting was not taken because the phone moved. */
    val shaky: Boolean = false,
    /** The last round of marks did not fit the plan and was thrown away. */
    val rejected: Boolean = false,
    /** One mark does not fit the others: only that one is asked for again. */
    val again: Boolean = false,
    /** This spot was not enough, although a building is already showing: the next mark is to be taken from another one. */
    val anotherSpot: Boolean = false,
    val result: RegistrationResult? = null,
    /** Estimated accuracy now, in centimetres: it gets worse with walking. 0 without marks. */
    val withinCentimetres: Int = 0,
    val doubt: Doubt = Doubt.NONE,
    /** A second foot of the building can still be aimed at, to check the height. */
    val canCheckHeight: Boolean = false,
    /** The camera can recognise this monument by itself. */
    val automatic: Boolean = false,
    val recognizerReady: Boolean = true,
    /** Which way to turn to see the monument again. */
    val turn: Turn = Turn.NONE,
    /** Spots recorded by a running site scan, or -1. */
    val scanned: Int = -1,
    /** Good enough to be learned from. */
    val canScan: Boolean = false,
    /** The model is still being read. */
    val loading: Boolean = false,
    val error: Boolean = false,
    /** The visitor stands further to the side than the model was made for. */
    val beside: Boolean = false,
    /** True only when the current world-locked reconstruction is safe to display. */
    val visible: Boolean = false
)

/** Owns the ARCore frame loop: tracking, registration, anchors and drawing. */
internal class ArScene(
    private val context: Context, private val monument: Monument, private val files: PackageFiles,
    private val rotation: () -> Int, private val publish: (SceneState) -> Unit, private val picked: (Part?, Float) -> Unit,
    /** The phone is slow: draw the picture at this share of the screen's size. */
    private val sharpness: (Float) -> Unit
) : GLSurfaceView.Renderer {
    @Volatile var session: Session? = null
    @Volatile var depthSupported = false
    val look = Look()
    /** Fine adjustment by the visitor, in the monument's frame. */
    private var nudge = NONE
    /** World heading of the camera, for the compass sanity check. */
    @Volatile var cameraHeading = Double.NaN
        private set

    /** How sure each part is, once the model has been read. */
    @Volatile var certainty: Map<Part, Certainty> = emptyMap()
        private set

    private val loader = ModelLoader({ LoadedModel.read(context, monument, files) })
    private val tasks = java.util.concurrent.ConcurrentLinkedQueue<() -> Unit>()
    private var background: CameraBackground? = null
    private var mesh: MonumentMesh? = null
    private var depth: DepthMap? = null
    private var recognizer: FacadeRecognizer? = null
    private var width = 1
    private var height = 1

    private val uvArray = FloatArray(8)
    private val uvBuffer = floatBuffer(FloatArray(8))
    private val projection = FloatArray(16)
    private val view = FloatArray(16)
    private val model = FloatArray(16)
    private val modelView = FloatArray(16)
    private val scratch = FloatArray(16)

    /** Sightings are kept relative to an anchor where the visitor stood, so they survive ARCore corrections. */
    private class Round(val stand: Anchor) { val local = ArrayList<Sighting>() }
    private val rounds = ArrayList<Round>()
    private var next = -1
    private var measuring = false
    private var shaky = false
    private var rejectedAt = 0L
    private var rejections = 0
    private val aims = AimKeeper()
    /** Rounds before this one belong to the alignment that is being replaced; they are dropped when the new one is good. */
    private var base = 0
    private var redo = false
    private var anotherSpot = false

    private class Held(var lx: Double, var ly: Double, var lz: Double, val anchor: Anchor)
    private val anchors = ArrayList<Held>()
    private val easing = PlacementEasing()
    private var holding = 0
    private val monitor = AlignmentMonitor()
    private val filter = PlacementFilter(monument.pivot)
    private var placement: Placement? = null
    private var lastCamera: Pose? = null
    private val footsteps = Footsteps()
    private var health = Health.SEARCHING
    private var doubt = Doubt.NONE
    private var interrupted = false
    private var lostSince = 0L

    /** An anchor beside the camera. Answers of the recogniser are given relative to it. */
    private var near: Anchor? = null
    private var nearAt = 0L
    private val formerNear = ArrayDeque<Pair<Anchor, Long>>()
    private var result: RegistrationResult? = null

    private val sightings = ArrayDeque<FacadeRecognizer.Found>()
    private var lastFound: FacadeRecognizer.Found? = null
    /** The camera confirmed the alignment since tracking last recovered. */
    private var verified = false
    private var wasLost = false
    private var picker: Picker? = null
    private var revealSince = 0L
    private var turn = Turn.NONE
    private var turnSince = 0L

    private var lastFrame = 0L
    private val pace = Pace()
    private val detail = DetailByDistance()
    private val lod get() = if (pace.lighter || detail.far) 1 else 0
    private var depthAt = 0L
    private var depthSeen = 0L
    private var statsAt = 0L
    private var statsFrames = 0
    private var beside = false
    private var last = SceneState()
    private var failed = false

    private fun later(task: () -> Unit) { tasks += task }

    fun mark() = later { if (!measuring && next in 0..monument.landmarks.size + 1) { measuring = true; shaky = false; rejectedAt = 0 } }

    fun undo() = later {
        val round = rounds.lastOrNull()
        measuring = false
        if (!redo && next <= monument.landmarks.size && round != null && round.local.isNotEmpty()) {
            round.local.removeAt(round.local.size - 1); next = round.local.size
            if (next == 0) { round.stand.detach(); rounds.removeAt(rounds.size - 1) }
        }
    }

    /** Take the same sightings again from another spot, keeping the earlier ones. */
    fun addViewpoint() = later { if (next < 0) next = 0 }

    /** Mark afresh, because the building has drifted. It stays where it is until the new marks are good. */
    fun remark() = later { if (next < 0) { base = rounds.size; next = 0 } }

    /** Aim at a second foot, to check the height. */
    fun checkHeight() = later { if (next < 0 && canCheckHeight()) next = monument.landmarks.size + 1 }

    /** Ends marking without a result; the building that is already showing stays as it was. */
    fun cancelMarks() = later {
        if (anchors.isEmpty() || next < 0) return@later
        while (rounds.size > base && base > 0) rounds.removeAt(rounds.size - 1).stand.detach()
        rounds.lastOrNull()?.let { if (redo && base == 0 || it.local.size <= monument.landmarks.size) { it.stand.detach(); rounds.removeAt(rounds.size - 1) } }
        next = -1; base = 0; measuring = false; shaky = false; redo = false; anotherSpot = false; rejectedAt = 0
    }

    /** The visitor compared the outline with the stones, and it fits. */
    fun fits() = later { filter.checked(); doubt = Doubt.NONE }

    fun realign() = later { clear() }

    /** One step of the fine adjustment, in the monument's frame. */
    fun adjust(yawDegrees: Double, x: Double, y: Double) = later {
        nudge = Placement((nudge.yaw + Math.toRadians(yawDegrees)).coerceIn(-.09, .09),
            (nudge.x + x).coerceIn(-1.5, 1.5), (nudge.y + y).coerceIn(-1.5, 1.5), nudge.z)
    }

    /** The screen was off or another app was in front. The alignment is kept: ARCore usually finds its place again. */
    fun resumed() = later {
        monitor.resumed(); footsteps.reset(); aims.clear()
        lastCamera = null; lastFrame = 0; measuring = false
        wasLost = true; interrupted = anchors.isNotEmpty()
        recognizer?.forget()
    }

    /** A second foot is of use only for marks, and an adjusted height is already the visitor's own judgement. */
    private fun canCheckHeight() = monument.secondFloorLandmark >= 0 && result != null && anchors.isNotEmpty() && nudge.y == 0.0 &&
        rounds.isNotEmpty() && rounds.none { r -> r.local.any { it.floor && it.landmark == monument.secondFloorLandmark } }

    /** Raises the building from the ground again. */
    fun rebuild() = later { revealSince = 0 }

    /** A tap, as shares of the picture's width and height. */
    fun tap(x: Float, y: Float) = later { pick(x, y) }

    fun startScan() = later { settleNudge(); recognizer?.startScan() }
    fun finishScan(done: (Boolean) -> Unit) = later { recognizer?.finishScan(done) }
    fun deleteScan() = later { recognizer?.deleteScan() }

    /** Starts reading the model before the camera is ready. */
    fun load() = loader.need()

    @Volatile private var closed = false
    fun close() { closed = true; recognizer?.close() }

    private fun clear() {
        beside = false
        rounds.forEach { it.stand.detach() }; rounds.clear()
        anchors.forEach { it.anchor.detach() }; anchors.clear()
        next = -1; measuring = false; shaky = false; rejectedAt = 0; rejections = 0; result = null
        base = 0; redo = false; anotherSpot = false; doubt = Doubt.NONE; interrupted = false; lostSince = 0
        easing.reset(); monitor.reset()
        sightings.clear(); lastFound = null; verified = false; wasLost = false
        placement = null; revealSince = 0; look.focus = null
        recognizer?.forget()
        nudge = NONE
    }

    override fun onSurfaceCreated(unused: GL10?, config: EGLConfig?) {
        gl.glClearColor(0f, 0f, 0f, 1f)
        // Whatever was in the graphics memory before is gone.
        mesh = null; depthAt = 0
        try {
            background = CameraBackground()
            depth = DepthMap()
            failed = false
            loader.need()
        } catch (e: Exception) {
            Log.e(TAG, "AR scene could not start", e)
            failed = true
        }
    }

    /** Copies the model to the graphics memory once it has been read. */
    private fun receive() {
        if (mesh != null) return
        if (loader.failed) { failed = true; return }
        val loaded = loader.take() ?: return
        try {
            mesh = MonumentMesh(context, loaded)
            certainty = loaded.certainty
            if (monument.parts.isNotEmpty()) picker = Picker(loaded.glb.lods.last())
            if (recognizer == null && !closed) recognizer = FacadeRecognizer(loaded.landmarks, scanFile(context, monument.id), monument.pivot)
        } catch (e: Exception) {
            Log.e(TAG, "Model could not be drawn", e)
            failed = true
        }
    }

    override fun onSurfaceChanged(unused: GL10?, w: Int, h: Int) {
        width = w; height = h
        gl.glViewport(0, 0, w, h)
    }

    private fun wipe() = gl.glClear(gl.GL_COLOR_BUFFER_BIT or gl.GL_DEPTH_BUFFER_BIT)

    override fun onDrawFrame(unused: GL10?) {
        val s = session ?: return wipe()
        receive()
        if (failed) { wipe(); return emit(SceneState(error = true)) }
        try { frame(s) } catch (e: Exception) { wipe(); Log.w(TAG, "Frame skipped", e) }
    }

    private fun frame(s: Session) {
        val camera = background ?: return wipe()
        s.setCameraTextureName(camera.texture)
        s.setDisplayGeometry(rotation(), width, height)
        val frame = s.update()
        if (frame.timestamp == 0L) return wipe()
        val now = SystemClock.elapsedRealtime()
        val dt = if (lastFrame == 0L) 0.033 else (now - lastFrame) / 1000.0
        lastFrame = now
        frame.transformCoordinates2d(Coordinates2d.OPENGL_NORMALIZED_DEVICE_COORDINATES,
            floatArrayOf(-1f, -1f, 1f, -1f, -1f, 1f, 1f, 1f), Coordinates2d.TEXTURE_NORMALIZED, uvArray)
        uvBuffer.position(0); uvBuffer.put(uvArray); uvBuffer.position(0)

        // Everything is worked out first, so that the shadow map is ready before the picture is begun.
        val visible = try { follow(s, frame, now, dt) } catch (e: Exception) { Log.w(TAG, "Monument skipped", e); false }
        if (visible) mesh?.prepareShadows(lod, look, width, height)
        wipe()
        camera.draw(uvBuffer)
        if (visible) mesh?.draw(lod, modelView, projection, model, look, width, height, depth)
    }

    /** Brings the monument's place up to date. True when it is to be drawn. */
    private fun follow(s: Session, frame: Frame, now: Long, dt: Double): Boolean {
        while (true) (tasks.poll() ?: break)()
        val tracking = frame.camera.trackingState == TrackingState.TRACKING
        val good = anchors.filter { it.anchor.trackingState == TrackingState.TRACKING }
        val stopped = anchors.count { it.anchor.trackingState == TrackingState.STOPPED }
        val fused = if (tracking) AnchorFusion.fit(good.map {
            val p = it.anchor.pose
            AnchorFusion.Point(it.lx, it.ly, it.lz, p.tx().toDouble(), p.ty().toDouble(), p.tz().toDouble())
        }) else null
        val before = placement
        placement = fused?.placement
        // An anchor that ARCore lost or found again changes the average a little.
        if (before != null && fused != null && good.size != holding) easing.corrected(before, fused.placement)
        holding = good.size
        if (tracking) {
            frame.camera.getViewMatrix(view, 0)
            cameraHeading = Math.toDegrees(atan2(-view[2].toDouble(), view[10].toDouble()))
            val here = frame.camera.pose
            filter.walked(footsteps.at(here.tx().toDouble(), here.ty().toDouble(), here.tz().toDouble()))
            lastCamera = here
            keepNear(s, here, now)
            readLight(frame)
            if (wasLost) recovered(now)
            // Consumer sessions never enter manual registration. Site teams create reference maps separately.
            recognize(s, frame, now)
        } else {
            if (!wasLost || lostSince == 0L) lostSince = now
            wasLost = true; lastCamera = null
            footsteps.reset(); aims.clear(); measuring = false
        }

        var ready = false
        placement?.let { easing.step(it, dt).then(nudge).toMatrix(model); ready = true }
        health = monitor.update(now, anchors.isNotEmpty(), tracking, good.size, stopped, anchors.size, fused?.spreadMetres ?: 0.0)
        val known = recognizer?.knowsMonument == true
        // ARCore has given these anchors up for good. The camera can find the monument by itself, so there is no need to ask for a tap.
        if (health == Health.REALIGN && known) { clear(); health = Health.SEARCHING; ready = false }
        val marked = result?.withinMetres ?: .15
        val within = Accuracy.within(marked, filter.driftMetres)
        if (doubt == Doubt.NONE && anchors.isNotEmpty() && Accuracy.doubtful(marked, within)) doubt = Doubt.WALKED
        val candidate = AutoWalkPolicy.canShow(tracking, ready, verified, health == Health.ALIGNED,
            doubt == Doubt.NONE, known)
        // Evaluate viewpoint restrictions even when a front-only reconstruction is hidden.
        if (candidate) compose(frame) else beside = false
        val visible = candidate && !beside
        look.comparing = false
        if (visible) { reveal(now); findTurn(now) } else { turn = Turn.NONE; turnSince = 0 }

        measurePace(now, dt)
        val scanning = recognizer?.scanned ?: -1
        // A scan learned from a drifted building would repeat the error for ever.
        val strong = filter.sdMetres < .3 && doubt == Doubt.NONE && (monument.tracking == Monument.Tracking.COLUMNS || verified)
        // While marking, the notice stays until the next mark. Over a building that is showing, it goes by itself.
        val rejected = rejectedAt != 0L && (next >= 0 || now - rejectedAt < 9000)
        emit(SceneState(health, tracking, frame.camera.trackingFailureReason, next, measuring, shaky, rejected, redo, anotherSpot, result,
            if (result == null) 0 else Accuracy.centimetres(within), doubt, canCheckHeight(), known,
            recognizer?.ready ?: (mesh == null), turn, scanning, strong && health == Health.ALIGNED && scanning < 0, mesh == null,
            beside = beside && placement != null, visible = visible))
        return visible
    }

    /** Tracking is back. ARCore may have found its place slightly beside the old one. */
    private fun recovered(now: Long) {
        val seconds = if (lostSince == 0L) 0.0 else (now - lostSince) / 1000.0
        wasLost = false; lostSince = 0; verified = false
        easing.reset()
        if (anchors.isNotEmpty()) {
            // How long a phone call lasted is not known here, and it does not matter: the phone was somewhere else.
            filter.disturbed(if (interrupted) 60.0 else seconds)
            val marked = result?.withinMetres ?: .15
            if (interrupted || seconds > 45 || Accuracy.doubtful(marked, Accuracy.within(marked, filter.driftMetres))) doubt = Doubt.INTERRUPTED
        }
        interrupted = false
    }

    /** Keeps an anchor within 8 m of the camera. The former one stays for answers that are still on their way. */
    private fun keepNear(s: Session, here: Pose, now: Long) {
        while (formerNear.isNotEmpty() && now - formerNear.first().second > 15_000) formerNear.removeFirst().first.detach()
        val held = near
        if (held != null && held.trackingState == TrackingState.TRACKING) {
            val p = held.pose
            if (hypot(hypot(here.tx() - p.tx(), here.ty() - p.ty()), here.tz() - p.tz()) < 8) return
        }
        if (now - nearAt < 1000) return
        nearAt = now
        held?.let { formerNear.addLast(it to now) }
        near = s.createAnchor(Pose.makeTranslation(here.tx(), here.ty(), here.tz()))
    }

    /** The building rises from the ground when it first appears. */
    private fun reveal(now: Long) {
        val m = mesh ?: return
        // The building rises only after the visitor has seen that the marks are right.
        if (doubt == Doubt.MARKED) { revealSince = 0; return }
        if (revealSince == 0L) revealSince = now
        val t = (now - revealSince) / REVEAL_MS
        look.reveal = if (t >= 1) 1000f else m.min[1] + (m.max[1] - m.min[1] + .6f) * (t * t * (3 - 2 * t))
    }

    private fun findTurn(now: Long) {
        Matrix.multiplyMM(scratch, 0, projection, 0, modelView, 0)
        val top = mesh?.max?.get(1)?.toDouble() ?: 0.0
        val clip = monument.anchorPoints.flatMap { p -> listOf(p[1], top) .map { y ->
            fun row(r: Int) = scratch[r] * p[0].toFloat() + scratch[4 + r] * y.toFloat() + scratch[8 + r] * p[2].toFloat() + scratch[12 + r]
            floatArrayOf(row(0), row(1), row(3))
        } }
        val wanted = OffScreen.turn(clip)
        if (wanted == Turn.NONE) { turn = wanted; turnSince = 0 }
        else { if (turnSince == 0L) turnSince = now; if (now - turnSince > 1200) turn = wanted }
    }

    private fun pick(x: Float, y: Float) {
        val p = placement?.then(nudge) ?: return picked(null, 0f)
        if (!look.drawnSplit.let { x < it } || look.drawnOpacity < .05f || lastCamera == null) return picked(null, 0f)
        Matrix.multiplyMM(modelView, 0, projection, 0, view, 0)
        if (!Matrix.invertM(scratch, 0, modelView, 0)) return picked(null, 0f)
        val far = FloatArray(4)
        Matrix.multiplyMV(far, 0, scratch, 0, floatArrayOf(2 * x - 1, 1 - 2 * y, 1f, 1f), 0)
        val c = lastCamera!!
        val from = p.localOf(c.tx().toDouble(), c.ty().toDouble(), c.tz().toDouble())
        val to = p.localOf((far[0] / far[3]).toDouble(), (far[1] / far[3]).toDouble(), (far[2] / far[3]).toDouble())
        val d = DoubleArray(3) { to[it] - from[it] }; val n = sqrt(d.sumOf { it * it })
        val hit = picker?.pick(FloatArray(3) { from[it].toFloat() }, FloatArray(3) { (d[it] / n).toFloat() }, look.drawnEvidence)
        val part = hit?.let { h -> monument.parts.firstOrNull { it.holds(h) } }
        look.focus = part
        picked(part, hit?.evidence ?: 0f)
    }

    /** Matrices, light and level of detail for this frame. */
    private fun compose(frame: Frame) {
        frame.camera.getProjectionMatrix(projection, 0, .3f, 300f)
        Matrix.multiplyMM(modelView, 0, view, 0, model, 0)
        placeLight()
        updateDepth(frame)
        look.groundShadow = true
        val eye = frame.camera.pose
        mesh?.building?.let { (low, high) ->
            placement?.localOf(eye.tx().toDouble(), eye.ty().toDouble(), eye.tz().toDouble())?.let {
                detail.update(DetailByDistance.toBox(it, low, high))
                beside = isBeside(it, monument.pivot, monument.maxSideDegrees, beside)
            }
        }
    }

    /** Puts the monument somewhere: anchors are spread over it and hold it in the real world. */
    private fun place(s: Session, p: Placement, sdMetres: Double, sdDegrees: Double) {
        anchors.forEach { it.anchor.detach() }; anchors.clear()
        val turn = Pose.makeRotation(0f, kotlin.math.sin(p.yaw / 2).toFloat(), 0f, kotlin.math.cos(p.yaw / 2).toFloat())
        for (m in monument.anchorPoints) {
            val at = Pose.makeTranslation(p.worldX(m[0], m[2]).toFloat(), (p.y + m[1]).toFloat(), p.worldZ(m[0], m[2]).toFloat())
            anchors += Held(m[0], m[1], m[2], s.createAnchor(at.compose(turn)))
        }
        // The new position is a fresh measurement; an adjustment of the old one no longer applies.
        nudge = NONE
        filter.start(sdMetres, sdDegrees)
        monitor.reset(); easing.reset(); doubt = Doubt.NONE
        placement = p; holding = anchors.size
    }

    /** The anchors stay where they are; what changes is which point of the building each one holds. */
    private fun hold(p: Placement) {
        for (a in anchors) {
            val at = a.anchor.pose
            val l = p.localOf(at.tx().toDouble(), at.ty().toDouble(), at.tz().toDouble())
            a.lx = l[0]; a.ly = l[1]; a.lz = l[2]
        }
        placement?.let { easing.corrected(it, p) }
        placement = p
    }

    /** Makes the visitor's fine adjustment permanent, so a scan learned from it is not adjusted twice. */
    private fun settleNudge() {
        val p = placement ?: return
        hold(p.then(nudge))
        nudge = NONE
        easing.reset()
    }

    // --- Guided registration -------------------------------------------------------------------

    /** Uses the direction through the centre mark, averaged over the moment before the tap, to steady the visitor's hand. */
    private fun measure(s: Session, frame: Frame) {
        if (next < 0) return aims.clear()
        frame.camera.getProjectionMatrix(projection, 0, .3f, 300f)
        Matrix.multiplyMM(modelView, 0, projection, 0, view, 0)
        if (!Matrix.invertM(scratch, 0, modelView, 0)) return
        val far = FloatArray(4)
        Matrix.multiplyMV(far, 0, scratch, 0, floatArrayOf(0f, 0f, 1f, 1f), 0)
        val o = frame.camera.pose
        val d = floatArrayOf(far[0] / far[3] - o.tx(), far[1] / far[3] - o.ty(), far[2] / far[3] - o.tz())
        val length = sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2])
        aims.add(frame.timestamp, floatArrayOf(o.tx(), o.ty(), o.tz()), FloatArray(3) { d[it] / length })
        if (!measuring) return
        val taken = aims.take() ?: return
        measuring = false
        shaky = !taken.steady
        if (shaky) return

        val from = taken.origin
        val fresh = next == 0 && !redo
        val round = if (fresh) Round(s.createAnchor(Pose.makeTranslation(from[0], from[1], from[2]))).also { rounds += it }
        else rounds.last()
        val toLocal = round.stand.pose.inverse()
        val origin = toLocal.transformPoint(from)
        val aim = toLocal.rotateVector(taken.direction)
        val marks = monument.landmarks.size
        val sighting = Sighting(if (next < marks) next else if (next == marks) monument.floorLandmark else monument.secondFloorLandmark, next >= marks,
            origin[0].toDouble(), origin[1].toDouble(), origin[2].toDouble(),
            aim[0].toDouble(), aim[1].toDouble(), aim[2].toDouble())
        when {
            redo -> { round.local[next] = sighting; finishRound(s) }
            next > marks -> { round.local += sighting; finishHeight() }
            else -> { round.local += sighting; next++; if (next > marks) finishRound(s) }
        }
    }

    private fun solve(): RegistrationResult? = Registration.solve(monument.landmarks, rounds.drop(base).flatMap { round ->
        val p = round.stand.pose
        round.local.map {
            val o = p.transformPoint(floatArrayOf(it.ox.toFloat(), it.oy.toFloat(), it.oz.toFloat()))
            val d = p.rotateVector(floatArrayOf(it.dx.toFloat(), it.dy.toFloat(), it.dz.toFloat()))
            it.copy(ox = o[0].toDouble(), oy = o[1].toDouble(), oz = o[2].toDouble(),
                dx = d[0].toDouble(), dy = d[1].toDouble(), dz = d[2].toDouble())
        }
    }).also { Log.i(TAG, "Registration from ${rounds.size - base} viewpoint(s): $it") }

    private fun finishRound(s: Session) {
        val repeated = redo
        next = -1; redo = false; anotherSpot = false
        val solved = solve()
        if (solved == null || solved.rmsDegrees > Registration.MAX_RMS_DEGREES) return refuse(solved, repeated)
        rejections = 0
        // A weak but consistent result is not shown: the visitor is asked for one more viewpoint.
        if (solved.fit == Fit.POOR) {
            if (anchors.isEmpty()) result = solved
            else if (base > 0) { next = 0; anotherSpot = true }
            return
        }
        repeat(base) { rounds.removeAt(0).stand.detach() }
        base = 0
        result = solved
        place(s, solved.placement, solved.positionSdMetres, solved.yawSdDegrees)
        doubt = if (solved.heightGap > Registration.MAX_HEIGHT_GAP) Doubt.HEIGHT else Doubt.MARKED
    }

    /** The marks contradict the plan or each other. */
    private fun refuse(solved: RegistrationResult?, repeated: Boolean) {
        val used = rounds.size - base
        // From two spots the wrong mark can be told: only that one is asked for again, if the visitor still stands where it was taken.
        if (solved != null && used > 1 && !repeated && solved.rmsDegrees <= .8) {
            var i = solved.worst; var round = base
            while (i >= rounds[round].local.size) { i -= rounds[round].local.size; round++ }
            if (round == rounds.size - 1) { redo = true; next = i; return }
        }
        rounds.removeAt(rounds.size - 1).stand.detach()
        // Refused twice: then the earlier marks may be the wrong ones, and nothing would ever fit them.
        if (++rejections >= 2) { while (rounds.size > base) rounds.removeAt(rounds.size - 1).stand.detach(); rejections = 0 }
        rejectedAt = SystemClock.elapsedRealtime()
        // An alignment that is already showing stays as it was.
        if (anchors.isEmpty()) { result = solved?.copy(fit = Fit.POOR); next = 0 } else if (base > 0) next = 0
    }

    /** The second foot changes only the height; everything else, also what the camera has corrected since, stays. */
    private fun finishHeight() {
        next = -1
        val old = result ?: return; val held = placement ?: return
        val solved = solve() ?: return
        hold(held.copy(y = held.y + solved.placement.y - old.placement.y))
        result = solved
        doubt = if (solved.heightGap > Registration.MAX_HEIGHT_GAP) Doubt.HEIGHT else doubt
        Log.i(TAG, "Second foot: heights differ by %.2f m".format(solved.heightGap))
    }

    // --- Automatic recognition -----------------------------------------------------------------

    private fun recognize(s: Session, frame: Frame, now: Long) {
        val r = recognizer ?: return
        r.submit(frame, now, if (anchors.isEmpty() || !verified) 350 else 2500, placement?.then(nudge), near ?: return)
        val found = r.latest ?: return
        if (found === lastFound) return
        lastFound = found
        val fix = here(found) ?: return
        // The camera measures where the building really is, so the visitor's adjustment is made part of it first.
        if (placement != null && nudge != NONE) settleNudge()
        val held = placement
        if (held != null) {
            val (better, outcome) = filter.update(now, held, fix)
            if (outcome == PlacementFilter.Outcome.IGNORED) return
            hold(better)
            verified = true
            if (doubt != Doubt.HEIGHT) doubt = Doubt.NONE
            Log.i(TAG, "Recognised: ${fix.matches} matches, $outcome, now +-%.2f m, %.2f deg".format(filter.sdMetres, filter.sdDegrees))
            return
        }
        // Anchors that were lost for a while are kept, because they may come back, but the camera may also replace them.
        if (anchors.isNotEmpty() && health != Health.REALIGN) return
        sightings.addLast(found)
        while (sightings.size > 1 && now - sightings.first().time > 9000) sightings.removeFirst()
        val agreeing = sightings.mapNotNull { if (it === found) fix else here(it) }.filter { agree(it, fix) }
        if (agreeing.size < 2) return
        if (anchors.isNotEmpty()) { rounds.forEach { it.stand.detach() }; rounds.clear(); base = 0; result = null }
        place(s, fix.placement, fix.sdMetres, fix.sdDegrees)
        // Blend the earlier ones in, so the first picture shown is already an average.
        for (other in agreeing) if (other !== fix) placement = filter.update(now, placement!!, other).first
        place(s, placement!!, filter.sdMetres.coerceAtLeast(.05), filter.sdDegrees.coerceAtLeast(.1))
        sightings.clear(); next = -1; measuring = false; redo = false; anotherSpot = false; verified = true
        Log.i(TAG, "Placed by recognition: ${fix.matches} matches, ${"%.3f".format(fix.errorDegrees)} deg")
    }

    /** Where that answer puts the monument in the world as ARCore counts it now. */
    private fun here(found: FacadeRecognizer.Found): Fix? {
        if (found.near.trackingState != TrackingState.TRACKING) return null
        val placed = found.fix.copy(placement = found.near.pose.upright().then(found.fix.placement))
        // A map learned on this phone carries the error of the alignment it was learned from.
        return if (found.learned) placed.copy(sdMetres = hypot(placed.sdMetres, .15), sdDegrees = hypot(placed.sdDegrees, .4)) else placed
    }

    private fun agree(a: Fix, b: Fix): Boolean {
        val v = monument.pivot
        val away = hypot(hypot(a.placement.worldX(v[0], v[2]) - b.placement.worldX(v[0], v[2]), a.placement.y - b.placement.y),
            a.placement.worldZ(v[0], v[2]) - b.placement.worldZ(v[0], v[2]))
        return away < .5 + 2 * (a.sdMetres + b.sdMetres) && abs(Math.toDegrees(wrapAngle(a.placement.yaw - b.placement.yaw))) < 1.5 + 2 * (a.sdDegrees + b.sdDegrees)
    }

    // --- Realism -------------------------------------------------------------------------------

    private var hdrDirection: FloatArray? = null

    private fun readLight(frame: Frame) {
        val estimate = frame.lightEstimate
        if (estimate.state != LightEstimate.State.VALID) return
        look.light.update(estimate.environmentalHdrMainLightIntensity, estimate.environmentalHdrAmbientSphericalHarmonics)
        hdrDirection = estimate.environmentalHdrMainLightDirection
    }

    /** The bearing of the facade is known, so the real sun can be placed around it. */
    private var sunInModel: FloatArray? = null
    private var sunAt = 0L

    /** The almanac gives the sun's direction exactly; the camera's guess is used only without it. */
    private fun placeLight() {
        // The sun moves about 15 degrees in an hour.
        val now = SystemClock.elapsedRealtime()
        if (sunAt == 0L || now - sunAt > 600_000) {
            sunAt = now
            sunInModel = Sun.inModelFrame(System.currentTimeMillis(), monument.latitude, monument.longitude, monument.facing)
        }
        val local = sunInModel
        if (local != null) {
            local.copyInto(look.sunLocal)
            for (i in 0..2) look.sun[i] = model[i] * local[0] + model[4 + i] * local[1] + model[8 + i] * local[2]
        } else hdrDirection?.let { d ->
            for (i in 0..2) { look.sun[i] = d[i]; look.sunLocal[i] = model[i * 4] * d[0] + model[i * 4 + 1] * d[1] + model[i * 4 + 2] * d[2] }
        }
    }

    private fun updateDepth(frame: Frame) {
        val map = depth ?: return
        if (!depthSupported) return
        try {
            frame.acquireDepthImage16Bits().use { image ->
                depthSeen = image.timestamp
                if (image.timestamp == depthAt && map.valid) return@use
                depthAt = image.timestamp
                val plane = image.planes[0]
                map.bind(image.width, image.height)
                gl.glPixelStorei(gl.GL_UNPACK_ALIGNMENT, 1)
                gl.glPixelStorei(gl.GL_UNPACK_ROW_LENGTH, plane.rowStride / 2)
                gl.glTexSubImage2D(gl.GL_TEXTURE_2D, 0, 0, 0, image.width, image.height, gl.GL_RG, gl.GL_UNSIGNED_BYTE, plane.buffer)
                gl.glPixelStorei(gl.GL_UNPACK_ROW_LENGTH, 0)
                gl.glPixelStorei(gl.GL_UNPACK_ALIGNMENT, 4)
            }
            for (i in 0..1) {
                map.origin[i] = uvArray[i]
                map.x[i] = uvArray[2 + i] - uvArray[i]
                map.y[i] = uvArray[4 + i] - uvArray[i]
            }
            map.valid = true
        } catch (_: NotYetAvailableException) { }
        // An old depth image would hide the building behind people who have left.
        if (abs(frame.timestamp - depthSeen) > 250_000_000L) map.valid = false
    }

    /** Drops to a lower resolution, then to the lighter model, when the phone cannot keep up. */
    private fun measurePace(now: Long, dt: Double) {
        if (pace.update(now, dt)) {
            Log.i(TAG, "Slow phone: sharpness ${pace.sharpness}, lighter model ${pace.lighter}")
            sharpness(pace.sharpness)
        }
        statsFrames++
        if (now - statsAt > 5000) {
            if (statsAt != 0L) Log.i(TAG, "fps=%.1f lod=%d anchors=%d".format(statsFrames * 1000.0 / (now - statsAt), lod, anchors.size))
            statsAt = now; statsFrames = 0
        }
    }

    private fun emit(state: SceneState) { if (state != last) { last = state; publish(state) } }

    companion object {
        const val TAG = "TouRathiAR"
        private val NONE = Placement(0.0, 0.0, 0.0, 0.0)
        private const val REVEAL_MS = 2800f
        fun scanFile(context: Context, id: String) = java.io.File(context.filesDir, "ar_scans/$id.json")
    }
}
