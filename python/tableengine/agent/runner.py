"""Validate a typed table specification and call the public constructors.

The specification is data. This module does not evaluate code.
"""
from __future__ import annotations

import json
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
_INTEGER = re.compile(r"-?(?:0|[1-9][0-9]*)$")
_SPEC_KEYS = {
    "columns", "column_kinds", "theme", "title", "subtitle", "caption", "density",
    "column_style", "interaction", "hierarchy", "uncertainty", "header_path",
    "footnotes", "chrome",
}
_KIND = {"integer", "number", "character", "logical"}
_STYLE_KEYS = {
    "column", "digits", "percent", "scientific", "date", "grouping", "width",
    "align", "header", "fontFamily", "fontSize", "color", "currency", "group", "groupShow",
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
    kinds = spec.get("column_kinds") or {}
    if kinds is not None and not isinstance(kinds, dict):
        raise TableError("SPEC_FIELD: column_kinds")
    if any(key not in columns for key in kinds):
        raise TableError("TARGET_UNKNOWN")
    if any(value not in _KIND for value in kinds.values()):
        raise TableError("SPEC_FIELD: column_kinds")
    nrow = None
    for name, values in columns.items():
        if not isinstance(name, str) or not _NAME.fullmatch(name):
            raise TableError("COLUMN_UNKNOWN")
        if not isinstance(values, list):
            raise TableError("SPEC_FIELD: columns")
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
        if isinstance(value, float) and value != value:
            raise TableError("NONFINITE")
        return float(value)
    if kind == "character":
        if not isinstance(value, str):
            raise TableError("TARGET_VALUE")
        return value
    raise TableError("UNSUPPORTED_TYPE: " + kind)


def _frame(spec: dict):
    import polars as pl

    kinds = spec.get("column_kinds") or {}
    series = {}
    for name, values in spec["columns"].items():
        kind = kinds.get(name) or _infer_kind(values)
        series[name] = [_cell(value, kind) for value in values]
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
    if spec.get("column_style"):
        kwargs["ColumnStyleParams"] = _column_style(spec["column_style"])
    if spec.get("interaction"):
        kwargs["InteractionParams"] = _interaction(spec["interaction"])
    if spec.get("hierarchy"):
        kwargs["HierarchyStyleParams"] = _hierarchy(spec["hierarchy"])
    if spec.get("uncertainty"):
        kwargs["UncertaintyStyleParams"] = _uncertainty(spec["uncertainty"])
    if spec.get("header_path"):
        kwargs["HeaderPathParams"] = _header_path(spec["header_path"])
    if spec.get("footnotes") is not None:
        kwargs["footnotes"] = spec["footnotes"]
    if spec.get("chrome"):
        kwargs["ChromeParams"] = _chrome(spec["chrome"])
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
            if isinstance(value, str) and len(value) > 80:
                value = value[:80] + "..."
            row[column] = value
        rows.append(row)
    return {
        "admitted_preview": rows,
        "preview_note": "Admitted values, not formatted display text.",
        "preview_rows": take,
        "nrow": nrow,
        "truncated": nrow > take,
    }


def resolve_output(workspace: str | Path, filename: str, overwrite: bool = False) -> Path:
    if not isinstance(filename, str) or not _FILE.fullmatch(filename) or "/" in filename or "\\" in filename or ".." in filename:
        raise TableError("PATH_REFUSED")
    root = Path(workspace).resolve()
    if not root.is_dir():
        raise TableError("PATH_REFUSED")
    path = (root / filename).resolve()
    if path.parent != root:
        raise TableError("PATH_REFUSED")
    if path.exists() and (not overwrite or path.is_dir()):
        raise TableError("FILE_EXISTS" if path.is_file() else "PATH_REFUSED")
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


def dispatch_r(spec: dict, mode: str = "validate", output: Path | None = None, format: str = "html") -> dict:
    """Call the installed R package with a typed specification. Never parses R code."""
    from importlib.resources import as_file, files

    prepared = normalize_spec(spec)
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
                ],
                check=False,
                capture_output=True,
                text=True,
                timeout=90,
            )
        if completed.returncode != 0 or not out_path.is_file():
            raise TableError(_r_message(completed.stderr or completed.stdout))
        return json.loads(out_path.read_text(encoding="utf-8"))


def run_spec(spec: dict, language: str, mode: str = "validate", workspace=None, filename: str | None = None, overwrite: bool = False) -> dict:
    """Dispatch a typed specification to the requested installed language."""
    if language == "python":
        table = apply_spec(normalize_spec(spec))
        info = public_inspect(table)
        if mode == "validate":
            return {"ok": True, "language": "python", "inspect": info}
        if mode == "inspect":
            return {"ok": True, "language": "python", "inspect": info, "preview": admitted_preview(table)}
        if mode != "render":
            raise TableError("SPEC_FIELD: mode")
        path = resolve_output(workspace, filename or "", overwrite)
        from tableengine import Export

        Export(table, path, format="csv" if path.suffix == ".csv" else "html")
        return {
            "ok": True,
            "language": "python",
            "path": str(path),
            "bytes": path.stat().st_size,
            "inspect": info,
            "body_returned": False,
        }
    if language == "r":
        output = None
        format = "html"
        if mode == "render":
            output = resolve_output(workspace, filename or "", overwrite)
            format = "csv" if output.suffix == ".csv" else "html"
        elif mode not in {"validate", "inspect"}:
            raise TableError("SPEC_FIELD: mode")
        return dispatch_r(spec, mode, output, format)
    raise TableError("SPEC_FIELD: language")
