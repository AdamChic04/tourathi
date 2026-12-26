package com.tourathi.tourathi.ar

import android.content.Context
import android.graphics.Canvas
import android.graphics.Paint
import android.os.Bundle
import android.view.KeyEvent
import android.view.MotionEvent
import android.view.View
import android.view.accessibility.AccessibilityEvent
import android.view.accessibility.AccessibilityNodeInfo

/** Centre mark for aiming, column guide, and the draggable before/after line, which a screen reader handles as a slider. */
internal class SplitOverlay(context: Context, private val labels: Pair<String, String>, private val columns: Int, sliderName: String) : View(context) {
    /** The new place of the line, as a share of the width. */
    var onSplit: (Float) -> Unit = {}
    /** Tap on the picture, outside the comparison mode, as shares of its width and height. */
    var onTap: (Float, Float) -> Unit = { _, _ -> }
    /** Landmark being marked, [columns] for the floor, or -1 to hide the aiming guide. */
    var target = -1
        set(value) { if (field != value) { field = value; invalidate() } }
    /** Arrow at the edge of the picture when the monument is out of sight. */
    var turn = Turn.NONE
        set(value) { if (field != value) { field = value; invalidate() } }
    var comparing = false
        set(value) {
            field = value
            importantForAccessibility = if (value) IMPORTANT_FOR_ACCESSIBILITY_YES else IMPORTANT_FOR_ACCESSIBILITY_NO
            isFocusable = value
            invalidate()
        }
    /** Where the line begins and ends, so that it does not run on behind the panels. */
    var lineTop = 0f
    var lineBottom = Float.MAX_VALUE
    var fraction = 0.5f
        private set
    private val unit = resources.displayMetrics.density
    private val line = Paint(Paint.ANTI_ALIAS_FLAG)
    private val label = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = WHITE; textSize = 13 * resources.displayMetrics.scaledDensity; setShadowLayer(4 * unit, 0f, 0f, SHADE) }

    private val splitX get() = fraction * width

    init { contentDescription = sliderName; importantForAccessibility = IMPORTANT_FOR_ACCESSIBILITY_NO }

    private fun move(to: Float) {
        fraction = to.coerceIn(0f, 1f)
        onSplit(fraction)
        invalidate()
    }

    override fun onInitializeAccessibilityNodeInfo(info: AccessibilityNodeInfo) {
        super.onInitializeAccessibilityNodeInfo(info)
        if (!comparing) return
        info.className = android.widget.SeekBar::class.java.name
        info.rangeInfo = AccessibilityNodeInfo.RangeInfo.obtain(AccessibilityNodeInfo.RangeInfo.RANGE_TYPE_PERCENT, 0f, 100f, Math.round(fraction * 100).toFloat())
        if (fraction < 1) info.addAction(AccessibilityNodeInfo.AccessibilityAction.ACTION_SCROLL_FORWARD)
        if (fraction > 0) info.addAction(AccessibilityNodeInfo.AccessibilityAction.ACTION_SCROLL_BACKWARD)
        info.addAction(AccessibilityNodeInfo.AccessibilityAction.ACTION_SET_PROGRESS)
    }

    private fun announce() = sendAccessibilityEvent(AccessibilityEvent.TYPE_VIEW_SELECTED)

    override fun performAccessibilityAction(action: Int, arguments: Bundle?): Boolean {
        if (comparing) {
            val to = when (action) {
                AccessibilityNodeInfo.ACTION_SCROLL_FORWARD -> fraction + .1f
                AccessibilityNodeInfo.ACTION_SCROLL_BACKWARD -> fraction - .1f
                android.R.id.accessibilityActionSetProgress ->
                    arguments?.getFloat(AccessibilityNodeInfo.ACTION_ARGUMENT_PROGRESS_VALUE)?.let { it / 100 }
                else -> null
            }
            if (to != null) { move(to); announce(); return true }
        }
        return super.performAccessibilityAction(action, arguments)
    }

    override fun onKeyDown(key: Int, event: KeyEvent?): Boolean {
        if (!comparing || key != KeyEvent.KEYCODE_DPAD_LEFT && key != KeyEvent.KEYCODE_DPAD_RIGHT) return super.onKeyDown(key, event)
        move(fraction + if (key == KeyEvent.KEYCODE_DPAD_RIGHT) .05f else -.05f)
        return true
    }

    @android.annotation.SuppressLint("ClickableViewAccessibility")
    override fun onTouchEvent(event: MotionEvent): Boolean {
        if (!comparing) {
            if (event.actionMasked == MotionEvent.ACTION_UP) onTap(event.x / width, event.y / height)
            return true
        }
        if (width == 0) return false
        move(event.x / width)
        return true
    }

    private fun stroke(canvas: Canvas, x0: Float, y0: Float, x1: Float, y1: Float) {
        line.style = Paint.Style.STROKE
        line.color = SHADE; line.strokeWidth = 5 * unit; canvas.drawLine(x0, y0, x1, y1, line)
        line.color = GOLD; line.strokeWidth = 2 * unit; canvas.drawLine(x0, y0, x1, y1, line)
    }

    private fun arrow(canvas: Canvas, cx: Float, cy: Float) {
        val (dx, dy) = when (turn) { Turn.LEFT -> -1f to 0f; Turn.RIGHT -> 1f to 0f; Turn.UP -> 0f to -1f; else -> 0f to 1f }
        // Up and down stay clear of the panels at the top and bottom.
        val x = cx + dx * (cx - 34 * unit); val y = cy + dy * height * .18f
        val size = 15 * unit
        stroke(canvas, x + dx * size, y + dy * size, x - dx * size / 3 - dy * size, y - dy * size / 3 - dx * size)
        stroke(canvas, x + dx * size, y + dy * size, x - dx * size / 3 + dy * size, y - dy * size / 3 + dx * size)
    }

    override fun onDraw(canvas: Canvas) {
        val cx = width / 2f; val cy = height / 2f
        if (turn != Turn.NONE) arrow(canvas, cx, cy)
        if (target >= 0) {
            val gap = 7 * unit; val arm = 30 * unit
            if (target < columns) {
                stroke(canvas, cx, cy - 2.4f * arm, cx, cy - gap)
                stroke(canvas, cx, cy + gap, cx, cy + 2.4f * arm)
            } else {
                stroke(canvas, cx - 2 * arm, cy, cx - gap, cy)
                stroke(canvas, cx + gap, cy, cx + 2 * arm, cy)
            }
            // Which column: a small plan of the row, with the current one filled in.
            val step = 26 * unit
            for (i in 0 until columns) {
                val x = cx + (i - (columns - 1) / 2f) * step
                val y = cy + 3.4f * arm
                val current = i == target
                line.style = Paint.Style.FILL
                line.color = SHADE; canvas.drawCircle(x, y, 10 * unit, line)
                line.color = if (current) GOLD else if (i < target) 0xFF9FC2A8.toInt() else 0x88FFFFFF.toInt()
                canvas.drawCircle(x, y, (if (current) 8 else 5) * unit, line)
            }
        }
        if (comparing) {
            stroke(canvas, splitX, lineTop, splitX, minOf(lineBottom, height.toFloat()))
            line.style = Paint.Style.FILL; line.color = GOLD
            canvas.drawCircle(splitX, cy, 11 * unit, line)
            val y = cy - 24 * unit
            label.textAlign = Paint.Align.RIGHT; canvas.drawText(labels.first, splitX - 12 * unit, y, label)
            label.textAlign = Paint.Align.LEFT; canvas.drawText(labels.second, splitX + 12 * unit, y, label)
        }
    }

    private companion object {
        const val GOLD = 0xFFF3CF87.toInt()
        const val WHITE = 0xFFFFFFFF.toInt()
        const val SHADE = 0xB0000000.toInt()
    }
}
