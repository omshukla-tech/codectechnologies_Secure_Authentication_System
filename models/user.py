"""
User Model
Represents a user in the authentication system.
Handles password hashing using bcrypt for secure password storage.
"""

from datetime import datetime, timezone
from database import db
from flask_bcrypt import Bcrypt

# Initialize bcrypt
bcrypt = Bcrypt()


class User(db.Model):
    """
    User model for storing user credentials and profile information.
    
    Attributes:
        id (int): Primary key
        username (str): Unique username
        email (str): Unique email address
        password_hash (str): Bcrypt-hashed password
        role (str): User role (admin/user)
        is_active (bool): Whether the account is active
        created_at (datetime): Account creation timestamp
        updated_at (datetime): Last update timestamp
        login_attempts (int): Number of failed login attempts
        locked_until (datetime): Account lockout timestamp
    """
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='user')
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    login_attempts = db.Column(db.Integer, default=0, nullable=False)
    locked_until = db.Column(db.DateTime, nullable=True)
    last_login = db.Column(db.DateTime, nullable=True)

    # Relationship with refresh tokens
    refresh_tokens = db.relationship('RefreshToken', back_populates='user', lazy='dynamic',
                                      cascade='all, delete-orphan')

    def set_password(self, password):
        """
        Hash and set the user's password using bcrypt.
        
        Args:
            password (str): Plain text password to hash
        """
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')

    def check_password(self, password):
        """
        Verify a password against the stored hash.
        
        Args:
            password (str): Plain text password to verify
            
        Returns:
            bool: True if password matches, False otherwise
        """
        return bcrypt.check_password_hash(self.password_hash, password)

    def is_locked(self):
        """
        Check if the account is currently locked due to too many failed attempts.
        
        Returns:
            bool: True if account is locked
        """
        if self.locked_until and self.locked_until > datetime.now(timezone.utc):
            return True
        # Reset lock if lockout period has expired
        if self.locked_until and self.locked_until <= datetime.now(timezone.utc):
            self.login_attempts = 0
            self.locked_until = None
            db.session.commit()
        return False

    def increment_login_attempts(self):
        """Increment failed login attempts and lock account if threshold exceeded."""
        from flask import current_app
        
        self.login_attempts += 1
        max_attempts = current_app.config.get('MAX_LOGIN_ATTEMPTS', 5)
        lockout_time = current_app.config.get('LOGIN_LOCKOUT_TIME', 300)
        
        if self.login_attempts >= max_attempts:
            from datetime import timedelta
            self.locked_until = datetime.now(timezone.utc) + timedelta(seconds=lockout_time)
        
        db.session.commit()

    def reset_login_attempts(self):
        """Reset failed login attempts counter."""
        self.login_attempts = 0
        self.locked_until = None
        db.session.commit()

    def to_dict(self, include_sensitive=False):
        """
        Convert user object to dictionary (safe for API responses).
        
        Args:
            include_sensitive (bool): Whether to include sensitive data
            
        Returns:
            dict: User data dictionary
        """
        data = {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }
        
        if include_sensitive:
            data['login_attempts'] = self.login_attempts
            data['locked_until'] = self.locked_until.isoformat() if self.locked_until else None
            
        return data

    def __repr__(self):
        return f'<User {self.username}>'
