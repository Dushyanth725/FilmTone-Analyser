"""
API Security and Protection Module for ROLLIT
Implements security measures to protect API keys and restrict access
"""

import os
import logging
from functools import wraps
from flask import request, jsonify
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

class APISecurityManager:
    def __init__(self):
        self.allowed_origins = [
            'https://rollit.replit.app',
            'https://*.replit.app',
            'http://localhost:5000',
            'http://127.0.0.1:5000'
        ]
        self.rate_limits = {}
        
    def verify_origin(self, origin):
        """Verify if the request origin is allowed"""
        if not origin:
            return False
            
        for allowed in self.allowed_origins:
            if allowed.endswith('*.replit.app'):
                if origin.endswith('.replit.app'):
                    return True
            elif origin == allowed:
                return True
                
        return False
    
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

def secure_api_endpoint(endpoint_name, rate_limit=100, rate_window=3600):
    """Combined decorator for API security"""
    def decorator(f):
        @wraps(f)
        @require_origin_verification
        @require_rate_limiting(endpoint_name, rate_limit, rate_window)
        def decorated_function(*args, **kwargs):
            return f(*args, **kwargs)
        return decorated_function
    return decorator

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