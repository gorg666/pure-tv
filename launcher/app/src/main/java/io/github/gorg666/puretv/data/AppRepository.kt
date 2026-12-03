package io.github.gorg666.puretv.data

import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.content.pm.ResolveInfo
import android.graphics.drawable.Drawable
import android.os.Build
import android.util.Log
import io.github.gorg666.puretv.PureTvApp

class AppRepository(private val context: Context) {
    private val pm: PackageManager = context.packageManager
    private val app = context.applicationContext as PureTvApp

    /**
     * Discover launchable apps via LEANBACK_LAUNCHER then LAUNCHER.
     * One entry per package (leanback preferred). Requires manifest &lt;queries&gt; on API 30+
     * (and QUERY_ALL_PACKAGES on some OEM Android 11 images).
     */
    fun loadLaunchableApps(): List<AppEntry> {
        val leanback = Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LEANBACK_LAUNCHER)
        val launcher = Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER)

        // packageName -> ResolveInfo (leanback wins).
        // Do NOT filter on ActivityInfo.exported: the field is API 31+; on Android 11
        // it reads false and would hide nearly all leanback apps (YouTube, Twitch, …).
        val byPkg = LinkedHashMap<String, ResolveInfo>()
        val leanbackHits = queryActivities(leanback)
        for (ri in leanbackHits) {
            val pkg = ri.activityInfo?.packageName ?: continue
            byPkg[pkg] = ri
        }
        val launcherHits = queryActivities(launcher)
        for (ri in launcherHits) {
            val pkg = ri.activityInfo?.packageName ?: continue
            byPkg.putIfAbsent(pkg, ri)
        }

        Log.i(
            TAG,
            "discover leanback=${leanbackHits.size} launcher=${launcherHits.size} unique=${byPkg.size}"
        )

        val self = context.packageName
        val entries = ArrayList<AppEntry>(byPkg.size)
        for ((pkg, ri) in byPkg) {
            if (pkg == self) continue
            val ai = ri.activityInfo ?: continue
            val label = ri.loadLabel(pm)?.toString() ?: pkg
            val update = try {
                pm.getPackageInfo(pkg, 0).lastUpdateTime
            } catch (_: Exception) {
                0L
            }
            entries += AppEntry(
                packageName = pkg,
                activityName = ai.name,
                label = label,
                lastUpdateTime = update,
                icon = null,
                kind = AppEntry.Kind.APP
            )
        }
        return entries.sortedBy { it.label.lowercase() }
    }

    private fun queryActivities(intent: Intent): List<ResolveInfo> {
        return try {
            val flags = if (Build.VERSION.SDK_INT >= 23) {
                PackageManager.MATCH_ALL
            } else {
                0
            }
            @Suppress("DEPRECATION")
            pm.queryIntentActivities(intent, flags)
        } catch (_: Exception) {
            emptyList()
        }
    }

    companion object {
        private const val TAG = "PureTV-Apps"
    }

    fun resolveIcon(entry: AppEntry): Drawable? {
        entry.icon?.let { return it }
        if (entry.kind != AppEntry.Kind.APP) {
            return entry.icon
        }
        val cached = app.iconCache.load(entry.packageName, entry.lastUpdateTime)
        if (cached != null) {
            entry.icon = cached
            return cached
        }
        return try {
            val riIcon = pm.getActivityIcon(
                ComponentName(entry.packageName, entry.activityName)
            )
            app.iconCache.saveAsync(entry.packageName, entry.lastUpdateTime, riIcon)
            entry.icon = riIcon
            riIcon
        } catch (_: Exception) {
            try {
                pm.getApplicationIcon(entry.packageName).also {
                    app.iconCache.saveAsync(entry.packageName, entry.lastUpdateTime, it)
                    entry.icon = it
                }
            } catch (_: Exception) {
                null
            }
        }
    }

    fun favoritesFirst(all: List<AppEntry>): Pair<List<AppEntry>, List<AppEntry>> {
        val order = app.favorites.orderedFavorites()
        if (order.isEmpty()) return emptyList<AppEntry>() to all
        val map = all.associateBy { it.packageName }
        val favs = order.mapNotNull { map[it] }
        val favSet = favs.map { it.packageName }.toSet()
        val rest = all.filter { it.packageName !in favSet }
        return favs to rest
    }
}
