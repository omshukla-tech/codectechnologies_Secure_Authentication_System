"""
Authentication Routes Module
Handles user registration, login, logout, and token refresh operations.
Uses Flask Blueprint for modular routing.
"""

from datetime import datetime, timezone, timedelta
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, current_app
from flask_jwt_extended import (
    create_access_token, create_refresh_token, set_access_cookies,
    set_refresh_cookies, unset_jwt_cookies, get_jwt_identity,
    verify_jwt_in_request, get_jwt
)
from database import db
from models import User, RefreshToken
from utils.validators import validate_email, validate_password, validate_username, sanitize_input
from utils.logger import log_activity
from utils.decorators import prevent_caching

import hashlib

# Create auth blueprint
auth_bp = Blueprint('auth', __name__, url_prefix='')


@auth_bp.route('/register', methods=['GET', 'POST'])
@prevent_caching
def register():
    """
    User registration route.

    GET: Returns registration page
    POST: Processes registration form and creates new user

    Security measures:
    - Input validation for all fields
    - Password hashing with bcrypt
    - Duplicate email/username prevention (database constraints)
    - CSRF protection via Flask-WTF (configured in app)
    - Rate limiting on login page
    """
    if request.method == 'GET':
        return render_template('register.html')

    # Handle POST request
    try:
        # Get form data
        username = sanitize_input(request.form.get('username', ''))
        email = sanitize_input(request.form.get('email', ''))
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        # Validate inputs
        is_valid, error = validate_username(username)
        if not is_valid:
            return render_template('register.html', error=error)

        is_valid, error = validate_email(email)
        if not is_valid:
            return render_template('register.html', error=error)

        is_valid, error = validate_password(password)
        if not is_valid:
            return render_template('register.html', error=error)

        if password != confirm_password:
            return render_template('register.html', error='Passwords do not match')

        # Check for existing user
        if User.query.filter_by(username=username).first():
            return render_template('register.html', error='Username already exists')

        if User.query.filter_by(email=email).first():
            return render_template('register.html', error='Email already registered')

        # Create new user
        new_user = User(
            username=username,
            email=email,
            role='user'  # Default role
        )
        new_user.set_password(password)

        db.session.add(new_user)
        db.session.commit()

        # Log the activity
        log_activity(
            user_id=new_user.id,
            action='register',
            details=f'User registered with email: {email}',
            ip_address=request.remote_addr,
            user_agent=request.user_agent.string if request.user_agent else None
        )

        return render_template('login.html', success='Registration successful! Please log in.')

    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f'Registration error: {str(e)}')
        return render_template('register.html', error='An unexpected error occurred. Please try again.')


@auth_bp.route('/login', methods=['GET', 'POST'])
@prevent_caching
def login():
    """
    User login route.

    GET: Returns login page
    POST: Authenticates user and sets JWT cookies

    Security measures:
    - Login attempt limiting (account lockout after 5 failed attempts)
    - Password verification using bcrypt
    - JWT access & refresh tokens set as HTTP-only cookies
    - CSRF token cookies set
    - Remember Me functionality (extended session)
    """
    if request.method == 'GET':
        return render_template('login.html')

    # Handle POST request
    try:
        # Get form data
        email_or_username = sanitize_input(request.form.get('email', ''))
        password = request.form.get('password', '')
        remember_me = request.form.get('remember_me') == 'on'

        if not email_or_username or not password:
            return render_template('login.html', error='Email/Username and password are required')

        # Find user by email or username
        user = User.query.filter(
            (User.email == email_or_username) | (User.username == email_or_username)
        ).first()

        if not user:
            return render_template('login.html', error='Invalid credentials')

        if not user.is_active:
            return render_template('login.html', error='Account is deactivated. Contact administrator.')

        # Check if account is locked
        if user.is_locked():
            # Calculate remaining lockout time
            remaining_seconds = (user.locked_until - datetime.now(timezone.utc)).total_seconds()
            remaining_minutes = int(remaining_seconds // 60)
            remaining_secs = int(remaining_seconds % 60)

            if remaining_minutes > 0:
                lock_msg = f'🔒 Account locked! Try again in {remaining_minutes} min {remaining_secs} sec.'
            else:
                lock_msg = f'🔒 Account locked! Try again in {remaining_seconds} seconds.'

            return render_template('login.html', error=lock_msg)

        # Verify password
        if not user.check_password(password):
            user.increment_login_attempts()
            remaining_attempts = current_app.config['MAX_LOGIN_ATTEMPTS'] - user.login_attempts
            if remaining_attempts > 0:
                log_activity(
                    user_id=user.id,
                    action='login_failed',
                    details=f'Failed login attempt. {remaining_attempts} attempts remaining.',
                    ip_address=request.remote_addr,
                    user_agent=request.user_agent.string if request.user_agent else None
                )
                return render_template('login.html',
                                       error=f'Invalid credentials. {remaining_attempts} attempt(s) remaining.')
            else:
                log_activity(
                    user_id=user.id,
                    action='account_locked',
                    details='Account locked due to too many failed login attempts.',
                    ip_address=request.remote_addr,
                    user_agent=request.user_agent.string if request.user_agent else None
                )
                # Calculate lockout time for the message
                lockout_time_sec = current_app.config['LOGIN_LOCKOUT_TIME']
                lockout_min = lockout_time_sec // 60
                msg = f'🔒 Account locked for {lockout_min} minute(s). Please try again later.'
                return render_template('login.html', error=msg)

        # Successful login - reset attempts and update last login
        user.reset_login_attempts()
        user.last_login = datetime.now(timezone.utc)
        db.session.commit()

        # Create JWT tokens
        if remember_me:
            access_token_expires = timedelta(hours=24)
            refresh_token_expires = timedelta(days=30)
        else:
            access_token_expires = current_app.config['JWT_ACCESS_TOKEN_EXPIRES']
            refresh_token_expires = timedelta(days=7)

        access_token = create_access_token(
            identity=str(user.id),
            additional_claims={'role': user.role, 'username': user.username},
            expires_delta=access_token_expires
        )
        refresh_token = create_refresh_token(
            identity=str(user.id),
            expires_delta=refresh_token_expires
        )

        # Store refresh token in database (hashed for security)
        token_hash = hashlib.sha256(refresh_token.encode()).hexdigest()
        db_refresh_token = RefreshToken(
            token=token_hash,
            user_id=user.id,
            expires_at=datetime.now(timezone.utc) + refresh_token_expires,
            user_agent=request.user_agent.string if request.user_agent else None,
            ip_address=request.remote_addr
        )
        db.session.add(db_refresh_token)
        db.session.commit()

        # Log the activity
        log_activity(
            user_id=user.id,
            action='login',
            details='User logged in successfully',
            ip_address=request.remote_addr,
            user_agent=request.user_agent.string if request.user_agent else None
        )

        # Create response and set JWT cookies
        response = redirect(url_for('main.dashboard'))
        set_access_cookies(response, access_token)
        set_refresh_cookies(response, refresh_token)

        return response

    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f'Login error: {str(e)}')
        return render_template('login.html', error='An unexpected error occurred. Please try again.')


