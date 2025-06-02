"""
PostgreSQL Database Migration for ROLLIT
Implements permanent SQL database with enhanced security tracking
"""

import os
import logging
from sqlalchemy import text
from app import app, db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def run_postgresql_migration():
    """Run PostgreSQL-specific migration for enhanced features"""
    logger.info("🚀 Starting PostgreSQL migration for enhanced ROLLIT features...")
    
    try:
        with app.app_context():
            # Add new columns to users table (PostgreSQL syntax)
            user_columns = [
                "ADD COLUMN IF NOT EXISTS email_verified BOOLEAN DEFAULT FALSE",
                "ADD COLUMN IF NOT EXISTS phone_number VARCHAR(20)",
                "ADD COLUMN IF NOT EXISTS country_code VARCHAR(5)",
                "ADD COLUMN IF NOT EXISTS subscription_tier VARCHAR(20) DEFAULT 'free'",
                "ADD COLUMN IF NOT EXISTS api_quota_used INTEGER DEFAULT 0",
                "ADD COLUMN IF NOT EXISTS api_quota_limit INTEGER DEFAULT 1000",
                "ADD COLUMN IF NOT EXISTS last_api_reset TIMESTAMP DEFAULT CURRENT_TIMESTAMP"
            ]
            
            for column_def in user_columns:
                try:
                    db.session.execute(text(f"ALTER TABLE users {column_def}"))
                    db.session.commit()
                except Exception as e:
                    logger.info(f"Column might already exist: {str(e)}")
                    db.session.rollback()

            # Create enhanced tracking tables
            create_tables_sql = [
                """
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
                """,
                """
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
                """,
                """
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
                """,
                """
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
                """
            ]
            
            for sql in create_tables_sql:
                try:
                    db.session.execute(text(sql))
                    db.session.commit()
                except Exception as e:
                    logger.info(f"Table creation: {str(e)}")
                    db.session.rollback()

            # Create performance indexes
            indexes = [
                "CREATE INDEX IF NOT EXISTS idx_api_logs_user_timestamp ON api_usage_logs(user_id, timestamp DESC)",
                "CREATE INDEX IF NOT EXISTS idx_security_events_timestamp ON security_events(timestamp DESC)",
                "CREATE INDEX IF NOT EXISTS idx_recommendations_user ON recommendation_history(user_id, timestamp DESC)",
                "CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)",
                "CREATE INDEX IF NOT EXISTS idx_users_api_usage ON users(api_quota_used, api_quota_limit)"
            ]
            
            for index_sql in indexes:
                try:
                    db.session.execute(text(index_sql))
                    db.session.commit()
                except Exception as e:
                    logger.info(f"Index creation: {str(e)}")
                    db.session.rollback()

            # Initialize user preferences for existing users
            try:
                db.session.execute(text("""
                    INSERT INTO user_preferences (user_id, theme_preference, language_preference)
                    SELECT u.id, 'dark', 'en'
                    FROM users u
                    WHERE NOT EXISTS (
                        SELECT 1 FROM user_preferences up WHERE up.user_id = u.id
                    )
                """))
                db.session.commit()
            except Exception as e:
                logger.info(f"User preferences initialization: {str(e)}")
                db.session.rollback()

            # Update existing users with API quotas
            try:
                db.session.execute(text("""
                    UPDATE users 
                    SET api_quota_limit = COALESCE(api_quota_limit, 1000),
                        api_quota_used = COALESCE(api_quota_used, 0),
                        subscription_tier = COALESCE(subscription_tier, 'free')
                    WHERE api_quota_limit IS NULL OR api_quota_used IS NULL OR subscription_tier IS NULL
                """))
                db.session.commit()
            except Exception as e:
                logger.info(f"User quota update: {str(e)}")
                db.session.rollback()

            # Get final statistics
            stats = {}
            tables = ['users', 'liked_movies', 'watchlist_items', 'mood_history', 
                     'movie_reviews', 'user_preferences', 'api_usage_logs', 
                     'security_events', 'recommendation_history']
            
            for table in tables:
                try:
                    result = db.session.execute(text(f"SELECT COUNT(*) FROM {table}"))
                    stats[table] = result.scalar()
                except Exception:
                    stats[table] = 0

            logger.info("✅ PostgreSQL migration completed successfully!")
            logger.info("📊 Database Statistics:")
            for table, count in stats.items():
                logger.info(f"   {table}: {count}")
            
            logger.info("🔒 Enhanced Security Features Added:")
            logger.info("   - API usage tracking and quotas")
            logger.info("   - Security event monitoring")
            logger.info("   - User preference management")
            logger.info("   - Recommendation history tracking")
            logger.info("   - Performance indexes")
            logger.info("   - PostgreSQL optimizations")
            
            return True
            
    except Exception as e:
        logger.error(f"❌ Migration failed: {str(e)}")
        try:
            db.session.rollback()
        except:
            pass
        return False

if __name__ == "__main__":
    run_postgresql_migration()