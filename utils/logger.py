"""
Logger Module
Provides activity logging functionality for tracking user actions.
Logs are stored in the database for audit purposes.
Uses the ActivityLog model from the models package.
"""

from models.log import ActivityLog


def log_activity(user_id, action, details=None, ip_address=None, user_agent=None):
    """
    Log a user activity to the database.
    
    Args:
        user_id (int): ID of the user performing the action (None for anonymous)
        action (str): Description of the action (e.g., 'login', 'register', 'logout')
        details (str, optional): Additional details about the action
        ip_address (str, optional): IP address of the user
        user_agent (str, optional): Browser/device user agent
    """
    from database import db
    
    try:
        log_entry = ActivityLog(
            user_id=user_id,
            action=action,
            details=details,
            ip_address=ip_address,
            user_agent=user_agent
        )
        db.session.add(log_entry)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        # Don't raise - logging should never break the main flow
        print(f"Failed to log activity: {e}")
