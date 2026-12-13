"""Resident and columnar sources keep the same scientific results around 4,000 rows."""
import polars as pl
import pytest

import tableengine as te
from tableengine.columns import ColumnRows
from tableengine.core import _identity
from tableengine.pivot import _reduce_groups, _scope_keys
from tableengine.representations import hierarchy_index


def _frame(n):
    amount = [None if i % 17 == 0 else i % 50 for i in range(n)]
    rate = [1.5] * n
    rate[3 % n] = -0.0
    rate[4 % n] = None
    flag = [True if i % 2 == 0 else False for i in range(n)]
    flag[5 % n] = None
    note = ["plain"] * n
    note[0] = "caf\u00e9"
    return pl.DataFrame({
        "id": [f"r{i:04d}" for i in range(n)],
        "region": ["North" if i % 2 == 0 else "South" for i in range(n)],
        "period": ["2024" if i % 3 else "2025" for i in range(n)],
        "when": ["2024-01-15"] * n,
        "amount": amount,
        "rate": rate,
        "flag": flag,
        "note": note,
    })


def _document(n):
    source = te.dataset(
        _frame(n), id="observations", key="id", grain=["id"],
        lineage=["owner"], qualifications=["supplied"],
    )
    return te.document([source], id="boundary")


def _sums(document):
    reduction = te.pivot_measure("amount", "sum", authority="Owner authorized a sum", missing="exclude")
    proposal = te.propose_pivot(
        document, rows=["region"], columns=["period"], pivot_measure=[reduction],
        expected_revision=document["revision"], operation_id="pivot", rows_are_disjoint=True,
        totals=[{"rows_depth": 0, "columns_depth": 0}],
    )
    pivoted = te.commit_proposal(document, proposal)
    found = {}
    for row in te.preview(pivoted, limit=20)["pivot"]:
        if row["kind"] != "detail":
            continue
        found[(row["coordinates"]["region"]["raw"], row["coordinates"]["period"]["raw"])] = (
            float(row["values"]["amount"]["raw"]), row["observation_count"],
        )
    return found


def _oracle(n):
    frame = _frame(n)
    out = {}
    grouped = frame.group_by(["region", "period"]).agg(
        pl.col("amount").sum().alias("total"),
        pl.len().alias("observations"),
    )
    for region, period, total, observations in grouped.iter_rows():
        out[(region, period)] = (float(total), observations)
    return out


@pytest.mark.parametrize("n", [3999, 4000, 4001])
def test_storage_and_pivot_agree_with_the_frame(n):
    document = _document(n)
    rows = document["sources"][0]["rows"]
    assert isinstance(rows, ColumnRows) is (n > 4000)
    assert document["sources"][0]["id"] == "observations"
    assert document["sources"][0]["lineage"] == ["owner"]
    assert document["sources"][0]["grain"] == ["id"]
    if isinstance(rows, ColumnRows):
        missing = rows.columns["amount"][0].count("missing")
        assert rows.id_raw[0] == "r0000"
        assert rows.columns["note"][1][0] == "caf\u00e9"
        assert rows.columns["rate"][1][3] == "-0"
        assert rows.columns["flag"][0][5] == "missing"
        assert rows.columns["when"][1][0] == "2024-01-15"
        assert rows.columns["flag"][1][0] == "true"
    else:
        missing = sum(row["values"]["amount"]["type"] == "missing" for row in rows)
        assert rows[0]["values"]["note"]["raw"] == "caf\u00e9"
        assert rows[3]["values"]["rate"]["raw"] == "-0"
        assert rows[5]["values"]["flag"]["type"] == "missing"
        assert rows[0]["values"]["when"]["raw"] == "2024-01-15"
        assert rows[0]["values"]["flag"]["raw"] == "true"
    assert missing == sum(i % 17 == 0 for i in range(n))
    assert _sums(document) == _oracle(n)


def test_columnar_scope_and_reduction_match_materialized_rows():
    rows = _document(4001)["sources"][0]["rows"]
    plain = rows.materialize()
    for dims in ([], ["region"], ["region", "period"]):
        column_keys, column_reps = _scope_keys(rows, dims)
        plain_keys, plain_reps = _scope_keys(plain, dims)
        assert column_keys == plain_keys
        assert column_reps == plain_reps
    keys, _reps = _scope_keys(rows, ["region", "period"])
    for method, field in (("sum", "amount"), ("count", "amount"), ("distinct_count", "region")):
        measure = te.pivot_measure(field, method, authority="Owner authorized the reduction", missing="exclude")
        assert _reduce_groups(rows, keys, measure) == _reduce_groups(plain, keys, measure)


