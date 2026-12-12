"""One fresh-process trial. Usage: python dev/checks/presentation-memory.py MODE DEST WORK.

closure repeats the 100,000-row cold path in dev/checks/performance.py once.
Memory is read after the timed section. This script does not call gc.
"""
import json
import sys
import time
import ctypes
from ctypes import wintypes
from pathlib import Path

import polars as pl
import tableengine as te


class _ProcessMemoryCounters(ctypes.Structure):
    _fields_ = [
        ("cb", wintypes.DWORD),
        ("PageFaultCount", wintypes.DWORD),
        ("PeakWorkingSetSize", ctypes.c_size_t),
        ("WorkingSetSize", ctypes.c_size_t),
        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
        ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
        ("PagefileUsage", ctypes.c_size_t),
        ("PeakPagefileUsage", ctypes.c_size_t),
    ]


def process_memory():
    counters = _ProcessMemoryCounters()
    counters.cb = ctypes.sizeof(_ProcessMemoryCounters)
    current = ctypes.windll.kernel32.GetCurrentProcess
    current.restype = wintypes.HANDLE
    info = ctypes.windll.psapi.GetProcessMemoryInfo
    info.argtypes = [wintypes.HANDLE, ctypes.POINTER(_ProcessMemoryCounters), wintypes.DWORD]
    info.restype = wintypes.BOOL
    if not info(current(), ctypes.byref(counters), counters.cb):
        raise OSError("GetProcessMemoryInfo failed")
    return counters.WorkingSetSize, counters.PeakWorkingSetSize


def once(fn):
    start = time.perf_counter()
    value = fn()
    return value, time.perf_counter() - start


def bench_frame(rows):
    return pl.DataFrame({
        "id": [f"r{i}" for i in range(rows)],
        "region": ["North" if i % 2 == 0 else "South" for i in range(rows)],
        "period": ["2024" if i % 3 else "2025" for i in range(rows)],
        "amount": [None if i % 17 == 0 else i % 50 for i in range(rows)],
    })


def main():
    mode, dest, work = sys.argv[1:]
    rows = 100_000
    frame = bench_frame(rows)
    work = Path(work)
    work.mkdir(parents=True, exist_ok=True)
    if mode == "presentation":
        def present():
            table = te.Table(frame, title="Supplied counts", ColumnStyleParams=te.ColumnStyleParams("amount", header="Visits"))
            return table, te.Update(table, theme="studio")
        (table, updated), seconds = once(present)
        assert table["authoring"] is None
        assert te.values_digest(table) == te.values_digest(updated)
        assert te.Inspect(table)["theme"] == "nocturne"
        assert te.Inspect(updated)["theme"] == "studio"
        assert te.Inspect(updated)["nrow"] == rows
        result = {"mode": mode, "rows": rows, "seconds": seconds}
    elif mode == "authoring":
        table, seconds = once(lambda: te.Table(
            frame,
            title="Supplied counts",
            Authoring=te.Authoring(
                "bench", "id", ["id"], ["Synthetic benchmark r1"],
                ["Supplied values. Missing is not zero."],
                field={"amount": {"unit": "visits", "definition": "Supplied count"}},
            ),
        ))
        document = te.authoring_document(table)
        assert len(document["sources"][0]["rows"]) == rows
        result = {"mode": mode, "rows": rows, "seconds": seconds, "revision": document["revision"]}
    elif mode == "closure":
        source, build_s = once(lambda: te.dataset(
            frame, id="bench", key="id", grain=["id"], lineage=["Synthetic benchmark r1"],
            qualifications=["Supplied values. Missing is not zero."],
            field={"amount": {"unit": "visits", "definition": "Supplied count"}},
        ))
        document, document_s = once(lambda: te.document([source], id="bench"))
        edited, edit_s = once(lambda: te.command(document, expected_revision=0, operation_id="group", mode="grouped", rows=["region"]))
        reduction = te.pivot_measure("amount", "sum", authority="Benchmark owner authorized a sum", missing="exclude")
        proposal, pivot_propose_s = once(lambda: te.propose_pivot(
            edited, rows=["region"], columns=["period"], pivot_measure=[reduction],
            expected_revision=edited["revision"], operation_id="pivot", rows_are_disjoint=True,
            totals=[{"rows_depth": 0, "columns_depth": 0}],
        ))
        pivoted, pivot_commit_s = once(lambda: te.commit_proposal(edited, proposal))
        plan, preview_s = once(lambda: te.preview(pivoted))
        path = work / "bench-100000.json"
        _, save_s = once(lambda: te.save_document(pivoted, path))
        reopened, reopen_s = once(lambda: te.load_document(path))
        assert reopened == pivoted
        assert len(plan["pivot"]) == 5
        missing = sum(row["values"]["amount"]["type"] == "missing" for row in source["rows"])
        assert missing == 5883
        result = {
            "mode": mode, "rows": rows, "seconds": reopen_s, "build_s": build_s, "document_s": document_s,
            "edit_s": edit_s, "pivot_propose_s": pivot_propose_s, "pivot_commit_s": pivot_commit_s,
            "preview_s": preview_s, "save_s": save_s, "reopen_s": reopen_s,
            "pivot_cells": len(plan["pivot"]), "missing_source_cells": missing,
        }
    else:
        raise SystemExit("MODE")
    working_set, peak = process_memory()
    result["working_set_bytes"] = working_set
    result["peak_working_set_bytes"] = peak
    Path(dest).parent.mkdir(parents=True, exist_ok=True)
    Path(dest).write_text(json.dumps(result), encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
