import time
from .states import RequestState, StateTransition


class ParkingRequest:
    """
    Parking request with state machine lifecycle
    
    Attributes:
        request_id (str): Unique identifier for the request
        vehicle_id (str): Vehicle making the request
        requested_zone_id (str): Zone requested for parking
        allocated_zone_id (str): Zone where parking was allocated
        allocated_slot_id (str): Slot that was allocated
        state (RequestState): Current state of the request
        request_time (float): Timestamp when request was created
        allocation_time (float): Timestamp when slot was allocated
        occupation_time (float): Timestamp when vehicle occupied slot
        release_time (float): Timestamp when parking was released
        cancellation_time (float): Timestamp when request was cancelled
        is_cross_zone (bool): Whether allocation was in different zone
        total_cost (float): Total cost of parking
    """
    
    def __init__(self, request_id, vehicle_id, requested_zone_id):
        """
        Initialize parking request
        
        Args:
            request_id (str): Unique request identifier
            vehicle_id (str): Vehicle identifier
            requested_zone_id (str): Requested zone identifier
        """
        self.request_id = request_id
        self.vehicle_id = vehicle_id
        self.requested_zone_id = requested_zone_id
        
        # Allocation details
        self.allocated_zone_id = None
        self.allocated_slot_id = None
        
        # State management
        self.state = RequestState.REQUESTED
        
        # Timestamps
        self.request_time = time.time()
        self.allocation_time = None
        self.occupation_time = None
        self.release_time = None
        self.cancellation_time = None
        
        # Pricing
        self.is_cross_zone = False
        self.total_cost = 0.0  # Note: This is actually Rate Per Hour
        self.final_cost = None  # Actual billed amount
    
    def transition_to(self, new_state):
        """
        Transition to new state with validation
        
        Args:
            new_state (RequestState): Target state
            
        Raises:
            ValueError: If transition is invalid
        """
        # Validate transition
        StateTransition.validate_transition(self.state, new_state)
        
        # Update state
        old_state = self.state
        self.state = new_state
        
        # Update timestamps based on new state
        if new_state == RequestState.ALLOCATED:
            self.allocation_time = time.time()
        elif new_state == RequestState.OCCUPIED:
            self.occupation_time = time.time()
        elif new_state == RequestState.RELEASED:
            self.release_time = time.time()
        elif new_state == RequestState.CANCELLED:
            self.cancellation_time = time.time()
    
    def allocate_slot(self, slot_id, zone_id, is_cross_zone=False):
        """
        Allocate parking slot to this request
        
        Args:
            slot_id (str): Allocated slot identifier
            zone_id (str): Zone where slot is located
            is_cross_zone (bool): Whether allocation is in different zone
        """
        self.allocated_slot_id = slot_id
        self.allocated_zone_id = zone_id
        self.is_cross_zone = is_cross_zone
    
    def set_cost(self, cost):
        """
        Set total parking cost (Rate per hour)
        
        Args:
            cost (float): Rate per hour
        """
        self.total_cost = cost
    
    def calculate_duration(self):
        """
        Calculate parking duration in seconds
        
        Returns:
            float: Duration in seconds (0 if not yet released)
        """
        if self.occupation_time and self.release_time:
            return self.release_time - self.occupation_time
        return 0.0
    
    def calculate_duration_hours(self):
        """
        Calculate parking duration in hours
        
        Returns:
            float: Duration in hours
        """
        duration_seconds = self.calculate_duration()
        return duration_seconds / 3600.0 if duration_seconds > 0 else 0.0
    
    def calculate_total_cost(self, duration_hours=None):
        """
        Calculate total cost based on duration and stored rate
        
        Args:
            duration_hours (float, optional): Duration in hours. 
                                             If None, uses actual duration.
        
        Returns:
            float: Total cost
        """
        # Return frozen final cost if available (ensures consistency)
        if self.final_cost is not None:
            return self.final_cost

        if duration_hours is None:
            duration_hours = self.calculate_duration_hours()
        
        # If cost per hour was set during allocation, use it
        if self.total_cost > 0:
            return self.total_cost * duration_hours
        
        return 0.0
    
    def get_lifecycle_summary(self):
        """
        Get summary of request lifecycle with all timestamps
        
        Returns:
            dict: Lifecycle summary
        """
        return {
            'request_id': self.request_id,
            'vehicle_id': self.vehicle_id,
            'state': self.state.value,
            'requested_zone': self.requested_zone_id,
            'allocated_zone': self.allocated_zone_id,
            'allocated_slot': self.allocated_slot_id,
            'is_cross_zone': self.is_cross_zone,
            'request_time': self.request_time,
            'allocation_time': self.allocation_time,
            'occupation_time': self.occupation_time,
            'release_time': self.release_time,
            'cancellation_time': self.cancellation_time,
            'duration_hours': self.calculate_duration_hours(),
            'total_cost': self.calculate_total_cost()
        }
    
    def to_dict(self):
        """
        Convert request to dictionary representation
        
        Returns:
            dict: Dictionary representation of request
        """
        return {
            'request_id': self.request_id,
            'vehicle_id': self.vehicle_id,
            'requested_zone_id': self.requested_zone_id,
            'allocated_zone_id': self.allocated_zone_id,
            'allocated_slot_id': self.allocated_slot_id,
            'state': self.state.value,
            'is_cross_zone': self.is_cross_zone,
            'request_time': self.request_time,
            'total_cost': self.calculate_total_cost()
        }
    
    def __str__(self):
        """String representation"""
        return (f"ParkingRequest({self.request_id}, "
                f"Vehicle: {self.vehicle_id}, "
                f"State: {self.state.value}, "
                f"Zone: {self.requested_zone_id})")
    
    def __repr__(self):
        """String representation"""
        return self.__str__()