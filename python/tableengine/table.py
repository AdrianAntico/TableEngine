"""Ordinary tables and the shared PlotEngine presentation contract.

Construct, configure with typed styles, Update, Save, Open, and Export.
Omitted arguments inherit. None resets a property to the theme or built-in default.
Built-in themes are the pinned
PlotEngine catalog and are not rewritten by a derived theme.
"""
from __future__ import annotations

import csv
import hashlib
import html
import io
from importlib.util import find_spec
import json
import math
import os
import re
import tempfile
from datetime import date, datetime
from pathlib import Path

import polars as pl

from .core import TableError, dataset, document, validate
from .scientific import validate_annotations

if find_spec(__package__ + "._decimal_column") is None:
    raise ImportError(
        "TableEngine requires the compiled tableengine._decimal_column extension. "
        "From the repository root run python -m pip install -e . with a C++17 compiler, "
        "or reinstall the wheel with python -m pip install --force-reinstall tableengine."
    )
from ._decimal_column import encode as _encode_decimal_column

_UNSET = object()
_PIN_COMMIT = "a44d2988333ed5a86762453b75086a9eb6221be2"
# Canonical identity is the LF byte image. CRLF and lone CR are transport only.
_CANONICAL_SHA256 = "bc6244635defa88eea3d2211d92e3f1ed13251b6f1ffef61999c389b2d8a45a6"
_CANONICAL_BYTES = 517857
_THEME_ORDER = (
    "studio", "nocturne", "editorial", "aurora", "copper", "ink", "laboratory", "fieldnotes",
    "blueprint", "observatory", "clinical", "journal", "gazette", "folio", "atlas", "letterpress",
    "contrast-light", "contrast-dark", "signal", "vellum", "swiss", "graphite", "silence", "porcelain",
    "linen", "arctic", "slate", "velvet", "ember", "circuit", "bauhaus", "orchid",
)
_OPERATORS = ("gt", "gte", "lt", "lte", "eq", "neq", "between")
_FORBIDDEN = {"significant", "significance", "favorable", "favourable", "good", "bad", "positive", "threshold"}
_CURRENCY = {"USD": "$", "EUR": "€", "GBP": "£"}
_ALIGNS = {"left", "right", "center"}
_GRID = {"solid", "dashed", "dotted"}
_FONT = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 ,\-]*$")
_CATALOG = None
_PIN = None


def _pin():
    global _PIN
    if _PIN is None:
        _PIN = json.loads(Path(__file__).with_name("PLOTENGINE-PIN.json").read_text(encoding="utf-8"))
    return _PIN


def _canonical_newlines(raw):
    """LF byte image. CRLF and lone CR normalize; any other change still fails the digest."""
    if not isinstance(raw, (bytes, bytearray)) or b"\x00" in raw or raw.startswith(b"\xef\xbb\xbf"):
        raise TableError("DESIGN_PIN")
    if b"\r" not in raw:
        return bytes(raw)
    return bytes(raw).replace(b"\r\n", b"\n").replace(b"\r", b"\n")


def _catalog_from_bytes(raw):
    canonical = _canonical_newlines(raw)
    if len(canonical) != _CANONICAL_BYTES or hashlib.sha256(canonical).hexdigest() != _CANONICAL_SHA256:
        raise TableError("DESIGN_PIN")
    pin = _pin()
    if pin.get("sha256") != _CANONICAL_SHA256 or pin.get("bytes") != _CANONICAL_BYTES or pin.get("canonical") != "lf":
        raise TableError("DESIGN_PIN")
    if pin.get("commit") != _PIN_COMMIT or pin.get("contract") != "plotengine.designs" or pin.get("themes") != 32:
        raise TableError("DESIGN_PIN")
    try:
        catalog = json.loads(canonical.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError):
        raise TableError("DESIGN_PIN") from None
    entries = catalog.get("entries")
    if catalog.get("contract") != "plotengine.designs" or catalog.get("version") != "1.0":
        raise TableError("DESIGN_PIN")
    if not isinstance(entries, dict) or tuple(entries) != _THEME_ORDER:
        raise TableError("DESIGN_PIN")
    nocturne = entries.get("nocturne")
    native = nocturne.get("native") if isinstance(nocturne, dict) else None
    if not isinstance(native, dict) or native.get("backgroundColor") != "#100C2A":
        raise TableError("DESIGN_PIN")
    for name, entry in entries.items():
        colors = entry.get("settings", {}).get("colors") if isinstance(entry, dict) else None
        if not isinstance(entry, dict) or entry.get("name") != name or not isinstance(entry.get("native"), dict) or not isinstance(colors, list) or not colors:
            raise TableError("DESIGN_PIN")
    return catalog


def _catalog():
    global _CATALOG
    if _CATALOG is None:
        path = Path(__file__).with_name("plotengine-curated-1.0.json")
        if not path.is_file():
            raise TableError("DESIGN_PIN")
        _CATALOG = _catalog_from_bytes(path.read_bytes())
    return _CATALOG


def theme_names():
    """The 32 theme names, in catalog order."""
    return list(_catalog()["entries"])


def table_defaults():
    """Administrative defaults. Scientific decisions are listed and never inferred."""
    _catalog()
    pin = _pin()
    return {
        "theme": "nocturne",
        "density": "comfortable",
        "numeric_align": "right",
        "text_align": "left",
        "missing_display": "missing",
        "suppressed_display": "suppressed",
        "currency_digits": 2,
        "design_commit": pin["commit"],
        "design_sha256": _CANONICAL_SHA256,
        "chart_grid_translation": "A table always draws a 1px separator in the theme grid color. chart_grid records whether the chart itself showed that line.",
        "never_inferred": [
            "aggregation authority",
            "currency conversion",
            "favorable outcome",
            "significance",
            "suppression",
            "thresholds",
            "uncertainty intervals",
            "units",
        ],
    }


def _style(constructor, pairs):
    supplied = {}
    for key, value in pairs:
        if value is _UNSET:
            continue
        supplied[key] = value
    return {"constructor": constructor, "supplied": supplied}


def _color(value, optional=False):
    if value is None and optional:
        return None
    if not isinstance(value, str) or not (
        len(value) in (4, 7) and value.startswith("#") and all(c in "0123456789abcdefABCDEF" for c in value[1:])
    ):
        raise TableError("COLOR_VALUE")
    return value


def _font_size(value, low, high):
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
        raise TableError("FONT_SIZE")
    return value


def _font_family(value):
    if value is None:
        return None
    if not isinstance(value, str) or _FONT.fullmatch(value) is None:
        raise TableError("FONT_FAMILY")
    return value


def _flag(value):
    if value is not None and not isinstance(value, bool):
        raise TableError("FORMAT_FLAG")
    return value


def _weight(value):
    if value is not None and value not in (400, 500, 600, 700):
        raise TableError("FONT_WEIGHT")
    return value


def TitleStyleParams(text=_UNSET, subtext=_UNSET, fontSize=_UNSET, fontFamily=_UNSET, fontWeight=_UNSET, color=_UNSET, backgroundColor=_UNSET, show=_UNSET):
    """Title and subtitle text, type, and color.

    ``fontSize`` is an integer from 12 to 48. ``fontWeight`` is 400, 500, 600, or 700.
    ``color`` and ``backgroundColor`` are hex colors. ``None`` resets one
    property to the theme or built-in default. ``show=False`` hides the title.
    ``Update`` merges onto the current title style.
    """
    if fontSize is not _UNSET:
        fontSize = _font_size(fontSize, 12, 48)
    if color is not _UNSET:
        color = _color(color, optional=True)
    if backgroundColor is not _UNSET:
        backgroundColor = _color(backgroundColor, optional=True)
    if fontFamily is not _UNSET:
        fontFamily = _font_family(fontFamily)
    if fontWeight is not _UNSET:
        fontWeight = _weight(fontWeight)
    if show is not _UNSET:
        show = _flag(show)
    return _style("TitleStyleParams", (
        ("text", text), ("subtext", subtext), ("fontSize", fontSize), ("fontFamily", fontFamily),
        ("fontWeight", fontWeight), ("color", color), ("backgroundColor", backgroundColor), ("show", show),
    ))


def TextStyleParams(fontFamily=_UNSET, fontSize=_UNSET, color=_UNSET):
    """Body text family, size, and color.

    ``fontSize`` is an integer from 10 to 32. ``color`` is a hex color.
    ``None`` clears one property. ``Update`` merges onto the current body style.
    """
    if fontSize is not _UNSET:
        fontSize = _font_size(fontSize, 10, 32)
    if color is not _UNSET:
        color = _color(color, optional=True)
    if fontFamily is not _UNSET:
        fontFamily = _font_family(fontFamily)
    return _style("TextStyleParams", (("fontFamily", fontFamily), ("fontSize", fontSize), ("color", color)))


def _target_names(column):
    """Column identities. A name on this list would be a second addressing scheme."""
    if isinstance(column, str):
        names = [column]
    elif isinstance(column, (list, tuple)):
        names = list(column)
    else:
        raise TableError("COLUMN_UNKNOWN")
    if not names or any(not isinstance(item, str) or not item for item in names):
        raise TableError("COLUMN_UNKNOWN")
    if len(names) != len(set(names)):
        raise TableError("TARGET_DUPLICATE")
    return names


def _map_property(targets, value):
    """None clears every target. A scalar broadcasts.

    A list or tuple is positional and must contain one element per target,
    including a one-element list. A dict touches only its names.
    """
    if value is None:
        return {target: None for target in targets}
    if isinstance(value, dict):
        if any(not isinstance(key, str) or not key for key in value):
            raise TableError("TARGET_NAMES")
        if not value.keys() <= set(targets):
            raise TableError("TARGET_UNKNOWN")
        return dict(value)
    if isinstance(value, (list, tuple)):
        if len(value) != len(targets):
            raise TableError("TARGET_LENGTH")
        return {target: item for target, item in zip(targets, value)}
    if isinstance(value, (str, bool, int, float)):
        return {target: value for target in targets}
    raise TableError("TARGET_VALUE")


def _checked_map(targets, value, validate):
    if value is None or isinstance(value, (str, bool, int, float)):
        return dict.fromkeys(targets, validate(value))
    return {name: validate(item) for name, item in _map_property(targets, value).items()}


def _collect(targets, mapped):
    # Sparse updates touch only specified cells. Emit in declared column order.
    slots = {}
    for key, values in mapped.items():
        for column, value in values.items():
            if column not in slots:
                slots[column] = {"column": column}
            slots[column][key] = value
    for column in mapped.get("group", ()):
        slots[column]["header_path"] = None
    return [slots[column] for column in targets if column in slots]


def _digits(value):
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= 12:
        raise TableError("DIGITS")
    return value


def _width(value, argument="width"):
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int) or not 48 <= value <= 1200:
        if argument == "width":
            raise TableError("WIDTH")
        raise TableError(f"WIDTH: ColumnStyleParams({argument}=) requires an integer from 48 to 1200 pixels.")
    return value


def _column_widths(header, numeric, style, column):
    """Resolved ``(width, min, max)`` in pixels.

    ``width`` alone keeps a fixed column. ``minWidth`` and ``maxWidth`` are
    independent. A max below the default minimum clamps that minimum down.
    A minimum above the default maximum, or a width outside the bounds, refuses.
    """
    style = style or {}
    explicit = style.get("width")
    min_width = style.get("minWidth")
    max_width = style.get("maxWidth")

    def refuse(detail):
        raise TableError(f"WIDTH_BOUNDS: column {column} {detail}")

    if isinstance(min_width, bool) or isinstance(max_width, bool) or isinstance(explicit, bool):
        raise TableError("WIDTH")
    if min_width is not None and max_width is not None and int(min_width) > int(max_width):
        refuse(f"minWidth {int(min_width)} is greater than maxWidth {int(max_width)}")
    cap = 280 if numeric else 520
    floor = 96 if numeric else 120
    default_min = min(cap, max(floor, len(str(header)) * 7 + 36))
    default_max = cap
    if explicit and min_width is None and max_width is None:
        width = int(explicit)
        return width, width, width
    resolved_min = default_min if min_width is None else int(min_width)
    resolved_max = default_max if max_width is None else int(max_width)
    if max_width is not None and min_width is None and resolved_min > resolved_max:
        resolved_min = resolved_max
    if resolved_min > resolved_max:
        refuse(f"minWidth {resolved_min} is greater than maxWidth {resolved_max}")
    if explicit:
        width = int(explicit)
        if width < resolved_min or width > resolved_max:
            refuse(f"width {width} is outside {resolved_min} to {resolved_max}")
        return width, resolved_min, resolved_max
    return None, resolved_min, resolved_max


def _refuse_width_assignment(slot):
    column = slot.get("column") or "?"
    min_width = slot.get("minWidth")
    max_width = slot.get("maxWidth")
    width = slot.get("width")
    if isinstance(min_width, int) and not isinstance(min_width, bool) and isinstance(max_width, int) and not isinstance(max_width, bool) and min_width > max_width:
        raise TableError(f"WIDTH_BOUNDS: column {column} minWidth {min_width} is greater than maxWidth {max_width}")
    if isinstance(width, int) and not isinstance(width, bool):
        if isinstance(min_width, int) and not isinstance(min_width, bool) and width < min_width:
            raise TableError(f"WIDTH_BOUNDS: column {column} width {width} is outside {min_width} to {max_width if isinstance(max_width, int) and not isinstance(max_width, bool) else 'the maximum'}")
        if isinstance(max_width, int) and not isinstance(max_width, bool) and width > max_width:
            low = min_width if isinstance(min_width, int) and not isinstance(min_width, bool) else "the minimum"
            raise TableError(f"WIDTH_BOUNDS: column {column} width {width} is outside {low} to {max_width}")


def _align(value):
    if value is None:
        return None
    if value not in _ALIGNS:
        raise TableError("ALIGN")
    return value


def _currency_code(value):
    if value is None:
        return None
    if value not in _CURRENCY:
        raise TableError("CURRENCY_UNKNOWN")
    return value


def _header_text(value):
    if value is None:
        return None
    if not isinstance(value, str):
        raise TableError("TARGET_VALUE")
    return value


def _group_label(value):
    if value is None:
        return None
    if not isinstance(value, str) or not value:
        raise TableError("HEADER_GROUP")
    return value


def _group_show(value):
    if value is None:
        return None
    if value not in ("open", "closed", "always"):
        raise TableError("GROUP_SHOW")
    return value


def _one_path(value):
    """One header path, outer group first. A list of strings is never per-column."""
    if isinstance(value, str) and value:
        return [value]
    if isinstance(value, (list, tuple)) and value and all(isinstance(part, str) and part for part in value):
        return list(value)
    raise TableError("HEADER_GROUP")


def _named_keys(value):
    return set(value) if isinstance(value, dict) else set()


