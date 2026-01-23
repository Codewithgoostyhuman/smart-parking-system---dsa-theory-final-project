import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from custom_ds.dynamicArray import DynamicArray
from custom_ds.linkedList import LinkedList
from models.parking_area import ParkingArea


class Zone:
    """
    City zone containing multiple parking areas
    
    Attributes:
        zone_id (str): Unique identifier for the zone
        zone_name (str): Human-readable zone name
        pricing_multiplier (float): Pricing multiplier for this zone
        parking_areas (DynamicArray): Array of parking areas
        adjacent_zones (LinkedList): List of adjacent zone IDs
        cross_zone_penalty (float): Penalty multiplier for cross-zone allocation
    """
    
    def __init__(self, zone_id, zone_name, pricing_multiplier=1.0):
        """
        Initialize zone
        
        Args:
            zone_id (str): Unique zone identifier
            zone_name (str): Zone name
            pricing_multiplier (float): Pricing multiplier (default 1.0)
        """
        self.zone_id = zone_id
        self.zone_name = zone_name
        self.pricing_multiplier = pricing_multiplier
        self.parking_areas = DynamicArray()
        self.adjacent_zones = LinkedList()
        self.cross_zone_penalty = 1.5  # 50% extra cost for cross-zone parking
    
    def add_parking_area(self, area):
        """
        Add parking area to zone
        Time Complexity: O(1) amortized
        
        Args:
            area (ParkingArea): Parking area to add
        """
        if not isinstance(area, ParkingArea):
            raise TypeError("area must be a ParkingArea instance")
        
        if area.zone_id != self.zone_id:
            raise ValueError(
                f"Area zone_id ({area.zone_id}) does not match zone zone_id ({self.zone_id})"
            )
        
        self.parking_areas.append(area)
    
    def add_adjacent_zone(self, zone_id):
        """
        Add adjacent zone ID
        Time Complexity: O(1)
        
        Args:
            zone_id (str): ID of adjacent zone
        """
        # Check if already exists to avoid duplicates
        if not self.adjacent_zones.contains(zone_id):
            self.adjacent_zones.append(zone_id)
    
    def remove_adjacent_zone(self, zone_id):
        """
        Remove adjacent zone ID
        Time Complexity: O(n) where n is number of adjacent zones
        
        Args:
            zone_id (str): ID of adjacent zone to remove
            
        Returns:
            bool: True if removed, False if not found
        """
        return self.adjacent_zones.remove(zone_id)
    
    def get_adjacent_zones(self):
        """
        Get list of adjacent zone IDs
        Time Complexity: O(n) where n is number of adjacent zones
        
        Returns:
            list: List of adjacent zone IDs
        """
        return self.adjacent_zones.to_list()
    
    def get_total_capacity(self):
        """
        Get total capacity across all areas
        Time Complexity: O(n) where n is number of areas
        
        Returns:
            int: Total capacity
        """
        total = 0
        for i in range(self.parking_areas.size):
            area = self.parking_areas.get(i)
            total += area.capacity
        return total
    
    def get_available_slots_count(self):
        """
        Get count of available slots across all areas
        Time Complexity: O(n*m) where n is areas, m is slots per area
        
        Returns:
            int: Number of available slots
        """
        count = 0
        for i in range(self.parking_areas.size):
            area = self.parking_areas.get(i)
            count += len(area.get_available_slots())
        return count
    
    def get_occupied_slots_count(self):
        """
        Get count of occupied slots across all areas
        Time Complexity: O(n*m) where n is areas, m is slots per area
        
        Returns:
            int: Number of occupied slots
        """
        count = 0
        for i in range(self.parking_areas.size):
            area = self.parking_areas.get(i)
            count += len(area.get_occupied_slots())
        return count
    
    def find_available_slot(self):
        """
        Find first available slot in any area
        Time Complexity: O(n*m) where n is areas, m is slots per area (worst case)
        
        Returns:
            ParkingSlot: First available slot or None
        """
        for i in range(self.parking_areas.size):
            area = self.parking_areas.get(i)
            slot = area.find_available_slot()
            if slot:
                return slot
        return None
    
    def find_slot_by_id(self, slot_id):
        """
        Find slot by ID across all areas
        Time Complexity: O(n*m) where n is areas, m is slots per area (worst case)
        
        Args:
            slot_id (str): Slot identifier
            
        Returns:
            ParkingSlot: Slot if found, None otherwise
        """
        for i in range(self.parking_areas.size):
            area = self.parking_areas.get(i)
            slot = area.find_slot_by_id(slot_id)
            if slot:
                return slot
        return None
    
    def get_utilization_rate(self):
        """
        Calculate overall zone utilization rate
        Time Complexity: O(n*m) where n is areas, m is slots per area
        
        Returns:
            float: Utilization rate as percentage (0-100)
        """
        total_capacity = self.get_total_capacity()
        if total_capacity == 0:
            return 0.0
        
        occupied = self.get_occupied_slots_count()
        return (occupied / total_capacity) * 100
    
    def get_statistics(self):
        """
        Get comprehensive zone statistics
        
        Returns:
            dict: Statistics including capacity, availability, utilization
        """
        return {
            'zone_id': self.zone_id,
            'zone_name': self.zone_name,
            'total_capacity': self.get_total_capacity(),
            'available_slots': self.get_available_slots_count(),
            'occupied_slots': self.get_occupied_slots_count(),
            'utilization_rate': self.get_utilization_rate(),
            'pricing_multiplier': self.pricing_multiplier,
            'number_of_areas': self.parking_areas.size,
            'adjacent_zones': self.get_adjacent_zones()
        }
    
    def to_dict(self):
        """
        Convert zone to dictionary representation
        
        Returns:
            dict: Dictionary representation of zone
        """
        return {
            'zone_id': self.zone_id,
            'zone_name': self.zone_name,
            'pricing_multiplier': self.pricing_multiplier,
            'total_capacity': self.get_total_capacity(),
            'available_slots': self.get_available_slots_count(),
            'occupied_slots': self.get_occupied_slots_count(),
            'utilization_rate': self.get_utilization_rate(),
            'adjacent_zones': self.get_adjacent_zones()
        }
    
    def __str__(self):
        """String representation"""
        stats = self.get_statistics()
        return (f"Zone({self.zone_id}: {self.zone_name}, "
                f"Capacity: {stats['total_capacity']}, "
                f"Available: {stats['available_slots']}, "
                f"Utilization: {stats['utilization_rate']:.1f}%)")
    
    def __repr__(self):
        """String representation"""
        return self.__str__()