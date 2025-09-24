from flask import render_template, request, redirect, url_for, flash, session, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import json
import os
import logging
import uuid
from datetime import datetime
from PIL import Image

from app import app, db
from models import User, LikedMovie, WatchlistItem, MoodHistory, MovieReview
from services.tmdb_service import TMDBService
from services.gemini_service import GeminiService
from services.instagram_story_service import instagram_story_service
from services.cinematic_theme_service import CinematicThemeService
from api_protection import secure_api_endpoint, security_manager, protected_api_endpoint, public_api_endpoint
import admin_dashboard  # Import admin dashboard routes
# Simple authentication without external services

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Initialize services
tmdb_service = TMDBService()
gemini_service = GeminiService()
cinematic_theme_service = CinematicThemeService()

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if not username or not password:
            flash('Please fill in all fields.', 'error')
            return render_template('login.html')
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user)
            next_page = request.args.get('next')
            return redirect(next_page or url_for('home'))
        else:
            flash('Invalid username or password.', 'error')
    
    return render_template('login.html')

# Initialize services
tmdb_service = TMDBService()
gemini_service = GeminiService()

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if not all([username, password, confirm_password]):
            flash('Please fill in all fields.', 'error')
            return render_template('signup.html')
        
        if password != confirm_password:
            flash('Passwords do not match.', 'error')
            return render_template('signup.html')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'error')
            return render_template('signup.html')
        
        # Check for existing username
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash('Username already taken. Please choose a different username.', 'error')
            return render_template('signup.html')
        
        try:
            new_user = User(username=username)
            new_user.set_password(password)
            db.session.add(new_user)
            db.session.commit()
            
            login_user(new_user)
            flash('Account created successfully!', 'success')
            return redirect(url_for('home'))
        except Exception as e:
            db.session.rollback()
            logging.error(f"Signup error: {e}")
            flash('An error occurred during registration. Please try again.', 'error')
    
    return render_template('signup.html')

# Simple forgot password functionality

@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    """Simple forgot password - just ask for username and new password"""
    if request.method == 'POST':
        username = request.form.get('username')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')
        
        if not all([username, new_password, confirm_password]):
            flash('Please fill in all fields.', 'error')
            return render_template('forgot_password.html')
        
        if new_password != confirm_password:
            flash('Passwords do not match.', 'error')
            return render_template('forgot_password.html')
        
        if len(new_password) < 6:
            flash('Password must be at least 6 characters long.', 'error')
            return render_template('forgot_password.html')
        
        user = User.query.filter_by(username=username).first()
        if user:
            user.set_password(new_password)
            db.session.commit()
            flash('Password updated successfully! Please log in with your new password.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Username not found.', 'error')
    
    return render_template('forgot_password.html')

@app.route('/auth/forgot-password', methods=['POST'])
def request_password_reset():
    """Request password reset OTP"""
    data = request.get_json()
    username = data.get('username')
    
    if not username:
        return jsonify({'success': False, 'message': 'Username required'})
    
    user = User.query.filter_by(username=username).first()
    if not user:
        return jsonify({'success': False, 'message': 'Username not found'})
    
    # Generate OTP
    otp_code = sms_service.generate_otp()
    
    # Store reset data in session
    import secrets
    reset_token = secrets.token_urlsafe(32)
    session['password_reset'] = {
        'username': username,
        'otp_code': otp_code,
        'token': reset_token,
        'expires_at': sms_service.get_otp_expiry_time().isoformat()
    }
    
    # Send reset OTP
    if sms_service.send_password_reset_otp(user.phone_number, otp_code):
        return jsonify({'success': True, 'message': 'Reset code sent to your phone'})
    else:
        return jsonify({'success': False, 'message': 'Failed to send reset code'})

