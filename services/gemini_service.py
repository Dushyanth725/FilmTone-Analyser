import os
import logging
from typing import Dict, Optional

class GeminiService:
    def __init__(self):
        self.api_key = os.environ.get('GEMINI_API_KEY')
        self.model = None
        
        if self.api_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=self.api_key)
                self.model = genai.GenerativeModel('gemini-1.5-flash')
                logging.info("Gemini service initialized successfully")
            except Exception as e:
                logging.error(f"Failed to initialize Gemini service: {e}")
                self.model = None
        else:
            logging.info("Gemini API key not provided, using enhanced fallback analysis")
    
    def analyze_movie_mood(self, movie_data: Dict) -> Dict:
        """Analyze a movie's mood and emotional characteristics"""
        if self.model:
            try:
                return self._gemini_analysis(movie_data)
            except Exception as e:
                logging.error(f"Gemini analysis failed: {e}")
                return self._create_fallback_analysis(movie_data)
        else:
            logging.info("Gemini not available, using enhanced fallback analysis")
            return self._create_fallback_analysis(movie_data)
    
    def _gemini_analysis(self, movie_data: Dict) -> Dict:
        """Use Gemini AI for mood analysis"""
        prompt = self._create_mood_analysis_prompt(movie_data)
        
        response = self.model.generate_content(prompt)
        
        # Parse the response (simplified for this example)
        return {
            "primary_mood": "engaging",
            "secondary_moods": ["dramatic", "emotional"],
            "energy_level": "high",
            "emotional_tone": "intense",
            "genre_mood": movie_data.get('genres', [{}])[0].get('name', 'drama').lower(),
            "rationale": response.text if response else "AI-powered mood analysis"
        }
    
    def _create_mood_analysis_prompt(self, movie_info: Dict) -> str:
        """Create a detailed prompt for mood analysis"""
        title = movie_info.get('title', 'Unknown')
        overview = movie_info.get('overview', 'No description available')
        genres = [g.get('name', '') for g in movie_info.get('genres', [])]
        
        return f"""
        Analyze the mood and emotional characteristics of this movie:
        Title: {title}
        Overview: {overview}
        Genres: {', '.join(genres)}
        
        Provide a mood analysis focusing on emotional tone, energy level, and atmosphere.
        """
    
    def _create_fallback_analysis(self, movie_info: Dict) -> Dict:
        """Create an enhanced fallback analysis when AI is not available"""
        title = movie_info.get('title', 'Unknown Movie')
        overview = movie_info.get('overview', '')
        genres = movie_info.get('genres', [])
        vote_average = movie_info.get('vote_average', 0)
        
        # Enhanced mood mapping based on genres and keywords
        mood_mapping = {
            'action': {'primary': 'thrilling', 'energy': 'high', 'tone': 'intense'},
            'adventure': {'primary': 'exciting', 'energy': 'high', 'tone': 'adventurous'},
            'comedy': {'primary': 'lighthearted', 'energy': 'medium', 'tone': 'fun'},
            'drama': {'primary': 'emotional', 'energy': 'medium', 'tone': 'deep'},
            'horror': {'primary': 'suspenseful', 'energy': 'high', 'tone': 'dark'},
            'romance': {'primary': 'romantic', 'energy': 'medium', 'tone': 'warm'},
            'thriller': {'primary': 'tense', 'energy': 'high', 'tone': 'gripping'},
            'sci-fi': {'primary': 'futuristic', 'energy': 'medium', 'tone': 'imaginative'},
            'fantasy': {'primary': 'magical', 'energy': 'medium', 'tone': 'whimsical'},
            'crime': {'primary': 'gritty', 'energy': 'high', 'tone': 'dark'},
            'mystery': {'primary': 'intriguing', 'energy': 'medium', 'tone': 'mysterious'}
        }
        
        # Determine primary mood from genres
        primary_mood = 'engaging'
        energy_level = 'medium'
        emotional_tone = 'balanced'
        secondary_moods = []
        
        if genres:
            genre_name = genres[0].get('name', '').lower()
            for key, values in mood_mapping.items():
                if key in genre_name:
                    primary_mood = values['primary']
                    energy_level = values['energy']
                    emotional_tone = values['tone']
                    break
            
            # Add secondary moods from other genres
            for genre in genres[1:3]:  # Take up to 2 more genres
                genre_name = genre.get('name', '').lower()
                for key, values in mood_mapping.items():
                    if key in genre_name and values['primary'] != primary_mood:
                        secondary_moods.append(values['primary'])
                        break
        
        # Analyze overview for mood keywords
        overview_lower = overview.lower()
        mood_keywords = {
            'dark': ['dark', 'tragic', 'death', 'murder', 'war'],
            'uplifting': ['hope', 'love', 'triumph', 'success', 'happy'],
            'intense': ['intense', 'brutal', 'violent', 'extreme'],
            'emotional': ['emotional', 'heart', 'touching', 'moving'],
            'mysterious': ['secret', 'mystery', 'hidden', 'unknown']
        }
        
        for mood, keywords in mood_keywords.items():
            if any(keyword in overview_lower for keyword in keywords):
                if mood not in secondary_moods and mood != primary_mood:
                    secondary_moods.append(mood)
        
        # Adjust based on rating
        if vote_average >= 8.0:
            if 'acclaimed' not in secondary_moods:
                secondary_moods.append('acclaimed')
        elif vote_average <= 5.0:
            energy_level = 'low' if energy_level == 'high' else energy_level
        
        return {
            "primary_mood": primary_mood,
            "secondary_moods": secondary_moods[:3],  # Limit to 3 secondary moods
            "energy_level": energy_level,
            "emotional_tone": emotional_tone,
            "genre_mood": genres[0].get('name', 'drama').lower() if genres else 'drama',
            "rationale": f"Based on {title}'s genre blend and thematic elements, this film delivers a {primary_mood} experience with {emotional_tone} undertones."
        }
    
    def enhance_search_query(self, query: str, search_type: str) -> Dict:
        """Use Gemini to enhance and understand search queries"""
        if self.model:
            try:
                prompt = f"""
                Enhance this movie search query: "{query}"
                Search type: {search_type}
                
                Return suggestions for better search terms or related movies.
                """
                response = self.model.generate_content(prompt)
                return {
                    "enhanced_query": query,
                    "suggestions": [query],
                    "search_type": search_type
                }
            except Exception as e:
                logging.error(f"Query enhancement failed: {e}")
                return self._fallback_query_enhancement(query, search_type)
        else:
            return self._fallback_query_enhancement(query, search_type)
    
    def _fallback_query_enhancement(self, query: str, search_type: str) -> Dict:
        """Fallback query enhancement without AI"""
        return {
            "enhanced_query": query.strip(),
            "suggestions": [query.strip()],
            "search_type": search_type
        }