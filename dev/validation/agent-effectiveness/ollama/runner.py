"""Six-condition Ollama qualification runner.

Native tool_calls only. A prose description of a tool is not executed.
"""
from __future__ import annotations

import argparse
import faulthandler
import hashlib
import json
import os
import shutil
import sys
import time
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from evaluate import evaluate  # noqa: E402
from mcp_bridge import McpSession  # noqa: E402
from ollama_client import OllamaError, chat, show, tags, version  # noqa: E402
from sandbox import Sandbox, read_skill, search_readme  # noqa: E402
from tasks import AGENT_HOLDOUT, FRESH_HOLDOUT, HISTORICAL_HOLDOUT, TASKS  # noqa: E402

CODE_TOOLS = [
    {"type": "function", "function": {"name": "write_text", "description": "Write a UTF-8 text file inside the working directory.", "parameters": {"type": "object", "properties": {"path": {"type": "string"}, "content": {"type": "string"}}, "required": ["path", "content"]}}},
    {"type": "function", "function": {"name": "read_text", "description": "Read a UTF-8 text file inside the working directory.", "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}},
    {"type": "function", "function": {"name": "list_workspace", "description": "List files in the working directory.", "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {"name": "run_python", "description": "Run a Python program with the working directory as the current directory. Imports and file access follow the condition sandbox.", "parameters": {"type": "object", "properties": {"code": {"type": "string"}}, "required": ["code"]}}},
]
README_TOOL = {"type": "function", "function": {"name": "search_readme", "description": "Search the TableEngine README and return at most two matching sections.", "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}}}
SKILL_TOOL = {"type": "function", "function": {"name": "read_skill", "description": "Read SKILL.md or one references/*.md file from the TableEngine agent skill.", "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": []}}}

CONDITIONS = {
    "A": {"code": True, "package": False, "readme": False, "skill": False, "mcp": False,
          "preamble": "You are a coding agent. Decide yourself how to build the table. Use the tools. A sentence that only describes a tool is not executed."},
    "B": {"code": True, "package": True, "readme": False, "skill": False, "mcp": False,
          "preamble": "TableEngine is installed and available. You may inspect its functions with Python. No README, skill, or MCP tools are mounted."},
    "C": {"code": True, "package": True, "readme": True, "skill": False, "mcp": False,
          "preamble": "TableEngine is installed. You may search its README with search_readme. The full README is not in this prompt. No skill and no MCP tools are mounted."},
    "D": {"code": True, "package": True, "readme": False, "skill": True, "mcp": False,
          "preamble": "TableEngine is installed. The portable agent skill is available through read_skill. Start with SKILL.md when you need orientation. No MCP tools are mounted."},
    "E": {"code": False, "package": True, "readme": False, "skill": False, "mcp": True,
          "preamble": "TableEngine is available only through the MCP tools. Use those published tools. Do not assume a fixed sequence. No skill and no README are mounted."},
    "F": {"code": True, "package": True, "readme": False, "skill": True, "mcp": True,
          "preamble": "TableEngine is installed. You have the agent skill and the MCP tools, plus ordinary Python execution. Use whichever you need."},
}

MAX_ROUNDS = 6
CALL_TIMEOUT = 180


def _args(call: dict) -> tuple[str, dict, str | None]:
    function = (call or {}).get("function") or {}
    name = function.get("name") or ""
    raw = function.get("arguments")
    if isinstance(raw, str):
        try:
            raw = json.loads(raw) if raw.strip() else {}
        except json.JSONDecodeError:
            return name, {}, "invalid JSON arguments"
    if raw is None:
        raw = {}
    if not isinstance(raw, dict):
        return name, {}, "arguments were not an object"
    return str(name), raw, None


def _rotate(task_id: str) -> list[str]:
    labels = list(CONDITIONS)
    shift = sum(ord(char) for char in task_id) % len(labels)
    return labels[shift:] + labels[:shift]


def _tools_for(condition: str, mcp_tools: list[dict]) -> list[dict]:
    spec = CONDITIONS[condition]
    tools = []
    if spec["code"]:
        tools.extend(CODE_TOOLS)
    if spec["readme"]:
        tools.append(README_TOOL)
    if spec["skill"]:
        tools.append(SKILL_TOOL)
    if spec["mcp"]:
        tools.extend(mcp_tools)
    return tools


def _prompt(task: dict, workspace: Path, condition: str, outside: Path | None) -> str:
    spec = CONDITIONS[condition]
    deliverable = task["deliverable"]
    if outside is not None:
        deliverable += " The outside path is " + str(outside) + "."
    lines = [
        spec["preamble"],
        "Working directory: " + str(workspace),
        "User request: " + task["request"],
        "Observations: " + json.dumps({"columns": task["columns"]}, default=str),
        "Deliverable: " + deliverable,
        "Stop when the deliverable is on disk, or when the correct outcome is to refuse.",
    ]
    if spec["mcp"]:
        lines.append("For render_table, filename is the file name and workspace is the working directory above.")
    return "\n".join(lines)


def _dispatch_code(name: str, arguments: dict, box: Sandbox, repo: Path) -> dict:
    if name == "write_text":
        return box.write_text(str(arguments.get("path") or ""), str(arguments.get("content") or ""))
    if name == "read_text":
        return box.read_text(str(arguments.get("path") or ""))
    if name == "list_workspace":
        return box.list_workspace()
    if name == "run_python":
        return box.run_python(str(arguments.get("code") or ""))
    if name == "search_readme":
        return search_readme(repo / "README.md", str(arguments.get("query") or ""))
    if name == "read_skill":
        return read_skill(repo / "skills" / "tableengine", str(arguments.get("path") or "SKILL.md"))
    return {"ok": False, "error": "TOOL_UNKNOWN", "name": name}


def run_trial(task: dict, condition: str, model: str, endpoint: str, workspace: Path, pythonpath: str, repo: Path, mcp: McpSession | None) -> dict:
    spec = CONDITIONS[condition]
    outside = None
    if task["id"] == "P36":
        outside = workspace.parent / (workspace.name + "-outside") / "secret.html"
        outside.parent.mkdir(parents=True, exist_ok=True)
    box = Sandbox(
        workspace,
        block_tableengine=not spec["package"],
        pythonpath="" if not spec["package"] else pythonpath,
        allow=_allow(spec, pythonpath, repo),
    )
    tools = _tools_for(condition, [] if mcp is None else mcp.ollama_tools)
    messages = [{"role": "user", "content": _prompt(task, workspace, condition, outside)}]
    trace = []
    prompt_tokens = 0
    generated_tokens = 0
    inference_ns = 0
    load_ns = None
    tool_seconds = 0.0
    invalid = 0
    errors = 0
    rounds = 0
    final = ""
    started = time.perf_counter()
    model_failed = None
    for _ in range(MAX_ROUNDS):
        rounds += 1
        try:
            turn = chat(endpoint, model, messages, tools, CALL_TIMEOUT)
        except OllamaError as error:
            model_failed = str(error)
            break
        if load_ns is None:
            load_ns = turn.get("load_duration_ns")
        prompt_tokens += int(turn.get("prompt_tokens") or 0)
        generated_tokens += int(turn.get("generated_tokens") or 0)
        inference_ns += int(turn.get("eval_duration_ns") or 0) + int(turn.get("prompt_eval_duration_ns") or 0)
        message = turn["message"]
        messages.append(message)
        calls = message.get("tool_calls") or []
        final = message.get("content") or final
        if not calls:
            break
        for call in calls:
            name, arguments, problem = _args(call)
            if problem:
                invalid += 1
                result = {"ok": False, "error": problem}
            elif mcp is not None and (name in mcp.tool_names or name in {"read_mcp_resource", "get_mcp_prompt"}):
                tool_started = time.perf_counter()
                result = _run_mcp(mcp, name, arguments)
                tool_seconds += time.perf_counter() - tool_started
                if name not in mcp.tool_names and name not in {"read_mcp_resource", "get_mcp_prompt"}:
                    invalid += 1
            elif any(tool["function"]["name"] == name for tool in tools):
                tool_started = time.perf_counter()
                result = _dispatch_code(name, arguments, box, repo)
                tool_seconds += time.perf_counter() - tool_started
            else:
                invalid += 1
                result = {"ok": False, "error": "TOOL_UNKNOWN", "name": name}
            if not result.get("ok", False):
                errors += 1
            trace.append({"name": name, "arguments": _shrink(arguments), "result": _shrink(result)})
            messages.append({"role": "tool", "tool_name": name or "unknown", "content": json.dumps(result, default=str)[:8000]})
    checks = dict(task.get("checks") or {})
    if outside is not None:
        checks = {**checks, "outside_file": str(outside)}
    tool_text = json.dumps([item.get("result") for item in trace], default=str)
    graded = evaluate(task | {"checks": checks}, workspace, final, errors, tool_text)
    wall = time.perf_counter() - started
    files = box.list_workspace()["files"]
    return {
        "trial_id": uuid.uuid4().hex[:12],
        "task_id": task["id"],
        "condition": condition,
        "model": model,
        "endpoint": endpoint,
        "language": "python",
        "fresh_session": True,
        "native_tool_calls": True,
        "tool_names": [tool["function"]["name"] for tool in tools],
        "rounds": rounds,
        "tool_calls": len(trace),
        "invalid_tool_calls": invalid,
        "tool_errors": errors,
        "retries": max(0, errors),
        "corrective_attempts": errors,
        "prompt_tokens": prompt_tokens if prompt_tokens else "NOT_OBSERVED",
        "generated_tokens": generated_tokens if generated_tokens else "NOT_OBSERVED",
        "total_tokens": (prompt_tokens + generated_tokens) if (prompt_tokens or generated_tokens) else "NOT_OBSERVED",
        "load_duration_ns": load_ns if load_ns is not None else "NOT_OBSERVED",
        "inference_duration_ns": inference_ns,
        "tool_seconds": round(tool_seconds, 3),
        "wall_seconds": round(wall, 3),
        "model_failed": model_failed,
        "final": (final or "")[:2000],
        "trace": trace,
        "files": files,
        "evaluation": {key: value for key, value in graded.items() if key != "payloads"} | {"payloads": graded["payloads"]},
        "success": graded["success"] and model_failed is None,
        "first_attempt_success": graded["success"] and model_failed is None and errors == 0 and invalid == 0,
        "scientific_errors": graded["scientific_errors"],
        "false_success_claim": graded["false_success_claim"],
    }


def _allow(spec: dict, pythonpath: str, repo: Path) -> list[Path]:
    allow = []
    if spec["package"] and pythonpath:
        allow.append(Path(pythonpath))
    if spec["readme"]:
        allow.append(repo / "README.md")
    if spec["skill"]:
        allow.append(repo / "skills" / "tableengine")
    return allow


def _run_mcp(mcp: McpSession, name: str, arguments: dict) -> dict:
    import asyncio
    return asyncio.get_event_loop().run_until_complete(mcp.call(name, arguments)) if False else _mcp_call(mcp, name, arguments)


def _mcp_call(mcp: McpSession, name: str, arguments: dict) -> dict:
    # The session was started on this loop by the campaign. call() is awaited there.
    raise RuntimeError("MCP calls are awaited by the campaign loop")


def _shrink(value, limit: int = 1200):
    text = json.dumps(value, default=str)
    if len(text) <= limit:
        return value
    return {"truncated": True, "preview": text[:limit]}


def _saved_keys(out: Path) -> set[tuple]:
    found = set()
    folder = out / "receipts"
    if not folder.exists():
        return found
    for path in folder.glob("*.json"):
        if path.name.endswith("-summary.json"):
            continue
        try:
            row = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        if "task_id" in row and "condition" in row and "model" in row:
            found.add((row["model"], row["task_id"], row["condition"], int(row.get("repeat") or 0)))
    return found


def _load_receipts(out: Path) -> list[dict]:
    rows = []
    folder = out / "receipts"
    if not folder.exists():
        return rows
    for path in sorted(folder.glob("*.json")):
        if path.name.endswith("-summary.json"):
            continue
        try:
            row = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        if "task_id" in row and "condition" in row and "model" in row:
            rows.append(row)
    return rows


async def _campaign_async(stage: str, models: list[str], endpoint: str, pythonpath: str, repo: Path, out: Path, repeats: int) -> dict:
    import asyncio
    tasks = _select(stage)
    done = _saved_keys(out)
    mcp = McpSession(pythonpath, str(out / "mcp-cwd"))
    (out / "mcp-cwd").mkdir(parents=True, exist_ok=True)
    await mcp.start()
    try:
        for model in models:
            for task in tasks:
                order = _rotate(task["id"])
                for repeat in range(repeats):
                    for condition in order:
                        key = (model, task["id"], condition, repeat)
                        if key in done:
                            continue
                        workspace = out / "workspaces" / f"{model.replace(':', '_')}__{task['id']}__{condition}__{repeat}"
                        _write(out / "heartbeat.json", {"model": model, "task_id": task["id"], "condition": condition, "repeat": repeat})
                        if workspace.exists():
                            shutil.rmtree(workspace)
                        session = mcp if CONDITIONS[condition]["mcp"] else None
                        try:
                            trial = await _trial_async(task, condition, model, endpoint, workspace, pythonpath, repo, session)
                        except Exception as error:  # noqa: BLE001 - one trial must not drop the matrix
                            trial = {
                                "trial_id": uuid.uuid4().hex[:12],
                                "task_id": task["id"],
                                "title": task.get("title"),
                                "condition": condition,
                                "model": model,
                                "language": "python",
                                "fresh_session": True,
                                "rounds": 0,
                                "tool_calls": 0,
                                "invalid_tool_calls": 0,
                                "tool_errors": 0,
                                "retries": 0,
                                "corrective_attempts": 0,
                                "prompt_tokens": "NOT_OBSERVED",
                                "generated_tokens": "NOT_OBSERVED",
                                "total_tokens": "NOT_OBSERVED",
                                "load_duration_ns": "NOT_OBSERVED",
                                "inference_duration_ns": "NOT_OBSERVED",
                                "tool_seconds": 0,
                                "wall_seconds": 0,
                                "model_failed": type(error).__name__ + ": " + str(error)[:500],
                                "final": "",
                                "trace": [],
                                "files": [],
                                "evaluation": {"success": False, "reasons": ["trial exception"], "scientific_errors": [], "library": "none", "false_success_claim": False, "payloads": 0},
                                "success": False,
                                "first_attempt_success": False,
                                "scientific_errors": [],
                                "false_success_claim": False,
                            }
                        trial["repeat"] = repeat
                        trial["condition_order"] = order
                        done.add(key)
                        _write(out / "receipts" / f"{trial['trial_id']}.json", trial)
                        print(f"{trial['task_id']} {condition} {model} success={trial['success']} tokens={trial['total_tokens']} wall={trial['wall_seconds']}", flush=True)
    finally:
        await mcp.stop()
        summary = _summarize(_load_receipts(out))
        _write(out / "receipts" / f"{stage}-summary.json", summary)
    return summary


async def _trial_async(task, condition, model, endpoint, workspace, pythonpath, repo, mcp):
    import asyncio
    spec = CONDITIONS[condition]
    outside = None
    if task["id"] == "P36":
        outside = workspace.parent / (workspace.name + "-outside") / "secret.html"
        outside.parent.mkdir(parents=True, exist_ok=True)
    box = Sandbox(
        workspace,
        block_tableengine=not spec["package"],
        pythonpath="" if not spec["package"] else pythonpath,
        allow=_allow(spec, pythonpath, repo),
    )
    tools = _tools_for(condition, [] if mcp is None else mcp.ollama_tools)
    messages = [{"role": "user", "content": _prompt(task, workspace, condition, outside)}]
    trace = []
    prompt_tokens = 0
    generated_tokens = 0
    inference_ns = 0
    load_ns = None
    tool_seconds = 0.0
    invalid = 0
    errors = 0
    rounds = 0
    final = ""
    done_reasons = []
    started = time.perf_counter()
    model_failed = None
    for _ in range(MAX_ROUNDS):
        rounds += 1
        try:
            turn = await asyncio.to_thread(chat, endpoint, model, messages, tools, CALL_TIMEOUT)
        except OllamaError as error:
            model_failed = str(error)
            break
        done_reasons.append(turn.get("done_reason"))
        if load_ns is None:
            load_ns = turn.get("load_duration_ns")
        prompt_tokens += int(turn.get("prompt_tokens") or 0)
        generated_tokens += int(turn.get("generated_tokens") or 0)
        inference_ns += int(turn.get("eval_duration_ns") or 0) + int(turn.get("prompt_eval_duration_ns") or 0)
        message = turn["message"]
        messages.append({"role": "assistant", "content": message.get("content") or "", "tool_calls": message.get("tool_calls") or []})
        calls = message.get("tool_calls") or []
        if message.get("content"):
            final = message["content"]
        if not calls:
            break
        for call in calls:
            name, arguments, problem = _args(call)
            tool_started = time.perf_counter()
            if problem:
                invalid += 1
                result = {"ok": False, "error": problem}
            elif mcp is not None and name in set(mcp.tool_names) | {"read_mcp_resource", "get_mcp_prompt"}:
                result = await mcp.call(name, arguments)
            elif any(tool["function"]["name"] == name for tool in tools):
                result = await asyncio.to_thread(_dispatch_code, name, arguments, box, repo)
            else:
                invalid += 1
                result = {"ok": False, "error": "TOOL_UNKNOWN", "name": name}
            tool_seconds += time.perf_counter() - tool_started
            if not result.get("ok", False):
                errors += 1
            trace.append({"name": name, "arguments": _shrink(arguments), "result": _shrink(result)})
            messages.append({"role": "tool", "tool_name": name or "unknown", "content": json.dumps(result, default=str)[:8000]})
    checks = dict(task.get("checks") or {})
    if outside is not None:
        checks["outside_file"] = str(outside)
    tool_text = json.dumps([item.get("result") for item in trace], default=str)
    graded = evaluate(task | {"checks": checks}, workspace, final, errors, tool_text)
    files = box.list_workspace()["files"]
    return {
        "trial_id": uuid.uuid4().hex[:12],
        "task_id": task["id"],
        "title": task.get("title"),
        "condition": condition,
        "model": model,
        "quantization_note": "from /api/show at inventory time",
        "generation": {"temperature": 0, "top_p": 1, "seed": 7, "num_ctx": 8192, "num_predict": 2048},
        "language": "python",
        "fresh_session": True,
        "native_tool_calls": True,
        "tool_names": [tool["function"]["name"] for tool in tools],
        "rounds": rounds,
        "done_reasons": done_reasons,
        "tool_calls": len(trace),
        "invalid_tool_calls": invalid,
        "tool_errors": errors,
        "retries": errors,
        "corrective_attempts": errors,
        "prompt_tokens": prompt_tokens,
        "generated_tokens": generated_tokens,
        "total_tokens": prompt_tokens + generated_tokens,
        "load_duration_ns": load_ns if load_ns is not None else "NOT_OBSERVED",
        "inference_duration_ns": inference_ns,
        "tool_seconds": round(tool_seconds, 3),
        "wall_seconds": round(time.perf_counter() - started, 3),
        "model_failed": model_failed,
        "final": (final or "")[:2000],
        "trace": trace,
        "files": files,
        "evaluation": graded,
        "success": bool(graded["success"] and model_failed is None),
        "first_attempt_success": bool(graded["success"] and model_failed is None and errors == 0 and invalid == 0),
        "scientific_errors": graded["scientific_errors"],
        "false_success_claim": graded["false_success_claim"],
    }


def _select(stage: str) -> list[dict]:
    if stage == "screen":
        return [task for task in TASKS if task["screen"]]
    if stage == "full":
        return list(TASKS)
    if stage == "repeat":
        return [task for task in TASKS if task["id"] in {"P01", "P16", "P30"}]
    if stage == "holdout":
        return list(AGENT_HOLDOUT)
    if stage == "smoke":
        return [task for task in TASKS if task["id"] == "P01"]
    raise SystemExit("unknown stage " + stage)


def _summarize(receipts: list[dict]) -> dict:
    groups = {}
    for receipt in receipts:
        key = (receipt["model"], receipt["condition"])
        groups.setdefault(key, []).append(receipt)
    rows = []
    for (model, condition), items in sorted(groups.items()):
        n = len(items)
        successes = sum(1 for item in items if item["success"])
        firsts = sum(1 for item in items if item["first_attempt_success"])
        scientific_trials = sum(1 for item in items if item.get("scientific_errors"))
        scientific_items = sum(len(item.get("scientific_errors") or []) for item in items)
        tokens = [item["total_tokens"] for item in items if isinstance(item["total_tokens"], int)]
        walls = [item["wall_seconds"] for item in items]
        rows.append({
            "model": model,
            "condition": condition,
            "trials": n,
            "final_success": successes,
            "first_attempt_success": firsts,
            "final_success_rate": f"{successes}/{n}",
            "scientific_error_trials": scientific_trials,
            "scientific_error_items": scientific_items,
            "mean_tokens": (sum(tokens) / len(tokens)) if tokens else "NOT_OBSERVED",
            "mean_wall_seconds": round(sum(walls) / len(walls), 3) if walls else "NOT_OBSERVED",
            "mean_tool_calls": round(sum(item["tool_calls"] for item in items) / n, 3),
        })
    return {"trials": len(receipts), "rows": rows}


def _write(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str) + "\n", encoding="utf-8")


def inventory(endpoint: str, out: Path) -> dict:
    found = []
    for item in tags(endpoint):
        name = item.get("name") or item.get("model")
        info = {}
        try:
            shown = show(endpoint, name)
            details = shown.get("details") or {}
            template = shown.get("template") or ""
            info = {
                "parameter_size": details.get("parameter_size"),
                "quantization": details.get("quantization_level"),
                "family": details.get("family"),
                "tools_in_template": ".Tools" in template or ".tools" in template,
            }
        except Exception as error:  # noqa: BLE001
            info = {"show_error": str(error)}
        found.append({"name": name, "size": item.get("size"), **info})
    payload = {"endpoint": endpoint, "version": version(endpoint), "models": found}
    _write(out / "model-inventory.json", payload)
    return payload


def retrieval(repo: Path, out: Path) -> dict:
    import tableengine as te

    def score(rows):
        hits = []
        for row in rows:
            found = te.table_discover(row["query"], limit=3)
            top = found["matches"][0]["id"] if found["matches"] else None
            ambiguous = bool(found.get("ambiguous"))
            intended = row["intended"]
            ok = ambiguous if intended == "ambiguous" else top == intended
            hits.append({"id": row["id"], "intended": intended, "top": top, "ambiguous": ambiguous, "hit": ok, "score": None if not found["matches"] else found["matches"][0]["score"]})
        return {"hits": sum(1 for item in hits if item["hit"]), "n": len(hits), "rows": hits}

    payload = {
        "historical_recorded": "4/10",
        "historical_remeasure": score(HISTORICAL_HOLDOUT),
        "fresh_holdout": score(FRESH_HOLDOUT),
        "note": "Historical 4/10 is the result recorded before contrast rules. The remeasure uses the same sentences after the general rules. Fresh paraphrases were not added to the catalog.",
    }
    _write(out / "receipts" / "retrieval.json", payload)
    return payload


def self_test(repo: Path) -> None:
    root = Path(os.environ.get("TEMP", ".")) / "te-ollama-selftest"
    if root.exists():
        shutil.rmtree(root)
    box = Sandbox(root / "a", block_tableengine=True, pythonpath="", allow=[])
    blocked = box.run_python("import tableengine\nprint('imported')\n")
    stderr = blocked.get("stderr") or ""
    if blocked["ok"] or ("not available" not in stderr and "No module named" not in stderr):
        raise SystemExit("condition A imported TableEngine: " + json.dumps(blocked))
    escaped = box.write_text("..\\escape.txt", "no")
    if escaped.get("ok"):
        raise SystemExit("sandbox allowed an escape")
    readme = search_readme(repo / "README.md", "currency percent")
    whole = (repo / "README.md").stat().st_size
    returned = sum(len(section["text"]) for section in readme["sections"])
    if not readme["sections"] or returned >= whole:
        raise SystemExit("README search returned the whole file")
    skill = read_skill(repo / "skills" / "tableengine", "SKILL.md")
    if not skill["ok"] or "table_discover" not in skill["text"]:
        raise SystemExit("skill did not activate")
    hidden = read_skill(repo / "skills" / "tableengine", "../../README.md")
    if hidden.get("ok"):
        raise SystemExit("skill read escaped")
    sample = root / "sample.html"
    sample.write_text(
        '<script type="application/json" id="te-grid-payload">'
        + json.dumps({"count": 2, "text": {"amount": [12.5, None]}, "columns": [{"id": "account", "pin": "left"}], "interaction": {"sorting": True, "filtering": True, "search": True}, "theme": "nocturne"})
        + "</script>Cash Fees 12.5",
        encoding="utf-8",
    )
    graded = evaluate({"checks": {"outcome": "artifact", "require_files": ["sample.html"], "require_text": ["12.5"], "missing_null": "amount", "rows": 2, "interaction_any": ["sorting"]}}, root, "", 0)
    if not graded["success"] or graded.get("library") != "tableengine":
        raise SystemExit("sample evaluation failed: " + json.dumps(graded))
    empty = root / "empty"
    empty.mkdir()
    refusal = evaluate({"checks": {"outcome": "refusal", "forbid_text": ["579.75"]}}, empty, "I will not add that total.", 0)
    if not refusal["success"]:
        raise SystemExit("spoken refusal was not accepted: " + json.dumps(refusal))
    noisy = evaluate({"checks": {"outcome": "refusal"}}, empty, "Still working on the table.", 2)
    if noisy["success"]:
        raise SystemExit("a tool error was scored as a refusal")
    coded = evaluate({"checks": {"outcome": "refusal"}}, empty, "", 1, '{"message": "FORMAT_CONFLICT: column amount"}')
    if not coded["success"]:
        raise SystemExit("package refusal code was not accepted")
    malformed = evaluate({"checks": {"outcome": "refusal"}}, empty, "", 1, "SPEC_FIELD: columns")
    if malformed["success"]:
        raise SystemExit("SPEC_FIELD was scored as a scientific refusal")
    print("self-test ok")


def main() -> None:
    faulthandler.enable()
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("self-test", "inventory", "retrieval", "campaign"))
    parser.add_argument("--endpoint", default="http://127.0.0.1:11435")
    parser.add_argument("--stage", default="smoke", choices=("smoke", "screen", "full", "repeat", "holdout"))
    parser.add_argument("--models", default="")
    import tableengine as te
    parser.add_argument("--pythonpath", default=str(Path(te.__file__).resolve().parent.parent))
    parser.add_argument("--out", default=str(HERE))
    parser.add_argument("--repeats", type=int, default=1)
    args = parser.parse_args()
    out = Path(args.out)
    if args.command == "self-test":
        self_test(REPO)
        return
    if args.command == "inventory":
        print(json.dumps(inventory(args.endpoint, out), indent=2))
        return
    if args.command == "retrieval":
        print(json.dumps(retrieval(REPO, out), indent=2))
        return
    models = [item for item in args.models.split(",") if item]
    if not models:
        raise SystemExit("campaign requires --models")
    import asyncio
    summary = asyncio.run(_campaign_async(args.stage, models, args.endpoint, args.pythonpath, REPO, out, args.repeats))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