@app.route('/auth/verify-reset-otp', methods=['POST'])
def verify_reset_otp():
    """Verify OTP for password reset"""
    data = request.get_json()
    username = data.get('username')
    otp_code = data.get('otp_code')
    
    if not username or not otp_code:
        return jsonify({'success': False, 'message': 'Username and OTP required'})
    
    # Check stored reset data
    reset_data = session.get('password_reset')
    if not reset_data:
        return jsonify({'success': False, 'message': 'No reset session found'})
    
    if (reset_data['username'] != username or 
        reset_data['otp_code'] != otp_code):
        return jsonify({'success': False, 'message': 'Invalid OTP'})
    
    # Check if OTP expired
    from datetime import datetime
    expires_at = datetime.fromisoformat(reset_data['expires_at'])
    if not sms_service.is_otp_valid(expires_at):
        return jsonify({'success': False, 'message': 'OTP expired'})
    
    return jsonify({'success': True, 'reset_token': reset_data['token']})

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/home')
@login_required
def home():
    try:
        # Get trending movies
        trending_movies = tmdb_service.get_trending_movies()
        
        # Get user's liked movies and watchlist
        liked_movies = current_user.get_liked_movies()
        watchlist = current_user.get_watchlist()
        
        # Create cinematic theme based on trending movies
        featured_movie = trending_movies[0] if trending_movies else None
        theme_context = {
            'featured_movie': featured_movie,
            'movies': trending_movies[:5]  # Use top 5 for theme analysis
        }
        cinematic_theme = cinematic_theme_service.create_dynamic_theme(theme_context)
        
        # Get AI-powered personalized recommendations based on user's liked movies
        recommended_movies = []
        ai_recommendations = []
        
        if liked_movies:
            # Use the new intelligent Gemini-powered recommendation system
            try:
                # Convert liked movie data to the format expected by Gemini service
                liked_movies_data = []
                for movie in liked_movies:
                    movie_dict = movie.to_dict() if hasattr(movie, 'to_dict') else movie
                    liked_movies_data.append(movie_dict)
                
                # Get personalized recommendations from Gemini AI
                ai_recommendations = gemini_service.analyze_user_preferences_and_recommend(liked_movies_data)
                
                if ai_recommendations:
                    # Convert AI recommendations to actual movie data from TMDB
                    for ai_rec in ai_recommendations[:8]:  # Limit to 8 recommendations
                        try:
                            # Search for the recommended movie in TMDB
                            search_results = tmdb_service.search_movies(ai_rec['title'])
                            if search_results:
                                movie = search_results[0]  # Take the first/best match
                                # Add AI recommendation metadata to the movie
                                movie['ai_powered'] = True
                                movie['match_score'] = ai_rec.get('match_score', '75%')
                                movie['mood_tags'] = ai_rec.get('mood_tags', [])
                                movie['vibe_reason'] = ai_rec.get('vibe_reason', 'Recommended based on your preferences')
                                movie['recommendation_country'] = ai_rec.get('country', 'Unknown')
                                recommended_movies.append(movie)
                        except Exception as e:
                            logging.warning(f"Failed to fetch TMDB data for AI recommendation '{ai_rec['title']}': {e}")
                
                logging.info(f"Generated {len(recommended_movies)} personalized AI recommendations")
                
            except Exception as e:
                logging.warning(f"Failed to get AI-powered recommendations: {e}")
        
        # If no AI recommendations, fall back to genre-based intelligent recommendations
        if not recommended_movies and liked_movies:
            try:
                # Extract genres from liked movies and get intelligent recommendations
                preferred_genres = []
                for movie in liked_movies:
                    movie_dict = movie.to_dict() if hasattr(movie, 'to_dict') else movie
                    if movie_dict.get('genre_ids'):
                        preferred_genres.extend(movie_dict['genre_ids'])
                
                if preferred_genres:
                    from collections import Counter
                    # Get top 3 most liked genres
                    top_genres = [genre for genre, count in Counter(preferred_genres).most_common(3)]
                    genre_movies = tmdb_service.get_movies_by_genre(top_genres)
                    recommended_movies.extend(genre_movies[:15])
                    logging.info(f"Generated {len(recommended_movies)} genre-based recommendations")
            except Exception as e:
                logging.warning(f"Failed to get genre-based recommendations: {e}")
        
        # If still no recommendations, use trending movies as fallback
        if not recommended_movies and trending_movies:
                recommended_movies = trending_movies[:15]
        
        # Remove duplicates and prioritize by user preference similarity
        seen_ids = set()
        unique_recommendations = []
        
        # Add liked movie IDs to seen_ids to avoid recommending already liked movies
        for liked_movie in liked_movies:
            seen_ids.add(liked_movie.get('movie_id'))
        
        for movie in recommended_movies:
            if movie.get('id') and movie['id'] not in seen_ids:
                seen_ids.add(movie['id'])
                unique_recommendations.append(movie)
                if len(unique_recommendations) >= 15:
                    break
        
        # Get "Just Dropped for You" content
        user_preferences = {
            'country': 'US',
            'liked_genres': [],
            'is_adult': True
        }
        
        # Extract preferred genres from liked movies
        if liked_movies:
            genre_counts = {}
            for movie in liked_movies:
                if movie.get('genre_ids'):
                    for genre_id in movie['genre_ids']:
                        genre_counts[genre_id] = genre_counts.get(genre_id, 0) + 1
            
            # Get top 3 most liked genres
            user_preferences['liked_genres'] = sorted(genre_counts.keys(), 
                                                    key=genre_counts.get, reverse=True)[:3]
        
        just_dropped = tmdb_service.get_just_dropped_movies(user_preferences)
        
        return render_template('home.html',
                             trending_movies=trending_movies,
                             recommended_movies=unique_recommendations,
                             just_dropped=just_dropped,
                             liked_movies=liked_movies,
                             watchlist=watchlist,
                             cinematic_theme=cinematic_theme,
                             theme_css=cinematic_theme_service.generate_css_variables(cinematic_theme))
    except Exception as e:
        logging.error(f"Home page error: {e}")
        flash('An error occurred while loading the homepage.', 'error')
        return render_template('home.html',
                             trending_movies=[],
                             recommended_movies=[],
                             liked_movies=[],
                             watchlist=[])

