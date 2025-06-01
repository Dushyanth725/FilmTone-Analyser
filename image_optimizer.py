"""
Image Optimization and Poster Management for ROLLIT
Ensures all movie posters load correctly and efficiently
"""

import requests
import logging
from typing import Optional, Dict, List
import time

class ImageOptimizer:
    def __init__(self):
        self.tmdb_image_base = 'https://image.tmdb.org/t/p'
        self.poster_sizes = ['w92', 'w154', 'w185', 'w342', 'w500', 'w780', 'original']
        self.backdrop_sizes = ['w300', 'w780', 'w1280', 'original']
        self.fallback_image = 'https://via.placeholder.com/500x750/333/fff?text=No+Poster'
        
    def get_optimized_poster_url(self, poster_path: str, size: str = 'w500') -> str:
        """Get optimized poster URL with fallback"""
        if not poster_path:
            return self.fallback_image
        
        if not poster_path.startswith('/'):
            poster_path = '/' + poster_path
            
        if size not in self.poster_sizes:
            size = 'w500'  # Default to medium quality
            
        return f"{self.tmdb_image_base}/{size}{poster_path}"
    
    def get_optimized_backdrop_url(self, backdrop_path: str, size: str = 'w1280') -> str:
        """Get optimized backdrop URL with fallback"""
        if not backdrop_path:
            return None
        
        if not backdrop_path.startswith('/'):
            backdrop_path = '/' + backdrop_path
            
        if size not in self.backdrop_sizes:
            size = 'w1280'  # Default to high quality for backdrops
            
        return f"{self.tmdb_image_base}/{size}{backdrop_path}"
    
    def verify_image_url(self, url: str) -> bool:
        """Verify if image URL is accessible"""
        try:
            response = requests.head(url, timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def optimize_movie_data(self, movie: Dict) -> Dict:
        """Optimize movie data with proper image URLs"""
        optimized_movie = movie.copy()
        
        # Optimize poster
        if 'poster_path' in movie and movie['poster_path']:
            optimized_movie['poster_url_small'] = self.get_optimized_poster_url(movie['poster_path'], 'w185')
            optimized_movie['poster_url_medium'] = self.get_optimized_poster_url(movie['poster_path'], 'w342')
            optimized_movie['poster_url_large'] = self.get_optimized_poster_url(movie['poster_path'], 'w500')
        else:
            optimized_movie['poster_url_small'] = self.fallback_image
            optimized_movie['poster_url_medium'] = self.fallback_image
            optimized_movie['poster_url_large'] = self.fallback_image
        
        # Optimize backdrop
        if 'backdrop_path' in movie and movie['backdrop_path']:
            optimized_movie['backdrop_url'] = self.get_optimized_backdrop_url(movie['backdrop_path'])
        
        return optimized_movie
    
    def optimize_movie_list(self, movies: List[Dict]) -> List[Dict]:
        """Optimize a list of movies with proper image URLs"""
        return [self.optimize_movie_data(movie) for movie in movies]

# Global image optimizer instance
image_optimizer = ImageOptimizer()

def get_poster_url(poster_path: str, size: str = 'w500') -> str:
    """Helper function to get poster URL"""
    return image_optimizer.get_optimized_poster_url(poster_path, size)

def get_backdrop_url(backdrop_path: str, size: str = 'w1280') -> str:
    """Helper function to get backdrop URL"""
    return image_optimizer.get_optimized_backdrop_url(backdrop_path, size)