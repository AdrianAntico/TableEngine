"""Run three fresh processes per workload, R first and then Python.

Usage: python dev/checks/run-presentation-memory.py R_LIBRARY PYTHON_TARGET OUTPUT_DIR [RSCRIPT] [MODES]

MODES is a comma-separated subset of presentation,authoring,closure.
The default is all three. R still finishes before Python.
"""
import json
import os
import subprocess
import sys
from pathlib import Path


def median(values):
    ordered = sorted(values)
    return ordered[len(ordered) // 2]


def summarize(samples, key):
    values = [sample[key] for sample in samples]
    return {"trials": values, "median": median(values)}


def run(command, env):
    completed = subprocess.run(command, check=True, env=env, capture_output=True, text=True)
    return completed


def collect(language, command_for, output, env, modes):
    grouped = {}
    for mode in modes:
        samples = []
        for trial in range(3):
            dest = output / language / f"{mode}-{trial}.json"
            work = output / language / f"{mode}-{trial}"
            if dest.exists():
                raise SystemExit(f"exists: {dest}")
            run(command_for(mode, dest, work), env)
            samples.append(json.loads(dest.read_text(encoding="utf-8")))
        grouped[mode] = {
            "seconds": summarize(samples, "seconds"),
            "working_set_bytes": summarize(samples, "working_set_bytes"),
            "peak_working_set_bytes": summarize(samples, "peak_working_set_bytes"),
        }
        if mode == "closure":
            grouped[mode]["reopen_s"] = summarize(samples, "reopen_s")
            grouped[mode]["pivot_cells"] = samples[-1]["pivot_cells"]
            grouped[mode]["missing_source_cells"] = samples[-1]["missing_source_cells"]
    return grouped


def main():
    library = Path(sys.argv[1]).resolve()
    target = Path(sys.argv[2]).resolve()
    output = Path(sys.argv[3]).resolve()
    rscript = sys.argv[4] if len(sys.argv) > 4 else "Rscript"
    modes = tuple(sys.argv[5].split(",")) if len(sys.argv) > 5 else ("presentation", "authoring", "closure")
    allowed = {"presentation", "authoring", "closure"}
    if not modes or any(mode not in allowed for mode in modes):
        raise SystemExit(f"modes must be a subset of {sorted(allowed)}")
    root = Path(__file__).resolve().parents[2]
    if output.exists():
        raise SystemExit(f"exists: {output}")
    output.mkdir(parents=True)
    r_env = os.environ.copy()
    r_report = collect(
        "r",
        lambda mode, dest, work: [rscript, str(root / "dev" / "checks" / "presentation-memory.R"), mode, str(dest), str(library), str(work)],
        output,
        r_env,
        modes,
    )
    py_env = os.environ.copy()
    py_env["PYTHONDONTWRITEBYTECODE"] = "1"
    py_env["PYTHONPATH"] = str(target)
    py_report = collect(
        "python",
        lambda mode, dest, work: [sys.executable, str(root / "dev" / "checks" / "presentation-memory.py"), mode, str(dest), str(work)],
        output,
        py_env,
        modes,
    )
    note = (
        "Each trial is a new process. R finished before Python started. "
        "gc() was not called. presentation is Table, one theme Update, and Inspect checks outside the timer. "
        "authoring is Table(Authoring=) for the same 100,000-row frame. "
        "closure repeats dev/checks/performance.R and dev/checks/performance.py at 100,000 rows once per process; "
        "its seconds field is the reopen. These working sets are not the published in-process multi-size figures."
    )
    if modes != ("presentation", "authoring", "closure"):
        note += " This file measured only: " + ",".join(modes) + "."
    for language, report in (("r", r_report), ("python", py_report)):
        payload = {"package_version": "2.0.1", "rows": 100000, "protocol": note, "workloads": report}
        text = json.dumps(payload, indent=2) + "\n"
        (output / f"{language}-2.0.1-fresh-process.json").write_text(text, encoding="utf-8", newline="\n")
        print(language)
        print(text)


if __name__ == "__main__":
    main()
