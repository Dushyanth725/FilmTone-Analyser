#!/usr/bin/env python3
"""
ROLLIT Movie Recommendation App Setup Script
"""
import os
import sys
import subprocess

def check_python_version():
    """Check if Python version is 3.11 or higher"""
    if sys.version_info < (3, 11):
        print("Error: Python 3.11 or higher is required")
        return False
    return True

def install_dependencies():
    """Install required Python packages"""
    packages = [
        "email-validator==2.1.1",
        "flask==3.0.3", 
        "flask-cors==4.0.1",
        "flask-dance==7.0.0",
        "flask-login==0.6.3",
        "flask-sqlalchemy==3.1.1",
        "google-generativeai==0.8.3",
        "gunicorn==23.0.0",
        "oauthlib==3.2.2",
        "psycopg2-binary==2.9.9",
        "pyjwt==2.9.0",
        "requests==2.32.3",
        "sqlalchemy==2.0.35",
        "werkzeug==3.0.4"
    ]
    
    print("Installing dependencies...")
    for package in packages:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        except subprocess.CalledProcessError:
            print(f"Failed to install {package}")
            return False
    
    print("All dependencies installed successfully!")
    return True

def setup_environment():
    """Create environment setup instructions"""
    env_content = """# ROLLIT Environment Variables
# Copy this to .env file and update with your actual values

# Database Configuration
DATABASE_URL=sqlite:///rollit.db

# Session Security (change this to a random secret key)
SESSION_SECRET=your-secret-key-here

# API Keys (REQUIRED - Get these from respective services)
TMDB_API_KEY=your-tmdb-api-key-here
GEMINI_API_KEY=your-gemini-api-key-here
"""
    
    with open('.env.example', 'w') as f:
        f.write(env_content)
    
    print("Created .env.example file")
    print("Please copy it to .env and add your API keys")

def setup_database():
    """Initialize the database"""
    print("Setting up database...")
    try:
        subprocess.check_call([sys.executable, "fix_database.py"])
        print("Database setup completed!")
        return True
    except subprocess.CalledProcessError:
        print("Database setup failed")
        return False

def main():
    """Main setup function"""
    print("ROLLIT Movie Recommendation App Setup")
    print("====================================")
    
    if not check_python_version():
        return
    
    if not install_dependencies():
        return
    
    setup_environment()
    
    print("\nSetup completed!")
    print("\nNext steps:")
    print("1. Copy .env.example to .env")
    print("2. Add your TMDB and Gemini API keys to .env")
    print("3. Run: python main.py")

if __name__ == "__main__":
    main()