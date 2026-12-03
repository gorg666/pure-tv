package io.github.gorg666.puretv.data

import android.graphics.drawable.Drawable

data class AppEntry(
    val packageName: String,
    val activityName: String,
    val label: String,
    val lastUpdateTime: Long,
    /** Nullable until bound — keeps HOME PSS low on &lt;2 GB devices */
    @Volatile var icon: Drawable? = null,
    val kind: Kind = Kind.APP
) {
    enum class Kind { APP, SYSTEM, HDMI }
}
