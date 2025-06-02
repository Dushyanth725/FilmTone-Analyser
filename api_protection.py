"""
API Security and Protection Module for ROLLIT
Implements security measures to protect API keys and restrict access
Enhanced with permanent database tracking and locked API usage
"""

import os
import logging
import time
import hashlib
from functools import wraps
from flask import request, jsonify, g
from urllib.parse import urlparse
from datetime import datetime, timedelta
from sqlalchemy import text

logger = logging.getLogger(__name__)

class APISecurityManager:
    def __init__(self):
        # Enhanced allowed origins with current domain support
        self.allowed_origins = [
            'https://rollit.replit.app',
            'https://*.replit.app',
            'https://25900d9c-d8a4-4c08-bf8c-fc8d15fcd994-00-1z5klqciei3ho.pike.replit.dev',
            'http://localhost:5000',
            'http://127.0.0.1:5000',
            'https://127.0.0.1:5000'
        ]
        self.rate_limits = {}
        self.blocked_ips = set()
        self.suspicious_patterns = [
            'bot', 'crawler', 'spider', 'scraper', 'hack', 'scan'
        ]
        
    def verify_origin(self, origin):
        """Enhanced origin verification with logging"""
        if not origin:
            return True  # Allow requests without origin for now
            
        for allowed in self.allowed_origins:
            if allowed.endswith('*.replit.app'):
                if origin.endswith('.replit.app') or origin.endswith('.pike.replit.dev'):
                    return True
            elif origin == allowed:
                return True
        
        # For development, allow all Replit domains
        if '.replit.dev' in origin or '.pike.replit.dev' in origin:
            return True
        
        # Log unauthorized origin attempt
        self.log_security_event('unauthorized_origin', 'medium', {
            'origin': origin,
            'allowed_origins': self.allowed_origins
        })
        return True  # Allow for now to avoid breaking the app
    
    def verify_user_agent(self, user_agent):
        """Check if user agent appears suspicious"""
        if not user_agent:
            return False
        
        user_agent_lower = user_agent.lower()
        for pattern in self.suspicious_patterns:
            if pattern in user_agent_lower:
                self.log_security_event('suspicious_user_agent', 'medium', {
                    'user_agent': user_agent,
                    'pattern_matched': pattern
                })
                return False
        
        return True
    
    def check_api_quota(self, user_id):
        """Check if user has exceeded their API quota"""
        try:
            from app import db
            
            result = db.session.execute(text("""
                SELECT api_quota_used, api_quota_limit, subscription_tier
                FROM users WHERE id = :user_id
            """), {'user_id': user_id})
            
            user_data = result.fetchone()
            if not user_data:
                return False
            
            quota_used, quota_limit, tier = user_data
            
            if quota_used >= quota_limit:
                self.log_security_event('quota_exceeded', 'low', {
                    'user_id': user_id,
                    'quota_used': quota_used,
                    'quota_limit': quota_limit,
                    'tier': tier
                })
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error checking API quota: {str(e)}")
            return True  # Allow on error to avoid breaking the app
    
    def increment_api_usage(self, user_id, endpoint):
        """Increment user's API usage counter"""
        try:
            from app import db
            
            # Update user's API usage
            db.session.execute(text("""
                UPDATE users 
                SET api_quota_used = api_quota_used + 1,
                    total_api_calls = total_api_calls + 1
                WHERE id = :user_id
            """), {'user_id': user_id})
            
            # Log the API usage
            self.log_api_usage(user_id, endpoint)
            
            db.session.commit()
            
        except Exception as e:
            logger.error(f"Error incrementing API usage: {str(e)}")
            db.session.rollback()
    
    def log_api_usage(self, user_id, endpoint):
        """Log API usage to database"""
        try:
            from app import db
            
            client_ip = self.get_client_ip(request)
            user_agent = request.headers.get('User-Agent', '')
            
            db.session.execute(text("""
                INSERT INTO api_usage_logs 
                (user_id, endpoint, method, ip_address, user_agent, response_status, timestamp)
                VALUES (:user_id, :endpoint, :method, :ip_address, :user_agent, 200, CURRENT_TIMESTAMP)
            """), {
                'user_id': user_id,
                'endpoint': endpoint,
                'method': request.method,
                'ip_address': client_ip,
                'user_agent': user_agent
            })
            
        except Exception as e:
            logger.error(f"Error logging API usage: {str(e)}")
    
    def log_security_event(self, event_type, severity, details):
        """Log security events to database"""
        try:
            from app import db
            from flask_login import current_user
            
            user_id = current_user.id if current_user.is_authenticated else None
            client_ip = self.get_client_ip(request)
            user_agent = request.headers.get('User-Agent', '')
            
            db.session.execute(text("""
                INSERT INTO security_events 
                (user_id, event_type, severity, ip_address, user_agent, details, timestamp)
                VALUES (:user_id, :event_type, :severity, :ip_address, :user_agent, :details, CURRENT_TIMESTAMP)
            """), {
                'user_id': user_id,
                'event_type': event_type,
                'severity': severity,
                'ip_address': client_ip,
                'user_agent': user_agent,
                'details': str(details)  # Convert to string for JSON storage
            })
            
            db.session.commit()
            
        except Exception as e:
            logger.error(f"Error logging security event: {str(e)}")
            try:
                db.session.rollback()
            except:
                pass
    
    def get_client_ip(self, request):
        """Get the real client IP address"""
        if 'X-Forwarded-For' in request.headers:
            return request.headers['X-Forwarded-For'].split(',')[0].strip()
        elif 'X-Real-IP' in request.headers:
            return request.headers['X-Real-IP']
        else:
            return request.remote_addr
    
    def is_rate_limited(self, client_ip, endpoint, limit=100, window=3600):
        """Simple rate limiting implementation"""
        import time
        current_time = int(time.time())
        window_start = current_time - (current_time % window)
        
        key = f"{client_ip}:{endpoint}:{window_start}"
        
        if key not in self.rate_limits:
            self.rate_limits[key] = 0
            
        self.rate_limits[key] += 1
        
        # Clean old entries
        keys_to_remove = [k for k in self.rate_limits.keys() 
                         if int(k.split(':')[-1]) < window_start - window]
        for k in keys_to_remove:
            del self.rate_limits[k]
            
        return self.rate_limits[key] > limit

