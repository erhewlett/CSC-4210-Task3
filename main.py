# Name: Elijah Hewlett
# Course: CSC 4210 - Computer Architecture
# Task 3: Memory Hierarchy Simulation

import argparse
import random

import config
from hierarchy import MemoryHierarchy
from clock import Clock
from logger import Logger


class Input:
    # load the request sequence from a text file

    def load_requests(self, filepath):
        # format: READ <addr> or WRITE <addr> <value>
        requests = []
        try:
            with open(filepath, "r") as f:
                for line_num, line in enumerate(f, start=1):
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    parts = line.split()
                    op = parts[0].upper()
                    try:
                        if op == "READ" and len(parts) == 2:
                            requests.append(("READ", int(parts[1])))
                        elif op == "WRITE" and len(parts) == 3:
                            requests.append(("WRITE", int(parts[1]), int(parts[2])))
                        else:
                            print(f"[WARN] Line {line_num}: unrecognized format — '{line}'")
                    except ValueError:
                        print(f"[WARN] Line {line_num}: bad values — '{line}'")
        except FileNotFoundError:
            print(f"[ERROR] Request file not found: '{filepath}'")
            print(f"        Create '{filepath}' or use --requests <path>")
            raise SystemExit(1)
        return requests


class SSDLoader:
    # build the initial SSD contents with random 32-bit values

    def generate(self, count):
        return {addr: random.randint(0, 2**32 - 1) for addr in range(count)}


def parse_args():
    parser = argparse.ArgumentParser(
        description="CSC 4210 — Memory Hierarchy Simulation (SSD → DRAM → Cache → CPU)"
    )
    parser.add_argument(
        "--mode",
        choices=["auto", "step"],
        default=config.DEFAULT_MODE,
        help="auto = run to completion | step = pause each cycle (default: auto)",
    )
    parser.add_argument(
        "--requests",
        default=config.DEFAULT_REQUEST_FILE,
        help=f"path to request file (default: {config.DEFAULT_REQUEST_FILE})",
    )
    parser.add_argument(
        "--no-verbose",
        action="store_true",
        default=False,
        help="suppress per-cycle output — only print final state and stats",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    input_handler = Input()
    ssd_loader = SSDLoader()
    logger = Logger(verbose=not args.no_verbose)
    hierarchy = MemoryHierarchy(logger)

    # preload the SSD before the simulation starts
    instructions = ssd_loader.generate(config.SSD_PRELOAD_COUNT)
    hierarchy.preload_ssd(instructions)

    # load the request sequence
    requests = input_handler.load_requests(args.requests)

    # build the clock and run
    clock = Clock(hierarchy, logger, mode=args.mode)
    clock.load_requests(requests)
    clock.run(args.requests)


if __name__ == "__main__":
    main()
