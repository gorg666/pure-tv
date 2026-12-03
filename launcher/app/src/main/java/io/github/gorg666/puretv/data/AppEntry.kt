package io.github.gorg666.puretv.data

import android.graphics.drawable.Drawable

data class AppEntry(
    val packageName: String,
    val activityName: String,
    val label: String,
    val lastUpdateTime: Long,
    var icon: Drawable? = null,
    val kind: Kind = Kind.APP
) {
    enum class Kind { APP, HDMI, SYSTEM }
}
