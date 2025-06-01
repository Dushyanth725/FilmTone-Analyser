"""
Fix database by adding missing is_phone_verified column
"""
import os
from sqlalchemy import create_engine, text
from app import app, db

def fix_database():
    """Add missing columns and create new tables"""
    with app.app_context():
        try:
            # Check if is_phone_verified column exists in users table
            result = db.session.execute(text("""
                PRAGMA table_info(users)
            """))
            columns = [row[1] for row in result.fetchall()]
            
            if 'is_phone_verified' not in columns:
                print("Adding is_phone_verified column to users table...")
                db.session.execute(text("""
                    ALTER TABLE users 
                    ADD COLUMN is_phone_verified BOOLEAN DEFAULT 1 NOT NULL
                """))
                db.session.commit()
                print("Column added successfully!")
            else:
                print("Column is_phone_verified already exists")
            
            # Create movie_reviews table if it doesn't exist
            db.session.execute(text("""
                CREATE TABLE IF NOT EXISTS movie_reviews (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    movie_id INTEGER NOT NULL,
                    movie_title VARCHAR(255) NOT NULL,
                    rating INTEGER NOT NULL,
                    review_text TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            """))
            db.session.commit()
            print("Movie reviews table created/verified!")
                
        except Exception as e:
            print(f"Error: {e}")
            db.session.rollback()

if __name__ == "__main__":
    fix_database()