"""
ROLLIT Database Configuration
Permanent PostgreSQL Database Setup for Production
"""

import os
import logging
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

class DatabaseConfig:
    def __init__(self):
        self.database_url = os.environ.get('DATABASE_URL')
        self.engine = None
        self.SessionLocal = None
        
    def initialize_database(self):
        """Initialize and verify database connection"""
        try:
            self.engine = create_engine(
                self.database_url,
                pool_pre_ping=True,
                pool_recycle=300,
                echo=False  # Set to True for SQL logging in development
            )
            
            self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
            
            # Test connection
            with self.engine.connect() as connection:
                result = connection.execute(text("SELECT 1"))
                logging.info("✅ Database connection established successfully")
                return True
                
        except Exception as e:
            logging.error(f"❌ Database connection failed: {e}")
            return False
    
    def verify_tables(self):
        """Verify all required tables exist"""
        required_tables = [
            'users', 'movie_reviews', 'liked_movies', 
            'watchlist_items', 'mood_history', 'app_settings'
        ]
        
        try:
            with self.engine.connect() as connection:
                for table in required_tables:
                    result = connection.execute(text(f"""
                        SELECT EXISTS (
                            SELECT FROM information_schema.tables 
                            WHERE table_schema = 'public' 
                            AND table_name = '{table}'
                        );
                    """))
                    exists = result.fetchone()[0]
                    if not exists:
                        logging.error(f"❌ Table '{table}' missing")
                        return False
                
                logging.info("✅ All required tables verified")
                return True
                
        except Exception as e:
            logging.error(f"❌ Table verification failed: {e}")
            return False
    
    def get_database_stats(self):
        """Get current database statistics"""
        try:
            with self.engine.connect() as connection:
                stats = {}
                
                # Get user count
                result = connection.execute(text("SELECT COUNT(*) FROM users"))
                stats['total_users'] = result.fetchone()[0]
                
                # Get review count
                result = connection.execute(text("SELECT COUNT(*) FROM movie_reviews"))
                stats['total_reviews'] = result.fetchone()[0]
                
                # Get liked movies count
                result = connection.execute(text("SELECT COUNT(*) FROM liked_movies"))
                stats['total_likes'] = result.fetchone()[0]
                
                # Get watchlist items count
                result = connection.execute(text("SELECT COUNT(*) FROM watchlist_items"))
                stats['total_watchlist'] = result.fetchone()[0]
                
                return stats
                
        except Exception as e:
            logging.error(f"❌ Failed to get database stats: {e}")
            return {}

# Global database configuration instance
db_config = DatabaseConfig()

def ensure_database_ready():
    """Ensure database is properly configured and ready"""
    if not db_config.initialize_database():
        raise Exception("Database initialization failed")
    
    if not db_config.verify_tables():
        raise Exception("Database table verification failed")
    
    stats = db_config.get_database_stats()
    logging.info(f"📊 Database Stats: {stats}")
    
    return True

if __name__ == "__main__":
    # Test database configuration
    logging.basicConfig(level=logging.INFO)
    ensure_database_ready()