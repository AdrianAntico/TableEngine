"""AG Grid Community rendering for an admitted table.

Formatting and scientific display stay in ``table.py``. This module transports
those display strings and exact sort tokens. It does not calculate aggregates.
"""
from __future__ import annotations

import html
import re
from pathlib import Path

from tableengine.core import TableError
from tableengine.table import _UNSET

_AG_VERSION = "36.3.0"
_GRID_ID = re.compile(r"^[A-Za-z][A-Za-z0-9_-]{0,63}$")
_ASSETS: dict[str, str] = {}
_INTERACTION = (
    "sorting", "filtering", "search", "selection", "resizing", "reordering", "pinning",
    "columnVisibility", "pagination", "pageSize", "keyboard", "wrapping", "copy", "editable",
    "export", "visibleRows",
)


def _asset(name: str) -> str:
    cached = _ASSETS.get(name)
    if cached is not None:
        return cached
    path = Path(__file__).with_name("assets") / name
    if not path.is_file():
        raise TableError("AG_GRID_ASSET")
    text = path.read_bytes().replace(b"\r\n", b"\n").replace(b"\r", b"\n").decode("utf-8")
    text = text.strip("\n")
    _ASSETS[name] = text
    return text


def grid_assets() -> dict:
    """Pinned AG Grid Community files shipped with the package.

    ``enterprise`` is false. Ordinary rendering does not call a CDN. Paths are
    files inside this install. Hosts that embed several tables load them once.
    """
    root = Path(__file__).with_name("assets")
    return {
        "version": _AG_VERSION,
        "license": "MIT",
        "enterprise": False,
        "script": str(root / "ag-grid-community.min.js"),
        "boot": str(root / "tableengine-grid.js"),
        "style": str(root / "tableengine-grid.css"),
    }


def _interaction(presentation: dict) -> dict:
    stored = presentation.get("InteractionParams") or {}
    resolved = {
        "sorting": True,
        "filtering": True,
        "search": True,
        "selection": "single",
        "resizing": True,
        "reordering": True,
        "pinning": True,
        "columnVisibility": True,
        "pagination": False,
        "pageSize": 50,
        "keyboard": True,
        "wrapping": True,
        "copy": True,
        "editable": False,
        "export": True,
        "visibleRows": "auto",
    }
    for key in _INTERACTION:
        if key not in stored or stored[key] is None:
            continue
        value = stored[key]
        if key == "selection" and value is True:
            value = "single"
        elif key == "selection" and value is False:
            value = "none"
        resolved[key] = value
    return resolved


def _depth_value(value):
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, int):
        return value if value >= 0 else None
    if isinstance(value, float) and value.is_integer() and value >= 0 and abs(value) <= 2**53:
        return int(value)
    return None


def _id_text(value) -> str:
    if isinstance(value, bool) or value is None:
        raise TableError("HIERARCHY_COLUMN")
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        if value != value or value in (float("inf"), float("-inf")):
            raise TableError("HIERARCHY_COLUMN")
        if value.is_integer() and abs(value) <= 2**53:
            return str(int(value))
        raise TableError("HIERARCHY_COLUMN")
    if isinstance(value, str) and value:
        return value
    raise TableError("HIERARCHY_COLUMN")


def _hidden(table, column: str, count: int) -> list[bool]:
    flags = [False] * count
    for row in table["suppressed"].get(column, ()):
        if isinstance(row, bool) or not isinstance(row, int):
            continue
        if 1 <= row <= count:
            flags[row - 1] = True
    return flags


def _sort_token(value, kind: str):
    from tableengine.table import _number_token

    if value is None:
        return None
    if kind == "integer":
        if isinstance(value, bool):
            return None
        if isinstance(value, str):
            return value
        return str(int(value))
    if kind == "number":
        return _number_token(float(value))
    if kind in ("date", "datetime"):
        return str(value)
    return None


