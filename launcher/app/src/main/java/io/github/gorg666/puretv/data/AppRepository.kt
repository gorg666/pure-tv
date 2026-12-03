package io.github.gorg666.puretv.data

import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.content.pm.ResolveInfo
import io.github.gorg666.puretv.PureTvApp

class AppRepository(private val context: Context) {
    private val pm: PackageManager = context.packageManager
    private val app = context.applicationContext as PureTvApp

    fun loadLaunchableApps(): List<AppEntry> {
        val leanback = Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LEANBACK_LAUNCHER)
        val launcher = Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER)

        val byKey = LinkedHashMap<String, ResolveInfo>()
        for (ri in pm.queryIntentActivities(leanback, 0)) {
            byKey[key(ri)] = ri
        }
        for (ri in pm.queryIntentActivities(launcher, 0)) {
            byKey.putIfAbsent(key(ri), ri)
        }

        val self = context.packageName
        val entries = ArrayList<AppEntry>(byKey.size)
        for (ri in byKey.values) {
            val pkg = ri.activityInfo.packageName
            if (pkg == self) continue
            val label = ri.loadLabel(pm)?.toString() ?: pkg
            val update = try {
                pm.getPackageInfo(pkg, 0).lastUpdateTime
            } catch (_: Exception) {
                0L
            }
            val cached = app.iconCache.load(pkg, update)
            val icon = cached ?: ri.loadIcon(pm)
            if (cached == null) {
                app.iconCache.saveAsync(pkg, update, icon)
            }
            entries += AppEntry(
                packageName = pkg,
                activityName = ri.activityInfo.name,
                label = label,
                lastUpdateTime = update,
                icon = icon,
                kind = AppEntry.Kind.APP
            )
        }
        return entries.sortedBy { it.label.lowercase() }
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

    private fun key(ri: ResolveInfo): String =
        ri.activityInfo.packageName + "/" + ri.activityInfo.name
}
