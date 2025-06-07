package com.rollit.movieapp.data.database

import androidx.room.*
import com.rollit.movieapp.data.model.Movie
import kotlinx.coroutines.flow.Flow

@Dao
interface MovieDao {
    
    @Query("SELECT * FROM movies ORDER BY popularity DESC")
    fun getAllMovies(): Flow<List<Movie>>
    
    @Query("SELECT * FROM movies WHERE isFavorite = 1 ORDER BY lastUpdated DESC")
    fun getFavoriteMovies(): Flow<List<Movie>>
    
    @Query("SELECT * FROM movies WHERE isWatchlist = 1 ORDER BY lastUpdated DESC")
    fun getWatchlistMovies(): Flow<List<Movie>>
    
    @Query("SELECT * FROM movies WHERE id = :movieId")
    suspend fun getMovieById(movieId: Int): Movie?
    
    @Query("SELECT * FROM movies WHERE title LIKE '%' || :query || '%' OR overview LIKE '%' || :query || '%'")
    suspend fun searchMovies(query: String): List<Movie>
    
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertMovie(movie: Movie)
    
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertMovies(movies: List<Movie>)
    
    @Update
    suspend fun updateMovie(movie: Movie)
    
    @Delete
    suspend fun deleteMovie(movie: Movie)
    
    @Query("DELETE FROM movies WHERE isFavorite = 0 AND isWatchlist = 0")
    suspend fun clearCache()
    
    @Query("UPDATE movies SET isFavorite = :isFavorite WHERE id = :movieId")
    suspend fun updateFavoriteStatus(movieId: Int, isFavorite: Boolean)
    
    @Query("UPDATE movies SET isWatchlist = :isWatchlist WHERE id = :movieId")
    suspend fun updateWatchlistStatus(movieId: Int, isWatchlist: Boolean)
    
    @Query("SELECT COUNT(*) FROM movies WHERE isFavorite = 1")
    suspend fun getFavoriteCount(): Int
    
    @Query("SELECT COUNT(*) FROM movies WHERE isWatchlist = 1")
    suspend fun getWatchlistCount(): Int
    
    @Query("DELETE FROM movies WHERE lastUpdated < :threshold AND isFavorite = 0 AND isWatchlist = 0")
    suspend fun deleteOldCache(threshold: Long)
}