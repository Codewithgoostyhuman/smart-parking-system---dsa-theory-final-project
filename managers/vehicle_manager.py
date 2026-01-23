import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from custom_ds.dynamicArray import DynamicArray
from models.vehicle import Vehicle


class VehicleManager:
    """
    Manages all registered vehicles
    
    Responsibilities:
    - Register new vehicles
    - Store and retrieve vehicle information
    - Track vehicle parking status
    - Provide vehicle statistics
    """
    
    def __init__(self):
        """Initialize vehicle manager"""
        self.vehicles = DynamicArray()
        self.vehicles = DynamicArray()
    
    def register_vehicle(self, vehicle_id, owner_name, vehicle_type="CAR", preferred_zone_id=None):
        """
        Register a new vehicle
        
        Args:
            vehicle_id (str): Unique vehicle identifier
            owner_name (str): Owner's name
            vehicle_type (str): Type of vehicle (default: CAR)
            preferred_zone_id (str, optional): Preferred parking zone
            
        Returns:
            Vehicle: Created vehicle
            
        Raises:
            ValueError: If vehicle with ID already exists
        """
        # Check collision (linear search)
        if self.get_vehicle(vehicle_id):
            raise ValueError(f"Vehicle with ID {vehicle_id} already exists")
        
        vehicle = Vehicle(vehicle_id, owner_name, vehicle_type)
        
        if preferred_zone_id:
            vehicle.set_preferred_zone(preferred_zone_id)
        
        self.vehicles.append(vehicle)
        
        return vehicle
    
    def get_vehicle(self, vehicle_id):
        """
        Get vehicle by ID
        Time Complexity: O(1) using index
        
        Args:
            vehicle_id (str): Vehicle identifier
            
        Returns:
            Vehicle: Vehicle object or None if not found
        """
        # Linear Search implementation (DSA Requirement: No Hash Maps)
        for i in range(self.vehicles.size):
            vehicle = self.vehicles.get(i)
            if vehicle.vehicle_id == vehicle_id:
                return vehicle
        return None
    
    def update_vehicle_preferred_zone(self, vehicle_id, zone_id):
        """
        Update vehicle's preferred zone
        
        Args:
            vehicle_id (str): Vehicle identifier
            zone_id (str): New preferred zone identifier
            
        Raises:
            ValueError: If vehicle not found
        """
        vehicle = self.get_vehicle(vehicle_id)
        if not vehicle:
            raise ValueError(f"Vehicle {vehicle_id} not found")
        
        vehicle.set_preferred_zone(zone_id)

    def add_funds(self, vehicle_id, amount):
        """
        Add funds to vehicle balance
        
        Args:
            vehicle_id (str): Vehicle identifier
            amount (float): Amount to add
            
        Raises:
            ValueError: If vehicle not found or amount invalid
        """
        if amount <= 0:
            raise ValueError("Amount must be positive")
            
        vehicle = self.get_vehicle(vehicle_id)
        if not vehicle:
            raise ValueError(f"Vehicle {vehicle_id} not found")
        
        vehicle.balance += amount
        return vehicle.balance

    def deduct_funds(self, vehicle_id, amount):
        """
        Deduct funds from vehicle balance
        
        Args:
            vehicle_id (str): Vehicle identifier
            amount (float): Amount to deduct
            
        Raises:
            ValueError: If vehicle not found
        """
        if amount < 0:
            raise ValueError("Amount must be non-negative")
            
        vehicle = self.get_vehicle(vehicle_id)
        if not vehicle:
            raise ValueError(f"Vehicle {vehicle_id} not found")
        
        vehicle.balance -= amount
        return vehicle.balance
    
    def get_vehicles_by_type(self, vehicle_type):
        """
        Get all vehicles of a specific type
        Time Complexity: O(n) where n = total vehicles
        
        Args:
            vehicle_type (str): Vehicle type to filter by
            
        Returns:
            list: List of Vehicle objects
        """
        result = []
        for i in range(self.vehicles.size):
            vehicle = self.vehicles.get(i)
            if vehicle.vehicle_type == vehicle_type.upper():
                result.append(vehicle)
        return result
    
    def get_vehicles_with_active_requests(self):
        """
        Get all vehicles with active parking requests
        
        Returns:
            list: List of Vehicle objects with active requests
        """
        result = []
        for i in range(self.vehicles.size):
            vehicle = self.vehicles.get(i)
            if vehicle.has_active_request():
                result.append(vehicle)
        return result
    
    def get_all_vehicles(self):
        """
        Get all vehicles
        
        Returns:
            list: List of all Vehicle objects
        """
        return self.vehicles.to_list()
    
    def get_vehicle_count(self):
        """
        Get total number of registered vehicles
        
        Returns:
            int: Number of vehicles
        """
        return self.vehicles.size
    
    def get_statistics(self):
        """
        Get vehicle statistics
        
        Returns:
            dict: Statistics about registered vehicles
        """
        total = self.vehicles.size
        
        # Count by type
        type_counts = {}
        active_requests = 0
        with_preferred_zone = 0
        
        for i in range(self.vehicles.size):
            vehicle = self.vehicles.get(i)
            
            # Count by type
            if vehicle.vehicle_type in type_counts:
                type_counts[vehicle.vehicle_type] += 1
            else:
                type_counts[vehicle.vehicle_type] = 1
            
            # Count active requests
            if vehicle.has_active_request():
                active_requests += 1
            
            # Count with preferred zone
            if vehicle.preferred_zone_id:
                with_preferred_zone += 1
        
        return {
            'total_vehicles': total,
            'vehicles_by_type': type_counts,
            'vehicles_with_active_requests': active_requests,
            'vehicles_with_preferred_zone': with_preferred_zone
        }
    
    def clear_all(self):
        """Clear all vehicles (for testing)"""
        self.vehicles.clear()