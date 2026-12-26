package com.tourathi.tourathi

import android.Manifest
import android.app.Activity
import android.content.pm.PackageManager
import android.graphics.BitmapFactory
import android.opengl.GLES11Ext
import android.opengl.GLES20
import android.opengl.GLSurfaceView
import android.opengl.GLUtils
import android.opengl.Matrix
import android.os.Bundle
import android.view.Gravity
import android.view.MotionEvent
import android.view.View
import android.view.WindowManager
import android.widget.Button
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.SeekBar
import android.widget.TextView
import com.google.ar.core.Anchor
import com.google.ar.core.ArCoreApk
import com.google.ar.core.Coordinates2d
import com.google.ar.core.Plane
import com.google.ar.core.Pose
import com.google.ar.core.Session
import com.google.ar.core.TrackingState
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.nio.FloatBuffer
import javax.microedition.khronos.egl.EGLConfig
import javax.microedition.khronos.opengles.GL10

/** Android-only, local ARCore placement test. The picture is illustrative, not a 3D model. */
class PetraArActivity : Activity() {
    private lateinit var surface: GLSurfaceView
    private lateinit var renderer: PetraRenderer
    private lateinit var status: TextView
    private var session: Session? = null
    private var resumed = false
    private var askedInstall = false
    private var askedCamera = false
    private val arabic get() = intent.getBooleanExtra("arabic", false)
    private fun t(en: String, ar: String) = if (arabic) ar else en
    private fun dp(n: Int) = (n * resources.displayMetrics.density).toInt()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        val root = FrameLayout(this)
        renderer = PetraRenderer(this) { message ->
            runOnUiThread { status.text = message }
        }
        surface = GLSurfaceView(this).apply {
            setEGLContextClientVersion(2)
            preserveEGLContextOnPause = true
            setRenderer(renderer)
            renderMode = GLSurfaceView.RENDERMODE_CONTINUOUSLY
            setOnTouchListener { _, event ->
                if (event.action == MotionEvent.ACTION_UP) {
                    renderer.tap(event.x, event.y)
                    performClick()
                }
                true
            }
        }
        root.addView(surface, FrameLayout.LayoutParams(-1, -1))
        val top = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(16), dp(14), dp(16), dp(12))
            setBackgroundColor(0xDF15392D.toInt())
        }
        val header = LinearLayout(this).apply { gravity = Gravity.CENTER_VERTICAL }
        header.addView(TextView(this).apply {
            text = t("PETRA · AR LAB", "البتراء · مختبر الواقع المعزز")
            textSize = 19f
            setTextColor(0xFFF3CF87.toInt())
        }, LinearLayout.LayoutParams(0, -2, 1f))
        header.addView(Button(this).apply {
            text = t("Exit", "خروج")
            setOnClickListener { finish() }
        })
        top.addView(header)
        status = TextView(this).apply {
            text = t("Starting camera…", "جارٍ تشغيل الكاميرا…")
            setTextColor(0xFFFFFFFF.toInt())
            textSize = 14f
        }
        top.addView(status)
        root.addView(top, FrameLayout.LayoutParams(-1, -2, Gravity.TOP))
        val bottom = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(18), dp(12), dp(18), dp(20))
            setBackgroundColor(0xDF15392D.toInt())
        }
        bottom.addView(TextView(this).apply {
            text = t("Reconstruction opacity · illustrative preview", "شفافية التصور التاريخي · معاينة توضيحية")
            setTextColor(0xFFFFFFFF.toInt())
        })
        bottom.addView(SeekBar(this).apply {
            progress = 85
            setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
                override fun onProgressChanged(bar: SeekBar?, value: Int, fromUser: Boolean) {
                    renderer.opacity = value / 100f
                }
                override fun onStartTrackingTouch(bar: SeekBar?) {}
                override fun onStopTrackingTouch(bar: SeekBar?) {}
            })
        })
        bottom.addView(Button(this).apply {
            text = t("Reset placement", "إعادة تحديد الموضع")
            setOnClickListener { renderer.reset() }
        })
        root.addView(bottom, FrameLayout.LayoutParams(-1, -2, Gravity.BOTTOM))
        setContentView(root)
    }

    override fun onResume() {
        super.onResume()
        resumed = true
        startAr()
    }

    private fun startAr() {
        if (!resumed) return
        if (checkSelfPermission(Manifest.permission.CAMERA) != PackageManager.PERMISSION_GRANTED) {
            // Closing the dialog resumes this activity, so ask only once.
            if (!askedCamera) {
                askedCamera = true
                requestPermissions(arrayOf(Manifest.permission.CAMERA), 101)
            } else {
                showCameraRequired()
            }
            return
        }
        try {
            if (session == null) {
                val install = ArCoreApk.getInstance().requestInstall(this, !askedInstall)
                if (install == ArCoreApk.InstallStatus.INSTALL_REQUESTED) {
                    askedInstall = true
                    return
                }
                session = Session(this)
            }
            session!!.resume()
            renderer.session = session
            surface.onResume()
        } catch (e: Exception) {
            status.text = t("AR unavailable. Check device support and Google Play Services for AR.",
                "الواقع المعزز غير متاح. تحقق من دعم الجهاز وخدمات Google للواقع المعزز.")
        }
    }

    override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<String>, results: IntArray) {
        super.onRequestPermissionsResult(requestCode, permissions, results)
        if (requestCode == 101) {
            if (results.firstOrNull() == PackageManager.PERMISSION_GRANTED) startAr()
            else showCameraRequired()
        }
    }

    private fun showCameraRequired() {
        status.text = t("Camera permission is required. Exit and enable it in Settings.",
            "إذن الكاميرا مطلوب. اخرج وفعّله من الإعدادات.")
    }

    override fun onPause() {
        resumed = false
        surface.onPause()
        renderer.session = null
        session?.pause()
        super.onPause()
    }

    override fun onDestroy() {
        session?.close()
        session = null
        super.onDestroy()
    }
}

