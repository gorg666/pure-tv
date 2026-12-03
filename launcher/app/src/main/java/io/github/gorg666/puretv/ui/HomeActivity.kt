package io.github.gorg666.puretv.ui

import android.app.Activity
import android.content.BroadcastReceiver
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.view.KeyEvent
import android.view.View
import android.widget.TextView
import android.widget.Toast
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
 * HOME launcher surface (Lite). Clock ticks only while resumed (60s).
 * App list reloads on every resume and on package add/remove/change — no idle redraw loop.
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
    private lateinit var gridFavorites: RecyclerView
    private lateinit var gridApps: RecyclerView
    private lateinit var gridInputs: RecyclerView

    private val handler = Handler(Looper.getMainLooper())
    private val clockFormat = SimpleDateFormat("HH:mm", Locale.getDefault())
    private var clockRunning = false
    private var packageReceiverRegistered = false

    companion object {
        private const val GRID_COLS = 5
    }

    private val clockTick = object : Runnable {
        override fun run() {
            if (!clockRunning) return
            clockView.text = clockFormat.format(Date())
            handler.postDelayed(this, 60_000L)
        }
    }

    private val packageReceiver = object : BroadcastReceiver() {
        override fun onReceive(context: Context?, intent: Intent?) {
            // Install / uninstall / enable / update — refresh on next resume or immediately if visible
            reload()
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

        gridFavorites = bindGrid(R.id.grid_favorites, favoritesAdapter)
        gridApps = bindGrid(R.id.grid_apps, appsAdapter)
        gridInputs = bindGrid(R.id.grid_inputs, inputsAdapter)
    }

    private fun bindGrid(id: Int, adapter: AppsAdapter): RecyclerView {
        val rv = findViewById<RecyclerView>(id)
        rv.layoutManager = GridLayoutManager(this, GRID_COLS)
        rv.adapter = adapter
        rv.itemAnimator = null
        // Nested RV inside ScrollView: must size height to all rows or only the first row shows.
        rv.setHasFixedSize(false)
        rv.isNestedScrollingEnabled = false
        return rv
    }

    /** Expand grid height so every app tile is reachable via D-pad / ScrollView. */
    private fun expandGridHeight(rv: RecyclerView, count: Int) {
        val cols = GRID_COLS
        val rows = if (count <= 0) 0 else (count + cols - 1) / cols
        val tile = resources.getDimensionPixelSize(R.dimen.tile_size)
        val gap = resources.getDimensionPixelSize(R.dimen.tile_gap)
        // tile height ≈ icon+label+padding; use generous row pitch for 2-line labels
        val rowPitch = tile + gap * 2 + (resources.displayMetrics.density * 28).toInt()
        val lp = rv.layoutParams
        lp.height = if (rows == 0) 0 else rows * rowPitch
        rv.layoutParams = lp
        rv.requestLayout()
    }

    override fun onStart() {
        super.onStart()
        if (!packageReceiverRegistered) {
            val filter = IntentFilter().apply {
                addAction(Intent.ACTION_PACKAGE_ADDED)
                addAction(Intent.ACTION_PACKAGE_REMOVED)
                addAction(Intent.ACTION_PACKAGE_CHANGED)
                addAction(Intent.ACTION_PACKAGE_REPLACED)
                addDataScheme("package")
            }
            registerReceiver(packageReceiver, filter)
            packageReceiverRegistered = true
        }
    }

    override fun onStop() {
        if (packageReceiverRegistered) {
            try {
                unregisterReceiver(packageReceiver)
            } catch (_: Exception) {
            }
            packageReceiverRegistered = false
        }
        super.onStop()
    }

    override fun onResume() {
        super.onResume()
        reload()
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
        expandGridHeight(gridFavorites, favs.size)
        appsAdapter.submit(rest)
        expandGridHeight(gridApps, rest.size)
        val inputs = hdmiRepo.inputs()
        inputsAdapter.submit(inputs)
        sectionInputs.visibility = if (inputs.isEmpty()) View.GONE else View.VISIBLE
        expandGridHeight(gridInputs, inputs.size)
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
        reload()
        return true
    }

    private fun launchApp(entry: AppEntry) {
        val component = ComponentName(entry.packageName, entry.activityName)
        val attempts = listOf(
            Intent(Intent.ACTION_MAIN).setComponent(component).addCategory(Intent.CATEGORY_LEANBACK_LAUNCHER),
            Intent(Intent.ACTION_MAIN).setComponent(component).addCategory(Intent.CATEGORY_LAUNCHER),
            Intent(Intent.ACTION_MAIN).setComponent(component)
        )
        for (intent in attempts) {
            try {
                startActivity(intent)
                return
            } catch (_: Exception) {
            }
        }
        val launch = packageManager.getLeanbackLaunchIntentForPackage(entry.packageName)
            ?: packageManager.getLaunchIntentForPackage(entry.packageName)
        if (launch != null) {
            startActivity(launch)
        } else {
            Toast.makeText(this, R.string.launch_failed, Toast.LENGTH_SHORT).show()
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
