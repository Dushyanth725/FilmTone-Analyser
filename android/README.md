# ROLLIT Movie App - Android Project

A fast-loading Android movie recommendation app with TMDB integration, featuring intelligent caching, offline support, and Netflix-inspired UI design.

## Features

### 🎬 Core Features
- **Real-time TMDB Integration**: Live movie data from The Movie Database API
- **Intelligent Caching**: Room database with smart cache management
- **Fast Loading**: Optimized image loading with Glide and progressive enhancement
- **Offline Support**: Cached data available without internet connection
- **Search & Discovery**: Real-time search with local and remote results
- **Favorites & Watchlist**: Persistent user collections
- **Material Design 3**: Modern, Netflix-inspired dark theme UI

### ⚡ Performance Optimizations
- **Multi-level Caching**: HTTP cache + Room database + Memory cache
- **Image Optimization**: WebP support, progressive loading, placeholder handling
- **Network Efficiency**: Request deduplication, intelligent retry logic
- **Memory Management**: Efficient RecyclerView with ViewHolder pattern
- **Background Processing**: WorkManager for cache cleanup and sync

### 🔧 Technical Stack
- **Language**: Kotlin + Java hybrid
- **Architecture**: MVVM with Repository pattern
- **Database**: Room (SQLite) for local storage
- **Networking**: Retrofit + OkHttp with intelligent caching
- **Image Loading**: Glide with transformations
- **UI Components**: Material Design Components, RecyclerView, ViewBinding
- **Async Processing**: Coroutines + LiveData + Flow

## Project Structure

```
android/
├── app/
│   ├── build.gradle                 # App-level build configuration
│   ├── proguard-rules.pro          # ProGuard rules for release builds
│   └── src/main/
│       ├── AndroidManifest.xml     # App permissions and components
│       ├── java/com/rollit/movieapp/
│       │   ├── Application.kt       # App initialization
│       │   ├── MainActivity.java    # Main activity
│       │   ├── data/
│       │   │   ├── model/          # Data models (Movie, Genre, etc.)
│       │   │   ├── network/        # API service and network config
│       │   │   ├── database/       # Room database and DAOs
│       │   │   └── repository/     # Repository pattern implementation
│       │   ├── ui/
│       │   │   ├── adapters/       # RecyclerView adapters
│       │   │   └── main/          # ViewModels and UI logic
│       │   └── utils/             # Helper classes and extensions
│       └── res/
│           ├── layout/            # XML layouts
│           ├── values/            # Colors, strings, themes
│           ├── drawable/          # Vector icons and drawables
│           ├── menu/             # Navigation menus
│           └── xml/              # Network config, file paths
├── build.gradle                   # Project-level build configuration
├── gradle.properties             # Gradle properties
├── settings.gradle               # Project settings
└── gradlew                      # Gradle wrapper script
```

## Setup Instructions

### Prerequisites
- Android Studio Arctic Fox or later
- JDK 17 or higher
- Android SDK API 21+ (minimum) / API 34 (target)
- Git for version control

### Installation Steps

1. **Clone/Download the Project**
   ```bash
   # If using Git
   git clone <repository-url>
   cd android
   
   # Or download and extract the project ZIP
   ```

2. **Open in Android Studio**
   - Open Android Studio
   - Select "Open an existing project"
   - Navigate to the `android` folder
   - Click "OK" to open the project

3. **Sync Project**
   - Android Studio will automatically prompt to sync
   - Click "Sync Now" or go to File > Sync Project with Gradle Files
   - Wait for all dependencies to download

4. **Configure API Key** (Already included)
   - TMDB API key is pre-configured in `build.gradle`
   - Key: `05587a49fa63b39cc7421e2d3ca73bf9`
   - No additional setup required

5. **Build the Project**
   ```bash
   # Clean and build
   ./gradlew clean build
   
   # Or use Android Studio Build menu
   Build > Make Project (Ctrl+F9)
   ```

## Building APK

