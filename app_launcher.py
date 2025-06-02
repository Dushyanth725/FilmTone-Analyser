#!/usr/bin/env python3
"""
ROLLIT App Launcher
Checks dependencies, database connection, and starts the application
"""

import subprocess
import sys
import os
import importlib
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        return False
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    return True

def check_dependencies():
    """Check and install missing dependencies"""
    required_packages = [
        'flask',
        'flask-login',
        'flask-sqlalchemy',
        'google-generativeai',
        'requests',
        'pillow',
        'psycopg2-binary',
        'gunicorn'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            importlib.import_module(package.replace('-', '_'))
            print(f"✅ {package}")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package} - Missing")
    
    if missing_packages:
        print(f"\n📦 Installing missing packages: {', '.join(missing_packages)}")
        try:
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", *missing_packages
            ])
            print("✅ All dependencies installed")
        except subprocess.CalledProcessError:
            print("❌ Failed to install dependencies")
            return False
    
    return True

def check_environment_variables():
    """Check required environment variables"""
    required_vars = ['DATABASE_URL', 'TMDB_API_KEY', 'GEMINI_API_KEY']
    missing_vars = []
    
    for var in required_vars:
        if not os.environ.get(var):
            missing_vars.append(var)
            print(f"❌ {var} - Not set")
        else:
            print(f"✅ {var} - Set")
    
    if missing_vars:
        print(f"\n⚠️  Missing environment variables: {', '.join(missing_vars)}")
        print("Please set these variables or ensure they're in your .env file")
        return False
    
    return True

def check_database_connection():
    """Test database connection"""
    try:
        from app import app, db
        with app.app_context():
            db.engine.execute("SELECT 1")
        print("✅ Database connection successful")
        return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

def check_static_directories():
    """Ensure required directories exist"""
    directories = [
        'static/uploads/profile_pictures',
        'static/uploads/instagram_stories',
        'static/css',
        'static/js',
        'templates'
    ]
    
    for directory in directories:
        path = Path(directory)
        if not path.exists():
            path.mkdir(parents=True, exist_ok=True)
            print(f"✅ Created directory: {directory}")
        else:
            print(f"✅ Directory exists: {directory}")
    
    return True

def start_application():
    """Start the Flask application"""
    print("\n🚀 Starting ROLLIT application...")
    try:
        # For development
        if os.environ.get('FLASK_ENV') == 'development':
            subprocess.run([sys.executable, "main.py"])
        else:
            # For production
            subprocess.run([
                "gunicorn", 
                "--bind", "0.0.0.0:5000", 
                "--reuse-port", 
                "--reload",
                "main:app"
            ])
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
    except Exception as e:
        print(f"❌ Failed to start application: {e}")
        return False
    
    return True

def main():
    """Main launcher function"""
    print("🎬 ROLLIT Movie App Launcher")
    print("=" * 40)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Check dependencies
    print("\n📦 Checking dependencies...")
    if not check_dependencies():
        sys.exit(1)
    
    # Check environment variables
    print("\n🔑 Checking environment variables...")
    if not check_environment_variables():
        print("\n💡 Tip: Create a .env file or set environment variables")
        # Continue anyway for development
    
    # Check static directories
    print("\n📁 Checking directories...")
    check_static_directories()
    
    # Check database connection
    print("\n💾 Checking database connection...")
    if not check_database_connection():
        print("\n💡 Tip: Ensure PostgreSQL is running and DATABASE_URL is correct")
        # Continue anyway
    
    print("\n" + "=" * 40)
    print("✅ ROLLIT App is ready!")
    print("🌐 Server will start on http://localhost:5000")
    print("=" * 40)
    
    # Start application
    start_application()

if __name__ == "__main__":
    main()