@app.route('/newly-released')
@login_required
def newly_released():
    region = request.args.get('region', 'All')
    try:
        movies_data = tmdb_service.get_newly_released_movies(region)
        
        # Available film industries with enhanced options
        industries = [
            'All',
            'Hollywood',
            'Bollywood', 
            'Kollywood',
            'Tollywood',
            'Mollywood',
            'Korean',
            'Japanese'
        ]
        
        return render_template('newly_released.html', 
                             movies_data=movies_data,
                             selected_region=region,
                             industries=industries)
    except Exception as e:
        logging.error(f"Newly released page error: {e}")
        flash('An error occurred while loading newly released movies.', 'error')
        from datetime import datetime
        return render_template('newly_released.html', 
                             movies_data={
                                 'movies': [], 
                                 'region_name': region, 
                                 'month': datetime.now().strftime('%B %Y'), 
                                 'total_count': 0,
                                 'summary': {
                                     'genre_spotlight': [],
                                     'monthly_vibe': 'Unable to load movies at this time',
                                     'total_releases': 0
                                 }
                             },
                             selected_region=region,
                             industries=industries)

@app.route('/recommend')
@login_required
def recommend():
    return render_template('recommend.html')

@app.route('/api/spell-correct', methods=['POST'])
@login_required
def api_spell_correct():
    try:
        data = request.get_json()
        user_input = data.get('user_input', '').strip()
        
        if not user_input:
            return jsonify({'error': 'Input is required'}), 400
        
        # Get spell correction from Gemini
        correction_result = gemini_service.correct_movie_spelling(user_input)
        
        # If we have a high confidence correction, also search TMDB to verify
        if correction_result.get('confidence', 0) > 70:
            corrected_title = correction_result.get('corrected_title', user_input)
            tmdb_results = tmdb_service.search_movies(corrected_title)
            
            if tmdb_results:
                # Add TMDB verification
                correction_result['tmdb_verified'] = True
                correction_result['tmdb_results'] = tmdb_results[:3]  # Top 3 matches
            else:
                # Lower confidence if TMDB doesn't find the corrected title
                correction_result['confidence'] = max(50, correction_result.get('confidence', 0) - 20)
                correction_result['tmdb_verified'] = False
        
        return jsonify(correction_result)
        
    except Exception as e:
        logging.error(f"Error in spell correction API: {e}")
        return jsonify({'error': 'Spell correction failed'}), 500

@app.route('/api/recommend-worldwide', methods=['POST'])
@login_required
def api_recommend_worldwide():
    try:
        data = request.get_json()
        movie_name = data.get('movie_name', '').strip()
        
        if not movie_name:
            return jsonify({'error': 'Movie name is required'}), 400
        
        # Get country-aware recommendations from Gemini
        gemini_results = gemini_service.get_country_aware_recommendations(movie_name)
        
        # Get full movie details with posters from TMDB for each recommendation
        local_movies_with_details = []
        international_movies_with_details = []
        
        # Process local movies
        for movie in gemini_results.get('local', []):
            tmdb_results = tmdb_service.search_movies(movie['title'])
            if tmdb_results:
                movie_details = tmdb_results[0]
                movie_details.update({
                    'tags': movie.get('tags', []),
                    'country': movie.get('country', ''),
                    'match_reason': movie.get('reason', ''),
                    'recommendation_type': 'Local Match'
                })
                local_movies_with_details.append(movie_details)
        
        # Process international movies
        for movie in gemini_results.get('international', []):
            tmdb_results = tmdb_service.search_movies(movie['title'])
            if tmdb_results:
                movie_details = tmdb_results[0]
                movie_details.update({
                    'tags': movie.get('tags', []),
                    'country': movie.get('country', ''),
                    'match_reason': movie.get('reason', ''),
                    'recommendation_type': 'International Match'
                })
                international_movies_with_details.append(movie_details)
        
        return jsonify({
            'movie_searched': movie_name,
            'local': local_movies_with_details[:15],
            'international': international_movies_with_details[:5],
            'total_found': len(local_movies_with_details) + len(international_movies_with_details)
        })
        
    except Exception as e:
        logging.error(f"Worldwide recommendation API error: {e}")
        return jsonify({'error': 'An error occurred while generating recommendations'}), 500

