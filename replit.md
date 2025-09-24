# Overview

ROLLIT is an AI-powered movie recommendation platform that transforms movie discovery into a personalized emotional journey. The application combines The Movie Database (TMDB) API for movie data with Google's Gemini AI to provide intelligent, mood-based recommendations. Built as a Flask web application with SQL database storage, ROLLIT features user authentication, movie collections, mood analysis, and a Netflix-inspired dark theme interface.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Backend Architecture
- **Framework**: Flask with SQLAlchemy ORM for database operations
- **Database**: PostgreSQL for production with SQLite fallback for development
- **Authentication**: Flask-Login with session management and secure password hashing
- **API Protection**: Custom security manager with rate limiting, origin verification, and request tracking
- **File Structure**: Modular design with separate services for external API integrations

## Frontend Architecture
- **Template Engine**: Jinja2 templates with server-side rendering
- **Styling**: Custom CSS with dark theme and square-edge design aesthetic
- **JavaScript**: Vanilla JS for UI interactions and AJAX requests
- **Image Handling**: Optimized poster loading with fallback images and progressive enhancement
- **Mobile Support**: Responsive design with touch-friendly navigation

## Data Storage Solutions
- **Primary Database**: PostgreSQL with support for up to 100GB storage capacity
- **User Data**: Comprehensive tracking including preferences, API usage, and security events
- **Movie Cache**: Local storage of TMDB responses to reduce API calls and improve performance
- **Session Management**: Secure session handling with configurable secret keys

## Authentication and Authorization
- **User Management**: Email/username-based registration with secure password hashing
- **Session Security**: Flask-Login integration with session timeouts and security logging
- **API Security**: Request origin verification and rate limiting to protect API keys
- **Admin Dashboard**: Comprehensive monitoring of database statistics and security events

## External Dependencies

### Movie Data APIs
- **TMDB (The Movie Database)**: Primary source for movie metadata, posters, cast information, and trending content
- **Image Service**: TMDB's image CDN for movie posters and backdrops with multiple size options

### AI and Machine Learning
- **Google Gemini AI**: Powers mood-based recommendations and movie analysis
- **Gemini API**: Analyzes movie characteristics, emotional tone, and generates personalized suggestions

### Infrastructure Services
- **Database**: PostgreSQL for production deployment with connection pooling
- **File Storage**: Local file system for user profile pictures with planned cloud storage integration
- **Deployment**: Gunicorn WSGI server for production with proxy fix middleware

### Development Tools
- **Image Processing**: Pillow for profile picture optimization and story image generation
- **HTTP Client**: Requests library with retry logic and timeout handling
- **Security**: CORS support and ProxyFix for reverse proxy deployment