import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from custom_ds.dynamicArray import DynamicArray
from models.zone import Zone
from models.parking_area import ParkingArea


class ZoneManager:
    """
    Manages all parking zones in the system
    
    Responsibilities:
    - Create and store zones
    - Manage zone relationships (adjacency)
    - Find slots across zones
    - Provide zone statistics
    
    Time Complexity:
    - Add zone: O(1) amortized
    - Get zone: O(n) where n = number of zones
    - Find slot: O(n×m) where n = zones, m = slots per zone
    """
    
    def __init__(self):
        """Initialize zone manager"""
        self.zones = DynamicArray()
        self.zones = DynamicArray()
    
    def add_zone(self, zone_id, zone_name, pricing_multiplier=1.0):
        """
        Add a new zone
        
        Args:
            zone_id (str): Unique zone identifier
            zone_name (str): Zone name
            pricing_multiplier (float): Pricing multiplier for zone
            
        Returns:
            Zone: Created zone
            
        Raises:
            ValueError: If zone with ID already exists
        """
        # Check if zone ID already exists (linear search)
        if self.get_zone(zone_id):
            raise ValueError(f"Zone with ID {zone_id} already exists")
        
        zone = Zone(zone_id, zone_name, pricing_multiplier)
        self.zones.append(zone)
        
        return zone
    
    def get_zone(self, zone_id):
        """
        Get zone by ID
        Time Complexity: O(1) using index
        
        Args:
            zone_id (str): Zone identifier
            
        Returns:
            Zone: Zone object or None if not found
        """
        # Linear Search implementation (DSA Requirement: No Hash Maps)
        for i in range(self.zones.size):
            zone = self.zones.get(i)
            if zone.zone_id == zone_id:
                return zone
        return None
    
    def add_parking_area_to_zone(self, zone_id, area_id, capacity):
        """
        Add parking area to a zone
        
        Args:
            zone_id (str): Zone identifier
            area_id (str): Area identifier
            capacity (int): Number of slots in area
            
        Returns:
            ParkingArea: Created parking area
            
        Raises:
            ValueError: If zone not found
        """
        zone = self.get_zone(zone_id)
        if not zone:
            raise ValueError(f"Zone {zone_id} not found")
        
        area = ParkingArea(area_id, zone_id, capacity)
        zone.add_parking_area(area)
        
        return area
    
    def set_zone_adjacency(self, zone_id, adjacent_zone_ids):
        """
        Set adjacent zones for a zone
        
        Args:
            zone_id (str): Zone identifier
            adjacent_zone_ids (list): List of adjacent zone IDs
            
        Raises:
            ValueError: If zone not found
        """
        zone = self.get_zone(zone_id)
        if not zone:
            raise ValueError(f"Zone {zone_id} not found")
        
        for adj_zone_id in adjacent_zone_ids:
            zone.add_adjacent_zone(adj_zone_id)
    
    def find_slot_by_id(self, slot_id):
        """
        Find slot by ID across all zones
        Time Complexity: O(n x m x p) where n = zones, m = areas, p = slots
        
        Args:
            slot_id (str): Slot identifier
            
        Returns:
            ParkingSlot: Slot object or None if not found
        """
        for i in range(self.zones.size):
            zone = self.zones.get(i)
            slot = zone.find_slot_by_id(slot_id)
            if slot:
                return slot
        return None
    
    def get_all_zones(self):
        """
        Get all zones
        
        Returns:
            list: List of all Zone objects
        """
        return self.zones.to_list()
    
    def get_zone_count(self):
        """
        Get total number of zones
        
        Returns:
            int: Number of zones
        """
        return self.zones.size
    
    def get_total_capacity(self):
        """
        Get total capacity across all zones
        
        Returns:
            int: Total capacity
        """
        total = 0
        for i in range(self.zones.size):
            zone = self.zones.get(i)
            total += zone.get_total_capacity()
        return total
    
    def get_total_available_slots(self):
        """
        Get total available slots across all zones
        
        Returns:
            int: Number of available slots
        """
        total = 0
        for i in range(self.zones.size):
            zone = self.zones.get(i)
            total += zone.get_available_slots_count()
        return total
    
    def get_system_statistics(self):
        """
        Get comprehensive system statistics
        
        Returns:
            dict: System-wide statistics
        """
        total_capacity = self.get_total_capacity()
        total_available = self.get_total_available_slots()
        total_occupied = total_capacity - total_available
        
        zone_stats = []
        for i in range(self.zones.size):
            zone = self.zones.get(i)
            zone_stats.append(zone.get_statistics())
        
        return {
            'total_zones': self.zones.size,
            'total_capacity': total_capacity,
            'total_available': total_available,
            'total_occupied': total_occupied,
            'overall_utilization': (total_occupied / total_capacity * 100) if total_capacity > 0 else 0,
            'zones': zone_stats
        }
    
    def clear_all(self):
        """Clear all zones (for testing)"""
        self.zones.clear()