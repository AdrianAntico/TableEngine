"""Host row windows for the grid payload.

``visibleRows`` and pagination size the painted viewport. This module decides
which admitted rows are placed in the payload. A window does not allocate the
rows the host did not send, and it does not change admitted values.
"""
from __future__ import annotations

from tableengine.core import TableError

_WINDOW_MAX = 10000
_INT_MAX = 2**31 - 1


def _bound(value, low, high):
    if isinstance(value, bool) or not isinstance(value, int) or value < low or value > high:
        raise TableError("WINDOW_BOUND")
    return value


def _nrow(table) -> int:
    order = table["order"]
    if not order:
        return 0
    return len(table["columns"][order[0]])


def _stored(table, override):
    from tableengine.table import _UNSET

    stored = dict(table["presentation"].get("DataWindowParams") or {})
    if override is None:
        return {}
    if override is _UNSET:
        return stored
    if not isinstance(override, dict) or override.get("constructor") != "DataWindowParams":
        raise TableError("STYLE_OBJECT")
    for key, value in (override.get("supplied") or {}).items():
        if value is None:
            stored.pop(key, None)
        else:
            stored[key] = value
    return stored


def resolve_window(table, override):
    """Return the payload window for one render.

    ``override`` is ``DataWindowParams``, ``None`` to render every admitted
    row, or the omitted sentinel to use the window stored on the table.
    """
    admitted = _nrow(table)
    stored = _stored(table, override)
    offset = 0 if "offset" not in stored else _bound(stored["offset"], 0, _INT_MAX)
    full = admitted if stored.get("fullCount") is None else _bound(stored["fullCount"], 1, _INT_MAX)
    limit = stored.get("limit")
    if full < admitted:
        raise TableError("WINDOW_COUNT")
    host = full > admitted
    if host:
        if limit is None:
            limit = admitted
        else:
            limit = _bound(limit, 1, _WINDOW_MAX)
        if admitted == 0:
            limit = 0
        elif limit != admitted:
            raise TableError("WINDOW_BOUND")
        if offset + admitted > full:
            raise TableError("WINDOW_BOUND")
        materialization = "window"
    else:
        if limit is None:
            limit = admitted
        elif admitted == 0:
            limit = 0
        else:
            limit = _bound(limit, 1, _WINDOW_MAX)
        if offset + limit > admitted:
            raise TableError("WINDOW_BOUND")
        if offset == 0 and limit == admitted:
            materialization = "full"
            host = False
        else:
            if table["presentation"].get("HierarchyStyleParams"):
                raise TableError("WINDOW_HIERARCHY")
            materialization = "window"
    return {
        "admitted": admitted,
        "fullCount": full,
        "host": host,
        "limit": limit,
        "materialization": materialization,
        "offset": offset,
    }


def _remap_cells(cells, offset, limit):
    out = {}
    start = offset + 1
    stop = offset + limit
    for cell in cells.values():
        row = cell.get("row")
        if isinstance(row, bool) or not isinstance(row, int) or not start <= row <= stop:
            continue
        local = row - offset
        updated = dict(cell)
        updated["row"] = local
        out[f"{local}:{updated['column']}"] = updated
    return out


def _remap_suppressed(suppressed, offset, limit):
    out = {}
    start = offset + 1
    stop = offset + limit
    for column, rows in suppressed.items():
        local = []
        for row in rows:
            if isinstance(row, bool) or not isinstance(row, int):
                continue
            if start <= row <= stop:
                local.append(row - offset)
        if local:
            out[column] = local
    return out


def prepare_window(table, override):
    """Slice with the native Polars frame when the payload is a window.

    Display values stay the admitted cells for those positions. Polars selects
    the rows. It does not replace an exact admitted value with a conversion.
    """
    spec = resolve_window(table, override)
    if spec["materialization"] != "window" or spec["host"]:
        return table, spec
    offset = spec["offset"]
    limit = spec["limit"]
    native = table.get("native")
    if native is not None and getattr(native, "height", None) == spec["admitted"]:
        sliced = native.slice(offset, limit)
        if sliced.height != limit:
            raise TableError("WINDOW_BOUND")
    columns = {name: list(values[offset:offset + limit]) for name, values in table["columns"].items()}
    for name in table["order"]:
        if len(columns[name]) != limit:
            raise TableError("WINDOW_BOUND")
    import copy

    presentation = copy.deepcopy(table["presentation"])
    presentation["CellStyleParams"] = _remap_cells(presentation.get("CellStyleParams") or {}, offset, limit)
    view = {
        "columns": columns,
        "constructor": "Table",
        "native": None,
        "order": table["order"],
        "presentation": presentation,
        "suppressed": _remap_suppressed(table.get("suppressed") or {}, offset, limit),
        "types": table["types"],
    }
    return view, spec


def annotate_window(payload, presentation, spec):
    """Record paint virtualization separately from payload materialization."""
    paint = "virtual" if payload.get("layout") == "normal" else "document"
    kind = spec["materialization"]
    hierarchy = presentation.get("HierarchyStyleParams") or {}
    if not hierarchy.get("id"):
        offset = spec["offset"]
        old = list(payload["ids"])
        new = [f"r{offset + index + 1}" for index in range(payload["count"])]
        mapping = {previous: current for previous, current in zip(old, new)}
        tree = payload.get("tree")
        if tree and tree.get("parent") is not None:
            tree["parent"] = [None if parent is None else mapping.get(parent, parent) for parent in tree["parent"]]
        payload["ids"] = new
    payload["fullCount"] = spec["fullCount"]
    role = "host" if kind == "window" else "client"
    payload["window"] = {
        "export": "host" if kind == "window" else "admitted",
        "filter": role,
        "fullCount": spec["fullCount"],
        "limit": payload["count"],
        "materialization": kind,
        "offset": spec["offset"],
        "paint": paint,
        "sort": role,
    }
    payload["virtualization"] = {"materialization": kind, "paint": paint}
    return payload
