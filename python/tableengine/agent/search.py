"""Deterministic search over the generated capability manifest."""
from __future__ import annotations

import json
import re
from functools import lru_cache

_TOKEN = re.compile(r"[a-z0-9]+")
_CODE = re.compile(r"[A-Z][A-Z0-9_]*")


def tokens(text: str) -> list[str]:
    return [item for item in _TOKEN.findall(str(text).lower()) if len(item) > 1]


@lru_cache(maxsize=1)
def agent_manifest() -> dict:
    from importlib.resources import files

    raw = files("tableengine.agent").joinpath("capabilities.json").read_text(encoding="utf-8")
    return json.loads(raw)


def parameters() -> dict:
    from importlib.resources import files

    raw = files("tableengine.agent").joinpath("parameters.json").read_text(encoding="utf-8")
    return json.loads(raw)


def examples() -> dict:
    from importlib.resources import files

    raw = files("tableengine.agent").joinpath("examples.json").read_text(encoding="utf-8")
    return json.loads(raw)


def query_tokens(text: str, synonyms: dict, stopwords: set[str] | None = None) -> list[str]:
    skipped = stopwords or set()
    seen: list[str] = []
    for token in tokens(text):
        if token in skipped:
            continue
        if token not in seen:
            seen.append(token)
        for extra in synonyms.get(token, ()):
            if extra not in skipped and extra not in seen:
                seen.append(extra)
    return seen


def _document_tokens(capability: dict) -> set[str]:
    questions = " ".join(capability.get("questions") or [])
    blob = " ".join((
        str(capability.get("id", "")).replace(".", " "),
        capability.get("name") or "",
        capability.get("description") or "",
        questions,
        capability.get("keywords") or "",
    ))
    return set(tokens(blob))


def _phrase(text: str) -> tuple[str, ...]:
    return tuple(tokens(text))


def _score(capability: dict, query: list[str], generic: set[str]) -> int:
    document = _document_tokens(capability)
    identity = set(tokens(str(capability.get("id", "")).replace(".", " "))) - generic
    score = 0
    for token in query:
        if token in document:
            score += 2 if token in identity else 1
    return score


def _match(capability: dict, score: int) -> dict:
    return {
        "id": capability["id"],
        "name": capability["name"],
        "status": capability["status"],
        "score": score,
        "description": capability["description"],
        "r_entry": list(capability.get("r_entry") or []),
        "python_entry": list(capability.get("python_entry") or []),
        "constructors": list(capability.get("constructors") or []),
        "required": list(capability.get("required") or []),
        "unsupported": list(capability.get("unsupported") or []),
        "limitations": list(capability.get("limitations") or []),
        "scientific_ownership": capability.get("scientific_ownership"),
        "examples": list(capability.get("examples") or []),
        "documentation": capability.get("documentation"),
    }


def table_discover(query: str, limit: int = 5) -> dict:
    """Search interactive-table capabilities. This does not call discover()."""
    if not isinstance(query, str) or not query.strip():
        from tableengine.core import TableError
        raise TableError("SPEC_FIELD: query")
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 20:
        from tableengine.core import TableError
        raise TableError("SPEC_BOUND: limit")
    manifest = agent_manifest()
    generic = set(manifest.get("id_prefixes") or [])
    ranked = []
    asked = query_tokens(query, manifest.get("synonyms") or {}, set(manifest.get("stopwords") or []))
    phrase = _phrase(query)
    for capability in manifest["capabilities"]:
        score = _score(capability, asked, generic)
        questions = capability.get("questions") or []
        if phrase and any(_phrase(question) == phrase for question in questions):
            score += 100
        if score:
            ranked.append((score, capability["id"], capability))
    ranked.sort(key=lambda item: (-item[0], item[1]))
    chosen = ranked[:limit]
    example = None
    if chosen:
        top = chosen[0][2]
        example = {"id": top["id"], "python": top.get("python"), "r": top.get("r")}
    return {
        "query": query,
        "matches": [_match(capability, score) for score, _, capability in chosen],
        "example": example,
    }


def _code_of(message: str) -> str:
    text = message.strip()
    if ":" in text:
        head = text.split(":", 1)[0].strip()
        if _CODE.fullmatch(head):
            return head
    if _CODE.fullmatch(text):
        return text
    return text


def explain_agent_error(message: str) -> dict:
    """Map a real TableEngine error to guidance. Unknown codes are not invented."""
    text = "" if message is None else str(message).strip()
    code = _code_of(text)
    entry = (agent_manifest().get("errors") or {}).get(code)
    if entry is None:
        return {
            "known": False,
            "code": code or None,
            "error_class": "unknown",
            "package_message": text,
            "why": "This code is not in the agent error index. The package message is authoritative.",
            "accepted": [],
            "alternative": None,
            "example": None,
        }
    return {
        "known": True,
        "code": code,
        "package_message": text,
        "error_class": entry["error_class"],
        "why": entry["why"],
        "accepted": list(entry["accepted"]),
        "alternative": entry["alternative"],
        "example": entry["example"],
    }
