"""Validate a typed table specification and call the public constructors.

The specification is data. This module does not evaluate code.
"""
from __future__ import annotations

import json
import math
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from tableengine.core import TableError

MAX_COLUMNS = 32
MAX_ROWS = 200
MAX_CELL = 500
_NAME = re.compile(r"^[A-Za-z][A-Za-z0-9_]{0,62}$")
_FILE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,80}\.(?:html|csv)$")
_JSON = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,80}\.json$")
_HTML = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,80}\.html$")
_ELEMENT = re.compile(r"^[A-Za-z][A-Za-z0-9_-]{0,63}$")
_INTEGER = re.compile(r"-?(?:0|[1-9][0-9]*)$")
_SPEC_KEYS = {
    "columns", "column_kinds", "theme", "title", "subtitle", "caption", "density",
    "column_style", "interaction", "hierarchy", "uncertainty", "header_path",
    "footnotes", "chrome", "title_style", "text_style", "header_style",
    "cell_style", "conditional", "footnote_style", "annotation",
}
_KIND = {"integer", "number", "character", "logical"}
_STYLE_KEYS = {
    "column", "digits", "percent", "scientific", "date", "grouping", "width",
    "minWidth", "maxWidth", "align", "header", "fontFamily", "fontSize", "color",
    "currency", "group", "groupShow",
}
_INTERACTION_KEYS = {
    "sorting", "filtering", "search", "selection", "resizing", "reordering",
    "pinning", "columnVisibility", "pagination", "pageSize", "keyboard",
    "wrapping", "copy", "editable", "export", "visibleRows",
}
_CHROME_KEYS = {
    "background", "surface", "foreground", "muted", "label", "border", "grid",
    "gridStyle", "radius", "padding", "paddingX", "paddingY", "emphasis", "focus", "palette",
}
_TITLE_STYLE_KEYS = {
    "text", "subtext", "fontSize", "fontFamily", "fontWeight", "color", "backgroundColor", "show",
}
_TEXT_STYLE_KEYS = {"fontFamily", "fontSize", "color"}
_HEADER_STYLE_KEYS = {"column", "fill", "color", "fontSize", "fontWeight", "align"}
_CELL_STYLE_KEYS = {"row", "column", "fill", "color", "note"}
_CONDITIONAL_KEYS = {"column", "comparison", "value", "fill", "color", "clear"}
_FOOTNOTE_STYLE_KEYS = {"text", "marker"}
_ANNOTATION_KEYS = {"text", "column"}
_MODES = {"validate", "inspect", "render", "save", "open", "embed"}


def _require_mapping(value, code: str) -> dict:
    if not isinstance(value, dict):
        raise TableError(code)
    return value


def _check_spec(spec: dict) -> None:
    if not isinstance(spec, dict):
        raise TableError("SPEC_FIELD: specification")
    unknown = sorted(set(spec) - _SPEC_KEYS)
    if unknown:
        raise TableError("SPEC_FIELD: " + ", ".join(unknown))
    columns = _require_mapping(spec.get("columns"), "TABLE_DATA")
    if not columns:
        raise TableError("TABLE_DATA")
    if len(columns) > MAX_COLUMNS:
        raise TableError("SPEC_BOUND: columns")
    kinds = spec.get("column_kinds", {})
    if kinds is None:
        kinds = {}
    if kinds is not None and not isinstance(kinds, dict):
        raise TableError("SPEC_SHAPE: column_kinds")
    if any(key not in columns for key in kinds):
        raise TableError("TARGET_UNKNOWN")
    if any(value not in _KIND for value in kinds.values()):
        raise TableError("SPEC_SHAPE: column_kinds")
    nrow = None
    for name, values in columns.items():
        if not isinstance(name, str) or not _NAME.fullmatch(name):
            raise TableError("COLUMN_UNKNOWN")
        if not isinstance(values, list):
            raise TableError("SPEC_SHAPE: columns")
        if nrow is None:
            nrow = len(values)
        if len(values) != nrow:
            raise TableError("TARGET_LENGTH")
        if nrow > MAX_ROWS:
            raise TableError("SPEC_BOUND: rows")
        for value in values:
            if isinstance(value, str) and len(value) > MAX_CELL:
                raise TableError("SPEC_BOUND: cell")


