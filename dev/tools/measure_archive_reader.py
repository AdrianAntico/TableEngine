"""Measure UTF-8 archive restoration against a temporary-file round trip."""
import json
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter

import polars as pl
import tableengine as te


def file_reader(wire):
    with TemporaryDirectory() as folder:
        path = Path(folder) / "panel.json"
        path.write_bytes(wire)
        return te.Open(path)


def measure(rows):
    source = te.Table(pl.DataFrame({
        "invoice": [2**55 + i for i in range(rows)],
        "district": ["East", "West", "Central", "North"] * (rows // 4),
        "amount": [None if i % 13 == 1 else -i / 3.0 for i in range(rows)],
    }))
    wire = te.ArchiveBytes(source)
    trials = []
    for i in range(6):
        pair = {}
        for reader in (file_reader, te.OpenBytes)[::1 if i % 2 == 0 else -1]:
            start = perf_counter()
            results = [reader(wire) for _ in range(30)]
            pair[reader.__name__] = round(1000 * (perf_counter() - start), 2)
            for table in results:
                assert table["values_digest"] == source["values_digest"]
                assert te.ArchiveBytes(table) == wire
            del results
        trials.append(pair)
    return dict(rows=rows, bytes=len(wire), restores=30, trials_ms=trials,
                paired_saving_ms=median(p["file_reader"] - p["OpenBytes"] for p in trials))


if __name__ == "__main__":
    print(json.dumps([measure(n) for n in (16, 4096)], indent=2))
