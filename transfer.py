# Name: Elijah Hewlett
# Course: CSC 4210 - Computer Architecture
# Task 3: Memory Hierarchy Simulation


class PendingTransfer:
    # one instruction moving between adjacent levels

    def __init__(self, addr, value, source, destination, latency, direction="UP"):
        self.addr = addr
        self.value = value
        self.source = source
        self.destination = destination
        self.cycles_remaining = latency
        self.direction = direction

    def tick(self):
        # move one cycle closer to arrival
        self.cycles_remaining -= 1
        return self.cycles_remaining <= 0

    def __repr__(self):
        return (
            f"PendingTransfer({self.direction}, addr={self.addr}, "
            f"{self.source.name}→{self.destination.name}, "
            f"{self.cycles_remaining} cycles left)"
        )


class TransferQueue:
    # track all in-flight transfers and per-cycle link bandwidth

    def __init__(self):
        self.pending = []
        # (source.name, destination.name) -> count used this cycle
        self._cycle_bandwidth_used = {}

    def reset_bandwidth(self):
        # clear the counters for the new cycle
        self._cycle_bandwidth_used = {}

    def can_transfer(self, source, destination):
        # check whether this link has room left this cycle
        link = (source.name, destination.name)
        used = self._cycle_bandwidth_used.get(link, 0)
        return used < source.bandwidth

    def add(self, addr, value, source, destination, latency, direction="UP"):
        # queue a transfer if the link still has bandwidth left
        link = (source.name, destination.name)
        used = self._cycle_bandwidth_used.get(link, 0)
        if used >= source.bandwidth:
            return False
        self._cycle_bandwidth_used[link] = used + 1
        self.pending.append(
            PendingTransfer(addr, value, source, destination, latency, direction)
        )
        return True

    def tick_all(self):
        # tick every transfer and return the ones that finished
        completed = [t for t in self.pending if t.tick()]
        for t in completed:
            self.pending.remove(t)
        return completed

    def is_empty(self):
        return len(self.pending) == 0

    def count(self):
        return len(self.pending)

    def get_all(self):
        return list(self.pending)

    def __repr__(self):
        return f"TransferQueue({len(self.pending)} in flight)"
