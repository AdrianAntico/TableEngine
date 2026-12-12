"""Build the agent coverage matrix from the catalog, the public surface, and MCP.

    python dev/tools/render_agent_coverage.py
    python dev/tools/render_agent_coverage.py --check

A capability without an execution route, a missing public name, or a stale
MCP tool fails this command. Do not hand-edit the generated matrix.
"""
from __future__ import annotations

import ast
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "python"))

import tableengine as te
from tableengine.agent import catalog
from tableengine.agent.runner import _SPEC_KEYS

MATRIX = ROOT / "docs" / "AGENT-COVERAGE-MATRIX.json"
CHEAT = ROOT / "docs" / "TABLEENGINE-AGENT-CHEATSHEET.md"
MCP_DOC = ROOT / "docs" / "MCP.md"
SKILL = ROOT / "skills" / "tableengine" / "SKILL.md"
PERSISTENCE = ROOT / "skills" / "tableengine" / "references" / "persistence.md"
MCP_SOURCE = ROOT / "python" / "tableengine" / "mcp_server.py"
EXAMPLES = ROOT / "python" / "tableengine" / "agent" / "examples.json"
NAMESPACE = ROOT / "NAMESPACE"
COVERAGE_TEST = ROOT / "tests" / "test_agent_coverage.py"
R_TEST = ROOT / "tests" / "testthat" / "test-agent.R"
# R reports a refusal with stop(code). It does not export a TableError constructor.
# PivotSession and serve_pivot are the Python pivot studio. The guide says no R host is required.
LANGUAGE_SPECIFIC = {"python_only": ["PivotSession", "TableError", "serve_pivot"], "r_only": []}

