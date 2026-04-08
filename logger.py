# Name: Elijah Hewlett
# Course: CSC 4210 - Computer Architecture
# Task 3: Memory Hierarchy Simulation

WIDE = 72
THIN = 50


class Logger:
    # keep all printing in one place

    def __init__(self, verbose=True):
        self.verbose = verbose

    def log_config(self, hierarchy):
        # required output section 1
        print("=" * WIDE)
        print("  MEMORY HIERARCHY SIMULATION  —  CSC 4210 / Elijah Hewlett")
        print("=" * WIDE)
        print(f"  {'Level':<8} {'Capacity':>10}   {'Latency':<12} {'Bandwidth'}")
        print("  " + "-" * (WIDE - 4))
        for level in hierarchy.levels:
            print(
                f"  {level.name:<8} {level.capacity:>10} instr"
                f"   {level.latency} cyc{'':<8}"
                f" {level.bandwidth} instr/cyc"
            )
        print("=" * WIDE)

    def log_request_file(self, path, count):
        print(f"  Request file : {path}  ({count} requests)")
        print()

    def log_cycle_start(self, cycle):
        # print the cycle header unless verbose output is off
        if not self.verbose:
            return
        label = f"── Cycle {cycle} "
        print(f"\n{label}" + "─" * max(0, WIDE - len(label)))

    def log_cycle_events(self, cycle, events, transfer_queue):
        # print all arrivals and evictions for this cycle
        if not self.verbose:
            return
        if not events and transfer_queue.is_empty():
            print("  (idle)")
            return
        for event in events:
            if event["type"] == "ARRIVE":
                t = event["transfer"]
                print(f"  [ARRIVE] {t.source.name}→{t.destination.name:<5}  addr={t.addr}  val={t.value}")
            elif event["type"] == "EVICT":
                print(f"  [EVICT ] addr={event['addr']} displaced from {event['level']} → write-back queued")
        in_flight = transfer_queue.count()
        if in_flight > 0:
            print(f"  ({in_flight} transfer(s) still in flight)")

    def log_hit(self, level_name, addr):
        # required output section 2
        if not self.verbose:
            return
        print(f"  [HIT ] {level_name:<5}  addr={addr}")

    def log_miss(self, level_name, addr):
        if not self.verbose:
            return
        print(f"  [MISS] {level_name:<5}  addr={addr}")

    def log_write(self, addr, value, level_name):
        if not self.verbose:
            return
        print(f"  [WRITE] {level_name:<4}  addr={addr}  val={value}")

    def log_transfer(self, addr, src, dst, latency):
        # required output section 3
        if not self.verbose:
            return
        print(f"  [XFER ] {src}→{dst:<5}  addr={addr}  ({latency} cycles)")

    def log_writeback(self, addr, src, dst):
        if not self.verbose:
            return
        print(f"  [WB   ] {src}→{dst:<5}  addr={addr}  (write-back)")

    def log_eviction(self, level_name, addr):
        if not self.verbose:
            return
        print(f"  [EVICT] {level_name}  evicted addr={addr}  (LRU)")

    def log_final_state(self, state):
        # required output section 5
        print("\n" + "=" * WIDE)
        print("  FINAL MEMORY STATE")
        print("=" * WIDE)
        for level_info in state:
            name = level_info["level"]
            size = level_info["size"]
            capacity = level_info["capacity"]
            contents = level_info["contents"]
            if contents:
                shown = contents[:8]
                items = "   ".join(f"{a}:{v}" for a, v in shown)
                suffix = f"  ... (+{len(contents) - 8} more)" if len(contents) > 8 else ""
                print(f"  {name:<5} ({size:>4}/{capacity})   {items}{suffix}")
            else:
                print(f"  {name:<5} ({size:>4}/{capacity})   (empty)")
        print("=" * WIDE)

    def log_stats(self, stats):
        # required output section 4
        print("\n  CACHE STATISTICS")
        print("  " + "-" * THIN)
        print(f"  {'Level':<8} {'Hits':>6}  {'Misses':>8}  {'Hit Rate':>10}")
        print("  " + "-" * THIN)
        for level_name, counts in stats.items():
            hits = counts["hits"]
            misses = counts["misses"]
            total = hits + misses
            rate = f"{hits / total * 100:.1f}%" if total > 0 else "N/A"
            print(f"  {level_name:<8} {hits:>6}  {misses:>8}  {rate:>10}")

    def log_summary(self, total_cycles, cpu_deliveries):
        print(
            f"\n  Simulation complete — {total_cycles} cycles  "
            f"|  {cpu_deliveries} instruction(s) delivered to CPU\n"
        )

    def log_bandwidth_block(self, addr, src, dst):
        # print when a link is full for this cycle
        if not self.verbose:
            return
        print(f"  [BW   ] {src}→{dst:<5}  addr={addr}  (bandwidth limit reached, deferred)")
