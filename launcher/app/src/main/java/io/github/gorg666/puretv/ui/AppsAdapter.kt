package io.github.gorg666.puretv.ui

import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.ImageView
import android.widget.TextView
import androidx.recyclerview.widget.RecyclerView
import io.github.gorg666.puretv.R
import io.github.gorg666.puretv.data.AppEntry
import io.github.gorg666.puretv.data.AppRepository

class AppsAdapter(
    private val onClick: (AppEntry) -> Unit,
    private val onLongClick: (AppEntry) -> Boolean,
    private val iconResolver: ((AppEntry) -> android.graphics.drawable.Drawable?)? = null
) : RecyclerView.Adapter<AppsAdapter.Holder>() {

    private val items = ArrayList<AppEntry>()

    fun submit(list: List<AppEntry>) {
        items.clear()
        items.addAll(list)
        notifyDataSetChanged()
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): Holder {
        val v = LayoutInflater.from(parent.context).inflate(R.layout.item_app_tile, parent, false)
        return Holder(v)
    }

    override fun onBindViewHolder(holder: Holder, position: Int) {
        val item = items[position]
        holder.label.text = item.label
        val icon = iconResolver?.invoke(item) ?: item.icon
        if (icon != null) holder.icon.setImageDrawable(icon)
        else holder.icon.setImageDrawable(null)
        holder.itemView.setOnClickListener { onClick(item) }
        holder.itemView.setOnLongClickListener { onLongClick(item) }
        holder.itemView.isFocusable = true
        holder.itemView.isFocusableInTouchMode = true
    }

    override fun getItemCount(): Int = items.size

    class Holder(v: View) : RecyclerView.ViewHolder(v) {
        val icon: ImageView = v.findViewById(R.id.icon)
        val label: TextView = v.findViewById(R.id.label)
    }
}
