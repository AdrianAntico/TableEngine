"""Fresh-process identity retention.

Traced Python allocations are the object-retention measurement. The process
working set is reported beside them and is not required to fall after collection.
"""
import ctypes
import gc
import json
import sys
import tracemalloc

import polars as pl

import tableengine as te
from tableengine import core


class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
    _fields_ = [
        ("cb", ctypes.c_ulong),
        ("PageFaultCount", ctypes.c_ulong),
        ("PeakWorkingSetSize", ctypes.c_size_t),
        ("WorkingSetSize", ctypes.c_size_t),
        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
        ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
        ("PagefileUsage", ctypes.c_size_t),
        ("PeakPagefileUsage", ctypes.c_size_t),
    ]


def working_set():
    """Resident bytes. Windows uses the process working set; Linux uses VmRSS."""
    if sys.platform == "win32":
        try:
            psapi = ctypes.WinDLL("psapi")
            kernel = ctypes.WinDLL("kernel32")
            psapi.GetProcessMemoryInfo.argtypes = [ctypes.c_void_p, ctypes.POINTER(PROCESS_MEMORY_COUNTERS), ctypes.c_ulong]
            psapi.GetProcessMemoryInfo.restype = ctypes.c_int
            counters = PROCESS_MEMORY_COUNTERS()
            counters.cb = ctypes.sizeof(counters)
            if not psapi.GetProcessMemoryInfo(kernel.GetCurrentProcess(), ctypes.byref(counters), counters.cb):
                return None
            return int(counters.WorkingSetSize)
        except OSError:
            return None
    try:
        with open("/proc/self/status", encoding="utf-8") as handle:
            for line in handle:
                if line.startswith("VmRSS:"):
                    return int(line.split()[1]) * 1024
    except OSError:
        return None
    return None


def main():
    tracemalloc.start()
    te.clear_runtime_cache()
    payload = "x" * 2_000_000
    document = te.document([
        te.dataset(pl.DataFrame({"id": ["a1"], "note": [payload]}), id="s", key="id", grain=["id"], lineage=["owner"], qualifications=["supplied"])
    ])
    te.validate(document)
    held = {
        "traced_bytes": tracemalloc.get_traced_memory()[0],
        "working_set_bytes": working_set(),
        "identity": core.identity_cache_info(),
    }
    del document, payload
    gc.collect()
    released = {
        "traced_bytes": tracemalloc.get_traced_memory()[0],
        "working_set_bytes": working_set(),
        "identity": core.identity_cache_info(),
    }
    json.dump({"python": sys.version.split()[0], "held": held, "released": released}, sys.stdout, indent=2)
    sys.stdout.write("\n")
    if released["identity"]["identity_bytes"] >= 2_000_000:
        raise SystemExit("identity receipt retained the payload")
    if released["traced_bytes"] > held["traced_bytes"] * 0.5 and released["identity"]["identity_entries"] != 0:
        raise SystemExit("traced allocations stayed with a live receipt")


if __name__ == "__main__":
    main()
