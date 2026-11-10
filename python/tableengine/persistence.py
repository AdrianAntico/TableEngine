"""Admission checks for portable Save documents, before restoring values."""
from __future__ import annotations
import inspect
import re
from datetime import date, datetime
from .core import TableError


def unique_object(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise TableError("TABLE_JSON: duplicate key " + key)
        out[key] = value
    return out


def _object(value):
    if not isinstance(value, dict):
        raise TableError("TABLE_CONTRACT: expected object")
    return value


def _call(name, value):
    from . import table as t
    value = _object(value)
    constructor = getattr(t, name)
    for key, item in value.items():
        vector = (name == "ChromeParams" and key == "palette") or (name == "ConditionalStyleParams" and key == "value" and value.get("comparison") == "between") or (name == "HeaderPathParams" and key == "level")
        if isinstance(item, (dict, list)) and not vector:
            raise TableError("TABLE_CONTRACT: stored presentation property must be scalar")
    if set(value) - set(inspect.signature(constructor).parameters):
        raise TableError("TABLE_CONTRACT: unknown " + name + " property")
    try:
        constructor(**value)
    except (TypeError, ValueError, KeyError) as exc:
        raise TableError("TABLE_CONTRACT: invalid " + name) from exc


def _column(value):
    value = dict(_object(value))
    path = value.pop("header_path", None)
    _call("ColumnStyleParams", value)
    if path is not None:
        _call("HeaderPathParams", {"column": value["column"], "level": path})


def theme(value):
    from . import table as t
    value = _object(value)
    if set(value) != {"constructor", "name", "extends", "styles"} or value["constructor"] != "ThemeParams":
        raise TableError("TABLE_CONTRACT: theme")
    if not isinstance(value["name"], str) or not value["name"] or (value["extends"] is not None and not isinstance(value["extends"], str)):
        raise TableError("THEME_UNKNOWN")
    t._entry(value["extends"] or value["name"])
    if not isinstance(value["styles"], list):
        raise TableError("STYLE_OBJECT")
    for style in value["styles"]:
        _object(style)
        name = style.get("constructor")
        if name in ("ChromeParams", "TitleStyleParams", "TextStyleParams") and set(style) == {"constructor", "supplied"}:
            _call(name, style["supplied"])
        elif name in ("ColumnStyleParams", "HeaderStyleParams") and set(style) == {"constructor", "assignments"} and isinstance(style["assignments"], list):
            for item in style["assignments"]:
                _column(item) if name == "ColumnStyleParams" else _call(name, item)
        else:
            raise TableError("STYLE_OBJECT")


def presentation(p, order, count):
    from . import table as t
    p = _object(p)
    required = set(t._blank_presentation("nocturne"))
    if not required <= set(p) or set(p) - required - {"InteractionParams", "DataWindowParams"}:
        raise TableError("TABLE_CONTRACT: presentation keys")
    theme(p["theme"])
    for key in ("title", "subtitle", "caption"):
        if p[key] is not None and not isinstance(p[key], str):
            raise TableError("TITLE_TEXT")
    if p["density"] not in ("compact", "comfortable"):
        raise TableError("DENSITY")
    for name in ("ChromeParams", "TitleStyleParams", "TextStyleParams", "InteractionParams", "DataWindowParams"):
        if name in p:
            _call(name, p[name])
    for key, slot in _object(p["ColumnStyleParams"]).items():
        if not isinstance(slot, dict) or slot.get("column") != key:
            raise TableError("COLUMN_UNKNOWN")
        _column(slot)
    for key, slot in _object(p["HeaderStyleParams"]).items():
        if key != "*" and key not in order:
            raise TableError("COLUMN_UNKNOWN")
        if "column" in _object(slot) and slot["column"] != key:
            raise TableError("COLUMN_UNKNOWN")
        _call("HeaderStyleParams", slot)
    for key, slot in _object(p["CellStyleParams"]).items():
        _call("CellStyleParams", slot)
        if key != str(slot["row"]) + ":" + slot["column"] or slot["row"] > count:
            raise TableError("CELL_ROW")
    for name in ("ConditionalStyleParams", "FootnoteStyleParams", "AnnotationStyleParams"):
        if not isinstance(p[name], list):
            raise TableError("STYLE_OBJECT")
        for item in p[name]:
            item = dict(_object(item))
            if name == "FootnoteStyleParams":
                flag = item.pop("marker_supplied", None)
                if not isinstance(flag, bool) or not isinstance(item.get("marker"), str) or not isinstance(item.get("text"), str):
                    raise TableError("STYLE_OBJECT")
            _call(name, item)
    for name in ("HierarchyStyleParams", "UncertaintyStyleParams"):
        if p[name] is not None:
            _call(name, p[name])
    t._check_columns(p, order)
    t._refuse_formats(p, order)


def validate_table(doc):
    doc = _object(doc)
    required = {"contract", "version", "columns", "types", "order", "suppressed", "presentation", "authoring"}
    if set(doc) != required or doc["contract"] != "tableengine.table" or doc["version"] != "1":
        raise TableError("TABLE_CONTRACT: document version or keys")
    order = doc["order"]
    if not isinstance(order, list) or not order or any(not isinstance(n, str) or not n for n in order) or len(set(order)) != len(order):
        raise TableError("TABLE_COLUMNS")
    columns, types = _object(doc["columns"]), _object(doc["types"])
    if set(order) != set(columns) or set(order) != set(types):
        raise TableError("TABLE_COLUMNS")
    count = None
    for name in order:
        values, kind = columns[name], types[name]
        if not isinstance(values, list) or kind not in ("integer", "number", "logical", "character", "date", "datetime"):
            raise TableError("TABLE_CONTRACT: column type or shape")
        if count is None:
            count = len(values)
        if len(values) != count:
            raise TableError("TARGET_LENGTH")
        for v in values:
            if v is None:
                continue
            if kind == "logical" and type(v) is not bool:
                raise TableError("TABLE_CONTRACT: logical value")
            if kind in ("character", "date", "datetime"):
                if not isinstance(v, str):
                    raise TableError("TABLE_CONTRACT: text value")
                try:
                    if kind == "date":
                        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", v):
                            raise ValueError("ISO date required")
                        date.fromisoformat(v)
                    if kind == "datetime":
                        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:[.][0-9]{1,9})?(?:Z|[+-](?:[01][0-9]|2[0-3]):?[0-5][0-9](?::?[0-5][0-9])?)?", v):
                            raise ValueError("ISO timestamp required")
                        datetime.fromisoformat(v)
                except ValueError as exc:
                    raise TableError("TABLE_CONTRACT: temporal value") from exc
    for name, indices in _object(doc["suppressed"]).items():
        if name not in order or not isinstance(indices, list) or any(type(i) is not int or not 1 <= i <= count for i in indices) or len(set(indices)) != len(indices):
            raise TableError("TABLE_CONTRACT: suppression")
    presentation(doc["presentation"], order, count)
