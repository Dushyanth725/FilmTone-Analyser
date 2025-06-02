"""
Database Migration for Security and Enhanced User Tracking
Adds new columns and tables for better user management and API protection
"""

import os
import logging
from sqlalchemy import text
from app import app, db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def migrate_database():
    """Add security features and enhanced user tracking to existing database"""
    try:
        with app.app_context():
            # Add new columns to users table
            migrations = [
                # User table enhancements
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS email VARCHAR(150) UNIQUE",
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS age INTEGER",
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS gender VARCHAR(20)",
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS region VARCHAR(50)",
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS api_used BOOLEAN DEFAULT FALSE",
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS last_login TIMESTAMP",
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS total_api_calls INTEGER DEFAULT 0",
                
                # Create API usage logging table
                """CREATE TABLE IF NOT EXISTS api_usage_logs (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER REFERENCES users(id),
                    endpoint VARCHAR(255) NOT NULL,
                    api_service VARCHAR(50) NOT NULL,
                    request_data TEXT,
                    response_status INTEGER NOT NULL,
                    client_ip VARCHAR(45),
                    user_agent TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )""",
                
                # Create user preferences table
                """CREATE TABLE IF NOT EXISTS user_preferences (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER REFERENCES users(id) UNIQUE,
                    preferred_genres TEXT,
                    preferred_languages TEXT,
                    content_rating_preference VARCHAR(10),
                    notification_settings TEXT,
                    privacy_settings TEXT,
                    theme_preference VARCHAR(20) DEFAULT 'dark',
                    language_preference VARCHAR(10) DEFAULT 'en',
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )""",
                
                # Create security logs table
                """CREATE TABLE IF NOT EXISTS security_logs (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER REFERENCES users(id),
                    event_type VARCHAR(50) NOT NULL,
                    severity VARCHAR(20) DEFAULT 'INFO',
                    description TEXT NOT NULL,
                    client_ip VARCHAR(45),
                    user_agent TEXT,
                    additional_data TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )""",
                
                # Create indexes for better performance
                "CREATE INDEX IF NOT EXISTS idx_api_logs_user_id ON api_usage_logs(user_id)",
                "CREATE INDEX IF NOT EXISTS idx_api_logs_timestamp ON api_usage_logs(timestamp)",
                "CREATE INDEX IF NOT EXISTS idx_security_logs_user_id ON security_logs(user_id)",
                "CREATE INDEX IF NOT EXISTS idx_security_logs_timestamp ON security_logs(timestamp)",
                "CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)",
                "CREATE INDEX IF NOT EXISTS idx_users_region ON users(region)"
            ]
            
            # Execute migrations
            for migration in migrations:
                try:
                    db.session.execute(text(migration))
                    logger.info(f"Executed migration: {migration[:50]}...")
                except Exception as e:
                    logger.warning(f"Migration already applied or failed: {str(e)}")
            
            db.session.commit()
            logger.info("Database migration completed successfully")
            
            # Verify tables exist
            result = db.session.execute(text("""
                SELECT table_name FROM information_schema.tables 
                WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
            """))
            
            tables = [row[0] for row in result.fetchall()]
            logger.info(f"Current database tables: {tables}")
            
            return True
            
    except Exception as e:
        logger.error(f"Database migration failed: {str(e)}")
        db.session.rollback()
        return False

def add_security_tracking():
    """Add initial security tracking for existing users"""
    try:
        with app.app_context():
            # Update existing users with default values
            db.session.execute(text("""
                UPDATE users 
                SET api_used = FALSE, 
                    total_api_calls = 0 
                WHERE api_used IS NULL OR total_api_calls IS NULL
            """))
            
            # Create default preferences for existing users
            db.session.execute(text("""
                INSERT INTO user_preferences (user_id, theme_preference, language_preference)
                SELECT u.id, 'dark', 'en'
                FROM users u
                WHERE NOT EXISTS (
                    SELECT 1 FROM user_preferences up WHERE up.user_id = u.id
                )
            """))
            
            db.session.commit()
            logger.info("Added security tracking for existing users")
            return True
            
    except Exception as e:
        logger.error(f"Failed to add security tracking: {str(e)}")
        db.session.rollback()
        return False

if __name__ == "__main__":
    print("🔒 Starting database migration for security features...")
    
    if migrate_database():
        print("✅ Database structure migration completed")
        
        if add_security_tracking():
            print("✅ Security tracking setup completed")
            print("🚀 Your ROLLIT database is now enhanced with:")
            print("   - Extended user profiles (email, age, region)")
            print("   - API usage logging and protection")
            print("   - User preferences management")
            print("   - Security event logging")
            print("   - Performance indexes")
        else:
            print("⚠️ Security tracking setup had issues")
    else:
        print("❌ Database migration failed")