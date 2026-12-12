"""Generate the agent cheat sheet and capability routes from the live package.

    python dev/tools/render_agent_guide.py
    python dev/tools/render_agent_guide.py --check

The markdown is a projection of signatures, the agent catalog, and the MCP
server. Do not hand-edit the generated files.
"""
from __future__ import annotations

import ast
import inspect
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "python"))

import tableengine as te
from tableengine.agent import catalog
from tableengine.agent.runner import (
    MAX_CELL,
    MAX_COLUMNS,
    MAX_ROWS,
    _ANNOTATION_KEYS,
    _CELL_STYLE_KEYS,
    _CHROME_KEYS,
    _CONDITIONAL_KEYS,
    _ELEMENT,
    _FILE,
    _FOOTNOTE_STYLE_KEYS,
    _HEADER_STYLE_KEYS,
    _HTML,
    _INTERACTION_KEYS,
    _JSON,
    _KIND,
    _NAME,
    _SPEC_KEYS,
    _STYLE_KEYS,
    _TEXT_STYLE_KEYS,
    _TITLE_STYLE_KEYS,
)
from tableengine.grid import _interaction
from tableengine.table import _UNSET, _blank_presentation

CHEAT = ROOT / "docs" / "TABLEENGINE-AGENT-CHEATSHEET.md"
ROUTES = ROOT / "docs" / "AGENT-CAPABILITY-ROUTES.md"
MCP_SOURCE = ROOT / "python" / "tableengine" / "mcp_server.py"

TOPICS = (
    ("Construction and ingestion", ("table.construct",), ("skills/tableengine/references/getting-started.md",)),
    ("Formatting and numerical precision", ("table.format", "table.exact", "table.financial"), ("skills/tableengine/references/formatting.md", "skills/tableengine/references/scientific.md")),
    ("Themes, styling, and layout", ("table.theme", "table.theme_custom"), ("skills/tableengine/references/themes.md",)),
    ("Sorting, filtering, searching, and selection", ("table.interaction", "table.selection", "table.visible_rows", "table.pagination"), ("skills/tableengine/references/interaction.md",)),
    ("Column grouping, hierarchy, pinning, and navigation", ("table.groups", "table.hierarchy", "table.pin", "table.wide"), ("skills/tableengine/references/hierarchy-groups.md", "skills/tableengine/references/interaction.md")),
    ("Scientific data, missing values, uncertainty, and suppression", ("table.uncertainty", "table.missing", "table.suppressed", "table.refusal"), ("skills/tableengine/references/scientific.md", "skills/tableengine/references/errors.md")),
    ("Export, persistence, reopening, and embedding", ("table.export", "table.save", "table.embed"), ("skills/tableengine/references/persistence.md",)),
    ("Interactive updates and state", ("table.update", "table.save", "table.interaction"), ("skills/tableengine/references/persistence.md", "skills/tableengine/references/interaction.md")),
    ("MCP discovery and execution", ("table.construct", "table.format", "table.refusal"), ("docs/MCP.md",)),
    ("Verification and troubleshooting", ("table.refusal", "table.construct"), ("skills/tableengine/references/errors.md", "skills/tableengine/references/getting-started.md")),
)

SEQUENCES = (
    ("Ordinary table", ("Table", "Inspect", "Export"), "01_first_table"),
    ("Currency and percent on different columns", ("ColumnStyleParams", "Table", "Export"), "15_formats"),
    ("Supplied interval", ("UncertaintyStyleParams", "Table", "Export"), "09_scientific"),
    ("Hierarchy without a total", ("HierarchyStyleParams", "Table", "Export"), "04_hierarchy"),
    ("Year and quarter bands", ("HeaderPathParams", "ColumnStyleParams", "Table", "Export"), "05_groups"),
    ("Wide table, first column pins at 8 columns", ("Table", "InteractionParams", "Export"), "06_columns"),
    ("Page the admitted rows", ("InteractionParams", "Table", "Export"), "08_pagination"),
    ("Save, reopen, export, embed", ("Save", "Open", "Export", "Render", "grid_assets"), "18_save"),
    ("Suppression is not zero", ("Authoring", "annotate_source", "replace_authoring", "project_authoring"), "19_suppression"),
    ("Refusal is the result", ("ColumnStyleParams", "Table", "explain_agent_error"), "15_formats"),
)

