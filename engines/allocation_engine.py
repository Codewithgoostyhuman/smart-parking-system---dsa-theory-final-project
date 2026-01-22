"""
Allocation Engine
Core algorithm for allocating parking slots to requests
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.states import RequestState


class AllocationEngine:
    """
    Engine for allocating parking slots to requests
    
    Allocation Strategy:
    1. Try same zone first (preferred)
    2. If same zone is full, try adjacent zones (cross-zone)
    3. Apply cross-zone penalty to cost
    4. Use first-available slot strategy
    
    Time Complexity: O(n×m) where n = number of zones, m = slots per zone
    Space Complexity: O(1) - no additional storage beyond input
    """
    
    def __init__(self, zone_manager, base_rate_per_hour=5.0):
        """
        Initialize allocation engine
        
        Args:
            zone_manager: ZoneManager instance for accessing zones
            base_rate_per_hour (float): Base parking rate per hour
        """
        self.zone_manager = zone_manager
        self.base_rate_per_hour = base_rate_per_hour
    
    def allocate_parking(self, request):
        """
        Allocate parking slot for a request
        
        Algorithm:
        1. Validate request state (must be REQUESTED)
        2. Get requested zone
        3. Try to find available slot in same zone
        4. If not found, try adjacent zones
        5. Reserve slot and update request
        6. Calculate cost
        
        Args:
            request (ParkingRequest): Parking request to allocate
            
        Returns:
            dict: Allocation result with slot details and cost
            
        Raises:
            ValueError: If request is not in REQUESTED state
            Exception: If no slots available
        """
        # Validate request state
        if request.state != RequestState.REQUESTED:
            raise ValueError(
                f"Cannot allocate parking for request in state {request.state.value}. "
                f"Request must be in REQUESTED state."
            )
        
        # Get requested zone
        requested_zone = self.zone_manager.get_zone(request.requested_zone_id)
        
        if not requested_zone:
            raise Exception(f"Zone {request.requested_zone_id} not found")
        
        # Strategy 1: Try same-zone allocation (preferred)
        slot = self._find_slot_in_zone(requested_zone)
        if slot:
            return self._allocate_slot(request, slot, False, requested_zone)
        
        # Strategy 2: Try cross-zone allocation (adjacent zones)
        adjacent_zone_ids = requested_zone.get_adjacent_zones()
        
        for adj_zone_id in adjacent_zone_ids:
            adj_zone = self.zone_manager.get_zone(adj_zone_id)
            if adj_zone:
                slot = self._find_slot_in_zone(adj_zone)
                if slot:
                    return self._allocate_slot(request, slot, True, adj_zone)
        
        # No slots available
        raise Exception(
            f"No available parking slots in zone {request.requested_zone_id} "
            f"or adjacent zones {adjacent_zone_ids}"
        )
    
    def _find_slot_in_zone(self, zone):
        """
        Find first available slot in zone
        Time Complexity: O(n×m) where n = areas, m = slots per area
        
        Args:
            zone (Zone): Zone to search
            
        Returns:
            ParkingSlot: First available slot or None
        """
        return zone.find_available_slot()
    
    def _allocate_slot(self, request, slot, is_cross_zone, zone):
        """
        Allocate slot to request and calculate cost
        
        Args:
            request (ParkingRequest): Request to allocate
            slot (ParkingSlot): Slot to allocate
            is_cross_zone (bool): Whether this is cross-zone allocation
            zone (Zone): Zone where slot is located
            
        Returns:
            dict: Allocation result
        """
        # Reserve the slot
        slot.reserve(request.vehicle_id)
        
        # Update request
        request.allocate_slot(slot.slot_id, slot.zone_id, is_cross_zone)
        request.transition_to(RequestState.ALLOCATED)
        
        # Calculate cost per hour
        cost_per_hour = self._calculate_cost_per_hour(zone, is_cross_zone)
        request.set_cost(cost_per_hour)
        
        return {
            'success': True,
            'request_id': request.request_id,
            'slot_id': slot.slot_id,
            'zone_id': slot.zone_id,
            'area_id': slot.area_id,
            'is_cross_zone': is_cross_zone,
            'requested_zone': request.requested_zone_id,
            'allocated_zone': slot.zone_id,
            'cost_per_hour': cost_per_hour,
            'message': self._get_allocation_message(is_cross_zone, request.requested_zone_id, slot.zone_id)
        }
    
    def _calculate_cost_per_hour(self, zone, is_cross_zone):
        """
        Calculate parking cost per hour
        
        Formula:
        - Base rate × Zone pricing multiplier
        - If cross-zone: × Cross-zone penalty (default 1.5)
        
        Args:
            zone (Zone): Zone where parking is allocated
            is_cross_zone (bool): Whether cross-zone allocation
            
        Returns:
            float: Cost per hour
        """
        cost = self.base_rate_per_hour * zone.pricing_multiplier
        
        if is_cross_zone:
            cost *= zone.cross_zone_penalty
        
        return round(cost, 2)
    
    def _get_allocation_message(self, is_cross_zone, requested_zone, allocated_zone):
        """
        Generate allocation message
        
        Args:
            is_cross_zone (bool): Whether cross-zone
            requested_zone (str): Requested zone ID
            allocated_zone (str): Allocated zone ID
            
        Returns:
            str: Human-readable message
        """
        if is_cross_zone:
            return (f"Allocated in zone {allocated_zone} (cross-zone from {requested_zone}). "
                   f"Cross-zone penalty applied.")
        else:
            return f"Allocated in requested zone {requested_zone}"
    
    def get_allocation_statistics(self):
        """
        Get statistics about allocation performance
        
        Returns:
            dict: Allocation statistics
        """
        total_zones = self.zone_manager.get_zone_count()
        zones = self.zone_manager.get_all_zones()
        
        total_capacity = 0
        total_available = 0
        
        for zone in zones:
            total_capacity += zone.get_total_capacity()
            total_available += zone.get_available_slots_count()
        
        total_occupied = total_capacity - total_available
        
        return {
            'total_zones': total_zones,
            'total_capacity': total_capacity,
            'total_available': total_available,
            'total_occupied': total_occupied,
            'overall_utilization': (total_occupied / total_capacity * 100) if total_capacity > 0 else 0,
            'base_rate_per_hour': self.base_rate_per_hour
        }