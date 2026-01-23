# routes/admin_routes.py
"""
Admin routes for system management
"""

from flask import Blueprint, request, jsonify, current_app
from middleware.auth import token_required


admin_bp = Blueprint('admin', __name__, url_prefix='/api/v1/admin')


def get_parking_system():
    """Get parking system instance from app context"""
    return current_app.config['PARKING_SYSTEM']


@admin_bp.route('/zones', methods=['POST'])
@token_required(roles=['admin'])
def create_zone():
    """
    Create a new parking zone
    
    Request Body:
        {
            "zone_id": "Z4",
            "zone_name": "Business District",
            "pricing_multiplier": 2.5
        }
    
    Response:
        {
            "success": true,
            "zone_id": "Z4",
            "message": "Zone created successfully"
        }
    """
    try:
        parking_system = get_parking_system()
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'Request body is required'
            }), 400
        
        zone_id = data.get('zone_id')
        zone_name = data.get('zone_name')
        pricing_multiplier = data.get('pricing_multiplier', 1.0)
        
        if not zone_id or not zone_name:
            return jsonify({
                'success': False,
                'error': 'Missing required fields',
                'message': 'zone_id and zone_name are required'
            }), 400
        
        result = parking_system.add_zone(zone_id, zone_name, pricing_multiplier)
        
        return jsonify(result), 201
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Zone creation failed',
            'message': str(e)
        }), 500


@admin_bp.route('/zones/<zone_id>/areas', methods=['POST'])
@token_required(roles=['admin'])
def create_parking_area(zone_id):
    """
    Add a parking area to a zone
    
    Path Parameter:
        zone_id: Target zone identifier
    
    Request Body:
        {
            "area_id": "A3",
            "capacity": 25
        }
    
    Response:
        {
            "success": true,
            "zone_id": "Z1",
            "area_id": "A3",
            "capacity": 25
        }
    """
    try:
        parking_system = get_parking_system()
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'Request body is required'
            }), 400
        
        area_id = data.get('area_id')
        capacity = data.get('capacity')
        
        if not area_id or not capacity:
            return jsonify({
                'success': False,
                'error': 'Missing required fields',
                'message': 'area_id and capacity are required'
            }), 400
        
        if not isinstance(capacity, int) or capacity < 1:
            return jsonify({
                'success': False,
                'error': 'Invalid capacity',
                'message': 'capacity must be a positive integer'
            }), 400
        
        result = parking_system.add_parking_area(zone_id, area_id, capacity)
        
        return jsonify(result), 201
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Area creation failed',
            'message': str(e)
        }), 500


@admin_bp.route('/zones/<zone_id>/adjacency', methods=['PUT'])
@token_required(roles=['admin'])
def set_zone_adjacency(zone_id):
    """
    Set adjacent zones for cross-zone allocation
    
    Path Parameter:
        zone_id: Source zone identifier
    
    Request Body:
        {
            "adjacent_zones": ["Z2", "Z3"]
        }
    
    Response:
        {
            "success": true,
            "zone_id": "Z1",
            "adjacent_zones": ["Z2", "Z3"]
        }
    """
    try:
        parking_system = get_parking_system()
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'Request body is required'
            }), 400
        
        adjacent_zones = data.get('adjacent_zones', [])
        
        if not isinstance(adjacent_zones, list):
            return jsonify({
                'success': False,
                'error': 'Invalid format',
                'message': 'adjacent_zones must be a list'
            }), 400
        
        result = parking_system.set_zone_adjacency(zone_id, adjacent_zones)
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Adjacency update failed',
            'message': str(e)
        }), 500


@admin_bp.route('/system/info', methods=['GET'])
@token_required(roles=['admin'])
def system_info():
    """
    Get system configuration information
    
    Response:
        {
            "success": true,
            "info": {
                "version": "1.0.0",
                "environment": "development",
                "base_rate": 5.0,
                "max_rollback_depth": 100
            }
        }
    """
    try:
        config = current_app.config
        
        info = {
            'app_name': config.get('APP_NAME'),
            'version': config.get('VERSION'),
            'environment': config.get('ENV'),
            'base_rate_per_hour': config.get('BASE_RATE_PER_HOUR'),
            'max_rollback_depth': config.get('MAX_ROLLBACK_DEPTH'),
            'auto_save_enabled': config.get('AUTO_SAVE_ENABLED'),
            'auto_save_interval': config.get('AUTO_SAVE_INTERVAL')
        }
        
        return jsonify({
            'success': True,
            'info': info
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Info retrieval failed',
            'message': str(e)
        }), 500


@admin_bp.route('/requests', methods=['GET'])
@token_required(roles=['admin', 'operator'])
def get_requests():
    """
    Get all parking requests with optional state filtering
    
    Query Params:
        state: Filter by request state (optional)
        
    Response:
        {
            "success": true,
            "requests": [...]
        }
    """
    try:
        parking_system = get_parking_system()
        state_filter = request.args.get('state')
        
        all_requests = []
        if state_filter:
            # Convert string to RequestState enum if possible, else return empty
            # Importing here to avoid circular imports at top level if any
            from models.states import RequestState 
            try:
                # Case-insensitive matching
                target_state = next((s for s in RequestState if s.value == state_filter.upper()), None)
                if target_state:
                    req_objects = parking_system.request_manager.get_requests_by_state(target_state)
                else:
                    req_objects = []
            except Exception:
                req_objects = []
        else:
            req_objects = parking_system.request_manager.get_all_requests()
            
        # Serialize
        requests_data = [req.to_dict() for req in req_objects]
        
        # Sort by latest first (simple approximation using ID or time if available)
        # Assuming REQ-timestamp format or sequential IDs, reverse list is often sufficient for recent first
        requests_data.reverse()
        
        return jsonify({
            'success': True,
            'count': len(requests_data),
            'requests': requests_data
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Failed to fetch requests',
            'message': str(e)
        }), 500


@admin_bp.route('/requests/<request_id>/allocate', methods=['POST'])
@token_required(roles=['admin', 'operator'])
def approve_request(request_id):
    """
    Approve (allocate) a parking request
    """
    try:
        parking_system = get_parking_system()
        
        # Call allocation logic
        result = parking_system.allocate_parking(request_id)
        
        return jsonify(result), 200
        
    except ValueError as ve:
        return jsonify({
            'success': False,
            'error': 'Allocation failed',
            'message': str(ve)
        }), 400
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Server error',
            'message': str(e)
        }), 500


@admin_bp.route('/requests/<request_id>', methods=['DELETE'])
@admin_bp.route('/requests/<request_id>/cancel', methods=['POST'])
@token_required(roles=['admin', 'operator'])
def reject_request(request_id):
    """
    Reject (cancel) a parking request
    """
    try:
        parking_system = get_parking_system()
        
        # Call cancellation logic
        result = parking_system.cancel_parking_request(request_id)
        
        return jsonify(result), 200
        
    except ValueError as ve:
        return jsonify({
            'success': False,
            'error': 'Cancellation failed',
            'message': str(ve)
        }), 400
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Server error',
            'message': str(e)
        }), 500