def test_suppressed_and_non_numeric_measures_use_the_same_refusal():
    document = _document(4001)
    rows = document["sources"][0]["rows"]
    rows[0]["values"]["amount"] = te.suppressed("withheld")
    plain = rows.materialize()
    keys, _reps = _scope_keys(rows, ["region"])
    plain_keys, _plain_reps = _scope_keys(plain, ["region"])
    measure = te.pivot_measure("amount", "sum", authority="Owner authorized a sum", missing="exclude")
    with pytest.raises(te.TableError, match="PIVOT_SUPPRESSED_INPUT"):
        _reduce_groups(rows, keys, measure)
    with pytest.raises(te.TableError, match="PIVOT_SUPPRESSED_INPUT"):
        _reduce_groups(plain, plain_keys, measure)
    rows[0]["values"]["amount"] = {"type": "integer", "raw": "9007199254740993"}
    plain = rows.materialize()
    with pytest.raises(te.TableError, match="PIVOT_INTEGER_PRECISION"):
        _reduce_groups(rows, _scope_keys(rows, ["region"])[0], measure)
    with pytest.raises(te.TableError, match="PIVOT_INTEGER_PRECISION"):
        _reduce_groups(plain, _scope_keys(plain, ["region"])[0], measure)
    text = te.pivot_measure("note", "sum", authority="Owner authorized a sum", missing="exclude")
    restored = _document(4001)["sources"][0]["rows"]
    copied = restored.materialize()
    with pytest.raises(te.TableError, match="PIVOT_BINARY64_INPUT_REQUIRED"):
        _reduce_groups(restored, _scope_keys(restored, ["region"])[0], text)
    with pytest.raises(te.TableError, match="PIVOT_BINARY64_INPUT_REQUIRED"):
        _reduce_groups(copied, _scope_keys(copied, ["region"])[0], text)


def test_filter_revision_window_and_reopen_keep_the_rows(tmp_path):
    document = _document(4001)
    before = _identity(document)[0]
    assert before is not None
    document["sources"][0]["rows"][1]["values"]["note"]["raw"] = "edited"
    assert _identity(document) == (None, None)
    te.validate(document)
    assert _identity(document)[0] not in (None, before)
    with pytest.raises(te.TableError, match="STALE_REVISION"):
        te.command(document, expected_revision=9, operation_id="stale", mode="grouped", rows=["region"])
    filtered = te.command(
        document, expected_revision=0, operation_id="keep",
        filter_spec=[te.filter_spec("region", "North")],
    )
    assert te.preview(filtered)["matched"] == sum(i % 2 == 0 for i in range(4001))
    grouped = te.command(document, expected_revision=0, operation_id="group", mode="grouped", rows=["region"])
    assert grouped["layout"]["mode"] == "grouped"
    assert "rows" in grouped["layout"]["supplied"]
    assert "mode" in grouped["layout"]["supplied"]
    restored = te.command(grouped, expected_revision=grouped["revision"], operation_id="back", action="undo")
    assert restored["layout"]["mode"] == "records"
    with pytest.raises(te.TableError, match="REMOTE_SOURCE_REQUIRED"):
        te.window_fetch(document, resolvers={}, request_id="resident")
    assert te.preview(document)["matched"] == 4001
    digest = te.portable_digest(document)
    path = tmp_path / "boundary.json"
    te.save_document(document, path)
    opened = te.load_document(path)
    assert isinstance(opened["sources"][0]["rows"], ColumnRows)
    assert te.portable_digest(opened) == digest
    assert opened["sources"][0]["lineage"] == ["owner"]
    assert opened["sources"][0]["rows"].columns["note"][1][0] == "caf\u00e9"
    assert opened["sources"][0]["rows"].columns["rate"][1][3] == "-0"
    assert opened["sources"][0]["rows"].columns["amount"][0].count("missing") == sum(i % 17 == 0 for i in range(4001))
    assert _sums(opened) == _oracle(4001)


def _tree(n):
    ident = [f"r{i:04d}" for i in range(n)]
    parent = [None if i == 0 else ident[0] for i in range(n)]
    return pl.DataFrame({
        "id": ident,
        "parent": parent,
        "amount": list(range(n)),
    })


def _hierarchy(n):
    source = te.dataset(
        _tree(n), id="observations", key="id", grain=["id"],
        lineage=["owner"], qualifications=["supplied"],
    )
    return te.document([source], id="tree")


