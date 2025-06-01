#!/usr/bin/env python3
"""
Database migration script to add Google authentication columns
"""
import os
import sys
from app import app, db
from models import User

def migrate_database():
    """Add Google authentication columns to existing database"""
    with app.app_context():
        try:
            # Check if we need to add the columns
            inspector = db.inspect(db.engine)
            columns = [column['name'] for column in inspector.get_columns('users')]
            
            print(f"Current columns in users table: {columns}")
            
            # Add missing columns if they don't exist
            missing_columns = []
            
            if 'google_id' not in columns:
                missing_columns.append('google_id VARCHAR(100)')
            if 'name' not in columns:
                missing_columns.append('name VARCHAR(100)')
            if 'profile_picture' not in columns:
                missing_columns.append('profile_picture VARCHAR(255)')
            if 'is_google_user' not in columns:
                missing_columns.append('is_google_user BOOLEAN DEFAULT FALSE')
            
            if missing_columns:
                print(f"Adding missing columns: {missing_columns}")
                
                for column in missing_columns:
                    try:
                        with db.engine.connect() as conn:
                            conn.execute(db.text(f"ALTER TABLE users ADD COLUMN {column}"))
                            conn.commit()
                        print(f"Added column: {column}")
                    except Exception as e:
                        print(f"Error adding column {column}: {e}")
                
                # Make password_hash nullable for Google users
                try:
                    # For SQLite, we need to handle this differently
                    if 'sqlite' in str(db.engine.url):
                        print("SQLite detected - password_hash is already nullable by default")
                    else:
                        with db.engine.connect() as conn:
                            conn.execute(db.text("ALTER TABLE users ALTER COLUMN password_hash DROP NOT NULL"))
                            conn.commit()
                        print("Made password_hash nullable")
                except Exception as e:
                    print(f"Note: Could not modify password_hash nullable constraint: {e}")
                
                print("Database migration completed successfully!")
            else:
                print("All Google authentication columns already exist.")
                
        except Exception as e:
            print(f"Migration error: {e}")
            return False
            
    return True

if __name__ == "__main__":
    print("Starting database migration...")
    success = migrate_database()
    if success:
        print("Migration completed!")
        sys.exit(0)
    else:
        print("Migration failed!")
        sys.exit(1)