def _infer_kind(values: list) -> str:
    found = set()
    for value in values:
        if value is None:
            continue
        if isinstance(value, bool):
            found.add("logical")
        elif isinstance(value, int):
            found.add("integer")
        elif isinstance(value, float):
            found.add("number")
        elif isinstance(value, str):
            found.add("character")
        else:
            raise TableError("UNSUPPORTED_TYPE: " + type(value).__name__)
    if not found:
        return "character"
    if found <= {"integer", "number"}:
        return "number" if "number" in found else "integer"
    if len(found) == 1:
        return found.pop()
    raise TableError("UNSUPPORTED_TYPE: mixed column")


def _cell(value, kind: str):
    if value is None:
        return None
    if kind == "logical":
        if not isinstance(value, bool):
            raise TableError("FORMAT_FLAG")
        return value
    if kind == "integer":
        if isinstance(value, bool):
            raise TableError("INTEGER_RANGE")
        if isinstance(value, int):
            return value
        if isinstance(value, str) and _INTEGER.fullmatch(value):
            return int(value)
        raise TableError("INTEGER_RANGE")
    if kind == "number":
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TableError("NONFINITE")
        try:
            number = float(value)
        except (OverflowError, ValueError) as exc:
            raise TableError("NONFINITE") from exc
        if not math.isfinite(number) or (isinstance(value, int) and int(number) != value):
            raise TableError("NONFINITE")
        return number
    if kind == "character":
        if not isinstance(value, str):
            raise TableError("TARGET_VALUE")
        return value
    raise TableError("UNSUPPORTED_TYPE: " + kind)


def _frame(spec: dict):
    import polars as pl

    kinds = spec.get("column_kinds", {})
    if kinds is None:
        kinds = {}
    series = {}
    for name, values in spec["columns"].items():
        kind = kinds.get(name) or _infer_kind(values)
        admitted = [_cell(value, kind) for value in values]
        dtype = {"integer": pl.Int64, "number": pl.Float64, "logical": pl.Boolean, "character": pl.String}[kind]
        if kind == "integer" and any(v is not None and not -(2**63) <= v < 2**63 for v in admitted):
            if all(v is None or 0 <= v < 2**64 for v in admitted):
                dtype = pl.UInt64
            else:
                raise TableError("INTEGER_RANGE")
        series[name] = pl.Series(name, admitted, dtype=dtype, strict=True)
    return pl.DataFrame(series)


def _column_style(items):
    from tableengine import ColumnStyleParams

    if not isinstance(items, list) or not items:
        raise TableError("STYLE_OBJECT")
    columns = []
    for item in items:
        if not isinstance(item, dict) or "column" not in item or set(item) - _STYLE_KEYS:
            raise TableError("SPEC_FIELD: column_style")
        columns.append(item["column"])
    kwargs = {"column": columns}
    for key in _STYLE_KEYS - {"column"}:
        present = {item["column"]: item[key] for item in items if key in item}
        if present:
            kwargs[key] = present
    return ColumnStyleParams(**kwargs)


def _interaction(value):
    from tableengine import InteractionParams

    if not isinstance(value, dict) or set(value) - _INTERACTION_KEYS:
        raise TableError("SPEC_FIELD: interaction")
    return InteractionParams(**value)


def _hierarchy(value):
    from tableengine import HierarchyStyleParams

    if not isinstance(value, dict) or set(value) - {"column", "parent", "id"} or "column" not in value:
        raise TableError("SPEC_FIELD: hierarchy")
    if ("parent" in value) != ("id" in value):
        raise TableError("HIERARCHY_COLUMN")
    if "parent" in value:
        return HierarchyStyleParams(value["column"], parent=value["parent"], id=value["id"])
    return HierarchyStyleParams(value["column"])


def _uncertainty(value):
    from tableengine import UncertaintyStyleParams

    if not isinstance(value, dict) or set(value) - {"estimate", "lower", "upper", "digits"}:
        raise TableError("SPEC_FIELD: uncertainty")
    if not {"estimate", "lower", "upper"} <= set(value):
        raise TableError("UNCERTAINTY_COLUMN")
    digits = value.get("digits", None)
    if "digits" in value:
        return UncertaintyStyleParams(value["estimate"], value["lower"], value["upper"], digits=digits)
    return UncertaintyStyleParams(value["estimate"], value["lower"], value["upper"])


def _header_path(items):
    from tableengine import HeaderPathParams

    if not isinstance(items, list) or not items:
        raise TableError("HEADER_GROUP")
    columns = []
    levels = []
    for item in items:
        if not isinstance(item, dict) or set(item) != {"column", "level"}:
            raise TableError("SPEC_FIELD: header_path")
        columns.append(item["column"])
        levels.append(item["level"])
    return HeaderPathParams(columns, levels)


