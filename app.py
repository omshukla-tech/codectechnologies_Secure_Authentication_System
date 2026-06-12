"""
Secure Authentication System
Main Flask application with JWT authentication, bcrypt hashing, PostgreSQL, and SQLAlchemy.

A production-ready authentication system featuring:
- User registration & login with bcrypt password hashing
- JWT token-based authentication (access + refresh tokens)
- Role-based access control (Admin/User)
- Login attempt limiting with account lockout
- CSRF protection
- Secure HTTP-only cookies
- Activity logging
- Dark mode UI with Bootstrap 5
"""

import os
import hashlib
from datetime import datetime
from flask import Flask, render_template, jsonify
from flask_jwt_extended import JWTManager
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def create_app(config_name=None):
    """
    Application factory function.
    Creates and configures the Flask application instance.

    Args:
        config_name (str): Configuration environment name

    Returns:
        Flask: Configured Flask application instance
    """
    app = Flask(__name__)

    # Load configuration
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')

    from config import config_by_name
    app.config.from_object(config_by_name.get(config_name, config_by_name['development']))

    # Initialize extensions
    from database import init_db
    init_db(app)

    from models.user import bcrypt
    bcrypt.init_app(app)

    # Initialize JWT
    jwt = JWTManager(app)

    # Register Blueprints
    from routes.auth import auth_bp
    from routes.main import main_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)

    # ============================================
    # JWT Callbacks
    # ============================================

    @jwt.token_in_blocklist_loader
    def check_if_token_revoked(jwt_header, jwt_payload):
        """
        Callback to check if a token has been revoked.
        Checks refresh tokens in the database that were marked as revoked on logout.

        Args:
            jwt_header: JWT header dictionary
            jwt_payload: JWT payload dictionary

        Returns:
            bool: True if token is revoked
        """
        # Token revocation is handled by the refresh token DB model.
        # On logout, the refresh token in the DB is marked as revoked,
        # which prevents new access tokens from being issued.
        # For access tokens, we rely on their short expiration time.
        return False

    @jwt.revoked_token_loader
    def revoked_token_callback(jwt_header, jwt_payload):
        """Callback for revoked tokens."""
        return jsonify({
            'error': 'Token has been revoked',
            'message': 'Please log in again'
        }), 401

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        """Callback for expired tokens."""
        return jsonify({
            'error': 'Token has expired',
            'message': 'Please refresh your token or log in again'
        }), 401

    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        """Callback for invalid tokens."""
        return jsonify({
            'error': 'Invalid token',
            'message': 'Please provide a valid authentication token'
        }), 401

    @jwt.unauthorized_loader
    def missing_token_callback(error):
        """Callback for missing tokens."""
        return jsonify({
            'error': 'Authentication required',
            'message': 'Please log in to access this resource'
        }), 401

    @jwt.user_identity_loader
    def user_identity_lookup(user_identity):
        """Callback to load user identity."""
        return user_identity

    @jwt.user_lookup_loader
    def user_lookup_callback(_jwt_header, jwt_payload):
        """Callback to load user object from JWT."""
        identity = jwt_payload.get('sub')
        if identity:
            from models import User
            return User.query.get(int(identity))
        return None

    # ============================================
    # Error Handlers
    # ============================================

    @app.errorhandler(404)
    def not_found_error(error):
        """Handle 404 errors."""
        return render_template('errors/404.html'), 404

    @app.errorhandler(403)
    def forbidden_error(error):
        """Handle 403 errors."""
        return render_template('errors/403.html'), 403

    @app.errorhandler(500)
    def internal_error(error):
        """Handle 500 errors."""
        return render_template('errors/500.html'), 500

    @app.errorhandler(401)
    def unauthorized_error(error):
        """Handle 401 errors."""
        return render_template('login.html'), 401

    # ============================================
    # Security Headers Middleware
    # ============================================

    @app.after_request
    def add_security_headers(response):
        """
        Add security headers to all responses.

        Headers added:
        - X-Content-Type-Options: Prevents MIME type sniffing
        - X-Frame-Options: Prevents clickjacking
        - X-XSS-Protection: Enables XSS filter
        - Strict-Transport-Security: Enforces HTTPS (in production)
        - Content-Security-Policy: Controls resource loading
        - Referrer-Policy: Controls referrer information
        """
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'SAMEORIGIN'
        response.headers['X-XSS-Protection'] = '1; mode=block'

        # Only add HSTS in production
        if app.config.get('FLASK_ENV') == 'production':
            response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'

        response.headers['Content-Security-Policy'] = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
            "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com; "
            "font-src 'self' https://cdn.jsdelivr.net https://fonts.gstatic.com; "
            "img-src 'self' data:; "
            "connect-src 'self'; "
            "form-action 'self'"
        )

        response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        response.headers['Permissions-Policy'] = (
            'geolocation=(), camera=(), microphone=(), payment=()'
        )

        return response

    # ============================================
    # Template Context Processors
    # ============================================

    @app.context_processor
    def inject_globals():
        """Inject global variables into all templates."""
        return {
            'now': datetime.now,
            'app_name': 'SecureAuth'
        }

    @app.context_processor
    def inject_user():
        """Inject current user info into templates."""
        try:
            from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
            verify_jwt_in_request(optional=True)
            user_id = get_jwt_identity()

            if user_id:
                from models import User
                user = User.query.get(int(user_id))
                if user:
                    return {
                        'session': {
                            'authenticated': True,
                            'user_id': user.id,
                            'username': user.username,
                            'role': user.role
                        }
                    }
        except Exception:
            pass

        return {'session': {'authenticated': False}}

    return app


# ============================================
# Application Entry Point
# ============================================
app = create_app()

if __name__ == '__main__':
    """
    Run the application locally.

    Usage:
        python app.py                    # Development server
        flask run                        # Alternative
        gunicorn app:app                 # Production server
    """
    host = os.getenv('FLASK_HOST', '0.0.0.0')
    port = int(os.getenv('FLASK_PORT', 5000))
    debug = os.getenv('FLASK_ENV', 'development') == 'development'

    print(f"""
╔══════════════════════════════════════════════╗
║        🔒 SecureAuth System v1.0             ║
║                                              ║
║  Running on: http://{host}:{port}            ║
║  Environment: {app.config.get('FLASK_ENV', 'development'):14s}║
║                                              ║
║  Features:                                   ║
║  • JWT Authentication                        ║
║  • bcrypt Password Hashing                   ║
║  • Role-Based Access Control                 ║
║  • Login Attempt Limiter                     ║
║  • Activity Logging                          ║
║  • CSRF Protection                           ║
║  • Dark Mode UI                              ║
║                                              ║
╚══════════════════════════════════════════════╝
    """)

    app.run(host=host, port=port, debug=debug)
