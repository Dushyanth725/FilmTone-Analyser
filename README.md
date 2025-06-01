# ROLLIT - AI-Powered Movie Recommendation Platform

ROLLIT is an intelligent, mood-based movie recommendation platform that transforms movie discovery into a personalized emotional journey using AI technology.

## Features

- **Mood-Based Recommendations**: AI-powered movie suggestions based on your current mood
- **User Authentication**: Secure login and user profiles
- **Movie Discovery**: Search and explore movies with detailed information
- **Personal Collections**: Like movies and create watchlists
- **Newly Released**: Stay updated with the latest movie releases
- **AI Analysis**: Gemini AI provides intelligent movie mood analysis

## Quick Start

### Method 1: Using Setup Script
```bash
python setup.py
```

### Method 2: Manual Setup
1. Install dependencies:
```bash
pip install flask flask-sqlalchemy flask-login google-generativeai requests gunicorn
```

2. Set environment variables:
```bash
export DATABASE_URL="sqlite:///rollit.db"
export SESSION_SECRET="your-secret-key"
export TMDB_API_KEY="your-tmdb-key"
export GEMINI_API_KEY="your-gemini-key"
```

3. Run the application:
```bash
python main.py
```

## Required API Keys

- **TMDB API**: Movie data and posters from The Movie Database
- **Google Gemini API**: AI-powered mood analysis and recommendations

## Technology Stack

- **Backend**: Flask, SQLAlchemy
- **Frontend**: HTML, CSS, JavaScript
- **AI**: Google Gemini AI
- **APIs**: TMDB (The Movie Database)
- **Database**: SQLite/PostgreSQL

## File Structure

```
rollit-app/
├── main.py              # Application entry point
├── app.py               # Flask app configuration
├── routes.py            # URL routes and handlers
├── models.py            # Database models
├── services/            # External service integrations
├── templates/           # HTML templates
├── static/             # CSS, JS, images
└── fix_database.py     # Database migration script
```

## Access

Once running, access the application at: http://localhost:5000