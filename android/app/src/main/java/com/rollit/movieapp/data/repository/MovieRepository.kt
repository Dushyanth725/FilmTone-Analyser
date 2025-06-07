package com.rollit.movieapp.data.repository

import com.rollit.movieapp.BuildConfig
import com.rollit.movieapp.data.database.MovieDao
import com.rollit.movieapp.data.model.Movie
import com.rollit.movieapp.data.model.MovieResponse
import com.rollit.movieapp.data.network.TmdbApiService
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.firstOrNull
import retrofit2.Response

class MovieRepository(
    private val apiService: TmdbApiService,
    private val movieDao: MovieDao
) {
    
    private val apiKey = BuildConfig.TMDB_API_KEY
    
    // Cache management
    private val cacheValidityDuration = 6 * 60 * 60 * 1000L // 6 hours
    
    suspend fun getPopularMovies(page: Int = 1, forceRefresh: Boolean = false): Result<MovieResponse> {
        return try {
            // Try cache first if not forcing refresh
            if (!forceRefresh) {
                val cachedMovies = movieDao.getAllMovies().firstOrNull()
                if (!cachedMovies.isNullOrEmpty() && isCacheValid(cachedMovies.first().lastUpdated)) {
                    return Result.success(
                        MovieResponse(
                            page = page,
                            results = cachedMovies,
                            totalPages = 1,
                            totalResults = cachedMovies.size
                        )
                    )
                }
            }
            
            val response = apiService.getPopularMovies(apiKey, page)
            if (response.isSuccessful) {
                response.body()?.let { movieResponse ->
                    // Cache the movies
                    val moviesWithTimestamp = movieResponse.results.map { movie ->
                        movie.copy(lastUpdated = System.currentTimeMillis())
                    }
                    movieDao.insertMovies(moviesWithTimestamp)
                    Result.success(movieResponse)
                } ?: Result.failure(Exception("Empty response body"))
            } else {
                Result.failure(Exception("API Error: ${response.code()} ${response.message()}"))
            }
        } catch (e: Exception) {
            // Fallback to cache if network fails
            val cachedMovies = movieDao.getAllMovies().firstOrNull()
            if (!cachedMovies.isNullOrEmpty()) {
                Result.success(
                    MovieResponse(
                        page = page,
                        results = cachedMovies,
                        totalPages = 1,
                        totalResults = cachedMovies.size
                    )
                )
            } else {
                Result.failure(e)
            }
        }
    }
    
    suspend fun getTopRatedMovies(page: Int = 1): Result<MovieResponse> {
        return try {
            val response = apiService.getTopRatedMovies(apiKey, page)
            if (response.isSuccessful) {
                response.body()?.let { movieResponse ->
                    val moviesWithTimestamp = movieResponse.results.map { movie ->
                        movie.copy(lastUpdated = System.currentTimeMillis())
                    }
                    movieDao.insertMovies(moviesWithTimestamp)
                    Result.success(movieResponse)
                } ?: Result.failure(Exception("Empty response body"))
            } else {
                Result.failure(Exception("API Error: ${response.code()} ${response.message()}"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
    
    suspend fun getUpcomingMovies(page: Int = 1): Result<MovieResponse> {
        return try {
            val response = apiService.getUpcomingMovies(apiKey, page)
            if (response.isSuccessful) {
                response.body()?.let { movieResponse ->
                    val moviesWithTimestamp = movieResponse.results.map { movie ->
                        movie.copy(lastUpdated = System.currentTimeMillis())
                    }
                    movieDao.insertMovies(moviesWithTimestamp)
                    Result.success(movieResponse)
                } ?: Result.failure(Exception("Empty response body"))
            } else {
                Result.failure(Exception("API Error: ${response.code()} ${response.message()}"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
    
    suspend fun getNowPlayingMovies(page: Int = 1): Result<MovieResponse> {
        return try {
            val response = apiService.getNowPlayingMovies(apiKey, page)
            if (response.isSuccessful) {
                response.body()?.let { movieResponse ->
                    val moviesWithTimestamp = movieResponse.results.map { movie ->
                        movie.copy(lastUpdated = System.currentTimeMillis())
                    }
                    movieDao.insertMovies(moviesWithTimestamp)
                    Result.success(movieResponse)
                } ?: Result.failure(Exception("Empty response body"))
            } else {
                Result.failure(Exception("API Error: ${response.code()} ${response.message()}"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
    
    suspend fun getTrendingMovies(page: Int = 1): Result<MovieResponse> {
        return try {
            val response = apiService.getTrendingMovies(apiKey, page)
            if (response.isSuccessful) {
                response.body()?.let { movieResponse ->
                    val moviesWithTimestamp = movieResponse.results.map { movie ->
                        movie.copy(lastUpdated = System.currentTimeMillis())
                    }
                    movieDao.insertMovies(moviesWithTimestamp)
                    Result.success(movieResponse)
                } ?: Result.failure(Exception("Empty response body"))
            } else {
                Result.failure(Exception("API Error: ${response.code()} ${response.message()}"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
    
    suspend fun searchMovies(query: String, page: Int = 1): Result<MovieResponse> {
        return try {
            // Try local search first
            val localResults = movieDao.searchMovies(query)
            if (localResults.isNotEmpty()) {
                return Result.success(
                    MovieResponse(
                        page = 1,
                        results = localResults,
                        totalPages = 1,
                        totalResults = localResults.size
                    )
                )
            }
            
            // If no local results, search online
            val response = apiService.searchMovies(apiKey, query, page)
            if (response.isSuccessful) {
                response.body()?.let { movieResponse ->
                    val moviesWithTimestamp = movieResponse.results.map { movie ->
                        movie.copy(lastUpdated = System.currentTimeMillis())
                    }
                    movieDao.insertMovies(moviesWithTimestamp)
                    Result.success(movieResponse)
                } ?: Result.failure(Exception("Empty response body"))
            } else {
                Result.failure(Exception("API Error: ${response.code()} ${response.message()}"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
    
    suspend fun getSimilarMovies(movieId: Int, page: Int = 1): Result<MovieResponse> {
        return try {
            val response = apiService.getSimilarMovies(movieId, apiKey, page)
            if (response.isSuccessful) {
                response.body()?.let { movieResponse ->
                    val moviesWithTimestamp = movieResponse.results.map { movie ->
                        movie.copy(lastUpdated = System.currentTimeMillis())
                    }
                    movieDao.insertMovies(moviesWithTimestamp)
                    Result.success(movieResponse)
                } ?: Result.failure(Exception("Empty response body"))
            } else {
                Result.failure(Exception("API Error: ${response.code()} ${response.message()}"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
    
    suspend fun getRecommendedMovies(movieId: Int, page: Int = 1): Result<MovieResponse> {
        return try {
            val response = apiService.getRecommendedMovies(movieId, apiKey, page)
            if (response.isSuccessful) {
                response.body()?.let { movieResponse ->
                    val moviesWithTimestamp = movieResponse.results.map { movie ->
                        movie.copy(lastUpdated = System.currentTimeMillis())
                    }
                    movieDao.insertMovies(moviesWithTimestamp)
                    Result.success(movieResponse)
                } ?: Result.failure(Exception("Empty response body"))
            } else {
                Result.failure(Exception("API Error: ${response.code()} ${response.message()}"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
    
    // Local database operations
    fun getFavoriteMovies(): Flow<List<Movie>> = movieDao.getFavoriteMovies()
    
    fun getWatchlistMovies(): Flow<List<Movie>> = movieDao.getWatchlistMovies()
    
    suspend fun toggleFavorite(movieId: Int): Boolean {
        val movie = movieDao.getMovieById(movieId)
        return if (movie != null) {
            val newFavoriteStatus = !movie.isFavorite
            movieDao.updateFavoriteStatus(movieId, newFavoriteStatus)
            newFavoriteStatus
        } else {
            false
        }
    }
    
    suspend fun toggleWatchlist(movieId: Int): Boolean {
        val movie = movieDao.getMovieById(movieId)
        return if (movie != null) {
            val newWatchlistStatus = !movie.isWatchlist
            movieDao.updateWatchlistStatus(movieId, newWatchlistStatus)
            newWatchlistStatus
        } else {
            false
        }
    }
    
    suspend fun clearOldCache() {
        val threshold = System.currentTimeMillis() - (7 * 24 * 60 * 60 * 1000L) // 7 days
        movieDao.deleteOldCache(threshold)
    }
    
    private fun isCacheValid(timestamp: Long): Boolean {
        return System.currentTimeMillis() - timestamp < cacheValidityDuration
    }
}