"""
Main Routes Module
Handles protected routes like dashboard and admin panel.
Uses JWT authentication and role-based access control.
"""

from flask import Blueprint, render_template, jsonify, request, current_app
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity, get_jwt
from database import db
from models import User
from utils.decorators import admin_required, prevent_caching
from utils.logger import log_activity, ActivityLog

# Create main blueprint
main_bp = Blueprint('main', __name__, url_prefix='')


@main_bp.route('/')
def index():
    """Home/landing page - redirects to dashboard if authenticated, login otherwise."""
    try:
        verify_jwt_in_request(optional=True)
        user_id = get_jwt_identity()
        if user_id:
            return render_template('dashboard.html')
        return render_template('login.html')
    except Exception:
        return render_template('login.html')


@main_bp.route('/dashboard')
@prevent_caching
def dashboard():
    """
    Protected dashboard route.
    Requires valid JWT authentication.
    
    Returns:
        Dashboard page template if authenticated
    """
    try:
        verify_jwt_in_request()
        user_id = get_jwt_identity()
        user = User.query.get(int(user_id))
        
        if not user:
            return render_template('login.html')
        
        # Log dashboard access
        log_activity(
            user_id=user.id,
            action='dashboard_access',
            details='User accessed dashboard',
            ip_address=request.remote_addr,
            user_agent=request.user_agent.string if request.user_agent else None
        )
        
        return render_template('dashboard.html', user=user)
        
    except Exception as e:
        current_app.logger.error(f'Dashboard access error: {str(e)}')
        return render_template('login.html')


@main_bp.route('/admin')
@admin_required
@prevent_caching
def admin_panel():
    """
    Protected admin panel route.
    Requires valid JWT and admin role.
    
    Returns:
        Admin panel page with user management data
    """
    try:
        verify_jwt_in_request()
        user_id = get_jwt_identity()
        current_user = User.query.get(int(user_id))
        
        # Get all users for management
        users = User.query.order_by(User.created_at.desc()).all()
        
        # Get recent activity logs
        recent_logs = ActivityLog.query.order_by(
            ActivityLog.timestamp.desc()
        ).limit(50).all()
        
        # Log admin panel access
        log_activity(
            user_id=current_user.id,
            action='admin_access',
            details='Admin accessed admin panel',
            ip_address=request.remote_addr,
            user_agent=request.user_agent.string if request.user_agent else None
        )
        
        return render_template('admin.html', 
                               user=current_user,
                               users=users, 
                               logs=recent_logs)
                               
    except Exception as e:
        current_app.logger.error(f'Admin panel error: {str(e)}')
        return render_template('errors/403.html'), 403


@main_bp.route('/api/users', methods=['GET'])
@admin_required
def api_get_users():
    """
    API endpoint to get all users (admin only).
    
    Returns:
        JSON list of users
    """
    users = User.query.order_by(User.created_at.desc()).all()
    return jsonify({
        'users': [user.to_dict() for user in users]
    })


@main_bp.route('/api/users/<int:user_id>/toggle-active', methods=['POST'])
@admin_required
def api_toggle_user_active(user_id):
    """
    API endpoint to toggle user active status (admin only).
    
    Args:
        user_id: ID of the user to toggle
        
    Returns:
        JSON with updated user info
    """
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    # Cannot deactivate yourself
    current_user_id = int(get_jwt_identity())
    if user.id == current_user_id:
        return jsonify({'error': 'Cannot deactivate your own account'}), 400
    
    user.is_active = not user.is_active
    db.session.commit()
    
    log_activity(
        user_id=current_user_id,
        action='toggle_user_active',
        details=f'Toggled user {user.username} active status to {user.is_active}',
        ip_address=request.remote_addr,
        user_agent=request.user_agent.string if request.user_agent else None
    )
    
    return jsonify({
        'message': f'User {user.username} active status updated',
        'user': user.to_dict()
    })


@main_bp.route('/api/users/<int:user_id>/change-role', methods=['POST'])
@admin_required
def api_change_user_role(user_id):
    """
    API endpoint to change user role (admin only).
    
    Args:
        user_id: ID of the user
        
    Returns:
        JSON with updated user info
    """
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    # Cannot change your own role
    current_user_id = int(get_jwt_identity())
    if user.id == current_user_id:
        return jsonify({'error': 'Cannot change your own role'}), 400
    
    new_role = request.json.get('role', '').lower()
    if new_role not in ['admin', 'user']:
        return jsonify({'error': 'Invalid role. Must be "admin" or "user"'}), 400
    
    user.role = new_role
    db.session.commit()
    
    log_activity(
        user_id=int(get_jwt_identity()),
        action='change_role',
        details=f'Changed user {user.username} role to {new_role}',
        ip_address=request.remote_addr,
        user_agent=request.user_agent.string if request.user_agent else None
    )
    
    return jsonify({
        'message': f'User {user.username} role updated to {new_role}',
        'user': user.to_dict()
    })


@main_bp.route('/api/activity-logs', methods=['GET'])
@admin_required
def api_get_activity_logs():
    """
    API endpoint to get activity logs (admin only).
    
    Returns:
        JSON list of activity logs
    """
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 50, type=int)
    
    logs = ActivityLog.query.order_by(
        ActivityLog.timestamp.desc()
    ).paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'logs': [log.to_dict() for log in logs.items],
        'total': logs.total,
        'pages': logs.pages,
        'current_page': logs.page
    })



