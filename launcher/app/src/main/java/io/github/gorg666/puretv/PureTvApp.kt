package io.github.gorg666.puretv

import android.app.Application
import io.github.gorg666.puretv.cache.IconDiskCache
import io.github.gorg666.puretv.data.FavoritesStore

class PureTvApp : Application() {
    lateinit var favorites: FavoritesStore
        private set
    lateinit var iconCache: IconDiskCache
        private set

    override fun onCreate() {
        super.onCreate()
        favorites = FavoritesStore(this)
        iconCache = IconDiskCache(this)
    }
}
