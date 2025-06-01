# ROLLIT Movie Recommendation App - Deployment Guide

## System Requirements
- Python 3.11 or higher
- PostgreSQL database (recommended) or SQLite
- Internet connection for API services

## Installation Steps

### 1. Extract the Application
```bash
unzip rollit-app.zip
cd rollit-app
```

### 2. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 3. Set Up Environment Variables
Create a `.env` file or set these environment variables:

```bash
# Database Configuration
DATABASE_URL="sqlite:///rollit.db"  # For local SQLite
# OR for PostgreSQL:
# DATABASE_URL="postgresql://username:password@host:port/database"

# Session Security
SESSION_SECRET="your-secret-key-here"

# API Keys (Required)
TMDB_API_KEY="your-tmdb-api-key"
GEMINI_API_KEY="your-google-gemini-api-key"
```

### 4. Initialize Database
```bash
python fix_database.py
```

### 5. Run the Application
```bash
# For development
python main.py

# For production
gunicorn --bind 0.0.0.0:5000 --reuse-port main:app
```

## API Keys Setup

### TMDB API Key
1. Go to https://www.themoviedb.org/
2. Create an account and request an API key
3. Add the key to your environment variables

### Google Gemini API Key
1. Visit https://makersuite.google.com/app/apikey
2. Create a new API key
3. Add the key to your environment variables

## Features
- Mood-based movie recommendations
- User authentication and profiles
- Movie search and discovery
- Watchlist and liked movies
- Newly released movies section
- AI-powered movie analysis

## Troubleshooting
- Ensure all API keys are valid and active
- Check database connectivity
- Verify Python version compatibility
- Review application logs for specific errors

## Port Configuration
The application runs on port 5000 by default. Access it at:
http://localhost:5000