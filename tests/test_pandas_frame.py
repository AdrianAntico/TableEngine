"""Pandas frames at every public frame entry point.

The happy path needs pandas. The missing-extra path does not: a stand-in
whose type lives in the pandas module must raise PANDAS_EXTRA, and it must
not become a Polars frame by another route.
"""
import builtins

import polars as pl
import pytest

import tableengine as te
from tableengine.frames import as_polars


def _dummy(name, module):
    cls = type(name, (), {})
    cls.__module__ = module
    return cls()


def _block_pandas(monkeypatch):
    real = builtins.__import__

    def blocked(name, *args, **kwargs):
        if name == "pandas" or name.startswith("pandas."):
            raise ImportError("pandas")
        return real(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", blocked)


def _admit(kind, data, **kwargs):
    if kind == "table":
        return te.Table(data, **kwargs)
    if kind == "update":
        base = te.Table({"id": ["x"], "label": ["y"]})
        return te.Update(base, data=data, **kwargs)
    if kind == "dataset":
        return te.dataset(
            data,
            id="observations",
            key="id",
            grain=["id"],
            lineage=["owner"],
            qualifications=["supplied"],
            **kwargs,
        )
    return te.WindowSource(
        data,
        source_id="s",
        revision="r1",
        key="id",
        grain=["id"],
        qualifications=["supplied"],
        **kwargs,
    )


ENTRIES = ["table", "update", "dataset", "window"]


def test_polars_frame_is_returned_as_given():
    frame = pl.DataFrame({"id": ["a"]})
    assert as_polars(frame) is frame
    assert as_polars(frame, include_index=True) is frame


def test_column_dict_still_admits():
    table = te.Table({"id": ["a"], "n": [1]})
    assert table["columns"]["n"] == [1]


def test_lazy_frame_and_series_are_refused():
    lazy = pl.DataFrame({"id": ["a"]}).lazy()
    with pytest.raises(te.TableError, match="TABLE_DATA") as table_error:
        te.Table(lazy)
    assert table_error.value.code == "TABLE_DATA"
    with pytest.raises(te.TableError, match="POLARS_REQUIRED") as source_error:
        _admit("dataset", lazy)
    assert source_error.value.code == "POLARS_REQUIRED"
    with pytest.raises(te.TableError, match="POLARS_REQUIRED"):
        _admit("window", lazy)


def test_missing_extra_names_the_extra(monkeypatch):
    _block_pandas(monkeypatch)
    data = _dummy("DataFrame", "pandas.core.frame")
    for kind in ENTRIES:
        with pytest.raises(te.TableError, match="PANDAS_EXTRA") as caught:
            _admit(kind, data)
        assert caught.value.code == "PANDAS_EXTRA"
        assert "tableengine[pandas]" in str(caught.value)
        assert caught.value.code != "TABLE_DATA"


def test_series_is_not_the_pandas_extra_path(monkeypatch):
    _block_pandas(monkeypatch)
    series = _dummy("Series", "pandas.core.series")
    with pytest.raises(te.TableError, match="TABLE_DATA") as caught:
        te.Table(series)
    assert caught.value.code == "TABLE_DATA"


def test_conversion_failure_is_not_a_fallback(monkeypatch):
    monkeypatch.setattr("tableengine.frames._extra_ready", lambda: True)

    def refuse(*args, **kwargs):
        raise RuntimeError("boundary")

    monkeypatch.setattr("tableengine.frames.pl.from_pandas", refuse)
    data = _dummy("DataFrame", "pandas.core.frame")
    for kind in ENTRIES:
        with pytest.raises(te.TableError, match="PANDAS_CONVERT") as caught:
            _admit(kind, data)
        assert caught.value.code == "PANDAS_CONVERT"


def test_non_frame_conversion_is_refused(monkeypatch):
    monkeypatch.setattr("tableengine.frames._extra_ready", lambda: True)
    monkeypatch.setattr("tableengine.frames.pl.from_pandas", lambda *args, **kwargs: {"id": [1]})
    data = _dummy("DataFrame", "pandas.core.frame")
    with pytest.raises(te.TableError, match="PANDAS_CONVERT") as caught:
        te.Table(data)
    assert caught.value.code == "PANDAS_CONVERT"


def test_from_pandas_keeps_nulls_and_omits_the_index_by_default(monkeypatch):
    seen = {}

    def capture(data, **kwargs):
        seen["data"] = data
        seen["kwargs"] = kwargs
        raise RuntimeError("stop")

    monkeypatch.setattr("tableengine.frames._extra_ready", lambda: True)
    monkeypatch.setattr("tableengine.frames.pl.from_pandas", capture)
    data = _dummy("DataFrame", "pandas.core.frame")
    with pytest.raises(te.TableError, match="PANDAS_CONVERT"):
        te.Table(data)
    assert seen["data"] is data
    assert seen["kwargs"] == {"include_index": False, "nan_to_null": True}
    seen.clear()
    with pytest.raises(te.TableError, match="PANDAS_CONVERT"):
        te.Table(data, include_index=True)
    assert seen["kwargs"]["include_index"] is True


def _simple(pd):
    frame = pd.DataFrame(
        {
            "id": ["a", "b"],
            "label": ["north", "south"],
            "n": pd.array([1, None], dtype="Int64"),
            "amount": [1.5, 2.5],
        }
    )
    frame.index = pd.Index(["r1", "r2"], name="row_id")
    return frame


def _rich(pd):
    frame = pd.DataFrame(
        {
            "id": ["a", "b"],
            "when": pd.to_datetime(["2024-01-02 03:04:05", "2024-06-01 00:00:00"]),
            "when_tz": pd.to_datetime(["2024-01-02 03:04:05+00:00", "2024-06-01 00:00:00+00:00"]),
            "kind": pd.Categorical(["a", "b"]),
            "n": pd.array([1, None], dtype="Int64"),
        }
    )
    frame.index = pd.Index(["r1", "r2"], name="row_id")
    return frame


def _unchanged(pd, before, after):
    pd.testing.assert_frame_equal(before, after)


def test_each_entry_accepts_pandas_and_leaves_the_caller_unchanged():
    pd = pytest.importorskip("pandas")
    for kind in ENTRIES:
        original = _simple(pd)
        before = original.copy(deep=True)
        admitted = _admit(kind, original)
        _unchanged(pd, original, before)
        if kind in ("table", "update"):
            assert admitted["columns"]["n"] == [1, None]
            assert admitted["types"]["n"] == "integer"
            assert "row_id" not in admitted["order"]
            assert admitted["native"].schema["n"] == pl.Int64
        elif kind == "dataset":
            values = [row["values"]["n"] for row in admitted["rows"]]
            assert values[0]["raw"] == "1"
            assert values[1] == {"type": "missing", "raw": None}
            assert "row_id" not in [field["id"] for field in admitted["fields"]]
        else:
            kinds = admitted.describe()["types"]
            assert kinds["n"] == "integer"
            assert "row_id" not in kinds


def test_include_index_is_opt_in_at_each_entry():
    pd = pytest.importorskip("pandas")
    for kind in ENTRIES:
        original = _simple(pd)
        before = original.copy(deep=True)
        admitted = _admit(kind, original, include_index=True)
        _unchanged(pd, original, before)
        if kind in ("table", "update"):
            assert admitted["columns"]["row_id"] == ["r1", "r2"]
        elif kind == "dataset":
            assert "row_id" in [field["id"] for field in admitted["fields"]]
        else:
            assert admitted.describe()["types"]["row_id"] == "string"


def test_table_and_update_preserve_datetimes_categories_and_nullable_ints():
    pd = pytest.importorskip("pandas")
    for kind in ("table", "update"):
        original = _rich(pd)
        before = original.copy(deep=True)
        admitted = _admit(kind, original)
        _unchanged(pd, original, before)
        assert admitted["columns"]["n"] == [1, None]
        assert admitted["types"]["n"] == "integer"
        assert admitted["native"].schema["n"] == pl.Int64
        assert admitted["columns"]["kind"] == ["a", "b"]
        assert admitted["types"]["kind"] == "character"
        assert "Categorical" in str(admitted["native"].schema["kind"])
        assert admitted["types"]["when"] == "datetime"
        assert admitted["types"]["when_tz"] == "datetime"
        assert admitted["columns"]["when"][0].startswith("2024-01-02T03:04:05")
        assert admitted["columns"]["when_tz"][0].startswith("2024-01-02T03:04:05")
        assert admitted["native"].schema["when_tz"].time_zone
        assert "row_id" not in admitted["order"]
        indexed = _admit(kind, original, include_index=True)
        assert indexed["columns"]["row_id"] == ["r1", "r2"]
        _unchanged(pd, original, before)


def test_pandas_nan_is_missing_and_infinity_is_refused():
    pd = pytest.importorskip("pandas")
    frame = pd.DataFrame({"amount": [1.0, float("nan")]})
    before = frame.copy(deep=True)
    table = te.Table(frame)
    assert table["columns"]["amount"] == [1.0, None]
    assert table["types"]["amount"] == "number"
    pd.testing.assert_frame_equal(frame, before)
    source = te.dataset(
        pd.DataFrame({"id": ["a", "b"], "amount": [1.5, float("nan")]}),
        id="observations",
        key="id",
        grain=["id"],
        lineage=["owner"],
        qualifications=["supplied"],
    )
    assert source["rows"][1]["values"]["amount"] == {"type": "missing", "raw": None}
    for value in (float("inf"), float("-inf")):
        bad = pd.DataFrame({"amount": [1.0, value]})
        with pytest.raises(te.TableError, match="NONFINITE") as caught:
            te.Table(bad)
        assert caught.value.code == "NONFINITE"
    polars_nan = pl.DataFrame({"amount": [1.0, float("nan")]})
    with pytest.raises(te.TableError, match="NONFINITE") as caught:
        te.Table(polars_nan)
    assert caught.value.code == "NONFINITE"


def test_dataset_keeps_a_categorical_as_text():
    pd = pytest.importorskip("pandas")
    frame = pd.DataFrame({"id": ["a", "b"], "kind": pd.Categorical(["north", "south"])})
    source = te.dataset(
        frame,
        id="observations",
        key="id",
        grain=["id"],
        lineage=["owner"],
        qualifications=["supplied"],
    )
    assert [row["values"]["kind"]["raw"] for row in source["rows"]] == ["north", "south"]


def test_agent_index_names_the_pandas_errors():
    extra = te.explain_agent_error('PANDAS_EXTRA: pip install "tableengine[pandas]"')
    convert = te.explain_agent_error("PANDAS_CONVERT: lossless conversion failed")
    assert extra["known"] is True and extra["code"] == "PANDAS_EXTRA"
    assert convert["known"] is True and convert["code"] == "PANDAS_CONVERT"