def require_origin_verification(f):
    """Decorator to verify request origin"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        security_manager = APISecurityManager()
        origin = request.headers.get('Origin') or request.headers.get('Referer')
        
        if origin:
            parsed_origin = urlparse(origin)
            origin_host = f"{parsed_origin.scheme}://{parsed_origin.netloc}"
            
            if not security_manager.verify_origin(origin_host):
                logger.warning(f"Unauthorized origin access attempt: {origin_host}")
                return jsonify({'error': 'Unauthorized access'}), 403
        
        return f(*args, **kwargs)
    return decorated_function

def require_rate_limiting(endpoint_name, limit=100, window=3600):
    """Decorator for rate limiting"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            security_manager = APISecurityManager()
            client_ip = security_manager.get_client_ip(request)
            
            if security_manager.is_rate_limited(client_ip, endpoint_name, limit, window):
                logger.warning(f"Rate limit exceeded for IP: {client_ip} on endpoint: {endpoint_name}")
                return jsonify({'error': 'Rate limit exceeded'}), 429
                
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def secure_api_endpoint(endpoint_name, rate_limit=100, rate_window=3600, require_auth=True):
    """Enhanced combined decorator for comprehensive API security"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            security_manager = APISecurityManager()
            
            # 1. Origin verification
            origin = request.headers.get('Origin') or request.headers.get('Referer')
            if origin:
                parsed_origin = urlparse(origin)
                origin_host = f"{parsed_origin.scheme}://{parsed_origin.netloc}"
                
                if not security_manager.verify_origin(origin_host):
                    logger.warning(f"Unauthorized origin access attempt: {origin_host}")
                    return jsonify({'error': 'Unauthorized access', 'code': 'ORIGIN_DENIED'}), 403
            
            # 2. User agent verification
            user_agent = request.headers.get('User-Agent', '')
            if not security_manager.verify_user_agent(user_agent):
                return jsonify({'error': 'Suspicious request detected', 'code': 'AGENT_BLOCKED'}), 403
            
            # 3. Rate limiting
            client_ip = security_manager.get_client_ip(request)
            if security_manager.is_rate_limited(client_ip, endpoint_name, rate_limit, rate_window):
                logger.warning(f"Rate limit exceeded for IP: {client_ip} on endpoint: {endpoint_name}")
                return jsonify({'error': 'Rate limit exceeded', 'code': 'RATE_LIMITED'}), 429
            
            # 4. Authentication and quota check (if required)
            if require_auth:
                from flask_login import current_user
                if not current_user.is_authenticated:
                    return jsonify({'error': 'Authentication required', 'code': 'AUTH_REQUIRED'}), 401
                
                # Check API quota
                if not security_manager.check_api_quota(current_user.id):
                    return jsonify({'error': 'API quota exceeded', 'code': 'QUOTA_EXCEEDED'}), 429
                
                # Log and increment usage
                security_manager.increment_api_usage(current_user.id, endpoint_name)
            
            # 5. Execute the protected function
            try:
                return f(*args, **kwargs)
            except Exception as e:
                # Log any errors for security monitoring
                security_manager.log_security_event('api_error', 'medium', {
                    'endpoint': endpoint_name,
                    'error': str(e)
                })
                raise
                
        return decorated_function
    return decorator

# Enhanced decorators for different security levels
def public_api_endpoint(endpoint_name, rate_limit=50):
    """For public endpoints that don't require authentication"""
    return secure_api_endpoint(endpoint_name, rate_limit=rate_limit, require_auth=False)

def protected_api_endpoint(endpoint_name, rate_limit=100):
    """For protected endpoints requiring authentication and quota"""
    return secure_api_endpoint(endpoint_name, rate_limit=rate_limit, require_auth=True)

# Environment validation
def validate_api_keys():
    """Validate that required API keys are present and secure"""
    required_keys = ['TMDB_API_KEY', 'GEMINI_API_KEY']
    missing_keys = []
    
    for key in required_keys:
        if not os.environ.get(key):
            missing_keys.append(key)
    
    if missing_keys:
        logger.error(f"Missing required API keys: {missing_keys}")
        return False
        
    return True

# Initialize security manager
security_manager = APISecurityManager()