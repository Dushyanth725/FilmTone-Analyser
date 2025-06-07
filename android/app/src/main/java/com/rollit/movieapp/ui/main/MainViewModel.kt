package com.rollit.movieapp.ui.main

import androidx.lifecycle.LiveData
import androidx.lifecycle.MutableLiveData
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.rollit.movieapp.data.model.Movie
import com.rollit.movieapp.data.model.MovieResponse
import com.rollit.movieapp.data.repository.MovieRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

class MainViewModel(private val repository: MovieRepository) : ViewModel() {

    private val _uiState = MutableStateFlow(UiState())
    val uiState: StateFlow<UiState> = _uiState.asStateFlow()

    private val _popularMovies = MutableLiveData<List<Movie>>()
    val popularMovies: LiveData<List<Movie>> = _popularMovies

    private val _topRatedMovies = MutableLiveData<List<Movie>>()
    val topRatedMovies: LiveData<List<Movie>> = _topRatedMovies

    private val _upcomingMovies = MutableLiveData<List<Movie>>()
    val upcomingMovies: LiveData<List<Movie>> = _upcomingMovies

    private val _nowPlayingMovies = MutableLiveData<List<Movie>>()
    val nowPlayingMovies: LiveData<List<Movie>> = _nowPlayingMovies

    private val _trendingMovies = MutableLiveData<List<Movie>>()
    val trendingMovies: LiveData<List<Movie>> = _trendingMovies

    private val _searchResults = MutableLiveData<List<Movie>>()
    val searchResults: LiveData<List<Movie>> = _searchResults

    private val _favoriteMovies = MutableLiveData<List<Movie>>()
    val favoriteMovies: LiveData<List<Movie>> = _favoriteMovies

    private val _watchlistMovies = MutableLiveData<List<Movie>>()
    val watchlistMovies: LiveData<List<Movie>> = _watchlistMovies

    private val _errorMessage = MutableLiveData<String>()
    val errorMessage: LiveData<String> = _errorMessage

    data class UiState(
        val isLoading: Boolean = false,
        val isRefreshing: Boolean = false,
        val currentPage: Int = 1,
        val hasMorePages: Boolean = true
    )

    init {
        loadInitialData()
        observeFavorites()
        observeWatchlist()
    }

    private fun loadInitialData() {
        loadPopularMovies()
        loadTrendingMovies()
        loadTopRatedMovies()
        loadUpcomingMovies()
        loadNowPlayingMovies()
    }

    fun loadPopularMovies(forceRefresh: Boolean = false) {
        viewModelScope.launch {
            _uiState.value = _uiState.value.copy(isLoading = true)
            
            repository.getPopularMovies(forceRefresh = forceRefresh)
                .onSuccess { response ->
                    _popularMovies.value = response.results
                    _uiState.value = _uiState.value.copy(
                        isLoading = false,
                        hasMorePages = response.page < response.totalPages
                    )
                }
                .onFailure { exception ->
                    _errorMessage.value = exception.message ?: "Unknown error occurred"
                    _uiState.value = _uiState.value.copy(isLoading = false)
                }
        }
    }

    fun loadTrendingMovies() {
        viewModelScope.launch {
            repository.getTrendingMovies()
                .onSuccess { response ->
                    _trendingMovies.value = response.results
                }
                .onFailure { exception ->
                    _errorMessage.value = exception.message ?: "Failed to load trending movies"
                }
        }
    }

    fun loadTopRatedMovies() {
        viewModelScope.launch {
            repository.getTopRatedMovies()
                .onSuccess { response ->
                    _topRatedMovies.value = response.results
                }
                .onFailure { exception ->
                    _errorMessage.value = exception.message ?: "Failed to load top rated movies"
                }
        }
    }

    fun loadUpcomingMovies() {
        viewModelScope.launch {
            repository.getUpcomingMovies()
                .onSuccess { response ->
                    _upcomingMovies.value = response.results
                }
                .onFailure { exception ->
                    _errorMessage.value = exception.message ?: "Failed to load upcoming movies"
                }
        }
    }

    fun loadNowPlayingMovies() {
        viewModelScope.launch {
            repository.getNowPlayingMovies()
                .onSuccess { response ->
                    _nowPlayingMovies.value = response.results
                }
                .onFailure { exception ->
                    _errorMessage.value = exception.message ?: "Failed to load now playing movies"
                }
        }
    }

    fun searchMovies(query: String) {
        if (query.isBlank()) {
            _searchResults.value = emptyList()
            return
        }

        viewModelScope.launch {
            _uiState.value = _uiState.value.copy(isLoading = true)
            
            repository.searchMovies(query)
                .onSuccess { response ->
                    _searchResults.value = response.results
                    _uiState.value = _uiState.value.copy(isLoading = false)
                }
                .onFailure { exception ->
                    _errorMessage.value = exception.message ?: "Search failed"
                    _uiState.value = _uiState.value.copy(isLoading = false)
                }
        }
    }

    fun toggleFavorite(movie: Movie) {
        viewModelScope.launch {
            repository.toggleFavorite(movie.id)
        }
    }

    fun toggleWatchlist(movie: Movie) {
        viewModelScope.launch {
            repository.toggleWatchlist(movie.id)
        }
    }

    fun refresh() {
        _uiState.value = _uiState.value.copy(isRefreshing = true)
        loadInitialData()
        _uiState.value = _uiState.value.copy(isRefreshing = false)
    }

    private fun observeFavorites() {
        viewModelScope.launch {
            repository.getFavoriteMovies().collect { movies ->
                _favoriteMovies.value = movies
            }
        }
    }

    private fun observeWatchlist() {
        viewModelScope.launch {
            repository.getWatchlistMovies().collect { movies ->
                _watchlistMovies.value = movies
            }
        }
    }

    fun clearError() {
        _errorMessage.value = null
    }
}