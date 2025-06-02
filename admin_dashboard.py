"""
Admin Dashboard for ROLLIT
Monitor permanent SQL database, API usage, and security events
Implements comprehensive tracking as outlined in the uploaded requirements
"""

from flask import render_template, request, jsonify, redirect, url_for, flash
from flask_login import login_required, current_user
from sqlalchemy import text, func
from datetime import datetime, timedelta
import logging

from app import app, db
from models import User, LikedMovie, WatchlistItem, MoodHistory, MovieReview
from api_protection import security_manager

logger = logging.getLogger(__name__)

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    """Admin dashboard for monitoring database and API security"""
    try:
        # Get database statistics
        stats = get_database_statistics()
        
        # Get API usage trends
        api_trends = get_api_usage_trends()
        
        # Get recent security events
        security_events = get_recent_security_events()
        
        # Get top users by API usage
        top_users = get_top_api_users()
        
        return render_template('admin/dashboard.html',
                             stats=stats,
                             api_trends=api_trends,
                             security_events=security_events,
                             top_users=top_users)
    except Exception as e:
        logger.error(f"Admin dashboard error: {e}")
        flash('Error loading admin dashboard', 'error')
        return redirect(url_for('home'))

def get_database_statistics():
    """Get comprehensive database statistics"""
    try:
        # Basic table counts
        user_count = User.query.count()
        movies_liked = LikedMovie.query.count()
        watchlist_items = WatchlistItem.query.count()
        mood_entries = MoodHistory.query.count()
        reviews_count = MovieReview.query.count()
        
        # API usage stats
        total_api_calls = db.session.execute(text("""
            SELECT COALESCE(SUM(total_api_calls), 0) FROM users
        """)).scalar()
        
        # Recent activity (last 24 hours)
        yesterday = datetime.now() - timedelta(days=1)
        
        recent_users = User.query.filter(User.created_at >= yesterday).count()
        recent_likes = LikedMovie.query.filter(LikedMovie.timestamp >= yesterday).count()
        
        # API usage in last 24 hours
        recent_api_calls = db.session.execute(text("""
            SELECT COUNT(*) FROM api_usage_logs 
            WHERE timestamp >= :yesterday
        """), {'yesterday': yesterday}).scalar() or 0
        
        # Database size (PostgreSQL specific)
        try:
            db_size = db.session.execute(text("""
                SELECT pg_size_pretty(pg_database_size(current_database()))
            """)).scalar()
        except:
            db_size = "Unknown"
        
        return {
            'total_users': user_count,
            'movies_liked': movies_liked,
            'watchlist_items': watchlist_items,
            'mood_entries': mood_entries,
            'reviews_count': reviews_count,
            'total_api_calls': total_api_calls,
            'recent_users': recent_users,
            'recent_likes': recent_likes,
            'recent_api_calls': recent_api_calls,
            'database_size': db_size
        }
    except Exception as e:
        logger.error(f"Error getting database statistics: {e}")
        return {}

def get_api_usage_trends():
    """Get API usage trends for the last 7 days"""
    try:
        seven_days_ago = datetime.now() - timedelta(days=7)
        
        # Daily API usage
        daily_usage = db.session.execute(text("""
            SELECT DATE(timestamp) as date, COUNT(*) as calls
            FROM api_usage_logs 
            WHERE timestamp >= :seven_days_ago
            GROUP BY DATE(timestamp)
            ORDER BY date
        """), {'seven_days_ago': seven_days_ago}).fetchall()
        
        # Top endpoints
        top_endpoints = db.session.execute(text("""
            SELECT endpoint, COUNT(*) as calls
            FROM api_usage_logs 
            WHERE timestamp >= :seven_days_ago
            GROUP BY endpoint
            ORDER BY calls DESC
            LIMIT 10
        """), {'seven_days_ago': seven_days_ago}).fetchall()
        
        return {
            'daily_usage': [{'date': str(row[0]), 'calls': row[1]} for row in daily_usage],
            'top_endpoints': [{'endpoint': row[0], 'calls': row[1]} for row in top_endpoints]
        }
    except Exception as e:
        logger.error(f"Error getting API usage trends: {e}")
        return {'daily_usage': [], 'top_endpoints': []}

def get_recent_security_events():
    """Get recent security events"""
    try:
        recent_events = db.session.execute(text("""
            SELECT event_type, severity, ip_address, timestamp, details
            FROM security_events 
            ORDER BY timestamp DESC
            LIMIT 20
        """)).fetchall()
        
        return [{
            'event_type': row[0],
            'severity': row[1],
            'ip_address': str(row[2]) if row[2] else 'Unknown',
            'timestamp': row[3].strftime('%Y-%m-%d %H:%M:%S') if row[3] else '',
            'details': row[4] if row[4] else ''
        } for row in recent_events]
    except Exception as e:
        logger.error(f"Error getting security events: {e}")
        return []

def get_top_api_users():
    """Get top users by API usage"""
    try:
        top_users = db.session.execute(text("""
            SELECT u.username, u.total_api_calls, u.api_quota_used, u.api_quota_limit,
                   u.subscription_tier, u.last_login
            FROM users u
            ORDER BY u.total_api_calls DESC
            LIMIT 10
        """)).fetchall()
        
        return [{
            'username': row[0],
            'total_calls': row[1] or 0,
            'quota_used': row[2] or 0,
            'quota_limit': row[3] or 1000,
            'subscription_tier': row[4] or 'free',
            'last_login': row[5].strftime('%Y-%m-%d %H:%M:%S') if row[5] else 'Never'
        } for row in top_users]
    except Exception as e:
        logger.error(f"Error getting top API users: {e}")
        return []