@auth_bp.route('/logout', methods=['POST'])
def logout():
    """
    User logout route.

    - Revokes the refresh token in the database
    - Clears JWT cookies from the browser
    - Logs the activity

    Returns:
        Redirect to login page
    """
    try:
        try:
            verify_jwt_in_request(optional=True)
            user_id = get_jwt_identity()
            jti = get_jwt().get('jti')

            if user_id:
                # Revoke the refresh token associated with this access token
                user = User.query.get(int(user_id))
                if user and user.refresh_tokens:
                    # Revoke the most recent non-revoked refresh token
                    active_token = RefreshToken.query.filter_by(
                        user_id=user.id,
                        is_revoked=False
                    ).order_by(RefreshToken.created_at.desc()).first()

                    if active_token:
                        active_token.revoke()

                log_activity(
                    user_id=int(user_id),
                    action='logout',
                    details='User logged out',
                    ip_address=request.remote_addr,
                    user_agent=request.user_agent.string if request.user_agent else None
                )
        except Exception:
            pass  # Even if JWT verification fails, still clear cookies

        response = redirect(url_for('auth.login'))
        unset_jwt_cookies(response)
        return response

    except Exception as e:
        current_app.logger.error(f'Logout error: {str(e)}')
        response = redirect(url_for('auth.login'))
        unset_jwt_cookies(response)
        return response


@auth_bp.route('/refresh', methods=['POST'])
def refresh():
    """
    Refresh token endpoint.
    Issues a new access token using a valid refresh token.

    Returns:
        JSON response with new access token or redirect
    """
    try:
        verify_jwt_in_request(refresh=True)
        user_id = get_jwt_identity()
        user = User.query.get(int(user_id))

        if not user or not user.is_active:
            response = jsonify({'error': 'Invalid user'}), 401
            return response

        # Create new access token
        new_access_token = create_access_token(
            identity=str(user.id),
            additional_claims={'role': user.role, 'username': user.username}
        )

        # Log the activity
        log_activity(
            user_id=user.id,
            action='token_refresh',
            details='Access token refreshed',
            ip_address=request.remote_addr,
            user_agent=request.user_agent.string if request.user_agent else None
        )

        response = jsonify({'message': 'Token refreshed successfully'})
        set_access_cookies(response, new_access_token)
        return response

    except Exception as e:
        current_app.logger.error(f'Token refresh error: {str(e)}')
        return jsonify({'error': 'Invalid refresh token'}), 401


@auth_bp.route('/check-auth', methods=['GET'])
def check_auth():
    """
    Check if the user is authenticated.
    Used by frontend JavaScript to verify session status.

    Returns:
        JSON with authentication status and user info
    """
    try:
        verify_jwt_in_request(optional=True)
        user_id = get_jwt_identity()

        if user_id:
            user = User.query.get(int(user_id))
            if user:
                return jsonify({
                    'authenticated': True,
                    'user': {
                        'id': user.id,
                        'username': user.username,
                        'email': user.email,
                        'role': user.role
                    }
                })

        return jsonify({'authenticated': False}), 401

    except Exception:
        return jsonify({'authenticated': False}), 401
