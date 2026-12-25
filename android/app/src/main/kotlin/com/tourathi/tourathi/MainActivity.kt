package com.tourathi.tourathi

import android.content.Intent
import com.google.ar.core.ArCoreApk
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodChannel

class MainActivity : FlutterActivity() {
    private val siteIdPattern = Regex("^[a-z0-9-]{1,60}$")

    override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)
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
    }
}
