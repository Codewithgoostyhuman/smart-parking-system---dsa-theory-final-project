from enum import Enum


class RequestState(Enum):
    """Enumeration of all possible parking request states"""
    REQUESTED = "REQUESTED"
    ALLOCATED = "ALLOCATED"
    OCCUPIED = "OCCUPIED"
    RELEASED = "RELEASED"
    CANCELLED = "CANCELLED"
    
    def __str__(self):
        return self.value


class StateTransition:
    """
    State machine validator for parking request lifecycle
    
    Valid transitions:
    - REQUESTED → ALLOCATED or CANCELLED
    - ALLOCATED → OCCUPIED or CANCELLED
    - OCCUPIED → RELEASED
    - RELEASED → (terminal state)
    - CANCELLED → (terminal state)
    """
    
    # Define all valid state transitions
    VALID_TRANSITIONS = {
        RequestState.REQUESTED: [RequestState.ALLOCATED, RequestState.CANCELLED],
        RequestState.ALLOCATED: [RequestState.OCCUPIED, RequestState.CANCELLED],
        RequestState.OCCUPIED: [RequestState.RELEASED],
        RequestState.RELEASED: [],  # Terminal state
        RequestState.CANCELLED: []  # Terminal state
    }
    
    @staticmethod
    def is_valid_transition(from_state, to_state):
        """
        Check if transition from one state to another is valid
        
        Args:
            from_state (RequestState): Current state
            to_state (RequestState): Desired next state
            
        Returns:
            bool: True if transition is valid, False otherwise
        """
        if not isinstance(from_state, RequestState) or not isinstance(to_state, RequestState):
            return False
        
        valid_next_states = StateTransition.VALID_TRANSITIONS.get(from_state, [])
        return to_state in valid_next_states
    
    @staticmethod
    def validate_transition(from_state, to_state):
        """
        Validate transition and raise exception if invalid
        
        Args:
            from_state (RequestState): Current state
            to_state (RequestState): Desired next state
            
        Raises:
            ValueError: If transition is invalid
        """
        if not StateTransition.is_valid_transition(from_state, to_state):
            raise ValueError(
                f"Invalid state transition: {from_state.value} -> {to_state.value}. "
                f"Valid transitions from {from_state.value}: "
                f"{[s.value for s in StateTransition.VALID_TRANSITIONS.get(from_state, [])]}"
            )
    
    @staticmethod
    def get_valid_next_states(current_state):
        """
        Get list of valid next states from current state
        
        Args:
            current_state (RequestState): Current state
            
        Returns:
            list: List of valid next states
        """
        return StateTransition.VALID_TRANSITIONS.get(current_state, [])
    
    @staticmethod
    def is_terminal_state(state):
        """
        Check if state is a terminal state (no further transitions)
        
        Args:
            state (RequestState): State to check
            
        Returns:
            bool: True if terminal state, False otherwise
        """
        return len(StateTransition.VALID_TRANSITIONS.get(state, [])) == 0


# Example usage and documentation
if __name__ == "__main__":
    # Valid transitions
    print("Valid transition examples:")
    print(f"REQUESTED -> ALLOCATED: {StateTransition.is_valid_transition(RequestState.REQUESTED, RequestState.ALLOCATED)}")
    print(f"ALLOCATED -> OCCUPIED: {StateTransition.is_valid_transition(RequestState.ALLOCATED, RequestState.OCCUPIED)}")
    print(f"OCCUPIED -> RELEASED: {StateTransition.is_valid_transition(RequestState.OCCUPIED, RequestState.RELEASED)}")
    
    # Invalid transitions
    print("\nInvalid transition examples:")
    print(f"REQUESTED -> OCCUPIED: {StateTransition.is_valid_transition(RequestState.REQUESTED, RequestState.OCCUPIED)}")
    print(f"RELEASED -> ALLOCATED: {StateTransition.is_valid_transition(RequestState.RELEASED, RequestState.ALLOCATED)}")
    
    # Get valid next states
    print(f"\nValid next states from REQUESTED: {[s.value for s in StateTransition.get_valid_next_states(RequestState.REQUESTED)]}")
    print(f"Valid next states from ALLOCATED: {[s.value for s in StateTransition.get_valid_next_states(RequestState.ALLOCATED)]}")
    
    # Terminal states
    print(f"\nIs RELEASED terminal? {StateTransition.is_terminal_state(RequestState.RELEASED)}")
    print(f"Is OCCUPIED terminal? {StateTransition.is_terminal_state(RequestState.OCCUPIED)}")