# services/parking_system.py
"""
Central Parking System Coordinator
Integrates all components into a unified system
"""

import uuid
import time
from managers.zone_manager import ZoneManager
from managers.request_manager import RequestManager
from managers.vehicle_manager import VehicleManager
from managers.history_manager import HistoryManager
from engines.allocation_engine import AllocationEngine
from managers.rollback_manager import RollbackManager
from engines.analytics_engine import AnalyticsEngine
from models.states import RequestState


class ParkingSystem:
    """
    Main parking system coordinator
    
    Responsibilities:
    - Coordinate all subsystems
    - Provide unified API
    - Manage system lifecycle
    - Handle cross-cutting concerns
    """
    
    def __init__(self):
        """Initialize all system components"""
        # Core managers
        self.zone_manager = ZoneManager()
        self.request_manager = RequestManager()
        self.vehicle_manager = VehicleManager()
        self.history_manager = HistoryManager(self.request_manager)
        
        # Engines
        self.allocation_engine = AllocationEngine(self.zone_manager)
        self.rollback_manager = RollbackManager(max_rollback_depth=100)
        self.analytics_engine = AnalyticsEngine(self.history_manager, self.zone_manager)
        
        # System metadata
        self.system_start_time = time.time()
        self.request_counter = 0
    
    # ==================== Zone Management ====================
    
    def add_zone(self, zone_id, zone_name, pricing_multiplier=1.0):
        """
        Add a new parking zone
        
        Args:
            zone_id: Unique zone identifier
            zone_name: Human-readable zone name
            pricing_multiplier: Pricing factor for this zone
        
        Returns:
            dict: Zone creation confirmation
        """
        self.zone_manager.add_zone(zone_id, zone_name, pricing_multiplier)
        
        return {
            'success': True,
            'zone_id': zone_id,
            'zone_name': zone_name,
            'message': f'Zone {zone_id} created successfully'
        }
    
    def add_parking_area(self, zone_id, area_id, capacity):
        """
        Add a parking area to a zone
        
        Args:
            zone_id: Target zone identifier
            area_id: Parking area identifier
            capacity: Number of slots in this area
        
        Returns:
            dict: Area creation confirmation
        """
        self.zone_manager.add_parking_area_to_zone(zone_id, area_id, capacity)
        
        return {
            'success': True,
            'zone_id': zone_id,
            'area_id': area_id,
            'capacity': capacity,
            'message': f'Parking area {area_id} added to zone {zone_id}'
        }
    
    def set_zone_adjacency(self, zone_id, adjacent_zone_ids):
        """
        Set adjacent zones for cross-zone allocation
        
        Args:
            zone_id: Source zone
            adjacent_zone_ids: List of adjacent zone IDs
        
        Returns:
            dict: Adjacency configuration confirmation
        """
        self.zone_manager.set_zone_adjacency(zone_id, adjacent_zone_ids)
        
        return {
            'success': True,
            'zone_id': zone_id,
            'adjacent_zones': adjacent_zone_ids,
            'message': f'Adjacency configured for zone {zone_id}'
        }
    
    def get_zone_status(self, zone_id):
        """
        Get current status of a zone
        
        Args:
            zone_id: Zone identifier
        
        Returns:
            dict: Comprehensive zone status
        """
        zone = self.zone_manager.get_zone(zone_id)
        
        if not zone:
            raise ValueError(f"Zone {zone_id} not found")
        
        utilization = self.analytics_engine.get_zone_utilization_rate(zone_id)
        
        return {
            'zone_id': zone.zone_id,
            'zone_name': zone.zone_name,
            'total_capacity': zone.get_total_capacity(),
            'available_slots': zone.get_available_slots_count(),
            'occupied_slots': zone.get_total_capacity() - zone.get_available_slots_count(),
            'utilization_rate': utilization,
            'pricing_multiplier': zone.pricing_multiplier,
            'number_of_areas': zone.parking_areas.size
        }
    
    def get_all_zones_status(self):
        """
        Get status of all zones
        
        Returns:
            list: Status for all zones
        """
        all_zones = self.zone_manager.get_all_zones()
        zones_status = []
        
        zones_status = []
        
        for zone in all_zones:
            zones_status.append(self.get_zone_status(zone.zone_id))
        
        return zones_status
    
    # ==================== Vehicle Management ====================
    
    def register_vehicle(self, vehicle_id, owner_name, vehicle_type="CAR", preferred_zone_id=None):
        """
        Register a new vehicle
        
        Args:
            vehicle_id: Unique vehicle identifier
            owner_name: Vehicle owner name
            vehicle_type: Type of vehicle (CAR, BIKE, TRUCK)
            preferred_zone_id: Preferred parking zone
        
        Returns:
            dict: Vehicle registration confirmation
        """
        vehicle = self.vehicle_manager.register_vehicle(
            vehicle_id, 
            owner_name, 
            vehicle_type, 
            preferred_zone_id
        )
        
        return {
            'success': True,
            'vehicle': vehicle.to_dict(),
            'message': f'Vehicle {vehicle_id} registered successfully'
        }
    
    def get_vehicle(self, vehicle_id):
        """
        Get vehicle information
        
        Args:
            vehicle_id: Vehicle identifier
        
        Returns:
            Vehicle: Vehicle object
        """
        return self.vehicle_manager.get_vehicle(vehicle_id)
    
    def get_vehicle_history(self, vehicle_id):
        """
        Get parking history for a vehicle
        
        Args:
            vehicle_id: Vehicle identifier
        
        Returns:
            dict: Complete vehicle parking history
        """
        return self.analytics_engine.get_vehicle_parking_history(vehicle_id)
    
    # ==================== Parking Request Lifecycle ====================
    
    def create_parking_request(self, vehicle_id, requested_zone_id):
        """
        Create a new parking request
        
        Args:
            vehicle_id: Vehicle making the request
            requested_zone_id: Desired parking zone
        
        Returns:
            dict: Request creation confirmation
        """
        # Generate unique request ID
        self.request_counter += 1
        request_id = f"REQ-{int(time.time())}-{self.request_counter}"
        
        # Verify vehicle exists
        vehicle = self.vehicle_manager.get_vehicle(vehicle_id)
        if not vehicle:
            raise ValueError(f"Vehicle {vehicle_id} not registered")
        
        # Check for existing active request to prevent duplicates
        if vehicle.current_request_id:
            # Double check if request is actually active (in case of stale ID)
            active_req = self.request_manager.get_request(vehicle.current_request_id)
            if active_req and active_req.state in [RequestState.REQUESTED, RequestState.ALLOCATED, RequestState.OCCUPIED]:
                raise ValueError(f"Vehicle {vehicle_id} already has an active request ({active_req.state.value})")
            else:
                # Stale ID or completed/cancelled state, allowing new request
                vehicle.current_request_id = None
        
        # Verify zone exists
        zone = self.zone_manager.get_zone(requested_zone_id)
        if not zone:
            raise ValueError(f"Zone {requested_zone_id} not found")
        
        # Create request
        request = self.request_manager.create_request(
            vehicle_id=vehicle_id,
            requested_zone_id=requested_zone_id,
            request_id=request_id
        )
        
        # Update vehicle's current request
        vehicle.current_request_id = request_id
        
        return {
            'success': True,
            'request_id': request_id,
            'vehicle_id': vehicle_id,
            'requested_zone_id': requested_zone_id,
            'state': request.state.value,
            'request_time': request.request_time,
            'message': 'Parking request created successfully'
        }
    
    def allocate_parking(self, request_id):
        """
        Allocate parking slot for a request
        
        Args:
            request_id: Request identifier
        
        Returns:
            dict: Allocation result
        """
        request = self.request_manager.get_request(request_id)
        
        if not request:
            raise ValueError(f"Request {request_id} not found")
        
        # Verify request is in correct state
        if request.state != RequestState.REQUESTED:
            raise ValueError(f"Request {request_id} is in state {request.state.value}, cannot allocate")
        
        # Perform allocation
        result = self.allocation_engine.allocate_parking(request)
        
        # Record for potential rollback
        slot = self.zone_manager.find_slot_by_id(result['slot_id'])
        self.rollback_manager.record_allocation(request, slot)
        
        return {
            'success': True,
            'request_id': request_id,
            'allocation': result,
            'message': 'Parking allocated successfully'
        }
    
    def mark_as_occupied(self, request_id):
        """
        Mark allocated parking as occupied
        
        Args:
            request_id: Request identifier
        
        Returns:
            dict: Occupation confirmation
        """
        request = self.request_manager.get_request(request_id)
        
        if not request:
            raise ValueError(f"Request {request_id} not found")
        
        if request.state != RequestState.ALLOCATED:
            raise ValueError(f"Request {request_id} must be in ALLOCATED state")
        
        # Transition to occupied
        request.transition_to(RequestState.OCCUPIED)
        
        return {
            'success': True,
            'request_id': request_id,
            'state': request.state.value,
            'message': 'Parking marked as occupied'
        }
    
    def release_parking(self, request_id):
        """
        Release parking slot (end of parking session)
        
        Args:
            request_id: Request identifier
        
        Returns:
            dict: Release confirmation with billing
        """
        request = self.request_manager.get_request(request_id)
        
        if not request:
            raise ValueError(f"Request {request_id} not found")
        
        if request.state != RequestState.OCCUPIED:
            raise ValueError(f"Request {request_id} must be in OCCUPIED state")
        
        # Transition to released
        request.transition_to(RequestState.RELEASED)
        
        # Release slot
        slot = self.zone_manager.find_slot_by_id(request.allocated_slot_id)
        if slot:
            slot.release()
        
        # Calculate final billing
        duration_seconds = request.calculate_duration()
        duration_hours = duration_seconds / 3600
        total_cost = round(request.total_cost * duration_hours, 2)
        
        # Save final cost to request for consistency
        request.final_cost = total_cost
        
        # Update vehicle
        vehicle = self.vehicle_manager.get_vehicle(request.vehicle_id)
        if vehicle:
            vehicle.current_request_id = None
            try:
                self.vehicle_manager.deduct_funds(request.vehicle_id, total_cost)
            except ValueError:
                # Log error or handle insufficient funds (for now allow negative or just proceed)
                pass # Proceeding even if balance goes negative or if vehicle not found (already checked)
        
        return {
            'success': True,
            'request_id': request_id,
            'duration_seconds': duration_seconds,
            'duration_hours': round(duration_hours, 2),
            'total_cost': total_cost,
            'state': request.state.value,
            'message': 'Parking released successfully'
        }
    
    def cancel_parking_request(self, request_id):
        """
        Cancel a parking request
        
        Args:
            request_id: Request identifier
        
        Returns:
            dict: Cancellation confirmation
        """
        request = self.request_manager.get_request(request_id)
        
        if not request:
            raise ValueError(f"Request {request_id} not found")
        
        # Can only cancel REQUESTED or ALLOCATED requests
        if request.state not in [RequestState.REQUESTED, RequestState.ALLOCATED]:
            raise ValueError(f"Cannot cancel request in state {request.state.value}")
        
        # If allocated, release the slot
        if request.state == RequestState.ALLOCATED and request.allocated_slot_id:
            slot = self.zone_manager.find_slot_by_id(request.allocated_slot_id)
            if slot:
                slot.release()
        
        # Transition to cancelled
        request.transition_to(RequestState.CANCELLED)
        
        # Update vehicle
        vehicle = self.vehicle_manager.get_vehicle(request.vehicle_id)
        if vehicle:
            vehicle.current_request_id = None
        
        return {
            'success': True,
            'request_id': request_id,
            'state': request.state.value,
            'message': 'Parking request cancelled'
        }
    
    def get_request_status(self, request_id):
        """
        Get current status of a request
        
        Args:
            request_id: Request identifier
        
        Returns:
            dict: Request status
        """
        request = self.request_manager.get_request(request_id)
        
        if not request:
            raise ValueError(f"Request {request_id} not found")
        
        return request.to_dict()
    
    # ==================== Rollback Operations ====================
    
    def rollback_last_k_allocations(self, k):
        """
        Rollback last k parking allocations
        
        Args:
            k: Number of operations to rollback
        
        Returns:
            list: IDs of rolled back requests
        """
        return self.rollback_manager.rollback_last_k_operations(k, self)
    
    # ==================== Analytics ====================
    
    def get_average_parking_duration(self):
        """Get average parking duration across all completed trips"""
        return self.analytics_engine.get_average_parking_duration()
    
    def get_zone_utilization_rate(self, zone_id):
        """Get utilization rate for a specific zone"""
        return self.analytics_engine.get_zone_utilization_rate(zone_id)
    
    def get_all_zones_utilization(self):
        """Get utilization for all zones"""
        return self.analytics_engine.get_all_zones_utilization()
    
    def get_cancelled_vs_completed_ratio(self):
        """Get cancellation statistics"""
        return self.analytics_engine.get_cancelled_vs_completed_ratio()
    
    def get_peak_usage_zones(self, top_n=5):
        """Get zones with highest utilization"""
        return self.analytics_engine.get_peak_usage_zones(top_n)
    
    def get_cross_zone_allocation_stats(self):
        """Get cross-zone allocation statistics"""
        return self.analytics_engine.get_cross_zone_allocation_stats()
    
    def get_revenue_statistics(self):
        """Get revenue statistics"""
        return self.analytics_engine.get_revenue_statistics()
    
    def get_hourly_usage_distribution(self):
        """Get hourly usage distribution"""
        return self.analytics_engine.get_hourly_usage_distribution()
    
    def get_system_health_metrics(self):
        """Get overall system health metrics"""
        metrics = self.analytics_engine.get_system_health_metrics()
        metrics['uptime_seconds'] = time.time() - self.system_start_time
        metrics['total_requests_created'] = self.request_counter
        return metrics
    
    def get_comprehensive_dashboard(self):
        """
        Get comprehensive dashboard data
        
        Returns:
            dict: Complete system overview
        """
        return {
            'system_health': self.get_system_health_metrics(),
            'zones_utilization': self.get_all_zones_utilization(),
            'peak_zones': self.get_peak_usage_zones(5),
            'completion_stats': self.get_cancelled_vs_completed_ratio(),
            'cross_zone_stats': self.get_cross_zone_allocation_stats(),
            'revenue': self.get_revenue_statistics(),
            'average_duration_hours': self.get_average_parking_duration() / 3600,
            'timestamp': time.time()
        }