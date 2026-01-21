class Node:
    """Node in a singly linked list"""
    
    def __init__(self, data):
        """
        Initialize node
        
        Args:
            data: Data to store in node
        """
        self.data = data
        self.next = None
    
    def __str__(self):
        return f"Node({self.data})"


class LinkedList:
    """Singly linked list implementation"""
    
    def __init__(self):
        """Initialize empty linked list"""
        self.head = None
        self.tail = None
        self.size = 0
    
    def __len__(self):
        """Return number of elements"""
        return self.size
    
    def is_empty(self):
        """Check if list is empty"""
        return self.head is None
    
    def append(self, data):
        """
        Append data to end of list
        Time Complexity: O(1)
        
        Args:
            data: Data to append
        """
        new_node = Node(data)
        
        if not self.head:
            self.head = new_node
            self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node
        
        self.size += 1
    
    def prepend(self, data):
        """
        Prepend data to beginning of list
        Time Complexity: O(1)
        
        Args:
            data: Data to prepend
        """
        new_node = Node(data)
        
        if not self.head:
            self.head = new_node
            self.tail = new_node
        else:
            new_node.next = self.head
            self.head = new_node
        
        self.size += 1
    
    def find(self, predicate):
        """
        Find first element matching predicate
        Time Complexity: O(n)
        
        Args:
            predicate (callable): Function that returns True for matching element
            
        Returns:
            First matching element or None
        """
        current = self.head
        while current:
            if predicate(current.data):
                return current.data
            current = current.next
        return None
    
    def contains(self, data):
        """
        Check if list contains data
        Time Complexity: O(n)
        
        Args:
            data: Data to search for
            
        Returns:
            True if found, False otherwise
        """
        current = self.head
        while current:
            if current.data == data:
                return True
            current = current.next
        return False
    
    def remove(self, data):
        """
        Remove first occurrence of data
        Time Complexity: O(n)
        
        Args:
            data: Data to remove
            
        Returns:
            True if removed, False if not found
        """
        if not self.head:
            return False
        
        # If head needs to be removed
        if self.head.data == data:
            self.head = self.head.next
            if not self.head:
                self.tail = None
            self.size -= 1
            return True
        
        # Search for node to remove
        current = self.head
        while current.next:
            if current.next.data == data:
                # Update tail if removing last node
                if current.next == self.tail:
                    self.tail = current
                
                current.next = current.next.next
                self.size -= 1
                return True
            current = current.next
        
        return False
    
    def get_at(self, index):
        """
        Get element at index
        Time Complexity: O(n)
        
        Args:
            index (int): Index to retrieve
            
        Returns:
            Element at index
            
        Raises:
            IndexError: If index out of bounds
        """
        if index < 0 or index >= self.size:
            raise IndexError(f"Index {index} out of bounds for list of size {self.size}")
        
        current = self.head
        for i in range(index):
            current = current.next
        
        return current.data
    
    def to_list(self):
        """
        Convert to Python list
        Time Complexity: O(n)
        
        Returns:
            List containing all elements
        """
        result = []
        current = self.head
        while current:
            result.append(current.data)
            current = current.next
        return result
    
    def clear(self):
        """Clear all elements"""
        self.head = None
        self.tail = None
        self.size = 0
    
    def __iter__(self):
        """Make linked list iterable"""
        current = self.head
        while current:
            yield current.data
            current = current.next
    
    def __str__(self):
        """String representation"""
        return f"LinkedList({self.to_list()})"
    
    def __repr__(self):
        """String representation"""
        return self.__str__()