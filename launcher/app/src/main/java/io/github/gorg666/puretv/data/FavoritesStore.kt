package io.github.gorg666.puretv.data

import android.content.Context

/**
 * Persists favorite package order. Independent key/value store — no network.
 */
class FavoritesStore(context: Context) {
    private val prefs = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)

    fun orderedFavorites(): List<String> {
        val raw = prefs.getString(KEY_ORDER, "") ?: ""
        if (raw.isBlank()) return emptyList()
        return raw.split(SEP).filter { it.isNotBlank() }
    }

    fun setOrder(packages: List<String>) {
        prefs.edit().putString(KEY_ORDER, packages.joinToString(SEP)).apply()
    }

    fun toggle(packageName: String): Boolean {
        val list = orderedFavorites().toMutableList()
        val added = if (list.contains(packageName)) {
            list.remove(packageName)
            false
        } else {
            list.add(packageName)
            true
        }
        setOrder(list)
        return added
    }

    fun isFavorite(packageName: String): Boolean =
        orderedFavorites().contains(packageName)

    companion object {
        private const val PREFS = "puretv_favorites"
        private const val KEY_ORDER = "order"
        private const val SEP = "\u001f"
    }
}
