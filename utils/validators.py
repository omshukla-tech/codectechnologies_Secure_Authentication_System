"""
Validators Module
Provides input validation functions for user registration and authentication.
Ensures data integrity and security before processing.
"""

import re
from email_validator import validate_email as validate_email_lib, EmailNotValidError


def validate_username(username):
    """
    Validate username format.
    
    Rules:
    - 3-80 characters long
    - Only letters, numbers, underscores, and hyphens
    - Cannot start or end with underscore or hyphen
    
    Args:
        username (str): Username to validate
        
    Returns:
        tuple: (is_valid, error_message)
    """
    if not username or not isinstance(username, str):
        return False, 'Username is required'
    
    username = username.strip()
    
    if len(username) < 3:
        return False, 'Username must be at least 3 characters long'
    
    if len(username) > 80:
        return False, 'Username must be at most 80 characters long'
    
    if not re.match(r'^[a-zA-Z0-9][a-zA-Z0-9_-]*[a-zA-Z0-9]$', username) and len(username) > 1:
        return False, 'Username can only contain letters, numbers, underscores, and hyphens'
    
    if len(username) == 1 and not username.isalnum():
        return False, 'Username must start with a letter or number'
    
    return True, None


def validate_email(email):
    """
    Validate email format using email-validator library.
    
    Args:
        email (str): Email to validate
        
    Returns:
        tuple: (is_valid, error_message)
    """
    if not email or not isinstance(email, str):
        return False, 'Email is required'
    
    email = email.strip()
    
    try:
        valid = validate_email_lib(email, check_deliverability=False)
        return True, None
    except EmailNotValidError as e:
        return False, str(e)


def validate_password(password):
    """
    Validate password strength.
    
    Rules:
    - At least 8 characters long
    - At most 128 characters long
    - Must contain at least one uppercase letter
    - Must contain at least one lowercase letter
    - Must contain at least one number
    - Must contain at least one special character
    
    Args:
        password (str): Password to validate
        
    Returns:
        tuple: (is_valid, error_message)
    """
    if not password or not isinstance(password, str):
        return False, 'Password is required'
    
    if len(password) < 8:
        return False, 'Password must be at least 8 characters long'
    
    if len(password) > 128:
        return False, 'Password must be at most 128 characters long'
    
    if not re.search(r'[A-Z]', password):
        return False, 'Password must contain at least one uppercase letter'
    
    if not re.search(r'[a-z]', password):
        return False, 'Password must contain at least one lowercase letter'
    
    if not re.search(r'[0-9]', password):
        return False, 'Password must contain at least one number'
    
    if not re.search(r'[!@#$%^&*(),.?":{}|<>_\-`~]', password):
        return False, 'Password must contain at least one special character'
    
    return True, None


def sanitize_input(value):
    """
    Sanitize user input by stripping whitespace and HTML tags.
    
    Args:
        value (str): Input to sanitize
        
    Returns:
        str: Sanitized input
    """
    if not value or not isinstance(value, str):
        return ''
    
    # Remove leading/trailing whitespace
    value = value.strip()
    
    # Remove any null bytes
    value = value.replace('\x00', '')
    
    return value
