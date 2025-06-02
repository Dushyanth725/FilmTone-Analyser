"""
Cinematic Background Theme Service for ROLLIT
Creates dynamic backgrounds based on movie genres, moods, and content
"""

import random
import logging
from typing import Dict, List, Optional
from services.tmdb_service import TMDBService

class CinematicThemeService:
    def __init__(self):
        self.tmdb_service = TMDBService()
        
        # Genre-based color schemes and themes
        self.genre_themes = {
            'action': {
                'colors': ['#1a1a1a', '#ff4444', '#ffaa00', '#333333'],
                'gradient': 'linear-gradient(135deg, #1a1a1a 0%, #ff4444 50%, #000000 100%)',
                'overlay': 'rgba(255, 68, 68, 0.1)',
                'mood': 'intense'
            },
            'horror': {
                'colors': ['#0f0f0f', '#660000', '#330000', '#1a0000'],
                'gradient': 'linear-gradient(135deg, #0f0f0f 0%, #660000 50%, #000000 100%)',
                'overlay': 'rgba(102, 0, 0, 0.2)',
                'mood': 'dark'
            },
            'romance': {
                'colors': ['#2d1b2e', '#ff6b9d', '#c44569', '#f8b5c4'],
                'gradient': 'linear-gradient(135deg, #2d1b2e 0%, #ff6b9d 50%, #c44569 100%)',
                'overlay': 'rgba(255, 107, 157, 0.15)',
                'mood': 'warm'
            },
            'comedy': {
                'colors': ['#f39c12', '#e74c3c', '#f1c40f', '#ff9f43'],
                'gradient': 'linear-gradient(135deg, #f39c12 0%, #e74c3c 50%, #f1c40f 100%)',
                'overlay': 'rgba(243, 156, 18, 0.1)',
                'mood': 'bright'
            },
            'sci-fi': {
                'colors': ['#0c2340', '#00d4ff', '#4834d4', '#130f40'],
                'gradient': 'linear-gradient(135deg, #0c2340 0%, #00d4ff 30%, #4834d4 100%)',
                'overlay': 'rgba(0, 212, 255, 0.1)',
                'mood': 'futuristic'
            },
            'fantasy': {
                'colors': ['#2c3e50', '#8e44ad', '#9b59b6', '#34495e'],
                'gradient': 'linear-gradient(135deg, #2c3e50 0%, #8e44ad 50%, #9b59b6 100%)',
                'overlay': 'rgba(142, 68, 173, 0.15)',
                'mood': 'mystical'
            },
            'thriller': {
                'colors': ['#1a1a1a', '#2c3e50', '#34495e', '#555555'],
                'gradient': 'linear-gradient(135deg, #1a1a1a 0%, #2c3e50 50%, #34495e 100%)',
                'overlay': 'rgba(44, 62, 80, 0.2)',
                'mood': 'suspenseful'
            },
            'drama': {
                'colors': ['#2c3e50', '#34495e', '#7f8c8d', '#95a5a6'],
                'gradient': 'linear-gradient(135deg, #2c3e50 0%, #34495e 50%, #7f8c8d 100%)',
                'overlay': 'rgba(52, 73, 94, 0.15)',
                'mood': 'emotional'
            },
            'adventure': {
                'colors': ['#27ae60', '#2ecc71', '#16a085', '#1abc9c'],
                'gradient': 'linear-gradient(135deg, #27ae60 0%, #2ecc71 50%, #16a085 100%)',
                'overlay': 'rgba(39, 174, 96, 0.1)',
                'mood': 'adventurous'
            },
            'default': {
                'colors': ['#1a1a2e', '#16213e', '#0f3460', '#533483'],
                'gradient': 'linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%)',
                'overlay': 'rgba(26, 26, 46, 0.1)',
                'mood': 'cinematic'
            }
        }
        
        # Time-based themes
        self.time_themes = {
            'morning': {
                'filter': 'brightness(1.1) contrast(1.05)',
                'overlay': 'rgba(255, 248, 220, 0.05)'
            },
            'afternoon': {
                'filter': 'brightness(1) contrast(1)',
                'overlay': 'rgba(255, 255, 255, 0.02)'
            },
            'evening': {
                'filter': 'brightness(0.9) contrast(1.1)',
                'overlay': 'rgba(255, 140, 0, 0.08)'
            },
            'night': {
                'filter': 'brightness(0.8) contrast(1.2)',
                'overlay': 'rgba(0, 0, 50, 0.15)'
            }
        }
        
        logging.info("Cinematic Theme Service initialized")
    
    def get_movie_backdrop_theme(self, movie: Dict) -> Dict:
        """Create a cinematic theme based on a specific movie's backdrop"""
        theme = {
            'type': 'movie_backdrop',
            'backdrop_url': None,
            'overlay': 'rgba(0, 0, 0, 0.4)',
            'filters': 'blur(2px) brightness(0.7) contrast(1.2)',
            'text_shadow': '2px 2px 4px rgba(0, 0, 0, 0.8)'
        }
        
        if movie.get('backdrop_path'):
            # Use high quality backdrop
            theme['backdrop_url'] = f"https://image.tmdb.org/t/p/w1280{movie['backdrop_path']}"
        elif movie.get('poster_path'):
            # Fallback to poster
            theme['backdrop_url'] = f"https://image.tmdb.org/t/p/w780{movie['poster_path']}"
        
        return theme
    
    def get_genre_theme(self, genres: List[Dict]) -> Dict:
        """Create a theme based on movie genres"""
        if not genres:
            return self.genre_themes['default'].copy()
        
        # Get primary genre
        primary_genre = genres[0]['name'].lower()
        
        # Map common genre variations
        genre_mapping = {
            'science fiction': 'sci-fi',
            'action': 'action',
            'adventure': 'adventure',
            'animation': 'fantasy',
            'comedy': 'comedy',
            'crime': 'thriller',
            'documentary': 'drama',
            'drama': 'drama',
            'family': 'adventure',
            'fantasy': 'fantasy',
            'history': 'drama',
            'horror': 'horror',
            'music': 'comedy',
            'mystery': 'thriller',
            'romance': 'romance',
            'thriller': 'thriller',
            'war': 'action',
            'western': 'adventure'
        }
        
        mapped_genre = genre_mapping.get(primary_genre, 'default')
        theme = self.genre_themes[mapped_genre].copy()
        theme['type'] = 'genre_based'
        theme['primary_genre'] = primary_genre
        
        return theme
    
    def get_mood_theme(self, mood: str) -> Dict:
        """Create a theme based on user mood"""
        mood_themes = {
            'happy': self.genre_themes['comedy'].copy(),
            'sad': self.genre_themes['drama'].copy(),
            'excited': self.genre_themes['action'].copy(),
            'romantic': self.genre_themes['romance'].copy(),
            'adventurous': self.genre_themes['adventure'].copy(),
            'mysterious': self.genre_themes['thriller'].copy(),
            'scared': self.genre_themes['horror'].copy(),
            'nostalgic': self.genre_themes['drama'].copy(),
            'energetic': self.genre_themes['action'].copy(),
            'relaxed': self.genre_themes['default'].copy()
        }
        
        theme = mood_themes.get(mood.lower(), self.genre_themes['default']).copy()
        theme['type'] = 'mood_based'
        theme['mood'] = mood
        
        return theme
    
    def get_time_based_enhancement(self) -> Dict:
        """Get time-based theme enhancement"""
        import datetime
        current_hour = datetime.datetime.now().hour
        
        if 6 <= current_hour < 12:
            return self.time_themes['morning']
        elif 12 <= current_hour < 17:
            return self.time_themes['afternoon']
        elif 17 <= current_hour < 21:
            return self.time_themes['evening']
        else:
            return self.time_themes['night']
    
    def create_dynamic_theme(self, context: Dict) -> Dict:
        """Create a dynamic theme based on context (movies, mood, etc.)"""
        theme = {
            'background': None,
            'overlay': 'rgba(0, 0, 0, 0.3)',
            'filters': 'brightness(0.8) contrast(1.1)',
            'text_shadow': '1px 1px 2px rgba(0, 0, 0, 0.7)',
            'accent_color': '#ff6b9d',
            'secondary_color': '#333333',
            'type': 'dynamic'
        }
        
        # Check for featured movie
        if context.get('featured_movie'):
            movie = context['featured_movie']
            if movie.get('backdrop_path'):
                theme.update(self.get_movie_backdrop_theme(movie))
                theme['accent_color'] = self.extract_accent_color_from_genre(movie.get('genres', []))
        
        # Check for genre context
        elif context.get('genres'):
            genre_theme = self.get_genre_theme(context['genres'])
            theme.update(genre_theme)
            theme['background'] = genre_theme['gradient']
        
        # Check for mood context
        elif context.get('mood'):
            mood_theme = self.get_mood_theme(context['mood'])
            theme.update(mood_theme)
            theme['background'] = mood_theme['gradient']
        
        # Apply time-based enhancement
        time_enhancement = self.get_time_based_enhancement()
        if theme.get('filters'):
            theme['filters'] += f" {time_enhancement['filter']}"
        else:
            theme['filters'] = time_enhancement['filter']
        
        return theme
    
    def extract_accent_color_from_genre(self, genres: List[Dict]) -> str:
        """Extract an accent color based on genres"""
        if not genres:
            return '#ff6b9d'
        
        genre_colors = {
            'action': '#ff4444',
            'horror': '#660000',
            'romance': '#ff6b9d',
            'comedy': '#f39c12',
            'sci-fi': '#00d4ff',
            'fantasy': '#8e44ad',
            'thriller': '#2c3e50',
            'drama': '#7f8c8d',
            'adventure': '#27ae60'
        }
        
        primary_genre = genres[0]['name'].lower()
        return genre_colors.get(primary_genre, '#ff6b9d')
    
    def get_collection_theme(self, movies: List[Dict]) -> Dict:
        """Create a theme for a collection of movies"""
        if not movies:
            return self.genre_themes['default'].copy()
        
        # Analyze genre distribution
        genre_count = {}
        for movie in movies:
            for genre in movie.get('genres', []):
                genre_name = genre['name'].lower()
                genre_count[genre_name] = genre_count.get(genre_name, 0) + 1
        
        # Get most common genre
        if genre_count:
            dominant_genre = max(genre_count.keys(), key=lambda x: genre_count[x])
            theme = self.get_genre_theme([{'name': dominant_genre}])
        else:
            theme = self.genre_themes['default'].copy()
        
        theme['type'] = 'collection_based'
        theme['movie_count'] = len(movies)
        
        return theme
    
    def generate_css_variables(self, theme: Dict) -> str:
        """Generate CSS custom properties for the theme"""
        css_vars = f"""
        :root {{
            --theme-primary: {theme.get('colors', ['#1a1a2e'])[0]};
            --theme-secondary: {theme.get('colors', ['#1a1a2e', '#16213e'])[1] if len(theme.get('colors', [])) > 1 else '#16213e'};
            --theme-accent: {theme.get('accent_color', '#ff6b9d')};
            --theme-overlay: {theme.get('overlay', 'rgba(0, 0, 0, 0.3)')};
            --theme-gradient: {theme.get('gradient', 'linear-gradient(135deg, #1a1a2e 0%, #16213e 100%)')};
            --theme-filter: {theme.get('filters', 'brightness(0.8) contrast(1.1)')};
            --theme-text-shadow: {theme.get('text_shadow', '1px 1px 2px rgba(0, 0, 0, 0.7)')};
        }}
        """
        
        if theme.get('backdrop_url'):
            css_vars += f"""
            .cinematic-background {{
                background-image: linear-gradient({theme.get('overlay', 'rgba(0, 0, 0, 0.4)')}), url('{theme['backdrop_url']}');
                background-size: cover;
                background-position: center;
                background-attachment: fixed;
                filter: {theme.get('filters', 'brightness(0.8) contrast(1.1)')};
            }}
            """
        else:
            css_vars += f"""
            .cinematic-background {{
                background: {theme.get('gradient', 'linear-gradient(135deg, #1a1a2e 0%, #16213e 100%)')};
                filter: {theme.get('filters', 'brightness(0.8) contrast(1.1)')};
            }}
            """
        
        return css_vars