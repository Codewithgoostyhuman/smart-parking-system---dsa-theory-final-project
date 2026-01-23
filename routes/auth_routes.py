# routes/auth_routes.py
"""
Authentication routes for login and token management
"""

from flask import Blueprint, request, jsonify
from middleware.auth import authenticate_user, generate_token, token_required


auth_bp = Blueprint('auth', __name__, url_prefix='/api/v1/auth')


@auth_bp.route('/login', methods=['POST'])
def login():
    """
    User login endpoint
    
    Request Body:
        {
            "username": "driver1",
            "password": "pass123"
        }
    
    Response:
        {
            "success": true,
            "token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
            "user": {
                "username": "driver1",
                "role": "driver",
                "name": "John Doe",
                "email": "john@example.com"
            }
        }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'Request body is required',
                'message': 'Please provide username and password'
            }), 400
        
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({
                'success': False,
                'error': 'Missing credentials',
                'message': 'Both username and password are required'
            }), 400
        
        # Authenticate user
        user_data = authenticate_user(username, password)
        
        if not user_data:
            return jsonify({
                'success': False,
                'error': 'Invalid credentials',
                'message': 'Username or password is incorrect'
            }), 401
        
        # Generate JWT token
        token = generate_token(user_data)
        
        return jsonify({
            'success': True,
            'token': token,
            'user': user_data,
            'message': 'Login successful'
        }), 200
        
    except Exception as e:
        import traceback
        with open('error.log', 'a') as f:
            f.write(f"Error during login: {str(e)}\n")
            f.write(traceback.format_exc())
            f.write("-" * 50 + "\n")
            
        return jsonify({
            'success': False,
            'error': 'Login failed',
            'message': str(e)
        }), 500


@auth_bp.route('/verify', methods=['GET'])
@token_required()
def verify_token():
    """
    Verify if current token is valid
    
    Headers:
        Authorization: Bearer <token>
    
    Response:
        {
            "success": true,
            "valid": true,
            "user": {...}
        }
    """
    return jsonify({
        'success': True,
        'valid': True,
        'user': request.user,
        'message': 'Token is valid'
    }), 200


@auth_bp.route('/me', methods=['GET'])
@token_required()
def get_current_user():
    """
    Get current user information
    
    Headers:
        Authorization: Bearer <token>
    
    Response:
        {
            "success": true,
            "user": {
                "username": "driver1",
                "role": "driver",
                "name": "John Doe",
                "email": "john@example.com"
            }
        }
    """
    return jsonify({
        'success': True,
        'user': request.user
    }), 200


@auth_bp.route('/roles', methods=['GET'])
def get_available_roles():
    """
    Get list of available roles and their permissions
    
    Response:
        {
            "success": true,
            "roles": [...]
        }
    """
    roles_info = {
        'driver': {
            'name': 'Driver',
            'description': 'Regular users who park vehicles',
            'permissions': [
                'Create parking requests',
                'Occupy own parking slots',
                'Release own parking slots',
                'View own parking history'
            ]
        },
        'operator': {
            'name': 'Parking Operator',
            'description': 'Manages parking operations',
            'permissions': [
                'All driver permissions',
                'Allocate parking slots',
                'Cancel any parking request',
                'View analytics',
                'Manage zones'
            ]
        },
        'enforcement': {
            'name': 'Enforcement Officer',
            'description': 'Enforces parking regulations',
            'permissions': [
                'View all parking statuses',
                'Mark violations',
                'Force release parking slots',
                'View all vehicle history'
            ]
        },
        'admin': {
            'name': 'System Administrator',
            'description': 'Full system access',
            'permissions': [
                'All permissions',
                'Rollback operations',
                'System configuration',
                'User management'
            ]
        }
    }
    
    return jsonify({
        'success': True,
        'roles': roles_info
    }), 200