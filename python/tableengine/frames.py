"""One conversion from an optional pandas frame into Polars.

Polars frames pass through unchanged. A pandas DataFrame is converted at the
public entry point. The caller frame is not modified. A pandas NaN is missing.
Infinity is refused. A Polars NaN stays non-finite and is refused later.
"""
from __future__ import annotations

import math

import polars as pl

from .core import TableError


def is_pandas_dataframe(data) -> bool:
    """True for a pandas DataFrame, including a subclass defined by pandas."""
    cls = type(data)
    if not _pandas_type(cls):
        return False
    if cls.__name__ == "DataFrame":
        return True
    for base in getattr(cls, "__mro__", ()):
        if base.__name__ == "DataFrame" and _pandas_type(base):
            return True
    return False


def _pandas_type(cls) -> bool:
    module = getattr(cls, "__module__", "") or ""
    return module.split(".")[0] == "pandas"


def _extra_ready() -> bool:
    try:
        import pandas  # noqa: F401
        import pyarrow  # noqa: F401
    except ImportError:
        return False
    return True


def _refuse_pandas_infinity(data):
    """Pandas uses NaN as missing. Infinity is a value, and it is refused.

    A stand-in that only names the pandas DataFrame type has no columns.
    Leave that object for the conversion, which reports PANDAS_CONVERT.
    """
    columns = getattr(data, "columns", None)
    if columns is None:
        return
    try:
        names = list(columns)
    except TypeError:
        return
    for name in names:
        try:
            values = data[name].tolist()
        except Exception as exc:
            raise TableError("PANDAS_CONVERT: lossless conversion failed") from exc
        for value in values:
            if isinstance(value, float) and math.isinf(value):
                raise TableError("NONFINITE: infinity is not a missing value")


def as_polars(data, *, include_index=False):
    """Return a Polars frame, or None when this function does not own ``data``.

    An existing Polars frame is returned as given. A pandas DataFrame is
    converted once. ``include_index`` adds that index as a column. The default
    leaves it out. A missing pandas extra raises ``PANDAS_EXTRA``. A conversion
    that does not return a Polars frame raises ``PANDAS_CONVERT``.
    A pandas NaN becomes null. Pandas infinity raises ``NONFINITE``.
    """
    if isinstance(data, pl.DataFrame):
        return data
    if not is_pandas_dataframe(data):
        return None
    if not _extra_ready():
        raise TableError('PANDAS_EXTRA: pip install "tableengine[pandas]"')
    _refuse_pandas_infinity(data)
    try:
        frame = pl.from_pandas(data, include_index=include_index, nan_to_null=True)
    except Exception as exc:
        raise TableError("PANDAS_CONVERT: lossless conversion failed") from exc
    if not isinstance(frame, pl.DataFrame):
        raise TableError("PANDAS_CONVERT: lossless conversion failed")
    return frame