@app.route('/api/recommend', methods=['POST'])
@login_required
def api_recommend():
    try:
        data = request.get_json()
        movie_title = data.get('movie_title', '').strip()
        selected_movie_id = data.get('selected_movie_id')
        
        if not movie_title:
            return jsonify({'error': 'Movie title is required'}), 400
        
        # If no specific movie selected, search for duplicates first
        if not selected_movie_id:
            search_results = tmdb_service.search_movies(movie_title)
            if not search_results:
                return jsonify({'error': 'Movie not found'}), 404
            
            # Check for multiple results with similar titles
            exact_matches = [movie for movie in search_results[:5] if movie.get('title', '').lower() == movie_title.lower()]
            similar_matches = [movie for movie in search_results[:8] if movie not in exact_matches]
            
            # If multiple potential matches found, return them for user selection
            if len(exact_matches) > 1 or (len(exact_matches) >= 1 and len(similar_matches) >= 1):
                potential_matches = exact_matches + similar_matches
                return jsonify({
                    'multiple_matches': True,
                    'movies': potential_matches[:6]  # Limit to 6 options
                })
            
            target_movie = search_results[0]
        else:
            # User selected a specific movie from duplicates
            target_movie = tmdb_service.get_movie_details(selected_movie_id)
            if not target_movie:
                return jsonify({'error': 'Selected movie not found'}), 404
        
        # Get detailed movie info if not already fetched
        if not selected_movie_id:
            movie_details = tmdb_service.get_movie_details(target_movie['id'])
        else:
            movie_details = target_movie
        
        # Get movie keywords for enhanced analysis
        movie_with_keywords = tmdb_service.get_movie_details(movie_details['id'])
        
        # Analyze the target movie's mood first
        mood_analysis = gemini_service.analyze_movie_mood(movie_with_keywords)
        
        # Use Gemini to get movie recommendations in clean title format
        gemini_recommendations = gemini_service.get_movie_recommendations(movie_with_keywords)
        
        # Use the enhanced TMDB method to get full movie details with posters
        recommendations = tmdb_service.get_recommendations_with_posters(gemini_recommendations)
        
        # Add vibe match percentages and match reasons
        mood_matched_movies = []
        for i, movie in enumerate(recommendations[:15]):
            # Calculate vibe match percentage based on position and mood analysis
            base_score = max(95 - (i * 3), 60)  # Decreasing score from 95% to 60%
            vibe_match = min(base_score + (mood_analysis.get('emotional_intensity', 0.5) * 10), 98)
            
            movie['vibe_match'] = round(vibe_match, 1)
            movie['match_reason'] = _generate_match_reason(movie, mood_analysis)
            mood_matched_movies.append(movie)
        
        # Save to mood history
        try:
            mood_entry = MoodHistory(
                user_id=current_user.id,
                mood=mood_analysis.get('primary_mood', 'Unknown'),
                movie_title=target_movie['title'],
                movie_id=target_movie['id'],
                score=mood_analysis.get('emotional_intensity', 0.0),
                recommendation_type='Mood Analysis'
            )
            db.session.add(mood_entry)
            db.session.commit()
        except Exception as e:
            logging.error(f"Error saving mood history: {e}")
        
        return jsonify({
            'target_movie': target_movie,
            'mood_analysis': mood_analysis,
            'recommendations': mood_matched_movies
        })
        
    except Exception as e:
        logging.error(f"Recommendation API error: {e}")
        return jsonify({'error': 'An error occurred while generating recommendations'}), 500

def _analyze_user_movie_preferences(liked_movies):
    """Analyze user's movie preferences to understand their taste"""
    try:
        if not liked_movies:
            return {}
        
        # Extract genres and ratings from liked movies
        genres = []
        ratings = []
        
        for movie in liked_movies:
            if movie.get('genre_ids'):
                genres.extend(movie['genre_ids'])
            if movie.get('vote_average'):
                ratings.append(movie['vote_average'])
        
        # Calculate preferences
        from collections import Counter
        genre_preferences = Counter(genres)
        avg_rating_preference = sum(ratings) / len(ratings) if ratings else 7.0
        
        return {
            'preferred_genres': dict(genre_preferences.most_common(5)),
            'avg_rating_preference': avg_rating_preference,
            'total_liked': len(liked_movies)
        }
    except Exception as e:
        logging.error(f"Error analyzing user preferences: {e}")
        return {}

def _generate_match_reason(movie, mood_analysis):
    """Generate a one-sentence reason for the movie match"""
    primary_mood = mood_analysis.get('primary_mood', 'engaging')
    genre = movie.get('genres', [{}])[0].get('name', 'drama') if movie.get('genres') else 'drama'
    
    reasons = [
        f"Shares the same {primary_mood} energy and {genre.lower()} storytelling style.",
        f"Matches the {primary_mood} tone with similar emotional depth.",
        f"Features comparable {primary_mood} themes and narrative structure.",
        f"Delivers the same {primary_mood} atmosphere through {genre.lower()} elements."
    ]
    
    import random
    return random.choice(reasons)

