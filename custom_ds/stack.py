from .dynamicArray import DynamicArray


class Stack:
    """Stack implementation using DynamicArray"""
    
    def __init__(self):
        """Initialize empty stack"""
        self.items = DynamicArray()
    
    def push(self, item):
        """
        Push item onto stack
        Time Complexity: O(1) amortized
        
        Args:
            item: Item to push
        """
        self.items.append(item)
    
    def pop(self):
        """
        Pop and return top item from stack
        Time Complexity: O(1)
        
        Returns:
            Top item from stack
            
        Raises:
            Exception: If stack is empty
        """
        if self.is_empty():
            raise Exception("Cannot pop from empty stack")
        
        return self.items.remove_at(self.items.size - 1)
    
    def peek(self):
        """
        Return top item without removing it
        Time Complexity: O(1)
        
        Returns:
            Top item from stack
            
        Raises:
            Exception: If stack is empty
        """
        if self.is_empty():
            raise Exception("Cannot peek empty stack")
        
        return self.items.get(self.items.size - 1)
    
    def is_empty(self):
        """
        Check if stack is empty
        Time Complexity: O(1)
        
        Returns:
            True if empty, False otherwise
        """
        return self.items.size == 0
    
    def get_size(self):
        """
        Get number of items in stack
        Time Complexity: O(1)
        
        Returns:
            Number of items
        """
        return self.items.size
    
    def clear(self):
        """Clear all items from stack"""
        self.items.clear()
    
    def to_list(self):
        """
        Convert stack to list (top to bottom)
        Time Complexity: O(n)
        
        Returns:
            List representation of stack
        """
        return self.items.to_list()
    
    def __len__(self):
        """Return size of stack"""
        return self.items.size
    
    def __str__(self):
        """String representation (top to bottom)"""
        if self.is_empty():
            return "Stack([])"
        items_list = self.to_list()
        # Reverse to show top first
        items_list.reverse()
        return f"Stack({items_list})"
    
    def __repr__(self):
        """String representation"""
        return self.__str__()