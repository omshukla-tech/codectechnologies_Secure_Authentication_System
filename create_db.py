"""
Database Setup Script
Creates database tables and optionally seeds an admin user.

Usage:
    python create_db.py          # Create tables only
    python create_db.py --seed   # Create tables and seed admin user
"""

import os
import sys
from datetime import datetime, timezone
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def create_tables():
    """Create all database tables."""
    from app import create_app
    from database import db
    
    app = create_app()
    
    with app.app_context():
        from models.user import User
        from models.token import RefreshToken
        from utils.logger import ActivityLog
        
        print("Creating database tables...")
        db.create_all()
        print("✓ Database tables created successfully!")
        
        return app


def seed_admin(app):
    """Seed the database with an initial admin user."""
    from models import User
    from database import db
    
    with app.app_context():
        # Check if admin already exists
        admin = User.query.filter_by(username='admin').first()
        if admin:
            print("✓ Admin user already exists (username: admin)")
            return
        
        # Get admin credentials from environment or use defaults
        admin_username = os.getenv('ADMIN_USERNAME', 'admin')
        admin_email = os.getenv('ADMIN_EMAIL', 'admin@secureauth.com')
        admin_password = os.getenv('ADMIN_PASSWORD', 'Admin@123456')
        
        print(f"Creating admin user: {admin_username}")
        
        admin_user = User(
            username=admin_username,
            email=admin_email,
            role='admin',
            is_active=True
        )
        admin_user.set_password(admin_password)
        
        db.session.add(admin_user)
        db.session.commit()
        
        print(f"✓ Admin user created successfully!")
        print(f"  Username: {admin_username}")
        print(f"  Email: {admin_email}")
        print(f"  Password: {admin_password}")
        print(f"  ⚠️  CHANGE THE DEFAULT PASSWORD IN PRODUCTION!")


def drop_tables(app):
    """Drop all database tables (dangerous)."""
    from database import db
    
    with app.app_context():
        confirm = input("Are you sure you want to drop all tables? (yes/no): ")
        if confirm.lower() == 'yes':
            db.drop_all()
            print("✓ All tables dropped!")
        else:
            print("Operation cancelled.")


if __name__ == '__main__':
    if '--drop' in sys.argv:
        from app import create_app
        app = create_app()
        drop_tables(app)
    elif '--seed' in sys.argv:
        app = create_tables()
        seed_admin(app)
    else:
        create_tables()
        print("\nTip: Run 'python create_db.py --seed' to also create an admin user.")