@app.route('/search')
@login_required
def search():
    query = request.args.get('q', '').strip()
    filter_type = request.args.get('filter', 'movie')
    
    if not query:
        return render_template('search.html', query='', filter_type=filter_type)
    
    try:
        results = []
        director_results = {}
        
        if filter_type == 'movie':
            results = tmdb_service.search_movies(query)
        elif filter_type == 'actor':
            results = tmdb_service.search_by_person(query)
        elif filter_type == 'director':
            director_results = tmdb_service.search_by_director(query)
        
        return render_template('search.html', 
                             query=query, 
                             filter_type=filter_type,
                             results=results,
                             director_results=director_results)
                             
    except Exception as e:
        logging.error(f"Search error: {e}")
        flash('An error occurred while searching. Please try again.', 'error')
        return render_template('search.html', query=query, filter_type=filter_type)

@app.route('/watchlist')
@login_required
def watchlist():
    user_watchlist = current_user.get_watchlist()
    return render_template('watchlist.html', watchlist=user_watchlist)

@app.route('/api/like_movie', methods=['POST'])
@login_required
def like_movie():
    try:
        data = request.get_json()
        movie_id = data.get('movie_id')
        
        if not movie_id:
            return jsonify({'error': 'Movie ID is required'}), 400
        
        # Check if already liked
        existing_like = LikedMovie.query.filter_by(
            user_id=current_user.id,
            movie_id=movie_id
        ).first()
        
        if existing_like:
            # Unlike the movie
            db.session.delete(existing_like)
            db.session.commit()
            return jsonify({'message': 'Movie unliked', 'action': 'unliked'}), 200
        
        # Get movie details from TMDB
        movie_details = tmdb_service.get_movie_details(movie_id)
        if not movie_details:
            return jsonify({'error': 'Movie not found'}), 404
        
        # Add to liked movies
        liked_movie = LikedMovie(
            user_id=current_user.id,
            movie_id=movie_id,
            title=movie_details.get('title', ''),
            poster_path=movie_details.get('poster_path', ''),
            overview=movie_details.get('overview', ''),
            release_date=movie_details.get('release_date', ''),
            genre_ids=json.dumps([genre['id'] for genre in movie_details.get('genres', [])]),
            vote_average=movie_details.get('vote_average', 0.0)
        )
        
        db.session.add(liked_movie)
        db.session.commit()
        
        return jsonify({'message': 'Movie liked successfully', 'action': 'liked'}), 200
        
    except Exception as e:
        db.session.rollback()
        logging.error(f"Like movie error: {e}")
        return jsonify({'error': 'An error occurred'}), 500

@app.route('/api/add_to_watchlist', methods=['POST'])
@login_required
def add_to_watchlist():
    try:
        data = request.get_json()
        movie_id = data.get('movie_id')
        
        if not movie_id:
            return jsonify({'error': 'Movie ID is required'}), 400
        
        # Check if already in watchlist
        existing_item = WatchlistItem.query.filter_by(
            user_id=current_user.id,
            movie_id=movie_id
        ).first()
        
        if existing_item:
            # Remove from watchlist
            db.session.delete(existing_item)
            db.session.commit()
            return jsonify({'message': 'Movie removed from watchlist', 'action': 'removed'}), 200
        
        # Get movie details from TMDB
        movie_details = tmdb_service.get_movie_details(movie_id)
        if not movie_details:
            return jsonify({'error': 'Movie not found'}), 404
        
        # Add to watchlist
        watchlist_item = WatchlistItem(
            user_id=current_user.id,
            movie_id=movie_id,
            title=movie_details.get('title', ''),
            poster_path=movie_details.get('poster_path', ''),
            overview=movie_details.get('overview', ''),
            release_date=movie_details.get('release_date', ''),
            genre_ids=json.dumps([genre['id'] for genre in movie_details.get('genres', [])]),
            vote_average=movie_details.get('vote_average', 0.0)
        )
        
        db.session.add(watchlist_item)
        db.session.commit()
        
        return jsonify({'message': 'Movie added to watchlist successfully', 'action': 'added'}), 200
        
    except Exception as e:
        db.session.rollback()
        logging.error(f"Add to watchlist error: {e}")
        return jsonify({'error': 'An error occurred'}), 500

