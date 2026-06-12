"""
Refresh Token Model
Manages JWT refresh tokens for secure token rotation.
Each refresh token is linked to a user and has an expiration time.
"""

from datetime import datetime, timezone
from database import db


class RefreshToken(db.Model):
    """
    RefreshToken model for storing JWT refresh tokens.
    
    Attributes:
        id (int): Primary key
        token (str): The refresh token string (hashed)
        user_id (int): Foreign key to users table
        expires_at (datetime): Token expiration timestamp
        is_revoked (bool): Whether the token has been revoked
        created_at (datetime): Token creation timestamp
        user_agent (str): Browser/device info for the token
        ip_address (str): IP address where token was issued
    """
    __tablename__ = 'refresh_tokens'

    id = db.Column(db.Integer, primary_key=True)
    token = db.Column(db.String(500), unique=True, nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    expires_at = db.Column(db.DateTime, nullable=False)
    is_revoked = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    user_agent = db.Column(db.String(255), nullable=True)
    ip_address = db.Column(db.String(45), nullable=True)

    # Relationship with user
    user = db.relationship('User', back_populates='refresh_tokens')

    def is_expired(self):
        """
        Check if the refresh token has expired.
        
        Returns:
            bool: True if token is expired
        """
        return self.expires_at < datetime.now(timezone.utc)

    def revoke(self):
        """Revoke this refresh token."""
        self.is_revoked = True
        db.session.commit()

    def to_dict(self):
        """
        Convert token object to dictionary.
        
        Returns:
            dict: Token data dictionary
        """
        return {
            'id': self.id,
            'user_id': self.user_id,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'is_revoked': self.is_revoked,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'user_agent': self.user_agent,
            'ip_address': self.ip_address
        }

    def __repr__(self):
        return f'<RefreshToken for User {self.user_id}>'