def _threshold(comparison, value):
    if comparison in ("eq", "neq") and isinstance(value, str):
        return value
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TableError("CONDITIONAL_COMPARISON")
    if isinstance(value, float) and (value != value or value in (float("inf"), float("-inf"))):
        raise TableError("CONDITIONAL_COMPARISON")
    return value


def ColumnStyleParams(column, digits=_UNSET, percent=_UNSET, scientific=_UNSET, date=_UNSET, grouping=_UNSET, width=_UNSET, minWidth=_UNSET, maxWidth=_UNSET, align=_UNSET, header=_UNSET, fontFamily=_UNSET, fontSize=_UNSET, color=_UNSET, currency=_UNSET, group=_UNSET, groupShow=_UNSET):
    """Column header, alignment, width, and explicit numeric format.

    One call addresses every named column. A scalar applies to each targeted
    column. A dict changes only the columns it names. A list must contain one
    value per targeted column, in order, including a one-element list.
    ``digits`` is an integer from 0 to 12. ``percent``, ``scientific``,
    ``date``, and ``grouping`` are booleans. ``width``, ``minWidth``, and
    ``maxWidth`` are integers from 48 to 1200. ``width`` alone fixes the
    column. ``minWidth`` and ``maxWidth`` are independent bounds, and ``None``
    resets one of them. ``minWidth`` greater than ``maxWidth``, or a ``width``
    outside those bounds, raises ``WIDTH_BOUNDS``. ``align`` is ``left``,
    ``right``, or ``center``. ``currency`` is
    ``USD``, ``EUR``, or ``GBP``. ``group`` is one header-band label.
    ``groupShow`` is ``open``, ``closed``, or ``always`` for a column inside a
    header group. ``closed`` is the supplied column that stays visible when
    that group is collapsed. TableEngine does not calculate a stand-in. A list
    of ``ColumnStyleParams`` objects is refused. ``column='*'`` means every column
    of the admitted table. On a ``ThemeParams``, ``*`` is the default for whatever
    columns that table has. ``Update`` merges by column. ``None`` clears that
    property, including a theme default, and leaves every other property.
    Currency and percent together on one column are refused. The error is
    ``FORMAT_CONFLICT`` and names that column and both formats.
    """
    targets = _target_names(column)
    mapped = {}
    if digits is not _UNSET:
        mapped["digits"] = _checked_map(targets, digits, _digits)
    if percent is not _UNSET:
        mapped["percent"] = _checked_map(targets, percent, _flag)
    if scientific is not _UNSET:
        mapped["scientific"] = _checked_map(targets, scientific, _flag)
    if date is not _UNSET:
        mapped["date"] = _checked_map(targets, date, _flag)
    if grouping is not _UNSET:
        mapped["grouping"] = _checked_map(targets, grouping, _flag)
    if width is not _UNSET:
        mapped["width"] = _checked_map(targets, width, _width)
    if minWidth is not _UNSET:
        mapped["minWidth"] = _checked_map(targets, minWidth, lambda value: _width(value, "minWidth"))
    if maxWidth is not _UNSET:
        mapped["maxWidth"] = _checked_map(targets, maxWidth, lambda value: _width(value, "maxWidth"))
    if align is not _UNSET:
        mapped["align"] = _checked_map(targets, align, _align)
    if header is not _UNSET:
        mapped["header"] = _checked_map(targets, header, _header_text)
    if fontFamily is not _UNSET:
        mapped["fontFamily"] = _checked_map(targets, fontFamily, _font_family)
    if fontSize is not _UNSET:
        mapped["fontSize"] = _checked_map(targets, fontSize, lambda value: _font_size(value, 10, 32))
    if color is not _UNSET:
        mapped["color"] = _checked_map(targets, color, lambda value: _color(value, optional=True))
    if currency is not _UNSET:
        mapped["currency"] = _checked_map(targets, currency, _currency_code)
    if group is not _UNSET:
        mapped["group"] = _checked_map(targets, group, _group_label)
    if groupShow is not _UNSET:
        mapped["groupShow"] = _checked_map(targets, groupShow, _group_show)
    assignments = _collect(targets, mapped)
    for slot in assignments:
        _refuse_width_assignment(slot)
    return {"constructor": "ColumnStyleParams", "assignments": assignments}


def HeaderPathParams(column, level):
    """`level` as a string or list of strings is one path for every targeted column.

    A dict selects columns. A list of paths assigns one path per column and
    must have one entry per column. `ColumnStyleParams(group=)` remains one label
    per column.
    """
    targets = _target_names(column)
    if isinstance(level, dict):
        if any(key not in targets for key in level):
            raise TableError("TARGET_UNKNOWN")
        paths = {key: _one_path(level[key]) for key in level}
    elif isinstance(level, str) or (
        isinstance(level, (list, tuple)) and level and all(isinstance(part, str) for part in level)
    ):
        path = _one_path(level)
        paths = {target: path for target in targets}
    elif isinstance(level, (list, tuple)):
        if not level:
            raise TableError("HEADER_GROUP")
        if len(level) != len(targets):
            raise TableError("TARGET_LENGTH")
        paths = {target: _one_path(item) for target, item in zip(targets, level)}
    else:
        raise TableError("HEADER_GROUP")
    assignments = []
    for target in targets:
        if target not in paths:
            continue
        path = paths[target]
        assignments.append({
            "column": target,
            "group": path[0],
            "header_path": None if len(path) == 1 else path,
        })
    return {"constructor": "HeaderPathParams", "assignments": assignments}


def HeaderStyleParams(column=_UNSET, fill=_UNSET, color=_UNSET, fontSize=_UNSET, fontWeight=_UNSET, align=_UNSET):
    """Header fill, type, and alignment. An omitted column styles every header.

    Targeted columns use the same scalar, dict, and list rules as
    ``ColumnStyleParams``. ``fill`` and ``color`` are hex colors. ``fontSize`` is
    an integer from 10 to 32. ``align`` is ``left``, ``right``, or ``center``.
    A list of ``HeaderStyleParams`` objects is refused. ``Update`` merges by header.
    """
    targets = ["*"] if column is _UNSET or column is None else _target_names(column)
    mapped = {}
    if fill is not _UNSET:
        mapped["fill"] = _checked_map(targets, fill, lambda value: _color(value, optional=True))
    if color is not _UNSET:
        mapped["color"] = _checked_map(targets, color, lambda value: _color(value, optional=True))
    if fontSize is not _UNSET:
        mapped["fontSize"] = _checked_map(targets, fontSize, lambda value: _font_size(value, 10, 32))
    if fontWeight is not _UNSET:
        mapped["fontWeight"] = _checked_map(targets, fontWeight, _weight)
    if align is not _UNSET:
        mapped["align"] = _checked_map(targets, align, _align)
    return {"constructor": "HeaderStyleParams", "assignments": _collect(targets, mapped)}


def _note_text(value):
    if value is None:
        return None
    if not isinstance(value, str):
        raise TableError("TARGET_VALUE")
    return value


def _row_index(row):
    if isinstance(row, bool) or (isinstance(row, int) and row < 1):
        raise TableError("CELL_ROW")
    rows = [row] if isinstance(row, int) else list(row) if isinstance(row, (list, tuple)) else None
    if not rows or any(isinstance(item, bool) or not isinstance(item, int) or item < 1 for item in rows):
        raise TableError("CELL_ROW")
    return rows


def _pair_values(count, value, validate):
    if value is None:
        return [validate(None)] * count
    if isinstance(value, dict):
        raise TableError("TARGET_NAMES")
    if isinstance(value, (list, tuple)):
        if len(value) != count:
            raise TableError("TARGET_LENGTH")
        return [validate(item) for item in value]
    if isinstance(value, (str, bool, int, float)):
        return [validate(value)] * count
    raise TableError("TARGET_VALUE")


def CellStyleParams(row, column, fill=_UNSET, color=_UNSET, note=_UNSET):
    """Cell fill, color, or note. ``row`` is 1-based.

    One row with several columns, or several rows with one column, pairs
    them. Two equal-length sequences pair by position. A cell the call does
    not name is left alone. A list of ``CellStyleParams`` objects is refused.
    ``Update`` merges by row and column.
    """
    rows = _row_index(row)
    cols = _target_names(column)
    if len(rows) > 1 and len(cols) > 1 and len(rows) != len(cols):
        raise TableError("TARGET_LENGTH")
    count = len(rows) if len(rows) > 1 and len(cols) > 1 else max(len(rows), len(cols))
    pair_row = rows * count if len(rows) == 1 else rows
    pair_col = cols * count if len(cols) == 1 else cols
    if len({(item_row, item_col) for item_row, item_col in zip(pair_row, pair_col)}) != count:
        raise TableError("TARGET_DUPLICATE")
    named = len(rows) == 1

    def take(value, validate):
        if value is _UNSET:
            return None
        if named:
            return _checked_map(pair_col, value, validate)
        return _pair_values(count, value, validate)

    fills = take(fill, lambda value: _color(value, optional=True))
    colors = take(color, lambda value: _color(value, optional=True))
    notes = take(note, _note_text)
    assignments = []
    for index, (item_row, column_name) in enumerate(zip(pair_row, pair_col)):
        slot = {"row": item_row, "column": column_name}

        def put(key, values):
            if values is None:
                return
            if named:
                if column_name not in values:
                    return
                slot[key] = values[column_name]
            else:
                slot[key] = values[index]

        put("fill", fills)
        put("color", colors)
        put("note", notes)
        if len(slot) > 2:
            assignments.append(slot)
    return {"constructor": "CellStyleParams", "assignments": assignments}


def ConditionalStyleParams(column, comparison, value, fill=_UNSET, color=_UNSET, clear=False):
    """Mark cells by an explicit comparison. The comparison does not infer a threshold.

    ``comparison`` is ``gt``, ``gte``, ``lt``, ``lte``, ``eq``, ``neq``, or
    ``between``. ``between`` takes two finite numbers. Words such as
    ``significant`` or ``threshold`` are refused. ``clear=True`` removes the
    matching rule. ``Update`` replaces a rule with the same column,
    comparison, and value.
    """
    targets = _target_names(column)
    if not isinstance(comparison, str) or comparison.lower() in _FORBIDDEN:
        raise TableError("CONDITIONAL_AUTHORITY")
    if comparison not in _OPERATORS:
        raise TableError("CONDITIONAL_COMPARISON")
    if not isinstance(clear, bool):
        raise TableError("FORMAT_FLAG")
    if value is None:
        raise TableError("CONDITIONAL_COMPARISON")
    if comparison == "between":
        if isinstance(value, dict):
            raise TableError("TARGET_NAMES")
        pair = list(value) if isinstance(value, tuple) else value
        if not isinstance(pair, list) or len(pair) != 2 or any(
            isinstance(item, bool) or not isinstance(item, (int, float)) for item in pair
        ):
            raise TableError("CONDITIONAL_COMPARISON")
        values = {target: list(pair) for target in targets}
    else:
        values = {key: _threshold(comparison, item) for key, item in _map_property(targets, value).items()}
    if fill is not _UNSET and any(key not in values for key in _named_keys(fill)):
        raise TableError("TARGET_LENGTH")
    if color is not _UNSET and any(key not in values for key in _named_keys(color)):
        raise TableError("TARGET_LENGTH")
    fills = None if fill is _UNSET else _checked_map(targets, fill, lambda item: _color(item, optional=True))
    colors = None if color is _UNSET else _checked_map(targets, color, lambda item: _color(item, optional=True))
    assignments = []
    for target in targets:
        if target not in values:
            continue
        slot = {"column": target, "comparison": comparison, "value": values[target], "clear": clear}
        if fills is not None and target in fills:
            slot["fill"] = fills[target]
        if colors is not None and target in colors:
            slot["color"] = colors[target]
        assignments.append(slot)
    return {"constructor": "ConditionalStyleParams", "assignments": assignments}


def _note_texts(text, code):
    """The text sequence is the note list. A string is one note."""
    if isinstance(text, str):
        texts = [text]
    elif isinstance(text, (list, tuple)) and text and all(isinstance(item, str) for item in text):
        texts = list(text)
    else:
        raise TableError(code)
    if any(not item for item in texts):
        raise TableError(code)
    return texts


def _explicit_marker(value):
    if value is None:
        return None
    if not isinstance(value, str) or not value:
        raise TableError("FOOTNOTE_TEXT")
    return value


def _note_markers(count, marker):
    """A marker identifies one note. One marker is not copied onto other notes."""
    if marker is _UNSET or marker is None:
        return [None] * count
    if isinstance(marker, str):
        if count != 1:
            raise TableError("TARGET_LENGTH")
        return [_explicit_marker(marker)]
    if isinstance(marker, dict):
        raise TableError("TARGET_NAMES")
    if isinstance(marker, (list, tuple)):
        if len(marker) != count:
            raise TableError("TARGET_LENGTH")
        return [_explicit_marker(item) for item in marker]
    raise TableError("FOOTNOTE_TEXT")


def _note_columns(count, column):
    """A column name may be shared. An explicit list still needs one entry per note."""
    if column is _UNSET or column is None:
        return [None] * count
    if isinstance(column, dict):
        raise TableError("TARGET_NAMES")
    if isinstance(column, str):
        if not column:
            raise TableError("COLUMN_UNKNOWN")
        return [column] * count
    if isinstance(column, (list, tuple)):
        if len(column) != count:
            raise TableError("TARGET_LENGTH")
        columns = []
        for item in column:
            if item is None:
                columns.append(None)
            elif isinstance(item, str) and item:
                columns.append(item)
            else:
                raise TableError("COLUMN_UNKNOWN")
        return columns
    raise TableError("COLUMN_UNKNOWN")


def FootnoteStyleParams(text, marker=_UNSET):
    """One or more footnotes. ``text`` is one string or one string per note.

    An omitted marker is numbered. A marker is either omitted, one marker for
    one note, or one marker per note. ``None`` inside that sequence numbers
    that note. The same marker is not reused. ``footnotes=`` is the plain
    string list and is mutually exclusive with this object. ``Update``
    replaces the whole footnote list.
    """
    texts = _note_texts(text, "FOOTNOTE_TEXT")
    markers = _note_markers(len(texts), marker)
    notes = []
    for item, mark in zip(texts, markers):
        slot = {"text": item}
        if mark is not None:
            slot["marker"] = mark
        notes.append(slot)
    return {"constructor": "FootnoteStyleParams", "notes": notes}


