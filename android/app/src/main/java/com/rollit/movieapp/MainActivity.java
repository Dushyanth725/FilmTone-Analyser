package com.rollit.movieapp;

import android.os.Bundle;
import android.text.Editable;
import android.text.TextWatcher;
import android.view.View;
import android.widget.ProgressBar;
import android.widget.Toast;
import androidx.appcompat.app.AppCompatActivity;
import androidx.lifecycle.ViewModelProvider;
import androidx.recyclerview.widget.GridLayoutManager;
import androidx.recyclerview.widget.LinearLayoutManager;
import androidx.recyclerview.widget.RecyclerView;
import androidx.swiperefreshlayout.widget.SwipeRefreshLayout;
import com.google.android.material.bottomnavigation.BottomNavigationView;
import com.google.android.material.textfield.TextInputEditText;
import com.rollit.movieapp.data.model.Movie;
import com.rollit.movieapp.ui.adapters.MovieAdapter;
import com.rollit.movieapp.ui.main.MainViewModel;
import com.rollit.movieapp.ui.main.MainViewModelFactory;
import com.rollit.movieapp.utils.Extensions;

public class MainActivity extends AppCompatActivity {
    
    private MainViewModel viewModel;
    private MovieAdapter popularAdapter;
    private MovieAdapter trendingAdapter;
    private MovieAdapter topRatedAdapter;
    private MovieAdapter upcomingAdapter;
    
    private RecyclerView popularRecyclerView;
    private RecyclerView trendingRecyclerView;
    private RecyclerView topRatedRecyclerView;
    private RecyclerView upcomingRecyclerView;
    
