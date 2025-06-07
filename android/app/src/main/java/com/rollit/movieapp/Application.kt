package com.rollit.movieapp

import android.app.Application
import androidx.multidex.MultiDexApplication
import com.rollit.movieapp.data.database.MovieDatabase
import com.rollit.movieapp.data.network.NetworkModule
import com.rollit.movieapp.data.repository.MovieRepository

class MovieApplication : MultiDexApplication() {
    
    // Database
    val database by lazy { MovieDatabase.getDatabase(this) }
    
    // Network
    private val okHttpClient by lazy { NetworkModule.provideOkHttpClient(cacheDir) }
    private val retrofit by lazy { NetworkModule.provideRetrofit(okHttpClient) }
    private val apiService by lazy { NetworkModule.provideTmdbApiService(retrofit) }
    
    // Repository
    val repository by lazy { MovieRepository(apiService, database.movieDao()) }
    
    override fun onCreate() {
        super.onCreate()
        
        // Initialize any required components
        initializeApp()
    }
    
    private fun initializeApp() {
        // Clear old cache on app start
        Thread {
            database.movieDao().deleteOldCache(
                System.currentTimeMillis() - (7 * 24 * 60 * 60 * 1000L)
            )
        }.start()
    }
}