package com.tourathi.tourathi.ar

import android.Manifest
import android.annotation.SuppressLint
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.util.Log
import com.google.android.gms.location.Geofence
import com.google.android.gms.location.GeofencingEvent
import com.google.android.gms.location.GeofencingRequest
import com.google.android.gms.location.LocationServices
import com.tourathi.tourathi.MainActivity
import com.tourathi.tourathi.R
import org.json.JSONArray
import org.json.JSONObject

/**
 * Opt-in alerts near AR monuments. Android watches the area itself and wakes the app only on arrival,
 * so nothing polls the location. Off until the visitor turns it on.
 */
internal object SiteAlerts {
    private const val STORE = "ar_site_alerts"
    private const val SITES = "sites"
    private const val CHANNEL = "ar_sites"
    private const val QUIET_MS = 12 * 60 * 60 * 1000L

    fun enabled(context: Context) = store(context).contains(SITES)
    private fun store(context: Context) = context.getSharedPreferences(STORE, Context.MODE_PRIVATE)

    fun allowed(context: Context): Boolean {
        fun has(p: String) = context.checkSelfPermission(p) == PackageManager.PERMISSION_GRANTED
        return has(Manifest.permission.ACCESS_FINE_LOCATION) &&
            (Build.VERSION.SDK_INT < 29 || has(Manifest.permission.ACCESS_BACKGROUND_LOCATION)) &&
            (Build.VERSION.SDK_INT < 33 || has(Manifest.permission.POST_NOTIFICATIONS))
    }

    /** The language chosen in the app now, which Flutter keeps in its own settings file. */
    private fun arabic(context: Context) =
        context.getSharedPreferences("FlutterSharedPreferences", Context.MODE_PRIVATE).getString("flutter.tourathi.language", null) == "ar"

    /** A text in both languages. Alerts turned on with an older version of the app have only one. */
    internal fun text(site: JSONObject, key: String, arabic: Boolean): String =
        site.optJSONObject(key)?.let { it.optString(if (arabic) "ar" else "en").ifBlank { it.optString("en") } } ?: site.getString(key)

    /** [sites]: id, latitude, longitude, radius, and title and body in both languages for each monument. */
    fun enable(context: Context, sites: String, done: (Boolean) -> Unit) {
        JSONArray(sites)                       // Reject anything unreadable before storing it.
        store(context).edit().putString(SITES, sites).apply()
        register(context) { ok ->
            if (!ok) store(context).edit().remove(SITES).apply()
            done(ok)
        }
    }

    fun disable(context: Context) {
        store(context).edit().clear().apply()
        LocationServices.getGeofencingClient(context).removeGeofences(trigger(context))
    }

    @SuppressLint("MissingPermission")   // allowed() checks them.
    fun register(context: Context, done: (Boolean) -> Unit) {
        val saved = store(context).getString(SITES, null)
        if (saved == null || !allowed(context)) return done(false)
        try {
            val sites = JSONArray(saved)
            val fences = (0 until minOf(sites.length(), 100)).map { i ->
                val s = sites.getJSONObject(i)
                Geofence.Builder().setRequestId(s.getString("id"))
                    .setCircularRegion(s.getDouble("latitude"), s.getDouble("longitude"), maxOf(150f, s.getDouble("radius").toFloat()))
                    .setExpirationDuration(Geofence.NEVER_EXPIRE)
                    .setTransitionTypes(Geofence.GEOFENCE_TRANSITION_DWELL)   // Ignores people passing by.
                    .setLoiteringDelay(60_000).setNotificationResponsiveness(60_000).build()
            }
            if (fences.isEmpty()) return done(false)
            val request = GeofencingRequest.Builder().setInitialTrigger(GeofencingRequest.INITIAL_TRIGGER_DWELL).addGeofences(fences).build()
            LocationServices.getGeofencingClient(context).addGeofences(request, trigger(context))
                .addOnSuccessListener { done(true) }
                .addOnFailureListener { Log.w(ArScene.TAG, "Alerts could not be set", it); done(false) }
        } catch (e: Exception) { Log.w(ArScene.TAG, "Alerts could not be set", e); done(false) }
    }

    private fun trigger(context: Context): PendingIntent = PendingIntent.getBroadcast(context, 7,
        Intent(context, SiteAlertReceiver::class.java),
        // Play services fills in the event, so Android 12+ requires this one to be mutable.
        PendingIntent.FLAG_UPDATE_CURRENT or if (Build.VERSION.SDK_INT >= 31) PendingIntent.FLAG_MUTABLE else 0)

    @SuppressLint("MissingPermission")
    fun notify(context: Context, id: String) {
        val saved = store(context).getString(SITES, null) ?: return
        if (!allowed(context)) return
        val now = System.currentTimeMillis()
        if (now - store(context).getLong("shown_$id", 0) < QUIET_MS) return
        val sites = JSONArray(saved)
        val site = (0 until sites.length()).map { sites.getJSONObject(it) }.firstOrNull { it.getString("id") == id } ?: return
        val arabic = arabic(context); val body = text(site, "body", arabic)
        val manager = context.getSystemService(NotificationManager::class.java)
        if (Build.VERSION.SDK_INT >= 26) manager.createNotificationChannel(
            NotificationChannel(CHANNEL, if (arabic) "الواقع المعزز في المواقع التراثية" else "AR at heritage sites", NotificationManager.IMPORTANCE_DEFAULT))
        val open = PendingIntent.getActivity(context, id.hashCode(),
            Intent(context, MainActivity::class.java).putExtra(MainActivity.EXTRA_AR_SITE, id)
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP),
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
        @Suppress("DEPRECATION")
        val builder = if (Build.VERSION.SDK_INT >= 26) android.app.Notification.Builder(context, CHANNEL) else android.app.Notification.Builder(context)
        manager.notify(id.hashCode(), builder.setSmallIcon(R.drawable.ic_ar_site).setContentTitle(text(site, "title", arabic))
            .setContentText(body).setStyle(android.app.Notification.BigTextStyle().bigText(body))
            .setContentIntent(open).setAutoCancel(true).build())
        store(context).edit().putLong("shown_$id", now).apply()
    }
}

/** Woken by Android on arrival at a monument, and after a restart, which clears registered areas. */
class SiteAlertReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        if (intent.action == Intent.ACTION_BOOT_COMPLETED) {
            if (!SiteAlerts.enabled(context)) return
            val pending = goAsync()
            return SiteAlerts.register(context.applicationContext) { pending.finish() }
        }
        val event = GeofencingEvent.fromIntent(intent) ?: return
        if (event.hasError() || event.geofenceTransition != Geofence.GEOFENCE_TRANSITION_DWELL) return
        event.triggeringGeofences?.forEach { SiteAlerts.notify(context.applicationContext, it.requestId) }
    }
}
