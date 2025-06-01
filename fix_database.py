"""
Fix database by adding missing is_phone_verified column
"""
import os
from sqlalchemy import create_engine, text
from app import app, db

def fix_database():
    """Add missing is_phone_verified column to users table"""
    with app.app_context():
        try:
            # Check if column exists in SQLite
            result = db.session.execute(text("""
                PRAGMA table_info(users)
            """))
            columns = [row[1] for row in result.fetchall()]
            
            if 'is_phone_verified' not in columns:
                print("Adding is_phone_verified column to users table...")
                # Add the column
                db.session.execute(text("""
                    ALTER TABLE users 
                    ADD COLUMN is_phone_verified BOOLEAN DEFAULT 1 NOT NULL
                """))
                db.session.commit()
                print("Column added successfully!")
            else:
                print("Column is_phone_verified already exists")
                
        except Exception as e:
            print(f"Error: {e}")
            db.session.rollback()

if __name__ == "__main__":
    fix_database()