SPEC_DOCS = {
    "columns": "Object of arrays. Each key is a column name. Values are arrays of equal length. A list of column names is not a table.",
    "column_kinds": "Object of integer, number, character, or logical. Omitted kinds are inferred. An integer wider than 2^53 is a digit string with kind integer.",
    "theme": "One name from theme_names(). light and dark are not Table themes.",
    "title": "Title string.",
    "subtitle": "Subtitle string.",
    "caption": "Caption string.",
    "density": "comfortable or compact.",
    "column_style": "List of objects. Each object has column and any ColumnStyleParams fields. This is not a call to the constructor.",
    "interaction": "Object of InteractionParams fields.",
    "hierarchy": "Object with column, or with column, parent, and id together.",
    "uncertainty": "Object with estimate, lower, and upper column names, and optional digits.",
    "header_path": "List of objects with column and level. level is one string or an array of strings, outer group first.",
    "footnotes": "Array of footnote strings. Mutually exclusive with footnote_style.",
    "chrome": "Object of ChromeParams fields. Colors are hex. This paints one table. ThemeParams is the reusable theme object and is a direct call.",
    "title_style": "One TitleStyleParams object. text must match title when both are set. fontSize is an integer from 12 to 48. fontWeight is 400, 500, 600, or 700.",
    "text_style": "One TextStyleParams object. fontSize is an integer from 10 to 32. color is hex. It must match chrome foreground when both are set.",
    "header_style": "One HeaderStyleParams object. column is optional and styles every header when omitted. fill and color are hex. fontSize is an integer from 10 to 32. align is left, right, or center.",
    "cell_style": "One CellStyleParams object. row is 1-based. column is required. A list of CellStyleParams objects is not a specification value.",
    "conditional": "One ConditionalStyleParams object. comparison is gt, gte, lt, lte, eq, neq, or between. between takes two finite numbers. Words such as significant are refused.",
    "footnote_style": "One FootnoteStyleParams object. text is one string or an array of strings. Mutually exclusive with footnotes.",
    "annotation": "One AnnotationStyleParams object. text is one string or an array of strings. column is optional.",
}


def _norm(text: str) -> str:
    return text.replace("\r\n", "\n")


def _signature(name: str) -> inspect.Signature:
    return inspect.signature(getattr(te, name))


def _param_lines(name: str) -> list[str]:
    lines = []
    for parameter in _signature(name).parameters.values():
        if parameter.default is inspect.Parameter.empty:
            kind = "required"
        elif parameter.default is _UNSET:
            kind = "optional; omitted inherits; None resets that property"
        elif _literal_default(parameter.default):
            kind = "optional; default " + repr(parameter.default)
        else:
            kind = "optional; leaving it out is different from passing None"
        lines.append(f"- `{parameter.name}`: {kind}")
    return lines


def _fence(language: str, body: str) -> str:
    text = body.replace("\r\n", "\n").strip("\n")
    return f"```{language}\n{text}\n```"


def _literal_default(value) -> bool:
    return isinstance(value, (str, int, float, bool, type(None), tuple, list))


def _stable_signature(name: str) -> str:
    rendered = []
    for parameter in _signature(name).parameters.values():
        if parameter.default is inspect.Parameter.empty:
            rendered.append(parameter.name)
        elif _literal_default(parameter.default):
            rendered.append(f"{parameter.name}={parameter.default!r}")
        else:
            rendered.append(parameter.name + "=<omitted>")
    return "(" + ", ".join(rendered) + ")"


def format_signature(name: str) -> str:
    fn = getattr(te, name)
    doc = inspect.getdoc(fn) or ""
    parts = [f"### `{name}`", "", "```text", _stable_signature(name), "```", ""]
    parts.extend(_param_lines(name))
    if doc:
        parts.extend(["", doc])
    return "\n".join(parts)


