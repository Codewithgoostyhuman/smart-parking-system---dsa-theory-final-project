"""
Rollback Manager
Manages rollback of parking allocation operations using stack
"""

import sys
import os
import time
import copy

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from custom_ds.stack import Stack
from models.states import RequestState


class RollbackOperation:
    """
    Represents a single operation that can be rolled back
    
    Attributes:
        operation_type (str): Type of operation (ALLOCATE, OCCUPY, RELEASE)
        request_id (str): ID of the request
        request_snapshot (dict): Snapshot of request state before operation
        slot_snapshot (dict): Snapshot of slot state before operation
        timestamp (float): When operation was recorded
    """
    
    def __init__(self, operation_type, request_id, request_snapshot, slot_snapshot):
        """
        Initialize rollback operation
        
        Args:
            operation_type (str): Type of operation
            request_id (str): Request identifier
            request_snapshot (dict): Request state snapshot
            slot_snapshot (dict): Slot state snapshot
        """
        self.operation_type = operation_type
        self.request_id = request_id
        self.request_snapshot = request_snapshot
        self.slot_snapshot = slot_snapshot
        self.timestamp = time.time()
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'operation_type': self.operation_type,
            'request_id': self.request_id,
            'request_snapshot': self.request_snapshot,
            'slot_snapshot': self.slot_snapshot,
            'timestamp': self.timestamp
        }
    
    def __str__(self):
        return f"RollbackOp({self.operation_type}, Request: {self.request_id})"


