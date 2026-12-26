package com.tourathi.tourathi.ar

import android.app.Activity
import android.app.AlertDialog
import android.graphics.drawable.GradientDrawable
import android.os.Build
import android.text.method.LinkMovementMethod
import android.text.util.Linkify
import android.view.Gravity
import android.view.View
import android.widget.Button
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView

internal const val PANEL = 0xD915392D.toInt()
internal const val GOLD = 0xFFF3CF87.toInt()

/** Arabic texts use one kind of digits, also for numbers that the app works out. */
internal fun arabicDigits(text: String) = buildString {
    for ((i, c) in text.withIndex()) append(when {
        c in '0'..'9' -> '\u0660' + (c - '0')
        c == '.' && text.getOrNull(i - 1)?.isDigit() == true && text.getOrNull(i + 1)?.isDigit() == true -> '\u066B'
        else -> c
    })
}

/** Small helpers shared by the AR camera and the 3D viewer. */
internal class Ui(private val activity: Activity, val arabic: Boolean) {
    fun t(en: String, ar: String) = if (arabic) arabicDigits(ar) else en
    fun dp(n: Int) = (n * activity.resources.displayMetrics.density).toInt()

    fun label(size: Float, color: Int = 0xFFFFFFFF.toInt(), text: String = "") = TextView(activity).apply {
        this.text = text; textSize = size; setTextColor(color)
    }

    fun button(text: String, action: () -> Unit) = Button(activity).apply {
        this.text = text; isAllCaps = false; textSize = 14f
        minHeight = dp(48); minimumHeight = dp(48); minWidth = dp(48); minimumWidth = dp(48)
        setPadding(dp(12), 0, dp(12), 0)
        setTextColor(0xFFFFFFFF.toInt())
        background = shape(0x33FFFFFF)
        setOnClickListener { action() }
    }

    fun shape(color: Int, radius: Int = 12) = GradientDrawable().apply { setColor(color); cornerRadius = dp(radius).toFloat() }

    fun row(vararg views: View, weights: Boolean = true) = LinearLayout(activity).apply {
        gravity = Gravity.CENTER_VERTICAL
        layoutDirection = if (arabic) View.LAYOUT_DIRECTION_RTL else View.LAYOUT_DIRECTION_LTR
        views.forEachIndexed { i, v ->
            addView(v, (if (weights) LinearLayout.LayoutParams(0, -2, 1f) else LinearLayout.LayoutParams(-2, -2)).apply {
                if (i > 0) marginStart = dp(8)
            })
        }
    }

