#!/usr/bin/env python3
"""
Database information and management script for ROLLIT
"""
import os
from app import app, db
from models import User, LikedMovie, WatchlistItem, MoodHistory

def get_database_info():
    """Get information about the current database"""
    with app.app_context():
        database_url = app.config.get('SQLALCHEMY_DATABASE_URI', '')
        
        if database_url.startswith('sqlite'):
            db_type = 'SQLite'
            db_location = database_url.replace('sqlite:///', '')
        elif database_url.startswith('postgresql'):
            db_type = 'PostgreSQL'
            db_location = 'Remote PostgreSQL server'
        else:
            db_type = 'Unknown'
            db_location = database_url
        
        # Get table counts
        try:
            user_count = User.query.count()
            liked_count = LikedMovie.query.count()
            watchlist_count = WatchlistItem.query.count()
            mood_count = MoodHistory.query.count()
        except Exception as e:
            print(f"Error querying database: {e}")
            return
        
        print("\n=== ROLLIT Database Information ===")
        print(f"Database Type: {db_type}")
        print(f"Database Location: {db_location}")
        print(f"\nTable Statistics:")
        print(f"  Users: {user_count}")
        print(f"  Liked Movies: {liked_count}")
        print(f"  Watchlist Items: {watchlist_count}")
        print(f"  Mood History: {mood_count}")
        print("=" * 35)

def create_tables():
    """Create all database tables"""
    with app.app_context():
        try:
            db.create_all()
            print("✓ Database tables created successfully")
        except Exception as e:
            print(f"✗ Error creating tables: {e}")

if __name__ == "__main__":
    get_database_info()