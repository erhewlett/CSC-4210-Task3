# Memory Hierarchy Simulation
**Student:** Elijah Hewlett
**Course:** CSC 4210 - Computer Architecture
**Assignment:** Task 3

Simulates a full memory hierarchy: **SSD → DRAM → L3 → L2 → L1 → CPU**

---

## Overview

A Python command-line simulation of how instructions move through a memory hierarchy.

Reads search from L1 down to SSD. When an instruction is found, it moves back upward one level at a time using the configured latency and bandwidth. Writes go into L1, and evicted lines are written back downward.

In this simulation, L1 is treated as the CPU-facing completion point. Once an instruction reaches L1, it is counted as delivered to the CPU.

---

## Requirements

Python 3.10+. No external libraries — standard library only.

---

## How to Run

Clone the repo, then run from inside the project folder:

```bash
# Auto mode — runs to completion, prints full trace
python main.py

# Step mode — pauses each cycle, good for demos
python main.py --mode step

# Custom request file
python main.py --requests my_requests.txt

# Suppress per-cycle output, only print final state and stats
python main.py --no-verbose
```

---

## Project Structure

- `main.py` — entry point, request loading, SSD preload, and CLI options
- `config.py` — all sizes, latencies, bandwidth values, and defaults
- `requests.txt` — default request sequence used by the simulator
- `hierarchy.py` — full hierarchy logic, reads, writes, transfers, and evictions
- `clock.py` — cycle-by-cycle simulation driver
- `transfer.py` — pending transfers and per-cycle bandwidth tracking
- `memory_level.py` — storage model for SSD, DRAM, and cache levels
- `lru_cache.py` — LRU replacement policy for L1, L2, and L3
- `logger.py` — all console output and final reporting

---

## Configuration

Edit `config.py` to change any parameter — no other files need to change:

```python
SSD_SIZE = 1024   # number of instructions each level holds
DRAM_SIZE = 256
L3_SIZE = 64
L2_SIZE = 32
L1_SIZE = 8

SSD_LATENCY = 50  # clock cycles to transfer FROM this level upward
DRAM_LATENCY = 10
L3_LATENCY = 4
L2_LATENCY = 2
L1_LATENCY = 1

SSD_BANDWIDTH = 2  # max instructions transferred per cycle per link
DRAM_BANDWIDTH = 4
L3_BANDWIDTH = 4
L2_BANDWIDTH = 4
L1_BANDWIDTH = 4
```

Constraint enforced at startup: SSD > DRAM > L3 > L2 > L1

---

## Request File Format

```
# Lines starting with # are comments
READ  <addr>           # fetch instruction at address
WRITE <addr> <value>   # write 32-bit integer value to address
```

Example:
```
READ 0
READ 1
WRITE 100 9999
READ 0        # hits L1 or L2 on second access
```

---

## Program Output

All five required spec output sections are produced automatically:

1. **Memory hierarchy configuration** — sizes, latencies, bandwidth per level
2. **Instruction access trace** — every READ and WRITE with hit or miss output
3. **Data movement log** — transfers, arrivals, evictions, and write-backs
4. **Cache hits / misses** — final hit rate table
5. **Final state** — contents and fill level of every memory level at the end

---

## Design Decisions

| Decision | Choice | Rationale |
|---|---|---|
| Cache eviction policy | LRU (bonus) | Most realistic — uses Python `OrderedDict` |
| Bandwidth limiting | Enforced per link per cycle | Transfers blocked when link is at capacity |
| Simulation modes | Auto + Step (`--mode`) | Auto for grading, step for demo video |
| Instruction format | Plain integers | Clean output, easy to trace |
| Data movement | Move not copy | Instruction lives at one level at a time |
| External libraries | None | Standard library only — `OrderedDict`, `random`, `argparse` |

---

## Demo Video

Demo video uploaded to iCollege.

Demo recording files included in the project:

- `demo1.txt` — short auto-mode trace for recording
- `demo2.txt` — short step-mode trace for recording