@app.route('/api/remove_from_watchlist', methods=['POST'])
@login_required
def remove_from_watchlist():
    try:
        data = request.get_json()
        movie_id = data.get('movie_id')
        
        if not movie_id:
            return jsonify({'error': 'Movie ID is required'}), 400
        
        # Find and remove from watchlist
        watchlist_item = WatchlistItem.query.filter_by(
            user_id=current_user.id,
            movie_id=movie_id
        ).first()
        
        if not watchlist_item:
            return jsonify({'error': 'Movie not found in watchlist'}), 404
        
        db.session.delete(watchlist_item)
        db.session.commit()
        
        return jsonify({'message': 'Movie removed from watchlist successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        logging.error(f"Remove from watchlist error: {e}")
        return jsonify({'error': 'An error occurred'}), 500

@app.route('/api/movie_details/<int:movie_id>')
@login_required
def get_movie_details(movie_id):
    try:
        movie_details = tmdb_service.get_movie_details(movie_id)
        if not movie_details:
            return jsonify({'error': 'Movie not found'}), 404
        
        # Check if user has liked or added to watchlist
        is_liked = LikedMovie.query.filter_by(
            user_id=current_user.id,
            movie_id=movie_id
        ).first() is not None
        
        is_in_watchlist = WatchlistItem.query.filter_by(
            user_id=current_user.id,
            movie_id=movie_id
        ).first() is not None
        
        movie_details['is_liked'] = is_liked
        movie_details['is_in_watchlist'] = is_in_watchlist
        
        # Get reviews for this movie
        reviews = MovieReview.query.filter_by(movie_id=movie_id).order_by(MovieReview.timestamp.desc()).all()
        movie_details['reviews'] = [review.to_dict() for review in reviews]
        
        # Calculate average rating
        if reviews:
            avg_rating = sum(review.rating for review in reviews) / len(reviews)
            movie_details['average_rating'] = round(avg_rating, 1)
            movie_details['total_reviews'] = len(reviews)
        else:
            movie_details['average_rating'] = 0
            movie_details['total_reviews'] = 0
            
        # Check if current user has reviewed this movie
        user_review = MovieReview.query.filter_by(movie_id=movie_id, user_id=current_user.id).first()
        movie_details['user_review'] = user_review.to_dict() if user_review else None
        
        return jsonify(movie_details)
        
    except Exception as e:
        logging.error(f"Get movie details error: {e}")
        return jsonify({'error': 'An error occurred'}), 500

@app.route('/api/submit_review', methods=['POST'])
@login_required
def submit_review():
    try:
        data = request.get_json()
        movie_id = data.get('movie_id')
        movie_title = data.get('movie_title')
        rating = data.get('rating')
        review_text = data.get('review_text', '').strip()
        
        if not all([movie_id, movie_title, rating]):
            return jsonify({'error': 'Movie ID, title, and rating are required'}), 400
        
        if not isinstance(rating, int) or rating < 1 or rating > 5:
            return jsonify({'error': 'Rating must be between 1 and 5 stars'}), 400
        
        # Check if user already reviewed this movie
        existing_review = MovieReview.query.filter_by(
            movie_id=movie_id,
            user_id=current_user.id
        ).first()
        
        if existing_review:
            # Update existing review
            existing_review.rating = rating
            existing_review.review_text = review_text
            existing_review.timestamp = datetime.utcnow()
            action = 'updated'
        else:
            # Create new review
            new_review = MovieReview(
                user_id=current_user.id,
                movie_id=movie_id,
                movie_title=movie_title,
                rating=rating,
                review_text=review_text
            )
            db.session.add(new_review)
            action = 'submitted'
        
        db.session.commit()
        return jsonify({'message': f'Review {action} successfully!', 'action': action}), 200
        
    except Exception as e:
        db.session.rollback()
        logging.error(f"Submit review error: {e}")
        return jsonify({'error': 'An error occurred while submitting review'}), 500

@app.route('/api/delete_review', methods=['POST'])
@login_required
def delete_review():
    try:
        data = request.get_json()
        movie_id = data.get('movie_id')
        
        if not movie_id:
            return jsonify({'error': 'Movie ID is required'}), 400
        
        review = MovieReview.query.filter_by(
            movie_id=movie_id,
            user_id=current_user.id
        ).first()
        
        if not review:
            return jsonify({'error': 'Review not found'}), 404
        
        db.session.delete(review)
        db.session.commit()
        
        return jsonify({'message': 'Review deleted successfully!'}), 200
        
    except Exception as e:
        db.session.rollback()
        logging.error(f"Delete review error: {e}")
        return jsonify({'error': 'An error occurred while deleting review'}), 500

@app.route('/api/user_reviews/<int:user_id>')
@login_required
def get_user_reviews(user_id):
    try:
        reviews = MovieReview.query.filter_by(user_id=user_id).order_by(MovieReview.timestamp.desc()).all()
        return jsonify([review.to_dict() for review in reviews])
    except Exception as e:
        logging.error(f"Get user reviews error: {e}")
        return jsonify({'error': 'An error occurred'}), 500

@app.route('/profile')
@login_required
def profile():
    # Get user statistics
    liked_count = LikedMovie.query.filter_by(user_id=current_user.id).count()
    watchlist_count = WatchlistItem.query.filter_by(user_id=current_user.id).count()
    mood_history = MoodHistory.query.filter_by(user_id=current_user.id).order_by(MoodHistory.timestamp.desc()).limit(10).all()
    
    # Calculate some stats
    total_interactions = liked_count + watchlist_count
    recent_moods = [entry.mood for entry in mood_history[:5]]
    
    return render_template('profile.html', 
                         user=current_user,
                         liked_count=liked_count,
                         watchlist_count=watchlist_count,
                         total_interactions=total_interactions,
                         recent_moods=recent_moods,
                         mood_history=mood_history)

@app.route('/settings')
@login_required  
def settings():
    return render_template('settings.html')

# Configuration for file uploads
UPLOAD_FOLDER = 'static/uploads/profile_pictures'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def resize_image(image_path, size=(200, 200)):
    """Resize and optimize uploaded image"""
    try:
        with Image.open(image_path) as img:
            # Convert to RGB if necessary
            if img.mode in ('RGBA', 'LA', 'P'):
                img = img.convert('RGB')
            
            # Resize image while maintaining aspect ratio
            img.thumbnail(size, Image.Resampling.LANCZOS)
            
            # Create a square image with padding if needed
            new_img = Image.new('RGB', size, (255, 255, 255))
            
            # Center the image
            x = (size[0] - img.width) // 2
            y = (size[1] - img.height) // 2
            new_img.paste(img, (x, y))
            
            # Save optimized image
            new_img.save(image_path, 'JPEG', quality=85, optimize=True)
            return True
    except Exception as e:
        logging.error(f"Error resizing image: {e}")
        return False

@app.route('/upload-profile-picture', methods=['POST'])
@login_required
def upload_profile_picture():
    try:
        if 'profile_picture' not in request.files:
            return jsonify({'error': 'No file selected'}), 400
        
        file = request.files['profile_picture']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Please upload PNG, JPG, JPEG, or GIF files.'}), 400
        
        # Check file size
        if len(file.read()) > MAX_FILE_SIZE:
            return jsonify({'error': 'File too large. Maximum size is 5MB.'}), 400
        
        file.seek(0)  # Reset file pointer
        
        # Generate unique filename
        file_extension = file.filename.rsplit('.', 1)[1].lower()
        filename = f"{current_user.id}_{uuid.uuid4().hex}.{file_extension}"
        
        # Ensure upload directory exists
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)
        
        # Save file
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(file_path)
        
        # Resize and optimize image
        if not resize_image(file_path):
            os.remove(file_path)
            return jsonify({'error': 'Failed to process image'}), 500
        
        # Remove old profile picture if exists
        if current_user.profile_picture:
            old_file_path = os.path.join('static', current_user.profile_picture.lstrip('/'))
            if os.path.exists(old_file_path):
                try:
                    os.remove(old_file_path)
                except Exception as e:
                    logging.warning(f"Could not remove old profile picture: {e}")
        
        # Update user's profile picture in database
        current_user.profile_picture = f'/uploads/profile_pictures/{filename}'
        db.session.commit()
        
        return jsonify({
            'success': True,
            'profile_picture_url': current_user.profile_picture,
            'message': 'Profile picture updated successfully!'
        })
        
    except Exception as e:
        logging.error(f"Error uploading profile picture: {e}")
        return jsonify({'error': 'Failed to upload profile picture'}), 500

@app.route('/remove-profile-picture', methods=['POST'])
@login_required
def remove_profile_picture():
    try:
        # Remove file from filesystem
        if current_user.profile_picture:
            file_path = os.path.join('static', current_user.profile_picture.lstrip('/'))
            if os.path.exists(file_path):
                try:
                    os.remove(file_path)
                except Exception as e:
                    logging.warning(f"Could not remove profile picture file: {e}")
        
        # Update database
        current_user.profile_picture = None
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Profile picture removed successfully!'
        })
        
    except Exception as e:
        logging.error(f"Error removing profile picture: {e}")
        return jsonify({'error': 'Failed to remove profile picture'}), 500

