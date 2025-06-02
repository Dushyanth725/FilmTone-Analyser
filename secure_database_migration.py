"""
Secure Database Migration for ROLLIT
Adds security tracking and API protection features
"""

import os
import logging
from app import app, db
from sqlalchemy import text

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def run_secure_migration():
    """Run database migration with proper SQLite syntax"""
    try:
        with app.app_context():
            # Check if we're using PostgreSQL or SQLite
            engine_name = db.engine.name
            logger.info(f"Database engine: {engine_name}")
            
            if engine_name == 'postgresql':
                # PostgreSQL migrations
                migrations = [
                    "ALTER TABLE users ADD COLUMN IF NOT EXISTS email VARCHAR(150)",
                    "ALTER TABLE users ADD COLUMN IF NOT EXISTS age INTEGER",
                    "ALTER TABLE users ADD COLUMN IF NOT EXISTS gender VARCHAR(20)",
                    "ALTER TABLE users ADD COLUMN IF NOT EXISTS region VARCHAR(50)",
                    "ALTER TABLE users ADD COLUMN IF NOT EXISTS api_used BOOLEAN DEFAULT FALSE",
                    "ALTER TABLE users ADD COLUMN IF NOT EXISTS last_login TIMESTAMP",
                    "ALTER TABLE users ADD COLUMN IF NOT EXISTS total_api_calls INTEGER DEFAULT 0"
                ]
            else:
                # SQLite migrations - check and add columns individually
                migrations = []
                
                # Get current columns
                result = db.session.execute(text("PRAGMA table_info(users)"))
                existing_columns = [row[1] for row in result.fetchall()]
                
                new_columns = [
                    ('email', 'VARCHAR(150)'),
                    ('age', 'INTEGER'),
                    ('gender', 'VARCHAR(20)'),
                    ('region', 'VARCHAR(50)'),
                    ('api_used', 'BOOLEAN DEFAULT 0'),
                    ('last_login', 'TIMESTAMP'),
                    ('total_api_calls', 'INTEGER DEFAULT 0')
                ]
                
                for col_name, col_type in new_columns:
                    if col_name not in existing_columns:
                        migrations.append(f"ALTER TABLE users ADD COLUMN {col_name} {col_type}")
            
            # Execute user table migrations
            for migration in migrations:
                try:
                    db.session.execute(text(migration))
                    logger.info(f"Executed: {migration}")
                except Exception as e:
                    logger.warning(f"Migration skipped (already exists): {col_name if 'col_name' in locals() else 'unknown'}")
            
            # Create new tables
            new_tables = [
                """CREATE TABLE IF NOT EXISTS api_usage_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    endpoint VARCHAR(255) NOT NULL,
                    api_service VARCHAR(50) NOT NULL,
                    request_data TEXT,
                    response_status INTEGER NOT NULL,
                    client_ip VARCHAR(45),
                    user_agent TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )""",
                
                """CREATE TABLE IF NOT EXISTS user_preferences (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER UNIQUE,
                    preferred_genres TEXT,
                    preferred_languages TEXT,
                    content_rating_preference VARCHAR(10),
                    notification_settings TEXT,
                    privacy_settings TEXT,
                    theme_preference VARCHAR(20) DEFAULT 'dark',
                    language_preference VARCHAR(10) DEFAULT 'en',
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )""",
                
                """CREATE TABLE IF NOT EXISTS security_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    event_type VARCHAR(50) NOT NULL,
                    severity VARCHAR(20) DEFAULT 'INFO',
                    description TEXT NOT NULL,
                    client_ip VARCHAR(45),
                    user_agent TEXT,
                    additional_data TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )"""
            ]
            
            for table_sql in new_tables:
                try:
                    db.session.execute(text(table_sql))
                    logger.info(f"Created table: {table_sql.split()[5]}")
                except Exception as e:
                    logger.info(f"Table already exists or creation skipped")
            
            # Create indexes
            indexes = [
                "CREATE INDEX IF NOT EXISTS idx_api_logs_user_id ON api_usage_logs(user_id)",
                "CREATE INDEX IF NOT EXISTS idx_api_logs_timestamp ON api_usage_logs(timestamp)",
                "CREATE INDEX IF NOT EXISTS idx_security_logs_user_id ON security_logs(user_id)",
                "CREATE INDEX IF NOT EXISTS idx_security_logs_timestamp ON security_logs(timestamp)"
            ]
            
            for index_sql in indexes:
                try:
                    db.session.execute(text(index_sql))
                    logger.info(f"Created index: {index_sql.split()[4]}")
                except Exception as e:
                    logger.info(f"Index already exists")
            
            db.session.commit()
            logger.info("✅ Database migration completed successfully")
            
            # Verify tables
            if engine_name == 'postgresql':
                result = db.session.execute(text("""
                    SELECT tablename FROM pg_tables 
                    WHERE schemaname = 'public'
                """))
            else:
                result = db.session.execute(text("""
                    SELECT name FROM sqlite_master 
                    WHERE type='table'
                """))
            
            tables = [row[0] for row in result.fetchall()]
            logger.info(f"Current tables: {tables}")
            
            return True
            
    except Exception as e:
        logger.error(f"Migration failed: {str(e)}")
        try:
            db.session.rollback()
        except:
            pass
        return False

if __name__ == "__main__":
    print("🔒 Starting secure database migration...")
    if run_secure_migration():
        print("✅ Migration completed successfully!")
        print("🚀 Enhanced features added:")
        print("   - User profile extensions (email, age, region)")
        print("   - API usage tracking")
        print("   - Security event logging")
        print("   - User preferences storage")
    else:
        print("❌ Migration failed")