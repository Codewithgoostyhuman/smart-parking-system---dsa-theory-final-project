# routes/analytics_routes.py
"""
Analytics and reporting routes
"""

from flask import Blueprint, request, jsonify, current_app
from middleware.auth import token_required


analytics_bp = Blueprint('analytics', __name__, url_prefix='/api/v1/analytics')


def get_parking_system():
    """Get parking system instance from app context"""
    return current_app.config['PARKING_SYSTEM']


@analytics_bp.route('/average-duration', methods=['GET'])
@token_required(roles=['operator', 'admin'])
def average_duration():
    """
    Get average parking duration
    
    Response:
        {
            "success": true,
            "average_duration_seconds": 7200,
            "average_duration_hours": 2.0
        }
    """
    try:
        parking_system = get_parking_system()
        
        avg_seconds = parking_system.get_average_parking_duration()
        avg_hours = avg_seconds / 3600
        
        return jsonify({
            'success': True,
            'average_duration_seconds': round(avg_seconds, 2),
            'average_duration_hours': round(avg_hours, 2)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Calculation failed',
            'message': str(e)
        }), 500


@analytics_bp.route('/zone-utilization/<zone_id>', methods=['GET'])
@token_required(roles=['operator', 'admin'])
def zone_utilization(zone_id):
    """
    Get utilization rate for a specific zone
    
    Path Parameter:
        zone_id: Zone identifier
    
    Response:
        {
            "success": true,
            "zone_id": "Z1",
            "utilization_rate": 75.5
        }
    """
    try:
        parking_system = get_parking_system()
        
        rate = parking_system.get_zone_utilization_rate(zone_id)
        
        return jsonify({
            'success': True,
            'zone_id': zone_id,
            'utilization_rate': rate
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
            'error': 'Calculation failed',
            'message': str(e)
        }), 500


@analytics_bp.route('/zones-utilization', methods=['GET'])
@token_required(roles=['operator', 'admin'])
def all_zones_utilization():
    """
    Get utilization rates for all zones
    
    Response:
        {
            "success": true,
            "zones": [...]
        }
    """
    try:
        parking_system = get_parking_system()
        
        zones_data = parking_system.get_all_zones_utilization()
        
        return jsonify({
            'success': True,
            'zones': zones_data,
            'count': len(zones_data)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Calculation failed',
            'message': str(e)
        }), 500


@analytics_bp.route('/completion-stats', methods=['GET'])
@token_required(roles=['operator', 'admin'])
def completion_stats():
    """
    Get cancelled vs completed statistics
    
    Response:
        {
            "success": true,
            "statistics": {
                "cancelled": 5,
                "completed": 20,
                "total": 25,
                "cancellation_ratio": 0.2
            }
        }
    """
    try:
        parking_system = get_parking_system()
        
        stats = parking_system.get_cancelled_vs_completed_ratio()
        
        return jsonify({
            'success': True,
            'statistics': stats
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Calculation failed',
            'message': str(e)
        }), 500


@analytics_bp.route('/peak-zones', methods=['GET'])
@token_required(roles=['operator', 'admin'])
def peak_zones():
    """
    Get zones with highest utilization
    
    Query Parameters:
        top: Number of zones to return (default: 5)
    
    Response:
        {
            "success": true,
            "peak_zones": [...]
        }
    """
    try:
        parking_system = get_parking_system()
        
        top_n = request.args.get('top', 5, type=int)
        
        if top_n < 1:
            return jsonify({
                'success': False,
                'error': 'Invalid parameter',
                'message': 'top must be a positive integer'
            }), 400
        
        zones = parking_system.get_peak_usage_zones(top_n)
        
        return jsonify({
            'success': True,
            'peak_zones': zones,
            'count': len(zones)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Calculation failed',
            'message': str(e)
        }), 500


@analytics_bp.route('/cross-zone-stats', methods=['GET'])
@token_required(roles=['operator', 'admin'])
def cross_zone_stats():
    """
    Get cross-zone allocation statistics
    
    Response:
        {
            "success": true,
            "stats": {
                "total_allocations": 100,
                "same_zone": 80,
                "cross_zone": 20,
                "cross_zone_rate": 0.2
            }
        }
    """
    try:
        parking_system = get_parking_system()
        
        stats = parking_system.get_cross_zone_allocation_stats()
        
        return jsonify({
            'success': True,
            'stats': stats
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Calculation failed',
            'message': str(e)
        }), 500


@analytics_bp.route('/revenue', methods=['GET'])
@token_required(roles=['operator', 'admin'])
def revenue_statistics():
    """
    Get revenue statistics
    
    Response:
        {
            "success": true,
            "revenue": {
                "total_revenue": 1250.50,
                "completed_transactions": 50,
                "average_revenue_per_transaction": 25.01
            }
        }
    """
    try:
        parking_system = get_parking_system()
        
        revenue = parking_system.get_revenue_statistics()
        
        return jsonify({
            'success': True,
            'revenue': revenue
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Calculation failed',
            'message': str(e)
        }), 500


@analytics_bp.route('/hourly-usage', methods=['GET'])
@token_required(roles=['operator', 'admin'])
def hourly_usage():
    """
    Get hourly usage distribution (last 24 hours)
    
    Response:
        {
            "success": true,
            "distribution": {
                "0": 5,
                "1": 2,
                ...
                "23": 8
            }
        }
    """
    try:
        parking_system = get_parking_system()
        
        distribution = parking_system.get_hourly_usage_distribution()
        
        return jsonify({
            'success': True,
            'distribution': distribution
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Calculation failed',
            'message': str(e)
        }), 500


@analytics_bp.route('/system-health', methods=['GET'])
def system_health():
    """
    Get system health metrics
    
    Response:
        {
            "success": true,
            "health": {
                "total_capacity": 100,
                "available_slots": 45,
                "occupied_slots": 55,
                "overall_utilization": 55.0,
                "active_requests": 55,
                "total_zones": 3,
                "uptime_seconds": 3600
            }
        }
    """
    try:
        parking_system = get_parking_system()
        
        health = parking_system.get_system_health_metrics()
        
        return jsonify({
            'success': True,
            'health': health
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Retrieval failed',
            'message': str(e)
        }), 500


@analytics_bp.route('/dashboard', methods=['GET'])
@token_required(roles=['operator', 'admin'])
def comprehensive_dashboard():
    """
    Get comprehensive dashboard data
    
    Response:
        {
            "success": true,
            "dashboard": {
                "system_health": {...},
                "zones_utilization": [...],
                "peak_zones": [...],
                "completion_stats": {...},
                "cross_zone_stats": {...},
                "revenue": {...}
            }
        }
    """
    try:
        parking_system = get_parking_system()
        
        dashboard = parking_system.get_comprehensive_dashboard()
        
        return jsonify({
            'success': True,
            'dashboard': dashboard
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Dashboard generation failed',
            'message': str(e)
        }), 500