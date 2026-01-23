class Vehicle:
    """
    Vehicle registered in the parking system
    
    Attributes:
        vehicle_id (str): Unique identifier for the vehicle
        owner_name (str): Name of vehicle owner
        vehicle_type (str): Type of vehicle (CAR, MOTORCYCLE, TRUCK, etc.)
        preferred_zone_id (str): Preferred parking zone
        current_request_id (str): ID of current active parking request
    """
    
    def __init__(self, vehicle_id, owner_name, vehicle_type="CAR"):
        """
        Initialize vehicle
        
        Args:
            vehicle_id (str): Unique vehicle identifier
            owner_name (str): Owner's name
            vehicle_type (str): Type of vehicle (default: CAR)
        """
        self.vehicle_id = vehicle_id
        self.owner_name = owner_name
        self.vehicle_type = vehicle_type.upper()
        self.preferred_zone_id = None
        self.current_request_id = None
        self.balance = 0.0
    
    def set_preferred_zone(self, zone_id):
        """
        Set preferred parking zone
        
        Args:
            zone_id (str): Zone identifier
        """
        self.preferred_zone_id = zone_id
    
    def assign_request(self, request_id):
        """
        Assign active parking request to vehicle
        
        Args:
            request_id (str): Request identifier
            
        Raises:
            Exception: If vehicle already has an active request
        """
        if self.current_request_id:
            raise Exception(
                f"Vehicle {self.vehicle_id} already has active request {self.current_request_id}"
            )
        self.current_request_id = request_id
    
    def clear_request(self):
        """Clear current parking request"""
        self.current_request_id = None
    
    def has_active_request(self):
        """
        Check if vehicle has active parking request
        
        Returns:
            bool: True if has active request, False otherwise
        """
        return self.current_request_id is not None
    
    def to_dict(self):
        """
        Convert vehicle to dictionary representation
        
        Returns:
            dict: Dictionary representation of vehicle
        """
        return {
            'vehicle_id': self.vehicle_id,
            'owner_name': self.owner_name,
            'vehicle_type': self.vehicle_type,
            'preferred_zone_id': self.preferred_zone_id,
            'current_request_id': self.current_request_id,
            'balance': self.balance
        }
    
    def __str__(self):
        """String representation"""
        return f"Vehicle({self.vehicle_id}, Owner: {self.owner_name}, Type: {self.vehicle_type})"
    
    def __repr__(self):
        """String representation"""
        return self.__str__()