def _column_path(style: dict) -> list[str]:
    path = style.get("header_path")
    if isinstance(path, list) and path and all(isinstance(part, str) for part in path):
        return list(path)
    group = style.get("group")
    if isinstance(group, str) and group:
        return [group]
    return []


def _bands(paths: list[list[str]]) -> list[dict]:
    depth = max((len(path) for path in paths), default=0)
    out = []
    for level in range(depth):
        index = 0
        while index < len(paths):
            path = paths[index]
            label = path[level] if len(path) > level else ""
            prefix = tuple(path[: level + 1]) if len(path) > level else ()
            span = 1
            while index + span < len(paths):
                nxt = paths[index + span]
                nxt_label = nxt[level] if len(nxt) > level else ""
                nxt_prefix = tuple(nxt[: level + 1]) if len(nxt) > level else ()
                if nxt_label != label or nxt_prefix != prefix:
                    break
                span += 1
            out.append({"label": label, "level": level, "span": span, "start": index})
            index += span
    return out


def _widths(header: str, numeric: bool, explicit):
    if explicit:
        width = int(explicit)
        return width, width, width
    cap = 280 if numeric else 520
    floor = 96 if numeric else 120
    return None, min(cap, max(floor, len(header) * 7 + 36)), cap


def _tree(table, order: list[str], count: int):
    hierarchy = table["presentation"].get("HierarchyStyleParams")
    if not hierarchy or not count:
        return None
    columns = table["columns"]
    parent_name = hierarchy.get("parent")
    id_name = hierarchy.get("id")
    if parent_name and id_name:
        ids = [_id_text(value) for value in columns[id_name]]
        if len(set(ids)) != len(ids):
            raise TableError("HIERARCHY_COLUMN")
        index_of = {value: index for index, value in enumerate(ids)}
        parents = []
        for value in columns[parent_name]:
            if value is None:
                parents.append(None)
                continue
            text = _id_text(value)
            if text not in index_of:
                raise TableError("HIERARCHY_COLUMN")
            parents.append(text)
        depth = [0] * count
        visiting: set[int] = set()

        def walk(index: int) -> int:
            if index in visiting:
                raise TableError("HIERARCHY_COLUMN")
            parent = parents[index]
            if parent is None:
                return 0
            parent_index = index_of[parent]
            if parent_index == index:
                raise TableError("HIERARCHY_COLUMN")
            visiting.add(index)
            depth[index] = walk(parent_index) + 1
            visiting.remove(index)
            if depth[index] > 64:
                raise TableError("HIERARCHY_COLUMN")
            return depth[index]

        for index in range(count):
            walk(index)
        children = {value: False for value in ids}
        for parent in parents:
            if parent is not None:
                children[parent] = True
        expand = [children[value] for value in ids]
        mode = "parent"
    else:
        raw = [_depth_value(value) for value in columns[hierarchy["column"]]]
        depths = [0 if value is None else value for value in raw]
        ids = [f"r{index + 1}" for index in range(count)]
        parents = []
        stack: list[tuple[int, str]] = []
        for depth, row_id in zip(depths, ids):
            while stack and stack[-1][0] >= depth:
                stack.pop()
            parents.append(stack[-1][1] if stack else None)
            stack.append((depth, row_id))
        expand = [index + 1 < count and depths[index + 1] > depths[index] for index in range(count)]
        depth = depths
        mode = "depth"
    return {
        "column": hierarchy["column"],
        "depth": depth,
        "expand": expand,
        "field": "c0",
        "mode": mode,
        "parent": parents,
    }


