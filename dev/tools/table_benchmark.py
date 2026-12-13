"""Time TableEngine building one table and writing one HTML file.

Two columns, then one Export. This harness does not import another table
library. A trial that runs longer than 900 seconds is recorded as a timeout,
and that size is not repeated. Results land in table-results.json beside
this file: versions, bytes, and every run.
"""
from __future__ import annotations

import json
import platform
import subprocess
import sys
import time
from pathlib import Path

OUT = Path(__file__).resolve().parent / "table-results.json"
SIZES = (1_000, 100_000, 1_000_000)
TRIALS = 3
LIMIT_SECONDS = 900

WORKER = r"""
import json, sys, time
from pathlib import Path
import polars as pl
import tableengine as te
rows = int(sys.argv[1])
dest = Path(sys.argv[2])
started = time.perf_counter()
frame = pl.DataFrame({
    "row": pl.int_range(0, rows, eager=True, dtype=pl.Int64),
    "label": pl.int_range(0, rows, eager=True).cast(pl.Utf8),
})
table = te.Table(frame, title=f"{rows} rows")
te.Export(table, dest)
elapsed = time.perf_counter() - started
print(json.dumps({"seconds": elapsed, "bytes": dest.stat().st_size}))
dest.unlink()
"""


def one_trial(rows, dest):
    completed = subprocess.run(
        [sys.executable, "-c", WORKER, str(rows), str(dest)],
        capture_output=True,
        text=True,
        timeout=LIMIT_SECONDS,
    )
    if completed.returncode != 0:
        raise SystemExit(completed.stderr[-4000:] or completed.stdout[-4000:])
    line = completed.stdout.strip().splitlines()[-1]
    return json.loads(line)


def main():
    root = Path(__file__).resolve().parents[2]
    version = "2.0.0"
    for line in (root / "pyproject.toml").read_text(encoding="utf-8").splitlines():
        if line.startswith("version"):
            version = line.split("=", 1)[1].strip().strip('"')
    results = {
        "measured": "2026-12-13",
        "what": "One TableEngine table of two columns, then one HTML export.",
        "limit_seconds": LIMIT_SECONDS,
        "host": {
            "system": platform.platform(),
            "python": platform.python_version(),
            "tableengine": version,
        },
        "runs": [],
        "summary": [],
    }
    for rows in SIZES:
        seconds = []
        sizes = []
        timed_out = False
        for trial in range(1, TRIALS + 1):
            dest = OUT.with_name(f"_table_{rows}.html")
            try:
                measured = one_trial(rows, dest)
            except subprocess.TimeoutExpired:
                dest.unlink(missing_ok=True)
                results["runs"].append({
                    "rows": rows,
                    "trial": trial,
                    "seconds": None,
                    "bytes": None,
                    "timeout": True,
                })
                OUT.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
                print(f"{rows} trial {trial}: timeout after {LIMIT_SECONDS}s", flush=True)
                timed_out = True
                break
            finally:
                if dest.exists():
                    dest.unlink()
            seconds.append(measured["seconds"])
            sizes.append(measured["bytes"])
            results["runs"].append({
                "rows": rows,
                "trial": trial,
                "seconds": measured["seconds"],
                "bytes": measured["bytes"],
            })
            OUT.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
            print(f"{rows} trial {trial}: {measured['seconds']:.3f}s {measured['bytes']} bytes", flush=True)
        item = {"rows": rows, "seconds": seconds, "bytes": sizes}
        if timed_out:
            item["timeout"] = True
        results["summary"].append(item)
        OUT.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
        if timed_out:
            break
    print(OUT)


if __name__ == "__main__":
    started = time.perf_counter()
    main()
    print(f"finished in {time.perf_counter() - started:.1f}s")
