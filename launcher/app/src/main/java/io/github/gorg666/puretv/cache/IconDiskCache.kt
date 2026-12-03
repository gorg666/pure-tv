package io.github.gorg666.puretv.cache

import android.content.Context
import android.content.res.Resources
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.graphics.drawable.BitmapDrawable
import android.graphics.drawable.Drawable
import java.io.File
import java.io.FileOutputStream
import java.util.concurrent.Executors

/**
 * Simple on-disk PNG cache keyed by package + lastUpdateTime.
 * Avoids repeated PackageManager icon decoding; no network.
 */
class IconDiskCache(context: Context) {
    private val resources: Resources = context.resources
    private val dir = File(context.cacheDir, "icon_disk").also { it.mkdirs() }
    private val executor = Executors.newSingleThreadExecutor()

    fun load(packageName: String, lastUpdateTime: Long): Drawable? {
        val f = fileFor(packageName, lastUpdateTime)
        if (!f.isFile) return null
        return try {
            val bmp = BitmapFactory.decodeFile(f.absolutePath) ?: return null
            BitmapDrawable(resources, bmp)
        } catch (_: Exception) {
            null
        }
    }

    fun saveAsync(packageName: String, lastUpdateTime: Long, drawable: Drawable?) {
        if (drawable == null) return
        executor.execute {
            try {
                val bmp = drawableToBitmap(drawable)
                val f = fileFor(packageName, lastUpdateTime)
                FileOutputStream(f).use { out ->
                    bmp.compress(Bitmap.CompressFormat.PNG, 100, out)
                }
                dir.listFiles()?.forEach { existing ->
                    if (existing.name.startsWith(packageName.replace('.', '_') + "__") &&
                        existing.name != f.name
                    ) {
                        existing.delete()
                    }
                }
            } catch (_: Exception) {
                // best-effort cache
            }
        }
    }

    private fun fileFor(packageName: String, lastUpdateTime: Long): File {
        val safe = packageName.replace('.', '_')
        return File(dir, "${safe}__$lastUpdateTime.png")
    }

    private fun drawableToBitmap(drawable: Drawable): Bitmap {
        if (drawable is BitmapDrawable && drawable.bitmap != null) {
            return drawable.bitmap
        }
        val w = if (drawable.intrinsicWidth > 0) drawable.intrinsicWidth else 192
        val h = if (drawable.intrinsicHeight > 0) drawable.intrinsicHeight else 192
        val bmp = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888)
        val canvas = Canvas(bmp)
        drawable.setBounds(0, 0, canvas.width, canvas.height)
        drawable.draw(canvas)
        return bmp
    }
}
