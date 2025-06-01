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