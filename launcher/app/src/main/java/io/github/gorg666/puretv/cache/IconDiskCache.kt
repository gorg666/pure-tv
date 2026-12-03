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
 * On-disk icon cache for low-RAM TVs (m7332 / &lt;2 GB).
 * Caps decode size, uses RGB_565, WEBP when available — no network.
 */
class IconDiskCache(context: Context) {
    private val resources: Resources = context.resources
    private val dir = File(context.cacheDir, "icon_disk_v2").also { it.mkdirs() }
    private val executor = Executors.newSingleThreadExecutor()
    private val maxPx = 96

    fun load(packageName: String, lastUpdateTime: Long): Drawable? {
        val f = fileFor(packageName, lastUpdateTime)
        if (!f.isFile) return null
        return try {
            val opts = BitmapFactory.Options().apply {
                inPreferredConfig = Bitmap.Config.RGB_565
            }
            val bmp = BitmapFactory.decodeFile(f.absolutePath, opts) ?: return null
            BitmapDrawable(resources, bmp)
        } catch (_: Exception) {
            null
        }
    }

    fun saveAsync(packageName: String, lastUpdateTime: Long, drawable: Drawable?) {
        if (drawable == null) return
        executor.execute {
            try {
                val bmp = scaleToMax(drawableToBitmap(drawable), maxPx)
                val f = fileFor(packageName, lastUpdateTime)
                FileOutputStream(f).use { out ->
                    val ok = try {
                        bmp.compress(Bitmap.CompressFormat.WEBP, 80, out)
                    } catch (_: Exception) {
                        false
                    }
                    if (!ok) {
                        out.channel.truncate(0)
                        bmp.compress(Bitmap.CompressFormat.JPEG, 82, out)
                    }
                }
                val prefix = packageName.replace('.', '_') + "__"
                dir.listFiles()?.forEach { existing ->
                    if (existing.name.startsWith(prefix) && existing.name != f.name) {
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
        return File(dir, "${safe}__$lastUpdateTime.webp")
    }

    private fun drawableToBitmap(drawable: Drawable): Bitmap {
        if (drawable is BitmapDrawable && drawable.bitmap != null) {
            return drawable.bitmap
        }
        val w = if (drawable.intrinsicWidth > 0) drawable.intrinsicWidth else maxPx
        val h = if (drawable.intrinsicHeight > 0) drawable.intrinsicHeight else maxPx
        val bmp = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888)
        val canvas = Canvas(bmp)
        drawable.setBounds(0, 0, canvas.width, canvas.height)
        drawable.draw(canvas)
        return bmp
    }

    private fun scaleToMax(src: Bitmap, max: Int): Bitmap {
        val w = src.width
        val h = src.height
        if (w <= max && h <= max) {
            return if (src.config == Bitmap.Config.RGB_565) src
            else src.copy(Bitmap.Config.RGB_565, false) ?: src
        }
        val scale = minOf(max.toFloat() / w, max.toFloat() / h)
        val nw = (w * scale).toInt().coerceAtLeast(1)
        val nh = (h * scale).toInt().coerceAtLeast(1)
        val scaled = Bitmap.createScaledBitmap(src, nw, nh, true)
        return scaled.copy(Bitmap.Config.RGB_565, false) ?: scaled
    }
}
