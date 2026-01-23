import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from custom_ds.dynamicArray import DynamicArray
from models.parking_slot import ParkingSlot


class ParkingArea:
    """
    Parking area containing multiple slots
    
    Attributes:
        area_id (str): Unique identifier for the area
        zone_id (str): Zone where area is located
        capacity (int): Total number of slots in area
        slots (DynamicArray): Array of parking slots
    """
    
    def __init__(self, area_id, zone_id, capacity):
        """
        Initialize parking area
        
        Args:
            area_id (str): Unique area identifier
            zone_id (str): Zone identifier
            capacity (int): Number of slots to create
        """
        self.area_id = area_id
        self.zone_id = zone_id
        self.capacity = capacity
        self.slots = DynamicArray(capacity)
        self._initialize_slots()
    
    def _initialize_slots(self):
        """
        Initialize all parking slots in the area
        Time Complexity: O(n) where n is capacity
        """
        for i in range(self.capacity):
            slot_id = f"{self.zone_id}-{self.area_id}-{i+1:03d}"
            slot = ParkingSlot(slot_id, self.zone_id, self.area_id)
            self.slots.append(slot)
    
    def get_available_slots(self):
        """
        Get list of all available slots
        Time Complexity: O(n) where n is number of slots
        
        Returns:
            list: List of available ParkingSlot objects
        """
        available = []
        for i in range(self.slots.size):
            slot = self.slots.get(i)
            if slot.is_available:
                available.append(slot)
        return available
    
    def get_occupied_slots(self):
        """
        Get list of all occupied slots
        Time Complexity: O(n) where n is number of slots
        
        Returns:
            list: List of occupied ParkingSlot objects
        """
        occupied = []
        for i in range(self.slots.size):
            slot = self.slots.get(i)
            if not slot.is_available:
                occupied.append(slot)
        return occupied
    
    def find_slot_by_id(self, slot_id):
        """
        Find slot by ID
        Time Complexity: O(n) where n is number of slots
        
        Args:
            slot_id (str): Slot identifier to find
            
        Returns:
            ParkingSlot: Slot object if found, None otherwise
        """
        for i in range(self.slots.size):
            slot = self.slots.get(i)
            if slot.slot_id == slot_id:
                return slot
        return None
    
    def find_available_slot(self):
        """
        Find first available slot
        Time Complexity: O(n) where n is number of slots
        
        Returns:
            ParkingSlot: First available slot or None
        """
        for i in range(self.slots.size):
            slot = self.slots.get(i)
            if slot.is_available:
                return slot
        return None
    
    def get_utilization_rate(self):
        """
        Calculate utilization rate (percentage of occupied slots)
        Time Complexity: O(n) where n is number of slots
        
        Returns:
            float: Utilization rate as percentage (0-100)
        """
        if self.capacity == 0:
            return 0.0
        
        occupied_count = 0
        for i in range(self.slots.size):
            slot = self.slots.get(i)
            if not slot.is_available:
                occupied_count += 1
        
        return (occupied_count / self.capacity) * 100
    
    def get_statistics(self):
        """
        Get area statistics
        
        Returns:
            dict: Statistics including capacity, available, occupied, utilization
        """
        available_count = len(self.get_available_slots())
        occupied_count = len(self.get_occupied_slots())
        
        return {
            'area_id': self.area_id,
            'zone_id': self.zone_id,
            'total_capacity': self.capacity,
            'available_slots': available_count,
            'occupied_slots': occupied_count,
            'utilization_rate': self.get_utilization_rate()
        }
    
    def to_dict(self):
        """
        Convert area to dictionary representation
        
        Returns:
            dict: Dictionary representation of area
        """
        return {
            'area_id': self.area_id,
            'zone_id': self.zone_id,
            'capacity': self.capacity,
            'available_slots': len(self.get_available_slots()),
            'occupied_slots': len(self.get_occupied_slots()),
            'utilization_rate': self.get_utilization_rate()
        }
    
    def __str__(self):
        """String representation"""
        stats = self.get_statistics()
        return (f"ParkingArea({self.area_id}, "
                f"Available: {stats['available_slots']}/{self.capacity}, "
                f"Utilization: {stats['utilization_rate']:.1f}%)")
    
    def __repr__(self):
        """String representation"""
        return self.__str__()