def _chrome(value):
    from tableengine import ChromeParams

    if not isinstance(value, dict) or set(value) - _CHROME_KEYS:
        raise TableError("SPEC_FIELD: chrome")
    return ChromeParams(**value)


def _constructor(value, allowed, code, required=()):
    if not isinstance(value, dict) or set(value) - allowed or any(key not in value for key in required):
        raise TableError(code)
    return value


def _title_style(value):
    from tableengine import TitleStyleParams

    return TitleStyleParams(**_constructor(value, _TITLE_STYLE_KEYS, "SPEC_FIELD: title_style"))


def _text_style(value):
    from tableengine import TextStyleParams

    return TextStyleParams(**_constructor(value, _TEXT_STYLE_KEYS, "SPEC_FIELD: text_style"))


def _header_style(value):
    from tableengine import HeaderStyleParams

    return HeaderStyleParams(**_constructor(value, _HEADER_STYLE_KEYS, "SPEC_FIELD: header_style"))


def _cell_style(value):
    from tableengine import CellStyleParams

    return CellStyleParams(**_constructor(value, _CELL_STYLE_KEYS, "SPEC_FIELD: cell_style", ("row", "column")))


def _conditional(value):
    from tableengine import ConditionalStyleParams

    return ConditionalStyleParams(**_constructor(value, _CONDITIONAL_KEYS, "SPEC_FIELD: conditional", ("column", "comparison", "value")))


def _footnote_style(value):
    from tableengine import FootnoteStyleParams

    return FootnoteStyleParams(**_constructor(value, _FOOTNOTE_STYLE_KEYS, "SPEC_FIELD: footnote_style", ("text",)))


def _annotation(value):
    from tableengine import AnnotationStyleParams

    return AnnotationStyleParams(**_constructor(value, _ANNOTATION_KEYS, "SPEC_FIELD: annotation", ("text",)))


def apply_spec(spec: dict):
    """Build a Table from a typed specification. Raises TableError on refusal."""
    from tableengine import Table

    _check_spec(spec)
    kwargs = {}
    if spec.get("theme") is not None:
        kwargs["theme"] = spec["theme"]
    for key in ("title", "subtitle", "caption", "density"):
        if key in spec and spec[key] is not None:
            kwargs[key] = spec[key]
    if "column_style" in spec and spec["column_style"] is not None:
        kwargs["ColumnStyleParams"] = _column_style(spec["column_style"])
    if "interaction" in spec and spec["interaction"] is not None:
        kwargs["InteractionParams"] = _interaction(spec["interaction"])
    if "hierarchy" in spec and spec["hierarchy"] is not None:
        kwargs["HierarchyStyleParams"] = _hierarchy(spec["hierarchy"])
    if "uncertainty" in spec and spec["uncertainty"] is not None:
        kwargs["UncertaintyStyleParams"] = _uncertainty(spec["uncertainty"])
    if "header_path" in spec and spec["header_path"] is not None:
        kwargs["HeaderPathParams"] = _header_path(spec["header_path"])
    if spec.get("footnotes") is not None:
        kwargs["footnotes"] = spec["footnotes"]
    if "chrome" in spec and spec["chrome"] is not None:
        kwargs["ChromeParams"] = _chrome(spec["chrome"])
    if "title_style" in spec and spec["title_style"] is not None:
        kwargs["TitleStyleParams"] = _title_style(spec["title_style"])
    if "text_style" in spec and spec["text_style"] is not None:
        kwargs["TextStyleParams"] = _text_style(spec["text_style"])
    if "header_style" in spec and spec["header_style"] is not None:
        kwargs["HeaderStyleParams"] = _header_style(spec["header_style"])
    if "cell_style" in spec and spec["cell_style"] is not None:
        kwargs["CellStyleParams"] = _cell_style(spec["cell_style"])
    if "conditional" in spec and spec["conditional"] is not None:
        kwargs["ConditionalStyleParams"] = _conditional(spec["conditional"])
    if "footnote_style" in spec and spec["footnote_style"] is not None:
        kwargs["FootnoteStyleParams"] = _footnote_style(spec["footnote_style"])
    if "annotation" in spec and spec["annotation"] is not None:
        kwargs["AnnotationStyleParams"] = _annotation(spec["annotation"])
    return Table(_frame(spec), **kwargs)


