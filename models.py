from datetime import datetime
from app import db
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
import json

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=True)  # Optional for Google users
    google_id = db.Column(db.String(100), unique=True, nullable=True)  # Google OAuth ID
    name = db.Column(db.String(100), nullable=True)  # User's name from Google
    profile_picture = db.Column(db.String(255), nullable=True)  # Google profile picture
    is_google_user = db.Column(db.Boolean, default=False)  # Track if user signed up via Google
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
