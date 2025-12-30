import os
import struct
import ctypes
from ctypes import wintypes
import time

# ==========================
# Configuration
# ==========================
DLL_DIR  = r"C:\Program Files (x86)\Proform"
DLL_PATH = os.path.join(DLL_DIR, "CH375DLL.DLL")
DEVICE_INDEX = 0
FRAME_LEN = 48   # fixed-length ASCII frame

# ==========================
# Sanity check
# ==========================
if struct.calcsize("P") * 8 != 32:
    raise RuntimeError("You MUST run this with 32-bit Python")

if hasattr(os, "add_dll_directory"):
    os.add_dll_directory(DLL_DIR)

dll = ctypes.WinDLL(DLL_PATH)

# ==========================
# Types
# ==========================
LONG  = wintypes.LONG
ULONG = wintypes.ULONG
BOOL  = wintypes.BOOL
UCHAR = ctypes.c_ubyte

# ==========================
# Function prototypes
# ==========================
dll.CH375OpenDevice.argtypes  = [LONG]
dll.CH375OpenDevice.restype   = LONG   # returns handle-like value

dll.CH375CloseDevice.argtypes = [LONG]
dll.CH375CloseDevice.restype  = None

dll.CH375ReadData.argtypes = [LONG, ctypes.c_void_p, ctypes.POINTER(ULONG)]
dll.CH375ReadData.restype  = BOOL

dll.CH375SetTimeout.argtypes = [LONG, ULONG, ULONG]
dll.CH375SetTimeout.restype  = BOOL

# ==========================
# Parser (FL, FR, RL, RR)
# ==========================
def parse_weights(frame: bytes):
    """
    Frame format:
    48 bytes ASCII
    4 blocks x 12 bytes
    Weight is block[0:4] for each block

    Block order:
      0 = FL
      1 = FR
      2 = RL
      3 = RR
    """
    s = frame.decode("ascii", errors="replace")
    vals = [int((s[i*12:i*12+4].strip() or "0")) for i in range(4)]
    return vals[0], vals[1], vals[2], vals[3]

# ==========================
# Open device
# ==========================
handle = dll.CH375OpenDevice(DEVICE_INDEX)
if handle == 0:
    raise RuntimeError("CH375OpenDevice failed")

dll.CH375SetTimeout(DEVICE_INDEX, 200, 200)

print("Device opened")
print("Reading weights...\n")

# ==========================
# Read loop
# ==========================
try:
    while True:
        buf = (UCHAR * FRAME_LEN)()
        n = ULONG(FRAME_LEN)

        ok = dll.CH375ReadData(
            DEVICE_INDEX,
            ctypes.byref(buf),
            ctypes.byref(n)
        )

        if not ok or n.value != FRAME_LEN:
            continue

        frame = bytes(buf)
        FL, FR, RL, RR = parse_weights(frame)

        print(f"FL {FL:4d}  FR {FR:4d}  RL {RL:4d}  RR {RR:4d}")

        time.sleep(0.1)

finally:
    dll.CH375CloseDevice(DEVICE_INDEX)
    print("\nDevice closed")
