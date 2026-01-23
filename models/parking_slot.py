import time


class ParkingSlot:
    """
    Individual parking slot
    
    Attributes:
        slot_id (str): Unique identifier for the slot
        zone_id (str): Zone where slot is located
        area_id (str): Parking area where slot is located
        is_available (bool): Availability status
        current_vehicle_id (str): ID of vehicle currently parked (if any)
        reservation_time (float): Timestamp when slot was reserved
    """
    
    def __init__(self, slot_id, zone_id, area_id):
        """
        Initialize parking slot
        
        Args:
            slot_id (str): Unique slot identifier
            zone_id (str): Zone identifier
            area_id (str): Area identifier
        """
        self.slot_id = slot_id
        self.zone_id = zone_id
        self.area_id = area_id
        self.is_available = True
        self.current_vehicle_id = None
        self.reservation_time = None
    
    def reserve(self, vehicle_id, timestamp=None):
        """
        Reserve slot for a vehicle
        
        Args:
            vehicle_id (str): Vehicle identifier
            timestamp (float, optional): Reservation timestamp. Defaults to current time.
            
        Raises:
            Exception: If slot is not available
        """
        if not self.is_available:
            raise Exception(
                f"Slot {self.slot_id} is not available. "
                f"Currently occupied by vehicle {self.current_vehicle_id}"
            )
        
        self.is_available = False
        self.current_vehicle_id = vehicle_id
        self.reservation_time = timestamp if timestamp is not None else time.time()
    
    def release(self):
        """
        Release slot (make it available again)
        
        Returns:
            dict: Information about the released slot
        """
        if self.is_available:
            raise Exception(f"Slot {self.slot_id} is already available")
        
        released_vehicle = self.current_vehicle_id
        duration = time.time() - self.reservation_time if self.reservation_time else 0
        
        self.is_available = True
        self.current_vehicle_id = None
        self.reservation_time = None
        
        return {
            'slot_id': self.slot_id,
            'vehicle_id': released_vehicle,
            'duration': duration
        }
    
    def get_status(self):
        """
        Get current status of slot
        
        Returns:
            dict: Slot status information
        """
        return {
            'slot_id': self.slot_id,
            'zone_id': self.zone_id,
            'area_id': self.area_id,
            'is_available': self.is_available,
            'current_vehicle_id': self.current_vehicle_id,
            'reservation_time': self.reservation_time
        }
    
    def to_dict(self):
        """
        Convert slot to dictionary representation
        
        Returns:
            dict: Dictionary representation of slot
        """
        return {
            'slot_id': self.slot_id,
            'zone_id': self.zone_id,
            'area_id': self.area_id,
            'is_available': self.is_available,
            'current_vehicle_id': self.current_vehicle_id,
            'reservation_time': self.reservation_time
        }
    
    def __str__(self):
        """String representation"""
        status = "Available" if self.is_available else f"Occupied by {self.current_vehicle_id}"
        return f"Slot({self.slot_id}, {status})"
    
    def __repr__(self):
        """String representation"""
        return self.__str__()