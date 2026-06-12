"""
Activity Log Model
Tracks user actions for audit and monitoring purposes.
Moved here from utils/logger.py for architectural consistency.
"""

from datetime import datetime, timezone
from database import db


class ActivityLog(db.Model):
    """
    Activity Log model for tracking user actions.
    
    Attributes:
        id (int): Primary key
        user_id (int): Foreign key to users table (nullable for anonymous actions)
        action (str): The action performed
        details (str): Additional details about the action
        ip_address (str): IP address of the user
        user_agent (str): Browser/device info
        timestamp (datetime): When the action occurred
    """
    __tablename__ = 'activity_logs'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True, index=True)
    action = db.Column(db.String(100), nullable=False, index=True)
    details = db.Column(db.Text, nullable=True)
    ip_address = db.Column(db.String(45), nullable=True)
    user_agent = db.Column(db.String(255), nullable=True)
    timestamp = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False, index=True)

    user = db.relationship('User', foreign_keys=[user_id])

    def to_dict(self):
        """
        Convert log entry to dictionary.
        
        Returns:
            dict: Log data dictionary
        """
        return {
            'id': self.id,
            'user_id': self.user_id,
            'action': self.action,
            'details': self.details,
            'ip_address': self.ip_address,
            'user_agent': self.user_agent,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }

    def __repr__(self):
        return f'<ActivityLog {self.action} by User {self.user_id}>'
