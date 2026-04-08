# Name: Elijah Hewlett
# Course: CSC 4210 - Computer Architecture
# Task 3: Memory Hierarchy Simulation

import config
from memory_level import MemoryLevel
from transfer import TransferQueue


class MemoryHierarchy:
    # manage the full hierarchy and enforce one-hop movement

    def __init__(self, logger):
        self.logger = logger

        # levels are stored from lowest to highest
        self.levels = [
            MemoryLevel("SSD", config.SSD_SIZE, config.SSD_LATENCY, config.SSD_BANDWIDTH),
            MemoryLevel("DRAM", config.DRAM_SIZE, config.DRAM_LATENCY, config.DRAM_BANDWIDTH),
            MemoryLevel("L3", config.L3_SIZE, config.L3_LATENCY, config.L3_BANDWIDTH),
            MemoryLevel("L2", config.L2_SIZE, config.L2_LATENCY, config.L2_BANDWIDTH),
            MemoryLevel("L1", config.L1_SIZE, config.L1_LATENCY, config.L1_BANDWIDTH),
        ]

        self.transfer_queue = TransferQueue()
        self.deferred_writebacks = []

        # keep hit and miss counts for the final summary
        self.stats = {level.name: {"hits": 0, "misses": 0} for level in self.levels}

        # count instructions that make it to the CPU side
        self.cpu_deliveries = 0

        self._validate_sizes()

    def _validate_sizes(self):
        # check the required ordering once at startup
        for i in range(len(self.levels) - 1):
            lower = self.levels[i]
            upper = self.levels[i + 1]
            if lower.capacity <= upper.capacity:
                raise ValueError(
                    f"Config error: {lower.name} ({lower.capacity}) must be "
                    f"larger than {upper.name} ({upper.capacity}). Fix config.py."
                )

    def request_read(self, addr):
        # search from L1 down to SSD
        for level in reversed(self.levels):
            if not level.contains(addr):
                self.stats[level.name]["misses"] += 1
                continue

            if level.name == "L1":
                level.read(addr)

            self.stats[level.name]["hits"] += 1
            self.logger.log_hit(level.name, addr)

            if level.name == "L1":
                self.cpu_deliveries += 1
            else:
                self._transfer_up(addr, level)

            return f"HIT:{level.name}"

        self.logger.log_miss("ALL", addr)
        return "MISS:ALL"

    def request_write(self, addr, value):
        # write-allocate into L1, then push evictions downward
        l1 = self.levels[-1]
        evicted, evicted_addr, evicted_value = l1.write(addr, value)
        self.logger.log_write(addr, value, "L1")

        if evicted:
            self.logger.log_eviction("L1", evicted_addr)
            self._transfer_down(evicted_addr, evicted_value, l1)
            return f"WRITE:EVICT:{evicted_addr}"

        return "WRITE:OK"

    def tick(self):
        # reset per-cycle bandwidth, finish transfers, and chain the next hop
        self.transfer_queue.reset_bandwidth()
        self._retry_deferred_writebacks()
        completed = self.transfer_queue.tick_all()
        events = []

        for transfer in completed:
            dest = transfer.destination
            evicted, evicted_addr, evicted_value = dest.write(transfer.addr, transfer.value)
            events.append({"type": "ARRIVE", "transfer": transfer})

            if transfer.direction == "UP":
                if dest.name == "L1":
                    self.cpu_deliveries += 1
                else:
                    self._transfer_up(transfer.addr, dest)

                if evicted:
                    self._transfer_down(evicted_addr, evicted_value, dest)
                    events.append({"type": "EVICT", "addr": evicted_addr, "level": dest.name})

            else:
                if evicted:
                    self._transfer_down(evicted_addr, evicted_value, dest)
                    events.append({"type": "EVICT", "addr": evicted_addr, "level": dest.name})

        return events

    def _transfer_up(self, addr, from_level):
        # move one hop upward only
        idx = self.levels.index(from_level)

        if idx == len(self.levels) - 1:
            self.cpu_deliveries += 1
            return

        next_level = self.levels[idx + 1]

        if not self.transfer_queue.can_transfer(from_level, next_level):
            self.logger.log_bandwidth_block(addr, from_level.name, next_level.name)
            return

        value = from_level.remove(addr)
        if value is None:
            return

        accepted = self.transfer_queue.add(
            addr, value, from_level, next_level, from_level.latency, "UP"
        )
        if accepted:
            self.logger.log_transfer(addr, from_level.name, next_level.name, from_level.latency)

    def _transfer_down(self, addr, value, from_level):
        # move one hop downward after an eviction
        idx = self.levels.index(from_level)

        if idx == 0:
            self.logger.log_writeback(addr, from_level.name, "DISCARD")
            return

        lower_level = self.levels[idx - 1]
        accepted = self.transfer_queue.add(
            addr, value, from_level, lower_level, from_level.latency, "DOWN"
        )
        if accepted:
            self.logger.log_writeback(addr, from_level.name, lower_level.name)
        else:
            self.logger.log_bandwidth_block(addr, from_level.name, lower_level.name)
            self.deferred_writebacks.append((addr, value, from_level, lower_level))

    def _retry_deferred_writebacks(self):
        # retry blocked write-backs at the start of each cycle
        if not self.deferred_writebacks:
            return

        remaining = []
        for addr, value, from_level, lower_level in self.deferred_writebacks:
            accepted = self.transfer_queue.add(
                addr, value, from_level, lower_level, from_level.latency, "DOWN"
            )
            if accepted:
                self.logger.log_writeback(addr, from_level.name, lower_level.name)
            else:
                remaining.append((addr, value, from_level, lower_level))

        self.deferred_writebacks = remaining

    def preload_ssd(self, instructions):
        # preload the SSD before the simulation starts
        ssd = self.levels[0]
        for addr, value in instructions.items():
            ssd.write(addr, value)

    def get_stats(self):
        return self.stats

    def dump_state(self):
        # build a snapshot for the final state printout
        return [
            {
                "level": level.name,
                "size": level.size(),
                "capacity": level.capacity,
                "contents": level.get_all(),
            }
            for level in self.levels
        ]

    def all_transfers_done(self):
        return self.transfer_queue.is_empty() and not self.deferred_writebacks

    def __repr__(self):
        return f"MemoryHierarchy({[l.name for l in self.levels]})"
