# all simulation parameters live here

# memory level sizes in number of instructions
# must satisfy: SSD > DRAM > L3 > L2 > L1
SSD_SIZE = 1024
DRAM_SIZE = 256
L3_SIZE = 64
L2_SIZE = 32
L1_SIZE = 8


# transfer latencies in clock cycles
# each value is the cost to move data up from that level
SSD_LATENCY = 50
DRAM_LATENCY = 10
L3_LATENCY = 4
L2_LATENCY = 2
L1_LATENCY = 1  # cycles to deliver from L1 to CPU


# bandwidth in instructions per cycle per link
SSD_BANDWIDTH = 2  # instructions per cycle SSD  → DRAM
DRAM_BANDWIDTH = 4   # instructions per cycle DRAM → L3
L3_BANDWIDTH = 4   # instructions per cycle L3   → L2
L2_BANDWIDTH = 4   # instructions per cycle L2   → L1
L1_BANDWIDTH = 4   # instructions per cycle L1   → CPU


# how many instructions to preload into the SSD
SSD_PRELOAD_COUNT = 64


# default simulation mode
DEFAULT_MODE = "auto"


# default request file
DEFAULT_REQUEST_FILE = "requests.txt"
