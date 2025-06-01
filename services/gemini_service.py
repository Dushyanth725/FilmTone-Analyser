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
                self.genai = genai
                genai.configure(api_key=self.api_key)
                self.model = genai.GenerativeModel('gemini-1.5-flash-latest')
                logging.info("Gemini service initialized successfully")
            except Exception as e:
                logging.error(f"Failed to initialize Gemini service: {e}")
                # Use direct API calls as fallback
                self.model = None
                self.genai = None
        else:
            logging.info("Gemini API key not provided, using enhanced fallback analysis")
            self.genai = None
    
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
            if self.genai:
                self.genai.configure(api_key=self.api_key)
                model = self.genai.GenerativeModel('gemini-pro')
            else:
                import google.generativeai as genai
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

    def analyze_user_preferences_and_recommend(self, liked_movies: List[Dict]) -> List[Dict]:
        """Analyze user's liked movies and provide personalized recommendations"""
        if not liked_movies:
            return []
            
        if self.model:
            try:
                return self._gemini_personalized_recommendations(liked_movies)
            except Exception as e:
                logging.error(f"Gemini personalized recommendations failed: {e}")
                return self._fallback_personalized_recommendations(liked_movies)
        else:
            return self._fallback_personalized_recommendations(liked_movies)
    
    def _gemini_personalized_recommendations(self, liked_movies: List[Dict]) -> List[Dict]:
        """Use Gemini AI for sophisticated personalized recommendations"""
        try:
            # Prepare the user's movie data for analysis
            movie_data_text = ""
            for i, movie in enumerate(liked_movies[-10:], 1):  # Analyze last 10 liked movies
                genres = movie.get('genre_ids', [])
                genre_text = ', '.join([str(g) for g in genres]) if genres else "Unknown"
                
                movie_data_text += f"""
{i}. "{movie.get('title', 'Unknown')}"
   - Genres: {genre_text}
   - Overview: {movie.get('overview', 'No overview available')[:200]}...
   - Rating: {movie.get('vote_average', 'N/A')}
   - Release Year: {movie.get('release_date', 'Unknown')[:4] if movie.get('release_date') else 'Unknown'}
"""

            prompt = f"""You are a movie recommendation engine that specializes in analyzing a user's emotional and cinematic preferences based on the movies they liked. Your goal is to provide a list of highly personalized movie suggestions.

Analyze the following liked movies by the user:
{movie_data_text}

Your task:
1. Extract the dominant genres, emotional tone (mood), and storytelling style.
2. Identify patterns or unique elements (e.g., slow-burn thrillers, morally grey characters, strong female leads, minimalist visuals, nostalgic tone, etc.).
3. Recommend 6-8 movies that:
   - Match or deeply resonate with the user's emotional and genre preferences.
   - Include a mix of perfect matches, hidden gems, and bold suggestions that still align with the user's taste.
   - Come from multiple countries if the user seems globally open.
   - Are not already in the user's liked list.

For each movie recommendation, include:
- Match percentage (how closely it fits the user's taste)
- Mood tags (e.g., nostalgic, tragic, adrenaline-fueled)
- A short vibe connection line

Format output as valid JSON array:
[
  {{
    "title": "Movie Title",
    "match_score": "92%",
    "genre": ["Thriller", "Mystery"],
    "country": "France",
    "mood_tags": ["psychological", "suspenseful", "slow-burn"],
    "vibe_reason": "Shares the emotional ambiguity and pacing of your liked films"
  }}
]

Respond only with valid JSON array, no additional text."""

            response = self.model.generate_content(prompt)
            
            if response and hasattr(response, 'text'):
                import json
                try:
                    # Clean up the response text
                    response_text = response.text.strip()
                    # Remove any markdown formatting
                    if response_text.startswith('```json'):
                        response_text = response_text[7:]
                    if response_text.endswith('```'):
                        response_text = response_text[:-3]
                    
                    recommendations = json.loads(response_text.strip())
                    
                    # Validate and format the recommendations
                    formatted_recommendations = []
                    for rec in recommendations[:8]:  # Limit to 8 recommendations
                        if isinstance(rec, dict) and 'title' in rec:
                            formatted_recommendations.append({
                                'title': rec.get('title', 'Unknown'),
                                'match_score': rec.get('match_score', '75%'),
                                'genres': rec.get('genre', []),
                                'country': rec.get('country', 'Unknown'),
                                'mood_tags': rec.get('mood_tags', []),
                                'vibe_reason': rec.get('vibe_reason', 'Recommended based on your preferences'),
                                'ai_powered': True
                            })
                    
                    logging.info(f"Generated {len(formatted_recommendations)} AI-powered recommendations")
                    return formatted_recommendations
                    
                except json.JSONDecodeError as e:
                    logging.error(f"Failed to parse Gemini recommendations JSON: {e}")
                    return []
            else:
                logging.error("No response from Gemini for personalized recommendations")
                return []
                
        except Exception as e:
            logging.error(f"Error in Gemini personalized recommendations: {e}")
            return []
    
    def _fallback_personalized_recommendations(self, liked_movies: List[Dict]) -> List[Dict]:
        """Enhanced fallback recommendations when Gemini is not available"""
        try:
            from collections import Counter
            
            # Analyze user's genre preferences
            all_genres = []
            for movie in liked_movies:
                if movie.get('genre_ids'):
                    all_genres.extend(movie['genre_ids'])
            
            if not all_genres:
                return []
            
            # Get top genres and create intelligent recommendations
            top_genres = [genre for genre, count in Counter(all_genres).most_common(3)]
            
            # Create mood-based recommendations based on genre patterns
            recommendations = []
            
            # Genre mapping for mood inference
            genre_moods = {
                28: ["action-packed", "thrilling", "adrenaline"],  # Action
                35: ["lighthearted", "humorous", "uplifting"],     # Comedy
                18: ["emotional", "dramatic", "character-driven"], # Drama
                27: ["suspenseful", "dark", "intense"],           # Horror
                10749: ["romantic", "emotional", "heartwarming"], # Romance
                53: ["tense", "psychological", "gripping"],       # Thriller
                878: ["futuristic", "thought-provoking", "innovative"], # Sci-Fi
                9648: ["mysterious", "intriguing", "cerebral"]    # Mystery
            }
            
            for i, genre in enumerate(top_genres):
                mood_tags = genre_moods.get(genre, ["engaging", "captivating"])
                
                recommendations.append({
                    'title': f"Curated Selection {i+1}",
                    'match_score': f"{85 - i*5}%",
                    'genres': [genre],
                    'country': 'Various',
                    'mood_tags': mood_tags,
                    'vibe_reason': f"Matches your preference for {mood_tags[0]} films",
                    'ai_powered': False,
                    'fallback': True
                })
            
            return recommendations
            
        except Exception as e:
            logging.error(f"Error in fallback personalized recommendations: {e}")
            return []
    
    def correct_movie_spelling(self, user_input: str) -> Dict:
        """Use Gemini to correct movie title spelling and suggest the most likely intended movie"""
        try:
            if self.model:
                prompt = f"""
                A user typed "{user_input}" when searching for a movie. This might contain spelling errors or be incomplete.
                
                Your task:
                1. Identify what movie they most likely meant
                2. Provide the correct, exact movie title
                3. Give a confidence score (0-100)
                4. If unsure, suggest up to 3 possible movies they might have meant
                
                Respond in JSON format:
                {{
                    "corrected_title": "exact movie title",
                    "confidence": 85,
                    "original_input": "{user_input}",
                    "suggestions": ["Movie Title 1", "Movie Title 2", "Movie Title 3"],
                    "correction_type": "spelling_error" or "partial_match" or "no_correction_needed"
                }}
                
                Examples:
                - "incption" → "Inception" (spelling error)
                - "dark knigh" → "The Dark Knight" (partial match)
                - "Titanic" → "Titanic" (no correction needed)
                """
                
                response = self.model.generate_content(prompt)
                
                # Parse JSON response
                import json
                try:
                    result = json.loads(response.text)
                    return result
                except json.JSONDecodeError:
                    # Fallback parsing
                    return self._fallback_spell_correction(user_input)
            else:
                return self._fallback_spell_correction(user_input)
                
        except Exception as e:
            logging.error(f"Error in spell correction: {e}")
            return self._fallback_spell_correction(user_input)
    
    def _fallback_spell_correction(self, user_input: str) -> Dict:
        """Fallback spell correction without AI"""
        # Simple fallback - just return the input with basic analysis
        return {
            "corrected_title": user_input.title(),
            "confidence": 50,
            "original_input": user_input,
            "suggestions": [user_input.title()],
            "correction_type": "no_correction_needed"
        }