def _payload(table) -> dict:
    from tableengine.table import _annotation_html, _column_text, _effective_column, _effective_header, _rule_mask

    presentation = table["presentation"]
    order = list(table["order"])
    count = len(table["columns"][order[0]]) if order else 0
    interaction = _interaction(presentation)
    _, annotation_marks = _annotation_html(presentation.get("AnnotationStyleParams") or [])
    columns = []
    paths = []
    text = {}
    sort = {}
    suppressed = {}
    marks = []
    cells = []
    for index, column in enumerate(order):
        style = _effective_column(presentation, column)
        header_style = _effective_header(presentation, column)
        kind = table["types"][column]
        numeric = kind in ("integer", "number")
        label = str(style.get("header") or column)
        path = _column_path(style)
        paths.append(path)
        width, min_width, max_width = _widths(label, numeric, style.get("width"))
        hidden = _hidden(table, column, count)
        shown = list(_column_text(table, column, table["columns"]))
        for row, flag in enumerate(hidden):
            if flag:
                shown[row] = "suppressed"
        text[column] = shown
        if kind in ("integer", "number", "date", "datetime"):
            sort[column] = [
                None if hidden[row] else _sort_token(value, kind)
                for row, value in enumerate(table["columns"][column])
            ]
        rows = [row + 1 for row, flag in enumerate(hidden) if flag]
        if rows:
            suppressed[column] = rows
        pin = "left" if index == 0 and len(order) >= 8 and interaction["pinning"] else None
        group_show = style.get("groupShow")
        if group_show not in ("open", "closed", "always"):
            group_show = None
        column_payload = {
            "align": style.get("align"),
            "field": f"c{index}",
            "header": label,
            "headerAlign": header_style.get("align"),
            "headerColor": header_style.get("color"),
            "headerFill": header_style.get("fill"),
            "headerSize": header_style.get("fontSize"),
            "headerWeight": header_style.get("fontWeight"),
            "id": column,
            "marks": list(annotation_marks.get(column, ())),
            "max": max_width,
            "min": min_width,
            "mode": kind if numeric else "text",
            "numeric": numeric,
            "path": path,
            "pin": pin,
            "width": width,
        }
        if group_show:
            column_payload["groupShow"] = group_show
        columns.append(column_payload)
        for rule in presentation.get("ConditionalStyleParams") or []:
            if rule.get("column") != column:
                continue
            mask = _rule_mask(table, column, table["columns"][column], kind, rule["comparison"], rule["value"])
            for row, hit in enumerate(mask):
                if not hit or hidden[row]:
                    continue
                marks.append({
                    "color": rule.get("color"),
                    "column": column,
                    "fill": rule.get("fill"),
                    "row": row + 1,
                })
        for cell in (presentation.get("CellStyleParams") or {}).values():
            if cell.get("column") != column:
                continue
            row = cell.get("row")
            if isinstance(row, bool) or not isinstance(row, int) or row < 1 or row > count:
                continue
            cells.append({
                "color": cell.get("color"),
                "column": column,
                "fill": cell.get("fill"),
                "note": None if hidden[row - 1] or shown[row - 1] is None else cell.get("note"),
                "row": row,
            })
    tree = _tree(table, order, count)
    choice = interaction.get("visibleRows", "auto")
    if interaction["pagination"]:
        layout = "normal"
    elif isinstance(choice, int) and not isinstance(choice, bool) and count <= choice:
        layout = "autoHeight"
    elif isinstance(choice, int) and not isinstance(choice, bool) and count > choice:
        layout = "normal"
    else:
        layout = "autoHeight" if count <= 18 else "normal"
    ids = tree and _tree_ids(table, order, count) or [f"r{index + 1}" for index in range(count)]
    return {
        "ag": _AG_VERSION,
        "aggregation": False,
        "bands": _bands(paths),
        "cells": cells,
        "columns": columns,
        "contract": "tableengine.grid",
        "count": count,
        "dark": bool(table and _dark(table)),
        "density": presentation.get("density") or "comfortable",
        "ids": ids,
        "interaction": interaction,
        "layout": layout,
        "marks": marks,
        "print": "fit" if count <= 200 else "bounded",
        "renderer": "ag-grid-community",
        "sort": sort,
        "suppressed": suppressed,
        "text": text,
        "theme": _theme_name(table),
        "tree": _tree_body(tree),
        "version": 1,
    }


def _tree_ids(table, order, count):
    hierarchy = table["presentation"].get("HierarchyStyleParams") or {}
    if hierarchy.get("id"):
        return [_id_text(value) for value in table["columns"][hierarchy["id"]]]
    return [f"r{index + 1}" for index in range(count)]


