import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from custom_ds.dynamicArray import DynamicArray
from models.parking_request import ParkingRequest
from models.states import RequestState


class RequestManager:
    """
    Manages all parking requests
    
    Responsibilities:
    - Create and store requests
    - Track request lifecycle
    - Query requests by various criteria
    - Provide request statistics
    """
    
    def __init__(self):
        """Initialize request manager"""
        self.requests = DynamicArray()
        self.requests = DynamicArray()
        self._next_request_id = 1
    
    def create_request(self, vehicle_id, requested_zone_id, request_id=None):
        """
        Create a new parking request
        
        Args:
            vehicle_id (str): Vehicle identifier
            requested_zone_id (str): Requested zone identifier
            request_id (str, optional): Custom request ID. If None, one will be generated.
            
        Returns:
            ParkingRequest: Created request
        """
        if request_id is None:
            request_id = f"REQ{self._next_request_id:06d}"
            self._next_request_id += 1
        
        request = ParkingRequest(request_id, vehicle_id, requested_zone_id)
        self.requests.append(request)
        
        return request
    
    def get_request(self, request_id):
        """
        Get request by ID
        Time Complexity: O(1) using index
        
        Args:
            request_id (str): Request identifier
            
        Returns:
            ParkingRequest: Request object or None if not found
        """
        # Linear Search implementation (DSA Requirement: No Hash Maps)
        for i in range(self.requests.size):
            request = self.requests.get(i)
            if request.request_id == request_id:
                return request
        return None
    
    def get_requests_by_vehicle(self, vehicle_id):
        """
        Get all requests for a specific vehicle
        Time Complexity: O(n) where n = total requests
        
        Args:
            vehicle_id (str): Vehicle identifier
            
        Returns:
            list: List of ParkingRequest objects
        """
        result = []
        for i in range(self.requests.size):
            request = self.requests.get(i)
            if request.vehicle_id == vehicle_id:
                result.append(request)
        return result
    
    def get_requests_by_state(self, state):
        """
        Get all requests in a specific state
        Time Complexity: O(n) where n = total requests
        
        Args:
            state (RequestState): State to filter by
            
        Returns:
            list: List of ParkingRequest objects
        """
        result = []
        for i in range(self.requests.size):
            request = self.requests.get(i)
            if request.state == state:
                result.append(request)
        return result
    
    def get_active_request_for_vehicle(self, vehicle_id):
        """
        Get active (non-terminal) request for vehicle
        
        Args:
            vehicle_id (str): Vehicle identifier
            
        Returns:
            ParkingRequest: Active request or None
        """
        vehicle_requests = self.get_requests_by_vehicle(vehicle_id)
        
        for request in vehicle_requests:
            if request.state in [RequestState.REQUESTED, RequestState.ALLOCATED, RequestState.OCCUPIED]:
                return request
        
        return None
    
    def get_all_requests(self):
        """
        Get all requests
        
        Returns:
            list: List of all ParkingRequest objects
        """
        return self.requests.to_list()
    
    def get_request_count(self):
        """
        Get total number of requests
        
        Returns:
            int: Number of requests
        """
        return self.requests.size
    
    def get_statistics(self):
        """
        Get request statistics
        
        Returns:
            dict: Statistics about requests
        """
        total = self.requests.size
        
        # Count by state
        requested_count = 0
        allocated_count = 0
        occupied_count = 0
        released_count = 0
        cancelled_count = 0
        
        # Count cross-zone
        cross_zone_count = 0
        
        for i in range(self.requests.size):
            request = self.requests.get(i)
            
            if request.state == RequestState.REQUESTED:
                requested_count += 1
            elif request.state == RequestState.ALLOCATED:
                allocated_count += 1
            elif request.state == RequestState.OCCUPIED:
                occupied_count += 1
            elif request.state == RequestState.RELEASED:
                released_count += 1
            elif request.state == RequestState.CANCELLED:
                cancelled_count += 1
            
            if request.is_cross_zone:
                cross_zone_count += 1
        
        return {
            'total_requests': total,
            'requested': requested_count,
            'allocated': allocated_count,
            'occupied': occupied_count,
            'released': released_count,
            'cancelled': cancelled_count,
            'cross_zone_allocations': cross_zone_count,
            'completion_rate': (released_count / total * 100) if total > 0 else 0,
            'cancellation_rate': (cancelled_count / total * 100) if total > 0 else 0
        }
    
    def clear_all(self):
        """Clear all requests (for testing)"""
        self.requests.clear()
        self._next_request_id = 1