def public_inspect(table: dict) -> dict:
    from tableengine import Inspect

    info = Inspect(table)
    return {
        "nrow": info["nrow"],
        "ncol": info["ncol"],
        "columns": list(info["columns"]),
        "theme": info["theme"],
        "extends": info["extends"],
        "density": info["density"],
        "authoring": info["authoring"],
        "values_digest": info["values_digest"],
        "conditional_rules": info["conditional_rules"],
        "types": {name: table["types"][name] for name in info["columns"]},
    }


def admitted_preview(table: dict, limit: int = 5) -> dict:
    order = list(table["order"])
    nrow = len(table["columns"][order[0]])
    take = min(limit, nrow)
    rows = []
    for index in range(take):
        row = {}
        for column in order:
            value = table["columns"][column][index]
            row[column] = value
        rows.append(row)
    return {
        "admitted_preview": rows,
        "preview_note": "Admitted values, not formatted display text.",
        "preview_rows": take,
        "nrow": nrow,
        "truncated": nrow > take,
    }


def _jail(workspace: str | Path, filename: str, pattern) -> Path:
    if not isinstance(filename, str) or not pattern.fullmatch(filename) or "/" in filename or "\\" in filename or ".." in filename:
        raise TableError("PATH_REFUSED")
    root = Path(workspace).resolve()
    if not root.is_dir():
        raise TableError("PATH_REFUSED")
    path = (root / filename).resolve()
    if path.parent != root:
        raise TableError("PATH_REFUSED")
    return path


def resolve_output(workspace: str | Path, filename: str, overwrite: bool = False, pattern=None) -> Path:
    path = _jail(workspace, filename, _FILE if pattern is None else pattern)
    if path.exists() and (not overwrite or path.is_dir()):
        raise TableError("FILE_EXISTS" if path.is_file() else "PATH_REFUSED")
    return path


def resolve_input(workspace: str | Path, filename: str, pattern=None) -> Path:
    path = _jail(workspace, filename, _JSON if pattern is None else pattern)
    if path.is_dir():
        raise TableError("PATH_REFUSED")
    if not path.is_file():
        raise TableError("TABLE_JSON")
    return path


def normalize_spec(spec: dict) -> dict:
    """Copy the specification and record the inferred column kinds."""
    import copy

    _check_spec(spec)
    out = copy.deepcopy(spec)
    kinds = dict(out.get("column_kinds") or {})
    for name, values in out["columns"].items():
        kinds.setdefault(name, _infer_kind(values))
    out["column_kinds"] = kinds
    return out


def _rscript() -> str:
    chosen = os.environ.get("RSCRIPT") or os.environ.get("TABLEENGINE_RSCRIPT")
    if chosen and Path(chosen).is_file():
        return chosen
    found = shutil.which("Rscript")
    if found:
        return found
    windows = Path(r"C:\Program Files\R\R-4.5.2\bin\Rscript.exe")
    if windows.is_file():
        return str(windows)
    raise TableError("LANGUAGE_UNAVAILABLE: Rscript")


def _r_library() -> str:
    chosen = os.environ.get("TABLEENGINE_R_LIBRARY") or os.environ.get("TI_R_LIBRARY")
    if not chosen or not Path(chosen).is_dir():
        raise TableError("LANGUAGE_UNAVAILABLE: TableEngine R library")
    return str(Path(chosen).resolve())


def _r_message(stderr: str) -> str:
    for line in reversed(stderr.splitlines()):
        if "Error" not in line:
            continue
        match = re.search(r"([A-Z][A-Z0-9_]*(?::[^\r\n]*)?)\s*$", line)
        if match:
            return match.group(1).strip()
    text = stderr.strip()
    return text[:500] if text else "LANGUAGE_UNAVAILABLE: R"


