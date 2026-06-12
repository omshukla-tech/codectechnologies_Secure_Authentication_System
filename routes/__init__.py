"""
Routes Package
Contains Flask Blueprint route definitions for the authentication system.
"""

from routes.auth import auth_bp
from routes.main import main_bp

__all__ = ['auth_bp', 'main_bp']
