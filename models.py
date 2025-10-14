from datetime import datetime
from database import db
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
import json

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=True)
    password_hash = db.Column(db.String(256), nullable=False)
    profile_picture = db.Column(db.String(255), nullable=True, default=None)
    is_phone_verified = db.Column(db.Boolean, default=True, nullable=False)
    age = db.Column(db.Integer, nullable=True)
    gender = db.Column(db.String(20), nullable=True)
    region = db.Column(db.String(50), nullable=True)
    api_used = db.Column(db.Boolean, default=False, nullable=False)
    last_login = db.Column(db.DateTime, nullable=True)
    total_api_calls = db.Column(db.Integer, default=0, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    liked_movies = db.relationship('LikedMovie', backref='user', lazy=True, cascade='all, delete-orphan')
    watchlist_items = db.relationship('WatchlistItem', backref='user', lazy=True, cascade='all, delete-orphan')
    mood_history = db.relationship('MoodHistory', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def get_liked_movies(self):
        return [item.to_dict() for item in self.liked_movies]
    
    def get_watchlist(self):
        return [item.to_dict() for item in self.watchlist_items]

class LikedMovie(db.Model):
    __tablename__ = 'liked_movies'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    movie_id = db.Column(db.Integer, nullable=False)
    title = db.Column(db.String(255), nullable=False)
    poster_path = db.Column(db.String(255))
    overview = db.Column(db.Text)
    release_date = db.Column(db.String(10))
    genre_ids = db.Column(db.Text)  # JSON string
    vote_average = db.Column(db.Float)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'movie_id': self.movie_id,
            'title': self.title,
            'poster_path': self.poster_path,
            'overview': self.overview,
            'release_date': self.release_date,
            'genre_ids': json.loads(self.genre_ids) if self.genre_ids else [],
            'vote_average': self.vote_average,
            'timestamp': self.timestamp.isoformat()
        }

class WatchlistItem(db.Model):
    __tablename__ = 'watchlist_items'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    movie_id = db.Column(db.Integer, nullable=False)
    title = db.Column(db.String(255), nullable=False)
    poster_path = db.Column(db.String(255))
    overview = db.Column(db.Text)
    release_date = db.Column(db.String(10))
    genre_ids = db.Column(db.Text)  # JSON string
    vote_average = db.Column(db.Float)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'movie_id': self.movie_id,
            'title': self.title,
            'poster_path': self.poster_path,
            'overview': self.overview,
            'release_date': self.release_date,
            'genre_ids': json.loads(self.genre_ids) if self.genre_ids else [],
            'vote_average': self.vote_average,
            'timestamp': self.timestamp.isoformat()
        }

class MoodHistory(db.Model):
    __tablename__ = 'mood_history'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    mood = db.Column(db.String(100), nullable=False)
    movie_title = db.Column(db.String(255), nullable=False)
    movie_id = db.Column(db.Integer, nullable=False)
    score = db.Column(db.Float)
    recommendation_type = db.Column(db.String(50))  # Soulmate, Mood Match, etc.
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'mood': self.mood,
            'movie_title': self.movie_title,
            'movie_id': self.movie_id,
            'score': self.score,
            'recommendation_type': self.recommendation_type,
            'timestamp': self.timestamp.isoformat()
        }

class MovieReview(db.Model):
    __tablename__ = 'movie_reviews'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    movie_id = db.Column(db.Integer, nullable=False)
    movie_title = db.Column(db.String(255), nullable=False)
    rating = db.Column(db.Integer, nullable=False)  # 1-5 stars
    review_text = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship
    user = db.relationship('User', backref=db.backref('reviews', lazy=True))
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'username': self.user.username,
            'user_profile_picture': self.user.profile_picture,
            'movie_id': self.movie_id,
            'movie_title': self.movie_title,
            'rating': self.rating,
            'review_text': self.review_text,
            'timestamp': self.timestamp.isoformat()
        }