def dispatch_r(spec: dict, mode: str = "validate", output: Path | None = None, format: str = "html", element_id: str = "") -> dict:
    """Call the installed R package with a typed specification. Never parses R code."""
    from importlib.resources import as_file, files

    prepared = {} if mode == "open" else normalize_spec(spec)
    if mode != "open":
        # JSON readers in R materialize number tokens as binary64. Validate
        # first and carry exact integer input as decimal text across that hop.
        for name, values in prepared["columns"].items():
            kind = prepared["column_kinds"][name]
            admitted = [_cell(v, kind) for v in values]
            prepared["columns"][name] = [str(v) if v is not None and kind == "integer" else v for v in admitted]
    script = files("tableengine.agent").joinpath("apply.R")
    with tempfile.TemporaryDirectory(prefix="te-agent-") as directory:
        spec_path = Path(directory) / "spec.json"
        out_path = Path(directory) / "result.json"
        spec_path.write_text(json.dumps(prepared), encoding="utf-8")
        with as_file(script) as script_path:
            completed = subprocess.run(
                [
                    _rscript(),
                    str(script_path),
                    _r_library(),
                    str(spec_path),
                    str(out_path),
                    mode,
                    "" if output is None else str(output),
                    format,
                    element_id,
                ],
                check=False,
                capture_output=True,
                text=True,
                timeout=90,
            )
        if completed.returncode != 0 or not out_path.is_file():
            raise TableError(_r_message(completed.stderr or completed.stdout))
        return json.loads(out_path.read_text(encoding="utf-8"))


def _file_result(path: Path, info: dict, extra: dict | None = None) -> dict:
    payload = {
        "ok": True,
        "language": "python",
        "path": str(path),
        "bytes": path.stat().st_size,
        "inspect": info,
        "body_returned": False,
    }
    if extra:
        payload.update(extra)
    return payload


def _asset_record() -> dict:
    from tableengine import grid_assets

    assets = grid_assets()
    return {
        "version": assets["version"],
        "license": assets["license"],
        "enterprise": assets["enterprise"],
        "script": assets["script"],
        "boot": assets["boot"],
        "style": assets["style"],
    }


def _opened(path: Path) -> dict:
    from tableengine import Open

    opened = Open(path)
    if isinstance(opened, dict) and opened.get("constructor") == "ThemeParams":
        return {
            "ok": True,
            "language": "python",
            "path": str(path),
            "kind": "theme",
            "name": opened.get("name"),
            "extends": opened.get("extends"),
            "body_returned": False,
        }
    return {
        "ok": True,
        "language": "python",
        "path": str(path),
        "kind": "table",
        "inspect": public_inspect(opened),
        "preview": admitted_preview(opened),
        "body_returned": False,
    }


def _element(element_id: str) -> str:
    if not isinstance(element_id, str) or not _ELEMENT.fullmatch(element_id):
        raise TableError("SPEC_FIELD: element_id")
    return element_id


def run_spec(spec: dict, language: str, mode: str = "validate", workspace=None, filename: str | None = None, overwrite: bool = False, element_id: str = "te-grid") -> dict:
    """Dispatch a typed specification to the requested installed language."""
    if language not in {"python", "r"}:
        raise TableError("SPEC_FIELD: language")
    if mode not in _MODES:
        raise TableError("SPEC_FIELD: mode")
    if language == "python":
        if mode == "open":
            return _opened(resolve_input(workspace, filename or ""))
        table = apply_spec(normalize_spec(spec))
        info = public_inspect(table)
        if mode == "validate":
            return {"ok": True, "language": "python", "inspect": info}
        if mode == "inspect":
            return {"ok": True, "language": "python", "inspect": info, "preview": admitted_preview(table)}
        if mode == "render":
            path = resolve_output(workspace, filename or "", overwrite)
            from tableengine import Export

            Export(table, path, format="csv" if path.suffix == ".csv" else "html")
            return _file_result(path, info)
        if mode == "save":
            path = resolve_output(workspace, filename or "", overwrite, _JSON)
            from tableengine import Save

            Save(table, path)
            return _file_result(path, info)
        path = resolve_output(workspace, filename or "", overwrite, _HTML)
        from tableengine import Render
        from tableengine.table import _atomic_write

        chosen = _element(element_id)
        _atomic_write(path, Render(table, embed=True, id=chosen))
        return _file_result(path, info, {
            "embed": True,
            "id": chosen,
            "standalone": False,
            "assets": _asset_record(),
        })
    output = None
    format = "html"
    chosen = ""
    if mode == "open":
        output = resolve_input(workspace, filename or "")
    elif mode == "render":
        output = resolve_output(workspace, filename or "", overwrite)
        format = "csv" if output.suffix == ".csv" else "html"
    elif mode == "save":
        output = resolve_output(workspace, filename or "", overwrite, _JSON)
    elif mode == "embed":
        chosen = _element(element_id)
        output = resolve_output(workspace, filename or "", overwrite, _HTML)
    return dispatch_r(spec, mode, output, format, chosen)
