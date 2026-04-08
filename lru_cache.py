# Name: Elijah Hewlett
# Course: CSC 4210 - Computer Architecture
# Task 3: Memory Hierarchy Simulation

from collections import OrderedDict


class LRUCache:
    # ordered dict where the front is most recently used

    def __init__(self, capacity):
        self.capacity = capacity
        self.cache = OrderedDict()

    def contains(self, addr):
        return addr in self.cache

    def access(self, addr):
        # move this line to the MRU side
        if addr in self.cache:
            self.cache.move_to_end(addr, last=False)

    def insert(self, addr, value):
        # update in place if the line is already here
        if addr in self.cache:
            self.cache[addr] = value
            self.cache.move_to_end(addr, last=False)
            return False, None, None

        # new lines go to the MRU side
        self.cache[addr] = value
        self.cache.move_to_end(addr, last=False)

        # evict from the LRU side if capacity is exceeded
        if len(self.cache) > self.capacity:
            evicted_addr, evicted_value = self.cache.popitem(last=True)
            return True, evicted_addr, evicted_value

        return False, None, None

    def remove(self, addr):
        # remove and return the value at addr
        return self.cache.pop(addr, None)

    def get(self, addr):
        # return value without changing order
        return self.cache.get(addr, None)

    def get_all(self):
        # most recent first
        return list(self.cache.items())

    def is_full(self):
        return len(self.cache) >= self.capacity

    def size(self):
        return len(self.cache)

    def __repr__(self):
        return f"LRUCache(capacity={self.capacity}, size={self.size()})"
