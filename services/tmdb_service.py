import os
import requests
import logging
from typing import List, Dict, Optional

class TMDBService:
    def __init__(self):
        # Use the API key you provided
        self.api_key = "f67d0a6797c96e2cb8c37f1e261fa84c"
        self.base_url = 'https://api.themoviedb.org/3'
        self.image_base_url = 'https://image.tmdb.org/t/p/w500'
        logging.info(f"TMDB Service initialized with API key: {self.api_key[:8]}...")
    
    def _make_request(self, endpoint: str, params: Dict = None) -> Optional[Dict]:
        """Make a request to TMDB API"""
        try:
            if params is None:
                params = {}
            params['api_key'] = self.api_key
            
            url = f"{self.base_url}/{endpoint}"
            logging.debug(f"Making TMDB request to: {url}")
            
            response = requests.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logging.error(f"TMDB API request failed: {e}")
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

    def get_newly_released_movies(self, region_tag: str = 'All') -> List[Dict]:
        """Get current month movies using Gemini + TMDB integration"""
        try:
            # Import here to avoid circular imports
            from services.gemini_service import GeminiService
            gemini_service = GeminiService()
            
            if region_tag == 'All':
                # Get all current month movies from Gemini
                gemini_titles = gemini_service.get_current_month_movies()
                return self.get_current_month_movies_with_posters(gemini_titles)
            else:
                # For specific regions, use the old method
                industry_params = {
                    'Hollywood': {
                        'region': 'US',
                        'with_original_language': 'en'
                    },
                    'Bollywood': {
                        'region': 'IN',
                        'with_original_language': 'hi'
                    },
                    'Kollywood': {
                        'region': 'IN',
                        'with_original_language': 'ta'
                    },
                    'Tollywood': {
                        'region': 'IN',
                        'with_original_language': 'te'
                    },
                    'Mollywood': {
                        'region': 'IN',
                        'with_original_language': 'ml'
                    }
                }
                
                params = industry_params.get(region_tag, industry_params['Hollywood'])
                
                # Get current date for filtering
                from datetime import datetime, timedelta
                today = datetime.now().strftime('%Y-%m-%d')
                past_month = (datetime.now() - timedelta(days=90)).strftime('%Y-%m-%d')
                
                # Discover newly released movies
                discover_params = {
                    'sort_by': 'release_date.desc',
                    'primary_release_date.gte': past_month,
                    'primary_release_date.lte': today,
                    'vote_count.gte': 10,
                    'page': 1
                }
                
                # Add region-specific parameters
                discover_params.update(params)
                
                data = self._make_request('discover/movie', discover_params)
                
                if data and 'results' in data:
                    movies = data['results'][:20]  # Limit to 20 movies
                    
                    # Add poster URLs and new badge
                    for movie in movies:
                        if movie.get('poster_path'):
                            movie['poster_url'] = f"{self.image_base_url}{movie['poster_path']}"
                        movie['is_new_release'] = True
                        movie['region'] = region_tag
                    
                    logging.info(f"Retrieved {len(movies)} newly released {region_tag} movies")
                    return movies
                
                return []
            
        except Exception as e:
            logging.error(f"Error getting newly released movies for {region_tag}: {e}")
            return []
    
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