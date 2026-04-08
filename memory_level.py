# Name: Elijah Hewlett
# Course: CSC 4210 - Computer Architecture
# Task 3: Memory Hierarchy Simulation

from lru_cache import LRUCache

CACHE_LEVELS = {"L1", "L2", "L3"}


class MemoryLevel:
    # one memory level in the hierarchy

    def __init__(self, name, capacity, latency, bandwidth):
        self.name = name
        self.capacity = capacity
        self.latency = latency
        self.bandwidth = bandwidth
        self.is_cache = name in CACHE_LEVELS

        if self.is_cache:
            self._store = LRUCache(capacity)
        else:
            self._store = {}

    def contains(self, addr):
        if self.is_cache:
            return self._store.contains(addr)
        return addr in self._store

    def is_full(self):
        if self.is_cache:
            return self._store.is_full()
        return len(self._store) >= self.capacity

    def size(self):
        if self.is_cache:
            return self._store.size()
        return len(self._store)

    def read(self, addr):
        # return the value and refresh LRU if this is a cache level
        if not self.contains(addr):
            return None
        if self.is_cache:
            self._store.access(addr)
            return self._store.get(addr)
        return self._store[addr]

    def write(self, addr, value):
        # returns (evicted, evicted_addr, evicted_value)
        if self.is_cache:
            return self._store.insert(addr, value)
        if addr in self._store:
            self._store[addr] = value
            return False, None, None
        if self.is_full():
            raise MemoryFullError(self.name)
        self._store[addr] = value
        return False, None, None

    def remove(self, addr):
        # remove and return the value at addr
        if self.is_cache:
            return self._store.remove(addr)
        return self._store.pop(addr, None)

    def get_all(self):
        # cache levels keep LRU order, storage levels sort by address
        if self.is_cache:
            return self._store.get_all()
        return sorted(self._store.items())

    def __repr__(self):
        return f"MemoryLevel({self.name}, {self.size()}/{self.capacity})"


class MemoryFullError(Exception):
    # raised when a non-cache level exceeds capacity

    def __init__(self, level_name):
        super().__init__(
            f"{level_name} is full — check config.py sizes and your request file."
        )
