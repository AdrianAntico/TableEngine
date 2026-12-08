"""Numeric archive tokens and TableError.code.

Signed zero stays -0.0. Missing values stay null. NaN and Inf raise NONFINITE.
A 17-digit value round-trips.
"""
import math
from decimal import Decimal

import polars as pl
import pytest

import tableengine as te
from tableengine.table import _integer_token, _number_token


def test_table_error_keeps_message_and_code():
    plain = te.TableError("NONFINITE")
    assert plain.code == "NONFINITE"
    assert str(plain) == "NONFINITE"
    width = te.TableError("WIDTH")
    assert width.code == "WIDTH"
    assert str(width) == "WIDTH: ColumnStyleParams(width=) requires an integer from 48 to 1200 pixels."
    coded = te.TableError("SLIDES_FRAME: frame frame: left must be an integer EMU", "SLIDES_FRAME")
    assert coded.code == "SLIDES_FRAME"
    assert "left must be an integer EMU" in str(coded)
    sentence = te.TableError("not a code")
    assert sentence.code is None
    assert str(sentence) == "not a code"
    for value in (float("nan"), float("inf"), Decimal("NaN"), Decimal("Infinity")):
        with pytest.raises(te.TableError) as caught:
            te.cell(value)
        assert caught.value.code == "NONFINITE"
        assert "NONFINITE" in str(caught.value)


def test_number_tokens_cover_signed_zero_nonfinite_and_seventeen_digits():
    assert _number_token(-0.0) == "-0.0"
    assert _number_token(0.0) == "0"
    value = 0.12345678901234567
    token = _number_token(value)
    assert float(token) == value
    assert token != format(value, ".15g")
    for bad in (float("nan"), float("inf"), float("-inf")):
        with pytest.raises(te.TableError) as caught:
            _number_token(bad)
        assert caught.value.code == "NONFINITE"
    assert _integer_token(9007199254740993) == '"9007199254740993"'


def test_save_open_keeps_signed_zero_missing_and_seventeen_digits(tmp_path):
    value = 0.12345678901234567
    frame = pl.DataFrame({
        "x": pl.Series([-0.0, None, value], dtype=pl.Float64),
        "n": pl.Series([1, None, 9007199254740993], dtype=pl.Int64),
    })
    table = te.Table(frame)
    path = tmp_path / "numbers.json"
    te.Save(table, path)
    text = path.read_text(encoding="utf-8")
    assert "-0.0" in text
    assert "null" in text
    assert "9007199254740993" in text
    assert _number_token(value) in text
    opened = te.Open(path)
    assert opened["columns"]["x"][0] == 0.0
    assert math.copysign(1.0, opened["columns"]["x"][0]) < 0
    assert opened["columns"]["x"][1] is None
    assert opened["columns"]["x"][2] == value
    assert opened["columns"]["n"][1] is None
    assert opened["columns"]["n"][0] == 1
    assert opened["columns"]["n"][2] == 9007199254740993
