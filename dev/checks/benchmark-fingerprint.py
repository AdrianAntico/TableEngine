"""Compare two installed releases. Run from an empty output directory.

python benchmark-fingerprint.py --rscript Rscript --r-libs OLD NEW --py-libs OLD NEW
The driver needs Python with Polars and R with data.table, jsonlite and bit64.
Each host runs separately. File checks run outside timed trials.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import statistics
import struct
import subprocess
import sys
import time


def python_worker(lib, action, prefix=None, saved=None):
    sys.path.insert(0, str(Path(lib).resolve()))
    import polars as pl
    import tableengine as te

    assert Path(te.__file__).resolve().is_relative_to(Path(lib).resolve())
    def panel():
        return pl.DataFrame({f"x{i}": [j + i / 7 for j in range(10000)] for i in range(8)})

    if action == "trace":
        # Time non-overlapping stages during the public constructor call.
        import importlib
        module = importlib.import_module("tableengine.table")
        d = panel()
        te.Table(d.head(3))
        stages = ("_as_frame", "_choose_theme", "_blank_presentation",
                  "_frame_payload", "_own_frame", "_digest")
        for stage in stages:
            fn = getattr(module, stage)
            def timed(*args, _fn=fn, _stage=stage, **kwargs):
                start = time.perf_counter()
                result = _fn(*args, **kwargs)
                row[_stage] = (time.perf_counter() - start) * 1000
                return result
            setattr(module, stage, timed)
        trials = []
        for trial in range(9):
            row = {}
            start = time.perf_counter()
            table = te.Table(d)
            row["total"] = (time.perf_counter() - start) * 1000
            row["remaining"] = row["total"] - sum(row[k] for k in stages)
            trials.append(row)
        print(json.dumps(trials))
        return

    if action == "time":
        d = panel()
        te.Table(d.head(3))
        start = time.perf_counter()
        table = te.Table(d)
        elapsed = time.perf_counter() - start
        print(json.dumps(dict(seconds=elapsed, fingerprint=te.values_digest(table))))
        return

    if action == "save":
        x = [-0.0, 0.0, 1 + 2**-52, 0.1 + 0.2, 0.3, -1 / 7, None, 1e-200] * 16
        table = te.Table(pl.DataFrame(dict(x=x, id=[2**53 + 1, -42] * 64,
                                           name=['quote,"', None] * 64)))
    elif action == "panel":
        table = te.Table(panel())
    else:
        table = te.Open(saved)
    te.Save(table, prefix + ".json")
    te.Export(table, prefix + ".csv", format="csv")
    print(te.values_digest(table))


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rscript", default="Rscript")
    parser.add_argument("--r-libs", nargs=2, required=True)
    parser.add_argument("--py-libs", nargs=2, required=True)
    args = parser.parse_args()
    script = Path(__file__).resolve()
    commands = {}
    for tag, rlib, pylib in zip(("before", "after"), args.r_libs, args.py_libs):
        commands["R", tag] = [args.rscript, script.with_suffix(".R"), Path(rlib).resolve()]
        commands["Python", tag] = [sys.executable, script, "worker", Path(pylib).resolve()]

    def invoke(host, tag, *operation):
        result = subprocess.run(commands[host, tag] + list(operation), capture_output=True,
                                text=True, check=True)
        return result.stdout.strip()

    receipts = {}
    panel_receipts = {}
    times = []
    for host in ("R", "Python"):
        for trial in range(7):
            for tag in (("before", "after") if trial % 2 == 0 else ("after", "before")):
                record = json.loads(invoke(host, tag, "time"))
                times.append(dict(host=host, version=tag, trial=trial+1, **record))
        assert len({x["fingerprint"] for x in times if x["host"] == host}) == 1

        for tag in ("before", "after"):
            prefix = f"{host}-{tag}"
            fingerprint = invoke(host, tag, "save", prefix)
            original = f"{host}-before"
            for source in {original, prefix}:
                reopened = prefix + "-from-" + source
                assert invoke(host, tag, "open", reopened, source + ".json") == fingerprint
                for ext in (".json", ".csv"):
                    assert Path(reopened + ext).read_bytes() == Path(original + ext).read_bytes()
            with open(prefix + ".csv", newline="", encoding="utf-8-sig") as file:
                rows = list(csv.DictReader(file))
            assert len(rows) == 128
            expected = [-0.0, 0.0, 1 + 2**-52, 0.1 + 0.2, 0.3, -1/7, None, 1e-200]
            for i, row in enumerate(rows):
                value = expected[i % 8]
                if value is None:
                    assert row["x"] == ""
                else:
                    assert struct.pack("<d", float(row["x"])) == struct.pack("<d", value)
                assert int(row["id"]) == (2**53 + 1 if i % 2 == 0 else -42)
                assert row["name"] == ('quote,"' if i % 2 == 0 else "")
            receipts[prefix] = {"fingerprint": fingerprint, **{
                ext: hashlib.sha256(Path(prefix + "." + ext).read_bytes()).hexdigest()
                for ext in ("json", "csv")}}
        for ext in ("json", "csv", "fingerprint"):
            assert receipts[f"{host}-before"][ext] == receipts[f"{host}-after"][ext]

    for host in ("R", "Python"):
        previous = host + "-panel-before"
        current = host + "-panel-after"
        restored = current + "-reopened"
        fp = invoke(host, "before", "panel", previous)
        assert invoke(host, "after", "panel", current) == fp
        assert invoke(host, "after", "open", restored, previous + ".json") == fp
        panel_receipts[host] = {"fingerprint": fp}
        for ext in (".csv", ".json"):
            original = Path(previous + ext).read_bytes()
            assert original == Path(current + ext).read_bytes() == Path(restored + ext).read_bytes()
            panel_receipts[host][ext[1:]] = hashlib.sha256(original).hexdigest()
        with open(restored + ".csv", newline="", encoding="utf-8-sig") as file:
            count = 0
            for row_index, row in enumerate(csv.DictReader(file)):
                for col in range(8):
                    assert float(row[f"x{col}"]) == row_index + col / 7
                    count += 1
            assert count == 80000

    assert len({row["fingerprint"] for row in times}) == 1
    assert len({row["fingerprint"] for row in receipts.values()}) == 1
    for reader, writer in (("R", "Python"), ("Python", "R")):
        prefix = f"{reader}-from-{writer}"
        expected = receipts[f"{reader}-before"]
        assert invoke(reader, "after", "open", prefix, writer + "-after.json") == expected["fingerprint"]
        for ext in ("csv", "json"):
            assert hashlib.sha256(Path(prefix + "." + ext).read_bytes()).hexdigest() == expected[ext]

    medians = {host: {tag: statistics.median(x["seconds"] for x in times
               if x["host"] == host and x["version"] == tag) for tag in ("before","after")}
               for host in ("R","Python")}
    report = dict(rows=10000, numeric_columns=8, clock="Table only, warmed package, fresh process",
                  trials=times, median_seconds=medians, precision_fixture=receipts,
                  cross_host_reopen_verified=True, full_panel=panel_receipts)
    Path("fingerprint-results.json").write_text(json.dumps(report, indent=2)+"\n")
    print(medians)


if __name__ == "__main__":
    if sys.argv[1:2] == ["worker"]:
        python_worker(*sys.argv[2:])
    else:
        run()