# Review System API Routes
@app.route('/api/movies/<int:movie_id>/reviews')
@login_required
def get_movie_reviews(movie_id):
    """Get all reviews for a specific movie"""
    try:
        reviews = MovieReview.query.filter_by(movie_id=movie_id).order_by(MovieReview.timestamp.desc()).all()
        return jsonify([review.to_dict() for review in reviews])
    except Exception as e:
        logging.error(f"Error fetching movie reviews: {e}")
        return jsonify({'error': 'Failed to fetch reviews'}), 500

@app.route('/api/submit_review', methods=['POST'])
@login_required
def api_submit_review():
    """Submit a movie review via API"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        movie_id = data.get('movie_id')
        rating = data.get('rating')
        review_text = data.get('review_text', '').strip()
        movie_title = data.get('movie_title', 'Unknown Movie')
        
        # Validation
        if not movie_id or not isinstance(movie_id, int):
            return jsonify({'error': 'Valid movie ID is required'}), 400
        
        if not rating or not isinstance(rating, int) or rating < 1 or rating > 5:
            return jsonify({'error': 'Rating must be between 1 and 5 stars'}), 400
        
        if len(review_text) < 5:
            return jsonify({'error': 'Review must be at least 5 characters long'}), 400
        
        # Check if user already reviewed this movie
        existing_review = MovieReview.query.filter_by(
            user_id=current_user.id,
            movie_id=movie_id
        ).first()
        
        if existing_review:
            # Update existing review
            existing_review.rating = rating
            existing_review.review_text = review_text
            existing_review.timestamp = datetime.utcnow()
        else:
            # Create new review
            new_review = MovieReview(
                user_id=current_user.id,
                movie_id=movie_id,
                movie_title=movie_title,
                rating=rating,
                review_text=review_text
            )
            db.session.add(new_review)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Review submitted successfully'
        })
        
    except Exception as e:
        logging.error(f"Error submitting review: {e}")
        db.session.rollback()
        return jsonify({'error': 'Failed to submit review'}), 500

# User Profile Viewing Routes
@app.route('/user/<username>')
@login_required
def view_user_profile(username):
    """View another user's public profile"""
    try:
        user = User.query.filter_by(username=username).first()
        if not user:
            flash('User not found', 'error')
            return redirect(url_for('home'))
        
        # Get user's reviews
        reviews = MovieReview.query.filter_by(user_id=user.id).order_by(MovieReview.timestamp.desc()).limit(10).all()
        
        # Get user's liked movies
        liked_movies = LikedMovie.query.filter_by(user_id=user.id).order_by(LikedMovie.timestamp.desc()).limit(20).all()
        
        # Calculate stats
        total_reviews = MovieReview.query.filter_by(user_id=user.id).count()
        total_likes = LikedMovie.query.filter_by(user_id=user.id).count()
        
        # Calculate average rating
        avg_rating_result = db.session.query(db.func.avg(MovieReview.rating)).filter_by(user_id=user.id).scalar()
        avg_rating = round(avg_rating_result, 1) if avg_rating_result else 0.0
        
        return render_template('user_profile.html', 
                             profile_user=user,
                             reviews=reviews,
                             liked_movies=liked_movies,
                             total_reviews=total_reviews,
                             total_likes=total_likes,
                             avg_rating=avg_rating)
        
    except Exception as e:
        logging.error(f"Error viewing user profile: {e}")
        flash('Error loading user profile', 'error')
        return redirect(url_for('home'))

