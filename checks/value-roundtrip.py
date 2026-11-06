"""Cross-language table values: doubles, large integers, and timestamps.

The file bytes do not have to match. The admitted values and values_digest do.
"""
import json
import struct
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import polars as pl


def main(python_target, r_library, output, rscript):
    target = Path(python_target).resolve()
    sys.path.insert(0, str(target))
    import tableengine as te

    assert Path(te.__file__).resolve().is_relative_to(target)
    out = Path(output).resolve()
    out.mkdir(parents=True)
    neighbor = 1 + 2**-52
    near = 0.1 + 0.2
    amount = pl.Series(
        "amount",
        [1.0, neighbor, near, 0.3, float(2**53), float(2**53 + 2), -0.0],
        dtype=pl.Float64,
    )
    numbers = te.Table(pl.DataFrame({"amount": amount}))
    integers = te.Table(pl.DataFrame({"n": [1, 2**53, 2**53 + 1, -(2**63)]}))
    early = datetime(2020, 1, 1, 0, 0, 0, 1000, tzinfo=timezone.utc)
    later = datetime(2020, 1, 1, 0, 0, 0, 2000, tzinfo=timezone.utc)
    stamps = te.Table(pl.DataFrame({"when": [early, later]}))
    te.Save(numbers, out / "py-numbers.json")
    te.Save(integers, out / "py-integers.json")
    te.Save(stamps, out / "py-stamps.json")
    (out / "py-digests.txt").write_text(
        "\n".join([te.values_digest(numbers), te.values_digest(integers), te.values_digest(stamps)]) + "\n",
        encoding="utf-8",
    )
    r_file = out / "value-roundtrip.R"
    r_file.write_text(
        "\n".join([
            "args <- commandArgs(TRUE)",
            ".libPaths(c(args[[1]], .libPaths()))",
            "library(TableEngine)",
            "out <- args[[2]]",
            "numbers <- Open(file.path(out, 'py-numbers.json'))",
            "stopifnot(identical(numbers$columns$amount[[2]], 1 + 2^-52))",
            "stopifnot(identical(numbers$columns$amount[[3]], 0.1 + 0.2))",
            "stopifnot(identical(numbers$columns$amount[[4]], 0.3))",
            "stopifnot(identical(numbers$columns$amount[[5]], 2^53))",
            "stopifnot(identical(numbers$columns$amount[[6]], 2^53 + 2))",
            "stopifnot(identical(numbers$columns$amount[[7]], -0))",
            "stopifnot(!identical(numbers$columns$amount[[2]], numbers$columns$amount[[1]]))",
            "integers <- Open(file.path(out, 'py-integers.json'))",
            "stopifnot(identical(integers$columns$n[[1]], 1L))",
            "stopifnot(identical(integers$columns$n[[2]], '9007199254740992'))",
            "stopifnot(identical(integers$columns$n[[3]], '9007199254740993'))",
            "stopifnot(identical(integers$columns$n[[4]], '-9223372036854775808'))",
            "stamps <- Open(file.path(out, 'py-stamps.json'))",
            "stopifnot(!identical(stamps$columns$when[[1]], stamps$columns$when[[2]]))",
            "stopifnot(grepl('000+00:00', stamps$columns$when[[1]], fixed=TRUE))",
            "Save(numbers, file.path(out, 'r-numbers.json'))",
            "Save(integers, file.path(out, 'r-integers.json'))",
            "Save(stamps, file.path(out, 'r-stamps.json'))",
            "made <- Table(data.table::data.table(amount=c(1, 1 + 2^-52, 0.1 + 0.2, 0.3, 2^53, 2^53 + 2, -0)))",
            "Save(made, file.path(out, 'r-made-numbers.json'))",
            "writeLines(c(values_digest(numbers), values_digest(integers), values_digest(stamps), values_digest(made)), file.path(out, 'r-digests.txt'), useBytes=TRUE)",
            "cat('PASS R values\\n')",
            "",
        ]),
        encoding="utf-8",
    )
    subprocess.run([rscript, str(r_file), str(Path(r_library).resolve()), str(out)], check=True)
    reopened = te.Open(out / "r-numbers.json")
    assert all(
        struct.pack("<d", left) == struct.pack("<d", right)
        for left, right in zip(numbers["columns"]["amount"], reopened["columns"]["amount"])
    )
    assert te.values_digest(reopened) == te.values_digest(numbers)
    ints = te.Open(out / "r-integers.json")
    assert ints["columns"]["n"] == [1, 2**53, 2**53 + 1, -(2**63)]
    assert te.values_digest(ints) == te.values_digest(integers)
    when = te.Open(out / "r-stamps.json")
    assert when["columns"]["when"] == stamps["columns"]["when"]
    made = te.Open(out / "r-made-numbers.json")
    assert all(
        struct.pack("<d", left) == struct.pack("<d", right)
        for left, right in zip(numbers["columns"]["amount"], made["columns"]["amount"])
    )
    r_digests = (out / "r-digests.txt").read_text(encoding="utf-8").splitlines()
    py_digests = (out / "py-digests.txt").read_text(encoding="utf-8").splitlines()
    assert r_digests[:3] == py_digests
    assert r_digests[3] == te.values_digest(made) == te.values_digest(numbers)
    print(json.dumps({"python_to_r_to_python": True, "r_to_python": True, "digests_equal": True}))


if __name__ == "__main__":
    main(*sys.argv[1:5])
