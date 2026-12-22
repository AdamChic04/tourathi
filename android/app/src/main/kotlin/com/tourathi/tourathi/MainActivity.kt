package com.tourathi.tourathi

import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodChannel
import android.content.Intent

class MainActivity : FlutterActivity() {
    override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)
        MethodChannel(flutterEngine.dartExecutor.binaryMessenger, "tourathi/petra_ar")
            .setMethodCallHandler { call, result ->
                if (call.method == "open") {
                    startActivity(Intent(this, PetraArActivity::class.java)
                        .putExtra("arabic", call.argument<Boolean>("arabic") == true))
                    result.success(true)
                } else result.notImplemented()
            }
    }
}