private fun floats(vararg values: Float): FloatBuffer =
    ByteBuffer.allocateDirect(values.size * 4).order(ByteOrder.nativeOrder()).asFloatBuffer()
        .apply { put(values); position(0) }

private class PetraRenderer(
    private val activity: PetraArActivity,
    private val report: (String) -> Unit
) : GLSurfaceView.Renderer {
    @Volatile var session: Session? = null
    @Volatile var opacity = .85f
    @Volatile private var pendingTap: Pair<Float, Float>? = null
    @Volatile private var clearAnchor = false
    private var anchor: Anchor? = null
    private var cameraTexture = 0
    private var imageTexture = 0
    private var cameraProgram = 0
    private var imageProgram = 0
    private var width = 1
    private var height = 1
    private var ratio = 1f
    private lateinit var quad: FloatBuffer
    private var lastStatus = ""
    private val screen = floats(-1f, -1f, 1f, -1f, -1f, 1f, 1f, 1f)
    private val uv = floats(0f, 0f, 1f, 0f, 0f, 1f, 1f, 1f)
    private val uvArray = FloatArray(8)
    private val imageUv = floats(0f, 1f, 1f, 1f, 0f, 0f, 1f, 0f)
    private val projection = FloatArray(16)
    private val view = FloatArray(16)
    private val model = FloatArray(16)
    private val mv = FloatArray(16)
    private val mvp = FloatArray(16)

    fun tap(x: Float, y: Float) { pendingTap = x to y }
    fun reset() { clearAnchor = true }
    private fun message(en: String, ar: String) {
        val text = if (activity.intent.getBooleanExtra("arabic", false)) ar else en
        if (text != lastStatus) { lastStatus = text; report(text) }
    }

    override fun onSurfaceCreated(gl: GL10?, config: EGLConfig?) {
        GLES20.glClearColor(0f, 0f, 0f, 1f)
        val textures = IntArray(2)
        GLES20.glGenTextures(2, textures, 0)
        cameraTexture = textures[0]
        GLES20.glBindTexture(GLES11Ext.GL_TEXTURE_EXTERNAL_OES, cameraTexture)
        textureParams(GLES11Ext.GL_TEXTURE_EXTERNAL_OES)
        imageTexture = textures[1]
        GLES20.glBindTexture(GLES20.GL_TEXTURE_2D, imageTexture)
        textureParams(GLES20.GL_TEXTURE_2D)
        activity.assets.open("petra_reconstruction.webp").use { stream ->
            val bitmap = BitmapFactory.decodeStream(stream)
            ratio = bitmap.width.toFloat() / bitmap.height
            val halfWidth = .75f
            val halfHeight = halfWidth / ratio
            quad = floats(-halfWidth, -halfHeight, 0f, halfWidth, -halfHeight, 0f,
                -halfWidth, halfHeight, 0f, halfWidth, halfHeight, 0f)
            GLUtils.texImage2D(GLES20.GL_TEXTURE_2D, 0, bitmap, 0)
            bitmap.recycle()
        }
        cameraProgram = program(
            "attribute vec2 p; attribute vec2 uv; varying vec2 v; void main(){gl_Position=vec4(p,0.0,1.0);v=uv;}",
            "#extension GL_OES_EGL_image_external : require\nprecision mediump float; uniform samplerExternalOES tex; varying vec2 v; void main(){gl_FragColor=texture2D(tex,v);}"
        )
        imageProgram = program(
            "attribute vec3 p; attribute vec2 uv; uniform mat4 mvp; varying vec2 v; void main(){gl_Position=mvp*vec4(p,1.0);v=uv;}",
            "precision mediump float; uniform sampler2D tex; uniform float opacity; varying vec2 v; void main(){float e=min(min(v.x,1.0-v.x),min(v.y,1.0-v.y));gl_FragColor=vec4(texture2D(tex,v).rgb,opacity*smoothstep(0.0,0.035,e));}"
        )
    }

    private fun textureParams(target: Int) {
        GLES20.glTexParameteri(target, GLES20.GL_TEXTURE_MIN_FILTER, GLES20.GL_LINEAR)
        GLES20.glTexParameteri(target, GLES20.GL_TEXTURE_MAG_FILTER, GLES20.GL_LINEAR)
        GLES20.glTexParameteri(target, GLES20.GL_TEXTURE_WRAP_S, GLES20.GL_CLAMP_TO_EDGE)
        GLES20.glTexParameteri(target, GLES20.GL_TEXTURE_WRAP_T, GLES20.GL_CLAMP_TO_EDGE)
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
    private fun attribute(program: Int, name: String, size: Int, data: FloatBuffer): Int {
        val id = GLES20.glGetAttribLocation(program, name)
        data.position(0)
        GLES20.glEnableVertexAttribArray(id)
        GLES20.glVertexAttribPointer(id, size, GLES20.GL_FLOAT, false, 0, data)
        return id
    }
    override fun onDrawFrame(gl: GL10?) {
        GLES20.glClear(GLES20.GL_COLOR_BUFFER_BIT or GLES20.GL_DEPTH_BUFFER_BIT)
        val s = session ?: return
        try {
            s.setCameraTextureName(cameraTexture)
            @Suppress("DEPRECATION")
            s.setDisplayGeometry(activity.windowManager.defaultDisplay.rotation, width, height)
            val frame = s.update()
            if (frame.timestamp == 0L) return
            frame.transformCoordinates2d(Coordinates2d.OPENGL_NORMALIZED_DEVICE_COORDINATES,
                floatArrayOf(-1f, -1f, 1f, -1f, -1f, 1f, 1f, 1f),
                Coordinates2d.TEXTURE_NORMALIZED, uvArray)
            uv.position(0); uv.put(uvArray); uv.position(0)
            GLES20.glDisable(GLES20.GL_DEPTH_TEST)
            GLES20.glDisable(GLES20.GL_BLEND)
            GLES20.glUseProgram(cameraProgram)
            GLES20.glActiveTexture(GLES20.GL_TEXTURE0)
            GLES20.glBindTexture(GLES11Ext.GL_TEXTURE_EXTERNAL_OES, cameraTexture)
            GLES20.glUniform1i(GLES20.glGetUniformLocation(cameraProgram, "tex"), 0)
            val cp = attribute(cameraProgram, "p", 2, screen)
            val cu = attribute(cameraProgram, "uv", 2, uv)
            GLES20.glDrawArrays(GLES20.GL_TRIANGLE_STRIP, 0, 4)
            GLES20.glDisableVertexAttribArray(cp); GLES20.glDisableVertexAttribArray(cu)
            if (clearAnchor) { anchor?.detach(); anchor = null; clearAnchor = false }
            val camera = frame.camera
            if (camera.trackingState != TrackingState.TRACKING) {
                pendingTap = null
                message("Move slowly to establish tracking.", "تحرك ببطء لتفعيل التتبع.")
                return
            }
            pendingTap?.let { (x, y) ->
                pendingTap = null
                val hit = frame.hitTest(x, y).firstOrNull {
                    val plane = it.trackable as? Plane
                    plane != null && plane.isPoseInPolygon(it.hitPose)
                }
                if (hit != null) {
                    val translation = hit.hitPose.translation
                    val rotation = camera.displayOrientedPose.rotationQuaternion
                    val next = hit.trackable.createAnchor(Pose(translation, rotation))
                    anchor?.detach()
                    anchor = next
                } else message("No surface found. Aim at a textured surface and tap again.",
                    "لم يُكتشف سطح. وجه الكاميرا نحو سطح واضح واضغط مجددًا.")
            }
            val a = anchor
            if (a == null) {
                if (pendingTap == null && lastStatus != "No surface found. Aim at a textured surface and tap again." &&
                    lastStatus != "لم يُكتشف سطح. وجه الكاميرا نحو سطح واضح واضغط مجددًا.")
                    message("Aim at a surface, move slowly, then tap to place the preview.",
                        "وجه الكاميرا نحو سطح وتحرك ببطء ثم اضغط لوضع المعاينة.")
                return
            }
            if (a.trackingState != TrackingState.TRACKING) return
            message("Preview placed · adjust opacity or reset.", "تم وضع المعاينة · غيّر الشفافية أو أعد التحديد.")
            camera.getProjectionMatrix(projection, 0, .1f, 100f)
            camera.getViewMatrix(view, 0)
            a.pose.toMatrix(model, 0)
            Matrix.multiplyMM(mv, 0, view, 0, model, 0)
            Matrix.multiplyMM(mvp, 0, projection, 0, mv, 0)
            GLES20.glEnable(GLES20.GL_BLEND)
            GLES20.glBlendFunc(GLES20.GL_SRC_ALPHA, GLES20.GL_ONE_MINUS_SRC_ALPHA)
            GLES20.glUseProgram(imageProgram)
            GLES20.glBindTexture(GLES20.GL_TEXTURE_2D, imageTexture)
            GLES20.glUniform1i(GLES20.glGetUniformLocation(imageProgram, "tex"), 0)
            GLES20.glUniform1f(GLES20.glGetUniformLocation(imageProgram, "opacity"), opacity)
            GLES20.glUniformMatrix4fv(GLES20.glGetUniformLocation(imageProgram, "mvp"), 1, false, mvp, 0)
            val ip = attribute(imageProgram, "p", 3, quad)
            val iu = attribute(imageProgram, "uv", 2, imageUv)
            GLES20.glDrawArrays(GLES20.GL_TRIANGLE_STRIP, 0, 4)
            GLES20.glDisableVertexAttribArray(ip); GLES20.glDisableVertexAttribArray(iu)
        } catch (e: Exception) {
            message("Tracking interrupted. Move slowly or reopen AR.", "توقف التتبع. تحرك ببطء أو أعد فتح الواقع المعزز.")
        }
    }
}
