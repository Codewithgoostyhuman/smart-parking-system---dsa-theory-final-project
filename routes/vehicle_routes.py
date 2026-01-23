# routes/vehicle_routes.py
"""
Vehicle management routes
"""

from flask import Blueprint, request, jsonify, current_app
from middleware.auth import token_required


vehicle_bp = Blueprint('vehicle', __name__, url_prefix='/api/v1/vehicles')


def get_parking_system():
    """Get parking system instance from app context"""
    return current_app.config['PARKING_SYSTEM']


@vehicle_bp.route('/register', methods=['POST'])
# @token_required(roles=['driver', 'operator', 'admin'])
def register_vehicle():
    """
    Register a new vehicle
    
    Request Body:
        {
            "vehicle_id": "VH001",
            "owner_name": "John Doe",
            "vehicle_type": "CAR",
            "preferred_zone_id": "Z1"
        }
    
    Response:
        {
            "success": true,
            "vehicle": {...},
            "message": "Vehicle registered successfully"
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
        owner_name = data.get('owner_name')
        vehicle_type = data.get('vehicle_type', 'CAR')
        preferred_zone_id = data.get('preferred_zone_id')
        
        if not vehicle_id or not owner_name:
            return jsonify({
                'success': False,
                'error': 'Missing required fields',
                'message': 'vehicle_id and owner_name are required'
            }), 400
        
        result = parking_system.register_vehicle(
            vehicle_id,
            owner_name,
            vehicle_type,
            preferred_zone_id
        )
        
        # Persist changes
        try:
            current_app.config['FILE_MANAGER'].save_state(parking_system)
        except Exception:
            pass # Don't fail request if save fails (it will auto-save later)
        
        return jsonify(result), 201
        
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': 'Registration failed',
            'message': str(e)
        }), 400
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Registration error',
            'message': str(e)
        }), 500


@vehicle_bp.route('/<vehicle_id>/add_funds', methods=['POST'])
# @token_required()
def add_funds(vehicle_id):
    """
    Add funds to vehicle balance
    
    Request Body:
        {
            "amount": 50.0
        }
    """
    try:
        parking_system = get_parking_system()
        data = request.get_json()
        
        amount = data.get('amount')
        if not amount:
            return jsonify({'success': False, 'error': 'Amount required'}), 400
            
        new_balance = parking_system.vehicle_manager.add_funds(vehicle_id, float(amount))
        
        # Persist changes
        try:
            current_app.config['FILE_MANAGER'].save_state(parking_system)
        except Exception:
            pass
        
        return jsonify({
            'success': True,
            'vehicle_id': vehicle_id,
            'new_balance': new_balance,
            'message': 'Funds added successfully'
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@vehicle_bp.route('/<vehicle_id>', methods=['GET'])
# @token_required() - Drivers access this publicly
def get_vehicle(vehicle_id):
    """
    Get vehicle information
    
    Path Parameter:
        vehicle_id: Vehicle identifier
    
    Response:
        {
            "success": true,
            "vehicle": {...}
        }
    """
    try:
        parking_system = get_parking_system()
        
        vehicle = parking_system.get_vehicle(vehicle_id)
        
        if not vehicle:
            return jsonify({
                'success': False,
                'error': 'Vehicle not found',
                'message': f'Vehicle {vehicle_id} does not exist'
            }), 404
        
        return jsonify({
            'success': True,
            'vehicle': vehicle.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Retrieval failed',
            'message': str(e)
        }), 500


@vehicle_bp.route('/<vehicle_id>/history', methods=['GET'])
@token_required()
def get_vehicle_history(vehicle_id):
    """
    Get parking history for a vehicle
    
    Path Parameter:
        vehicle_id: Vehicle identifier
    
    Response:
        {
            "success": true,
            "history": {
                "vehicle_id": "VH001",
                "total_trips": 10,
                "completed_trips": 8,
                "total_cost": 120.50,
                "history": [...]
            }
        }
    """
    try:
        parking_system = get_parking_system()
        
        history = parking_system.get_vehicle_history(vehicle_id)
        
        return jsonify({
            'success': True,
            'history': history
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'History retrieval failed',
            'message': str(e)
        }), 500