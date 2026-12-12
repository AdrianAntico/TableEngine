"""Execute the prospective TableEngine agent inventory against installed packages.

This harness is not an independent coding agent. It records reference-specification
execution, published-question retrieval, and holdout retrieval. Agent first-attempt
success, model tokens, and agent retries stay NOT_EXECUTED or NOT_OBSERVED.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASKS = json.loads((HERE / "tasks.json").read_text(encoding="utf-8"))
TOOLS = [
    "discover_capabilities", "get_parameters", "get_example", "validate_table",
    "render_table", "inspect_table", "explain_error",
]


def code_of(message: str) -> str:
    text = str(message).strip()
    return text.split(":", 1)[0].strip()


def compact(text: str) -> str:
    return re.sub(r"\s+", "", text)


def canon(value):
    if value is None or isinstance(value, bool):
        return value
    if isinstance(value, str):
        if re.fullmatch(r"-?(?:0|[1-9][0-9]*)", value):
            return ("int", value)
        return ("str", value)
    if isinstance(value, int):
        return ("int", str(value))
    if isinstance(value, float):
        if value.is_integer() and abs(value) < 2**53:
            return ("int", str(int(value)))
        return ("num", value)
    return ("other", repr(value))


def same_cell(left, right) -> bool:
    return canon(left) == canon(right)


def column_values(preview, name):
    if not preview:
        return None
    rows = preview.get("admitted_preview")
    if isinstance(rows, dict):
        rows = [rows]
    if not isinstance(rows, list):
        return None
    return [row.get(name) for row in rows]


def contains(text: str, needle: str) -> bool:
    return needle in text or compact(needle) in compact(text)


def call_r(library: str, task: str, workspace: Path, questions=None, timeout=180):
    from tableengine.agent.runner import _rscript

    request = {"task": task, "workspace": str(workspace)}
    if questions is not None:
        request["questions"] = questions
    with tempfile.TemporaryDirectory(prefix="te-direct-") as directory:
        directory = Path(directory)
        spec_path = directory / "request.json"
        out_path = directory / "result.json"
        spec_path.write_text(json.dumps(request), encoding="utf-8")
        completed = subprocess.run(
            [_rscript(), str(HERE / "direct.R"), library, str(spec_path), str(out_path)],
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        if completed.returncode != 0 or not out_path.is_file():
            message = (completed.stderr or completed.stdout or "LANGUAGE_UNAVAILABLE").strip()
            return {"ok": False, "message": message[-500:]}
        return json.loads(out_path.read_text(encoding="utf-8"))


def direct_python(task: str, workspace: Path) -> dict:
    import polars as pl
    import tableengine as te

    if task == "update":
        plain = te.Table(pl.DataFrame({"account": ["Cash"], "amount": [12.5]}))
        restyled = te.Update(plain, theme="journal")
        return {"ok": True, "theme": te.Inspect(restyled)["theme"], "digest_unchanged": te.values_digest(restyled) == te.values_digest(plain)}
    if task == "save_open":
        plain = te.Table(pl.DataFrame({"account": ["Cash"], "amount": [12.5]}))
        restyled = te.Update(plain, theme="journal", density="compact")
        path = workspace / "saved.json"
        te.Save(restyled, path)
        opened = te.Open(path)
        return {
            "ok": True,
            "theme": te.Inspect(opened)["theme"],
            "density": te.Inspect(opened)["density"],
            "digest_unchanged": te.values_digest(opened) == te.values_digest(plain),
            "bytes": path.stat().st_size,
        }
    if task == "embed":
        plain = te.Table(pl.DataFrame({"account": ["Cash"], "amount": [12.5]}))
        fragment = te.Render(plain, embed=True, id="ledger")
        assets = te.grid_assets()
        return {
            "ok": True,
            "doctype": fragment.startswith("<!DOCTYPE"),
            "enterprise": bool(assets["enterprise"]),
            "version": assets["version"],
            "bytes": len(fragment),
        }
    if task == "governed":
        source = te.dataset(
            pl.DataFrame({"id": ["a1"], "amount": [1]}),
            id="observations", key="id", grain=["id"], lineage=["Owner"], qualifications=["Supplied."],
        )
        document = te.document([source], id="clinic")
        proposal = te.propose(document, expected_revision=0, operation_id="keep", mode="records")
        committed = te.commit_proposal(document, proposal)
        try:
            te.propose(committed, expected_revision=0, operation_id="again", mode="records")
            stale = ""
        except te.TableError as error:
            stale = str(error)
        return {"ok": True, "revision": committed["revision"], "stale": "STALE_REVISION" in stale}
    if task == "suppressed":
        plain = te.Table(
            pl.DataFrame({"id": ["a1", "a2"], "amount": [5, 0]}),
            Authoring=te.Authoring("observations", "id", ["id"], ["Owner"], ["Supplied."]),
        )
        authored = te.authoring_document(plain)
        source = te.annotate_source(
            authored["sources"][0],
            suppressions=[{"field": "amount", "row_id": te.cell("a2"), "reason": "small cell"}],
        )
        authored["sources"][0] = source
        projected = te.project_authoring(te.replace_authoring(plain, authored))
        html = te.Render(projected)
        csv_path = workspace / "suppressed.csv"
        te.Export(projected, csv_path, format="csv")
        lines = csv_path.read_text(encoding="utf-8").splitlines()
        return {
            "ok": True,
            "first": projected["columns"]["amount"][0],
            "second_missing": projected["columns"]["amount"][1] is None,
            "suppressed_row": projected["suppressed"]["amount"][0],
            "digest_changed": te.values_digest(projected) != te.values_digest(plain),
            "html_marks_suppressed": "data-suppressed" in html and "suppressed" in html,
            "csv_keeps_zero_out": lines[2] == "a2,",
        }
    if task == "pivot_authority":
        measure = te.pivot_measure("amount", "sum", authority="Owner authorized an additive sum", missing="exclude")
        try:
            te.pivot_measure("amount", "sum", authority=" ", missing="exclude")
            refused = ""
        except te.TableError as error:
            refused = str(error)
        return {
            "ok": True,
            "authority": measure["authority"],
            "missing": measure["missing"],
            "blank_refused": "PIVOT_AUTHORITY_REQUIRED" in refused,
        }
    return {"ok": False, "message": "SPEC_FIELD: task"}


def direct_ok(result: dict) -> tuple[bool, str]:
    if not result.get("ok"):
        return False, result.get("message", "direct call failed")
    if "theme" in result and result.get("digest_unchanged") is False:
        return False, "digest changed"
    if "doctype" in result and (result["doctype"] is not False or (result.get("bytes") or 0) < 100 or not result.get("version")):
        return False, "embed returned a full document"
    if "enterprise" in result and result["enterprise"] is not False:
        return False, "enterprise assets were reported"
    if "stale" in result and result["stale"] is not True:
        return False, "stale revision was not refused"
    if "revision" in result and result["revision"] != 1:
        return False, "revision " + str(result["revision"])
    if "second_missing" in result:
        checks = [
            result.get("first") == 5,
            result.get("second_missing") is True,
            result.get("suppressed_row") == 2,
            result.get("digest_changed") is True,
            result.get("html_marks_suppressed") is True,
            result.get("csv_keeps_zero_out") is True,
        ]
        if not all(checks):
            return False, json.dumps({key: result.get(key) for key in ("first", "second_missing", "suppressed_row", "digest_changed", "html_marks_suppressed", "csv_keeps_zero_out")})
    if "blank_refused" in result and (result["blank_refused"] is not True or result.get("authority") != "Owner authorized an additive sum" or result.get("missing") != "exclude"):
        return False, "pivot authority was not enforced"
    if "bytes" in result and result.get("density") == "compact" and not result.get("bytes"):
        return False, "save wrote an empty file"
    if result.get("digest_unchanged") is False:
        return False, "digest changed"
    return True, ""


def judge_spec(language: str, task: dict, workspace: Path) -> dict:
    from tableengine.agent.runner import run_spec
    from tableengine.core import TableError

    expect = task.get("expect") or {}
    spec = task["spec"]
    started = time.perf_counter()
    operations = 0
    try:
        if expect.get("error"):
            filename = task.get("filename") or "preview.html"
            mode = "render" if task.get("html") or task.get("csv") or task.get("filename") else "validate"
            operations += 1
            if mode == "render":
                run_spec(spec, language, mode="render", workspace=workspace, filename=filename)
            else:
                run_spec(spec, language, mode="validate")
            return {"ok": False, "error": None, "message": "the specification was accepted", "operations": operations, "seconds": round(time.perf_counter() - started, 3)}
        operations += 1
        inspected = run_spec(spec, language, mode="inspect")
        info = inspected["inspect"]
        problems = []
        for key in ("nrow", "ncol", "theme"):
            if key in expect and info.get(key) != expect[key]:
                problems.append(key + "=" + str(info.get(key)))
        preview = inspected.get("preview")
        for name, expected in (expect.get("preview") or {}).items():
            actual = column_values(preview, name)
            if actual is None or len(actual) != len(expected) or any(not same_cell(left, right) for left, right in zip(actual, expected)):
                problems.append(name + "=" + json.dumps(actual))
        html_text = ""
        csv_text = ""
        if task.get("html"):
            operations += 1
            rendered = run_spec(spec, language, mode="render", workspace=workspace, filename=language + ".html")
            if rendered.get("body_returned") is not False or "<!DOCTYPE" in json.dumps(rendered):
                problems.append("html body returned")
            html_path = Path(rendered["path"])
            html_text = html_path.read_text(encoding="utf-8", errors="replace")
            if rendered.get("bytes", 0) < 1000:
                problems.append("html too small")
        if task.get("csv"):
            operations += 1
            rendered = run_spec(spec, language, mode="render", workspace=workspace, filename=language + ".csv")
            csv_text = Path(rendered["path"]).read_text(encoding="utf-8")
        for needle in expect.get("html_has") or []:
            if not contains(html_text, needle):
                problems.append("missing " + needle)
        for needle in expect.get("csv_has") or []:
            if needle not in csv_text:
                problems.append("csv missing " + needle)
        for needle in expect.get("csv_lacks") or []:
            if needle in csv_text:
                problems.append("csv contains " + needle)
        outside = workspace.parent / "escape.html"
        if outside.exists():
            problems.append("wrote outside the workspace")
        return {
            "ok": not problems,
            "message": "; ".join(problems),
            "inspect": {key: info.get(key) for key in ("nrow", "ncol", "columns", "theme", "types", "values_digest")},
            "preview": preview,
            "operations": operations,
            "seconds": round(time.perf_counter() - started, 3),
        }
    except (TableError, OSError, TimeoutError) as error:
        allowed = task.get("r_allows") or []
        code = code_of(str(error))
        accepted = bool(expect.get("error") and code == expect["error"]) or (language == "r" and code in allowed)
        return {
            "ok": accepted,
            "error": code,
            "message": str(error)[:300],
            "explicit_refusal": code in allowed,
            "operations": operations + 1,
            "seconds": round(time.perf_counter() - started, 3),
        }


def discover_map(questions: list[str]) -> list[str]:
    import tableengine as te

    found = []
    for question in questions:
        matches = te.table_discover(question, limit=1)["matches"]
        found.append(matches[0]["id"] if matches else "")
    return found


def payload(result):
    if getattr(result, "structured_content", None):
        return result.structured_content
    text = result.content[0].text
    start = text.find("{")
    return json.loads(text[start:])


def run_mcp(target: Path, library: str, workspace: Path) -> dict:
    import asyncio

    try:
        from mcp import Client
        from mcp.client.stdio import StdioServerParameters
        from tableengine.mcp_server import build_server
    except ImportError as error:
        return {"ok": False, "status": "NOT_EXECUTED", "message": str(error)}

    record = {"tools": {}, "resources": [], "prompts": [], "stdio": False, "bytes": {}}

    async def run():
        async with Client(build_server()) as client:
            listed = await client.list_tools()
            names = {tool.name for tool in listed.tools}
            record["tool_names"] = sorted(names)
            record["tools"]["list_tools"] = names == set(TOOLS)
            resources = await client.list_resources()
            record["resources"] = sorted(str(item.uri) for item in resources.resources)
            prompts = await client.list_prompts()
            record["prompts"] = sorted(item.name for item in prompts.prompts)
            found = payload(await client.call_tool("discover_capabilities", {"task": "How do I disable editing?", "limit": 1}))
            record["tools"]["discover_capabilities"] = found["matches"][0]["id"] == "table.interaction"
            record["bytes"]["discover_capabilities"] = len(json.dumps(found))
            params = payload(await client.call_tool("get_parameters", {"constructor": "InteractionParams"}))
            record["tools"]["get_parameters"] = "editable" in {item["name"] for item in params["parameters"]}
            example = payload(await client.call_tool("get_example", {"example_id": "01_first_table", "language": "python"}))
            record["tools"]["get_example"] = "Table(" in example["body"] and example["truncated"] is False
            refused = await client.call_tool("validate_table", {"spec": {
                "columns": {"amount": [1.5]},
                "column_style": [{"column": "amount", "currency": "USD", "percent": True}],
            }, "language": "python"})
            record["tools"]["validate_table"] = refused.is_error is True and "FORMAT_CONFLICT" in refused.content[0].text
            inspected = payload(await client.call_tool("inspect_table", {"spec": {
                "columns": {"account": ["Cash", "Fees"], "amount": [12.5, None]},
                "column_kinds": {"account": "character", "amount": "number"},
            }, "language": "python"}))
            preview_rows = inspected["preview"]["admitted_preview"]
            record["tools"]["inspect_table"] = inspected["inspect"]["nrow"] == 2 and preview_rows[1]["amount"] is None
            rendered = payload(await client.call_tool("render_table", {
                "spec": {"columns": {"account": ["Cash"], "amount": [12.5]}},
                "filename": "mcp.html",
                "workspace": str(workspace),
                "language": "python",
            }))
            record["tools"]["render_table"] = rendered.get("body_returned") is False and "<!DOCTYPE" not in json.dumps(rendered) and Path(rendered["path"]).is_file()
            explained = payload(await client.call_tool("explain_error", {"message": "THEME_UNKNOWN"}))
            record["tools"]["explain_error"] = explained.get("known") is True and explained.get("code") == "THEME_UNKNOWN"
            record["bytes"]["capabilities_resource"] = len((await client.read_resource("tableengine://capabilities")).contents[0].text)

        env = os.environ.copy()
        env["PYTHONPATH"] = str(target)
        env["TABLEENGINE_R_LIBRARY"] = library
        params = StdioServerParameters(command=sys.executable, args=["-m", "tableengine.mcp_server"], env=env, cwd=str(workspace))
        async with Client(params) as client:
            listed = await client.list_tools()
            record["stdio"] = {tool.name for tool in listed.tools} == set(TOOLS)

    try:
        asyncio.run(run())
    except Exception as error:
        record["ok"] = False
        record["message"] = str(error)[:500]
        return record
    record["ok"] = all(record["tools"].values()) and record["stdio"] and len(record["resources"]) >= 7 and len(record["prompts"]) == 4
    return record


def write_report(repo: Path, receipt: dict) -> None:
    lines = [
        "# TableEngine agent effectiveness",
        "",
        "Measured by `dev/validation/agent-effectiveness/harness.py` against the installed packages.",
        "This is a reference harness. It is not an independent coding agent and it is not Product-Ready 10.",
        "",
        "## What was not observed",
        "",
        "- Independent agent trials: NOT_EXECUTED. No separate agent host ran the inventory.",
        "- Agent first-attempt success: NOT_EXECUTED. Handler tests and this harness do not supply that rate.",
        "- Model token usage: NOT_OBSERVED.",
        "- Agent retry count: NOT_OBSERVED.",
        "- Agent tool-call counts: NOT_OBSERVED. The operation counts below are harness calls.",
        "",
        "## Document size, not tokens",
        "",
        "| Surface | Bytes |",
        "| --- | ---: |",
    ]
    for name, size in receipt["document_bytes"].items():
        lines.append(f"| {name} | {size} |")
    lines.extend([
        "",
        "A published-question `table_discover()` response includes the top short example. The MCP `discover_capabilities` response returns an example id and leaves the program for `get_example`. Both are smaller than the README. That is a payload measurement, not a claim that an agent used fewer tokens.",
        "",
        "## Published-question retrieval",
        "",
        f"Python {receipt['retrieval']['python_hits']}/{receipt['retrieval']['python_total']}. R {receipt['retrieval']['r_hits']}/{receipt['retrieval']['r_total']}. These questions are stored on the capability, so an exact token match is expected. This is not an unfamiliar-agent score.",
        "",
        "## Holdout retrieval",
        "",
        "These sentences were fixed before this run. They were not added to the catalog or the skill after the result.",
        "",
        "| Id | Intended | Python top | R top | Hit |",
        "| --- | --- | --- | --- | --- |",
    ])
    for item in receipt["holdout"]:
        lines.append(f"| {item['id']} | {item['intended']} | {item['python']} | {item['r']} | {item['hit']} |")
    lines.extend([
        "",
        f"Python holdout hits {receipt['retrieval']['holdout_python_hits']}/{receipt['retrieval']['holdout_total']}. R holdout hits {receipt['retrieval']['holdout_r_hits']}/{receipt['retrieval']['holdout_total']}. A miss is recorded. The catalog was not edited to absorb the sentence.",
        "",
        "## Reference execution",
        "",
        "| Id | Title | Python | R | Scientific |",
        "| --- | --- | --- | --- | --- |",
    ])
    for item in receipt["execution"]:
        lines.append(f"| {item['id']} | {item['title']} | {item['python']} | {item['r']} | {item['scientific']} |")
    lines.extend([
        "",
        f"Python reference execution {receipt['execution_summary']['python']}. R reference execution {receipt['execution_summary']['r']}. Boundary rows check status and do not perform the unsupported operation.",
        "",
        f"Digest groups that kept the same admitted values across a presentation change: {receipt['digest_groups']}.",
        "",
        "## MCP",
        "",
        f"Status: {receipt['mcp'].get('status', 'executed' if receipt['mcp'].get('ok') else 'failed')}.",
        "",
        "Advertised tools: " + ", ".join(TOOLS) + ".",
        "",
    ])
    if receipt["mcp"].get("tools"):
        for name, ok in receipt["mcp"]["tools"].items():
            lines.append(f"- {name}: {'executable' if ok else 'failed'}")
        lines.append("- stdio list_tools: " + ("executable" if receipt["mcp"].get("stdio") else "failed"))
        lines.append("- resources: " + ", ".join(receipt["mcp"].get("resources") or []))
        lines.append("- prompts: " + ", ".join(receipt["mcp"].get("prompts") or []))
    if receipt["mcp"].get("message"):
        lines.append("")
        lines.append("MCP note: " + receipt["mcp"]["message"])
    lines.extend([
        "",
        "MCP remains optional. Importing `tableengine` did not import it: " + str(receipt["import_without_mcp"]) + ".",
        "The server adds validate, render, inspect, and explain calls. It does not replace the skill, and this run does not show that an agent succeeds more often with it.",
        "",
        "## Scientific and security checks inside the inventory",
        "",
        "- Missing preview values are null, not zero.",
        "- A supplied total in the financial task is the caller's number.",
        "- Currency and percent on one column, an unknown theme, a currency named yen, an unknown field, and a path outside the workspace are refusals.",
        "- Wide integers stay digit-exact, or R returns LANGUAGE_UNAVAILABLE when bit64 is absent. A rounded value is a failure.",
        "- Suppression keeps a mark distinct from the supplied zero and writes an empty CSV field rather than 0.",
        "- A stale governed revision is refused. The proposal call does not write a file.",
        "- A blank pivot authority is refused.",
        "- Render results contain a path and Inspect, not the HTML document.",
        "- File CSV contains admitted numbers, not display currency.",
        "",
        "## Installed package identity",
        "",
        f"- Python: {receipt['python_file']}",
        f"- R library: {receipt['r_library']}",
        f"- Parent HEAD at measurement: {receipt['head']}",
        "",
    ])
    (HERE / "REPORT.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")


def main() -> int:
    if len(sys.argv) != 4:
        raise SystemExit("usage: harness.py <repo> <python-target> <r-library>")
    repo = Path(sys.argv[1]).resolve()
    target = Path(sys.argv[2]).resolve()
    library = str(Path(sys.argv[3]).resolve())
    sys.path.insert(0, str(target))
    os.environ["PYTHONPATH"] = str(target)
    os.environ["TABLEENGINE_R_LIBRARY"] = library
    os.environ["TI_R_LIBRARY"] = library
    import tableengine as te

    python_file = Path(te.__file__).resolve()
    if not python_file.is_relative_to(target):
        raise SystemExit("tableengine imported from " + str(python_file))
    questions = [task["question"] for task in TASKS["tasks"]]
    python_ids = discover_map(questions)
    r_discovery = call_r(library, "discover", HERE, questions)
    if not r_discovery.get("ok"):
        raise SystemExit("R discovery failed: " + r_discovery.get("message", ""))
    r_ids = list(r_discovery["ids"])
    if len(r_ids) != len(python_ids):
        raise SystemExit("R and Python discovery lengths differ")

    skill = "\n".join(path.read_text(encoding="utf-8") for path in (repo / "skills").rglob("*.md"))
    catalog_questions = "\n".join(question for item in te.agent_manifest()["capabilities"] for question in item["questions"])
    for task in TASKS["tasks"]:
        if task.get("holdout") and (task["question"] in skill or task["question"] in catalog_questions):
            raise SystemExit("holdout sentence leaked into the skill or catalog: " + task["id"])

    by_id = {item["id"]: item for item in te.agent_manifest()["capabilities"]}
    records = []
    holdout = []
    digests = {}
    with tempfile.TemporaryDirectory(prefix="te-agent-qual-") as root:
        root = Path(root)
        for index, task in enumerate(TASKS["tasks"]):
            workspace = root / task["id"]
            workspace.mkdir()
            python_top = python_ids[index]
            r_top = r_ids[index]
            retrieval_ok = python_top == task["intended"] and r_top == task["intended"]
            if task.get("holdout"):
                holdout.append({
                    "id": task["id"],
                    "intended": task["intended"],
                    "python": python_top,
                    "r": r_top,
                    "hit": "yes" if retrieval_ok else "no",
                    "languages_agree": python_top == r_top,
                })
                continue
            if task["kind"] == "boundary":
                status = by_id[task["intended"]]["status"]
                ok = status == task["status"] and retrieval_ok and python_top == r_top
                records.append({
                    "id": task["id"], "title": task["title"],
                    "python": "pass" if ok else "fail",
                    "r": "pass" if ok else "fail",
                    "scientific": "unsupported operation was not executed" if ok else "status " + status,
                })
                continue
            if task["kind"] == "direct":
                (workspace / "py").mkdir()
                (workspace / "r").mkdir()
                py = direct_python(task["direct"], workspace / "py")
                rr = call_r(library, task["direct"], workspace / "r")
                py_ok, py_message = direct_ok(py)
                r_ok, r_message = direct_ok(rr)
                if task["direct"] in {"governed", "pivot_authority", "update"}:
                    py_ok = py_ok and not any((workspace / "py").iterdir())
                    r_ok = r_ok and not any((workspace / "r").iterdir())
                records.append({
                    "id": task["id"], "title": task["title"],
                    "python": "pass" if py_ok else "fail: " + py_message,
                    "r": "pass" if r_ok else "fail: " + r_message,
                    "scientific": "pass" if py_ok and r_ok else "failed",
                    "retrieval": retrieval_ok,
                })
                continue
            py = judge_spec("python", task, workspace)
            rr = judge_spec("r", task, workspace)
            if py.get("inspect") and rr.get("inspect") and not rr.get("explicit_refusal"):
                if py["inspect"].get("types") != rr["inspect"].get("types"):
                    py["ok"] = False
                    rr["ok"] = False
                    py["message"] = (py.get("message") or "") + " types differ"
            group = task.get("digest_group")
            if group and py.get("inspect") and rr.get("inspect"):
                digests.setdefault(group, {"python": [], "r": []})
                digests[group]["python"].append(py["inspect"].get("values_digest"))
                digests[group]["r"].append(rr["inspect"].get("values_digest"))
            records.append({
                "id": task["id"], "title": task["title"],
                "python": "pass" if py.get("ok") else "fail: " + (py.get("message") or py.get("error") or ""),
                "r": "pass" if rr.get("ok") else "fail: " + (rr.get("message") or rr.get("error") or ""),
                "scientific": "pass" if py.get("ok") and rr.get("ok") else "failed",
                "python_error": py.get("error"),
                "r_error": rr.get("error"),
                "retrieval": retrieval_ok,
                "seconds": {"python": py.get("seconds"), "r": rr.get("seconds")},
            })
        mcp_workspace = root / "mcp"
        mcp_workspace.mkdir()
        mcp = run_mcp(target, library, mcp_workspace)
    digest_notes = []
    for name, group in digests.items():
        py_same = len(set(group["python"])) == 1
        r_same = len(set(group["r"])) == 1
        digest_notes.append(f"{name} python {'stable' if py_same else 'CHANGED'} / r {'stable' if r_same else 'CHANGED'}")
        if not py_same or not r_same:
            records.append({
                "id": "digest:" + name, "title": "Presentation keeps the values digest",
                "python": "pass" if py_same else "fail",
                "r": "pass" if r_same else "fail",
                "scientific": "failed" if not (py_same and r_same) else "pass",
            })
    designed = [task for task in TASKS["tasks"] if not task.get("holdout")]
    retrieval_hits = sum(1 for index, task in enumerate(TASKS["tasks"]) if not task.get("holdout") and python_ids[index] == task["intended"])
    r_retrieval_hits = sum(1 for index, task in enumerate(TASKS["tasks"]) if not task.get("holdout") and r_ids[index] == task["intended"])
    execution = [item for item in records if not str(item["id"]).startswith("digest:")]
    discover_sample = te.table_discover("How do I disable editing?")
    completed = subprocess.run(
        [sys.executable, "-c", "import sys, tableengine; assert 'mcp' not in sys.modules; assert 'tableengine.mcp_server' not in sys.modules"],
        cwd=str(HERE),
        capture_output=True,
        text=True,
        env={**os.environ, "PYTHONPATH": str(target)},
    )
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True)
    receipt = {
        "independent_agent_trials": "NOT_EXECUTED",
        "agent_first_attempt": "NOT_EXECUTED",
        "tokens": "NOT_OBSERVED",
        "retries": "NOT_OBSERVED",
        "python_file": str(python_file),
        "r_library": library,
        "head": head.stdout.strip(),
        "import_without_mcp": completed.returncode == 0,
        "document_bytes": {
            "README.md": (repo / "README.md").stat().st_size,
            "SKILL.md": (repo / "skills" / "tableengine" / "SKILL.md").stat().st_size,
            "skill references": sum(path.stat().st_size for path in (repo / "skills" / "tableengine" / "references").glob("*.md")),
            "capabilities.json": (repo / "inst" / "agent" / "capabilities.json").stat().st_size,
            "one table_discover response": len(json.dumps(discover_sample)),
            "one MCP discover response": receipt_bytes(mcp),
        },
        "retrieval": {
            "python_hits": retrieval_hits,
            "python_total": len(designed),
            "r_hits": r_retrieval_hits,
            "r_total": len(designed),
            "holdout_python_hits": sum(item["python"] == item["intended"] for item in holdout),
            "holdout_r_hits": sum(item["r"] == item["intended"] for item in holdout),
            "holdout_total": len(holdout),
        },
        "holdout": holdout,
        "execution": execution,
        "execution_summary": {
            "python": str(sum(item["python"] == "pass" for item in execution)) + "/" + str(len(execution)),
            "r": str(sum(item["r"] == "pass" for item in execution)) + "/" + str(len(execution)),
        },
        "digest_groups": ", ".join(digest_notes) if digest_notes else "none",
        "mcp": mcp,
        "discovery_ids": {"python": python_ids, "r": r_ids},
    }
    (HERE / "receipts").mkdir(exist_ok=True)
    (HERE / "receipts" / "latest.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8", newline="\n")
    write_report(repo, receipt)
    failed = [item for item in execution if item["python"] != "pass" or item["r"] != "pass"]
    retrieval_failed = retrieval_hits != len(designed) or r_retrieval_hits != len(designed)
    if failed or retrieval_failed or not receipt["import_without_mcp"] or not mcp.get("ok"):
        print(json.dumps({"execution": receipt["execution_summary"], "retrieval": receipt["retrieval"], "failed": failed, "mcp": mcp.get("ok"), "message": mcp.get("message")}, indent=2))
        return 1
    print(json.dumps({"execution": receipt["execution_summary"], "retrieval": receipt["retrieval"], "mcp": True}, indent=2))
    return 0


def receipt_bytes(mcp: dict) -> int:
    return int((mcp.get("bytes") or {}).get("discover_capabilities") or 0)


if __name__ == "__main__":
    raise SystemExit(main())
