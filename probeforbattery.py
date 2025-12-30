import os
import struct
import ctypes
from ctypes import wintypes
import time

# ==========================
# Config
# ==========================
DLL_DIR  = r"C:\apps\CarScales\CH372DRV\DRIVER"
DLL_PATH = os.path.join(DLL_DIR, "CH375DLL64.dll")
IDX = 0
FRAME_LEN = 48

# ==========================
# Sanity check (64-bit Python)
# ==========================
bitness = struct.calcsize("P") * 8
if bitness != 64:
    raise RuntimeError(f"Use 64-bit Python for CH375DLL64.dll (current: {bitness}-bit)")

if hasattr(os, "add_dll_directory"):
    os.add_dll_directory(DLL_DIR)

dll = ctypes.WinDLL(DLL_PATH)

# ==========================
# Types
# ==========================
LONG  = wintypes.LONG        # still 32-bit on Windows
ULONG = wintypes.ULONG       # 32-bit
BOOL  = wintypes.BOOL
UCHAR = ctypes.c_ubyte

# ==========================
# Prototypes
# ==========================
# OpenDevice returns handle-like value in your environment; treat as LONG (fits your observed behavior).
dll.CH375OpenDevice.argtypes  = [LONG]
dll.CH375OpenDevice.restype   = LONG

dll.CH375CloseDevice.argtypes = [LONG]
dll.CH375CloseDevice.restype  = None

dll.CH375SetTimeout.argtypes  = [LONG, ULONG, ULONG]
dll.CH375SetTimeout.restype   = BOOL

dll.CH375ReadData.argtypes    = [LONG, ctypes.c_void_p, ctypes.POINTER(ULONG)]
dll.CH375ReadData.restype     = BOOL

# Optional: device name pointer is pointer-sized in 64-bit DLL.
# If you want to print it, uncomment:
# dll.CH375GetDeviceName.argtypes = [LONG]
# dll.CH375GetDeviceName.restype  = ctypes.c_void_p


def read_frame_48() -> bytes | None:
    buf = (UCHAR * FRAME_LEN)()
    n = ULONG(FRAME_LEN)
    ok = dll.CH375ReadData(IDX, ctypes.byref(buf), ctypes.byref(n))
    if not ok or n.value != FRAME_LEN:
        return None
    return bytes(buf)


def parse_weights(frame: bytes):
    s = frame.decode("ascii", errors="replace")
    vals = [int((s[i*12:i*12+4].strip() or "0")) for i in range(4)]
    # mapping confirmed: [FL, FR, RL, RR]
    return vals[0], vals[1], vals[2], vals[3], s


def fr_battery_tier_from_frame_ascii(s: str) -> int | None:
    # FR is block 1 (bytes 12..23), meta is [4:8] of that block, e.g. "3800"
    fr_meta = s[12:24][4:8]
    if not fr_meta or not fr_meta[0].isdigit():
        return None
    return int(fr_meta[0])   # 3,2,1


# ==========================
# Main
# ==========================
h = dll.CH375OpenDevice(IDX)
if h == 0:
    raise RuntimeError("CH375OpenDevice failed")

dll.CH375SetTimeout(IDX, 200, 200)

print("Opened using CH375DLL64.dll. Ctrl+C to stop.\n")

try:
    last = None
    while True:
        frame = read_frame_48()
        if not frame:
            time.sleep(0.05)
            continue

        FL, FR, RL, RR, s = parse_weights(frame)
        tier = fr_battery_tier_from_frame_ascii(s)

        key = (FL, FR, RL, RR, tier)
        if key != last:
            last = key
            print(f"FL {FL:4d}  FR {FR:4d}  RL {RL:4d}  RR {RR:4d}   | FR batt tier: {tier}   RAW: {s}")

        time.sleep(0.1)

except KeyboardInterrupt:
    pass
finally:
    dll.CH375CloseDevice(IDX)
    print("\nClosed.")