@pytest.mark.parametrize("n", [12, 4001])
def test_hierarchy_matches_materialized_rows_and_refuses_a_cycle(n):
    document = _hierarchy(n)
    source = document["sources"][0]
    from tableengine.core import canonical
    _rows, parents, levels = hierarchy_index(source, "parent")
    plain_rows = source["rows"].materialize() if isinstance(source["rows"], ColumnRows) else list(source["rows"])
    _plain_rows, plain_parents, plain_levels = hierarchy_index({"fields": source["fields"], "rows": plain_rows}, "parent")
    assert parents == plain_parents
    assert levels == plain_levels
    root = canonical(source["rows"][0]["id"])
    child = canonical(source["rows"][1]["id"])
    assert levels[root] == 0
    assert levels[child] == 1
    assert parents[child] == root
    shown = te.command(document, expected_revision=0, operation_id="tree", mode="hierarchy", parent_field="parent")
    preview = te.preview(shown)
    assert preview["hierarchy"][0]["level"] == 0
    assert preview["hierarchy"][1]["level"] == 1
    cycled = _hierarchy(n)
    cycled["sources"][0]["rows"][1]["values"]["parent"] = te.cell(f"r{2:04d}")
    cycled["sources"][0]["rows"][2]["values"]["parent"] = te.cell(f"r{1:04d}")
    with pytest.raises(te.TableError, match="HIERARCHY_CYCLE"):
        te.command(cycled, expected_revision=0, operation_id="cycle", mode="hierarchy", parent_field="parent")
    orphan = _hierarchy(n)
    orphan["sources"][0]["rows"][1]["values"]["parent"] = te.cell("missing-parent")
    with pytest.raises(te.TableError, match="ORPHAN_PARENT"):
        te.command(orphan, expected_revision=0, operation_id="orphan", mode="hierarchy", parent_field="parent")


def test_large_columnar_pivot_matches_polars_without_materializing_rows():
    n = 100_000
    document = _document(n)
    rows = document["sources"][0]["rows"]
    assert isinstance(rows, ColumnRows)
    assert rows.columns["amount"][0].count("missing") == sum(i % 17 == 0 for i in range(n))
    assert _sums(document) == _oracle(n)
    from tableengine.core import canonical
    tree = _hierarchy(n)
    source = tree["sources"][0]
    _rows, parents, levels = hierarchy_index(source, "parent")
    root = canonical(source["rows"][0]["id"])
    child = canonical(source["rows"][1]["id"])
    assert levels[root] == 0
    assert parents[child] == root
    assert len(levels) == n


def test_column_style_min_and_max_are_independent(tmp_path):
    frame = pl.DataFrame({"note": ["alpha"], "amount": [12]})
    fixed = te.Table(frame, ColumnStyleParams=te.ColumnStyleParams("note", width=180))
    payload = te.grid_payload(fixed)
    note = next(column for column in payload["columns"] if column["id"] == "note")
    assert (note["width"], note["min"], note["max"]) == (180, 180, 180)
    bounded = te.Table(frame, ColumnStyleParams=te.ColumnStyleParams("note", minWidth=140, maxWidth=360))
    te.Save(bounded, tmp_path / "widths.json")
    opened = te.Open(tmp_path / "widths.json")
    assert opened["presentation"]["ColumnStyleParams"]["note"]["minWidth"] == 140
    assert opened["presentation"]["ColumnStyleParams"]["note"]["maxWidth"] == 360
    assert "width" not in opened["presentation"]["ColumnStyleParams"]["note"]
    from tableengine.table import _columnar_body
    body = _columnar_body(bounded)
    assert 'style="min-width:140px;max-width:360px"' in body
    fixed_body = _columnar_body(fixed)
    assert 'style="width:180px;min-width:180px"' in fixed_body
    resized = te.grid_payload(bounded)
    column = next(item for item in resized["columns"] if item["id"] == "note")
    assert column["width"] is None
    assert column["min"] == 140
    assert column["max"] == 360
    with pytest.raises(te.TableError, match="WIDTH_BOUNDS"):
        te.ColumnStyleParams("note", minWidth=400, maxWidth=120)
    with pytest.raises(te.TableError, match="WIDTH_BOUNDS"):
        te.Table(frame, ColumnStyleParams=te.ColumnStyleParams("amount", width=400, maxWidth=200))
    with pytest.raises(te.TableError, match="48 to 1200"):
        te.ColumnStyleParams("note", minWidth=20)


def test_canonical_string_columns_preserve_scalar_encoding():
    from tableengine.table import _canonical_dumps

    strings = [None, "", 'a"b', "a\\b", "\u2028", "</script>", "\x00", "\U0001f680"] * 12
    for column in (strings, strings + [2**60, -0.0, 1 / 7]):
        expected = "[" + ",".join(_canonical_dumps(cell) for cell in column) + "]"
        assert _canonical_dumps(column) == expected