def AnnotationStyleParams(text, column=_UNSET):
    """One or more annotations. ``text`` is one string or one string per note.

    An omitted column belongs to the table. A column name applies to every
    note in the call. A list assigns one column per note, and ``None`` leaves
    that note on the table. A list of ``AnnotationStyleParams`` objects is refused.
    ``Update`` appends. A note with a column is numbered and that number is
    drawn on the column header. A note without a column stays under the title.
    """
    texts = _note_texts(text, "ANNOTATION_TEXT")
    columns = _note_columns(len(texts), column)
    notes = []
    for item, name in zip(texts, columns):
        slot = {"text": item}
        if name is not None:
            slot["column"] = name
        notes.append(slot)
    return {"constructor": "AnnotationStyleParams", "notes": notes}


def UncertaintyStyleParams(estimate, lower, upper, digits=_UNSET):
    """Show one supplied interval beside its estimate. Bounds are not inferred.

    ``estimate``, ``lower``, and ``upper`` are column names. ``digits`` is an
    integer from 0 to 12. The estimate cell is drawn as
    ``estimate (lower, upper)``. The bound columns stay visible. A missing
    estimate stays missing. ``Update`` replaces the interval specification.
    """
    for name in (estimate, lower, upper):
        if not isinstance(name, str) or not name:
            raise TableError("UNCERTAINTY_COLUMN")
    if digits is not _UNSET and digits is not None and (isinstance(digits, bool) or not isinstance(digits, int) or not 0 <= digits <= 12):
        raise TableError("DIGITS")
    return _style("UncertaintyStyleParams", (("estimate", estimate), ("lower", lower), ("upper", upper), ("digits", digits)))


def HierarchyStyleParams(column, parent=_UNSET, id=_UNSET):
    """Indent supplied hierarchy. ``column`` is a depth column unless ``parent`` and ``id`` are both set.

    Parents are not rolled up and no totals are calculated. ``Update`` replaces the specification.
    """
    if not isinstance(column, str) or not column:
        raise TableError("HIERARCHY_COLUMN")
    if (parent is _UNSET) != (id is _UNSET):
        raise TableError("HIERARCHY_COLUMN")
    pairs = [("column", column)]
    if parent is not _UNSET:
        if not isinstance(parent, str) or not parent or not isinstance(id, str) or not id:
            raise TableError("HIERARCHY_COLUMN")
        pairs.extend((("parent", parent), ("id", id)))
    return _style("HierarchyStyleParams", pairs)


def _page_size(value):
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int) or not 5 <= value <= 500:
        raise TableError("PAGE_SIZE")
    return value


def _selection(value):
    if value is None:
        return None
    if value is True:
        return "single"
    if value is False:
        return "none"
    if value in ("single", "multiple", "none"):
        return value
    raise TableError("SELECTION")


def _visible_rows(value):
    if value is None:
        return None
    if value == "auto":
        return "auto"
    if isinstance(value, bool) or not isinstance(value, int) or value not in (10, 25, 50, 100):
        raise TableError("VISIBLE_ROWS")
    return value


def _window_bound(value, low, high):
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int) or value < low or value > high:
        raise TableError("WINDOW_BOUND")
    return value


def DataWindowParams(offset=_UNSET, limit=_UNSET, fullCount=_UNSET):
    """Describe the rows placed in the grid payload.

    ``offset`` is the 0-based index of the first sent row in the declared
    dataset. ``limit`` is how many rows this payload contains, from 1 to
    10000. ``fullCount`` is the declared dataset size. Omit it when the
    admitted frame is the whole dataset and this window is a slice of it.
    Set it higher than the admitted row count when those admitted rows are
    already the host window. ``None`` resets that one property. The engine
    does not create rows that were not sent, and it does not change the
    admitted values. ``visibleRows`` and ``pagination`` still only size the
    painted viewport.
    """
    return _style("DataWindowParams", (
        ("offset", _UNSET if offset is _UNSET else _window_bound(offset, 0, 2**31 - 1)),
        ("limit", _UNSET if limit is _UNSET else _window_bound(limit, 1, 10000)),
        ("fullCount", _UNSET if fullCount is _UNSET else _window_bound(fullCount, 1, 2**31 - 1)),
    ))


def InteractionParams(sorting=_UNSET, filtering=_UNSET, search=_UNSET, selection=_UNSET, resizing=_UNSET, reordering=_UNSET, pinning=_UNSET, columnVisibility=_UNSET, pagination=_UNSET, pageSize=_UNSET, keyboard=_UNSET, wrapping=_UNSET, copy=_UNSET, editable=_UNSET, export=_UNSET, visibleRows=_UNSET):
    """Override one interaction default. Omitted arguments keep the default.

    Defaults already sort, filter, search, select one row, resize, reorder,
    pin, show or hide columns, copy, and export CSV. ``pagination`` is off.
    ``visibleRows`` is ``auto``, ``10``, ``25``, ``50``, or ``100``. It sizes
    the scrolling window and does not drop rows. ``pageSize`` is the
    pagination window, used only when pagination is on, and is an integer from
    5 to 500. ``editable`` is off and never writes admitted values back.
    ``selection`` is ``False``, ``True``, ``"single"``, ``"multiple"``, or
    ``"none"``. ``None`` resets that one switch to the default.
    """
    flags = {}
    for key, value in (
        ("sorting", sorting), ("filtering", filtering), ("search", search), ("resizing", resizing),
        ("reordering", reordering), ("pinning", pinning), ("columnVisibility", columnVisibility),
        ("pagination", pagination), ("keyboard", keyboard), ("wrapping", wrapping), ("copy", copy),
        ("editable", editable), ("export", export),
    ):
        if value is not _UNSET:
            flags[key] = _flag(value)
    if selection is not _UNSET:
        flags["selection"] = _selection(selection)
    if pageSize is not _UNSET:
        flags["pageSize"] = _page_size(pageSize)
    if visibleRows is not _UNSET:
        flags["visibleRows"] = _visible_rows(visibleRows)
    return _style("InteractionParams", tuple(flags.items()))


def Authoring(id, key, grain, lineage, qualifications, coverage="complete", field=None, document_id="table"):
    """Governed document stored beside the table. It does not choose aggregates."""
    if not all(isinstance(item, str) and item for item in (id, key, document_id)):
        raise TableError("AUTHORING_REQUIRED")
    return {
        "constructor": "Authoring",
        "supplied": {
            "id": id,
            "key": key,
            "grain": grain,
            "lineage": lineage,
            "qualifications": qualifications,
            "coverage": coverage,
            "field": field,
            "document_id": document_id,
        },
    }


def _radius(native):
    css = ((native.get("tooltip") or {}).get("extraCssText") or "")
    marker = "border-radius:"
    if marker not in css:
        return 0
    number = ""
    for char in css.split(marker, 1)[1]:
        if char.isdigit():
            number += char
        elif number:
            break
    return int(number) if number else 0


def _entry(name):
    entries = _catalog()["entries"]
    if name not in entries:
        raise TableError("THEME_UNKNOWN")
    return entries[name]


def theme_tokens(name="nocturne"):
    """Colors, type, and measures for one named theme."""
    if isinstance(name, dict) and name.get("constructor") == "ThemeParams":
        overlay = name
        parent = overlay.get("extends") or overlay["name"]
    else:
        overlay = None
        parent = name
    entry = _entry(parent)
    native = entry["native"]
    settings = entry["settings"]
    text = native.get("textStyle") or {}
    title = (native.get("title") or {}).get("textStyle") or {}
    sub = (native.get("title") or {}).get("subtextStyle") or {}
    axis = native.get("yAxis") or {}
    split = axis.get("splitLine") or {}
    line = split.get("lineStyle") or {}
    pointer = (((native.get("tooltip") or {}).get("axisPointer") or {}).get("lineStyle") or {})
    palette = list(native.get("color") or settings.get("colors") or [])
    grid_style = line.get("type") or "solid"
    if grid_style not in _GRID:
        grid_style = "solid"
    tokens = {
        "name": parent if overlay is None else overlay["name"],
        "extends": None if overlay is None else overlay.get("extends"),
        "background": native.get("backgroundColor"),
        "foreground": text.get("color"),
        "muted": sub.get("color") or text.get("color"),
        "label": (axis.get("axisLabel") or {}).get("color") or text.get("color"),
        "title_color": title.get("color") or text.get("color"),
        "title_size": int(title.get("fontSize") or text.get("fontSize") or 16),
        "title_weight": int(title.get("fontWeight") or 600),
        "font_family": text.get("fontFamily") or settings.get("font_family"),
        "font_size": int(text.get("fontSize") or settings.get("font_size") or 14),
        "palette": palette,
        "grid": line.get("color") or "#888888",
        "grid_style": grid_style,
        "chart_grid": bool(split.get("show", True)),
        "surface": (native.get("tooltip") or {}).get("backgroundColor") or native.get("backgroundColor"),
        "border": (native.get("tooltip") or {}).get("borderColor") or line.get("color"),
        "emphasis": palette[0] if palette else text.get("color"),
        "focus": pointer.get("color") or (palette[0] if palette else text.get("color")),
        "dark": bool(native.get("darkMode")),
        "padding_x": int((native.get("title") or {}).get("left") or 16),
        "padding_y": int((native.get("title") or {}).get("top") or 16),
        "radius": _radius(native),
        "design_commit": _PIN_COMMIT,
    }
    if overlay:
        for style in overlay.get("styles") or []:
            supplied = style.get("supplied") or {}
            if style["constructor"] == "TitleStyleParams":
                if supplied.get("fontSize") is not None:
                    tokens["title_size"] = supplied["fontSize"]
                if supplied.get("fontWeight") is not None:
                    tokens["title_weight"] = supplied["fontWeight"]
                if supplied.get("color") is not None:
                    tokens["title_color"] = supplied["color"]
                if supplied.get("fontFamily") is not None:
                    tokens["title_family"] = supplied["fontFamily"]
            if style["constructor"] == "TextStyleParams":
                if supplied.get("fontSize") is not None:
                    tokens["font_size"] = supplied["fontSize"]
                if supplied.get("color") is not None:
                    tokens["foreground"] = supplied["color"]
                if supplied.get("fontFamily") is not None:
                    tokens["font_family"] = supplied["fontFamily"]
    return tokens


def ThemeParams(name: str = "nocturne", extends=_UNSET, ChromeParams=_UNSET, TitleStyleParams=_UNSET, TextStyleParams=_UNSET, ColumnStyleParams=_UNSET, HeaderStyleParams=_UNSET) -> dict:
    """A reusable theme. ``name`` is the theme's own name.

    ``extends`` is a catalog name from ``theme_names()`` or another
    ``ThemeParams`` object. ``ChromeParams`` changes the background, surface,
    palette, grid, radius, and padding. ``TitleStyleParams`` and
    ``TextStyleParams`` change title and body type. ``ColumnStyleParams`` and
    ``HeaderStyleParams`` are defaults for every table that uses the theme.
    A column of ``*`` applies to every column. A later table style replaces
    one property at a time. ``None`` on that property clears the theme default.
    Pass the result to ``Table(ThemeParams=)``. A catalog name belongs in
    ``theme=``, not in this constructor's place.
    """
    nested = (extends, ChromeParams, TitleStyleParams, TextStyleParams, ColumnStyleParams, HeaderStyleParams)
    if isinstance(name, dict) and name.get("constructor") == "ThemeParams":
        if any(item is not _UNSET for item in nested):
            raise TableError("THEME_PARENT")
        return name
    if extends is _UNSET:
        extends = None
    parent_name = None
    styles = []
    if isinstance(extends, dict) and extends.get("constructor") == "ThemeParams":
        parent_name = extends["name"]
        styles.extend(extends.get("styles") or [])
    elif isinstance(extends, str):
        parent_name = extends
    elif extends is not None:
        raise TableError("THEME_UNKNOWN")
    base = parent_name or name
    if not isinstance(base, str) or not base:
        raise TableError("THEME_UNKNOWN")
    _entry(base)
    accepted = {"ChromeParams", "TitleStyleParams", "TextStyleParams", "ColumnStyleParams", "HeaderStyleParams"}
    for item in (ChromeParams, TitleStyleParams, TextStyleParams, ColumnStyleParams, HeaderStyleParams):
        if item is _UNSET or item is None:
            continue
        if not isinstance(item, dict) or item.get("constructor") not in accepted:
            raise TableError("STYLE_OBJECT")
        styles.append(item)
    if parent_name is None and not styles:
        return {"constructor": "ThemeParams", "name": name, "extends": None, "styles": []}
    return {"constructor": "ThemeParams", "name": name, "extends": base, "styles": styles}


def _px(value: int | None, high: int) -> int | None:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= high:
        raise TableError("CHROME_VALUE")
    return value


def ChromeParams(
    background: str | None = _UNSET,
    surface: str | None = _UNSET,
    foreground: str | None = _UNSET,
    muted: str | None = _UNSET,
    label: str | None = _UNSET,
    border: str | None = _UNSET,
    grid: str | None = _UNSET,
    gridStyle: str | None = _UNSET,
    radius: int | None = _UNSET,
    padding: int | None = _UNSET,
    paddingX: int | None = _UNSET,
    paddingY: int | None = _UNSET,
    emphasis: str | None = _UNSET,
    focus: str | None = _UNSET,
    palette: list[str] | None = _UNSET,
) -> dict:
    """Table chrome. Every argument is painted by ``Render``.

    Colors are hex strings such as ``#112233``. ``gridStyle`` is ``solid``,
    ``dashed``, ``dotted``, or ``none``. ``radius`` is 0 to 48 pixels.
    ``padding`` is 0 to 64 and sets both axes. ``paddingX`` and ``paddingY``
    set one axis and must agree with ``padding`` when both are supplied.
    ``palette`` is one to eight hex colors. The first is the accent unless
    ``emphasis`` repeats it. The second is the focus ring when ``focus`` is
    omitted. Two or more colors also draw the palette bar. ``None`` resets
    that property to the theme or catalog color. It does not paint transparent.
    """
    colors = {}
    for key, value in (
        ("background", background), ("surface", surface), ("foreground", foreground),
        ("muted", muted), ("label", label), ("border", border), ("grid", grid),
        ("emphasis", emphasis), ("focus", focus),
    ):
        if value is not _UNSET:
            colors[key] = _color(value, optional=True)
    if gridStyle is not _UNSET and gridStyle is not None and gridStyle not in ("solid", "dashed", "dotted", "none"):
        raise TableError("GRID_STYLE")
    radius = radius if radius is _UNSET else _px(radius, 48)
    padding = padding if padding is _UNSET else _px(padding, 64)
    paddingX = paddingX if paddingX is _UNSET else _px(paddingX, 64)
    paddingY = paddingY if paddingY is _UNSET else _px(paddingY, 64)
    if padding is not _UNSET and paddingX is not _UNSET and padding != paddingX:
        raise TableError("CHROME_CONFLICT")
    if padding is not _UNSET and paddingY is not _UNSET and padding != paddingY:
        raise TableError("CHROME_CONFLICT")
    if palette is not _UNSET and palette is not None:
        if isinstance(palette, str) or not isinstance(palette, (list, tuple)) or not 1 <= len(palette) <= 8:
            raise TableError("PALETTE_VALUE")
        palette = [_color(item) for item in palette]
    if emphasis is not _UNSET and palette is not _UNSET:
        if (emphasis is None) != (palette is None):
            raise TableError("CHROME_CONFLICT")
        if emphasis is not None and palette[0] != emphasis:
            raise TableError("CHROME_CONFLICT")
    pairs = list(colors.items())
    if gridStyle is not _UNSET:
        pairs.append(("gridStyle", gridStyle))
    if radius is not _UNSET:
        pairs.append(("radius", radius))
    if padding is not _UNSET:
        pairs.append(("padding", padding))
    if paddingX is not _UNSET:
        pairs.append(("paddingX", paddingX))
    if paddingY is not _UNSET:
        pairs.append(("paddingY", paddingY))
    if palette is not _UNSET:
        pairs.append(("palette", palette))
    return _style("ChromeParams", pairs)


