import os
import requests
import logging
import time
from typing import List, Dict, Optional
from requests.adapters import HTTPAdapter

class TMDBService:
    def __init__(self):
        # Get API key from environment or use the provided one
        self.api_key = os.environ.get('TMDB_API_KEY') or "05587a49bd4890a9630d6c0e544e0f6f"
        self.base_url = 'https://api.themoviedb.org/3'
        self.image_base_url = 'https://image.tmdb.org/t/p/w500'
        
        # Create a session with enhanced connection handling
        self.session = requests.Session()
        
        # Set up connection pooling and keep-alive
        adapter = HTTPAdapter(
            pool_connections=20, 
            pool_maxsize=20,
            pool_block=False
        )
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)
        
        # Set default headers to avoid detection as bot
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'application/json',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive'
        })
        
        logging.info(f"TMDB Service initialized with API key: {self.api_key[:8]}...")
    
    def _make_request(self, endpoint: str, params: Optional[Dict] = None) -> Optional[Dict]:
        """Make a request to TMDB API with enhanced retry logic and timeout"""
        max_retries = 3
        base_delay = 1.0  # Start with 1 second delay
        
        for attempt in range(max_retries):
            try:
                if params is None:
                    params = {}
                params['api_key'] = self.api_key
                
                url = f"{self.base_url}/{endpoint}"
                logging.debug(f"Making TMDB request to: {url} (attempt {attempt + 1}/{max_retries})")
                
                # Progressive delay to avoid rate limiting
                if attempt > 0:
                    delay = base_delay * (2 ** attempt)  # Exponential backoff
                    logging.info(f"Waiting {delay} seconds before retry...")
                    time.sleep(delay)
                else:
                    # Small delay even on first attempt
                    time.sleep(0.2)
                
                # Use session with enhanced timeout
                response = self.session.get(url, params=params, timeout=15)
                response.raise_for_status()
                
                # Log successful request
                logging.debug(f"TMDB API request successful for endpoint: {endpoint}")
                return response.json()
                
            except requests.exceptions.Timeout:
                logging.warning(f"TMDB API request timed out for endpoint: {endpoint} (attempt {attempt + 1})")
                if attempt == max_retries - 1:
                    logging.error(f"TMDB API request failed after {max_retries} timeout attempts: {endpoint}")
                    return None
                    
            except requests.exceptions.ConnectionError as e:
                logging.warning(f"TMDB API connection error for endpoint {endpoint} (attempt {attempt + 1}): {e}")
                if attempt == max_retries - 1:
                    logging.error(f"TMDB API connection failed after {max_retries} attempts: {endpoint}")
                    return None
                    
            except requests.exceptions.HTTPError as e:
                if e.response.status_code == 429:  # Rate limited
                    logging.warning(f"TMDB API rate limited, waiting longer... (attempt {attempt + 1})")
                    time.sleep(base_delay * 3)  # Wait longer for rate limit
                    if attempt == max_retries - 1:
                        logging.error(f"TMDB API rate limit exceeded for endpoint: {endpoint}")
                        return None
                else:
                    logging.error(f"TMDB API HTTP error for endpoint {endpoint}: {e}")
                    return None
                    
            except requests.exceptions.RequestException as e:
                logging.warning(f"TMDB API request error for endpoint {endpoint} (attempt {attempt + 1}): {e}")
                if attempt == max_retries - 1:
                    logging.error(f"TMDB API request failed after {max_retries} attempts: {endpoint}")
                    return None
                    
            except Exception as e:
                logging.error(f"Unexpected error in TMDB request for endpoint {endpoint}: {e}")
                return None
        
        return None
    
    def get_trending_movies(self, time_window: str = 'day') -> List[Dict]:
        """Get trending movies"""
        try:
            data = self._make_request(f'trending/movie/{time_window}')
            if data and 'results' in data:
                movies = data['results'][:20]
                for movie in movies:
                    if movie.get('poster_path'):
                        movie['poster_url'] = f"{self.image_base_url}{movie['poster_path']}"
                logging.info(f"Retrieved {len(movies)} trending movies")
                return movies
            return []
        except Exception as e:
            logging.error(f"Error getting trending movies: {e}")
            return []
    
    def search_movies(self, query: str) -> List[Dict]:
        """Search for movies by title"""
        if not query:
            return []
        
        try:
            params = {'query': query, 'page': 1}
            data = self._make_request('search/movie', params)
            
            if data and 'results' in data:
                movies = data['results'][:20]
                for movie in movies:
                    if movie.get('poster_path'):
                        movie['poster_url'] = f"{self.image_base_url}{movie['poster_path']}"
                logging.info(f"Found {len(movies)} movies for query: {query}")
                return movies
            return []
        except Exception as e:
            logging.error(f"Error searching movies: {e}")
            return []
    
    def get_movie_details(self, movie_id: int) -> Optional[Dict]:
        """Get detailed information about a specific movie"""
        try:
            movie_data = self._make_request(f'movie/{movie_id}')
            if not movie_data:
                return None
            
            # Get credits
            credits_data = self._make_request(f'movie/{movie_id}/credits')
            
            # Enhance movie data
            if movie_data.get('poster_path'):
                movie_data['poster_url'] = f"{self.image_base_url}{movie_data['poster_path']}"
            
            if movie_data.get('backdrop_path'):
                movie_data['backdrop_url'] = f"https://image.tmdb.org/t/p/w1280{movie_data['backdrop_path']}"
            
            # Add cast and crew info
            if credits_data:
                movie_data['cast'] = credits_data.get('cast', [])[:10]
                crew = credits_data.get('crew', [])
                movie_data['director'] = next((person['name'] for person in crew if person['job'] == 'Director'), 'Unknown')
                movie_data['crew'] = crew
            
            return movie_data
        except Exception as e:
            logging.error(f"Error getting movie details: {e}")
            return None
    
    def get_similar_movies(self, movie_id: int) -> List[Dict]:
        """Get movies similar to a given movie"""
        try:
            data = self._make_request(f'movie/{movie_id}/similar')
            if data and 'results' in data:
                movies = data['results'][:10]
                for movie in movies:
                    if movie.get('poster_path'):
                        movie['poster_url'] = f"{self.image_base_url}{movie['poster_path']}"
                return movies
            return []
        except Exception as e:
            logging.error(f"Error getting similar movies: {e}")
            return []
    
    def get_movies_by_genre(self, genre_ids: List[int], page: int = 1) -> List[Dict]:
        """Get movies by genre IDs"""
        if not genre_ids:
            return []
        
        try:
            params = {
                'with_genres': ','.join(map(str, genre_ids)),
                'page': page,
                'sort_by': 'popularity.desc'
            }
            
            data = self._make_request('discover/movie', params)
            if data and 'results' in data:
                movies = data['results']
                for movie in movies:
                    if movie.get('poster_path'):
                        movie['poster_url'] = f"{self.image_base_url}{movie['poster_path']}"
                return movies
            return []
        except Exception as e:
            logging.error(f"Error getting movies by genre: {e}")
            return []
    
    def search_by_person(self, person_name: str) -> List[Dict]:
        """Search for movies by actor or director name"""
        if not person_name:
            return []
        
        try:
            # First, search for the person
            person_data = self._make_request('search/person', {'query': person_name})
            if not person_data or not person_data.get('results'):
                return []
            
            person_id = person_data['results'][0]['id']
            
            # Get movies for this person
            credits_data = self._make_request(f'person/{person_id}/movie_credits')
            if not credits_data:
                return []
            
            # Combine cast and crew movies
            movies = credits_data.get('cast', []) + credits_data.get('crew', [])
            
            # Remove duplicates and limit results
            unique_movies = {}
            for movie in movies:
                if movie.get('id') and movie.get('title'):
                    unique_movies[movie['id']] = movie
            
            result_movies = list(unique_movies.values())[:20]
            for movie in result_movies:
                if movie.get('poster_path'):
                    movie['poster_url'] = f"{self.image_base_url}{movie['poster_path']}"
            
            return result_movies
        except Exception as e:
            logging.error(f"Error searching by person: {e}")
            return []
    
    def search_by_director(self, director_name: str) -> Dict[str, List[Dict]]:
        """Search for movies by director name, separated by role"""
        if not director_name:
            return {"directed": [], "produced": [], "acted": []}
        
        try:
            # First, search for the person
            person_data = self._make_request('search/person', {'query': director_name})
            if not person_data or not person_data.get('results'):
                return {"directed": [], "produced": [], "acted": []}
            
            person_id = person_data['results'][0]['id']
            
            # Get movies for this person
            credits_data = self._make_request(f'person/{person_id}/movie_credits')
            if not credits_data:
                return {"directed": [], "produced": [], "acted": []}
            
            # Separate movies by role
            directed_movies = []
            produced_movies = []
            acted_movies = credits_data.get('cast', [])
            
            # Process crew roles
            crew_movies = credits_data.get('crew', [])
            for movie in crew_movies:
                job = movie.get('job', '').lower()
                if 'director' in job:
                    directed_movies.append(movie)
                elif 'producer' in job:
                    produced_movies.append(movie)
            
            # Remove duplicates and limit results for each category
            def process_movies(movies_list):
                unique_movies = {}
                for movie in movies_list:
                    if movie.get('id') and movie.get('title'):
                        if movie.get('poster_path'):
                            movie['poster_url'] = f"{self.image_base_url}{movie['poster_path']}"
                        unique_movies[movie['id']] = movie
                return list(unique_movies.values())[:15]
            
            return {
                "directed": process_movies(directed_movies),
                "produced": process_movies(produced_movies),
                "acted": process_movies(acted_movies)
            }
        except Exception as e:
            logging.error(f"Error searching by director: {e}")
            return {"directed": [], "produced": [], "acted": []}
    
    def get_mood_based_recommendations(self, mood_analysis: Dict, target_movie: Dict) -> List[Dict]:
        """Get recommendations based on mood analysis"""
        recommendations = []
        
        try:
            # Get similar movies first
            similar_movies = self.get_similar_movies(target_movie['id'])
            recommendations.extend(similar_movies)
            
            # Get movies by genre if we have genre info
            genre_ids = target_movie.get('genre_ids', [])
            if not genre_ids and 'genres' in target_movie:
                # Extract genre IDs from genres array
                genre_ids = [genre['id'] for genre in target_movie['genres']]
            
            if genre_ids:
                genre_movies = self.get_movies_by_genre(genre_ids)
                recommendations.extend(genre_movies[:8])
            
            # Get trending movies as backup
            trending_movies = self.get_trending_movies()
            recommendations.extend(trending_movies[:5])
            
            # Filter out the target movie and remove duplicates
            seen_ids = {target_movie['id']}
            unique_recommendations = []
            
            for movie in recommendations:
                if movie.get('id') and movie['id'] not in seen_ids:
                    seen_ids.add(movie['id'])
                    unique_recommendations.append(movie)
                    if len(unique_recommendations) >= 15:
                        break
            
            return unique_recommendations
            
        except Exception as e:
            logging.error(f"Error getting mood-based recommendations: {e}")
            return []
    
    def get_recommendations_with_posters(self, movie_titles: List[str]) -> List[Dict]:
        """Get movie details including posters for a list of movie titles from Gemini"""
        recommendations_with_details = []
        
        for title in movie_titles:
            try:
                # Search for the movie to get its details
                search_results = self.search_movies(title.strip())
                if search_results:
                    movie = search_results[0]  # Take the best match
                    
                    # Get full details for the movie
                    detailed_movie = self.get_movie_details(movie['id'])
                    if detailed_movie:
                        # Ensure poster URL is included
                        if detailed_movie.get('poster_path'):
                            detailed_movie['poster_url'] = f"{self.image_base_url}{detailed_movie['poster_path']}"
                        
                        recommendations_with_details.append(detailed_movie)
                        
                        # Limit to avoid too many API calls
                        if len(recommendations_with_details) >= 10:
                            break
                            
            except Exception as e:
                logging.warning(f"Could not fetch details for movie '{title}': {e}")
                continue
        
        return recommendations_with_details
    
    def get_just_dropped_movies(self, user_preferences: Dict = None) -> Dict:
        """Get personalized 'Just Dropped' movies - new releases and hidden gems"""
        try:
            # Default preferences if none provided
            if not user_preferences:
                user_preferences = {
                    'country': 'US',
                    'liked_genres': [],
                    'is_adult': True
                }
            
            country = user_preferences.get('country', 'US')
            liked_genres = user_preferences.get('liked_genres', [])
            is_adult = user_preferences.get('is_adult', True)
            
            # Get new releases
            new_releases = self._make_request('movie/now_playing', {
                'region': country,
                'include_adult': is_adult
            })
            
            # Get upcoming releases
            upcoming = self._make_request('movie/upcoming', {
                'region': country,
                'include_adult': is_adult
            })
            
            # Get hidden gems using discover with specific criteria
            hidden_gems_params = {
                'sort_by': 'vote_average.desc',
                'vote_count.gte': 100,
                'vote_average.gte': 7.0,
                'include_adult': is_adult,
                'primary_release_date.gte': '2020-01-01'  # Last 4 years
            }
            
            # Add genre filter if user has preferences
            if liked_genres:
                hidden_gems_params['with_genres'] = ','.join(map(str, liked_genres[:3]))
            
            hidden_gems = self._make_request('discover/movie', hidden_gems_params)
            
            # Process and combine results
            fresh_releases = []
            rare_finds = []
            
            # Process new releases
            if new_releases and 'results' in new_releases:
                for movie in new_releases['results'][:8]:
                    if movie.get('poster_path'):
                        movie['poster_url'] = f"{self.image_base_url}{movie['poster_path']}"
                        movie['category'] = 'Fresh Release'
                        fresh_releases.append(movie)
            
            # Process upcoming
            if upcoming and 'results' in upcoming:
                for movie in upcoming['results'][:4]:
                    if movie.get('poster_path'):
                        movie['poster_url'] = f"{self.image_base_url}{movie['poster_path']}"
                        movie['category'] = 'Coming Soon'
                        fresh_releases.append(movie)
            
            # Process hidden gems
            if hidden_gems and 'results' in hidden_gems:
                for movie in hidden_gems['results'][:8]:
                    # Filter out movies that are too popular (avoid mainstream)
                    if (movie.get('vote_count', 0) < 5000 and 
                        movie.get('vote_average', 0) >= 7.0 and
                        movie.get('poster_path')):
                        movie['poster_url'] = f"{self.image_base_url}{movie['poster_path']}"
                        movie['category'] = 'Hidden Gem'
                        rare_finds.append(movie)
            
            return {
                'fresh_releases': fresh_releases[:10],
                'rare_finds': rare_finds[:8]
            }
            
        except Exception as e:
            logging.error(f"Error getting just dropped movies: {e}")
            return {'fresh_releases': [], 'rare_finds': []}
    
    def get_current_month_movies_with_posters(self, gemini_titles: List[str]) -> List[Dict]:
        """Get movie details with posters for Gemini-provided current month titles"""
        try:
            movies_with_details = []
            
            for title in gemini_titles:
                # Search for each movie title
                search_results = self.search_movies(title)
                
                if search_results:
                    # Take the first (most relevant) result
                    movie = search_results[0]
                    
                    # Add poster URL
                    if movie.get('poster_path'):
                        movie['poster_url'] = f"{self.image_base_url}{movie['poster_path']}"
                    
                    # Mark as current month release
                    movie['is_current_month'] = True
                    movie['original_title_from_gemini'] = title
                    
                    movies_with_details.append(movie)
            
            logging.info(f"Retrieved {len(movies_with_details)} current month movies with posters")
            return movies_with_details
            
        except Exception as e:
            logging.error(f"Error getting current month movies with posters: {e}")
            return []

    def get_newly_released_movies(self, region_tag: str = 'All') -> Dict:
        """Get ALL movies released this month, sorted by date with comprehensive regional filtering"""
        try:
            from datetime import datetime
            from calendar import monthrange
            
            # Generate dynamic current month date range
            now = datetime.now()
            start_date = now.replace(day=1).strftime('%Y-%m-%d')
            end_day = monthrange(now.year, now.month)[1]
            end_date = now.replace(day=end_day).strftime('%Y-%m-%d')
            
            # Enhanced industry parameters with more comprehensive options
            industry_params = {
                'Hollywood': {
                    'region': 'US',
                    'with_original_language': 'en',
                    'name': 'Hollywood (English)'
                },
                'Bollywood': {
                    'region': 'IN',
                    'with_original_language': 'hi',
                    'name': 'Bollywood (Hindi)'
                },
                'Kollywood': {
                    'region': 'IN',
                    'with_original_language': 'ta',
                    'name': 'Kollywood (Tamil)'
                },
                'Tollywood': {
                    'region': 'IN',
                    'with_original_language': 'te',
                    'name': 'Tollywood (Telugu)'
                },
                'Mollywood': {
                    'region': 'IN',
                    'with_original_language': 'ml',
                    'name': 'Mollywood (Malayalam)'
                },
                'Korean': {
                    'region': 'KR',
                    'with_original_language': 'ko',
                    'name': 'Korean Cinema'
                },
                'Japanese': {
                    'region': 'JP',
                    'with_original_language': 'ja',
                    'name': 'Japanese Cinema'
                }
            }
            
            all_movies = []
            
            if region_tag == 'All':
                # Fetch from all regions
                for industry, params in industry_params.items():
                    region_movies = self._fetch_region_movies(start_date, end_date, params, industry)
                    all_movies.extend(region_movies)
            else:
                # Fetch specific region
                params = industry_params.get(region_tag, industry_params['Hollywood'])
                all_movies = self._fetch_region_movies(start_date, end_date, params, region_tag)
            
            # Sort by release date (newest first)
            all_movies.sort(key=lambda x: x.get('release_date', ''), reverse=True)
            
            # Add Gemini insights
            enhanced_movies = self._add_gemini_insights(all_movies, region_tag)
            
            # Create comprehensive response
            region_name = industry_params.get(region_tag, {}).get('name', region_tag) if region_tag != 'All' else 'All Industries'
            month_name = now.strftime('%B %Y')
            
            return {
                'movies': enhanced_movies,
                'region_name': region_name,
                'month': month_name,
                'total_count': len(enhanced_movies),
                'date_range': f"{start_date} to {end_date}",
                'summary': self._generate_monthly_summary(enhanced_movies, region_name, month_name)
            }
            
        except Exception as e:
            logging.error(f"Error getting newly released movies for {region_tag}: {e}")
            return {
                'movies': [],
                'region_name': region_tag,
                'month': datetime.now().strftime('%B %Y'),
                'total_count': 0,
                'error': str(e)
            }
    
    def _fetch_region_movies(self, start_date: str, end_date: str, params: Dict, region_tag: str) -> List[Dict]:
        """Fetch movies for a specific region using TMDB Discover API with pagination"""
        all_movies = []
        page = 1
        max_pages = 5  # Limit to prevent excessive API calls
        
        while page <= max_pages:
            discover_params = {
                'sort_by': 'primary_release_date.desc',
                'primary_release_date.gte': start_date,
                'primary_release_date.lte': end_date,
                'page': page,
                'include_adult': False,
                'vote_count.gte': 1  # Very low threshold to get all releases
            }
            
            # Add region-specific parameters
            discover_params.update({k: v for k, v in params.items() if k != 'name'})
            
            data = self._make_request('discover/movie', discover_params)
            
            if data and 'results' in data:
                movies = data['results']
                if not movies:  # No more movies
                    break
                    
                for movie in movies:
                    if movie.get('poster_path'):
                        movie['poster_url'] = f"{self.image_base_url}{movie['poster_path']}"
                    movie['region'] = region_tag
                    movie['is_current_month'] = True
                    all_movies.append(movie)
                
                # Check if we've reached the last page
                if page >= data.get('total_pages', 1):
                    break
                page += 1
            else:
                break
        
        logging.info(f"Retrieved {len(all_movies)} movies for {region_tag} from {start_date} to {end_date}")
        return all_movies
    
    def _add_gemini_insights(self, movies: List[Dict], region_tag: str) -> List[Dict]:
        """Add Gemini AI insights to movies including mood tags and highlights"""
        try:
            from services.gemini_service import GeminiService
            gemini_service = GeminiService()
            
            # Get insights for a batch of movies
            enhanced_movies = []
            for movie in movies:
                try:
                    # Add basic movie info
                    enhanced_movie = movie.copy()
                    
                    # Get mood analysis from Gemini
                    mood_analysis = gemini_service.analyze_movie_mood(movie)
                    enhanced_movie['mood_tag'] = mood_analysis.get('primary_mood', 'Engaging')
                    enhanced_movie['genre_highlight'] = self._get_genre_highlight(movie.get('genre_ids', []))
                    enhanced_movie['one_liner'] = mood_analysis.get('description', f"A {enhanced_movie['mood_tag'].lower()} {enhanced_movie['genre_highlight'].lower()} experience")
                    
                    # Add standout labels
                    enhanced_movie['highlight_label'] = self._get_highlight_label(movie, mood_analysis)
                    
                    enhanced_movies.append(enhanced_movie)
                except Exception as e:
                    logging.error(f"Error enhancing movie {movie.get('title', 'Unknown')}: {e}")
                    enhanced_movies.append(movie)
            
            return enhanced_movies
            
        except Exception as e:
            logging.error(f"Error adding Gemini insights: {e}")
            return movies
    
    def _get_genre_highlight(self, genre_ids: List[int]) -> str:
        """Get primary genre name for highlighting"""
        genre_map = {
            28: 'Action', 35: 'Comedy', 18: 'Drama', 27: 'Horror',
            10749: 'Romance', 878: 'Sci-Fi', 53: 'Thriller', 16: 'Animation',
            80: 'Crime', 99: 'Documentary', 14: 'Fantasy', 36: 'History',
            10402: 'Music', 9648: 'Mystery', 10751: 'Family', 10752: 'War',
            37: 'Western', 12: 'Adventure'
        }
        
        if genre_ids:
            return genre_map.get(genre_ids[0], 'Drama')
        return 'Drama'
    
    def _get_highlight_label(self, movie: Dict, mood_analysis: Dict) -> str:
        """Determine highlight label based on movie stats and AI analysis"""
        vote_average = movie.get('vote_average', 0)
        vote_count = movie.get('vote_count', 0)
        
        if vote_average >= 8.0 and vote_count >= 100:
            return "Critics' Pick"
        elif vote_count < 50 and vote_average >= 7.0:
            return "Hidden Gem"
        elif vote_count >= 500:
            return "Fan Favorite"
        elif mood_analysis.get('energy_level') == 'high':
            return "Must Watch"
        else:
            return "New Release"
    
    def _generate_monthly_summary(self, movies: List[Dict], region_name: str, month_name: str) -> Dict:
        """Generate a comprehensive monthly summary with Gemini insights"""
        try:
            if not movies:
                return {
                    'genre_spotlight': [],
                    'monthly_vibe': f"{month_name} is a quiet month for {region_name}... but hey, maybe it's time for hidden gems!",
                    'total_releases': 0,
                    'top_genres': []
                }
            
            # Analyze genres
            genre_counts = {}
            mood_tags = []
            
            for movie in movies:
                # Count genres
                for genre_id in movie.get('genre_ids', []):
                    genre_name = self._get_genre_highlight([genre_id])
                    genre_counts[genre_name] = genre_counts.get(genre_name, 0) + 1
                
                # Collect mood tags
                if movie.get('mood_tag'):
                    mood_tags.append(movie['mood_tag'])
            
            # Get top genres
            top_genres = sorted(genre_counts.items(), key=lambda x: x[1], reverse=True)[:3]
            
            # Generate monthly vibe using predominant moods
            predominant_moods = list(set(mood_tags))[:3]
            vibe_description = f"{month_name} feels {', '.join(predominant_moods).lower()} in {region_name}!"
            
            return {
                'genre_spotlight': [genre for genre, count in top_genres],
                'monthly_vibe': vibe_description,
                'total_releases': len(movies),
                'top_genres': top_genres
            }
            
        except Exception as e:
            logging.error(f"Error generating monthly summary: {e}")
            return {
                'genre_spotlight': [],
                'monthly_vibe': f"Exploring {month_name} releases in {region_name}",
                'total_releases': len(movies),
                'top_genres': []
            }

    def get_genre_list(self) -> Dict:
        """Get the list of movie genres"""
        try:
            data = self._make_request('genre/movie/list')
            if data and 'genres' in data:
                return {genre['id']: genre['name'] for genre in data['genres']}
            return {}
        except Exception as e:
            logging.error(f"Error getting genre list: {e}")
            return {}