def format_capability(item: dict) -> str:
    parts = [
        f"### `{item['id']}` — {item['name']}",
        "",
        f"Status: `{item['status']}`.",
        "",
        item["description"],
        "",
        "Python: " + ", ".join(f"`{name}`" for name in item["python_entry"]) if item["python_entry"] else "Python: none.",
        "R: " + ", ".join(f"`{name}`" for name in item["r_entry"]) if item["r_entry"] else "R: none.",
        "Constructors: " + (", ".join(f"`{name}`" for name in item["constructors"]) if item["constructors"] else "none."),
        "Required: " + (", ".join(f"`{name}`" for name in item["required"]) if item["required"] else "none."),
        "Config: " + (", ".join(f"`{name}`" for name in item["config"]) if item["config"] else "none."),
        "Unsupported: " + ("; ".join(item["unsupported"]) if item["unsupported"] else "none."),
        "Output: " + item["output"],
        "Documentation: `" + item["documentation"] + "`",
        "Installed examples: " + (", ".join(f"`{name}`" for name in item["examples"]) if item["examples"] else "none."),
    ]
    if item["limitations"]:
        parts.append("Limitations: " + " ".join(item["limitations"]))
    parts.append("")
    if item.get("python"):
        parts.extend([_fence("python", item["python"]), ""])
    if item.get("r"):
        parts.extend([_fence("r", item["r"]), ""])
    return "\n".join(parts).rstrip() + "\n"


def _mcp_items() -> list[dict]:
    tree = ast.parse(MCP_SOURCE.read_text(encoding="utf-8"))
    found = []
    for node in tree.body:
        if not isinstance(node, ast.FunctionDef) or node.name != "build_server":
            continue
        for child in ast.walk(node):
            if not isinstance(child, ast.FunctionDef) or child is node:
                continue
            decorators = []
            for deco in child.decorator_list:
                if isinstance(deco, ast.Call) and isinstance(deco.func, ast.Attribute):
                    decorators.append(deco.func.attr)
                elif isinstance(deco, ast.Attribute):
                    decorators.append(deco.attr)
            kind = next((item for item in ("tool", "resource", "prompt") if item in decorators), "")
            if not kind:
                continue
            args = []
            positional = child.args.args
            defaults = child.args.defaults
            offset = len(positional) - len(defaults)
            for index, arg in enumerate(positional):
                default = None
                if index >= offset:
                    default = ast.literal_eval(defaults[index - offset])
                args.append({"name": arg.arg, "default": default, "required": index < offset})
            uri = None
            for deco in child.decorator_list:
                if isinstance(deco, ast.Call) and isinstance(deco.func, ast.Attribute) and deco.func.attr == "resource":
                    if deco.args and isinstance(deco.args[0], ast.Constant):
                        uri = deco.args[0].value
            found.append({
                "kind": kind,
                "name": child.name,
                "uri": uri,
                "args": args,
                "doc": ast.get_docstring(child) or "",
            })
    return found


def _by_id() -> dict[str, dict]:
    return {item["id"]: item for item in catalog.CAPABILITIES}


def capability_slice(ids: list[str], functions: list[str], errors: list[str]) -> str:
    """Task-sized sheet: only the named capabilities, functions, and errors."""
    known = _by_id()
    missing = [item for item in ids if item not in known]
    if missing:
        raise SystemExit("unknown capability: " + ", ".join(missing))
    unknown_fn = [name for name in functions if not hasattr(te, name)]
    if unknown_fn:
        raise SystemExit("unknown function: " + ", ".join(unknown_fn))
    unknown_err = [code for code in errors if code not in catalog.ERRORS]
    if unknown_err:
        raise SystemExit("unknown error: " + ", ".join(unknown_err))
    parts = [
        "Use TableEngine. Do not use another table library and do not hand-write the HTML.",
        "An omitted argument inherits. None in Python, or NULL in R, resets that one property.",
        "Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.",
        "",
    ]
    for name in functions:
        parts.extend([format_signature(name), ""])
    for item_id in ids:
        parts.extend([format_capability(known[item_id]), ""])
    if errors:
        parts.append("## Errors")
        parts.append("")
        for code in errors:
            parts.extend([_format_error(code, catalog.ERRORS[code]), ""])
    return "\n".join(parts).rstrip() + "\n"