def _named_theme(name: str) -> dict:
    if not isinstance(name, str) or not name:
        raise TableError("THEME_UNKNOWN")
    return ThemeParams(name)


def _choose_theme(theme, theme_params, *, default=False):
    """A catalog name, a ThemeParams object, or both when they name the same design."""
    object_missing = theme_params is _UNSET or theme_params is None
    name_missing = theme is _UNSET or theme is None
    if object_missing and name_missing:
        if default:
            return _named_theme("nocturne")
        raise TableError("THEME_UNKNOWN")
    if not object_missing:
        if not isinstance(theme_params, dict) or theme_params.get("constructor") != "ThemeParams":
            raise TableError("STYLE_OBJECT")
        if not name_missing:
            allowed = {theme_params.get("name")}
            if theme_params.get("extends"):
                allowed.add(theme_params["extends"])
            if theme not in allowed:
                raise TableError("THEME_CONFLICT")
        return theme_params
    return _named_theme(theme)


def _as_frame(data, *, include_index=False):
    from .frames import as_polars

    frame = as_polars(data, include_index=include_index)
    if frame is None and isinstance(data, dict):
        frame = pl.DataFrame(data)
    if frame is None:
        raise TableError("TABLE_DATA")
    if frame.width < 1:
        raise TableError("TABLE_DATA")
    if len(set(frame.columns)) != frame.width:
        raise TableError("TABLE_COLUMNS")
    return frame


def _column_type(dtype):
    text = str(dtype)
    if dtype == pl.Boolean:
        return "logical"
    if dtype.is_integer():
        return "integer"
    if dtype.is_float():
        return "number"
    if dtype == pl.Date:
        return "date"
    if dtype == pl.Datetime:
        return "datetime"
    if "String" in text or "Utf8" in text or "Categorical" in text:
        return "character"
    if dtype.__class__.__name__ in {"Decimal", "Duration", "List", "Array", "Struct", "Object", "Binary", "Time"}:
        raise TableError("UNSUPPORTED_TYPE: " + str(dtype))
    return "character"


def _python_value(value, kind):
    if value is None:
        return None
    if kind == "logical":
        return bool(value)
    if kind == "integer":
        if isinstance(value, bool):
            raise TableError("INTEGER_RANGE")
        if isinstance(value, float):
            if not math.isfinite(value) or not value.is_integer():
                raise TableError("INTEGER_RANGE")
        return int(value)
    if kind == "number":
        if isinstance(value, float) and value != value or value in (float("inf"), float("-inf")):
            raise TableError("NONFINITE")
        return float(value)
    if kind == "date":
        return value.isoformat() if hasattr(value, "isoformat") else str(value)
    if kind == "datetime":
        if isinstance(value, datetime):
            return value.isoformat()
        return str(value)
    return str(value)


def _temporal_values(series, dtype, kind):
    # Bound native epochs before asking chrono/Python for calendar objects.
    # Otherwise a Polars FFI panic can bypass ordinary exception handling.
    epochs = series.cast(pl.Int64)
    low, high = epochs.min(), epochs.max()
    if kind == "date":
        minimum, maximum = -719162, 2932896
        pattern = "%Y-%m-%d"
    else:
        scale = {"ms": 1000, "us": 1000000, "ns": 1000000000}[dtype.time_unit]
        minimum, maximum = -62135596800 * scale, 253402300800 * scale - 1
        fraction = "%.9f" if dtype.time_unit == "ns" else "%.6f"
        pattern = "%Y-%m-%dT%H:%M:%S" + fraction + ("%::z" if dtype.time_zone else "")
    if (low is not None and low < minimum) or (high is not None and high > maximum):
        raise TableError("UNSUPPORTED_TYPE: temporal range")
    values = series.dt.strftime(pattern).to_list()
    out = []
    for value in values:
        if value is None:
            out.append(None)
            continue
        if not re.match(r"[0-9]{4}-", value) or value.startswith("0000-"):
            raise TableError("UNSUPPORTED_TYPE: temporal range")
        if kind == "datetime" and dtype.time_unit != "ns":
            # Match datetime.isoformat's existing microsecond text contract
            # without materializing a datetime or losing native resolution.
            value = re.sub(r"[.]000000(?=[+-]|$)", "", value)
            if dtype.time_zone and value.endswith(":00"):
                value = value[:-3]
        out.append(value)
    return out


def _frame_payload(frame):
    columns = {}
    types = {}
    for name, dtype in zip(frame.columns, frame.dtypes):
        kind = _column_type(dtype)
        types[name] = kind
        if kind in ("date", "datetime"):
            columns[name] = _temporal_values(frame[name], dtype, kind)
        elif kind == "number":
            series = frame[name]
            if not series.is_finite().all():
                raise TableError("NONFINITE")
            columns[name] = series.to_list()
        else:
            columns[name] = [_python_value(value, kind) for value in frame[name].to_list()]
    return columns, types, list(frame.columns)


def _copy_arrow_array(array):
    """Copy one Arrow column. ``from_arrow`` would keep the caller's buffers."""
    import pyarrow as pa

    if isinstance(array, pa.ChunkedArray):
        array = array.combine_chunks()
    if pa.types.is_dictionary(array.type):
        return pa.DictionaryArray.from_arrays(
            _copy_arrow_array(array.indices),
            _copy_arrow_array(array.dictionary),
            ordered=array.type.ordered,
        )
    # A non-zero offset still points at the parent allocation. Materialize the slice.
    if array.offset:
        array = pa.concat_arrays([array])
    buffers = [None if buf is None else pa.py_buffer(buf.to_pybytes()) for buf in array.buffers()]
    return pa.Array.from_buffers(array.type, len(array), buffers, null_count=array.null_count, offset=array.offset)


def _own_frame(frame):
    """Admission snapshot. Each Arrow buffer is copied once.

    ``clone()`` and ``from_arrow`` share the caller's buffers, so a numpy array
    the caller still holds can change rendered values under the stored digest.
    Canonical JSON does not include this frame. A style-only Update keeps it.
    It is replaced only when the columns are replaced.
    """
    import pyarrow as pa

    table = frame.to_arrow()
    copied = pa.table(
        [_copy_arrow_array(table.column(index)) for index in range(table.num_columns)],
        names=table.column_names,
    )
    owned = pl.from_arrow(copied)
    if isinstance(owned, pl.Series):
        owned = owned.to_frame()
    return owned


def _styles_of(items):
    if items is _UNSET:
        return []
    if items is None:
        return None
    if isinstance(items, dict) and "constructor" in items:
        return [items]
    vectorized = {"ColumnStyleParams", "HeaderPathParams", "HeaderStyleParams", "CellStyleParams", "ConditionalStyleParams", "FootnoteStyleParams", "AnnotationStyleParams"}
    if isinstance(items, (list, tuple)) and items and all(isinstance(item, dict) and "constructor" in item for item in items):
        if any(item["constructor"] in vectorized for item in items):
            raise TableError("STYLE_OBJECT")
        return list(items)
    raise TableError("STYLE_OBJECT")


def _blank_presentation(theme):
    return {
        "theme": theme if isinstance(theme, dict) else ThemeParams(theme),
        "title": None,
        "subtitle": None,
        "caption": None,
        "density": "comfortable",
        "ChromeParams": {},
        "TitleStyleParams": {},
        "TextStyleParams": {},
        "ColumnStyleParams": {},
        "HeaderStyleParams": {"*": {}},
        "CellStyleParams": {},
        "ConditionalStyleParams": [],
        "FootnoteStyleParams": [],
        "AnnotationStyleParams": [],
        "UncertaintyStyleParams": None,
        "HierarchyStyleParams": None,
    }


def _merge_column(presentation, supplied):
    column = supplied.get("column")
    if not isinstance(column, str) or not column:
        raise TableError("COLUMN_UNKNOWN")
    slot = presentation["ColumnStyleParams"].setdefault(column, {"column": column})
    _merge_map(slot, supplied)
    if set(slot) <= {"column"}:
        presentation["ColumnStyleParams"].pop(column, None)


def _clear_paths(presentation):
    for column, slot in list(presentation["ColumnStyleParams"].items()):
        slot["group"] = None
        slot["header_path"] = None
        if set(slot) <= {"column"}:
            presentation["ColumnStyleParams"].pop(column, None)


def _apply_assignments(presentation, style):
    for supplied in style.get("assignments") or []:
        name = style["constructor"]
        if name in {"ColumnStyleParams", "HeaderPathParams"}:
            _merge_column(presentation, supplied)
        elif name == "HeaderStyleParams":
            key = supplied.get("column") or "*"
            payload = dict(supplied)
            if key == "*":
                payload.pop("column", None)
            slot = presentation["HeaderStyleParams"].setdefault(key, {})
            _merge_map(slot, payload)
        elif name == "CellStyleParams":
            key = f"{supplied['row']}:{supplied['column']}"
            slot = presentation["CellStyleParams"].setdefault(key, {"row": supplied["row"], "column": supplied["column"]})
            _merge_map(slot, supplied)
        elif name == "ConditionalStyleParams":
            kept = [rule for rule in presentation["ConditionalStyleParams"] if not _same_rule(rule, supplied)]
            if supplied.get("clear") is True:
                presentation["ConditionalStyleParams"] = kept
            else:
                kept.append({k: v for k, v in supplied.items() if k != "clear" and v is not None})
                presentation["ConditionalStyleParams"] = kept
        else:
            raise TableError("STYLE_OBJECT")


def _apply_styles(presentation, styles):
    if not styles:
        return
    for style in styles:
        name = style["constructor"]
        supplied = dict(style["supplied"]) if "supplied" in style else {}
        if name == "ChromeParams":
            _merge_map(presentation["ChromeParams"], supplied)
        elif name == "TitleStyleParams":
            _merge_map(presentation["TitleStyleParams"], supplied)
        elif name == "TextStyleParams":
            _merge_map(presentation["TextStyleParams"], supplied)
        elif name in {"ColumnStyleParams", "HeaderPathParams", "HeaderStyleParams", "CellStyleParams", "ConditionalStyleParams"}:
            _apply_assignments(presentation, style)
        elif name == "AnnotationStyleParams":
            for note in style.get("notes") or []:
                presentation["AnnotationStyleParams"].append(dict(note))
        elif name == "UncertaintyStyleParams":
            presentation["UncertaintyStyleParams"] = supplied
        elif name == "HierarchyStyleParams":
            presentation["HierarchyStyleParams"] = supplied
        elif name == "InteractionParams":
            slot = presentation.setdefault("InteractionParams", {})
            for key, value in supplied.items():
                if value is None:
                    slot.pop(key, None)
                else:
                    slot[key] = value
            if not slot:
                presentation.pop("InteractionParams", None)
        elif name == "DataWindowParams":
            slot = presentation.setdefault("DataWindowParams", {})
            for key, value in supplied.items():
                if value is None:
                    slot.pop(key, None)
                else:
                    slot[key] = value
            if not slot:
                presentation.pop("DataWindowParams", None)
        else:
            raise TableError("STYLE_OBJECT")


def _merge_map(slot, supplied):
    """None is stored as a reset. Effective style skips it and the theme shows through."""
    for key, value in supplied.items():
        slot[key] = value


def _merge_kept(slot, supplied):
    """Fold one theme layer onto another. None removes the parent property."""
    for key, value in supplied.items():
        if key == "column":
            continue
        if value is None:
            slot.pop(key, None)
        else:
            slot[key] = value
    return slot


def _theme_layers(theme):
    columns, headers, title, text, chrome = {}, {}, {}, {}, {}
    styles = theme.get("styles") if isinstance(theme, dict) else None
    for style in styles or []:
        name = style.get("constructor")
        if name == "ChromeParams":
            _merge_kept(chrome, style.get("supplied") or {})
        elif name == "TitleStyleParams":
            _merge_kept(title, style.get("supplied") or {})
        elif name == "TextStyleParams":
            _merge_kept(text, style.get("supplied") or {})
        elif name == "ColumnStyleParams":
            for slot in style.get("assignments") or []:
                column = slot.get("column")
                if column:
                    _merge_kept(columns.setdefault(column, {}), slot)
        elif name == "HeaderStyleParams":
            for slot in style.get("assignments") or []:
                key = slot.get("column") or "*"
                _merge_kept(headers.setdefault(key, {}), slot)
    return {"columns": columns, "headers": headers, "title": title, "text": text, "chrome": chrome}


def _overlay(base, override):
    out = dict(base)
    for key, value in override.items():
        if key == "column" or value is None:
            continue
        out[key] = value
    return out


def _effective_column(presentation, column):
    theme_columns = _theme_layers(presentation.get("theme"))["columns"]
    layered = _overlay({}, theme_columns.get("*") or {})
    layered = _overlay(layered, theme_columns.get(column) or {})
    return _overlay(layered, (presentation.get("ColumnStyleParams") or {}).get(column) or {})


def _effective_header(presentation, column):
    theme_headers = _theme_layers(presentation.get("theme"))["headers"]
    table = presentation.get("HeaderStyleParams") or {}
    layered = _overlay({}, theme_headers.get("*") or {})
    layered = _overlay(layered, theme_headers.get(column) or {})
    layered = _overlay(layered, table.get("*") or {})
    return _overlay(layered, table.get(column) or {})


def _expand_column_star(presentation, names):
    """``ColumnStyleParams(column='*')`` means every column of this table."""
    star = presentation["ColumnStyleParams"].pop("*", None)
    if not star:
        return
    payload = {key: value for key, value in star.items() if key != "column"}
    if not payload:
        return
    for column in names:
        existing = presentation["ColumnStyleParams"].get(column)
        slot = {"column": column}
        _merge_map(slot, payload)
        if existing:
            _merge_map(slot, {key: value for key, value in existing.items() if key != "column"})
        presentation["ColumnStyleParams"][column] = slot


