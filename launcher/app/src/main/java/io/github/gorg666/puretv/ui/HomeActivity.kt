package io.github.gorg666.puretv.ui

import android.content.ComponentName
import android.content.Intent
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.view.KeyEvent
import android.view.View
import android.widget.TextView
import android.widget.Toast
import android.app.Activity
import androidx.recyclerview.widget.GridLayoutManager
import androidx.recyclerview.widget.RecyclerView
import io.github.gorg666.puretv.PureTvApp
import io.github.gorg666.puretv.R
import io.github.gorg666.puretv.data.AppEntry
import io.github.gorg666.puretv.data.AppRepository
import io.github.gorg666.puretv.data.HdmiRepository
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

/**
 * HOME launcher surface (Lite path for &lt;2 GB). Clock ticks only while resumed (60s).
 * No continuous redraw / animation loops while idle. Reload skipped if recently loaded.
 */
class HomeActivity : Activity() {
    private lateinit var appsRepo: AppRepository
    private lateinit var hdmiRepo: HdmiRepository
    private lateinit var favoritesAdapter: AppsAdapter
    private lateinit var appsAdapter: AppsAdapter
    private lateinit var inputsAdapter: AppsAdapter
    private lateinit var clockView: TextView
    private lateinit var sectionFavorites: View
    private lateinit var sectionInputs: View

    private val handler = Handler(Looper.getMainLooper())
    private val clockFormat = SimpleDateFormat("HH:mm", Locale.getDefault())
    private var clockRunning = false
    private var lastReloadMs = 0L
    private var forceReload = true

    private val clockTick = object : Runnable {
        override fun run() {
            if (!clockRunning) return
            clockView.text = clockFormat.format(Date())
            handler.postDelayed(this, 60_000L)
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_home)
        appsRepo = AppRepository(this)
        hdmiRepo = HdmiRepository(this)

        clockView = findViewById(R.id.clock)
        findViewById<TextView>(R.id.brand).text = getString(R.string.brand)
        findViewById<View>(R.id.btn_settings).setOnClickListener {
            startActivity(Intent(this, ShortcutsActivity::class.java))
        }
        findViewById<View>(R.id.btn_reorder).setOnClickListener {
            startActivity(Intent(this, ReorderActivity::class.java))
        }

        sectionFavorites = findViewById(R.id.section_favorites)
        sectionInputs = findViewById(R.id.section_inputs)

        val resolve = appsRepo::resolveIcon
        favoritesAdapter = AppsAdapter(::onAppClick, ::onAppLongClick, resolve)
        appsAdapter = AppsAdapter(::onAppClick, ::onAppLongClick, resolve)
        inputsAdapter = AppsAdapter(::onAppClick, { false }, resolve)

        bindGrid(R.id.grid_favorites, favoritesAdapter)
        bindGrid(R.id.grid_apps, appsAdapter)
        bindGrid(R.id.grid_inputs, inputsAdapter)
    }

    private fun bindGrid(id: Int, adapter: AppsAdapter) {
        val rv = findViewById<RecyclerView>(id)
        rv.layoutManager = GridLayoutManager(this, 5)
        rv.adapter = adapter
        rv.itemAnimator = null // avoid idle jank from item animations
        rv.setHasFixedSize(true)
    }

    override fun onResume() {
        super.onResume()
        val now = System.currentTimeMillis()
        if (forceReload || now - lastReloadMs > 30_000L) {
            reload()
            lastReloadMs = now
            forceReload = false
        }
        clockRunning = true
        clockTick.run()
    }

    override fun onPause() {
        clockRunning = false
        handler.removeCallbacks(clockTick)
        super.onPause()
    }

    private fun reload() {
        val all = appsRepo.loadLaunchableApps()
        val (favs, rest) = appsRepo.favoritesFirst(all)
        favoritesAdapter.submit(favs)
        sectionFavorites.visibility = if (favs.isEmpty()) View.GONE else View.VISIBLE
        appsAdapter.submit(rest)
        val inputs = hdmiRepo.inputs()
        inputsAdapter.submit(inputs)
        sectionInputs.visibility = if (inputs.isEmpty()) View.GONE else View.VISIBLE
    }

    private fun onAppClick(entry: AppEntry) {
        when (entry.kind) {
            AppEntry.Kind.HDMI -> {
                if (!hdmiRepo.launchInput(entry)) {
                    Toast.makeText(this, R.string.hdmi_open_failed, Toast.LENGTH_SHORT).show()
                }
            }
            AppEntry.Kind.SYSTEM, AppEntry.Kind.APP -> launchApp(entry)
        }
    }

    private fun onAppLongClick(entry: AppEntry): Boolean {
        if (entry.kind != AppEntry.Kind.APP) return false
        val app = application as PureTvApp
        val added = app.favorites.toggle(entry.packageName)
        Toast.makeText(
            this,
            if (added) R.string.favorite_added else R.string.favorite_removed,
            Toast.LENGTH_SHORT
        ).show()
        forceReload = true
        reload()
        lastReloadMs = System.currentTimeMillis()
        forceReload = false
        return true
    }

    private fun launchApp(entry: AppEntry) {
        try {
            val intent = Intent(Intent.ACTION_MAIN)
                .setComponent(ComponentName(entry.packageName, entry.activityName))
                .addCategory(Intent.CATEGORY_LAUNCHER)
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            startActivity(intent)
        } catch (_: Exception) {
            val launch = packageManager.getLeanbackLaunchIntentForPackage(entry.packageName)
                ?: packageManager.getLaunchIntentForPackage(entry.packageName)
            if (launch != null) startActivity(launch) else {
                Toast.makeText(this, R.string.launch_failed, Toast.LENGTH_SHORT).show()
            }
        }
    }

    override fun onKeyDown(keyCode: Int, event: KeyEvent?): Boolean {
        if (keyCode == KeyEvent.KEYCODE_MENU) {
            startActivity(Intent(this, ShortcutsActivity::class.java))
            return true
        }
        return super.onKeyDown(keyCode, event)
    }
}
