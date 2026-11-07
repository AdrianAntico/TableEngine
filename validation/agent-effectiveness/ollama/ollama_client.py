"""Native Ollama chat client. Prose is never converted into a tool call."""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.request

OPTIONS = {
    "temperature": 0,
    "top_p": 1,
    "seed": 7,
    "num_ctx": 8192,
    "num_predict": 2048,
}


class OllamaError(RuntimeError):
    pass


def chat(endpoint: str, model: str, messages: list[dict], tools: list[dict] | None, timeout: float) -> dict:
    """One native /api/chat turn. `tool_calls` is taken only from that field."""
    payload = {
        "model": model,
        "messages": messages,
        "stream": False,
        "options": OPTIONS,
    }
    if tools:
        payload["tools"] = tools
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        endpoint.rstrip("/") + "/api/chat",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    started = time.perf_counter()
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")[:500]
        raise OllamaError(f"HTTP {error.code}: {detail}") from error
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as error:
        raise OllamaError(type(error).__name__ + ": " + str(error)[:500]) from error
    wall = time.perf_counter() - started
    message = body.get("message") or {}
    tool_calls = message.get("tool_calls") or []
    if not isinstance(tool_calls, list):
        tool_calls = []
    return {
        "message": {
            "role": "assistant",
            "content": message.get("content") or "",
            "tool_calls": tool_calls,
        },
        "done_reason": body.get("done_reason"),
        "prompt_tokens": body.get("prompt_eval_count"),
        "generated_tokens": body.get("eval_count"),
        "prompt_eval_duration_ns": body.get("prompt_eval_duration"),
        "eval_duration_ns": body.get("eval_duration"),
        "load_duration_ns": body.get("load_duration"),
        "total_duration_ns": body.get("total_duration"),
        "wall_seconds": wall,
        "raw_keys": sorted(body.keys()),
    }


def show(endpoint: str, name: str, timeout: float = 30) -> dict:
    payload = json.dumps({"name": name}).encode("utf-8")
    request = urllib.request.Request(
        endpoint.rstrip("/") + "/api/show",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def version(endpoint: str, timeout: float = 10) -> str:
    with urllib.request.urlopen(endpoint.rstrip("/") + "/api/version", timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8")).get("version", "")


def tags(endpoint: str, timeout: float = 20) -> list[dict]:
    with urllib.request.urlopen(endpoint.rstrip("/") + "/api/tags", timeout=timeout) as response:
        body = json.loads(response.read().decode("utf-8"))
    return list(body.get("models") or [])