def test_bulk_numeric_arrays_match_scalar_wire_rules():
    from tableengine.table import _canonical_dumps

    for values in (
        [None, -0.0, 1 + 2**-52, 0.1 + 0.2, 1e-200, 1e15, float(2**53)],
        [None, -(2**53), 2**53, 42],
        [None, 2**53 + 1, -2**63],
        [True, 1, "1", 1.0],
    ):
        column = values * 80
        expected = "[" + ",".join(_canonical_dumps(x) for x in column) + "]"
        assert _canonical_dumps(column) == expected


def test_bulk_float_tokens_follow_historical_round_trip_rule():
    import math
    import random
    import struct
    from tableengine.table import _canonical_dumps

    rng = random.Random(317)
    samples = [struct.unpack("<d", rng.getrandbits(64).to_bytes(8, "little"))[0]
               for _ in range(4096)]
    values = [x for x in samples if math.isfinite(x)] + [-0.0, 0.0, 1e14]
    tokens = []
    for x in values:
        short = format(x, ".15g")
        if x == 0 and math.copysign(1, x) < 0:
            tokens.append("-0.0")
        elif struct.pack("<d", float(short)) == struct.pack("<d", x):
            tokens.append(short)
        else:
            tokens.append(format(x, ".17g"))
    assert _canonical_dumps(values) == "[" + ",".join(tokens) + "]"

def test_fixed_notation_acceleration_matches_scalar_bytes():
    import importlib
    import math
    import random

    module = importlib.import_module("tableengine.table")
    rng = random.Random(521907)
    values = [None, 0.0, -0.0]
    for power in range(-4, 15):
        boundary = 10.0 ** power
        values.extend([boundary, math.nextafter(boundary, math.inf)])
        for _ in range(256):
            x = rng.uniform(1, 9.99) * boundary
            values.extend((x, -x, math.nextafter(x, math.inf)))
    # Include exactly representable halfway values and both neighbors.
    for width in range(2, 12):
        for k in range(1, 65, 2):
            x = 3 * 10 ** (width - 1) + k / 2 ** (18 - width)
            values.extend((x, math.nextafter(x, 0), math.nextafter(x, math.inf)))
    expected = "[" + ",".join(module._canonical_dumps(x) for x in values) + "]"
    assert module._encode_decimal_column(values) == expected
    assert module._canonical_dumps(values) == expected
    assert module._canonical_dumps(tuple(values)) == expected


def test_native_binary64_bytes_and_nonfinite_errors(monkeypatch):
    import importlib
    import json
    import struct
    import sys
    from tableengine import _decimal_column

    module = importlib.import_module("tableengine.table")
    values = [None, -0.0, 0.0, 1/3, 1e-300, -1e+300, 1e15,
              sys.float_info.min, sys.float_info.max, 5e-324]
    # Independent reference, including signed-zero bytes and exponent spelling.
    def token(x):
        if x is None:
            return "null"
        if x == 0:
            return "-0.0" if str(x).startswith("-") else "0"
        short = format(x, ".15g")
        return short if float(short) == x else format(x, ".17g")

    def unexpected_scalar(x):
        pytest.fail("A float column reached the scalar serializer")

    monkeypatch.setattr(module, "_number_token", unexpected_scalar)
    for column in (values, values * 10):
        expected = "[" + ",".join(map(token, column)) + "]"
        assert _decimal_column.encode(column) == module._canonical_dumps(column) == expected
        for x, y in zip(column, json.loads(expected), strict=True):
            if x is None:
                assert y is None
            else:
                assert struct.pack(">d", x) == struct.pack(">d", y)
    for bad in (float("nan"), float("inf"), -float("inf")):
        with pytest.raises(te.TableError, match="NONFINITE"):
            module._canonical_dumps([None, bad])


def test_missing_extension_stops_import(tmp_path):
    import pathlib
    import shutil
    import subprocess
    import sys

    shutil.copytree(pathlib.Path(te.__file__).parent, tmp_path / "tableengine",
                    ignore=shutil.ignore_patterns("_decimal_column.*", "__pycache__"))
    result = subprocess.run([sys.executable, "-I", "-c",
        "import sys; sys.path.insert(0, sys.argv[1]); import tableengine", str(tmp_path)],
        text=True, capture_output=True)
    assert result.returncode != 0
    assert "ImportError: TableEngine requires the compiled tableengine._decimal_column" in result.stderr
    assert "python -m pip install -e ." in result.stderr


@pytest.mark.parametrize("kind", [pl.Float32, pl.Float64])
def test_native_float_admission_accepts_nulls_and_refuses_nonfinite(kind):
    nullable = pl.Series("x", [None, -0.0, 0.25], dtype=kind)
    assert te.Table(nullable.to_frame())["columns"]["x"] == nullable.to_list()
    for invalid in (float("nan"), float("inf"), -float("inf")):
        with pytest.raises(te.TableError, match="NONFINITE"):
            te.Table(pl.Series("x", [None, invalid], dtype=kind).to_frame())