def _tree_body(tree):
    if not tree:
        return None
    return {key: tree[key] for key in ("column", "depth", "expand", "field", "mode", "parent")}


def _dark(table) -> bool:
    from tableengine.table import _resolved_tokens

    return bool(_resolved_tokens(table["presentation"]).get("dark"))


def _theme_name(table) -> str:
    """Catalog personality. A derived theme keeps its parent's spacing and header track."""
    from tableengine.table import _resolved_tokens

    tokens = _resolved_tokens(table["presentation"])
    parent = tokens.get("extends")
    if isinstance(parent, str) and parent:
        return parent
    return tokens["name"]


def _theme_attribute(tokens) -> str:
    name = html.escape(str(tokens["name"]))
    parent = tokens.get("extends")
    attr = f'data-theme="{name}"'
    if isinstance(parent, str) and parent:
        attr += f' data-extends="{html.escape(parent)}"'
    return attr


def _css_bits(pairs) -> str:
    return ";".join(piece for piece in pairs if piece)


def _dynamic_css(table, payload) -> str:
    from tableengine.table import _effective_column, _effective_header

    parts = []
    presentation = table["presentation"]
    for index, column in enumerate(payload["columns"]):
        header = _effective_header(presentation, column["id"])
        bits = _css_bits((
            f"background:{header['fill']}" if header.get("fill") else "",
            f"color:{header['color']}" if header.get("color") else "",
            f"font-size:{int(header['fontSize'])}px" if header.get("fontSize") else "",
            f"font-weight:{int(header['fontWeight'])}" if header.get("fontWeight") else "",
            f"text-align:{header['align']}" if header.get("align") else "",
        ))
        if bits:
            parts.append(f".te-head-{index}{{{bits}}}")
        style = _effective_column(presentation, column["id"])
        cell = _css_bits((
            f"color:{style['color']}" if style.get("color") else "",
            f"font-size:{int(style['fontSize'])}px" if style.get("fontSize") else "",
            f"font-family:{style['fontFamily']}" if style.get("fontFamily") else "",
            f"text-align:{style['align']}" if style.get("align") else "",
        ))
        if cell:
            parts.append(f".te-cell-{index}{{{cell}}}")
    for cell in payload["cells"]:
        column_index = next(index for index, column in enumerate(payload["columns"]) if column["id"] == cell["column"])
        extra = _css_bits((
            f"background:{cell['fill']}" if cell.get("fill") else "",
            f"color:{cell['color']}" if cell.get("color") else "",
        ))
        if extra:
            parts.append(f".te-at-{cell['row']}-{column_index}{{{extra}}}")
    tree = payload.get("tree")
    if tree:
        for depth in sorted(set(tree["depth"])):
            rule = f"padding-left:{12 + int(depth) * 20}px"
            if depth:
                rule += ";box-shadow:inset 3px 0 0 var(--te-emphasis)"
            parts.append(f".te-depth-{int(depth)}{{{rule}}}")
    return "".join(parts)


def _option(value, label, selected) -> str:
    picked = " selected" if str(value) == str(selected) else ""
    return f'<option value="{value}"{picked}>{label}</option>'