    private ProgressBar progressBar;
    private SwipeRefreshLayout swipeRefreshLayout;
    private TextInputEditText searchEditText;
    private BottomNavigationView bottomNavigation;
    
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);
        
        initializeViews();
        setupViewModel();
        setupRecyclerViews();
        setupSearch();
        setupSwipeRefresh();
        setupBottomNavigation();
        observeViewModel();
    }
    
    private void initializeViews() {
        popularRecyclerView = findViewById(R.id.popularRecyclerView);
        trendingRecyclerView = findViewById(R.id.trendingRecyclerView);
        topRatedRecyclerView = findViewById(R.id.topRatedRecyclerView);
        upcomingRecyclerView = findViewById(R.id.upcomingRecyclerView);
        progressBar = findViewById(R.id.progressBar);
        swipeRefreshLayout = findViewById(R.id.swipeRefreshLayout);
        searchEditText = findViewById(R.id.searchEditText);
        bottomNavigation = findViewById(R.id.bottomNavigation);
    }
    
    private void setupViewModel() {
        MovieApplication app = (MovieApplication) getApplication();
        MainViewModelFactory factory = new MainViewModelFactory(app.getRepository());
        viewModel = new ViewModelProvider(this, factory).get(MainViewModel.class);
    }
    
    private void setupRecyclerViews() {
        // Popular Movies (Grid)
        popularAdapter = new MovieAdapter(
            this::onMovieClick,
            this::onFavoriteClick,
            this::onWatchlistClick
        );
        popularRecyclerView.setLayoutManager(new GridLayoutManager(this, 2));
        popularRecyclerView.setAdapter(popularAdapter);
        
        // Trending Movies (Horizontal)
        trendingAdapter = new MovieAdapter(this::onMovieClick);
        trendingRecyclerView.setLayoutManager(new LinearLayoutManager(this, LinearLayoutManager.HORIZONTAL, false));
        trendingRecyclerView.setAdapter(trendingAdapter);
        
        // Top Rated Movies (Horizontal)
        topRatedAdapter = new MovieAdapter(this::onMovieClick);
        topRatedRecyclerView.setLayoutManager(new LinearLayoutManager(this, LinearLayoutManager.HORIZONTAL, false));
        topRatedRecyclerView.setAdapter(topRatedAdapter);
        
        // Upcoming Movies (Horizontal)
        upcomingAdapter = new MovieAdapter(this::onMovieClick);
        upcomingRecyclerView.setLayoutManager(new LinearLayoutManager(this, LinearLayoutManager.HORIZONTAL, false));
        upcomingRecyclerView.setAdapter(upcomingAdapter);
    }
    
    private void setupSearch() {
        searchEditText.addTextChangedListener(new TextWatcher() {
            @Override
            public void beforeTextChanged(CharSequence s, int start, int count, int after) {}
            
            @Override
            public void onTextChanged(CharSequence s, int start, int before, int count) {
                String query = s.toString().trim();
                if (query.length() > 2) {
                    viewModel.searchMovies(query);
                }
            }
            
            @Override
            public void afterTextChanged(Editable s) {}
        });
    }
    
    private void setupSwipeRefresh() {
        swipeRefreshLayout.setOnRefreshListener(() -> {
            viewModel.refresh();
        });
        swipeRefreshLayout.setColorSchemeResources(R.color.accent_primary);
    }
    
    private void setupBottomNavigation() {
        bottomNavigation.setOnItemSelectedListener(item -> {
            int itemId = item.getItemId();
            if (itemId == R.id.nav_home) {
                // Already on home
                return true;
            } else if (itemId == R.id.nav_search) {
                // Focus search
                searchEditText.requestFocus();
                return true;
            } else if (itemId == R.id.nav_favorites) {
                // Show favorites
                showFavorites();
                return true;
            } else if (itemId == R.id.nav_watchlist) {
                // Show watchlist
                showWatchlist();
                return true;
            }
            return false;
        });
    }
    
    private void observeViewModel() {
        viewModel.getPopularMovies().observe(this, movies -> {
            if (movies != null) {
                popularAdapter.submitList(movies);
            }
        });
        
        viewModel.getTrendingMovies().observe(this, movies -> {
            if (movies != null) {
                trendingAdapter.submitList(movies);
            }
        });
        
        viewModel.getTopRatedMovies().observe(this, movies -> {
            if (movies != null) {
                topRatedAdapter.submitList(movies);
            }
        });
        
        viewModel.getUpcomingMovies().observe(this, movies -> {
            if (movies != null) {
                upcomingAdapter.submitList(movies);
            }
        });
        
        viewModel.getUiState().observe(this, uiState -> {
            if (uiState != null) {
                progressBar.setVisibility(uiState.isLoading() ? View.VISIBLE : View.GONE);
                swipeRefreshLayout.setRefreshing(uiState.isRefreshing());
            }
        });
        
        viewModel.getErrorMessage().observe(this, error -> {
            if (error != null && !error.isEmpty()) {
                Extensions.showToast(this, error, Toast.LENGTH_LONG);
                viewModel.clearError();
            }
        });
        
        viewModel.getSearchResults().observe(this, movies -> {
            if (movies != null && !movies.isEmpty()) {
                popularAdapter.submitList(movies);
            }
        });
    }
    
    private void onMovieClick(Movie movie) {
        // Handle movie click - navigate to details
        Extensions.showToast(this, "Opening " + movie.getTitle(), Toast.LENGTH_SHORT);
    }
    
    private void onFavoriteClick(Movie movie) {
        viewModel.toggleFavorite(movie);
        String message = movie.isFavorite() ? "Removed from favorites" : "Added to favorites";
        Extensions.showToast(this, message, Toast.LENGTH_SHORT);
    }
    
    private void onWatchlistClick(Movie movie) {
        viewModel.toggleWatchlist(movie);
        String message = movie.isWatchlist() ? "Removed from watchlist" : "Added to watchlist";
        Extensions.showToast(this, message, Toast.LENGTH_SHORT);
    }
    
    private void showFavorites() {
        viewModel.getFavoriteMovies().observe(this, movies -> {
            if (movies != null) {
                popularAdapter.submitList(movies);
                Extensions.showToast(this, "Showing favorites (" + movies.size() + ")", Toast.LENGTH_SHORT);
            }
        });
    }
    
    private void showWatchlist() {
        viewModel.getWatchlistMovies().observe(this, movies -> {
            if (movies != null) {
                popularAdapter.submitList(movies);
                Extensions.showToast(this, "Showing watchlist (" + movies.size() + ")", Toast.LENGTH_SHORT);
            }
        });
    }
}