package io.github.gorg666.puretv.ui

import android.os.Bundle
import android.widget.Button
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.recyclerview.widget.ItemTouchHelper
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView
import io.github.gorg666.puretv.PureTvApp
import io.github.gorg666.puretv.R
import io.github.gorg666.puretv.data.AppEntry
import io.github.gorg666.puretv.data.AppRepository

class ReorderActivity : AppCompatActivity() {
    private val items = ArrayList<AppEntry>()
    private lateinit var adapter: AppsAdapter

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_reorder)

        val app = application as PureTvApp
        val all = AppRepository(this).loadLaunchableApps().associateBy { it.packageName }
        items.addAll(app.favorites.orderedFavorites().mapNotNull { all[it] })

        adapter = AppsAdapter(
            onClick = {},
            onLongClick = { false }
        )
        val rv = findViewById<RecyclerView>(R.id.list)
        rv.layoutManager = LinearLayoutManager(this, LinearLayoutManager.HORIZONTAL, false)
        rv.adapter = adapter
        rv.itemAnimator = null
        adapter.submit(items)

        val touch = ItemTouchHelper(object : ItemTouchHelper.SimpleCallback(
            ItemTouchHelper.LEFT or ItemTouchHelper.RIGHT, 0
        ) {
            override fun onMove(
                recyclerView: RecyclerView,
                viewHolder: RecyclerView.ViewHolder,
                target: RecyclerView.ViewHolder
            ): Boolean {
                val from = viewHolder.bindingAdapterPosition
                val to = target.bindingAdapterPosition
                if (from == RecyclerView.NO_POSITION || to == RecyclerView.NO_POSITION) return false
                val moved = items.removeAt(from)
                items.add(to, moved)
                adapter.submit(items.toList())
                return true
            }

            override fun onSwiped(viewHolder: RecyclerView.ViewHolder, direction: Int) = Unit
        })
        touch.attachToRecyclerView(rv)

        findViewById<Button>(R.id.btn_save).setOnClickListener {
            app.favorites.setOrder(items.map { it.packageName })
            Toast.makeText(this, R.string.order_saved, Toast.LENGTH_SHORT).show()
            finish()
        }
        findViewById<Button>(R.id.btn_cancel).setOnClickListener { finish() }
    }
}
