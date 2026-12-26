package com.tourathi.tourathi.ar

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.util.Log
import io.flutter.FlutterInjector
import java.nio.Buffer
import java.nio.ByteBuffer
import java.util.concurrent.atomic.AtomicBoolean
import java.util.concurrent.atomic.AtomicReference

/** A model that has been read, checked and unpacked. Only the copying to the graphics memory is left to do. */
internal class LoadedModel private constructor(
    val glb: Glb, val picture: Bitmap?, val materials: List<Layers>, val landmarks: ByteArray?, val certainty: Map<Part, Certainty>
) {
    /** Square pictures of the same size, one after the other. */
    class Layers(val side: Int, val count: Int, val pixels: ByteBuffer)

    companion object {
        /** Slow: never call this on the drawing thread or the main thread. */
        fun read(context: Context, monument: Monument, files: PackageFiles): LoadedModel {
            val glb = Glb.parse(files.read(monument.modelFile))
            val picture = monument.textureFile?.let { picture(files.read(it)) }
            // A scan has its colours in a picture; all other models share the surfaces of stone, plaster and wood.
            val materials = if (picture != null) emptyList() else listOf("color", "surface").map { layers(context, it) }
            val certainty = if (monument.hasEvidenceLevels) Certainty.ofParts(glb.lods.last(), monument.parts) else emptyMap()
            return LoadedModel(glb, picture, materials, monument.landmarksFile?.let(files::read), certainty)
        }

        private fun picture(bytes: ByteArray): Bitmap {
            val size = BitmapFactory.Options().apply { inJustDecodeBounds = true }
            BitmapFactory.decodeByteArray(bytes, 0, bytes.size, size)
            require(size.outWidth in 1..4096 && size.outHeight in 1..4096) { "Unexpected texture size" }
            return requireNotNull(BitmapFactory.decodeByteArray(bytes, 0, bytes.size)) { "Unreadable texture" }
        }

        /** Ten square pictures, one above the other in the file. */
        private fun layers(context: Context, name: String): Layers {
            val key = FlutterInjector.instance().flutterLoader().getLookupKeyForAsset("assets/ar/materials/$name.webp")
            val bytes = context.assets.open(key).use { it.readBytes() }
            val bitmap = requireNotNull(BitmapFactory.decodeByteArray(bytes, 0, bytes.size, BitmapFactory.Options().apply { inScaled = false })) { "Unreadable surface picture" }
            val side = bitmap.width; val count = bitmap.height / side
            require(count == MonumentMesh.LAYERS && bitmap.config == Bitmap.Config.ARGB_8888) { "Unexpected surface picture" }
            val pixels = ByteBuffer.allocateDirect(bitmap.byteCount)
            bitmap.copyPixelsToBuffer(pixels); (pixels as Buffer).position(0)
            bitmap.recycle()
            return Layers(side, count, pixels)
        }
    }
}

/** Prepares the model on its own thread. The drawing thread asks for the result with [take]. */
internal class ModelLoader(private val read: () -> LoadedModel, private val finished: () -> Unit = {}) {
    private val waiting = AtomicReference<LoadedModel?>()
    private val running = AtomicBoolean(false)
    @Volatile var failed = false
        private set

    /** Starts reading, unless that is already happening or the result has not been collected yet. */
    fun need() {
        if (waiting.get() != null || !running.compareAndSet(false, true)) return
        failed = false
        Thread({
            try { waiting.set(read()) }
            catch (e: Exception) { Log.e(ArScene.TAG, "Model could not be read", e); failed = true }
            catch (e: OutOfMemoryError) { Log.e(ArScene.TAG, "Not enough memory for the model", e); failed = true }
            running.set(false)
            finished()
        }, "monument-model").start()
    }

    fun take(): LoadedModel? = waiting.getAndSet(null)
}
