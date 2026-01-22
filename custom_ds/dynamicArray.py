class DynamicArray:
    def __init__(self, capacity=10):
        """
        Initialize dynamic array with initial capacity
        
        Args:
            capacity (int): Initial capacity of the array
        """
        self.capacity = capacity
        self.size = 0
        # Using Python list as underlying storage but treating it as fixed-size array
        self.data = [None] * capacity
    
    def __len__(self):
        """Return the number of elements in the array"""
        return self.size
    
    def __getitem__(self, index):
        """Get item at index"""
        return self.get(index)
    
    def __setitem__(self, index, value):
        """Set item at index"""
        if 0 <= index < self.size:
            self.data[index] = value
        else:
            raise IndexError(f"Index {index} out of bounds for array of size {self.size}")
    
    def append(self, item):
        """
        Append item to end of array
        Time Complexity: O(1) amortized, O(n) worst case when resizing
        
        Args:
            item: Item to append
        """
        if self.size == self.capacity:
            self._resize(2 * self.capacity)
        
        self.data[self.size] = item
        self.size += 1
    
    def get(self, index):
        """
        Get item at index
        Time Complexity: O(1)
        
        Args:
            index (int): Index to retrieve
            
        Returns:
            Item at index
            
        Raises:
            IndexError: If index out of bounds
        """
        if 0 <= index < self.size:
            return self.data[index]
        raise IndexError(f"Index {index} out of bounds for array of size {self.size}")
    
    def set(self, index, item):
        """
        Set item at index
        Time Complexity: O(1)
        
        Args:
            index (int): Index to set
            item: Item to set
            
        Raises:
            IndexError: If index out of bounds
        """
        if 0 <= index < self.size:
            self.data[index] = item
        else:
            raise IndexError(f"Index {index} out of bounds for array of size {self.size}")
    
    def remove_at(self, index):
        """
        Remove and return item at index
        Time Complexity: O(n) - need to shift elements
        
        Args:
            index (int): Index to remove
            
        Returns:
            Removed item
            
        Raises:
            IndexError: If index out of bounds
        """
        if not (0 <= index < self.size):
            raise IndexError(f"Index {index} out of bounds for array of size {self.size}")
        
        item = self.data[index]
        
        # Shift elements left
        for i in range(index, self.size - 1):
            self.data[i] = self.data[i + 1]
        
        self.data[self.size - 1] = None
        self.size -= 1
        
        return item
    
    def insert_at(self, index, item):
        """
        Insert item at index
        Time Complexity: O(n) - need to shift elements
        
        Args:
            index (int): Index to insert at
            item: Item to insert
            
        Raises:
            IndexError: If index out of bounds
        """
        if not (0 <= index <= self.size):
            raise IndexError(f"Index {index} out of bounds for array of size {self.size}")
        
        if self.size == self.capacity:
            self._resize(2 * self.capacity)
        
        # Shift elements right
        for i in range(self.size, index, -1):
            self.data[i] = self.data[i - 1]
        
        self.data[index] = item
        self.size += 1
    
    def find(self, predicate):
        """
        Find first item matching predicate
        Time Complexity: O(n)
        
        Args:
            predicate (callable): Function that returns True for matching item
            
        Returns:
            First matching item or None
        """
        for i in range(self.size):
            if predicate(self.data[i]):
                return self.data[i]
        return None
    
    def find_index(self, predicate):
        """
        Find index of first item matching predicate
        Time Complexity: O(n)
        
        Args:
            predicate (callable): Function that returns True for matching item
            
        Returns:
            Index of first matching item or -1
        """
        for i in range(self.size):
            if predicate(self.data[i]):
                return i
        return -1
    
    def is_empty(self):
        """Check if array is empty"""
        return self.size == 0
    
    def clear(self):
        """Clear all elements"""
        self.data = [None] * self.capacity
        self.size = 0
    
    def to_list(self):
        """
        Convert to Python list (for convenience/testing)
        Time Complexity: O(n)
        
        Returns:
            List containing all elements
        """
        result = []
        for i in range(self.size):
            result.append(self.data[i])
        return result
    
    def _resize(self, new_capacity):
        """
        Resize internal array
        Time Complexity: O(n)
        
        Args:
            new_capacity (int): New capacity
        """
        new_data = [None] * new_capacity
        
        # Copy existing elements
        for i in range(self.size):
            new_data[i] = self.data[i]
        
        self.data = new_data
        self.capacity = new_capacity
    
    def __str__(self):
        """String representation"""
        return f"DynamicArray({self.to_list()})"
    
    def __repr__(self):
        """String representation"""
        return self.__str__()