# mcp is the tool list. alternative is required when mcp is empty.
# browser is a test function, "shared:<function>", or "".
ROUTES = {
    "table.construct": {"mcp": ["validate_table", "inspect_table", "render_table"], "alternative": "", "browser": "test_rendered_page_mounts", "note": "Runner bounds are 32 columns, 200 rows, and 500 characters. Table() is not limited to those bounds. The headless dump did not click sort."},
    "table.theme": {"mcp": ["validate_table", "render_table"], "alternative": "", "browser": "shared:test_rendered_page_mounts", "note": "theme is a specification field. light and dark are not Table themes."},
    "table.theme_custom": {"mcp": ["validate_table", "render_table"], "alternative": "chrome is ChromeParams for one table. ThemeParams is a direct constructor. Save(ThemeParams) is a direct call; open_table reads the theme file.", "browser": "shared:test_rendered_page_mounts", "note": "ThemeParams is not a specification field."},
    "table.format": {"mcp": ["validate_table", "render_table"], "alternative": "", "browser": "shared:test_rendered_page_mounts", "note": "column_style is the specification field. Currency and percent on one column raise FORMAT_CONFLICT."},
    "table.uncertainty": {"mcp": ["validate_table", "render_table"], "alternative": "", "browser": "shared:test_rendered_page_mounts", "note": "uncertainty names supplied columns. The runner does not estimate an interval."},
    "table.exact": {"mcp": ["validate_table", "inspect_table"], "alternative": "", "browser": "", "note": "An integer wider than 2^53 is a digit string with kind integer."},
    "table.missing": {"mcp": ["inspect_table"], "alternative": "", "browser": "", "note": "null is missing. It is not coerced to zero."},
    "table.suppressed": {"mcp": [], "alternative": "Direct Authoring, annotate_source, replace_authoring, and project_authoring. A null specification cell is missing, not suppressed.", "browser": "", "note": "Suppression is a governed annotation. The server does not evaluate that workflow."},
    "table.hierarchy": {"mcp": ["validate_table", "render_table"], "alternative": "", "browser": "shared:test_rendered_page_mounts", "note": "Hierarchy does not add a total or roll up children."},
    "table.groups": {"mcp": ["validate_table", "render_table"], "alternative": "", "browser": "shared:test_rendered_page_mounts", "note": "header_path and column_style group are the specification fields."},
    "table.pin": {"mcp": ["validate_table", "render_table"], "alternative": "", "browser": "shared:test_rendered_page_mounts", "note": "The first column pins only at 8 or more columns. There is no column-name pin argument."},
    "table.wide": {"mcp": ["validate_table", "render_table"], "alternative": "", "browser": "shared:test_rendered_page_mounts", "note": "The runner accepts at most 32 columns. Table() itself is not limited to that bound."},
    "table.interaction": {"mcp": ["validate_table", "render_table"], "alternative": "", "browser": "shared:test_rendered_page_mounts", "note": "interaction is the specification field. Browser edits do not write admitted values back."},
    "table.selection": {"mcp": ["validate_table", "render_table"], "alternative": "", "browser": "shared:test_rendered_page_mounts", "note": "selection is false, true, single, multiple, or none."},
    "table.visible_rows": {"mcp": ["validate_table", "render_table"], "alternative": "", "browser": "shared:test_rendered_page_mounts", "note": "visibleRows is auto, 10, 25, 50, or 100. It does not drop rows."},
    "table.pagination": {"mcp": ["validate_table", "render_table"], "alternative": "", "browser": "shared:test_rendered_page_mounts", "note": "pageSize is 5 to 500 and applies only when pagination is true."},
    "table.data_window": {"mcp": [], "alternative": "Direct DataWindowParams, grid_payload, and Render. The runner does not accept a row window in the specification.", "browser": "", "note": "A window payload is not the admitted dataset. File CSV still writes every admitted cell."},
    "table.live_edit": {"mcp": [], "alternative": "TableEngineGrid.setEditable on the mounted page. InteractionParams(editable=) is the value used at the next render.", "browser": "", "note": "setEditable does not rewrite cell values and does not remount."},
    "table.export": {"mcp": ["render_table"], "alternative": "", "browser": "shared:test_rendered_page_mounts", "note": "render_table writes html or csv. CSV is admitted values, without a currency symbol."},
    "table.update": {"mcp": [], "alternative": "validate_table, render_table, save_table, and embed_table build a new table from the full specification. Update merges in process and stays a direct Python or R call.", "browser": "", "note": "MCP does not merge onto an existing table object."},
    "table.save": {"mcp": ["save_table", "open_table"], "alternative": "", "browser": "", "note": "Browser sort, filter, scroll, and a browser-only pin are not stored. save_table writes a table from the specification."},
    "table.embed": {"mcp": ["embed_table"], "alternative": "", "browser": "test_embed_fragment_mounts_with_grid_assets", "note": "The fragment does not include AG Grid. embed_table returns grid_assets paths, not the source."},
    "table.financial": {"mcp": ["validate_table", "render_table"], "alternative": "", "browser": "shared:test_rendered_page_mounts", "note": "Totals must be supplied. File CSV has no currency symbol."},
    "table.refusal": {"mcp": ["validate_table", "explain_error"], "alternative": "", "browser": "", "note": "A package refusal is the result. explain_error does not invent a code."},
    "governed.discover": {"mcp": ["discover_capabilities"], "alternative": "discover() for a governed document is a direct call. discover_capabilities searches the interactive catalog.", "browser": "", "note": "The two discover functions are not interchangeable."},
    "governed.proposal": {"mcp": [], "alternative": "Direct propose and commit_proposal. The server does not evaluate caller code or approve a proposal.", "browser": "", "note": "A stale revision is refused by the package."},
    "governed.pivot": {"mcp": [], "alternative": "Direct pivot_measure, propose_pivot, and commit_proposal. Table() does not pivot.", "browser": "", "note": "Authority and a missingness rule are required."},
    "unsupported.aggregation": {"mcp": ["explain_error"], "alternative": "validate_table rejects an aggregate field as SPEC_FIELD. Table() does not sum, average, rank, or pivot.", "browser": "", "note": "This is a boundary, not an operation to implement."},
    "host.shiny": {"mcp": [], "alternative": "Documented boundary. ShinyCapabilities owns the host and has not moved onto this renderer.", "browser": "", "note": "Do not modify ShinyCapabilities from a TableEngine task."},
    "host.report": {"mcp": [], "alternative": "Documented boundary. ReportIntelligence owns placement. Render and Export produce the artifact a host can place.", "browser": "", "note": "Do not modify ReportIntelligence from a TableEngine task."},
    "upstream.charts": {"mcp": [], "alternative": "Documented boundary. PlotEngine owns charts. theme_names() lists the pinned designs a table can use.", "browser": "", "note": "Do not modify PlotEngine from a TableEngine task."},
}


def _norm(text: str) -> str:
    return text.replace("\r\n", "\n")


