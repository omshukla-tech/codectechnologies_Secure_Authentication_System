"""
Decorators Module
Custom decorators for route protection, role verification, and API access control.
"""

from functools import wraps
from flask import jsonify, render_template, request, current_app
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from models import User


def admin_required(f):
    """
    Decorator to restrict access to admin users only.
    Can be used for both HTML routes and API endpoints.
    
    Args:
        f (function): The route function to wrap
        
    Returns:
        function: Wrapped function with admin check
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            verify_jwt_in_request()
            user_id = get_jwt_identity()
            user = User.query.get(user_id)
            
            if not user or user.role != 'admin':
                # Check if it's an API request
                if request.is_json or request.path.startswith('/api/'):
                    return jsonify({'error': 'Admin access required'}), 403
                return render_template('errors/403.html'), 403
            
            return f(*args, **kwargs)
        except Exception:
            if request.is_json or request.path.startswith('/api/'):
                return jsonify({'error': 'Authentication required'}), 401
            return render_template('errors/403.html'), 403
    
    return decorated_function


def api_required(f):
    """
    Decorator to ensure JWT authentication for API routes.
    Returns JSON error responses instead of HTML.
    
    Args:
        f (function): The route function to wrap
        
    Returns:
        function: Wrapped function with JWT check
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            verify_jwt_in_request()
            return f(*args, **kwargs)
        except Exception as e:
            return jsonify({
                'error': 'Authentication required',
                'message': 'Please provide a valid access token'
            }), 401
    
    return decorated_function


def prevent_caching(f):
    """
    Decorator to prevent browser caching of sensitive pages.
    
    Args:
        f (function): The route function to wrap
        
    Returns:
        function: Wrapped function with no-cache headers
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        response = f(*args, **kwargs)
        
        # Add cache-control headers
        if isinstance(response, tuple):
            resp_obj = response[0]
        else:
            resp_obj = response
            
        if hasattr(resp_obj, 'headers'):
            resp_obj.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, proxy-revalidate'
            resp_obj.headers['Pragma'] = 'no-cache'
            resp_obj.headers['Expires'] = '0'
            resp_obj.headers['Surrogate-Control'] = 'no-store'
            
        return response
    
    return decorated_function
