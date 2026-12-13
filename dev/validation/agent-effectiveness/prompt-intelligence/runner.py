"""Local prompt-efficiency trials.

Tokens are Ollama prompt_eval_count and eval_count. They are measured.
This runner does not call a frontier API. Results are local-model results.

    python dev/validation/agent-effectiveness/prompt-intelligence/runner.py selftest
    python dev/validation/agent-effectiveness/prompt-intelligence/runner.py campaign --stage pilot
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE))

import verify
from prompts import SYSTEM, cookbook, allowed_docs, freeze, prompt_sha, user_message, write_cookbook
from tasks import PILOT_IDS, STRATEGIES, TASKS, by_id
from tableengine.agent.runner import run_spec
from tableengine.agent.search import examples, explain_agent_error, parameters
from tableengine.core import TableError
import tableengine as te

OUT = HERE
RECEIPTS = OUT / "receipts"
PROMPTS = OUT / "prompts"
REPORT = OUT / "PROMPT-EFFICIENCY-REPORT.md"
ENDPOINT = os.environ.get("TE_OLLAMA", "http://127.0.0.1:11435")
MODEL = os.environ.get("TE_MODEL", "qwen2.5:14b")
NUM_CTX = 32768
SEED = int(os.environ.get("TE_SEED", "7"))
OPTIONS = {"temperature": 0, "top_p": 1, "seed": SEED, "num_ctx": NUM_CTX, "num_predict": 2048}
MAX_ROUNDS = 5
CALL_TIMEOUT = 180
TOOL_CAP = 12000

RUN_TOOL = {
    "type": "function",
    "function": {
        "name": "run_python",
        "description": "Run a Python program in the workspace. tableengine is importable. The program's files stay in the workspace.",
        "parameters": {"type": "object", "properties": {"code": {"type": "string"}}, "required": ["code"]},
    },
}
READ_TOOL = {
    "type": "function",
    "function": {
        "name": "read_file",
        "description": "Read one documentation file named by the prompt. Other paths are refused.",
        "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]},
    },
}


class OllamaError(RuntimeError):
    pass


def _chat(model: str, messages: list[dict], tools: list[dict]) -> dict:
    payload = {"model": model, "messages": messages, "stream": False, "options": OPTIONS, "tools": tools}
    request = urllib.request.Request(
        ENDPOINT.rstrip("/") + "/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    started = time.perf_counter()
    try:
        with urllib.request.urlopen(request, timeout=CALL_TIMEOUT) as response:
            body = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")[:500]
        raise OllamaError(f"HTTP {error.code}: {detail}") from error
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as error:
        raise OllamaError(type(error).__name__ + ": " + str(error)[:500]) from error
    message = body.get("message") or {}
    calls = message.get("tool_calls") or []
    if not isinstance(calls, list):
        calls = []
    return {
        "message": {"role": "assistant", "content": message.get("content") or "", "tool_calls": calls},
        "done_reason": body.get("done_reason"),
        "prompt_tokens": body.get("prompt_eval_count"),
        "generated_tokens": body.get("eval_count"),
        "wall_seconds": time.perf_counter() - started,
    }


def _args(call: dict) -> tuple[str, dict, str | None]:
    function = (call or {}).get("function") or {}
    name = str(function.get("name") or "")
    raw = function.get("arguments")
    if isinstance(raw, str):
        try:
            raw = json.loads(raw) if raw.strip() else {}
        except json.JSONDecodeError:
            return name, {}, "invalid JSON arguments"
    if not isinstance(raw, dict):
        return name, {}, "arguments were not an object"
    return name, raw, None


def _mcp_tools() -> list[dict]:
    import importlib.util
    spec = importlib.util.spec_from_file_location("render_agent_guide", ROOT / "dev" / "tools" / "render_agent_guide.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    tools = []
    for item in module._mcp_items():
        if item["kind"] != "tool":
            continue
        properties = {}
        required = []
        for arg in item["args"]:
            kind = "object" if arg["name"] == "spec" else "integer" if arg["name"] == "limit" else "boolean" if arg["name"] == "overwrite" else "string"
            properties[arg["name"]] = {"type": kind}
            if arg["required"]:
                required.append(arg["name"])
        tools.append({
            "type": "function",
            "function": {
                "name": item["name"],
                "description": item["doc"],
                "parameters": {"type": "object", "properties": properties, "required": required},
            },
        })
    return tools


def _spec(value):
    if isinstance(value, str):
        parsed = json.loads(value)
        if not isinstance(parsed, dict):
            raise TableError("SPEC_FIELD: specification")
        return parsed
    if not isinstance(value, dict):
        raise TableError("SPEC_FIELD: specification")
    return value


def _mcp(name: str, arguments: dict, workspace: Path) -> dict:
    try:
        if name == "discover_capabilities":
            found = te.table_discover(str(arguments.get("task") or ""), limit=int(arguments.get("limit") or 5))
            return {"ok": True, "query": found["query"], "matches": found["matches"], "example_id": None if not found["example"] else found["example"]["id"]}
        if name == "get_parameters":
            constructor = str(arguments.get("constructor") or "")
            found = parameters()["constructors"]
            if constructor not in found:
                raise TableError("SPEC_FIELD: " + constructor)
            return {"ok": True, "constructor": constructor, **found[constructor]}
        if name == "get_example":
            language = arguments.get("language") or "python"
            example_id = str(arguments.get("example_id") or "")
            if language not in {"python", "r"}:
                raise TableError("SPEC_FIELD: language")
            found = examples()["examples"]
            if example_id not in found:
                raise TableError("EXAMPLE_UNKNOWN: " + example_id)
            body = found[example_id][language]
            return {"ok": True, "id": example_id, "language": language, "body": body[:12000], "truncated": len(body) > 12000}
        if name in {"validate_table", "inspect_table", "render_table"}:
            spec = _spec(arguments.get("spec"))
            if len(json.dumps(spec)) > 256000:
                raise TableError("SPEC_BOUND: specification")
            language = arguments.get("language") or "python"
            if name == "validate_table":
                return {"ok": True, **run_spec(spec, language, mode="validate")}
            if name == "inspect_table":
                return {"ok": True, **run_spec(spec, language, mode="inspect")}
            filename = str(arguments.get("filename") or "")
            requested = Path(str(arguments.get("workspace") or "")).resolve()
            if requested != workspace.resolve():
                raise TableError("PATH_REFUSED")
            result = run_spec(
                spec, language, mode="render", workspace=workspace, filename=filename,
                overwrite=bool(arguments.get("overwrite") or False),
            )
            return {"ok": True, **result}
        if name == "explain_error":
            return {"ok": True, **explain_agent_error(str(arguments.get("message") or ""))}
        raise TableError("TOOL_UNKNOWN: " + name)
    except (TableError, OSError, TimeoutError, json.JSONDecodeError) as error:
        return {"ok": False, "message": str(error), "guidance": explain_agent_error(str(error))}


def _read(path_text: str, strategy: str) -> dict:
    allowed = {(ROOT / relative).resolve() for relative in allowed_docs(strategy)}
    requested = Path(path_text)
    requested = requested.resolve() if requested.is_absolute() else (ROOT / requested).resolve()
    if requested not in allowed:
        return {"ok": False, "error": "That path is outside this prompt's documentation list."}
    text = requested.read_text(encoding="utf-8").replace("\r\n", "\n")
    return {"ok": True, "path": str(requested.relative_to(ROOT)).replace("\\", "/"), "characters": len(text), "text": text[:TOOL_CAP], "truncated": len(text) > TOOL_CAP}


def _tools_for(strategy: str) -> list[dict]:
    if strategy == "F":
        return _mcp_tools()
    tools = [RUN_TOOL]
    if strategy in {"B", "C"}:
        tools.append(READ_TOOL)
    return tools


def _git() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    except (subprocess.CalledProcessError, OSError):
        return "NOT_OBSERVED"


def _version() -> str:
    try:
        with urllib.request.urlopen(ENDPOINT.rstrip("/") + "/api/version", timeout=10) as response:
            return json.loads(response.read().decode("utf-8")).get("version", "")
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError):
        return "NOT_OBSERVED"


def _retrieval(turns: list[dict]):
    if not turns or any(not isinstance(turn.get("prompt_tokens"), int) or not isinstance(turn.get("generated_tokens"), int) for turn in turns):
        return "NOT_OBSERVED"
    added = []
    for index in range(1, len(turns)):
        delta = turns[index]["prompt_tokens"] - turns[index - 1]["prompt_tokens"] - turns[index - 1]["generated_tokens"]
        if delta < 0:
            return "NOT_SEPARATED"
        added.append(delta)
    return sum(added)


def _trial(task: dict, strategy: str, model: str, workspace: Path, repeat: int) -> dict:
    workspace.mkdir(parents=True, exist_ok=True)
    tools = _tools_for(strategy)
    message = user_message(strategy, task, workspace=workspace)
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": message},
    ]
    turns = []
    trace = []
    calls = []
    evidence = []
    invalid = 0
    tool_errors = 0
    prose_tool = 0
    code = ""
    started = time.perf_counter()
    model_failed = None
    try:
        for _round in range(MAX_ROUNDS):
            turn = _chat(model, messages, tools)
            turns.append(turn)
            messages.append(turn["message"])
            native = turn["message"]["tool_calls"]
            if not native:
                if "run_python" in (turn["message"]["content"] or "") and '"name"' in (turn["message"]["content"] or ""):
                    prose_tool += 1
                break
            for call in native:
                name, arguments, problem = _args(call)
                trace.append({"name": name, "invalid": problem})
                if problem or not any(tool["function"]["name"] == name for tool in tools):
                    invalid += 1
                    result = {"ok": False, "error": problem or "unknown tool"}
                elif name == "run_python":
                    code = str(arguments.get("code") or "")
                    ran = verify.execute(code, workspace)
                    calls.extend(ran["calls"])
                    evidence.append(ran["stderr"])
                    result = {"ok": ran["status"] == 0, "status": ran["status"], "stdout": ran["stdout"], "stderr": ran["stderr"], "calls": ran["calls"]}
                    if ran["status"] != 0:
                        tool_errors += 1
                elif name == "read_file":
                    result = _read(str(arguments.get("path") or ""), strategy)
                    if not result.get("ok"):
                        tool_errors += 1
                else:
                    result = _mcp(name, arguments, workspace)
                    if result.get("ok"):
                        calls.append(name)
                    else:
                        tool_errors += 1
                        evidence.append(result.get("message") or "")
                        if task["kind"] == "refusal" and task["code"] in str(result.get("message") or ""):
                            tool_errors -= 1
                trace[-1]["ok"] = bool(result.get("ok"))
                messages.append({"role": "tool", "tool_name": name or "unknown", "content": json.dumps(result, default=str)[:TOOL_CAP]})
    except OllamaError as error:
        model_failed = str(error)
    wall = time.perf_counter() - started
    graded = verify.score(task, workspace, calls, "\n".join(evidence))
    prompt_tokens = [turn.get("prompt_tokens") for turn in turns]
    generated_tokens = [turn.get("generated_tokens") for turn in turns]
    measured_prompt = sum(item for item in prompt_tokens if isinstance(item, int))
    measured_generated = sum(item for item in generated_tokens if isinstance(item, int))
    observed = bool(turns) and all(isinstance(item, int) for item in prompt_tokens + generated_tokens) and model_failed is None
    saturated = any(isinstance(item, int) and item >= NUM_CTX for item in prompt_tokens)
    if saturated and not graded["success"]:
        graded["attribution"] = "context_saturated"
    length_stop = any(turn.get("done_reason") == "length" for turn in turns)
    return {
        "task_id": task["id"],
        "family": task["family"],
        "strategy": strategy,
        "model": model,
        "provider": "ollama",
        "local_model": True,
        "frontier": False,
        "endpoint": ENDPOINT,
        "repeat": repeat,
        "seed": SEED,
        "commit": _git(),
        "rounds": len(turns),
        "tool_calls": len(trace),
        "invalid_tool_calls": invalid,
        "tool_errors": tool_errors,
        "prose_tool": prose_tool,
        "calls": calls,
        "initial_prompt_tokens": prompt_tokens[0] if prompt_tokens and isinstance(prompt_tokens[0], int) else "NOT_OBSERVED",
        "retrieval_tokens": _retrieval(turns) if observed else "NOT_OBSERVED",
        "prompt_tokens_sum": measured_prompt if observed else "NOT_OBSERVED",
        "generated_tokens_sum": measured_generated if observed else "NOT_OBSERVED",
        "total_tokens": (measured_prompt + measured_generated) if observed else "NOT_OBSERVED",
        "final_context_tokens": prompt_tokens[-1] if prompt_tokens and isinstance(prompt_tokens[-1], int) else "NOT_OBSERVED",
        "context_saturated": saturated,
        "length_stop": length_stop,
        "wall_seconds": round(wall, 3),
        "model_failed": model_failed,
        "prompt_sha256": prompt_sha(message),
        "evaluation": graded,
        "success": graded["success"] and model_failed is None,
        "used_tableengine": graded["used_tableengine"],
        "functional": graded["functional"],
        "attribution": "model_failed" if model_failed else graded["attribution"],
        "trace": trace,
        "turns": [{"prompt_tokens": turn.get("prompt_tokens"), "generated_tokens": turn.get("generated_tokens"), "done_reason": turn.get("done_reason")} for turn in turns],
        "final": (turns[-1]["message"]["content"] if turns else "")[:2000],
        "code": code[:8000],
    }


def _select(stage: str, strategies: tuple[str, ...], task_ids: tuple[str, ...]) -> list[dict]:
    if stage == "pilot":
        task_ids = PILOT_IDS
        strategies = STRATEGIES
    chosen = []
    known = by_id()
    for task_id in task_ids:
        chosen.append(known[task_id])
    return chosen


def _saved() -> set[tuple]:
    found = set()
    if not RECEIPTS.exists():
        return found
    for path in RECEIPTS.glob("*.json"):
        if path.name.endswith("-summary.json"):
            continue
        try:
            row = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        if "task_id" in row and "strategy" in row:
            found.add((row["model"], row["task_id"], row["strategy"], int(row.get("seed") or 7), int(row.get("repeat") or 0)))
    return found


def _rows() -> list[dict]:
    rows = []
    if not RECEIPTS.exists():
        return rows
    for path in sorted(RECEIPTS.glob("*.json")):
        if path.name.endswith("-summary.json"):
            continue
        try:
            row = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        if "task_id" in row and "strategy" in row:
            rows.append(row)
    return rows


def _wilson(successes: int, total: int) -> dict:
    if total < 3:
        return {"low": "NOT_ESTIMATED", "high": "NOT_ESTIMATED", "reason": "n < 3"}
    z = 1.96
    p = successes / total
    den = 1 + z * z / total
    center = (p + z * z / (2 * total)) / den
    margin = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / den
    return {"low": max(0.0, center - margin), "high": min(1.0, center + margin), "reason": "Wilson 95%"}


def _median(values: list[float]):
    if not values:
        return "NOT_OBSERVED"
    ordered = sorted(values)
    mid = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2


def summarize(stage: str) -> dict:
    rows = [row for row in _rows() if row.get("stage") == stage]
    by_strategy = {}
    for strategy in STRATEGIES:
        items = [row for row in rows if row["strategy"] == strategy]
        tokens = [row["total_tokens"] for row in items if isinstance(row.get("total_tokens"), int)]
        walls = [row["wall_seconds"] for row in items if isinstance(row.get("wall_seconds"), (int, float))]
        calls = [row["tool_calls"] for row in items if isinstance(row.get("tool_calls"), int)]
        successes = sum(1 for row in items if row.get("success"))
        by_strategy[strategy] = {
            "n": len(items),
            "successes": successes,
            "success_rate": (successes / len(items)) if items else "NOT_EXECUTED",
            "wilson95": _wilson(successes, len(items)) if items else {"low": "NOT_EXECUTED", "high": "NOT_EXECUTED"},
            "mean_tokens": (sum(tokens) / len(tokens)) if tokens else "NOT_OBSERVED",
            "median_tokens": _median(tokens),
            "mean_wall_seconds": (sum(walls) / len(walls)) if walls else "NOT_OBSERVED",
            "median_wall_seconds": _median(walls),
            "mean_tool_calls": (sum(calls) / len(calls)) if calls else "NOT_OBSERVED",
            "attributions": dict(Counter(row.get("attribution") for row in items)),
            "used_tableengine": sum(1 for row in items if row.get("used_tableengine")),
            "context_saturated": sum(1 for row in items if row.get("context_saturated")),
        }
    rates = []
    for strategy, item in by_strategy.items():
        if item["n"] and isinstance(item["mean_tokens"], float):
            rates.append((strategy, item["success_rate"], item["mean_tokens"]))
    pareto = []
    for strategy, rate, tokens in rates:
        dominated = False
        for other, other_rate, other_tokens in rates:
            if other == strategy:
                continue
            if other_rate >= rate and other_tokens <= tokens and (other_rate > rate or other_tokens < tokens):
                dominated = True
        if not dominated:
            pareto.append(strategy)
    return {"stage": stage, "n": len(rows), "strategies": by_strategy, "pareto": pareto}


def _fmt(value) -> str:
    if isinstance(value, float):
        return f"{value:.3f}" if value < 1 else f"{value:.1f}"
    return str(value)


def _seed_of(row: dict) -> int:
    value = row.get("seed")
    return int(value) if isinstance(value, int) else 7


def _broken_newlines(row: dict) -> bool:
    code = row.get("code") or ""
    return "\\n" in code and "\n" not in code


def _seed_section() -> str:
    rows = _rows()
    if not rows:
        return "No receipts."
    lines = [
        "| Strategy | Seed | n | Successes | Rate | Wilson 95% | Mean tokens | Token gaps | Literal backslash-n code |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    keys = sorted({(row["strategy"], _seed_of(row)) for row in rows})
    for strategy, seed in keys:
        items = [row for row in rows if row["strategy"] == strategy and _seed_of(row) == seed]
        tokens = [row["total_tokens"] for row in items if isinstance(row.get("total_tokens"), int)]
        successes = sum(1 for row in items if row.get("success"))
        wilson = _wilson(successes, len(items))
        interval = wilson["low"] if wilson["low"] == "NOT_ESTIMATED" else f"{wilson['low']:.2f}–{wilson['high']:.2f}"
        gaps = len(items) - len(tokens)
        broken = sum(1 for row in items if _broken_newlines(row))
        mean = (sum(tokens) / len(tokens)) if tokens else "NOT_OBSERVED"
        rate = f"{successes / len(items):.3f}"
        lines.append(
            f"| {strategy} | {seed} | {len(items)} | {successes} | {rate} | {interval} | {_fmt(mean)} | {gaps} | {broken} |"
        )
    lines.extend([
        "",
        "Strategy E by task, pooled across recorded seeds. Same-seed repeats are stability checks.",
        "",
        "| Task | Trials | Successes | Seeds |",
        "| --- | --- | --- | --- |",
    ])
    seen = []
    for row in rows:
        if row["strategy"] == "E" and row["task_id"] not in seen:
            seen.append(row["task_id"])
    for task_id in seen:
        items = [row for row in rows if row["strategy"] == "E" and row["task_id"] == task_id]
        seeds = sorted({_seed_of(row) for row in items})
        successes = sum(1 for row in items if row.get("success"))
        lines.append(f"| {task_id} | {len(items)} | {successes} | {', '.join(str(item) for item in seeds)} |")
    seed7 = [row for row in rows if row["strategy"] == "E" and _seed_of(row) == 7]
    if seed7:
        failed = [row for row in seed7 if not row.get("success")]
        broken = sum(1 for row in failed if _broken_newlines(row))
        silent = sum(1 for row in failed if not row.get("tool_calls"))
        lines.extend([
            "",
            f"Seed 7 strategy E: {sum(1 for row in seed7 if row.get('success'))} successes in {len(seed7)} trials. Of the {len(failed)} failures, {broken} passed `run_python` a code string that contained literal backslash-n sequences and no real line breaks, so the program did not compile. {silent} failures made no tool call and answered in prose. Those are agent execution failures. The oracle for each task had already passed.",
            "",
            "On the pilot, A is Pareto only because its mean token cost is lower while its success count is zero. E is the only strategy that produced repeated correct TableEngine artifacts. D and G cost more tokens than E and succeeded less often. B, C, and F succeeded zero times.",
        ])
    return "\n".join(lines)


def write_report() -> None:
    meta_path = OUT / "run.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    stages = sorted({row.get("stage") for row in _rows() if row.get("stage")})
    lines = [
        "# TableEngine prompt efficiency",
        "",
        "This report records executed trials only. A cell that was not run is `NOT_EXECUTED`. A token field that the provider did not return is `NOT_OBSERVED`. Estimated token counts are not used.",
        "",
        "## Question",
        "",
        "Which guidance strategy raises the probability of a correct TableEngine artifact at the lowest measured token cost? Every prompt required TableEngine. A hand-written HTML table or another grid library is a failure.",
        "",
        "This is not the six-condition Ollama study in `dev/validation/agent-effectiveness/ollama/REPORT.md`. That study scored analytical outcomes even when the artifact was not TableEngine, and several of its prompts did not require TableEngine. The numbers below do not revise that report.",
        "",
        "## Environment",
        "",
        f"- Commit recorded on the receipts: `{meta.get('commit', 'NOT_OBSERVED')}`.",
        f"- Package: TableEngine {te.__version__}. Provider: local Ollama `{meta.get('ollama_version', 'NOT_OBSERVED')}` at `{meta.get('endpoint', ENDPOINT)}`.",
        f"- Model: `{meta.get('model', MODEL)}`. This is a local model. It is not a frontier-model result.",
        "- Frontier API: not executed. An OpenAI credential was present and the models endpoint listed frontier models, but a completion returned `insufficient_quota`. No xAI or Anthropic credential was set. Grok subagent spot checks, if present, are separate and do not have measured token counts.",
        f"- Generation: temperature 0, top_p 1, num_ctx {NUM_CTX}, num_predict 2048, max rounds {MAX_ROUNDS}. Seed is recorded on each receipt. Receipts written before the seed field existed used seed 7.",
        "- `total_tokens` is the sum of Ollama `prompt_eval_count` and `eval_count` across rounds. Later rounds recount earlier context, so this is processed tokens, not unique conversation size. `final_context_tokens` is the last round's prompt count. `retrieval_tokens` is the sum of positive prompt-count deltas after subtracting the previous reply. A negative delta is `NOT_SEPARATED`.",
        "",
        "## Design",
        "",
        "The task body is the same for every strategy. Guidance is the only intended difference.",
        "",
        "- A sends `Use TableEngine to build this table.` The only tool is `run_python`.",
        "- B names the construction and formatting references and can read those two files.",
        "- C names construction, formatting, interaction, and export references and can read those four files.",
        "- D attaches `docs/TABLEENGINE-AGENT-CHEATSHEET.md`.",
        "- E attaches only the functions, parameters, examples, and errors for that task.",
        "- F attaches that task-specific sheet and the real MCP tools. `render_table` calls `run_spec`. T07 and T08 are outside the MCP specification and are not F trials.",
        "- G adds an ordered plan and verification criteria to E.",
        "",
        "The harness refuses documentation paths that the strategy did not name, and it refuses an MCP workspace other than the trial directory. Those are harness bounds. Native tool calls are executed. Prose that looks like a tool call is not executed.",
        "",
        "## Scoring",
        "",
        "Product correctness is the oracle in `verify.py`: the same TableEngine calls, checked by the self-test before any model trial. Agent success requires that oracle artifact, or the named package refusal, plus provenance. Provenance is a wrapped `Table`/`Export`/`Render`/`Save`/`Open` call, an MCP tool that reached the package, or a grid payload identical to the renderer. Identical payload without a call is recorded as `payload_identity`.",
        "",
        "A refusal is success only when the package produced the expected code and the trial did not also write `table.html`.",
        "",
    ]
    if not stages:
        lines.extend(["## Results", "", "NOT_EXECUTED. No receipts were found.", ""])
    for stage in stages:
        summary = summarize(stage)
        lines.extend([f"## {stage}", "", f"Receipts: {summary['n']}. Pareto strategies on measured mean processed tokens and success rate: {', '.join(summary['pareto']) or 'none'}.", ""])
        lines.append("| Strategy | n | Successes | Rate | Wilson 95% | Mean tokens | Median tokens | Mean seconds | Mean tool calls |")
        lines.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
        for strategy in STRATEGIES:
            item = summary["strategies"][strategy]
            if not item["n"]:
                lines.append(f"| {strategy} | 0 | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED |")
                continue
            wilson = item["wilson95"]
            interval = wilson["low"] if wilson["low"] == "NOT_ESTIMATED" else f"{wilson['low']:.2f}–{wilson['high']:.2f}"
            lines.append(
                f"| {strategy} | {item['n']} | {item['successes']} | {_fmt(item['success_rate'])} | {interval} | {_fmt(item['mean_tokens'])} | {_fmt(item['median_tokens'])} | {_fmt(item['mean_wall_seconds'])} | {_fmt(item['mean_tool_calls'])} |"
            )
        lines.extend(["", "Attributions:", ""])
        for strategy in STRATEGIES:
            item = summary["strategies"][strategy]
            if item["n"]:
                lines.append(f"- {strategy}: `{json.dumps(item['attributions'], sort_keys=True)}`. TableEngine calls or payload identity: {item['used_tableengine']} of {item['n']}. Context saturated: {item['context_saturated']}.")
        lines.append("")
        (OUT / f"{stage}-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    lines.extend([
        "## How to read the frontier",
        "",
        "A strategy is in the Pareto set when no other measured strategy has a success rate at least as high and a mean processed-token cost strictly lower, or a lower cost and a strictly higher success rate. With n below 3 the Wilson interval is `NOT_ESTIMATED`. Overlapping intervals mean the ranking is not a precise probability. Do not treat a local-model Pareto set as a frontier-model result.",
        "",
        "## Qualification split",
        "",
        "- Product correctness: the verifier self-test builds each oracle with TableEngine and accepts it, and it rejects a hand-written HTML table. That test does not award Product-Ready 10.",
        "- Agent-interface quality: the cheat sheet and routes are generated from signatures, the catalog, and the MCP source. `dev/tools/render_agent_guide.py --check` fails if they drift. The MCP specification cannot Save, Open, or Render an embed; F is not asked to do those.",
        "- Agent execution success: the receipt fields `success`, `used_tableengine`, and `attribution`. An instruction-following miss is not a TableEngine defect unless the oracle for that task also fails.",
        "",
        "## Same prompt, more than one seed",
        "",
        "Repeats that share temperature 0 and the same seed are stability checks. They are not independent draws, so a Wilson interval on those repeats is narrower than the uncertainty of a new seed. Trials with different seeds are the sampling comparison.",
        "",
        _seed_section(),
        "",
        "## Limitations",
        "",
        "- Local model only. Do not generalize these rates to a frontier agent.",
        "- One model and a small task set. Pilot tasks are T01, T02, T03, and T10 unless a later stage says otherwise.",
        "- R agents were not run.",
        "- Browser mounting is a separate check on a saved HTML file, not a claim that every receipt was clicked.",
        "- Processed token sums recount context. Compare strategies on that same definition. A mean omits trials whose token fields are `NOT_OBSERVED`, so the mean's denominator can be smaller than n. The table does not hide that: a strategy with a missing count is named in the seed section.",
        "- Strategy E's task-specific sheet was not edited between the pilot and the later seeds. The common-mistakes section was added to the full cheat sheet after strategy D had already been measured, so D did not see that section.",
        "- `skills/tableengine/references/getting-started.md` gained an `Export` / `Render` sentence after the pilot. Strategies B and C were not rerun.",
        "- The 10.1 six-condition matrix was not repeated.",
        "- One headless Edge dump of the seed-7 T01 strategy E `table.html` showed `data-te-ready=\"1\"`, `data-renderer=\"ag-grid-community\"`, AG Grid Community 36.3.0, and `TableEngineGrid.mount`. The sort control was not clicked. Other artifacts were checked by the payload oracle, not in a browser.",
        "",
    ])
    REPORT.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(REPORT)


def campaign(stage: str, repeats: int, strategies: tuple[str, ...], task_ids: tuple[str, ...]) -> None:
    tasks = _select(stage, strategies, task_ids)
    if stage != "pilot":
        strategies = tuple(strategy for strategy in strategies if strategy in STRATEGIES)
        tasks = [by_id()[task_id] for task_id in task_ids]
    else:
        strategies = STRATEGIES
    manifest = freeze(PROMPTS, strategies, tuple(tasks))
    (PROMPTS / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    write_cookbook()
    meta = {"commit": _git(), "ollama_version": _version(), "endpoint": ENDPOINT, "model": MODEL, "stage": stage, "num_ctx": NUM_CTX, "seed": SEED}
    (OUT / "run.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    if not meta["ollama_version"]:
        raise SystemExit("Ollama version was not observed at " + ENDPOINT)
    done = _saved()
    work_root = Path(os.environ.get("TEMP", ".")) / "te-prompt-intel"
    print("warmup", flush=True)
    _chat(MODEL, [{"role": "user", "content": "Reply with the word ready."}], [])
    for task in tasks:
        for strategy in strategies:
            if strategy == "F" and not task["mcp"]:
                continue
            for repeat in range(repeats):
                key = (MODEL, task["id"], strategy, SEED, repeat)
                if key in done:
                    print("skip", key, flush=True)
                    continue
                workspace = work_root / f"{MODEL.replace(':', '_')}__{task['id']}__{strategy}__{repeat}"
                if workspace.exists():
                    import shutil
                    shutil.rmtree(workspace)
                print(f"start {task['id']} {strategy} {repeat}", flush=True)
                try:
                    trial = _trial(task, strategy, MODEL, workspace, repeat)
                except Exception as error:  # noqa: BLE001 - one trial must not drop the rest
                    trial = {
                        "task_id": task["id"], "family": task["family"], "strategy": strategy, "model": MODEL,
                        "provider": "ollama", "local_model": True, "frontier": False, "repeat": repeat,
                        "success": False, "attribution": "model_failed", "model_failed": type(error).__name__ + ": " + str(error)[:500],
                        "total_tokens": "NOT_OBSERVED", "initial_prompt_tokens": "NOT_OBSERVED", "retrieval_tokens": "NOT_OBSERVED",
                        "used_tableengine": False, "functional": False,
                    }
                trial["stage"] = stage
                RECEIPTS.mkdir(parents=True, exist_ok=True)
                path = RECEIPTS / f"{MODEL.replace(':', '_')}__{task['id']}__{strategy}__s{SEED}__{repeat}.json"
                path.write_text(json.dumps(trial, indent=2, default=str) + "\n", encoding="utf-8")
                print(f"done {task['id']} {strategy} success={trial.get('success')} tokens={trial.get('total_tokens')} attribution={trial.get('attribution')}", flush=True)
    write_report()


def main() -> None:
    args = sys.argv[1:]
    if not args or args[0] == "selftest":
        verify.selftest()
        text = (ROOT / "docs" / "TABLEENGINE-PROMPT-COOKBOOK.md").read_text(encoding="utf-8")
        if text != cookbook():
            raise SystemExit("Committed cookbook differs from the generated prompts")
        for label in ("Use TableEngine", "### E.", "### G.", "T01", "T12"):
            if label not in text:
                raise SystemExit("cookbook missing " + label)
        for strategy in STRATEGIES:
            sample = user_message(strategy, by_id()["T01"], workspace=Path("C:/trial"))
            if "TableEngine" not in sample:
                raise SystemExit("strategy " + strategy + " does not require TableEngine")
        if "object at 0x" in (ROOT / "docs" / "TABLEENGINE-AGENT-CHEATSHEET.md").read_text(encoding="utf-8"):
            raise SystemExit("cheat sheet contains an unstable object address")
        print("prompt strategies ok")
        return
    if args[0] == "report":
        write_report()
        return
    if args[0] == "campaign":
        stage = "pilot"
        repeats = 1
        strategies = STRATEGIES
        task_ids = PILOT_IDS
        index = 1
        while index < len(args):
            flag = args[index]
            value = args[index + 1]
            if flag == "--stage":
                stage = value
            elif flag == "--repeats":
                repeats = int(value)
            elif flag == "--strategies":
                strategies = tuple(value.split(","))
            elif flag == "--tasks":
                task_ids = tuple(value.split(","))
            index += 2
        campaign(stage, repeats, strategies, task_ids)
        return
    raise SystemExit("use selftest, report, or campaign")


if __name__ == "__main__":
    main()
