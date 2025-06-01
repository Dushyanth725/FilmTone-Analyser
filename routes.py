from flask import render_template, request, redirect, url_for, flash, session, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import json
import logging

from app import app, db
from models import User, LikedMovie, WatchlistItem, MoodHistory
from services.tmdb_service import TMDBService
from services.gemini_service import GeminiService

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
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not email or not password:
            flash('Please fill in all fields.', 'error')
            return render_template('login.html')
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            login_user(user)
            next_page = request.args.get('next')
            return redirect(next_page or url_for('home'))
        else:
            flash('Invalid email or password.', 'error')
    
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if not email or not password or not confirm_password:
            flash('Please fill in all fields.', 'error')
            return render_template('signup.html')
        
        if password != confirm_password:
            flash('Passwords do not match.', 'error')
            return render_template('signup.html')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'error')
            return render_template('signup.html')
        
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('Email already registered. Please use a different email.', 'error')
            return render_template('signup.html')
        
        try:
            new_user = User(email=email)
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
        
        # Get AI-powered personalized recommendations based on user's liked movies
        recommended_movies = []
        if liked_movies:
            # Analyze user's movie preferences using AI
            user_mood_preferences = _analyze_user_movie_preferences(liked_movies)
            
            # Get recommendations based on mood analysis
            for movie_data in liked_movies[-3:]:  # Analyze last 3 liked movies
                try:
                    # Get detailed movie info for analysis
                    movie_details = tmdb_service.get_movie_details(movie_data['movie_id'])
                    if movie_details:
                        # Analyze the movie's mood
                        mood_analysis = gemini_service.analyze_movie_mood(movie_details)
                        
                        # Get mood-based recommendations
                        mood_recommendations = tmdb_service.get_mood_based_recommendations(mood_analysis, movie_details)
                        if mood_recommendations:
                            recommended_movies.extend(mood_recommendations[:5])  # Add top 5 per movie
                except Exception as e:
                    logging.warning(f"Failed to get AI recommendations for movie {movie_data.get('title')}: {e}")
                    # Fallback to similar movies
                    similar_movies = tmdb_service.get_similar_movies(movie_data['movie_id'])
                    if similar_movies:
                        recommended_movies.extend(similar_movies[:3])
        
        # If no personalized recommendations, get intelligent genre-based recommendations
        if not recommended_movies:
            if liked_movies:
                # Extract genres from liked movies and get intelligent recommendations
                preferred_genres = []
                for movie in liked_movies:
                    if movie.get('genre_ids'):
                        preferred_genres.extend(movie['genre_ids'])
                
                if preferred_genres:
                    from collections import Counter
                    # Get top 3 most liked genres
                    top_genres = [genre for genre, count in Counter(preferred_genres).most_common(3)]
                    genre_movies = tmdb_service.get_movies_by_genre(top_genres)
                    recommended_movies.extend(genre_movies[:15])
            
            # If still no recommendations, use trending movies with intelligent filtering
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
                             watchlist=watchlist)
    except Exception as e:
        logging.error(f"Home page error: {e}")
        flash('An error occurred while loading the homepage.', 'error')
        return render_template('home.html',
                             trending_movies=[],
                             recommended_movies=[],
                             liked_movies=[],
                             watchlist=[])

@app.route('/search')
@login_required
def search():
    query = request.args.get('q', '')
    filter_type = request.args.get('filter', 'movie')
    results = []
    director_results = None
    
    if query:
        try:
            # Use Gemini to enhance search query
            enhanced_search = gemini_service.enhance_search_query(query, filter_type)
            enhanced_query = enhanced_search.get('corrected_name') or enhanced_search.get('corrected_title') or query
            
            if filter_type == 'director':
                # For director search, get movies separated by role
                director_results = tmdb_service.search_by_director(enhanced_query)
                # If no results with enhanced query, try original
                if not any(director_results.values()):
                    director_results = tmdb_service.search_by_director(query)
            elif filter_type == 'actor':
                results = tmdb_service.search_by_person(enhanced_query)
                # If no results with enhanced query, try original
                if not results:
                    results = tmdb_service.search_by_person(query)
            elif filter_type == 'genre':
                # For genre search, we'll need to implement genre-based search
                genre_list = tmdb_service.get_genre_list()
                matching_genres = []
                for genre_id, genre_name in genre_list.items():
                    if enhanced_query.lower() in genre_name.lower() or query.lower() in genre_name.lower():
                        matching_genres.append(int(genre_id))
                
                if matching_genres:
                    results = tmdb_service.get_movies_by_genre(matching_genres[:3])
            else:
                # Default movie title search
                results = tmdb_service.search_movies(enhanced_query)
                # If no results with enhanced query, try original
                if not results:
                    results = tmdb_service.search_movies(query)
        except Exception as e:
            logging.error(f"Search error: {e}")
            flash('An error occurred during search. Please try again.', 'error')
    
    return render_template('search.html', 
                         query=query, 
                         results=results, 
                         director_results=director_results,
                         filter_type=filter_type)

@app.route('/recommend')
@login_required
def recommend():
    return render_template('recommend.html')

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
        
        return jsonify(movie_details)
        
    except Exception as e:
        logging.error(f"Get movie details error: {e}")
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
