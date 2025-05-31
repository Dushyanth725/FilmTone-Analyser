import os
import google.generativeai as genai
import json
import logging
from typing import Dict, Optional

class GeminiService:
    def __init__(self):
        self.api_key = os.environ.get('GEMINI_API_KEY')
        self.model = None
        if self.api_key:
            try:
                genai.configure(api_key=self.api_key)
                self.model = genai.GenerativeModel('gemini-1.5-flash')
                logging.info("Gemini service initialized successfully")
            except Exception as e:
                logging.error(f"Failed to initialize Gemini service: {e}")
                self.model = None
        else:
            logging.warning("GEMINI_API_KEY not found in environment variables")
    
    def analyze_movie_mood(self, movie_data: Dict) -> Dict:
        """Analyze a movie's mood and emotional characteristics"""
        try:
            # Prepare movie information for analysis
            movie_info = {
                'title': movie_data.get('title', ''),
                'overview': movie_data.get('overview', ''),
                'genres': [genre.get('name', '') for genre in movie_data.get('genres', [])],
                'keywords': movie_data.get('keywords', []),
                'release_date': movie_data.get('release_date', ''),
                'runtime': movie_data.get('runtime', 0),
                'vote_average': movie_data.get('vote_average', 0)
            }
            
            # If Gemini is available, use AI analysis
            if self.model:
                prompt = self._create_mood_analysis_prompt(movie_info)
                
                try:
                    response = self.model.generate_content(prompt)
                    
                    if response and response.text:
                        # Clean the response text
                        response_text = response.text.strip()
                        
                        # Try to extract JSON from the response
                        if response_text.startswith('```json'):
                            response_text = response_text.replace('```json', '').replace('```', '').strip()
                        elif response_text.startswith('```'):
                            response_text = response_text.replace('```', '').strip()
                        
                        try:
                            analysis = json.loads(response_text)
                            logging.info("Successfully generated AI mood analysis")
                            return analysis
                        except json.JSONDecodeError:
                            # If JSON parsing fails, create a basic analysis
                            logging.warning("Failed to parse Gemini response as JSON, using fallback")
                            return self._create_fallback_analysis(movie_info)
                    else:
                        logging.warning("Empty response from Gemini, using fallback")
                        return self._create_fallback_analysis(movie_info)
                except Exception as gemini_error:
                    logging.error(f"Gemini API error: {gemini_error}, using fallback analysis")
                    return self._create_fallback_analysis(movie_info)
            else:
                logging.info("Gemini not available, using enhanced fallback analysis")
                return self._create_fallback_analysis(movie_info)
                
        except Exception as e:
            logging.error(f"Movie mood analysis failed: {e}")
            return self._create_fallback_analysis(movie_data if movie_data else {})
    
    def _create_mood_analysis_prompt(self, movie_info: Dict) -> str:
        """Create a detailed prompt for mood analysis"""
        prompt = f"""
        Analyze the following movie and provide a comprehensive mood and emotional analysis in JSON format:

        Movie Title: {movie_info['title']}
        Overview: {movie_info['overview']}
        Genres: {', '.join(movie_info['genres'])}
        Keywords: {', '.join(movie_info['keywords'][:10])}  # Limit keywords
        Release Year: {movie_info['release_date'][:4] if movie_info['release_date'] else 'Unknown'}
        Runtime: {movie_info['runtime']} minutes
        Rating: {movie_info['vote_average']}/10

        Please analyze and return a JSON object with the following structure:
        {{
            "primary_mood": "string (e.g., 'dark', 'uplifting', 'melancholic', 'intense', 'romantic', 'comedic')",
            "emotional_intensity": float (0.0 to 1.0),
            "emotional_tags": ["tag1", "tag2", "tag3"],
            "narrative_tone": "string (e.g., 'serious', 'lighthearted', 'dramatic', 'satirical')",
            "color_palette": "string (e.g., 'warm', 'cool', 'monochromatic', 'vibrant')",
            "pacing": "string (e.g., 'fast', 'slow', 'moderate', 'varied')",
            "themes": ["theme1", "theme2", "theme3"],
            "target_emotions": ["emotion1", "emotion2"],
            "mood_score": {{
                "happiness": float (0.0 to 1.0),
                "sadness": float (0.0 to 1.0),
                "excitement": float (0.0 to 1.0),
                "fear": float (0.0 to 1.0),
                "romance": float (0.0 to 1.0),
                "suspense": float (0.0 to 1.0)
            }},
            "recommendation_rationale": "string explaining why this movie has this mood profile"
        }}

        Focus on the emotional journey, storytelling approach, visual atmosphere, and psychological impact.
        Be specific and insightful in your analysis.
        """
        
        return prompt
    
    def _create_fallback_analysis(self, movie_info: Dict) -> Dict:
        """Create an enhanced fallback analysis when AI is not available"""
        genres = movie_info.get('genres', [])
        title = movie_info.get('title', 'Unknown')
        overview = movie_info.get('overview', '')
        vote_average = movie_info.get('vote_average', 0)
        
        # Enhanced mood mapping based on genres
        mood_mapping = {
            'Horror': {
                'primary_mood': 'dark', 
                'emotional_intensity': 0.9,
                'tags': ['suspenseful', 'intense', 'thrilling'],
                'tone': 'serious',
                'emotions': ['fear', 'tension']
            },
            'Comedy': {
                'primary_mood': 'uplifting', 
                'emotional_intensity': 0.7,
                'tags': ['funny', 'lighthearted', 'entertaining'],
                'tone': 'lighthearted',
                'emotions': ['joy', 'laughter']
            },
            'Romance': {
                'primary_mood': 'romantic', 
                'emotional_intensity': 0.6,
                'tags': ['heartwarming', 'emotional', 'touching'],
                'tone': 'tender',
                'emotions': ['love', 'warmth']
            },
            'Action': {
                'primary_mood': 'intense', 
                'emotional_intensity': 0.8,
                'tags': ['exciting', 'fast-paced', 'adrenaline'],
                'tone': 'energetic',
                'emotions': ['excitement', 'thrill']
            },
            'Drama': {
                'primary_mood': 'emotional', 
                'emotional_intensity': 0.7,
                'tags': ['thoughtful', 'moving', 'character-driven'],
                'tone': 'serious',
                'emotions': ['empathy', 'reflection']
            },
            'Thriller': {
                'primary_mood': 'suspenseful', 
                'emotional_intensity': 0.8,
                'tags': ['tense', 'gripping', 'mysterious'],
                'tone': 'intense',
                'emotions': ['suspense', 'anxiety']
            },
            'Science Fiction': {
                'primary_mood': 'thought-provoking', 
                'emotional_intensity': 0.6,
                'tags': ['innovative', 'cerebral', 'futuristic'],
                'tone': 'contemplative',
                'emotions': ['wonder', 'curiosity']
            },
            'Fantasy': {
                'primary_mood': 'imaginative', 
                'emotional_intensity': 0.6,
                'tags': ['magical', 'adventurous', 'escapist'],
                'tone': 'whimsical',
                'emotions': ['wonder', 'adventure']
            },
            'Mystery': {
                'primary_mood': 'intriguing', 
                'emotional_intensity': 0.7,
                'tags': ['puzzling', 'mysterious', 'engaging'],
                'tone': 'cerebral',
                'emotions': ['curiosity', 'intrigue']
            },
            'Adventure': {
                'primary_mood': 'exciting', 
                'emotional_intensity': 0.7,
                'tags': ['thrilling', 'exploratory', 'bold'],
                'tone': 'adventurous',
                'emotions': ['excitement', 'freedom']
            }
        }
        
        # Determine primary characteristics from first genre
        primary_mood = 'balanced'
        emotional_intensity = 0.5
        emotional_tags = ['engaging']
        narrative_tone = 'entertaining'
        target_emotions = ['entertainment']
        
        if genres:
            first_genre = genres[0]
            if first_genre in mood_mapping:
                mapping = mood_mapping[first_genre]
                primary_mood = mapping['primary_mood']
                emotional_intensity = mapping['emotional_intensity']
                emotional_tags = mapping['tags']
                narrative_tone = mapping['tone']
                target_emotions = mapping['emotions']
        
        # Create mood scores based on genres
        mood_scores = {
            'happiness': 0.3,
            'sadness': 0.2,
            'excitement': 0.4,
            'fear': 0.1,
            'romance': 0.2,
            'suspense': 0.3
        }
        
        # Adjust mood scores based on genres
        for genre in genres:
            if genre == 'Comedy':
                mood_scores['happiness'] = 0.8
                mood_scores['excitement'] = 0.7
            elif genre == 'Horror':
                mood_scores['fear'] = 0.9
                mood_scores['suspense'] = 0.8
                mood_scores['happiness'] = 0.1
            elif genre == 'Romance':
                mood_scores['romance'] = 0.8
                mood_scores['happiness'] = 0.6
            elif genre == 'Action':
                mood_scores['excitement'] = 0.8
                mood_scores['suspense'] = 0.6
            elif genre == 'Drama':
                mood_scores['sadness'] = 0.5
                mood_scores['happiness'] = 0.4
            elif genre == 'Thriller':
                mood_scores['suspense'] = 0.9
                mood_scores['fear'] = 0.6
        
        # Generate rationale
        genre_text = ', '.join(genres) if genres else 'general entertainment'
        rating_text = f" with a {vote_average}/10 rating" if vote_average > 0 else ""
        
        rationale = f"Genre-based analysis of {genre_text}{rating_text}. The {primary_mood} mood profile suggests strong {narrative_tone} storytelling."
        
        return {
            'primary_mood': primary_mood,
            'emotional_intensity': emotional_intensity,
            'emotional_tags': emotional_tags,
            'narrative_tone': narrative_tone,
            'color_palette': 'varied',
            'pacing': 'moderate',
            'themes': genres,
            'target_emotions': target_emotions,
            'mood_score': mood_scores,
            'recommendation_rationale': rationale
        }
    
    def get_movie_recommendations_prompt(self, mood_analysis: Dict, user_preferences: Dict = None) -> str:
        """Generate a prompt for getting movie recommendations based on mood analysis"""
        prompt = f"""
        Based on the following mood analysis, recommend movies that would appeal to someone who enjoyed this emotional profile:

        Mood Analysis:
        - Primary Mood: {mood_analysis.get('primary_mood', 'Unknown')}
        - Emotional Intensity: {mood_analysis.get('emotional_intensity', 0.5)}
        - Emotional Tags: {', '.join(mood_analysis.get('emotional_tags', []))}
        - Narrative Tone: {mood_analysis.get('narrative_tone', 'Unknown')}
        - Themes: {', '.join(mood_analysis.get('themes', []))}

        Please suggest movies that match this emotional profile and explain why they would be good matches.
        Focus on movies that create similar emotional experiences or complement the viewer's current mood.
        """
        
        return prompt
    
    def enhance_search_query(self, query: str, search_type: str) -> Dict:
        """Use Gemini to enhance and understand search queries"""
        if not self.model:
            return {"enhanced_query": query, "suggestions": []}
        
        try:
            if search_type == "actor":
                prompt = f"""Analyze this actor search query: "{query}"
                Help correct any spelling mistakes and provide the most likely actor name.
                Return JSON: {{"corrected_name": "actor name", "suggestions": ["alternatives"]}}"""
            elif search_type == "director":
                prompt = f"""Analyze this director search query: "{query}"
                Help correct any spelling mistakes and provide the most likely director name.
                Return JSON: {{"corrected_name": "director name", "suggestions": ["alternatives"]}}"""
            else:
                prompt = f"""Analyze this movie search query: "{query}"
                Help correct any spelling mistakes and provide the most likely movie title.
                Return JSON: {{"corrected_title": "movie title", "suggestions": ["alternatives"]}}"""
            
            response = self.model.generate_content(prompt)
            
            if response and response.text:
                response_text = response.text.strip()
                if response_text.startswith('```json'):
                    response_text = response_text.replace('```json', '').replace('```', '').strip()
                
                try:
                    result = json.loads(response_text)
                    return result
                except json.JSONDecodeError:
                    return {"enhanced_query": query, "suggestions": []}
            
        except Exception as e:
            logging.error(f"Error enhancing search query: {e}")
        
        return {"enhanced_query": query, "suggestions": []}