### Debug APK (for testing)
```bash
# Command line
./gradlew assembleDebug

# Output: app/build/outputs/apk/debug/app-debug.apk
```

### Release APK (optimized)
```bash
# Command line
./gradlew assembleRelease

# Output: app/build/outputs/apk/release/app-release.apk
```

### Using Android Studio
1. Go to **Build > Build Bundle(s) / APK(s) > Build APK(s)**
2. Wait for build completion
3. Click "locate" to find the APK file
4. APK will be in `app/build/outputs/apk/`

## Performance Features

### Caching Strategy
- **HTTP Cache**: 50MB disk cache for network requests
- **Database Cache**: Room database for persistent storage
- **Image Cache**: Glide handles memory and disk caching
- **Smart Invalidation**: 6-hour cache validity with fallback

### Network Optimization
- **Connection Pooling**: Reuses HTTP connections
- **Request Deduplication**: Prevents duplicate API calls
- **Retry Logic**: Automatic retry with exponential backoff
- **Error Handling**: Graceful degradation to cached data

### Memory Management
- **Efficient Adapters**: DiffUtil for smart list updates
- **Image Optimization**: Progressive loading with placeholders
- **Memory Leak Prevention**: Proper lifecycle management
- **Background Processing**: WorkManager for heavy operations

## App Features

### Movie Discovery
- **Trending Movies**: Daily and weekly trending content
- **Popular Movies**: Most popular movies worldwide
- **Top Rated**: Highest rated movies by critics and users
- **Upcoming**: Soon-to-be-released movies
- **Now Playing**: Currently in theaters

### Search & Filtering
- **Real-time Search**: Instant results as you type
- **Local Search**: Searches cached movies first
- **Remote Search**: Falls back to TMDB API
- **Smart Suggestions**: Based on user history

### User Collections
- **Favorites**: Heart icon to add/remove favorites
- **Watchlist**: Bookmark icon for movies to watch later
- **Persistent Storage**: Survives app restarts
- **Fast Access**: Bottom navigation for quick access

### UI/UX Features
- **Dark Theme**: Netflix-inspired color scheme
- **Material Design**: Modern Android UI guidelines
- **Smooth Animations**: Lottie animations and transitions
- **Responsive Layout**: Adapts to different screen sizes
- **Swipe to Refresh**: Pull down to refresh content

## Troubleshooting

### Common Issues

1. **Build Errors**
   - Ensure JDK 17 is installed and configured
   - Clear cache: `./gradlew clean`
   - Invalidate caches in Android Studio

2. **Network Issues**
   - Check internet connection
   - Verify TMDB API is accessible
   - Clear app data if persistent issues

3. **Performance Issues**
   - Clear app cache in Settings
   - Restart the app
   - Check available storage space

### Debug Commands
```bash
# Check dependencies
./gradlew dependencies

# Run tests
./gradlew test

# Generate APK with verbose output
./gradlew assembleDebug --info

# Check for outdated dependencies
./gradlew dependencyUpdates
```

## API Integration

### TMDB API Endpoints Used
- `/movie/popular` - Popular movies
- `/movie/top_rated` - Top rated movies
- `/movie/upcoming` - Upcoming releases
- `/movie/now_playing` - Now playing
- `/search/movie` - Movie search
- `/trending/movie/day` - Daily trending
- `/genre/movie/list` - Movie genres

### Rate Limiting
- TMDB allows 40 requests per 10 seconds
- App implements intelligent caching to minimize API calls
- Offline mode available with cached data

## Contributing

### Code Style
- Follow Android Kotlin Style Guide
- Use meaningful variable names
- Add comments for complex logic
- Maintain consistent formatting

### Pull Request Process
1. Fork the repository
2. Create feature branch
3. Implement changes with tests
4. Submit pull request with description

## License

This project is created for educational purposes. TMDB API usage follows their terms of service.

## Support

For issues or questions:
1. Check this README for common solutions
2. Review Android Studio build logs
3. Verify internet connection and API access
4. Clear cache and restart if needed

---

**Built with ❤️ for movie enthusiasts**