@app.route('/admin/api-usage')
@login_required 
def admin_api_usage():
    """Detailed API usage monitoring"""
    try:
        # Get detailed API usage logs
        page = request.args.get('page', 1, type=int)
        per_page = 50
        
        api_logs = db.session.execute(text("""
            SELECT al.endpoint, al.method, al.ip_address, al.timestamp, 
                   u.username, al.response_status
            FROM api_usage_logs al
            LEFT JOIN users u ON al.user_id = u.id
            ORDER BY al.timestamp DESC
            LIMIT :limit OFFSET :offset
        """), {
            'limit': per_page,
            'offset': (page - 1) * per_page
        }).fetchall()
        
        logs = [{
            'endpoint': row[0],
            'method': row[1],
            'ip_address': str(row[2]) if row[2] else 'Unknown',
            'timestamp': row[3].strftime('%Y-%m-%d %H:%M:%S') if row[3] else '',
            'username': row[4] or 'Anonymous',
            'status': row[5] or 200
        } for row in api_logs]
        
        return render_template('admin/api_usage.html', logs=logs, page=page)
    except Exception as e:
        logger.error(f"Admin API usage error: {e}")
        flash('Error loading API usage data', 'error')
        return redirect(url_for('admin_dashboard'))

@app.route('/admin/security-events')
@login_required
def admin_security_events():
    """Detailed security events monitoring"""
    try:
        # Get detailed security events
        page = request.args.get('page', 1, type=int)
        per_page = 50
        
        security_logs = db.session.execute(text("""
            SELECT se.event_type, se.severity, se.ip_address, se.timestamp,
                   u.username, se.details
            FROM security_events se
            LEFT JOIN users u ON se.user_id = u.id
            ORDER BY se.timestamp DESC
            LIMIT :limit OFFSET :offset
        """), {
            'limit': per_page,
            'offset': (page - 1) * per_page
        }).fetchall()
        
        events = [{
            'event_type': row[0],
            'severity': row[1],
            'ip_address': str(row[2]) if row[2] else 'Unknown',
            'timestamp': row[3].strftime('%Y-%m-%d %H:%M:%S') if row[3] else '',
            'username': row[4] or 'Anonymous',
            'details': row[5] if row[5] else ''
        } for row in security_logs]
        
        return render_template('admin/security_events.html', events=events, page=page)
    except Exception as e:
        logger.error(f"Admin security events error: {e}")
        flash('Error loading security events', 'error')
        return redirect(url_for('admin_dashboard'))

@app.route('/admin/users')
@login_required
def admin_users():
    """User management and monitoring"""
    try:
        # Get detailed user information
        users = db.session.execute(text("""
            SELECT u.id, u.username, u.email, u.created_at, u.last_login,
                   u.total_api_calls, u.api_quota_used, u.api_quota_limit,
                   u.subscription_tier, u.region,
                   COUNT(lm.id) as liked_movies_count,
                   COUNT(wi.id) as watchlist_count
            FROM users u
            LEFT JOIN liked_movies lm ON u.id = lm.user_id
            LEFT JOIN watchlist_items wi ON u.id = wi.user_id
            GROUP BY u.id, u.username, u.email, u.created_at, u.last_login,
                     u.total_api_calls, u.api_quota_used, u.api_quota_limit,
                     u.subscription_tier, u.region
            ORDER BY u.created_at DESC
        """)).fetchall()
        
        user_list = [{
            'id': row[0],
            'username': row[1],
            'email': row[2] or 'Not provided',
            'created_at': row[3].strftime('%Y-%m-%d') if row[3] else '',
            'last_login': row[4].strftime('%Y-%m-%d %H:%M') if row[4] else 'Never',
            'total_api_calls': row[5] or 0,
            'api_quota_used': row[6] or 0,
            'api_quota_limit': row[7] or 1000,
            'subscription_tier': row[8] or 'free',
            'region': row[9] or 'Unknown',
            'liked_movies': row[10] or 0,
            'watchlist_items': row[11] or 0
        } for row in users]
        
        return render_template('admin/users.html', users=user_list)
    except Exception as e:
        logger.error(f"Admin users error: {e}")
        flash('Error loading users data', 'error')
        return redirect(url_for('admin_dashboard'))

@app.route('/admin/database-health')
@login_required
def admin_database_health():
    """Database health and performance monitoring"""
    try:
        # Get database health metrics
        health_data = {
            'connection_status': 'Connected',
            'database_type': 'PostgreSQL',
            'tables_status': []
        }
        
        # Check each table
        tables = ['users', 'liked_movies', 'watchlist_items', 'mood_history',
                 'movie_reviews', 'user_preferences', 'api_usage_logs', 
                 'security_events', 'recommendation_history']
        
        for table in tables:
            try:
                count = db.session.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()
                # Get table size (PostgreSQL specific)
                size_result = db.session.execute(text(f"""
                    SELECT pg_size_pretty(pg_total_relation_size('{table}'))
                """)).scalar()
                
                health_data['tables_status'].append({
                    'table': table,
                    'status': 'OK',
                    'row_count': count,
                    'size': size_result
                })
            except Exception as e:
                health_data['tables_status'].append({
                    'table': table,
                    'status': f'Error: {str(e)}',
                    'row_count': 0,
                    'size': 'Unknown'
                })
        
        return render_template('admin/database_health.html', health=health_data)
    except Exception as e:
        logger.error(f"Database health check error: {e}")
        flash('Error checking database health', 'error')
        return redirect(url_for('admin_dashboard'))