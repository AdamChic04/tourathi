package com.tourathi.tourathi.ar

import android.content.Context
import android.content.pm.ApplicationInfo
import android.net.Uri
import com.google.ar.core.RecordingConfig
import com.google.ar.core.RecordingStatus
import com.google.ar.core.Session
import java.io.File

/**
 * For developers only: keeps a walk at a monument, so that a change can be tried again on the same pictures and movements.
 * Works only in debug builds. The files stay on this phone, in the app's own folder that Android never backs up.
 */
internal class Recordings(private val context: Context, private val monument: String) {
    val allowed = context.applicationInfo.flags and ApplicationInfo.FLAG_DEBUGGABLE != 0
    private val folder = File(context.noBackupFilesDir, "ar_recordings")
    val latest: File? get() = folder.listFiles { f -> f.name.startsWith("$monument-") }?.maxByOrNull { it.lastModified() }

    fun running(s: Session) = s.recordingStatus == RecordingStatus.OK

    fun start(s: Session) {
        check(allowed) { "Recording is for debug builds" }
        folder.mkdirs()
        val file = File(folder, "$monument-${System.currentTimeMillis()}.mp4")
        s.startRecording(RecordingConfig(s).setMp4DatasetUri(Uri.fromFile(file)).setAutoStopOnPause(true))
    }

    /** The session has to be paused. */
    fun replay(s: Session, file: File) {
        check(allowed) { "Replaying is for debug builds" }
        s.setPlaybackDatasetUri(Uri.fromFile(file))
    }
}
