# Name: Elijah Hewlett
# Course: CSC 4210 - Computer Architecture
# Task 3: Memory Hierarchy Simulation

MAX_CYCLES = 100_000  # stop runaway loops while debugging


class Clock:
    # run the simulation one cycle at a time

    def __init__(self, hierarchy, logger, mode="auto"):
        self.hierarchy = hierarchy
        self.logger = logger
        self.mode = mode
        self.cycle = 0
        self.request_queue = []
        self.request_index = 0

    def load_requests(self, requests):
        self.request_queue = requests

    def run(self, request_file=None):
        # print the config header then run in the chosen mode
        self.logger.log_config(self.hierarchy)
        if request_file is not None:
            self.logger.log_request_file(request_file, len(self.request_queue))

        if self.mode == "auto":
            self._run_auto()
        elif self.mode == "step":
            self._run_step()
        else:
            raise ValueError(f"Unknown mode '{self.mode}'. Use 'auto' or 'step'.")

        self._finalize()

    def _run_auto(self):
        # keep ticking until the request stream and transfer queue are both done
        while not self._simulation_complete():
            self._tick()
            if self.cycle >= MAX_CYCLES:
                print(f"\n[WARN] Reached cycle limit ({MAX_CYCLES}). Stopping.")
                break

    def _run_step(self):
        # pause after each cycle so the simulation can be demoed live
        while not self._simulation_complete():
            self._tick()
            try:
                input(f"\n  [Cycle {self.cycle}] Press Enter for next cycle... ")
            except KeyboardInterrupt:
                print("\n  Interrupted.")
                break

    def _tick(self):
        # one cycle = dispatch one request, tick all transfers, print events
        self.cycle += 1
        self.logger.log_cycle_start(self.cycle)

        # dispatch the next request if there is one
        if self.request_index < len(self.request_queue):
            op, *args = self.request_queue[self.request_index]
            self.request_index += 1
            if op == "READ":
                self.hierarchy.request_read(args[0])
            elif op == "WRITE":
                self.hierarchy.request_write(args[0], args[1])

        # advance all in-flight transfers one cycle
        events = self.hierarchy.tick()
        self.logger.log_cycle_events(self.cycle, events, self.hierarchy.transfer_queue)

    def _simulation_complete(self):
        # done when there are no more requests and nothing is still moving
        all_dispatched = self.request_index >= len(self.request_queue)
        return all_dispatched and self.hierarchy.all_transfers_done()

    def _finalize(self):
        # print the final report sections
        self.logger.log_final_state(self.hierarchy.dump_state())
        self.logger.log_stats(self.hierarchy.get_stats())
        self.logger.log_summary(self.cycle, self.hierarchy.cpu_deliveries)

    def __repr__(self):
        return f"Clock(mode={self.mode}, cycle={self.cycle})"
