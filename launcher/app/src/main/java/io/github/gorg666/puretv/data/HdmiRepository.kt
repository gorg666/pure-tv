package io.github.gorg666.puretv.data

import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.media.tv.TvContract
import android.media.tv.TvInputManager

/**
 * Discovers HDMI / TV inputs via TvInputManager when available.
 * Falls back to common OEM input activities without hard OEM branding UI.
 */
class HdmiRepository(private val context: Context) {
    fun inputs(): List<AppEntry> {
        val list = ArrayList<AppEntry>()
        try {
            val tim = context.getSystemService(Context.TV_INPUT_SERVICE) as? TvInputManager
            if (tim != null) {
                for (info in tim.tvInputList) {
                    if (!info.isPassthroughInput) continue
                    val label = info.loadLabel(context)?.toString()
                        ?: info.id.substringAfterLast('/')
                    list += AppEntry(
                        packageName = "tvinput:" + info.id,
                        activityName = info.id,
                        label = label,
                        lastUpdateTime = 0L,
                        icon = info.loadIcon(context),
                        kind = AppEntry.Kind.HDMI
                    )
                }
            }
        } catch (_: Exception) {
            // TvInputManager may be restricted on some builds
        }
        if (list.isEmpty()) {
            // Soft fallback: settings HDMI / input picker intents if resolvable
            val candidates = listOf(
                Intent(android.provider.Settings.ACTION_SETTINGS),
            )
            val pm = context.packageManager
            for (intent in candidates) {
                val ri = pm.resolveActivity(intent, PackageManager.MATCH_DEFAULT_ONLY) ?: continue
                list += AppEntry(
                    packageName = ri.activityInfo.packageName,
                    activityName = ri.activityInfo.name,
                    label = "Settings",
                    lastUpdateTime = 0L,
                    icon = ri.loadIcon(pm),
                    kind = AppEntry.Kind.SYSTEM
                )
                break
            }
        }
        return list
    }

    fun launchInput(entry: AppEntry): Boolean {
        return try {
            if (entry.kind == AppEntry.Kind.HDMI && entry.activityName.isNotBlank()) {
                val uri = TvContract.buildChannelUriForPassthroughInput(entry.activityName)
                val intent = Intent(Intent.ACTION_VIEW, uri).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                context.startActivity(intent)
                true
            } else {
                false
            }
        } catch (_: Exception) {
            false
        }
    }
}
