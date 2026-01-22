class QueueNode:
    """Node in a queue"""
    
    def __init__(self, data):
        """
        Initialize queue node
        
        Args:
            data: Data to store
        """
        self.data = data
        self.next = None


class Queue:
    """Queue implementation using linked nodes"""
    
    def __init__(self):
        """Initialize empty queue"""
        self.front = None
        self.rear = None
        self.size = 0
    
    def enqueue(self, data):
        """
        Add item to rear of queue
        Time Complexity: O(1)
        
        Args:
            data: Data to enqueue
        """
        new_node = QueueNode(data)
        
        if self.rear is None:
            # Empty queue
            self.front = self.rear = new_node
        else:
            self.rear.next = new_node
            self.rear = new_node
        
        self.size += 1
    
    def dequeue(self):
        """
        Remove and return item from front of queue
        Time Complexity: O(1)
        
        Returns:
            Data from front of queue
            
        Raises:
            Exception: If queue is empty
        """
        if self.is_empty():
            raise Exception("Cannot dequeue from empty queue")
        
        data = self.front.data
        self.front = self.front.next
        
        # If queue becomes empty, update rear
        if self.front is None:
            self.rear = None
        
        self.size -= 1
        return data
    
    def peek(self):
        """
        Return front item without removing it
        Time Complexity: O(1)
        
        Returns:
            Data from front of queue
            
        Raises:
            Exception: If queue is empty
        """
        if self.is_empty():
            raise Exception("Cannot peek empty queue")
        
        return self.front.data
    
    def is_empty(self):
        """
        Check if queue is empty
        Time Complexity: O(1)
        
        Returns:
            True if empty, False otherwise
        """
        return self.front is None
    
    def get_size(self):
        """
        Get number of items in queue
        Time Complexity: O(1)
        
        Returns:
            Number of items
        """
        return self.size
    
    def clear(self):
        """Clear all items from queue"""
        self.front = None
        self.rear = None
        self.size = 0
    
    def to_list(self):
        """
        Convert queue to list (front to rear)
        Time Complexity: O(n)
        
        Returns:
            List representation of queue
        """
        result = []
        current = self.front
        while current:
            result.append(current.data)
            current = current.next
        return result
    
    def __len__(self):
        """Return size of queue"""
        return self.size
    
    def __str__(self):
        """String representation (front to rear)"""
        return f"Queue({self.to_list()})"
    
    def __repr__(self):
        """String representation"""
        return self.__str__()