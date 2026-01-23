# routes/parking_routes.py
"""
Parking management routes
Handles parking lifecycle: request, allocate, occupy, release, cancel
"""

from flask import Blueprint, request, jsonify, current_app
from middleware.auth import token_required


parking_bp = Blueprint('parking', __name__, url_prefix='/api/v1/parking')


def get_parking_system():
    """Get parking system instance from app context"""
    return current_app.config['PARKING_SYSTEM']


@parking_bp.route('/request', methods=['POST'])
# @token_required(roles=['driver', 'operator', 'admin'])
def create_parking_request():
    """
    Create a new parking request
    
    Request Body:
        {
            "vehicle_id": "VH001",
            "requested_zone_id": "Z1"
        }
    
    Response:
        {
            "success": true,
            "request_id": "REQ-1234567890-1",
            "state": "REQUESTED",
            "message": "Parking request created successfully"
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
        
        vehicle_id = data.get('vehicle_id')
        requested_zone_id = data.get('requested_zone_id')
        
        if not vehicle_id or not requested_zone_id:
            return jsonify({
                'success': False,
                'error': 'Missing required fields',
                'message': 'vehicle_id and requested_zone_id are required'
            }), 400
        
        result = parking_system.create_parking_request(vehicle_id, requested_zone_id)
        
        return jsonify(result), 201
        
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': 'Validation error',
            'message': str(e)
        }), 400
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Request creation failed',
            'message': str(e)
        }), 500


@parking_bp.route('/allocate/<request_id>', methods=['POST'])
@token_required(roles=['operator', 'admin'])
def allocate_parking(request_id):
    """
    Allocate parking slot for a request
    
    Path Parameter:
        request_id: Request identifier
    
    Response:
        {
            "success": true,
            "allocation": {
                "slot_id": "Z1-A1-1",
                "zone_id": "Z1",
                "is_cross_zone": false,
                "estimated_cost_per_hour": 10.0
            }
        }
    """
    try:
        parking_system = get_parking_system()
        
        result = parking_system.allocate_parking(request_id)
        
        return jsonify(result), 200
        
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': 'Allocation failed',
            'message': str(e)
        }), 400
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Allocation error',
            'message': str(e)
        }), 500


@parking_bp.route('/occupy/<request_id>', methods=['POST'])
# @token_required(roles=['driver', 'operator', 'admin'])
def occupy_parking(request_id):
    """
    Mark parking slot as occupied
    
    Path Parameter:
        request_id: Request identifier
    
    Response:
        {
            "success": true,
            "state": "OCCUPIED",
            "message": "Parking marked as occupied"
        }
    """
    try:
        parking_system = get_parking_system()
        
        result = parking_system.mark_as_occupied(request_id)
        
        return jsonify(result), 200
        
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': 'Operation failed',
            'message': str(e)
        }), 400
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Occupation error',
            'message': str(e)
        }), 500


@parking_bp.route('/release/<request_id>', methods=['POST'])
# @token_required(roles=['driver', 'operator', 'enforcement', 'admin'])
def release_parking(request_id):
    """
    Release parking slot (end parking session)
    
    Path Parameter:
        request_id: Request identifier
    
    Response:
        {
            "success": true,
            "duration_hours": 2.5,
            "total_cost": 25.0,
            "state": "RELEASED"
        }
    """
    try:
        parking_system = get_parking_system()
        
        result = parking_system.release_parking(request_id)
        
        # Persist changes (especially billing)
        try:
            current_app.config['FILE_MANAGER'].save_state(parking_system)
        except Exception:
            pass
        
        return jsonify(result), 200
        
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': 'Release failed',
            'message': str(e)
        }), 400
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Release error',
            'message': str(e)
        }), 500


@parking_bp.route('/cancel/<request_id>', methods=['POST'])
# @token_required(roles=['driver', 'operator', 'admin'])
def cancel_parking(request_id):
    """
    Cancel a parking request
    
    Path Parameter:
        request_id: Request identifier
    
    Response:
        {
            "success": true,
            "state": "CANCELLED",
            "message": "Parking request cancelled"
        }
    """
    try:
        parking_system = get_parking_system()
        
        result = parking_system.cancel_parking_request(request_id)
        
        return jsonify(result), 200
        
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': 'Cancellation failed',
            'message': str(e)
        }), 400
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Cancellation error',
            'message': str(e)
        }), 500


@parking_bp.route('/status/<request_id>', methods=['GET'])
# @token_required()
def get_request_status(request_id):
    """
    Get status of a parking request
    
    Path Parameter:
        request_id: Request identifier
    
    Response:
        {
            "success": true,
            "request": {...}
        }
    """
    try:
        parking_system = get_parking_system()
        
        status = parking_system.get_request_status(request_id)
        
        return jsonify({
            'success': True,
            'request': status
        }), 200
        
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': 'Request not found',
            'message': str(e)
        }), 404
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Status retrieval failed',
            'message': str(e)
        }), 500


@parking_bp.route('/zone/<zone_id>', methods=['GET'])
def get_zone_status(zone_id):
    """
    Get current status of a parking zone
    
    Path Parameter:
        zone_id: Zone identifier
    
    Response:
        {
            "success": true,
            "zone": {
                "zone_id": "Z1",
                "total_capacity": 15,
                "available_slots": 8,
                "utilization_rate": 46.67
            }
        }
    """
    try:
        parking_system = get_parking_system()
        
        status = parking_system.get_zone_status(zone_id)
        
        return jsonify({
            'success': True,
            'zone': status
        }), 200
        
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': 'Zone not found',
            'message': str(e)
        }), 404
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Status retrieval failed',
            'message': str(e)
        }), 500


@parking_bp.route('/zones', methods=['GET'])
def get_all_zones_status():
    """
    Get status of all parking zones
    
    Response:
        {
            "success": true,
            "zones": [...]
        }
    """
    try:
        parking_system = get_parking_system()
        
        zones = parking_system.get_all_zones_status()
        
        return jsonify({
            'success': True,
            'zones': zones,
            'count': len(zones)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Retrieval failed',
            'message': str(e)
        }), 500


@parking_bp.route('/rollback', methods=['POST'])
@token_required(roles=['admin'])
def rollback_operations():
    """
    Rollback last k parking allocations
    
    Request Body:
        {
            "k": 3
        }
    
    Response:
        {
            "success": true,
            "rolled_back_requests": ["REQ-123", "REQ-124", "REQ-125"],
            "count": 3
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
        
        k = data.get('k', 1)
        
        if not isinstance(k, int) or k < 1:
            return jsonify({
                'success': False,
                'error': 'Invalid parameter',
                'message': 'k must be a positive integer'
            }), 400
        
        rolled_back = parking_system.rollback_last_k_allocations(k)
        
        return jsonify({
            'success': True,
            'rolled_back_requests': rolled_back,
            'count': len(rolled_back),
            'message': f'Successfully rolled back {len(rolled_back)} operations'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Rollback failed',
            'message': str(e)
        }), 500