def _toolbar(interaction: dict, count: int, ncols: int, grid_id: str, window: dict | None = None) -> str:
    parts = []
    if window and window.get("materialization") == "window":
        parts.append(
            '<span class="te-window-status" aria-live="polite"></span>'
            '<button type="button" class="te-window-prev">Previous window</button>'
            '<button type="button" class="te-window-next">Next window</button>'
        )
    if interaction["search"]:
        parts.append('<input class="te-search" type="search" aria-label="Search" placeholder="Search">')
    choice = interaction.get("visibleRows", "auto")
    if not interaction["pagination"] and (count > 18 or str(choice) != "auto"):
        selected = choice
        options = "".join(
            _option(value, label, selected)
            for value, label in (("auto", "Auto"), ("10", "10"), ("25", "25"), ("50", "50"), ("100", "100"))
        )
        parts.append(
            f'<label class="te-visible">Visible rows <select class="te-visible-rows" aria-label="Visible rows">{options}</select></label>'
        )
    if interaction["pagination"]:
        current = int(interaction["pageSize"])
        sizes = []
        for size in (current, 10, 25, 50, 100):
            if size not in sizes:
                sizes.append(size)
        options = "".join(_option(size, str(size), current) for size in sizes)
        parts.append(
            f'<label class="te-page">Rows per page <select class="te-page-size" aria-label="Rows per page">{options}</select></label>'
            '<span class="te-page-status" aria-live="polite"></span>'
        )
    if ncols >= 8:
        parts.append(
            f'<label class="te-jump-label">Column <input class="te-jump" type="text" list="{grid_id}-jump" aria-label="Jump to column" placeholder="Jump to column"></label>'
            f'<datalist id="{grid_id}-jump"></datalist>'
        )
    if interaction["columnVisibility"] or interaction["pinning"]:
        parts.append('<button type="button" class="te-columns" aria-expanded="false" aria-haspopup="menu">Columns</button>')
    if interaction["copy"]:
        parts.append('<button type="button" class="te-copy">Copy</button>')
    if interaction.get("export", True) is not False:
        parts.append('<button type="button" class="te-export" aria-expanded="false" aria-haspopup="menu">Export CSV</button>')
    if not parts:
        return ""
    parts.append('<button type="button" class="te-reset">Reset view</button>')
    return '<div class="te-toolbar">' + "".join(parts) + "</div>"


def _scope(css: str, grid_id: str) -> str:
    host = f"#{grid_id}-host"
    return css.replace(":root {", host + " {", 1).replace("body {", host + " {", 1)


def grid_payload(table, DataWindowParams=_UNSET):
    """Grid payload object. A row window contains only the sent rows.

    The omitted argument uses the window stored on the table.
    ``DataWindowParams=None`` sends every admitted row. ``fullCount`` is a
    declaration. The payload does not allocate a row the host did not send.
    """
    from tableengine.data_window import annotate_window, prepare_window

    if not isinstance(table, dict) or table.get("constructor") != "Table":
        raise TableError("UPDATE_OBJECT")
    view, spec = prepare_window(table, DataWindowParams)
    payload = _payload(view)
    return annotate_window(payload, view["presentation"], spec)