def _style_field(style, key):
    if style is _UNSET or style is None or not isinstance(style, dict):
        return _UNSET
    supplied = style.get("supplied")
    if not isinstance(supplied, dict) or key not in supplied:
        return _UNSET
    return supplied[key]


def _refuse_title_conflict(title, subtitle, title_style):
    text = _style_field(title_style, "text")
    subtext = _style_field(title_style, "subtext")
    if title is not _UNSET and title is not None and text is not _UNSET and text != title:
        raise TableError("TITLE_CONFLICT")
    if subtitle is not _UNSET and subtitle is not None and subtext is not _UNSET and subtext != subtitle:
        raise TableError("TITLE_CONFLICT")


def _visible_text(presentation, field, key, layers):
    style = presentation.get("TitleStyleParams") or {}
    if key == "text" and style.get("show") is False:
        return None
    if key in style and style[key] is not None:
        return style[key]
    if presentation.get(field) is not None:
        return presentation[field]
    return layers["title"].get(key)


def _annotation_html(notes):
    parts = []
    marks = {}
    number = 0
    for item in notes:
        column = item.get("column")
        if column:
            number += 1
            marker = str(number)
            marks.setdefault(column, []).append(marker)
            parts.append(
                f'<p class="te-annotation" id="an-{marker}"><sup>{marker}</sup> {html.escape(item["text"])}</p>'
            )
        else:
            parts.append(f'<p class="te-annotation">{html.escape(item["text"])}</p>')
    return "".join(parts), marks


def _same_rule(rule, supplied):
    return rule.get("column") == supplied.get("column") and rule.get("comparison") == supplied.get("comparison") and rule.get("value") == supplied.get("value")


def _check_columns(presentation, names):
    known = set(names)
    for column in presentation["ColumnStyleParams"]:
        if column not in known:
            raise TableError("COLUMN_UNKNOWN")
    layers = _theme_layers(presentation.get("theme"))
    for column in list(layers["columns"]) + list(layers["headers"]):
        if column != "*" and column not in known:
            raise TableError("COLUMN_UNKNOWN")
    for cell in presentation["CellStyleParams"].values():
        if cell["column"] not in known:
            raise TableError("COLUMN_UNKNOWN")
    for rule in presentation["ConditionalStyleParams"]:
        if rule["column"] not in known:
            raise TableError("COLUMN_UNKNOWN")
    for note in presentation["AnnotationStyleParams"]:
        if note.get("column") not in (None, "") and note["column"] not in known:
            raise TableError("COLUMN_UNKNOWN")
    hierarchy = presentation["HierarchyStyleParams"]
    if hierarchy:
        if hierarchy.get("column") not in known:
            raise TableError("HIERARCHY_COLUMN")
        if ("parent" in hierarchy) != ("id" in hierarchy):
            raise TableError("HIERARCHY_COLUMN")
        if hierarchy.get("parent") not in (None, "") and hierarchy.get("parent") not in known:
            raise TableError("HIERARCHY_COLUMN")
        if hierarchy.get("id") not in (None, "") and hierarchy.get("id") not in known:
            raise TableError("HIERARCHY_COLUMN")
    uncertainty = presentation["UncertaintyStyleParams"]
    if uncertainty:
        for key in ("estimate", "lower", "upper"):
            if uncertainty[key] not in known:
                raise TableError("UNCERTAINTY_COLUMN")


def _authoring_document(frame, authoring):
    if authoring is None:
        return None
    if not isinstance(authoring, dict) or authoring.get("constructor") != "Authoring":
        raise TableError("AUTHORING_REQUIRED")
    supplied = authoring["supplied"]
    source = dataset(
        frame,
        id=supplied["id"],
        key=supplied["key"],
        grain=supplied["grain"],
        lineage=supplied["lineage"],
        qualifications=supplied["qualifications"],
        coverage=supplied["coverage"],
        field=supplied["field"],
    )
    return document([source], id=supplied["document_id"])


def _number_token(value):
    if not math.isfinite(value):
        raise TableError("NONFINITE")
    if value == 0.0 and math.copysign(1.0, value) < 0:
        return "-0.0"
    if abs(value) < 1e15 and value.is_integer():
        return str(int(value))
    short = format(value, ".15g")
    if float(short) == value:
        return short
    # Seventeen significant decimal digits round-trip every finite binary64.
    return format(value, ".17g")


def _integer_token(value):
    if abs(value) <= 2**53 and int(float(value)) == value:
        return str(value)
    return json.dumps(str(value), ensure_ascii=False)


def _canonical_dumps(value):
    """Canonical JSON. Finite floats use the R token. Integers above 2**53 are quoted decimals."""
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return _integer_token(value)
    if isinstance(value, float):
        return _number_token(value)
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, (list, tuple)):
        # Only heterogeneous sequences require per-item dispatch. A float
        # column, including exponent notation and nulls, always uses native code.
        if value and type(value[0]) in (float, type(None)):
            try:
                encoded = _encode_decimal_column(value)
            except ValueError as error:
                raise TableError("NONFINITE") from error
            if encoded is not None:
                return encoded
        if len(value) >= 64:
            if all(type(item) is str or item is None for item in value):
                return json.dumps(value, ensure_ascii=False, separators=(",", ":"))
            if all(item is None or (type(item) is int and abs(item) <= 2**53) for item in value):
                return json.dumps(value, separators=(",", ":"))
        return "[" + ",".join(_canonical_dumps(item) for item in value) + "]"
    if isinstance(value, dict):
        return "{" + ",".join(
            json.dumps(key, ensure_ascii=False) + ":" + _canonical_dumps(value[key]) for key in sorted(value)
        ) + "}"
    raise TableError("TABLE_JSON")


_INTEGER_TEXT = re.compile(r"^-?(?:0|[1-9][0-9]*)$")


def _restore_number(value):
    if value is None:
        return None
    if isinstance(value, bool) or isinstance(value, str):
        raise TableError("NONFINITE")
    if isinstance(value, int):
        # A whole-number token is still binary64 when the integer is exact.
        if int(float(value)) != value:
            raise TableError("NONFINITE")
        return float(value)
    if isinstance(value, float):
        if not math.isfinite(value):
            raise TableError("NONFINITE")
        return value
    raise TableError("NONFINITE")


def _restore_integer(value):
    if value is None:
        return None
    if isinstance(value, bool):
        raise TableError("INTEGER_RANGE")
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        if not math.isfinite(value) or not value.is_integer() or abs(value) > 2**53:
            raise TableError("INTEGER_RANGE")
        return int(value)
    if isinstance(value, str) and _INTEGER_TEXT.fullmatch(value):
        return int(value)
    raise TableError("INTEGER_RANGE")


def _restore_columns(columns, types):
    restored = {}
    for name, values in columns.items():
        kind = types.get(name)
        if kind == "number":
            restored[name] = [_restore_number(value) for value in values]
        elif kind == "integer":
            restored[name] = [_restore_integer(value) for value in values]
        else:
            restored[name] = values
    return restored


def _digest(columns, order, suppressed, types):
    payload = {"columns": columns, "order": order, "suppressed": suppressed, "types": types}
    encoded = _canonical_dumps(payload)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def _refuse_formats(presentation, order):
    for column in order:
        style = _effective_column(presentation, column)
        if style.get("percent") is True and style.get("currency"):
            raise TableError(f"FORMAT_CONFLICT: column {column} cannot use currency and percent together")


def _refuse_widths(columns, types, order, presentation):
    for column in order:
        style = _effective_column(presentation, column)
        header = style.get("header") or column
        numeric = types[column] in ("integer", "number")
        _column_widths(str(header), numeric, style, column)


def _finish(columns, types, order, suppressed, presentation, authoring, values_digest=None, native=None):
    _expand_column_star(presentation, order)
    _check_columns(presentation, order)
    _refuse_formats(presentation, order)
    _refuse_widths(columns, types, order, presentation)
    if values_digest is None:
        values_digest = _digest(columns, order, suppressed, types)
    finished = {
        "constructor": "Table",
        "contract": "tableengine.table",
        "version": "1",
        "columns": columns,
        "order": order,
        "types": types,
        "suppressed": suppressed,
        "presentation": presentation,
        "authoring": authoring,
        "values_digest": values_digest,
    }
    if native is not None:
        finished["native"] = native
    return finished


def _prepare_notes(notes):
    prepared = []
    seen = set()
    for index, note in enumerate(notes):
        supplied = {"text": note["text"]}
        explicit = note.get("marker") is not None
        if explicit:
            supplied["marker"] = note["marker"]
        supplied["marker_supplied"] = explicit
        if not explicit:
            supplied["marker"] = str(index + 1)
        if supplied["marker"] in seen:
            raise TableError("TARGET_DUPLICATE")
        seen.add(supplied["marker"])
        prepared.append(supplied)
    return prepared


def _footnotes_from(style):
    if style is _UNSET or style is None:
        return []
    if isinstance(style, dict) and style.get("constructor") == "FootnoteStyleParams":
        return _prepare_notes(style.get("notes") or [])
    raise TableError("STYLE_OBJECT")


def _text_color(style):
    if style is _UNSET or style is None or not isinstance(style, dict):
        return _UNSET
    supplied = style.get("supplied")
    if not isinstance(supplied, dict) or "color" not in supplied:
        return _UNSET
    return supplied["color"]


def _refuse_chrome_conflict(text_style, chrome, stored_text=None):
    if chrome is _UNSET or chrome is None:
        return
    if not isinstance(chrome, dict) or chrome.get("constructor") != "ChromeParams":
        raise TableError("STYLE_OBJECT")
    supplied = chrome.get("supplied") or {}
    if "foreground" not in supplied:
        return
    foreground = supplied["foreground"]
    candidates = []
    incoming = _text_color(text_style)
    if incoming is not _UNSET:
        candidates.append(incoming)
    elif stored_text and "color" in stored_text:
        candidates.append(stored_text["color"])
    for color in candidates:
        if color != foreground:
            raise TableError("CHROME_CONFLICT")


def Table(data, theme: str | None = None, ThemeParams: dict | None = None, title: str | None = None, subtitle: str | None = None, caption: str | None = None, density: str = "comfortable", footnotes=None, ChromeParams=_UNSET, TitleStyleParams=_UNSET, TextStyleParams=_UNSET, ColumnStyleParams=_UNSET, HeaderPathParams=_UNSET, HeaderStyleParams=_UNSET, CellStyleParams=_UNSET, ConditionalStyleParams=_UNSET, FootnoteStyleParams=_UNSET, AnnotationStyleParams=_UNSET, UncertaintyStyleParams=_UNSET, HierarchyStyleParams=_UNSET, InteractionParams=_UNSET, DataWindowParams=_UNSET, Authoring=None, *, include_index=False):
    """Admit a Polars or pandas frame, or a column dict.

    ``theme`` is a name from ``theme_names()``. The default is nocturne.
    ``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
    when ``theme`` is that object's name or its ``extends`` parent.
    Structured arguments use the same name as their constructor:
    ``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
    ``None`` resets that property to the theme or built-in default.
    ``ChromeParams`` paints the background,
    surface, palette, grid, radius, and padding. ``density`` is
    ``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
    is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
    ``TitleStyleParams(text=)`` must agree when both are supplied.
    ``Authoring`` stores a governed document. It does not choose an aggregate.
    ``DataWindowParams`` selects the rows placed in a later grid payload. It
    does not drop admitted rows.
    ``include_index`` adds a pandas index as a column. The default leaves it out.
    A Polars frame is admitted as given.
    """
    _refuse_title_conflict(title, subtitle, TitleStyleParams)
    _refuse_chrome_conflict(TextStyleParams, ChromeParams)
    if density not in ("comfortable", "compact"):
        raise TableError("DENSITY")
    if footnotes is not None and FootnoteStyleParams is not _UNSET:
        raise TableError("FOOTNOTE_CONFLICT")
    frame = _as_frame(data, include_index=include_index)
    presentation = _blank_presentation(_choose_theme(theme, ThemeParams, default=True))
    presentation["title"] = title
    presentation["subtitle"] = subtitle
    presentation["caption"] = caption
    presentation["density"] = density
    for group in (ChromeParams, TitleStyleParams, TextStyleParams, ColumnStyleParams, HeaderPathParams, HeaderStyleParams, CellStyleParams, ConditionalStyleParams, AnnotationStyleParams, UncertaintyStyleParams, HierarchyStyleParams, InteractionParams, DataWindowParams):
        parsed = _styles_of(group)
        if parsed:
            _apply_styles(presentation, parsed)
    if footnotes is not None:
        if not isinstance(footnotes, (list, tuple)) or not all(isinstance(item, str) and item for item in footnotes):
            raise TableError("FOOTNOTE_TEXT")
        presentation["FootnoteStyleParams"] = [{"text": item, "marker": str(index + 1), "marker_supplied": False} for index, item in enumerate(footnotes)]
    else:
        presentation["FootnoteStyleParams"] = _footnotes_from(FootnoteStyleParams)
    columns, types, order = _frame_payload(frame)
    return _finish(columns, types, order, {}, presentation, _authoring_document(frame, Authoring), native=_own_frame(frame))