@app.route('/api/generate-story/<int:movie_id>')
@login_required
def generate_instagram_story(movie_id):
    """Generate Instagram Story image for a movie"""
    try:
        # Get movie details from TMDB
        movie_data = tmdb_service.get_movie_details(movie_id)
        if not movie_data:
            return jsonify({'error': 'Movie not found'}), 404
        
        # Calculate AI match score based on user's preferences
        ai_score = None
        if current_user.is_authenticated:
            liked_movies = current_user.get_liked_movies()
            if liked_movies:
                # Simple scoring based on genre overlap
                user_genres = set()
                for liked in liked_movies:
                    if liked.genre_ids:
                        try:
                            genres = json.loads(liked.genre_ids)
                            user_genres.update(genres)
                        except:
                            pass
                
                # Handle both genre formats from TMDB
                movie_genres = set()
                if 'genre_ids' in movie_data:
                    movie_genres = set(movie_data['genre_ids'])
                elif 'genres' in movie_data:
                    movie_genres = set([genre['id'] for genre in movie_data['genres']])
                
                if user_genres and movie_genres:
                    overlap = len(user_genres.intersection(movie_genres))
                    total_genres = len(user_genres.union(movie_genres))
                    ai_score = min(95, max(70, int((overlap / total_genres) * 100) + 20))
        
        # Generate story image
        story_buffer = instagram_story_service.create_story_image(movie_data, ai_score)
        
        # Return image as response
        from flask import send_file
        return send_file(
            story_buffer,
            mimetype='image/jpeg',
            as_attachment=True,
            download_name=f"{movie_data.get('title', 'movie')}_story.jpg"
        )
        
    except Exception as e:
        logging.error(f"Error generating Instagram story: {str(e)}")
        return jsonify({'error': 'Failed to generate story image'}), 500