def render_page(table, embed: bool = False, id: str = "te-grid", DataWindowParams=_UNSET) -> str:
    """Standalone page, or an embeddable fragment when ``embed`` is true."""
    from tableengine.table import (
        _annotation_html,
        _canonical_dumps,
        _css,
        _resolved_tokens,
        _theme_layers,
        _visible_text,
    )

    if not isinstance(table, dict) or table.get("constructor") != "Table":
        raise TableError("UPDATE_OBJECT")
    if embed is not True and embed is not False:
        raise TableError("GRID_ID")
    if not isinstance(id, str) or _GRID_ID.fullmatch(id) is None:
        raise TableError("GRID_ID")
    presentation = table["presentation"]
    tokens = _resolved_tokens(presentation)
    layers = _theme_layers(presentation.get("theme"))
    title_style = presentation.get("TitleStyleParams") or {}
    title = _visible_text(presentation, "title", "text", layers)
    subtitle = _visible_text(presentation, "subtitle", "subtext", layers)
    payload = grid_payload(table, DataWindowParams)
    payload["dark"] = bool(tokens.get("dark"))
    payload["theme"] = _theme_name(table)
    payload_json = _canonical_dumps(payload).replace("<", "\\u003c")
    dynamic = _dynamic_css(table, payload)
    css = _css(tokens, presentation["density"])
    grid_css = _asset("tableengine-grid.css")
    style = css + "\n" + grid_css + (("\n" + dynamic) if dynamic else "")
    if embed:
        style = _scope(style, id)
    annotations, _marks = _annotation_html(presentation.get("AnnotationStyleParams") or [])
    notes = []
    for note in presentation.get("FootnoteStyleParams") or []:
        marker = html.escape(str(note["marker"]))
        notes.append(f'<li id="fn-{marker}"><sup>{marker}</sup> {html.escape(note["text"])}</li>')
    caption = presentation.get("caption") or title or "Table"
    title_css = []
    background = title_style["backgroundColor"] if "backgroundColor" in title_style and title_style["backgroundColor"] is not None else layers["title"].get("backgroundColor")
    family = title_style["fontFamily"] if "fontFamily" in title_style and title_style["fontFamily"] is not None else layers["title"].get("fontFamily")
    if background:
        title_css.append(f"background:{background}")
    if family:
        title_css.append(f"font-family:{family}")
    title_attr = f' style="{";".join(title_css)}"' if title_css else ""
    title_html = f'<h1 class="te-title"{title_attr}>{html.escape(str(title))}</h1>' if title else ""
    subtitle_html = f'<p class="te-subtitle">{html.escape(str(subtitle))}</p>' if subtitle else ""
    palette = tokens.get("palette") if tokens.get("palette_supplied") else None
    palette_html = ""
    if isinstance(palette, list) and len(palette) > 1:
        gradient = ",".join(palette)
        palette_html = f'<div class="te-palette" style="height:4px;margin-top:8px;border-radius:999px;background:linear-gradient(90deg,{gradient})"></div>'
    footnote_html = f'<ol class="te-footnotes">{"".join(notes)}</ol>' if notes else ""
    escaped_caption = html.escape(str(caption))
    host = (
        f'<div class="te-grid-host" id="{id}-host" data-layout="{payload["layout"]}" '
        f'data-renderer="ag-grid-community" data-ag-grid="{_AG_VERSION}" data-dark="{str(payload["dark"]).lower()}" '
        f'data-density="{html.escape(str(payload["density"]))}" data-print="{payload["print"]}" '
        f'data-rows="{payload["count"]}" data-full-count="{payload["fullCount"]}" '
        f'data-materialization="{payload["window"]["materialization"]}" '
        f'data-cols="{len(payload["columns"])}" {_theme_attribute(tokens)}>'
    )
    body = "".join((
        title_html, subtitle_html, palette_html, annotations, "\n", host,
        _toolbar(payload["interaction"], payload["count"], len(payload["columns"]), id, payload["window"]),
        '<div class="te-hscroll" hidden><div class="te-hscroll-inner"></div></div>',
        f'<div id="{id}" class="te-grid" role="region" aria-label="{escaped_caption}"></div>',
        "</div>\n", footnote_html,
    ))
    mount = f'<script type="application/json" id="{id}-payload">{payload_json}</script>\n<script>TableEngineGrid.mount("{id}");</script>'
    if embed:
        lines = [
            "<style>", style, "</style>",
            f'<section class="te-wrap" {_theme_attribute(tokens)} data-design-commit="{tokens["design_commit"]}" data-renderer="ag-grid-community" data-ag-grid="{_AG_VERSION}">',
            body, "</section>", mount,
        ]
        return "\n".join(lines) + "\n"
    library = _asset("ag-grid-community.min.js")
    boot = _asset("tableengine-grid.js")
    lines = [
        "<!DOCTYPE html>",
        '<html lang="en">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{escaped_caption}</title>",
        "<style>", style, "</style>",
        "</head>",
        "<body>",
        f'<main class="te-wrap" {_theme_attribute(tokens)} data-design-commit="{tokens["design_commit"]}" data-renderer="ag-grid-community" data-ag-grid="{_AG_VERSION}">',
        body,
        "</main>",
        "<!-- AG Grid Community 36.3.0, MIT, Copyright 2015-2026 AG GRID LTD. TableEngine does not import Enterprise. -->",
        "<script>", library, "</script>",
        "<script>", boot, "</script>",
        mount,
        "</body>",
        "</html>",
    ]
    return "\n".join(lines) + "\n"
