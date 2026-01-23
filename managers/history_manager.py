import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from custom_ds.dynamicArray import DynamicArray
from models.states import RequestState


class HistoryManager:
    """
    Manages historical parking data for analytics
    
    Responsibilities:
    - Track all parking events
    - Provide historical data for analytics
    - Support queries on historical data
    """
    
    def __init__(self, request_manager):
        """
        Initialize history manager
        
        Args:
            request_manager: RequestManager instance
        """
        self.request_manager = request_manager
    
    def get_completed_requests(self):
        """
        Get all completed (released) parking requests
        
        Returns:
            list: List of ParkingRequest objects in RELEASED state
        """
        return self.request_manager.get_requests_by_state(RequestState.RELEASED)
    
    def get_cancelled_requests(self):
        """
        Get all cancelled parking requests
        
        Returns:
            list: List of ParkingRequest objects in CANCELLED state
        """
        return self.request_manager.get_requests_by_state(RequestState.CANCELLED)
    
    def get_all_requests(self):
        """
        Get all parking requests
        
        Returns:
            list: List of all ParkingRequest objects
        """
        return self.request_manager.get_all_requests()
    
    def get_requests_by_zone(self, zone_id):
        """
        Get all requests for a specific zone (requested or allocated)
        
        Args:
            zone_id (str): Zone identifier
            
        Returns:
            list: List of ParkingRequest objects
        """
        all_requests = self.get_all_requests()
        result = []
        
        for request in all_requests:
            if (request.requested_zone_id == zone_id or 
                request.allocated_zone_id == zone_id):
                result.append(request)
        
        return result
    
    def get_vehicle_parking_history(self, vehicle_id):
        """
        Get complete parking history for a vehicle
        
        Args:
            vehicle_id (str): Vehicle identifier
            
        Returns:
            list: List of ParkingRequest objects for the vehicle
        """
        return self.request_manager.get_requests_by_vehicle(vehicle_id)
    
    def get_cross_zone_allocations(self):
        """
        Get all requests that were allocated cross-zone
        
        Returns:
            list: List of cross-zone ParkingRequest objects
        """
        all_requests = self.get_all_requests()
        result = []
        
        for request in all_requests:
            if request.is_cross_zone:
                result.append(request)
        
        return result
    
    def export_history(self):
        """
        Export complete parking history
        
        Returns:
            list: List of dictionaries representing all requests
        """
        all_requests = self.get_all_requests()
        history = []
        
        for request in all_requests:
            history.append(request.get_lifecycle_summary())
        
        return history