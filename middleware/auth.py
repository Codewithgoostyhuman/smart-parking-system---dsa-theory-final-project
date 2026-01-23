# middleware/auth.py
"""
Authentication and Authorization Middleware
JWT-based authentication with role-based access control
"""

import jwt
import os
from functools import wraps
from flask import request, jsonify, current_app
from datetime import datetime, timedelta


# In-memory user store (replace with database in production)
USERS = {
    'driver1': {
        'password': 'pass123',  # Use bcrypt in production
        'role': 'driver',
        'name': 'John Doe',
        'email': 'john@example.com'
    },
    'driver2': {
        'password': 'pass123',
        'role': 'driver',
        'name': 'Jane Smith',
        'email': 'jane@example.com'
    },
    'operator1': {
        'password': 'pass123',
        'role': 'operator',
        'name': 'Bob Johnson',
        'email': 'bob@example.com'
    },
    'enforcement1': {
        'password': 'pass123',
        'role': 'enforcement',
        'name': 'Alice Williams',
        'email': 'alice@example.com'
    },
    'admin1': {
        'password': 'admin123',
        'role': 'admin',
        'name': 'Admin User',
        'email': 'admin@example.com'
    }
}


def authenticate_user(username, password):
    """
    Authenticate user credentials
    
    Args:
        username: User's username
        password: User's password
    
    Returns:
        dict: User data if valid, None otherwise
    """
    user = USERS.get(username)
    
    if not user:
        return None
    
    # In production, use bcrypt.checkpw()
    if user['password'] != password:
        return None
    
    return {
        'username': username,
        'role': user['role'],
        'name': user['name'],
        'email': user['email']
    }


def generate_token(user_data):
    """
    Generate JWT token for authenticated user
    
    Args:
        user_data: User information dictionary
    
    Returns:
        str: JWT token
    """
    secret_key = current_app.config.get('JWT_SECRET_KEY', 'jwt-secret-key')
    expiration = current_app.config.get('JWT_ACCESS_TOKEN_EXPIRES', timedelta(hours=24))
    
    payload = {
        'username': user_data['username'],
        'role': user_data['role'],
        'name': user_data['name'],
        'email': user_data['email'],
        'exp': datetime.utcnow() + expiration,
        'iat': datetime.utcnow()
    }
    
    token = jwt.encode(payload, secret_key, algorithm='HS256')
    
    return token


def decode_token(token):
    """
    Decode and validate JWT token
    
    Args:
        token: JWT token string
    
    Returns:
        dict: Token payload if valid
    
    Raises:
        jwt.ExpiredSignatureError: If token has expired
        jwt.InvalidTokenError: If token is invalid
    """
    secret_key = current_app.config.get('JWT_SECRET_KEY', 'jwt-secret-key')
    
    payload = jwt.decode(token, secret_key, algorithms=['HS256'])
    
    return payload


def token_required(roles=None):
    """
    Decorator for protecting routes with JWT authentication
    
    Args:
        roles: List of allowed roles (None = any authenticated user)
    
    Usage:
        @token_required()  # Any authenticated user
        @token_required(roles=['admin'])  # Admin only
        @token_required(roles=['driver', 'operator'])  # Driver or Operator
    """
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            # Extract token from Authorization header
            auth_header = request.headers.get('Authorization')
            
            if not auth_header:
                return jsonify({
                    'success': False,
                    'error': 'Authentication token is missing',
                    'message': 'Please provide a valid token in Authorization header'
                }), 401
            
            try:
                # Extract token (format: "Bearer <token>")
                if auth_header.startswith('Bearer '):
                    token = auth_header.split(' ')[1]
                else:
                    token = auth_header
                
                # Decode and validate token
                payload = decode_token(token)
                
                # Check role-based authorization
                if roles:
                    user_role = payload.get('role')
                    
                    if user_role not in roles:
                        return jsonify({
                            'success': False,
                            'error': 'Insufficient permissions',
                            'message': f'This endpoint requires one of: {", ".join(roles)}',
                            'your_role': user_role
                        }), 403
                
                # Attach user info to request
                request.user = payload
                
            except jwt.ExpiredSignatureError:
                return jsonify({
                    'success': False,
                    'error': 'Token has expired',
                    'message': 'Please login again to get a new token'
                }), 401
                
            except jwt.InvalidTokenError as e:
                return jsonify({
                    'success': False,
                    'error': 'Invalid token',
                    'message': str(e)
                }), 401
            
            return f(*args, **kwargs)
        
        return decorated
    return decorator


def optional_token():
    """
    Decorator for routes that work with or without authentication
    Attaches user info if token is provided, but doesn't require it
    """
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            auth_header = request.headers.get('Authorization')
            
            if auth_header:
                try:
                    if auth_header.startswith('Bearer '):
                        token = auth_header.split(' ')[1]
                    else:
                        token = auth_header
                    
                    payload = decode_token(token)
                    request.user = payload
                    
                except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
                    request.user = None
            else:
                request.user = None
            
            return f(*args, **kwargs)
        
        return decorated
    return decorator


# Role hierarchy (for checking if user has sufficient privileges)
ROLE_HIERARCHY = {
    'driver': 1,
    'operator': 2,
    'enforcement': 2,
    'admin': 3
}


def has_role_or_higher(user_role, required_role):
    """
    Check if user has required role or higher privilege
    
    Args:
        user_role: User's current role
        required_role: Minimum required role
    
    Returns:
        bool: True if user has sufficient privileges
    """
    user_level = ROLE_HIERARCHY.get(user_role, 0)
    required_level = ROLE_HIERARCHY.get(required_role, 0)
    
    return user_level >= required_level