package com.rollit.movieapp.data.model

import android.os.Parcelable
import androidx.room.Entity
import androidx.room.PrimaryKey
import com.google.gson.annotations.SerializedName
import kotlinx.parcelize.Parcelize

@Parcelize
@Entity(tableName = "movies")
data class Movie(
    @PrimaryKey
    @SerializedName("id")
    val id: Int,
    
    @SerializedName("title")
    val title: String,
    
    @SerializedName("overview")
    val overview: String?,
    
    @SerializedName("poster_path")
    val posterPath: String?,
    
    @SerializedName("backdrop_path")
    val backdropPath: String?,
    
    @SerializedName("release_date")
    val releaseDate: String?,
    
    @SerializedName("vote_average")
    val voteAverage: Double,
    
    @SerializedName("vote_count")
    val voteCount: Int,
    
    @SerializedName("popularity")
    val popularity: Double,
    
    @SerializedName("genre_ids")
    val genreIds: List<Int>?,
    
    @SerializedName("adult")
    val adult: Boolean = false,
    
    @SerializedName("original_language")
    val originalLanguage: String?,
    
    @SerializedName("original_title")
    val originalTitle: String?,
    
    @SerializedName("video")
    val video: Boolean = false,
    
    // Additional fields for caching
    val isFavorite: Boolean = false,
    val isWatchlist: Boolean = false,
    val lastUpdated: Long = System.currentTimeMillis()
) : Parcelable {
    
    fun getPosterUrl(size: String = "w500"): String {
        return if (posterPath != null) {
            "https://image.tmdb.org/t/p/$size$posterPath"
        } else {
            "https://via.placeholder.com/500x750/333333/ffffff?text=No+Image"
        }
    }
    
    fun getBackdropUrl(size: String = "w1280"): String {
        return if (backdropPath != null) {
            "https://image.tmdb.org/t/p/$size$backdropPath"
        } else {
            "https://via.placeholder.com/1280x720/333333/ffffff?text=No+Image"
        }
    }
    
    fun getReleaseYear(): String {
        return releaseDate?.split("-")?.firstOrNull() ?: "Unknown"
    }
    
    fun getFormattedRating(): String {
        return String.format("%.1f", voteAverage)
    }
}

@Parcelize
data class MovieResponse(
    @SerializedName("page")
    val page: Int,
    
    @SerializedName("results")
    val results: List<Movie>,
    
    @SerializedName("total_pages")
    val totalPages: Int,
    
    @SerializedName("total_results")
    val totalResults: Int
) : Parcelable

@Parcelize
data class Genre(
    @SerializedName("id")
    val id: Int,
    
    @SerializedName("name")
    val name: String
) : Parcelable

@Parcelize
data class GenreResponse(
    @SerializedName("genres")
    val genres: List<Genre>
) : Parcelable