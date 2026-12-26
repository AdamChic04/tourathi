package com.tourathi.tourathi

import android.Manifest
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import com.google.ar.core.ArCoreApk
import com.tourathi.tourathi.ar.MonumentArActivity
import com.tourathi.tourathi.ar.MonumentViewerActivity
import com.tourathi.tourathi.ar.SiteAlerts
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodCall
import io.flutter.plugin.common.MethodChannel

class MainActivity : FlutterActivity() {
    private val siteIdPattern = Regex("^[a-z0-9-]{1,60}$")
    private var channel: MethodChannel? = null
    private var openedSite: String? = null
    private var alertRequest: Pair<String, MethodChannel.Result>? = null

    override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)
        openedSite = intent?.getStringExtra(EXTRA_AR_SITE)
        MethodChannel(flutterEngine.dartExecutor.binaryMessenger, "tourathi/ruins_ar")
            .setMethodCallHandler { call, result ->
                when (call.method) {
                    "isSupported" -> {
                        // UNKNOWN_CHECKING resolves quickly; treat it as possibly supported.
                        val availability = ArCoreApk.getInstance().checkAvailability(this)
                        result.success(availability.isSupported || availability.isTransient)
                    }
                    "open" -> {
                        val siteId = call.argument<String>("siteId") ?: ""
                        if (!siteIdPattern.matches(siteId)) {
                            result.error("bad_site", "Unknown site", null)
                            return@setMethodCallHandler
                        }
                        startActivity(Intent(this, RuinsArActivity::class.java)
                            .putExtra("siteId", siteId)
                            .putExtra("mode", if (call.argument<String>("mode") == "onsite") "onsite" else "tabletop")
                            .putExtra("arabic", call.argument<Boolean>("arabic") == true))
                        result.success(true)
                    }
                    else -> result.notImplemented()
                }
            }
        channel = MethodChannel(flutterEngine.dartExecutor.binaryMessenger, "tourathi/petra_ar").apply {
            setMethodCallHandler { call, result ->
                when (call.method) {
                    "support" -> support(result)
                    "openMonument" -> openMonument(call, result, MonumentArActivity::class.java)
                    "openViewer" -> openMonument(call, result, MonumentViewerActivity::class.java)
                    "takeOpenedSite" -> { result.success(openedSite); openedSite = null }
                    "alertsEnabled" -> result.success(SiteAlerts.enabled(context) && SiteAlerts.allowed(context))
                    "enableAlerts" -> enableAlerts(call.argument<String>("sites"), result)
                    "disableAlerts" -> { SiteAlerts.disable(context); result.success(true) }
                    // The original picture demo, which can be placed on any surface.
                    "open" -> {
                        startActivity(Intent(context, PetraArActivity::class.java)
                            .putExtra("arabic", call.argument<Boolean>("arabic") == true))
                        result.success(true)
                    }
                    else -> result.notImplemented()
                }
            }
        }
    }

    private fun support(result: MethodChannel.Result) =
        ArCoreApk.getInstance().checkAvailabilityAsync(this) { availability ->
            result.success(when {
                availability.isSupported -> "supported"
                availability.isUnsupported -> "unsupported"
                else -> "unknown"
            })
        }

    private fun openMonument(call: MethodCall, result: MethodChannel.Result, screen: Class<*>) {
        val monument = call.argument<String>("monument")
        val files = call.argument<String>("files")
        if (monument == null || files == null) return result.error("arguments", "Missing monument", null)
        startActivity(Intent(this, screen).putExtra(MonumentArActivity.EXTRA_MONUMENT, monument)
            .putExtra(MonumentArActivity.EXTRA_FILES, files)
            .putExtra(MonumentArActivity.EXTRA_ARABIC, call.argument<Boolean>("arabic") == true)
            .putExtra(MonumentArActivity.EXTRA_TEST, call.argument<Boolean>("test") == true))
        result.success(true)
    }

    /** Android requires the background step to come after the ordinary location permission. */
    private fun enableAlerts(sites: String?, result: MethodChannel.Result) {
        if (sites == null) return result.error("arguments", "Missing sites", null)
        if (alertRequest != null) return result.success("busy")
        alertRequest = sites to result
        askNext()
    }

    private fun missing(vararg names: String) = names.filter { checkSelfPermission(it) != PackageManager.PERMISSION_GRANTED }

    private fun askNext(asked: Int = 0) {
        val first = missing(Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION) +
            if (Build.VERSION.SDK_INT >= 33) missing(Manifest.permission.POST_NOTIFICATIONS) else emptyList()
        val background = if (Build.VERSION.SDK_INT >= 29) missing(Manifest.permission.ACCESS_BACKGROUND_LOCATION) else emptyList()
        when {
            asked < 1 && first.isNotEmpty() -> requestPermissions(first.toTypedArray(), ALERT_FIRST)
            asked < 2 && first.isEmpty() && background.isNotEmpty() -> requestPermissions(background.toTypedArray(), ALERT_BACKGROUND)
            else -> {
                val (sites, result) = alertRequest ?: return
                alertRequest = null
                if (!SiteAlerts.allowed(this)) return result.success("denied")
                SiteAlerts.enable(applicationContext, sites) { ok -> result.success(if (ok) "on" else "failed") }
            }
        }
    }

    override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<String>, grantResults: IntArray) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        if (requestCode == ALERT_FIRST) askNext(1) else if (requestCode == ALERT_BACKGROUND) askNext(2)
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        val site = intent.getStringExtra(EXTRA_AR_SITE) ?: return
        channel?.invokeMethod("openSite", site)
    }

    companion object {
        const val EXTRA_AR_SITE = "ar_site"
        private const val ALERT_FIRST = 7101
        private const val ALERT_BACKGROUND = 7102
    }
}