def Update(table, data=_UNSET, theme=_UNSET, ThemeParams=_UNSET, title=_UNSET, subtitle=_UNSET, caption=_UNSET, density=_UNSET, ChromeParams=_UNSET, TitleStyleParams=_UNSET, TextStyleParams=_UNSET, ColumnStyleParams=_UNSET, HeaderPathParams=_UNSET, HeaderStyleParams=_UNSET, CellStyleParams=_UNSET, ConditionalStyleParams=_UNSET, FootnoteStyleParams=_UNSET, AnnotationStyleParams=_UNSET, UncertaintyStyleParams=_UNSET, HierarchyStyleParams=_UNSET, InteractionParams=_UNSET, DataWindowParams=_UNSET, *, include_index=False):
    """Change presentation or replace the admitted frame.

    A style-only change keeps ``values_digest``. ``theme`` selects a catalog
    design. ``ThemeParams`` supplies a theme object. ``ThemeParams=None``
    drops derived theme styles and keeps the parent catalog design.
    Column, header, cell, and chrome styles merge by target. ``None`` resets
    that property to the theme or built-in default. Conditional rules replace
    the same column, comparison, and value. Footnotes, the uncertainty
    specification, and the hierarchy column are replaced. Annotations are
    appended. ``title=None`` drops the table title and the theme title returns.
    ``TitleStyleParams(show=False)`` hides the title. ``InteractionParams=None``
    restores every interaction default. ``DataWindowParams=None`` clears a
    stored row window so the next render sends every admitted row.
    A table created with ``Authoring`` refuses ``data=``.
    ``include_index`` adds a pandas index as a column when ``data`` is a pandas frame.
    """
    _refuse_title_conflict(title, subtitle, TitleStyleParams)
    _refuse_chrome_conflict(TextStyleParams, ChromeParams, None if not isinstance(table, dict) else (table.get("presentation") or {}).get("TextStyleParams"))
    if not isinstance(table, dict) or table.get("constructor") != "Table":
        raise TableError("UPDATE_OBJECT")
    presentation = json.loads(json.dumps(table["presentation"]))
    columns, types, order, suppressed = table["columns"], table["types"], list(table["order"]), json.loads(json.dumps(table["suppressed"]))
    authoring = table["authoring"]
    native = table.get("native")
    if data is not _UNSET:
        if authoring is not None:
            raise TableError("AUTHORING_DATA")
        frame = _as_frame(data, include_index=include_index)
        columns, types, order = _frame_payload(frame)
        suppressed = {}
        native = _own_frame(frame)
    if ThemeParams is None and theme is _UNSET:
        current = presentation.get("theme") or {}
        parent = current.get("extends") or current.get("name")
        presentation["theme"] = _named_theme(parent)
    elif theme is not _UNSET or ThemeParams is not _UNSET:
        presentation["theme"] = _choose_theme(theme, ThemeParams)
    if title is not _UNSET:
        presentation["title"] = title
        if title is None:
            presentation["TitleStyleParams"]["text"] = None
        elif "text" in presentation["TitleStyleParams"]:
            presentation["TitleStyleParams"]["text"] = title
    if subtitle is not _UNSET:
        presentation["subtitle"] = subtitle
        if subtitle is None:
            presentation["TitleStyleParams"]["subtext"] = None
        elif "subtext" in presentation["TitleStyleParams"]:
            presentation["TitleStyleParams"]["subtext"] = subtitle
    if caption is not _UNSET:
        presentation["caption"] = caption
    if density is not _UNSET:
        if density not in ("comfortable", "compact"):
            raise TableError("DENSITY")
        presentation["density"] = density
    for name, group in (
        ("ChromeParams", ChromeParams), ("TitleStyleParams", TitleStyleParams), ("TextStyleParams", TextStyleParams), ("ColumnStyleParams", ColumnStyleParams),
        ("HeaderPathParams", HeaderPathParams), ("HeaderStyleParams", HeaderStyleParams), ("CellStyleParams", CellStyleParams),
        ("ConditionalStyleParams", ConditionalStyleParams), ("AnnotationStyleParams", AnnotationStyleParams),
        ("UncertaintyStyleParams", UncertaintyStyleParams), ("HierarchyStyleParams", HierarchyStyleParams),
        ("InteractionParams", InteractionParams), ("DataWindowParams", DataWindowParams),
    ):
        if group is _UNSET:
            continue
        if group is None and name == "InteractionParams":
            presentation.pop("InteractionParams", None)
            continue
        if group is None and name == "DataWindowParams":
            presentation.pop("DataWindowParams", None)
            continue
        if group is None and name == "HeaderPathParams":
            _clear_paths(presentation)
            continue
        if group is None:
            presentation[name] = {
                "ChromeParams": {}, "TitleStyleParams": {}, "TextStyleParams": {}, "ColumnStyleParams": {}, "HeaderStyleParams": {"*": {}},
                "CellStyleParams": {}, "ConditionalStyleParams": [], "AnnotationStyleParams": [],
                "UncertaintyStyleParams": None, "HierarchyStyleParams": None,
            }[name]
            continue
        _apply_styles(presentation, _styles_of(group))
    if FootnoteStyleParams is not _UNSET:
        presentation["FootnoteStyleParams"] = [] if FootnoteStyleParams is None else _footnotes_from(FootnoteStyleParams)
    kept = table["values_digest"] if data is _UNSET else None
    return _finish(columns, types, order, suppressed, presentation, authoring, kept, native)


def authoring_document(table):
    """Return the governed document stored on the table."""
    if not isinstance(table, dict) or table.get("authoring") is None:
        raise TableError("AUTHORING_REQUIRED")
    return table["authoring"]


def replace_authoring(table, authored):
    """Replace the governed document after validation. The document id must stay the same."""
    if not isinstance(table, dict) or table.get("constructor") != "Table":
        raise TableError("UPDATE_OBJECT")
    validate(authored)
    current = table.get("authoring")
    if current is not None and authored.get("id") != current.get("id"):
        raise TableError("AUTHORING_IDENTITY")
    updated = dict(table)
    updated["authoring"] = authored
    return updated


def project_authoring(table):
    """Refresh displayed columns from the governed document without changing presentation."""
    authored = authoring_document(table)
    source = authored["sources"][0]
    validate_annotations(source)
    fields = [field["id"] for field in source["fields"]]
    columns = {field: [] for field in fields}
    suppressed = {}
    kinds = {field: set() for field in fields}
    for row_index, row in enumerate(source["rows"], start=1):
        for field in fields:
            cell = row["values"][field]
            kind = cell["type"]
            if kind == "suppressed":
                columns[field].append(None)
                suppressed.setdefault(field, []).append(row_index)
            elif kind == "missing":
                columns[field].append(None)
            elif kind == "integer":
                columns[field].append(int(cell["raw"]))
                kinds[field].add(kind)
            elif kind == "number":
                columns[field].append(float(cell["raw"]))
                kinds[field].add(kind)
            elif kind == "boolean":
                columns[field].append(cell["raw"] == "true")
                kinds[field].add(kind)
            else:
                columns[field].append(None if cell.get("raw") is None else str(cell["raw"]))
                kinds[field].add(kind)
    types = {}
    for field in fields:
        seen = kinds[field]
        previous = table["types"].get(field)
        if not seen:
            types[field] = previous or "character"
        elif seen <= {"integer"}:
            types[field] = "integer"
        elif seen <= {"integer", "number"}:
            types[field] = "number"
        elif seen <= {"boolean"}:
            types[field] = "logical"
        elif seen <= {"string"} and previous == "date":
            types[field] = "date"
        else:
            types[field] = "character"
    return _finish(columns, types, fields, suppressed, table["presentation"], authored)


def _paint_tokens(tokens, catalog, style, mapping):
    for key, token in mapping:
        if key not in style:
            continue
        value = style[key]
        if value is None:
            continue
        tokens[token] = value


_CHROME_FIELDS = (
    ("background", "background"), ("surface", "surface"), ("foreground", "foreground"),
    ("muted", "muted"), ("label", "label"), ("border", "border"), ("grid", "grid"),
    ("gridStyle", "grid_style"), ("radius", "radius"), ("emphasis", "emphasis"), ("focus", "focus"),
)
_CHROME_CLEARED = {
    "background": "transparent", "surface": "transparent", "foreground": "transparent",
    "muted": "transparent", "label": "transparent", "border": "transparent", "grid": "transparent",
    "grid_style": "none", "radius": 0, "emphasis": "transparent", "focus": "transparent",
    "padding_x": 0, "padding_y": 0,
}


def _paint_chrome(tokens, chrome, *, block):
    """Theme chrome replaces catalog colors. A table ``None`` leaves the theme color."""
    del block
    if not chrome:
        return
    for key, token in _CHROME_FIELDS:
        if key not in chrome:
            continue
        value = chrome[key]
        if value is None:
            continue
        tokens[token] = value
    touched = False
    if "padding" in chrome and chrome["padding"] is not None:
        touched = True
        tokens["padding_x"] = chrome["padding"]
        tokens["padding_y"] = chrome["padding"]
    if "paddingX" in chrome and chrome["paddingX"] is not None:
        touched = True
        tokens["padding_x"] = chrome["paddingX"]
    if "paddingY" in chrome and chrome["paddingY"] is not None:
        touched = True
        tokens["padding_y"] = chrome["paddingY"]
    if touched:
        tokens["padding_supplied"] = True
    if "palette" not in chrome or chrome["palette"] is None:
        return
    value = chrome["palette"]
    tokens["palette"] = list(value)
    tokens["palette_supplied"] = True
    if "emphasis" not in chrome:
        tokens["emphasis"] = value[0]
    if "focus" not in chrome and len(value) > 1:
        tokens["focus"] = value[1]


def _resolved_tokens(presentation):
    """Catalog, then theme, then table. A reset chrome value lets the theme return."""
    theme = presentation.get("theme")
    if isinstance(theme, dict) and theme.get("constructor") == "ThemeParams":
        parent = theme.get("extends") or theme.get("name")
    else:
        parent = theme
    layers = _theme_layers(theme)
    catalog = theme_tokens(parent)
    tokens = dict(catalog)
    title_map = (("fontSize", "title_size"), ("fontWeight", "title_weight"), ("color", "title_color"))
    text_map = (("fontSize", "font_size"), ("color", "foreground"), ("fontFamily", "font_family"))
    _paint_tokens(tokens, catalog, layers["title"], title_map)
    _paint_tokens(tokens, catalog, presentation.get("TitleStyleParams") or {}, title_map)
    _paint_tokens(tokens, catalog, layers["text"], text_map)
    _paint_tokens(tokens, catalog, presentation.get("TextStyleParams") or {}, text_map)
    _paint_chrome(tokens, layers.get("chrome"), block=False)
    _paint_chrome(tokens, presentation.get("ChromeParams") or {}, block=True)
    if isinstance(theme, dict) and theme.get("constructor") == "ThemeParams":
        tokens["name"] = theme.get("name")
        tokens["extends"] = theme.get("extends")
    return tokens


def Inspect(table):
    """Row count, column names, theme, and whether a title and footnotes are present.

    ``theme`` is the table's own theme name. ``extends`` is the catalog parent
    when the theme is derived.
    """
    if not isinstance(table, dict) or table.get("constructor") != "Table":
        raise TableError("UPDATE_OBJECT")
    tokens = _resolved_tokens(table["presentation"])
    presentation = table["presentation"]
    return {
        "nrow": len(table["columns"][table["order"][0]]),
        "ncol": len(table["order"]),
        "columns": list(table["order"]),
        "theme": tokens["name"],
        "extends": tokens["extends"],
        "density": presentation["density"],
        "supplied_title": presentation["TitleStyleParams"],
        "supplied_columns": presentation["ColumnStyleParams"],
        "conditional_rules": len(presentation["ConditionalStyleParams"]),
        "authoring": table["authoring"] is not None,
        "values_digest": table["values_digest"],
        "contrast_body": round(_contrast(tokens["foreground"], tokens["background"]), 2),
        "contrast_muted": round(_contrast(tokens["muted"], tokens["background"]), 2),
        "design_commit": tokens["design_commit"],
        "background": tokens["background"],
        "chart_grid": tokens["chart_grid"],
    }


def _channel(hex_color):
    hex_color = hex_color.lstrip("#")
    if len(hex_color) == 3:
        hex_color = "".join(ch * 2 for ch in hex_color)
    return tuple(int(hex_color[i:i + 2], 16) / 255 for i in (0, 2, 4))


def _luminance(hex_color):
    if not isinstance(hex_color, str) or not hex_color.startswith("#"):
        return 1.0
    def linear(channel):
        return channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4
    red, green, blue = _channel(hex_color)
    return 0.2126 * linear(red) + 0.7152 * linear(green) + 0.0722 * linear(blue)


