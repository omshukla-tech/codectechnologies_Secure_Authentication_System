"""
Database Module
Initializes SQLAlchemy and provides helper functions for database operations.
Uses Flask-SQLAlchemy for ORM to prevent SQL injection.
"""

from flask_sqlalchemy import SQLAlchemy

# Initialize SQLAlchemy
db = SQLAlchemy()


def init_db(app):
    """
    Initialize the database with the Flask application.
    
    Args:
        app: Flask application instance
    """
    db.init_app(app)
    
    # Create all tables if they don't exist
    with app.app_context():
        from models.user import User
        from models.token import RefreshToken
        from models.log import ActivityLog
        db.create_all()


def get_db():
    """Get the database instance."""
    return db
