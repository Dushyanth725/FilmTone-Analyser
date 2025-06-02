"""
Enhanced Database Migration for ROLLIT
Implements permanent SQL database with full user tracking and API protection
Based on the uploaded requirements for 100GB PostgreSQL with locked API usage
"""

import os
import logging
from sqlalchemy import text
from app import app, db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_enhanced_tables():
    """Create additional tables for comprehensive user tracking and API protection"""
    try:
        with app.app_context():
            # Enhanced user preferences table
            db.session.execute(text("""
                CREATE TABLE IF NOT EXISTS user_preferences (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                    theme_preference VARCHAR(20) DEFAULT 'dark',
                    language_preference VARCHAR(10) DEFAULT 'en',
                    email_notifications BOOLEAN DEFAULT TRUE,
                    push_notifications BOOLEAN DEFAULT TRUE,
                    privacy_level VARCHAR(20) DEFAULT 'public',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(user_id)
                )
            """))

            # API usage tracking table
            db.session.execute(text("""
                CREATE TABLE IF NOT EXISTS api_usage_logs (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                    endpoint VARCHAR(100) NOT NULL,
                    method VARCHAR(10) NOT NULL,
                    ip_address INET,
                    user_agent TEXT,
                    request_data JSONB,
                    response_status INTEGER,
                    response_time_ms INTEGER,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """))

            # Security events table
            db.session.execute(text("""
                CREATE TABLE IF NOT EXISTS security_events (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
                    event_type VARCHAR(50) NOT NULL,
                    severity VARCHAR(20) DEFAULT 'low',
                    ip_address INET,
                    user_agent TEXT,
                    details JSONB,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """))

            # Movie recommendation history (enhanced)
            db.session.execute(text("""
                CREATE TABLE IF NOT EXISTS recommendation_history (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                    movie_id INTEGER NOT NULL,
                    movie_title VARCHAR(255) NOT NULL,
                    recommendation_type VARCHAR(50) NOT NULL,
                    match_score DECIMAL(3,2),
                    mood_tags TEXT[],
                    genre_tags TEXT[],
                    ai_generated BOOLEAN DEFAULT TRUE,
                    user_feedback VARCHAR(20),
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """))

            # User sessions tracking
            db.session.execute(text("""
                CREATE TABLE IF NOT EXISTS user_sessions (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                    session_token VARCHAR(255) UNIQUE NOT NULL,
                    ip_address INET,
                    user_agent TEXT,
                    is_active BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    expires_at TIMESTAMP
                )
            """))

            # Create indexes for performance
            db.session.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_api_logs_user_timestamp 
                ON api_usage_logs(user_id, timestamp DESC)
            """))
            
            db.session.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_security_events_timestamp 
                ON security_events(timestamp DESC)
            """))
            
            db.session.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_recommendations_user 
                ON recommendation_history(user_id, timestamp DESC)
            """))

            db.session.commit()
            logger.info("✅ Enhanced database tables created successfully")
            return True
            
    except Exception as e:
        logger.error(f"❌ Failed to create enhanced tables: {str(e)}")
        db.session.rollback()
        return False

def add_missing_columns():
    """Add any missing columns to existing tables"""
    try:
        with app.app_context():
            # Add columns that might be missing from the users table
            columns_to_add = [
                ("email_verified", "BOOLEAN DEFAULT FALSE"),
                ("phone_number", "VARCHAR(20)"),
                ("country_code", "VARCHAR(5)"),
                ("subscription_tier", "VARCHAR(20) DEFAULT 'free'"),
                ("api_quota_used", "INTEGER DEFAULT 0"),
                ("api_quota_limit", "INTEGER DEFAULT 1000"),
                ("last_api_reset", "TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
            ]
            
            for column_name, column_def in columns_to_add:
                try:
                    db.session.execute(text(f"""
                        ALTER TABLE users 
                        ADD COLUMN IF NOT EXISTS {column_name} {column_def}
                    """))
                except Exception as e:
                    logger.warning(f"Column {column_name} might already exist: {str(e)}")
            
            db.session.commit()
            logger.info("✅ Missing columns added successfully")
            return True
            
    except Exception as e:
        logger.error(f"❌ Failed to add missing columns: {str(e)}")
        db.session.rollback()
        return False

def initialize_user_data():
    """Initialize data for existing users"""
    try:
        with app.app_context():
            # Create user preferences for existing users
            db.session.execute(text("""
                INSERT INTO user_preferences (user_id, theme_preference, language_preference)
                SELECT u.id, 'dark', 'en'
                FROM users u
                WHERE NOT EXISTS (
                    SELECT 1 FROM user_preferences up WHERE up.user_id = u.id
                )
            """))
            
            # Update API quotas for existing users
            db.session.execute(text("""
                UPDATE users 
                SET api_quota_limit = 1000,
                    api_quota_used = COALESCE(total_api_calls, 0),
                    subscription_tier = 'free'
                WHERE api_quota_limit IS NULL
            """))
            
            db.session.commit()
            logger.info("✅ User data initialized successfully")
            return True
            
    except Exception as e:
        logger.error(f"❌ Failed to initialize user data: {str(e)}")
        db.session.rollback()
        return False

def get_database_stats():
    """Get comprehensive database statistics"""
    try:
        with app.app_context():
            stats = {}
            
            # Get table counts
            tables = ['users', 'liked_movies', 'watchlist_items', 'mood_history', 
                     'movie_reviews', 'user_preferences', 'api_usage_logs', 
                     'security_events', 'recommendation_history']
            
            for table in tables:
                try:
                    result = db.session.execute(text(f"SELECT COUNT(*) FROM {table}"))
                    stats[table] = result.scalar()
                except Exception:
                    stats[table] = 0
            
            # Get database size (PostgreSQL specific)
            try:
                result = db.session.execute(text("""
                    SELECT pg_size_pretty(pg_database_size(current_database()))
                """))
                stats['database_size'] = result.scalar()
            except Exception:
                stats['database_size'] = 'Unknown'
            
            return stats
            
    except Exception as e:
        logger.error(f"Failed to get database stats: {str(e)}")
        return {}

def run_enhanced_migration():
    """Run the complete enhanced database migration"""
    logger.info("🚀 Starting enhanced database migration for ROLLIT...")
    
    success = True
    
    if not create_enhanced_tables():
        success = False
    
    if not add_missing_columns():
        success = False
    
    if not initialize_user_data():
        success = False
    
    if success:
        stats = get_database_stats()
        logger.info("✅ Enhanced migration completed successfully!")
        logger.info("📊 Database Statistics:")
        for table, count in stats.items():
            logger.info(f"   {table}: {count}")
        
        logger.info("🔒 Security Features Added:")
        logger.info("   - API usage logging and tracking")
        logger.info("   - Security event monitoring")
        logger.info("   - User session management")
        logger.info("   - Enhanced recommendation history")
        logger.info("   - User preference management")
        logger.info("   - Performance indexes")
        
        return True
    else:
        logger.error("❌ Enhanced migration failed")
        return False

if __name__ == "__main__":
    run_enhanced_migration()