def _format_error(code: str, record: dict) -> str:
    accepted = ", ".join(record.get("accepted") or [])
    return "\n".join((
        f"### `{code}`",
        "",
        f"Class: `{record.get('error_class', '')}`.",
        "",
        record.get("why", ""),
        "",
        "Accepted: " + (accepted or "none") + ".",
        "Alternative: " + record.get("alternative", ""),
        "Example: `" + str(record.get("example", "")) + "`.",
    ))


def cheat_sheet() -> str:
    version = te.engine_capabilities()["package_version"]
    if version != "2.0.0":
        raise SystemExit("package version changed; review the guide before publishing")
    names = list(te.theme_names())
    if len(names) != 32:
        raise SystemExit("theme catalog changed")
    if set(SPEC_DOCS) != set(_SPEC_KEYS):
        raise SystemExit("spec documentation does not match the runner")
    if set(catalog.ERRORS["SPEC_FIELD"]["accepted"]) != set(_SPEC_KEYS):
        raise SystemExit("SPEC_FIELD accepted values do not match the runner")
    path_text = " ".join(catalog.ERRORS["PATH_REFUSED"]["accepted"]).lower()
    if "json" not in path_text or ".html" not in path_text:
        raise SystemExit("PATH_REFUSED no longer names the save, open, and embed filenames")
    exported = set(te.__all__)
    for _title, steps, _example in SEQUENCES:
        unknown = [step for step in steps if step not in exported]
        if unknown:
            raise SystemExit("sequence names an unknown export: " + ", ".join(unknown))
    defaults = _interaction(_blank_presentation("nocturne"))
    mcp_text = MCP_SOURCE.read_text(encoding="utf-8")
    if "256000" not in mcp_text or "12000" not in mcp_text:
        raise SystemExit("MCP bounds moved; update the guide from mcp_server.py")
    parts = [
        "# TableEngine agent execution reference",
        "",
        f"Package {version}. Generated from the public signatures, `python/tableengine/agent/catalog.py`, and `python/tableengine/mcp_server.py` by `dev/tools/render_agent_guide.py`. Do not hand-edit this file.",
        "",
        "This is the execution reference for an agent that has not seen TableEngine. Call the functions below. Do not explore the package to rediscover them, and do not substitute another table library or hand-written HTML.",
        "",
        "## Which call to make",
        "",
        "Direct Python and R use the same names. Python frames are Polars. R frames are data.table. `None` is `NULL`. `True` is `TRUE`. Python raises `TableError`. R uses `stop()` with the same code and does not export a `TableError` constructor.",
        "",
        "Ordinary display is `Table(data, ...)`, then `Inspect`, `Export`, `Render`, `Save`, or `Open`. `dataset` and `document` are the governed path. They are not required for display.",
        "",
        "The optional MCP tools accept a JSON specification, not Python constructor calls. The specification keys are listed under MCP. A Python result is not an R result.",
        "",
        "`table_discover(query)` searches this interactive API. `discover(document)` chooses a governed representation. Those are different functions.",
        "",
        "`parameters()` and `examples()` live on `tableengine.agent`. The package root does not export them. The MCP tools are `get_parameters` and `get_example`.",
        "",
        "`style_table()` theme is `light` or `dark`. That record is not a `Table()` theme. `Table()` theme is one of the 32 names from `theme_names()`. The default is `nocturne`.",
        "",
        "## Defaults",
        "",
        "Themes: " + ", ".join(f"`{name}`" for name in names) + ".",
        "",
        "Resolved interaction defaults for a nocturne table:",
        "",
    ]
    for key in sorted(defaults):
        parts.append(f"- `{key}`: `{defaults[key]!r}`")
    parts.extend([
        "",
        "Pinning is on by default. The first column is pinned only when the table has at least 8 columns. There is no column-name argument that pins a different column. `ColumnStyleParams` has no `pin` parameter.",
        "",
        "`visibleRows` is `auto`, `10`, `25`, `50`, or `100`. It does not drop rows. `pageSize` is an integer from 5 to 500 and is used only when `pagination` is true. Pagination is off by default.",
        "",
        "`editable` is off. A browser edit does not write the admitted value back. `Save` does not store browser sort, filter, scroll, or a pin made only in the browser.",
        "",
        "Currency is `USD`, `EUR`, or `GBP`. Percent and currency on the same column raise `FORMAT_CONFLICT`. Digits are an integer from 0 to 12. `width`, `minWidth`, and `maxWidth` are integers from 48 to 1200. `width` alone fixes the column. `minWidth` and `maxWidth` are independent bounds. `minWidth` above `maxWidth`, or a `width` outside those bounds, raises `WIDTH_BOUNDS`. Align is `left`, `right`, or `center`. `groupShow` is `open`, `closed`, or `always`.",
        "",
        "Scientific decisions that are never inferred:",
        "",
    ])
    for line in catalog.SCIENTIFIC:
        parts.append(f"- {line}")
    parts.extend(["", "## Direct function signatures", ""])
    for name in catalog.PARAMETER_FUNCTIONS:
        parts.extend([format_signature(name), ""])
    parts.extend([
        "## Also exported",
        "",
        "These are on the public surface and are not in the parameter catalog above. Use the names as exported. Do not invent additional arguments.",
        "",
    ])
    extra = [name for name in te.__all__ if name not in catalog.PARAMETER_FUNCTIONS]
    for name in extra:
        if not callable(getattr(te, name)):
            parts.append(f"- `{name}`")
            continue
        try:
            shown = _stable_signature(name)
        except (TypeError, ValueError):
            shown = "(see the installed object)"
        parts.append(f"- `{name}{shown}`")
    parts.extend(["", "## Capabilities", ""])
    for item in catalog.CAPABILITIES:
        parts.extend([format_capability(item), ""])
    parts.extend(["## Execution sequences", ""])
    for title, steps, example in SEQUENCES:
        joined = " → ".join(f"`{step}`" for step in steps)
        parts.append(f"- {title}: {joined}. Installed example `{example}`.")
    parts.extend([
        "",
        "## MCP",
        "",
        "The server is `python -m tableengine.mcp_server` after `pip install 'tableengine[agent]'`. Importing `tableengine` does not start it. The tools call the installed package. They do not estimate, aggregate, or approve a proposal.",
        "",
        f"Runner bounds, which are narrower than the package: at most {MAX_COLUMNS} columns, {MAX_ROWS} rows, and {MAX_CELL} characters in a cell. Column names match `{_NAME.pattern}`. A specification whose JSON is longer than 256000 characters raises `SPEC_BOUND`. `get_example` returns at most 12000 characters. `render_table` writes one file whose name matches `{_FILE.pattern}`. `save_table` and `open_table` use `{_JSON.pattern}`. `embed_table` writes one file whose name matches `{_HTML.pattern}` and an element id matching `{_ELEMENT.pattern}`. Every file stays inside the named workspace directory.",
        "",
        "### Specification",
        "",
        "Kinds: " + ", ".join(f"`{kind}`" for kind in sorted(_KIND)) + ".",
        "",
        "Column-style fields: " + ", ".join(f"`{key}`" for key in sorted(_STYLE_KEYS)) + ".",
        "",
        "Interaction fields: " + ", ".join(f"`{key}`" for key in sorted(_INTERACTION_KEYS)) + ".",
        "",
        "Chrome fields: " + ", ".join(f"`{key}`" for key in sorted(_CHROME_KEYS)) + ".",
        "",
        "Title-style fields: " + ", ".join(f"`{key}`" for key in sorted(_TITLE_STYLE_KEYS)) + ".",
        "",
        "Text-style fields: " + ", ".join(f"`{key}`" for key in sorted(_TEXT_STYLE_KEYS)) + ".",
        "",
        "Header-style fields: " + ", ".join(f"`{key}`" for key in sorted(_HEADER_STYLE_KEYS)) + ".",
        "",
        "Cell-style fields: " + ", ".join(f"`{key}`" for key in sorted(_CELL_STYLE_KEYS)) + ".",
        "",
        "Conditional fields: " + ", ".join(f"`{key}`" for key in sorted(_CONDITIONAL_KEYS)) + ".",
        "",
        "Footnote-style fields: " + ", ".join(f"`{key}`" for key in sorted(_FOOTNOTE_STYLE_KEYS)) + ".",
        "",
        "Annotation fields: " + ", ".join(f"`{key}`" for key in sorted(_ANNOTATION_KEYS)) + ".",
        "",
    ])
    for key in sorted(SPEC_DOCS):
        parts.append(f"- `{key}`: {SPEC_DOCS[key]}")
    parts.extend([
        "",
        "`render_table` returns the path and Inspect. It does not return the HTML document. `save_table` calls `Save` and returns the path and Inspect, not the JSON document. `open_table` calls `Open` and returns Inspect plus at most five admitted values, or the theme name when the file is a theme. `embed_table` calls `Render(embed=True)` and returns the path, Inspect, and `grid_assets` paths. It does not return the fragment or the AG Grid source. `Inspect` does not return the cells.",
        "",
        "Direct calls, because a specification field would be a second implementation or an approval: `ThemeParams` is the reusable theme object (`chrome` already paints one table); `Save(ThemeParams)` writes that theme and `open_table` can read the file. `Authoring`, `annotate_source`, `replace_authoring`, and `project_authoring` record suppression. A null cell is missing, not suppressed. `Update` merges in process; the MCP tools build a new table from the full specification. `propose`, `commit_proposal`, and `pivot_measure` stay on the package API. The server does not evaluate caller code or approve a proposal.",
        "",
        "### Tools",
        "",
    ])
    for item in _mcp_items():
        if item["kind"] != "tool":
            continue
        rendered = []
        for arg in item["args"]:
            if arg["required"]:
                rendered.append(arg["name"])
            else:
                rendered.append(f"{arg['name']}={arg['default']!r}")
        parts.extend([
            f"#### `{item['name']}({', '.join(rendered)})`",
            "",
            item["doc"],
            "",
        ])
    parts.extend(["### Resources", ""])
    for item in _mcp_items():
        if item["kind"] != "resource":
            continue
        parts.append(f"- `{item['uri']}`: {item['doc']}")
    parts.extend(["", "### Prompts", ""])
    for item in _mcp_items():
        if item["kind"] != "prompt":
            continue
        parts.append(f"- `{item['name']}`: {item['doc']}")
    parts.extend(["", "## Errors", ""])
    for code in sorted(catalog.ERRORS):
        parts.extend([_format_error(code, catalog.ERRORS[code]), ""])
    parts.extend(["## Limitations", ""])
    for line in catalog.LIMITATIONS:
        parts.append(f"- {line}")
    parts.extend([
        "",
        "## Common mistakes",
        "",
        "- `Export(table, path)` and `Render(table)` are functions. The table object has no `render`, `to_html`, `write`, `build`, or `theme` method.",
        "- `theme`, `title`, and `ColumnStyleParams` are arguments of `Table` or `Update`. Calling them as methods raises `AttributeError`.",
        "- `light` and `dark` are not `Table` themes. `theme_names()` lists the 32 names. `theme=\"light\"` raises `THEME_UNKNOWN`.",
        "- Write `result.json` only after `Table` raises `TableError`. The code is the token before the colon. Do not invent a code, and do not also write a substitute table.",
        "- A hand-written `<table>` is not a TableEngine artifact. The page has to come from `Export` or `Render`.",
        "- `id` is an argument of `Render` and `element_id` is the argument of `embed_table`. `Table()` does not take `id`.",
        "- `save_table` and `open_table` are the MCP tools for `Save` and `Open`. The file name ends in `.json`. `embed_table` is the MCP tool for `Render(embed=True)`.",
        "",
        "## Verify",
        "",
        "1. `Inspect(table)` checks `nrow`, `ncol`, `columns`, and `theme`. It does not return cells.",
        "2. `Export(table, path)` writes standalone HTML. `Export(table, path, format=\"csv\")` writes admitted values, without a currency symbol. `Export(table, path, format=\"pptx\")` writes one native PowerPoint table when `tableengine[slides]` is installed. It does not require that extra for HTML or CSV.",
        "3. The HTML payload is a `script type=\"application/json\"` object with `contract` `tableengine.grid` and `renderer` `ag-grid-community`. The page calls `TableEngineGrid.mount`. A hand-written `<table>` is not this artifact.",
        "4. `Render(table, embed=True, id=...)` returns a fragment. The fragment does not start with `<!DOCTYPE` and does not inline AG Grid. The host loads `grid_assets()` once.",
        "5. `Save(table, path)` then `Open(path)` restores admitted values and presentation. `values_digest` is unchanged by a style-only `Update`.",
        "6. On a refusal, keep the `TableError` code. `explain_agent_error(message)` describes a real package error. Unknown codes stay unknown. Do not invent a display the package refused.",
        "7. `save_table`, `open_table`, and `embed_table` are the MCP routes for `Save`, `Open`, and `Render(embed=True)`. `render_table` is the MCP route for `Export`.",
        "",
    ])
    return "\n".join(parts).replace("\r\n", "\n")