def _contrast(foreground, background):
    hi, lo = sorted((_luminance(foreground), _luminance(background)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def _group_digits(text):
    sign = "-" if text.startswith("-") else ""
    body = text[1:] if sign else text
    whole, dot, frac = body.partition(".")
    grouped = []
    while whole:
        grouped.append(whole[-3:])
        whole = whole[:-3]
    return sign + ",".join(reversed(grouped)) + (dot + frac if dot else "")


def _display_number(value, style):
    if isinstance(value, int) and not isinstance(value, bool) and abs(value) > 2**53:
        if style.get("percent") is True or style.get("scientific") is True:
            raise TableError("INTEGER_RANGE")
        digits = style.get("digits")
        if style.get("currency") and digits is None:
            digits = table_defaults()["currency_digits"]
        text = str(value)
        if digits:
            text = f"{text}.{'0' * int(digits)}"
        if style.get("grouping") is True and style.get("scientific") is not True:
            text = _group_digits(text)
        currency = style.get("currency")
        if currency:
            sign = "-" if text.startswith("-") else ""
            body = text[1:] if sign else text
            text = f"{sign}{_CURRENCY[currency]}{body}"
        return text
    digits = style.get("digits")
    if style.get("currency") and digits is None:
        digits = table_defaults()["currency_digits"]
    number = float(value)
    if style.get("percent") is True:
        number *= 100.0
    if style.get("scientific") is True:
        precision = 6 if digits is None else digits
        text = format(number, f".{precision}e")
    elif digits is not None:
        text = f"{number:.{digits}f}"
    elif isinstance(value, int) and not isinstance(value, bool):
        text = str(value)
    elif number == 0.0:
        text = "-0" if math.copysign(1.0, number) < 0 else "0"
    else:
        text = format(number, ".12g")
    if style.get("grouping") is True and style.get("scientific") is not True:
        text = _group_digits(text)
    if style.get("percent") is True:
        text += "%"
    currency = style.get("currency")
    if currency:
        sign = "-" if text.startswith("-") else ""
        body = text[1:] if sign else text
        text = f"{sign}{_CURRENCY[currency]}{body}"
    return text


def _matches(value, comparison, expected):
    if value is None or isinstance(value, bool):
        return False
    try:
        if comparison == "between":
            return expected[0] <= value <= expected[1]
        if comparison == "gt":
            return value > expected
        if comparison == "gte":
            return value >= expected
        if comparison == "lt":
            return value < expected
        if comparison == "lte":
            return value <= expected
        if comparison == "eq":
            return value == expected
        if comparison == "neq":
            return value != expected
    except TypeError as exc:
        raise TableError("CONDITIONAL_COMPARISON") from exc
    raise TableError("CONDITIONAL_COMPARISON")


def _cell_text(table, column, row_index, value):
    style = _effective_column(table["presentation"], column)
    kind = table["types"][column]
    if value is None:
        return None
    if style.get("date") is True and isinstance(value, str):
        return value.split("T", 1)[0]
    if kind in ("integer", "number") and any(key in style for key in ("digits", "percent", "scientific", "currency", "grouping")):
        return _display_number(value, style)
    uncertainty = table["presentation"]["UncertaintyStyleParams"]
    if uncertainty and column == uncertainty["estimate"] and kind in ("integer", "number"):
        lower = table["columns"][uncertainty["lower"]][row_index]
        upper = table["columns"][uncertainty["upper"]][row_index]
        digits = uncertainty.get("digits")
        rule = {"digits": digits} if digits is not None else {}
        if lower is None or upper is None:
            return _display_number(value, rule)
        return f"{_display_number(value, rule)} ({_display_number(lower, rule)}, {_display_number(upper, rule)})"
    if uncertainty and column in (uncertainty["lower"], uncertainty["upper"]) and kind in ("integer", "number") and uncertainty.get("digits") is not None:
        return _display_number(value, {"digits": uncertainty["digits"]})
    if kind == "logical":
        return "TRUE" if value else "FALSE"
    if kind in ("integer", "number"):
        return _display_number(value, style)
    return str(value)


def _css(tokens, density):
    scale = 0.62 if density == "compact" else 1
    if tokens.get("padding_supplied"):
        pad_x = round(tokens["padding_x"] * scale)
        pad_y = round(tokens["padding_y"] * scale)
    else:
        pad_x = max(8, round(tokens["padding_x"] * scale))
        pad_y = max(6, round(tokens["padding_y"] * scale * 0.45))
    track = "0" if int(tokens["title_weight"]) == 500 else "-0.015em"
    return f""":root {{
  --te-background: {tokens['background']};
  --te-foreground: {tokens['foreground']};
  --te-muted: {tokens['muted']};
  --te-label: {tokens['label']};
  --te-title: {tokens['title_color']};
  --te-title-size: {tokens['title_size']}px;
  --te-title-weight: {tokens['title_weight']};
  --te-font: {tokens['font_family']};
  --te-font-size: {tokens['font_size']}px;
  --te-grid: {tokens['grid']};
  --te-surface: {tokens['surface']};
  --te-border: {tokens['border']};
  --te-emphasis: {tokens['emphasis']};
  --te-focus: {tokens['focus']};
  --te-pad-x: {pad_x}px;
  --te-pad-y: {pad_y}px;
  --te-radius: {tokens['radius']}px;
}}
body {{ margin: 0; background: var(--te-background); color: var(--te-foreground); font-family: var(--te-font); font-size: var(--te-font-size); }}
.te-wrap {{ padding: var(--te-pad-y) var(--te-pad-x) calc(var(--te-pad-y) * 1.4); }}
.te-title {{ margin: 0; color: var(--te-title); font-size: var(--te-title-size); font-weight: var(--te-title-weight); line-height: 1.15; letter-spacing: {track}; }}
.te-subtitle, .te-annotation {{ color: var(--te-muted); margin: 6px 0 0; max-width: 70ch; }}
.te-scroll {{ overflow-x: auto; margin-top: 14px; border: 1px solid var(--te-border); border-top: 3px solid var(--te-emphasis); border-radius: var(--te-radius); background: var(--te-surface); scroll-behavior: smooth; }}
table.te-table {{ border-collapse: collapse; width: max-content; min-width: 100%; }}
.te-table caption {{ text-align: left; caption-side: bottom; padding: 8px var(--te-pad-x); color: var(--te-muted); font-size: 0.88em; border-top: 1px solid var(--te-border); }}
.te-table th, .te-table td {{ border-bottom: 1px {tokens['grid_style']} var(--te-grid); padding: var(--te-pad-y) 12px; vertical-align: baseline; }}
.te-table th {{ color: var(--te-label); font-weight: 600; text-align: left; position: sticky; top: 0; background: var(--te-surface); z-index: 2; overflow-wrap: anywhere; }}
.te-table thead th {{ font-size: 0.92em; letter-spacing: 0.01em; vertical-align: bottom; }}
.te-table thead tr:last-child th {{ border-bottom: 2px solid var(--te-foreground); }}
.te-table th.te-numeric, .te-table td.te-number {{ text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }}
.te-table th.te-group {{ text-align: center; font-size: 0.78em; letter-spacing: 0.06em; color: var(--te-muted); font-weight: 600; padding-top: calc(var(--te-pad-y) * 0.7); padding-bottom: calc(var(--te-pad-y) * 0.35); border-bottom: 1px solid var(--te-emphasis); }}
.te-table td.te-missing, .te-table td.te-suppressed {{ color: var(--te-muted); }}
.te-table td.te-missing::after {{ content: ""; display: inline-block; width: 1em; border-bottom: 1px solid var(--te-muted); vertical-align: baseline; }}
.te-table td.te-suppressed {{ font-style: italic; }}
.te-mark {{ display: inline-block; max-width: 100%; padding: 0 0.45em; border-radius: 0.35em; line-height: 1.45; }}
.te-note {{ display: block; color: var(--te-muted); font-size: 0.85em; }}
.te-table tr:focus-visible, .te-table td:focus-visible, .te-table th:focus-visible {{ outline: 2px solid var(--te-focus); outline-offset: -2px; }}
.te-footnotes {{ list-style: none; margin: 8px 0 0; color: var(--te-muted); font-size: 0.88em; padding: 0 var(--te-pad-x) 8px; }}
.te-footnotes sup {{ color: var(--te-emphasis); font-weight: 600; }}
@media (prefers-reduced-motion: reduce) {{
  .te-scroll {{ scroll-behavior: auto; }}
}}
@media (max-width: 640px) {{
  .te-wrap {{ padding: 12px; }}
  .te-title {{ font-size: max(20px, calc(var(--te-title-size) * 0.72)); }}
  .te-table th:first-child, .te-table td:first-child {{ position: sticky; left: 0; background: var(--te-surface); }}
  .te-table th:first-child {{ z-index: 3; }}
  .te-table td:first-child {{ z-index: 1; }}
}}"""


_HTML_ESCAPES = (("&", "&amp;"), ("<", "&lt;"), (">", "&gt;"), ('"', "&quot;"), ("'", "&#x27;"))


def _escape_series(series):
    """Same replacements as html.escape(quote=True), in the same order. Nulls stay null."""
    if series.dtype == pl.Null:
        return series
    out = series.cast(pl.String)
    for old, new in _HTML_ESCAPES:
        out = out.str.replace_all(old, new, literal=True)
    return out


def _escape_column(values):
    """Match html.escape, including apostrophes as &#x27;."""
    if not values:
        return []
    series = pl.Series("t", values)
    if series.dtype == pl.Null:
        return [None] * len(values)
    return _escape_series(series).to_list()


def _native_cells(text, numeric, style_attr):
    if numeric:
        missing = f'<td class="te-number te-missing"{style_attr} data-missing="true" aria-label="missing"></td>'
        prefix = f'<td class="te-number"{style_attr}>'
    else:
        missing = f'<td class="te-missing"{style_attr} data-missing="true" aria-label="missing"></td>'
        prefix = f"<td{style_attr}>"
    escaped = _escape_series(text)
    return escaped.to_frame("t").select(
        pl.when(pl.col("t").is_null())
        .then(pl.lit(missing))
        .otherwise(pl.concat_str([pl.lit(prefix), pl.col("t"), pl.lit("</td>")]))
        .alias("c")
    ).to_series()


def _join_series(cell_columns):
    count = cell_columns[0].len() if cell_columns else 0
    if not count:
        return ""
    renamed = [column.alias(f"c{index}") for index, column in enumerate(cell_columns)]
    pieces = [pl.lit("<tr>")]
    pieces.extend(pl.col(column.name) for column in renamed)
    pieces.append(pl.lit("</tr>"))
    rows = pl.DataFrame(renamed).select(pl.concat_str(pieces).alias("r")).to_series()
    chunk = 65536
    parts = []
    for start in range(0, count, chunk):
        parts.append("".join(rows.slice(start, min(chunk, count - start)).to_list()))
    return "".join(parts)


def _native_fast_body(table, columns, count):
    """Plain integer and string snapshots. One Polars pass per column, then a row join.

    Returns None when any column needs the portable formatter: numbers, dates,
    logicals, styled numeric text, rules, hierarchy, notes, or suppression.
    Removing ``native`` must render the same bytes from ``columns``.
    """
    native = table.get("native")
    if native is None or getattr(native, "height", None) != count:
        return None
    presentation = table["presentation"]
    if (
        presentation.get("ConditionalStyleParams")
        or presentation.get("CellStyleParams")
        or presentation.get("HierarchyStyleParams")
        or presentation.get("UncertaintyStyleParams")
        or table.get("suppressed")
    ):
        return None
    prepared = []
    for column in columns:
        kind = table["types"][column]
        style = _effective_column(presentation, column)
        if style.get("date") is True:
            return None
        if kind in ("integer", "number") and any(key in style for key in ("digits", "percent", "scientific", "currency", "grouping")):
            return None
        if column not in native.columns:
            return None
        series = native.get_column(column)
        if kind == "integer" and series.dtype.is_integer():
            text = series.cast(pl.String)
            numeric = True
        elif kind == "character" and series.dtype in (pl.String, pl.Utf8):
            text = series
            numeric = False
        else:
            return None
        base = _style_base(style)
        prepared.append(_native_cells(text, numeric, f' style="{base}"' if base else ""))
    return _join_series(prepared)


def _comparison_series(table, column, values, kind):
    """Integer and Float64 snapshots compare without a Python element loop.

    Float32 and other numeric storage stay on the portable values. Those values
    were already widened by admission, and a narrower native comparison would
    not match that contract. Open and project_authoring have no snapshot.
    """
    native = table.get("native")
    if native is not None and column in getattr(native, "columns", ()):
        series = native.get_column(column)
        if kind == "integer" and series.dtype.is_integer():
            return series
        if kind == "number" and series.dtype == pl.Float64:
            return series
    return pl.Series("v", values)


def _reject_unordered(series, comparison, expected):
    """Polars compares some mismatched types to null. Python raises TypeError."""
    sample = series.drop_nulls()
    if sample.len() == 0:
        return
    value = sample.head(1).to_list()[0]
    try:
        if comparison == "between":
            expected[0] <= value <= expected[1]
        elif comparison == "gt":
            value > expected
        elif comparison == "gte":
            value >= expected
        elif comparison == "lt":
            value < expected
        else:
            value <= expected
    except TypeError as exc:
        raise TableError("CONDITIONAL_COMPARISON") from exc


def _rule_mask(table, column, values, kind, comparison, expected):
    count = len(values)
    if not count or kind == "logical":
        return [False] * count
    thresholds = expected if comparison == "between" else [expected]
    if kind == "integer" or (kind == "number" and any(isinstance(v, int) and abs(v) > 2**53 for v in thresholds)):
        import operator
        ops = {"eq": operator.eq, "neq": operator.ne, "gt": operator.gt, "gte": operator.ge, "lt": operator.lt, "lte": operator.le}
        try:
            return [False if v is None else (expected[0] <= v <= expected[1] if comparison == "between" else ops[comparison](v, expected)) for v in values]
        except (TypeError, KeyError) as exc:
            raise TableError("CONDITIONAL_COMPARISON") from exc
    try:
        series = _comparison_series(table, column, values, kind)
    except Exception as exc:
        raise TableError("CONDITIONAL_COMPARISON") from exc
    if series.dtype == pl.Boolean:
        return [False] * count
    try:
        if comparison == "between":
            hit = (series >= expected[0]) & (series <= expected[1])
        elif comparison == "gt":
            hit = series > expected
        elif comparison == "gte":
            hit = series >= expected
        elif comparison == "lt":
            hit = series < expected
        elif comparison == "lte":
            hit = series <= expected
        elif comparison == "eq":
            hit = series == expected
        elif comparison == "neq":
            hit = series != expected
        else:
            raise TableError("CONDITIONAL_COMPARISON")
        if comparison not in ("eq", "neq"):
            _reject_unordered(series, comparison, expected)
    except TableError:
        raise
    except Exception as exc:
        if comparison not in ("eq", "neq"):
            raise TableError("CONDITIONAL_COMPARISON") from exc
        mask = []
        for value in values:
            if value is None or isinstance(value, bool):
                mask.append(False)
                continue
            try:
                equal = value == expected
            except Exception as inner:
                raise TableError("CONDITIONAL_COMPARISON") from inner
            mask.append(bool(equal) if comparison == "eq" else not bool(equal))
        return mask
    return hit.fill_null(False).to_list()


def _format_plain(values, kind):
    if kind == "integer":
        out = []
        for value in values:
            if value is None:
                out.append(None)
            elif isinstance(value, int) and not isinstance(value, bool):
                out.append(str(value))
            else:
                out.append(_display_number(value, {}))
        return out
    if kind == "number":
        out = []
        for value in values:
            if value is None:
                out.append(None)
            else:
                number = float(value)
                if number == 0.0 and math.copysign(1.0, number) < 0:
                    out.append("-0")
                elif number == 0.0:
                    out.append("0")
                else:
                    out.append(format(number, ".12g"))
        return out
    if kind == "logical":
        return [None if value is None else ("TRUE" if value else "FALSE") for value in values]
    return [None if value is None else value if isinstance(value, str) else str(value) for value in values]


def _column_text(table, column, columns):
    values = columns[column]
    style = _effective_column(table["presentation"], column)
    kind = table["types"][column]
    if style.get("date") is True and all(value is None or isinstance(value, str) for value in values):
        return [None if value is None else value.split("T", 1)[0] for value in values]
    numeric = kind in ("integer", "number")
    uncertainty = table["presentation"]["UncertaintyStyleParams"]
    if uncertainty and column == uncertainty["estimate"] and numeric:
        lower = columns[uncertainty["lower"]]
        upper = columns[uncertainty["upper"]]
        digits = uncertainty.get("digits")
        rule = {"digits": digits} if digits is not None else {}
        rule.update(style)
        out = []
        for value, low, high in zip(values, lower, upper):
            if value is None:
                out.append(None)
            elif low is None or high is None:
                out.append(_display_number(value, rule))
            else:
                out.append(f"{_display_number(value, rule)} ({_display_number(low, rule)}, {_display_number(high, rule)})")
        return out
    if uncertainty and column in (uncertainty["lower"], uncertainty["upper"]) and numeric and uncertainty.get("digits") is not None:
        rule = {"digits": uncertainty["digits"]}
        return [None if value is None else _display_number(value, rule) for value in values]
    if numeric and any(key in style for key in ("digits", "percent", "scientific", "currency", "grouping")):
        return [None if value is None else _display_number(value, style) for value in values]
    return _format_plain(values, kind)


def _style_base(style):
    bits = []
    width = style.get("width")
    min_width = style.get("minWidth")
    max_width = style.get("maxWidth")
    if width and min_width is None and max_width is None:
        bits.append(f"width:{width}px;min-width:{width}px")
    else:
        if width:
            bits.append(f"width:{int(width)}px")
        if min_width:
            bits.append(f"min-width:{int(min_width)}px")
        if max_width:
            bits.append(f"max-width:{int(max_width)}px")
    if style.get("fontSize"):
        bits.append(f"font-size:{style['fontSize']}px")
    if style.get("fontFamily"):
        bits.append(f"font-family:{style['fontFamily']}")
    if style.get("align"):
        bits.append(f"text-align:{style['align']}")
    if style.get("color"):
        bits.append(f"color:{style['color']}")
    return ";".join(bits)


def _append_piece(current, piece):
    if not piece:
        return current
    return f"{current};{piece}" if current else piece


def _column_cells(table, column, columns, hidden, first):
    kind = table["types"][column]
    numeric = kind in ("integer", "number")
    presentation = table["presentation"]
    style = _effective_column(presentation, column)
    values = columns[column]
    text = _column_text(table, column, columns)
    if any(hidden):
        text = list(text)
        for index, flag in enumerate(hidden):
            if flag:
                text[index] = "suppressed"
    escaped = _escape_column(text)
    base = _style_base(style)
    rules = [rule for rule in presentation["ConditionalStyleParams"] if rule.get("column") == column]
    cell_hits = [cell for cell in presentation["CellStyleParams"].values() if cell.get("column") == column]
    hierarchy = presentation["HierarchyStyleParams"]
    hierarchical = bool(first and hierarchy)
    if not any(hidden) and not rules and not cell_hits and not hierarchical:
        style_attr = f' style="{base}"' if base else ""
        if numeric:
            missing = f'<td class="te-number te-missing"{style_attr} data-missing="true" aria-label="missing"></td>'
            prefix = f'<td class="te-number"{style_attr}>'
        else:
            missing = f'<td class="te-missing"{style_attr} data-missing="true" aria-label="missing"></td>'
            prefix = f"<td{style_attr}>"
        return [missing if value is None else prefix + value + "</td>" for value in escaped]
    count = len(values)
    style_body = [base] * count
    if hierarchical:
        for index, depth in enumerate(columns[hierarchy["column"]]):
            if hidden[index] or isinstance(depth, bool) or not isinstance(depth, int) or depth < 0:
                continue
            piece = f"padding-left:{12 + depth * 20}px"
            if depth:
                piece = piece + ";box-shadow:inset 3px 0 0 var(--te-emphasis)"
            style_body[index] = _append_piece(style_body[index], piece)
    notes = [""] * count
    for cell in cell_hits:
        row = cell.get("row")
        if not isinstance(row, int) or isinstance(row, bool) or row < 1 or row > count:
            continue
        index = row - 1
        if cell.get("fill"):
            style_body[index] = _append_piece(style_body[index], f"background:{cell['fill']}")
        if cell.get("color"):
            style_body[index] = _append_piece(style_body[index], f"color:{cell['color']}")
        if not hidden[index] and text[index] is not None and cell.get("note"):
            notes[index] = f'<span class="te-note">{html.escape(str(cell["note"]))}</span>'
    marks = [""] * count
    for rule in rules:
        mask = _rule_mask(table, column, values, kind, rule["comparison"], rule["value"])
        fill = rule.get("fill")
        color = rule.get("color")
        for index, hit in enumerate(mask):
            if not hit or hidden[index]:
                continue
            if fill:
                marks[index] = _append_piece(marks[index], f"background:{fill}")
            if color:
                marks[index] = _append_piece(marks[index], f"color:{color}")
    cells = [""] * count
    for index, value in enumerate(escaped):
        style_attr = f' style="{style_body[index]}"' if style_body[index] else ""
        if hidden[index]:
            classes = "te-number te-suppressed" if numeric else "te-suppressed"
            cells[index] = f'<td class="{classes}"{style_attr} data-suppressed="true">{value}</td>'
        elif value is None:
            classes = "te-number te-missing" if numeric else "te-missing"
            cells[index] = f'<td class="{classes}"{style_attr} data-missing="true" aria-label="missing"></td>'
        else:
            shown = f'<span class="te-mark" style="{marks[index]}">{value}</span>' if marks[index] else value
            class_attr = ' class="te-number"' if numeric else ""
            cells[index] = f"<td{class_attr}{style_attr}>{shown}{notes[index]}</td>"
    return cells


def _join_rows(cell_columns):
    count = len(cell_columns[0]) if cell_columns else 0
    if not count:
        return ""
    chunk = 65536
    parts = []
    for start in range(0, count, chunk):
        stop = min(start + chunk, count)
        block = []
        for index in range(start, stop):
            row = ["<tr>"]
            for column in cell_columns:
                row.append(column[index])
            row.append("</tr>")
            block.append("".join(row))
        parts.append("".join(block))
    return "".join(parts)


def _columnar_body(table):
    """Column-wise text, Polars masks and escaping, then one row join."""
    columns = list(table["order"])
    stored = table["columns"]
    count = len(stored[columns[0]]) if columns else 0
    if not count:
        return ""
    fast = _native_fast_body(table, columns, count)
    if fast is not None:
        return fast
    suppressed = table["suppressed"]
    hidden = {}
    for column in columns:
        flags = [False] * count
        for row in suppressed.get(column, ()):
            if isinstance(row, int) and not isinstance(row, bool) and 1 <= row <= count:
                flags[row - 1] = True
        hidden[column] = flags
    cells = [_column_cells(table, column, stored, hidden[column], index == 0) for index, column in enumerate(columns)]
    return _join_rows(cells)


def Render(table, embed: bool = False, id: str = "te-grid", DataWindowParams=_UNSET):
    """Standalone HTML, or an embeddable fragment when ``embed`` is true.

    AG Grid Community draws the table. ``id`` names the grid element. The
    default is ``te-grid``. Ordinary calls already sort, filter, search, and
    select. Configuration alone is not the rendered table.
    ``DataWindowParams`` overrides the stored row window for this render.
    ``None`` sends every admitted row. The admitted frame is unchanged.
    """
    from tableengine.grid import render_page
    return render_page(table, embed=embed, id=id, DataWindowParams=DataWindowParams)


def _canonical(table):
    payload = {
        "authoring": table["authoring"],
        "columns": table["columns"],
        "contract": "tableengine.table",
        "order": table["order"],
        "presentation": table["presentation"],
        "suppressed": table["suppressed"],
        "types": table["types"],
        "version": "1",
    }
    return _canonical_dumps(payload)


def _archive_text(payload):
    data = payload.replace("\r\n", "\n").rstrip("\n").encode("utf-8")
    if b"\r" in data:
        raise TableError("TABLE_TEXT")
    return data + b"\n"


def _atomic_write(path, payload):
    path = Path(path)
    if path.is_dir() or not path.parent.is_dir():
        raise TableError("SAVE_DIRECTORY")
    data = _archive_text(payload)
    fd, temporary = tempfile.mkstemp(prefix=".te-save-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    except Exception:
        if os.path.exists(temporary):
            os.remove(temporary)
        raise
    return str(path)


def Save(table, path):
    """Atomically write canonical JSON for a table or a theme."""
    return _atomic_write(path, _archive_payload(table))


def ArchiveBytes(table):
    """Return the complete UTF-8 archive that Save writes, including its final LF."""
    return _archive_text(_archive_payload(table))


def _archive_payload(table):
    if isinstance(table, dict) and table.get("constructor") == "ThemeParams":
        payload = _canonical_dumps({"contract": "tableengine.theme", "extends": table["extends"], "name": table["name"], "styles": table["styles"], "version": "1"})
        return payload
    if not isinstance(table, dict) or table.get("constructor") != "Table":
        raise TableError("UPDATE_OBJECT")
    return _canonical(table)


def Open(path):
    """Read a table or theme written by Save. Binary64 values and exact integers are restored."""
    try:
        wire = Path(path).read_bytes()
    except OSError as exc:
        raise TableError("TABLE_JSON") from exc
    return OpenBytes(wire)


def OpenBytes(archive):
    """Restore a table or theme from UTF-8 ArchiveBytes using the same checks as Open."""
    if not isinstance(archive, bytes):
        raise TypeError("OpenBytes expects bytes from ArchiveBytes. Use Open for a file path.")
    from .persistence import unique_object
    try:
        parsed = json.loads(archive.decode("utf-8"), object_pairs_hook=unique_object, parse_constant=lambda v: (_ for _ in ()).throw(TableError("NONFINITE")))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise TableError("TABLE_JSON") from exc
    if not isinstance(parsed, dict):
        raise TableError("TABLE_CONTRACT")
    if parsed.get("contract") == "tableengine.theme":
        if set(parsed) != {"contract", "version", "name", "extends", "styles"}:
            raise TableError("TABLE_CONTRACT: theme keys")
        theme = {"constructor": "ThemeParams", "name": parsed["name"], "extends": parsed["extends"], "styles": parsed["styles"]}
        from .persistence import theme as validate_theme
        if parsed.get("version") != "1":
            raise TableError("TABLE_CONTRACT: theme version")
        validate_theme(theme)
        return theme
    if parsed.get("contract") != "tableengine.table" or "order" not in parsed:
        raise TableError("TABLE_CONTRACT")
    from .persistence import validate_table
    validate_table(parsed)
    order = list(parsed["order"])
    table = {
        "constructor": "Table",
        "contract": "tableengine.table",
        "version": "1",
        "columns": _restore_columns({name: parsed["columns"][name] for name in order}, parsed["types"]),
        "order": order,
        "types": parsed["types"],
        "suppressed": parsed.get("suppressed") or {},
        "presentation": parsed["presentation"],
        "authoring": parsed.get("authoring"),
    }
    table["values_digest"] = _digest(table["columns"], table["order"], table["suppressed"], table["types"])
    if table["authoring"] is not None:
        validate(table["authoring"])
    _entry(table["presentation"]["theme"].get("extends") or table["presentation"]["theme"]["name"])
    return table


def Export(table, path, format="html", PptxFrameParams=None, SlideExportParams=None):
    """Write rendered HTML, a CSV of the admitted cells, or a native PowerPoint table.

    ``format="pptx"`` needs the optional ``tableengine[slides]`` extra. The
    other formats do not import it.
    """
    if format == "pptx":
        from .slides import export_pptx
        return export_pptx(table, path, PptxFrameParams, SlideExportParams)
    if format == "html":
        return _atomic_write(path, Render(table))
    if format != "csv":
        raise TableError("EXPORT_FORMAT")
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator="\n")
    columns = list(table["order"])
    writer.writerow(columns)
    nrow = len(table["columns"][columns[0]])
    for row_index in range(nrow):
        row = []
        for column in columns:
            if (row_index + 1) in table["suppressed"].get(column, []):
                row.append("")
            else:
                value = table["columns"][column][row_index]
                if value is None:
                    row.append("")
                elif isinstance(value, bool):
                    row.append("TRUE" if value else "FALSE")
                else:
                    row.append(value)
        writer.writerow(row)
    return _atomic_write(path, buffer.getvalue().rstrip("\n"))


def values_digest(table):
    """SHA-256 of the admitted values. Presentation changes do not change it."""
    return table["values_digest"]


def _series_legend(name, palette):
    """Labeled theme demonstration. Ordinary Render does not include this."""
    items = "".join(
        f'<li><span style="background:{html.escape(color)}"></span><code>{html.escape(color)}</code></li>'
        for color in palette
    )
    label = html.escape(name)
    return (
        f'<section class="te-palette" aria-label="Series colors for {label}">'
        "<style>.te-palette{margin-top:16px}.te-palette p{margin:0 0 8px}"
        ".te-palette ul{display:flex;gap:12px;list-style:none;padding:0;margin:0;flex-wrap:wrap}"
        ".te-palette li{display:flex;align-items:center;gap:6px}"
        ".te-palette span{width:28px;height:12px;display:block;border-radius:2px}</style>"
        f"<p>Series colors for {label}</p><ul>{items}</ul></section>"
    )


def presentation_gallery(output):
    """Write the 32-theme gallery and the supplied-data family pages."""
    output = Path(output)
    if output.exists():
        raise FileExistsError(output)
    output.mkdir()
    performance = pl.DataFrame({
        "model": ["ridge", "forest", "boosted"],
        "rmse": [0.184, 0.121, 0.098],
        "mae": [0.11, 0.08, 0.07],
        "n": [240, 240, 240],
    })
    pages = []
    for name in theme_names():
        table = Table(
            performance,
            theme=name,
            title="Model performance",
            subtitle="Supplied scores. Lower error is not a declared preference.",
            caption=f"{name} model performance",
            ColumnStyleParams=ColumnStyleParams(
                column=["rmse", "mae", "n"],
                header=["RMSE", "MAE", "Rows"],
                digits={"rmse": 3, "mae": 3},
            ),
            footnotes=["Scores were supplied by the model owner. TableEngine did not rank them."],
        )
        tokens = _resolved_tokens(table["presentation"])
        page = Render(table).replace("</main>", _series_legend(tokens["name"], tokens["palette"]) + "</main>", 1)
        _atomic_write(output / f"theme-{name}.html", page)
        pages.append(name)
    families = output / "families"
    families.mkdir()
    scientific = Table(
        pl.DataFrame({"lab": ["A", "B"], "estimate": [1.2, None], "lower": [1.0, 0.4], "upper": [1.4, 0.9]}),
        theme="journal",
        title="Supplied estimates",
        caption="Scientific comparison",
        UncertaintyStyleParams=UncertaintyStyleParams("estimate", "lower", "upper", digits=2),
        ColumnStyleParams=ColumnStyleParams("estimate", header="Estimate (interval)"),
        AnnotationStyleParams=AnnotationStyleParams("The interval was supplied. It was not computed here."),
    )
    financial = Table(
        pl.DataFrame({"account": ["Cash", "Fees"], "amount": [1250.5, None]}),
        theme="editorial",
        title="Treasury",
        caption="Financial amounts",
        ColumnStyleParams=ColumnStyleParams("amount", currency="USD", digits=2, grouping=True, header="Amount"),
    )
    hierarchy = Table(
        pl.DataFrame({"label": ["All", "North", "Clinic"], "depth": [0, 1, 2], "visits": [40, 25, 25]}),
        theme="clinical",
        title="Supplied hierarchy",
        caption="Hierarchy",
        HierarchyStyleParams=HierarchyStyleParams("depth"),
    )
    ruled = Table(
        performance,
        theme="nocturne",
        title="Explicit threshold",
        caption="Conditional formatting",
        ConditionalStyleParams=ConditionalStyleParams("rmse", "gt", 0.15, fill="#FF6E76"),
        AnnotationStyleParams=AnnotationStyleParams("The 0.15 cutoff was supplied by the caller. It is not a significance test."),
    )
    Export(scientific, families / "scientific.html")
    Export(financial, families / "financial.html")
    Export(hierarchy, families / "hierarchy.html")
    Export(ruled, families / "conditional.html")
    index = ["<!DOCTYPE html><html lang=en><meta charset=utf-8><title>TableEngine themes</title><body><h1>32 PlotEngine themes</h1><ul>"]
    index.extend(f"<li><a href=\"theme-{html.escape(name)}.html\">{html.escape(name)}</a></li>" for name in pages)
    index.append("</ul><ul>")
    index.extend(
        f"<li><a href=\"families/{html.escape(name)}.html\">{html.escape(name)}</a></li>"
        for name in ("scientific", "financial", "hierarchy", "conditional")
    )
    index.append("</ul></body></html>")
    _atomic_write(output / "index.html", "".join(index))
    return {"themes": len(pages), "families": 4}