def _fold(name: str) -> str:
    return name.replace("_", "").casefold()


def _fail(message: str) -> None:
    raise SystemExit(message)


def _mcp_tool_names() -> set[str]:
    tree = ast.parse(MCP_SOURCE.read_text(encoding="utf-8"))
    found = set()
    for node in tree.body:
        if not isinstance(node, ast.FunctionDef) or node.name != "build_server":
            continue
        for child in ast.walk(node):
            if not isinstance(child, ast.FunctionDef) or child is node:
                continue
            for deco in child.decorator_list:
                func = deco.func if isinstance(deco, ast.Call) else deco
                if isinstance(func, ast.Attribute) and func.attr == "tool":
                    found.add(child.name)
    return found


def _r_exports() -> list[str]:
    names = []
    for line in NAMESPACE.read_text(encoding="utf-8").splitlines():
        text = line.strip()
        if text.startswith("export(") and text.endswith(")"):
            names.append(text[len("export("):-1])
    return names


def _test_functions(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    return {node.name for node in tree.body if isinstance(node, ast.FunctionDef)}


def _language(names: list[str]) -> str:
    return "yes" if names else "boundary"


def matrix() -> dict:
    if set(ROUTES) != {item["id"] for item in catalog.CAPABILITIES}:
        missing = sorted({item["id"] for item in catalog.CAPABILITIES} - set(ROUTES))
        extra = sorted(set(ROUTES) - {item["id"] for item in catalog.CAPABILITIES})
        _fail("coverage routes do not match the catalog: missing " + ", ".join(missing) + "; extra " + ", ".join(extra))
    if set(catalog.ERRORS["SPEC_FIELD"]["accepted"]) != set(_SPEC_KEYS):
        _fail("SPEC_FIELD accepted values do not match the runner")
    cheat = _norm(CHEAT.read_text(encoding="utf-8")) if CHEAT.is_file() else ""
    mcp_doc = _norm(MCP_DOC.read_text(encoding="utf-8")) if MCP_DOC.is_file() else ""
    skill = _norm(SKILL.read_text(encoding="utf-8")) if SKILL.is_file() else ""
    persistence = _norm(PERSISTENCE.read_text(encoding="utf-8")) if PERSISTENCE.is_file() else ""
    tools = _mcp_tool_names()
    examples = set(json.loads(EXAMPLES.read_text(encoding="utf-8"))["examples"])
    coverage_tests = _test_functions(COVERAGE_TEST) if COVERAGE_TEST.is_file() else set()
    r_tests = _norm(R_TEST.read_text(encoding="utf-8")) if R_TEST.is_file() else ""
    for required in ("save_table", "open_table", "embed_table", "render_table", "validate_table", "inspect_table", "explain_error", "discover_capabilities", "get_parameters", "get_example"):
        if required not in tools:
            _fail("MCP server is missing " + required)
        if required not in cheat:
            _fail("cheat sheet is missing MCP tool " + required)
        if required not in mcp_doc:
            _fail("docs/MCP.md is missing " + required)
    for token in ("save_table", "open_table", "embed_table"):
        if token not in skill or token not in persistence:
            _fail("skill coverage is missing " + token)
    if "agent_apply" not in r_tests or "embed" not in r_tests:
        _fail("R agent test does not cover save, open, and embed")
    python_names = list(te.__all__)
    for name in python_names:
        if name not in cheat:
            _fail("cheat sheet is missing public function " + name)
    r_names = _r_exports()
    python_folded = {_fold(name) for name in python_names if name not in LANGUAGE_SPECIFIC["python_only"]}
    r_folded = {_fold(name) for name in r_names if name not in LANGUAGE_SPECIFIC["r_only"]}
    if python_folded != r_folded:
        _fail(
            "R and Python public names differ: "
            + ", ".join(sorted(python_folded.symmetric_difference(r_folded)))
        )
    for name in LANGUAGE_SPECIFIC["python_only"]:
        if name not in python_names or name not in cheat:
            _fail("language-specific Python name is missing from the cheat sheet: " + name)
    for name in catalog.PARAMETER_FUNCTIONS:
        if f"### `{name}`" not in cheat and f"`{name}" not in cheat:
            _fail("cheat sheet is missing signature " + name)
    rows = []
    for item in catalog.CAPABILITIES:
        route = ROUTES[item["id"]]
        if _language(item["python_entry"]) != _language(item["r_entry"]):
            _fail(item["id"] + " has a language entry on only one side")
        mcp = list(route["mcp"])
        alternative = route["alternative"].strip()
        if not mcp and not alternative:
            _fail(item["id"] + " has no MCP route and no documented alternative")
        for tool in mcp:
            if tool not in tools:
                _fail(item["id"] + " names an MCP tool that does not exist: " + tool)
        skill_path = item["documentation"]
        if not (ROOT / skill_path).is_file():
            _fail(item["id"] + " documentation is missing: " + skill_path)
        if item["id"] not in cheat:
            _fail("cheat sheet is missing capability " + item["id"])
        for example in item["examples"]:
            if example not in examples:
                _fail(item["id"] + " names a missing example " + example)
        if not item["examples"] and not (item.get("python") or "").strip():
            _fail(item["id"] + " has neither an installed example nor a catalog snippet")
        tests = []
        for path in item["verification"]:
            file_part = path.split("::", 1)[0]
            if not (ROOT / file_part).is_file():
                _fail(item["id"] + " verification file is missing: " + file_part)
            tests.append(path)
        if "tests/test_agent_coverage.py" not in tests:
            tests.append("tests/test_agent_coverage.py")
        browser = route["browser"]
        if browser.startswith("shared:"):
            function = browser.split(":", 1)[1]
            browser_text = "Shared renderer mount in " + function + ". This capability is not a separate click-through. The sort control was not clicked."
        elif browser:
            function = browser
            browser_text = function
        else:
            function = ""
            browser_text = "not applicable"
        if function and function not in coverage_tests:
            _fail(item["id"] + " browser test is missing: " + function)
        limitations = list(item["limitations"])
        if route["note"] and route["note"] not in limitations:
            limitations.append(route["note"])
        rows.append({
            "capability_id": item["id"],
            "public_api": {
                "python": list(item["python_entry"]),
                "r": list(item["r_entry"]),
                "constructors": list(item["constructors"]),
            },
            "r_support": _language(item["r_entry"]),
            "python_support": _language(item["python_entry"]),
            "mcp": mcp,
            "mcp_alternative": alternative,
            "skill": skill_path,
            "documentation": [
                "docs/TABLEENGINE-AGENT-CHEATSHEET.md",
                "docs/AGENT-CAPABILITY-ROUTES.md",
                "docs/MCP.md",
                skill_path,
            ],
            "executable_example": list(item["examples"]) or ["catalog snippet"],
            "deterministic_test": tests,
            "browser_verification": browser_text,
            "status": "covered",
            "limitations": limitations,
        })
    covered = sum(1 for row in rows if row["status"] == "covered")
    if covered != len(rows):
        _fail("coverage is not complete")
    payload = {
        "contract": "tableengine.agent.coverage",
        "package_version": te.engine_capabilities()["package_version"],
        "public_python": python_names,
        "public_r": r_names,
        "language_specific": {
            "python_only": list(LANGUAGE_SPECIFIC["python_only"]),
            "r_only": list(LANGUAGE_SPECIFIC["r_only"]),
            "note": "R signals a refusal with stop(code). Python raises TableError. The code text is the same.",
        },
        "spec_keys": sorted(_SPEC_KEYS),
        "mcp_tools": sorted(tools),
        "totals": {
            "capabilities": len(rows),
            "covered": covered,
            "mcp_tools": len(tools),
            "public_python": len(python_names),
            "public_r": len(r_names),
            "direct_alternatives": sum(1 for row in rows if row["mcp_alternative"]),
        },
        "capabilities": rows,
    }
    return payload


def _text(payload: dict) -> str:
    return json.dumps(payload, indent=2, ensure_ascii=False) + "\n"


def main() -> None:
    payload = matrix()
    text = _text(payload)
    if "--check" in sys.argv:
        current = _norm(MATRIX.read_text(encoding="utf-8")) if MATRIX.is_file() else ""
        if current != text:
            _fail("docs/AGENT-COVERAGE-MATRIX.json drifted; run python dev/tools/render_agent_coverage.py")
        print("agent coverage ok", payload["totals"]["covered"], "/", payload["totals"]["capabilities"])
        return
    MATRIX.write_text(text, encoding="utf-8", newline="\n")
    print(MATRIX.relative_to(ROOT), payload["totals"])


if __name__ == "__main__":
    main()