def _link(path: str) -> str:
    target = Path(path)
    href = os.path.relpath(ROOT / target, ROUTES.parent).replace("\\", "/")
    resolved = (ROUTES.parent / href).resolve()
    if not resolved.is_file():
        raise SystemExit(f"route link does not exist: {path}")
    label = target.name
    return f"[{label}]({href})"


def routes() -> str:
    known = _by_id()
    for _title, ids, docs in TOPICS:
        for item_id in ids:
            if item_id not in known:
                raise SystemExit("route names an unknown capability: " + item_id)
        for path in docs:
            if not (ROOT / path).is_file():
                raise SystemExit("route names a missing document: " + path)
    parts = [
        "# TableEngine capability routes",
        "",
        "Generated by `dev/tools/render_agent_guide.py`. Read the one topic that matches the request. The signatures and examples for that topic are in [TABLEENGINE-AGENT-CHEATSHEET.md](TABLEENGINE-AGENT-CHEATSHEET.md).",
        "",
        "Use TableEngine for the table. A hand-written HTML table or another grid library is not a TableEngine result. `Export(table, path)` and `Render(table)` write or return the page. They are functions, not methods of the table.",
        "",
        "## Topics",
        "",
    ]
    for title, ids, docs in TOPICS:
        functions = []
        for item_id in ids:
            for name in known[item_id]["python_entry"]:
                if name not in functions:
                    functions.append(name)
            for name in known[item_id]["constructors"]:
                if name not in functions:
                    functions.append(name)
        parts.extend([
            f"### {title}",
            "",
            "Capabilities: " + ", ".join(f"`{item}`" for item in ids) + ".",
            "",
            "Functions: " + (", ".join(f"`{name}`" for name in functions) if functions else "none on `Table()`; see the capability.") + ".",
            "",
            "Read: " + ", ".join(_link(path) for path in docs) + ".",
            "",
        ])
    parts.extend([
        "## Natural language",
        "",
        "These questions are the catalog's own questions. The capability id is the search target `table_discover` is written to return. Ties and paraphrases can still be ambiguous; the functions in this table are the execution target either way.",
        "",
        "| Request | Capability | Functions |",
        "| --- | --- | --- |",
    ])
    for item in catalog.CAPABILITIES:
        functions = item["python_entry"] or item["constructors"]
        shown = ", ".join(functions) if functions else "none"
        for question in item["questions"]:
            safe = question.replace("|", "\\|")
            parts.append(f"| {safe} | `{item['id']}` | `{shown}` |")
    parts.append("")
    return "\n".join(parts).replace("\r\n", "\n")


def main() -> None:
    check = "--check" in sys.argv
    files = {CHEAT: cheat_sheet(), ROUTES: routes()}
    if check:
        for path, text in files.items():
            current = _norm(path.read_text(encoding="utf-8")) if path.exists() else ""
            if current != text:
                raise SystemExit(f"{path.relative_to(ROOT)} drifted; run python dev/tools/render_agent_guide.py")
        print("agent guide ok")
        return
    for path, text in files.items():
        path.write_text(text, encoding="utf-8", newline="\n")
        print(path.relative_to(ROOT), len(text))


if __name__ == "__main__":
    main()
