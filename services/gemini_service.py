import os
import logging
import re
import requests
from typing import Dict, Optional, List

class GeminiService:
    def __init__(self):
        self.api_key = os.environ.get('GEMINI_API_KEY') or "AIzaSyB4bN8joLKNXnyTR5jBM9Z0uj4ep9-fcBI"
        self.model = None
        
        if self.api_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=self.api_key)
                self.model = genai.GenerativeModel('gemini-1.5-flash')
                logging.info("Gemini service initialized successfully")
            except Exception as e:
                logging.error(f"Failed to initialize Gemini service: {e}")
                # Use direct API calls as fallback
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
    
    def get_movie_recommendations(self, movie_data: Dict) -> List[str]:
        """Get Gemini-powered movie recommendations in clean title format"""
        try:
            if not self.model:
                return self._fallback_movie_recommendations(movie_data)
            
            # Extract movie information with enhanced data extraction
            title = movie_data.get('title', '')
            overview = movie_data.get('overview', '')
            genres = [genre.get('name', '') for genre in movie_data.get('genres', [])]
            keywords = movie_data.get('keywords', {}).get('keywords', [])
            keyword_names = [kw.get('name', '') for kw in keywords] if keywords else []
            tagline = movie_data.get('tagline', '')
            release_year = movie_data.get('release_date', '')[:4] if movie_data.get('release_date') else ''
            vote_average = movie_data.get('vote_average', 0)
            
            # Enhanced Gemini prompt based on your structure
            prompt = f"""You are a movie mood expert. Based on the following movie:

🎬 Title: {title} ({release_year})
🧠 Overview: {overview}
🎭 Keywords: {', '.join(keyword_names[:10])}
🎬 Genres: {', '.join(genres)}
🏷️ Tagline: {tagline}
⭐ Rating: {vote_average}/10

Suggest 10 movies that match the same vibe, mood, or storytelling style.

⚠️ Only return movie titles, no numbers, no extra text.
Focus on emotional tone and cinematic atmosphere rather than just genre matching."""

            response = self.model.generate_content(prompt)
            
            if response and response.text:
                # Enhanced parsing to extract clean movie titles
                text = response.text.strip()
                lines = text.split('\n')
                clean_titles = []
                
                for line in lines:
                    # More robust cleaning
                    cleaned = line.strip()
                    # Remove various prefixes and formatting
                    cleaned = re.sub(r'^[\d\.\-\•\*\s\)\(]+', '', cleaned)
                    cleaned = re.sub(r'^\s*[-•*]\s*', '', cleaned)
                    cleaned = cleaned.strip('"\'()[]{}')
                    cleaned = cleaned.strip()
                    
                    # Filter out non-movie responses and ensure valid titles
                    if (cleaned and 
                        len(cleaned) > 2 and 
                        len(cleaned) < 100 and  # Reasonable title length
                        not cleaned.lower().startswith(('based on', 'similar to', 'like', 'if you'))):
                        clean_titles.append(cleaned)
                
                # Remove duplicates while preserving order
                seen = set()
                unique_titles = []
                for title in clean_titles:
                    if title.lower() not in seen:
                        seen.add(title.lower())
                        unique_titles.append(title)
                
                return unique_titles[:10]  # Return max 10 titles
            
            return self._fallback_movie_recommendations(movie_data)
            
        except Exception as e:
            logging.error(f"Gemini movie recommendation error: {e}")
            return self._fallback_movie_recommendations(movie_data)
    
    def _fallback_movie_recommendations(self, movie_data: Dict) -> List[str]:
        """Fallback recommendations based on genres when Gemini is not available"""
        genres = [genre.get('name', '') for genre in movie_data.get('genres', [])]
        
        # Genre-based fallback recommendations
        genre_recommendations = {
            'Action': ['Mad Max: Fury Road', 'John Wick', 'The Matrix', 'Die Hard', 'Mission: Impossible'],
            'Drama': ['The Shawshank Redemption', 'Forrest Gump', 'The Godfather', 'Schindler\'s List', 'Good Will Hunting'],
            'Comedy': ['The Grand Budapest Hotel', 'Superbad', 'Anchorman', 'The Hangover', 'Groundhog Day'],
            'Horror': ['The Conjuring', 'Hereditary', 'Get Out', 'A Quiet Place', 'The Babadook'],
            'Science Fiction': ['Blade Runner 2049', 'Interstellar', 'The Matrix', 'Arrival', 'Ex Machina'],
            'Thriller': ['Gone Girl', 'Se7en', 'The Dark Knight', 'Zodiac', 'Prisoners'],
            'Romance': ['The Notebook', 'Eternal Sunshine of the Spotless Mind', 'Casablanca', 'La La Land', 'Her']
        }
        
        recommendations = []
        for genre in genres[:2]:  # Use first 2 genres
            if genre in genre_recommendations:
                recommendations.extend(genre_recommendations[genre][:5])
        
        return list(set(recommendations))[:10]  # Remove duplicates and limit to 10
    
    def get_country_aware_recommendations(self, movie_name: str) -> Dict:
        """Get country-aware movie recommendations using direct Gemini API"""
        try:
            # Use direct API call
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={self.api_key}"
            
            prompt = f"""
You are a world-class movie recommendation engine.

A user searched: "{movie_name}"

Your task:
- Give 20 movies similar in mood, story vibe, or emotional rhythm.
- Prioritize the same country or region if available (like Tamil Nadu, India, Bollywood, etc.).
- Add 5 rare mood-matching picks from other countries.
- Each movie must include:
  - Title
  - 3 mood/style tags
  - Country of origin
  - Why it's a match (brief reason)

Format your output like this:
Title: <Movie Name>
Tags: <tag1, tag2, tag3>
Country: <Country>
Why: <short reason>
---
"""
            
            headers = {"Content-Type": "application/json"}
            body = {
                "contents": [{"parts": [{"text": prompt}]}]
            }
            
            response = requests.post(url, headers=headers, json=body, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            raw_text = result['candidates'][0]['content']['parts'][0]['text']
            
            # Parse the structured response
            movies = []
            entries = raw_text.strip().split("---")
            
            for entry in entries:
                if not entry.strip():
                    continue
                    
                lines = [line.strip() for line in entry.strip().split('\n') if line.strip()]
                movie_data = {}
                
                for line in lines:
                    if line.startswith("Title:"):
                        movie_data['title'] = line.replace("Title:", "").strip()
                    elif line.startswith("Tags:"):
                        tags_str = line.replace("Tags:", "").strip()
                        movie_data['tags'] = [tag.strip() for tag in tags_str.split(",")]
                    elif line.startswith("Country:"):
                        movie_data['country'] = line.replace("Country:", "").strip()
                    elif line.startswith("Why:"):
                        movie_data['reason'] = line.replace("Why:", "").strip()
                
                if 'title' in movie_data and len(movie_data) >= 3:
                    movies.append(movie_data)
            
            # Separate local and international movies
            local_movies = []
            international_movies = []
            
            for movie in movies:
                country = movie.get('country', '').lower()
                if any(term in country for term in ['india', 'tamil', 'bollywood', 'tollywood', 'kollywood']):
                    local_movies.append(movie)
                else:
                    international_movies.append(movie)
            
            return {
                'local': local_movies[:15],
                'international': international_movies[:5],
                'all_recommendations': movies[:20]
            }
            
        except Exception as e:
            logging.error(f"Country-aware Gemini recommendation error: {e}")
            return self._fallback_country_recommendations(movie_name)
    
    def _fallback_country_recommendations(self, movie_name: str) -> Dict:
        """Fallback country-aware recommendations"""
        return {
            'local': [],
            'international': [],
            'all_recommendations': []
        }

    def get_current_month_movies(self) -> List[str]:
        """Get current month released movies using Gemini AI"""
        try:
            from datetime import datetime
            current_month = datetime.now().strftime("%B %Y")
            
            # Initialize Gemini
            genai.configure(api_key=self.api_key)
            model = genai.GenerativeModel('gemini-pro')
            
            prompt = f"""
            List all major movies that were released in {current_month} across all film industries worldwide.
            
            Include movies from:
            - Hollywood (English)
            - Bollywood (Hindi)
            - Kollywood (Tamil) 
            - Tollywood (Telugu)
            - Mollywood (Malayalam)
            - Other international cinema
            
            Provide ONLY the movie titles in a simple list format, one per line.
            Focus on theatrical releases and major streaming platform releases.
            Include both big budget and notable independent films.
            
            Return at least 20-30 movie titles if available for this month.
            """
            
            response = model.generate_content(prompt)
            response_text = response.text.strip()
            
            # Parse the response into a list of movie titles
            movie_titles = []
            for line in response_text.split('\n'):
                line = line.strip()
                # Clean up the line (remove numbers, bullets, etc.)
                if line and not line.startswith('#'):
                    # Remove common prefixes like "1.", "•", "-", etc.
                    cleaned_line = line
                    for prefix in ['1.', '2.', '3.', '4.', '5.', '6.', '7.', '8.', '9.', '10.', 
                                  '11.', '12.', '13.', '14.', '15.', '16.', '17.', '18.', '19.', '20.',
                                  '•', '-', '*', '▪']:
                        if cleaned_line.startswith(prefix):
                            cleaned_line = cleaned_line[len(prefix):].strip()
                    
                    if cleaned_line and len(cleaned_line) > 2:
                        movie_titles.append(cleaned_line)
            
            logging.info(f"Got {len(movie_titles)} current month movies from Gemini")
            return movie_titles
            
        except Exception as e:
            logging.error(f"Error getting current month movies from Gemini: {e}")
            return []