    fun panel(vararg views: View) = LinearLayout(activity).apply {
        orientation = LinearLayout.VERTICAL
        layoutDirection = if (arabic) View.LAYOUT_DIRECTION_RTL else View.LAYOUT_DIRECTION_LTR
        setPadding(dp(16), dp(12), dp(16), dp(12))
        setBackgroundColor(PANEL)
        views.forEach { addView(it, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(4); bottomMargin = dp(4) }) }
    }

    /** Views that scroll when they would take more than [share] of the screen's height, for example with very large text. */
    fun scroll(share: Double, vararg views: View) = object : ScrollView(activity) {
        override fun onMeasure(width: Int, height: Int) {
            val most = (resources.displayMetrics.heightPixels * share).toInt()
            val given = if (MeasureSpec.getMode(height) == MeasureSpec.UNSPECIFIED) most else minOf(most, MeasureSpec.getSize(height))
            super.onMeasure(width, MeasureSpec.makeMeasureSpec(given, MeasureSpec.AT_MOST))
        }
    }.apply {
        addView(LinearLayout(activity).apply {
            orientation = LinearLayout.VERTICAL
            layoutDirection = if (arabic) View.LAYOUT_DIRECTION_RTL else View.LAYOUT_DIRECTION_LTR
            views.forEachIndexed { i, v -> addView(v, LinearLayout.LayoutParams(-1, -2).apply { if (i > 0) topMargin = dp(8) }) }
        })
    }

    fun certainty(c: Certainty) = when (c) {
        Certainty.FOUND -> t("Evidence: found or still standing at the site.", "الدليل: عُثر عليه أو ما زال قائمًا في الموقع.")
        Certainty.PARTLY -> t("Evidence: partly found at the site, the rest is worked out.", "الدليل: عُثر على جزء منه في الموقع، والباقي مستنتج.")
        Certainty.WORKED_OUT -> t("Evidence: worked out from what was found.", "الدليل: مستنتج مما عُثر عليه.")
        Certainty.GUESS -> t("Evidence: none found. This piece is a hypothesis.", "الدليل: لم يُعثر على شيء. هذا الجزء افتراضي.")
    }

    val opening get() = t("Opening the model…", "جارٍ فتح النموذج…")

    /** A model inside the app cannot be downloaded again; one from the internet can. */
    fun unreadable(files: PackageFiles) = if (files.bundled) t("The 3D model could not be opened. Close the app and open it again.",
        "تعذر فتح النموذج ثلاثي الأبعاد. أغلق التطبيق وافتحه من جديد.")
    else t("The 3D model could not be opened. Go back and download it again.", "تعذر فتح النموذج ثلاثي الأبعاد. ارجع ونزّله مرة أخرى.")

    /** The parts by name, for everyone who cannot tap the picture. */
    fun parts(monument: Monument, chosen: (Part) -> Unit) {
        AlertDialog.Builder(activity).setTitle(t("Parts", "الأجزاء"))
            .setItems(monument.parts.map { it.name }.toTypedArray()) { _, i -> chosen(monument.parts[i]) }
            .setNegativeButton(t("Close", "إغلاق"), null).show()
    }

    /** Android 16 no longer calls onBackPressed, older versions know nothing else. */
    fun onBack(action: () -> Unit) {
        if (Build.VERSION.SDK_INT >= 33) activity.onBackInvokedDispatcher.registerOnBackInvokedCallback(
            android.window.OnBackInvokedDispatcher.PRIORITY_DEFAULT, android.window.OnBackInvokedCallback(action))
    }

    fun select(buttons: List<Button>, chosen: Int) = buttons.forEachIndexed { i, b ->
        b.background = shape(if (i == chosen) GOLD else 0x33FFFFFF)
        b.setTextColor(if (i == chosen) 0xFF15392D.toInt() else 0xFFFFFFFF.toInt())
        b.isSelected = i == chosen
    }

    fun history(monument: Monument, certainty: Map<Part, Certainty>) {
        val text = buildString {
            append(monument.period).append("\n\n").append(monument.summary).append("\n\n")
            if (monument.timeline.isNotEmpty()) {
                append(t("Timeline", "الخط الزمني")).append("\n")
                monument.timeline.forEach { (date, text) -> append("• ").append(date).append(": ").append(text).append("\n") }
                append("\n")
            }
            if (monument.parts.isNotEmpty()) {
                append(t("Parts", "الأجزاء")).append("\n")
                monument.parts.forEach { p ->
                    append("• ").append(p.name).append(": ").append(p.note)
                    certainty[p]?.let { append(" ").append(certainty(it)) }
                    append("\n")
                }
                append("\n")
            }
            append(t("How sure are we?", "ما مدى دقة هذا التصور؟")).append("\n").append(monument.confidence).append("\n\n")
            append(t("Sources", "المصادر")).append("\n")
            monument.sources.forEach { (title, url) -> append("• ").append(title); if (url.isNotBlank()) append("\n").append(url); append("\n") }
        }
        val body = label(15f, 0xFF222222.toInt(), text).apply {
            setPadding(dp(22), dp(12), dp(22), dp(12))
            setTextIsSelectable(true)
            Linkify.addLinks(this, Linkify.WEB_URLS)
            movementMethod = LinkMovementMethod.getInstance()
        }
        AlertDialog.Builder(activity, android.R.style.Theme_Material_Light_Dialog_Alert).setTitle(monument.name)
            .setView(ScrollView(activity).apply { addView(body) })
            .setPositiveButton(t("Close", "إغلاق"), null).show()
    }
}

/** The note about one part of the building. The text scrolls, so that Close stays on the screen with any text size. */
internal class PartPanel(private val ui: Ui, close: () -> Unit) {
    private val text = ui.label(14f).apply { accessibilityLiveRegion = View.ACCESSIBILITY_LIVE_REGION_POLITE }
    private val scroll = ui.scroll(.4, text)
    val view = ui.panel(scroll, ui.button(ui.t("Close", "إغلاق"), close)).apply { visibility = View.GONE }
    val open get() = view.visibility == View.VISIBLE

    fun show(part: Part, certainty: Certainty?) {
        text.text = part.name + "\n" + part.note + (certainty?.let { "\n\n" + ui.certainty(it) } ?: "")
        scroll.scrollTo(0, 0)
        view.visibility = View.VISIBLE
    }

    fun hide() { view.visibility = View.GONE }
}
