package com.rollit.movieapp.ui.adapters

import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.ImageView
import android.widget.TextView
import androidx.recyclerview.widget.DiffUtil
import androidx.recyclerview.widget.ListAdapter
import androidx.recyclerview.widget.RecyclerView
import com.bumptech.glide.Glide
import com.bumptech.glide.load.resource.bitmap.RoundedCorners
import com.bumptech.glide.request.RequestOptions
import com.rollit.movieapp.R
import com.rollit.movieapp.data.model.Movie

class MovieAdapter(
    private val onMovieClick: (Movie) -> Unit,
    private val onFavoriteClick: (Movie) -> Unit = {},
    private val onWatchlistClick: (Movie) -> Unit = {}
) : ListAdapter<Movie, MovieAdapter.MovieViewHolder>(MovieDiffCallback()) {

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): MovieViewHolder {
        val view = LayoutInflater.from(parent.context)
            .inflate(R.layout.item_movie, parent, false)
        return MovieViewHolder(view)
    }

    override fun onBindViewHolder(holder: MovieViewHolder, position: Int) {
        val movie = getItem(position)
        holder.bind(movie)
    }

    inner class MovieViewHolder(itemView: View) : RecyclerView.ViewHolder(itemView) {
        private val posterImageView: ImageView = itemView.findViewById(R.id.posterImageView)
        private val titleTextView: TextView = itemView.findViewById(R.id.titleTextView)
        private val yearTextView: TextView = itemView.findViewById(R.id.yearTextView)
        private val ratingTextView: TextView = itemView.findViewById(R.id.ratingTextView)
        private val favoriteButton: ImageView = itemView.findViewById(R.id.favoriteButton)
        private val watchlistButton: ImageView = itemView.findViewById(R.id.watchlistButton)

        fun bind(movie: Movie) {
            titleTextView.text = movie.title
            yearTextView.text = movie.getReleaseYear()
            ratingTextView.text = "★ ${movie.getFormattedRating()}"

            // Load poster with Glide
            Glide.with(itemView.context)
                .load(movie.getPosterUrl())
                .apply(
                    RequestOptions()
                        .placeholder(R.drawable.ic_movie_placeholder)
                        .error(R.drawable.ic_movie_placeholder)
                        .transform(RoundedCorners(16))
                )
                .into(posterImageView)

            // Update favorite button
            favoriteButton.setImageResource(
                if (movie.isFavorite) R.drawable.ic_favorite_filled 
                else R.drawable.ic_favorite_outline
            )

            // Update watchlist button
            watchlistButton.setImageResource(
                if (movie.isWatchlist) R.drawable.ic_bookmark_filled 
                else R.drawable.ic_bookmark_outline
            )

            // Set click listeners
            itemView.setOnClickListener { onMovieClick(movie) }
            favoriteButton.setOnClickListener { onFavoriteClick(movie) }
            watchlistButton.setOnClickListener { onWatchlistClick(movie) }
        }
    }

    class MovieDiffCallback : DiffUtil.ItemCallback<Movie>() {
        override fun areItemsTheSame(oldItem: Movie, newItem: Movie): Boolean {
            return oldItem.id == newItem.id
        }

        override fun areContentsTheSame(oldItem: Movie, newItem: Movie): Boolean {
            return oldItem == newItem
        }
    }
}