class RollbackManager:
    """
    Manages rollback operations using stack data structure
    
    Features:
    - Records allocation operations
    - Supports rollback of last k operations
    - Maintains bounded history (max depth)
    - Restores both request and slot states
    
    Time Complexity:
    - Record: O(1)
    - Rollback k operations: O(k)
    
    Space Complexity: O(n) where n = max rollback depth
    """
    
    def __init__(self, max_rollback_depth=100):
        """
        Initialize rollback manager
        
        Args:
            max_rollback_depth (int): Maximum number of operations to keep
        """
        self.operation_stack = Stack()
        self.max_depth = max_rollback_depth
    
    def record_allocation(self, request, slot):
        """
        Record an allocation operation for potential rollback
        Time Complexity: O(1)
        
        Args:
            request (ParkingRequest): Request that was allocated
            slot (ParkingSlot): Slot that was allocated
        """
        # Create snapshots
        request_snapshot = self._snapshot_request(request)
        slot_snapshot = self._snapshot_slot(slot)
        
        # Create operation
        operation = RollbackOperation(
            'ALLOCATE',
            request.request_id,
            request_snapshot,
            slot_snapshot
        )
        
        # Push to stack
        self.operation_stack.push(operation)
        
        # Maintain max depth by removing oldest if exceeded
        if self.operation_stack.get_size() > self.max_depth:
            self._remove_oldest_operation()
    
    def record_occupation(self, request, slot):
        """
        Record an occupation operation
        
        Args:
            request (ParkingRequest): Request being occupied
            slot (ParkingSlot): Slot being occupied
        """
        request_snapshot = self._snapshot_request(request)
        slot_snapshot = self._snapshot_slot(slot)
        
        operation = RollbackOperation(
            'OCCUPY',
            request.request_id,
            request_snapshot,
            slot_snapshot
        )
        
        self.operation_stack.push(operation)
        
        if self.operation_stack.get_size() > self.max_depth:
            self._remove_oldest_operation()
    
    def rollback_last_k_operations(self, k, zone_manager, request_manager):
        """
        Rollback the last k allocation operations
        Time Complexity: O(k) where k = number of operations to rollback
        
        Args:
            k (int): Number of operations to rollback
            zone_manager: ZoneManager instance to access slots
            request_manager: RequestManager instance to access requests
            
        Returns:
            list: List of request IDs that were rolled back
            
        Raises:
            Exception: If k exceeds available operations
        """
        if k <= 0:
            raise ValueError("k must be positive")
        
        if k > self.operation_stack.get_size():
            raise Exception(
                f"Cannot rollback {k} operations. "
                f"Only {self.operation_stack.get_size()} operations available."
            )
        
        rolled_back_requests = []
        
        for i in range(k):
            operation = self.operation_stack.pop()
            self._restore_operation(operation, zone_manager, request_manager)
            rolled_back_requests.append(operation.request_id)
        
        return rolled_back_requests
    
    def get_rollback_history_size(self):
        """
        Get number of operations available for rollback
        
        Returns:
            int: Number of operations in stack
        """
        return self.operation_stack.get_size()
    
    def peek_last_operation(self):
        """
        Peek at last operation without removing it
        
        Returns:
            RollbackOperation: Last operation or None if stack empty
        """
        if self.operation_stack.is_empty():
            return None
        return self.operation_stack.peek()
    
    def clear_history(self):
        """Clear all rollback history"""
        self.operation_stack.clear()
    
    def _snapshot_request(self, request):
        """
        Create snapshot of request state
        
        Args:
            request (ParkingRequest): Request to snapshot
            
        Returns:
            dict: Request state snapshot
        """
        return {
            'request_id': request.request_id,
            'vehicle_id': request.vehicle_id,
            'state': request.state,
            'allocated_slot_id': request.allocated_slot_id,
            'allocated_zone_id': request.allocated_zone_id,
            'is_cross_zone': request.is_cross_zone,
            'total_cost': request.total_cost,
            'allocation_time': request.allocation_time
        }
    
    def _snapshot_slot(self, slot):
        """
        Create snapshot of slot state
        
        Args:
            slot (ParkingSlot): Slot to snapshot
            
        Returns:
            dict: Slot state snapshot
        """
        return {
            'slot_id': slot.slot_id,
            'is_available': slot.is_available,
            'current_vehicle_id': slot.current_vehicle_id,
            'reservation_time': slot.reservation_time
        }
    
    def _restore_operation(self, operation, zone_manager, request_manager):
        """
        Restore system state from operation snapshot
        
        Args:
            operation (RollbackOperation): Operation to restore
            zone_manager: ZoneManager to access slots
            request_manager: RequestManager to access requests
        """
        # Restore slot state
        slot_id = operation.slot_snapshot['slot_id']
        slot = zone_manager.find_slot_by_id(slot_id)
        
        if slot:
            slot.is_available = operation.slot_snapshot['is_available']
            slot.current_vehicle_id = operation.slot_snapshot['current_vehicle_id']
            slot.reservation_time = operation.slot_snapshot['reservation_time']
        
        # Restore request state
        request = request_manager.get_request(operation.request_id)
        
        if request:
            request.state = operation.request_snapshot['state']
            request.allocated_slot_id = operation.request_snapshot['allocated_slot_id']
            request.allocated_zone_id = operation.request_snapshot['allocated_zone_id']
            request.is_cross_zone = operation.request_snapshot['is_cross_zone']
            request.total_cost = operation.request_snapshot['total_cost']
            request.allocation_time = operation.request_snapshot['allocation_time']
    
    def _remove_oldest_operation(self):
        """
        Remove oldest operation from stack to maintain max depth
        Time Complexity: O(n) where n = stack size
        
        This is inefficient but necessary since we're using a stack.
        In production, we might use a circular buffer instead.
        """
        # Create temporary stack
        temp_stack = Stack()
        
        # Move all items to temp stack (reverses order)
        while not self.operation_stack.is_empty():
            temp_stack.push(self.operation_stack.pop())
        
        # Remove oldest (now at top of temp_stack)
        if not temp_stack.is_empty():
            temp_stack.pop()
        
        # Restore order back to original stack
        while not temp_stack.is_empty():
            self.operation_stack.push(temp_stack.pop())
    
    def get_statistics(self):
        """
        Get rollback manager statistics
        
        Returns:
            dict: Statistics about rollback history
        """
        operations_list = self.operation_stack.to_list()
        
        allocate_count = 0
        occupy_count = 0
        
        for op in operations_list:
            if op.operation_type == 'ALLOCATE':
                allocate_count += 1
            elif op.operation_type == 'OCCUPY':
                occupy_count += 1
        
        return {
            'total_operations': self.operation_stack.get_size(),
            'max_depth': self.max_depth,
            'allocate_operations': allocate_count,
            'occupy_operations': occupy_count,
            'can_rollback': not self.operation_stack.is_empty()
        }