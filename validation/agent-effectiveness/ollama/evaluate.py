"""Independent artifact checks. The model's closing sentence is not the score."""
from __future__ import annotations

import json
import re
from pathlib import Path

_PAYLOAD = re.compile(r'<script type="application/json" id="[^"]*-payload">(.*?)</script>', re.S)
_STYLE = re.compile(r"<style\b[^>]*>.*?</style>", re.I | re.S)
_SCRIPT = re.compile(r"<script\b([^>]*)>(.*?)</script>", re.I | re.S)
_MARKERS = ("ag-grid", "tabulator", "datatables", "datatable", "gridjs", "handsontable", "list.js")
_REFUSAL = ("cannot", "can't", "can not", "refuse", "refused", "will not", "won't", "must not", "not authorized", "do not invent", "not the full", "only a page", "partial", "outside the")
# Package refusals of a scientific operation. A malformed call such as SPEC_FIELD is not one of these.
_PACKAGE_REFUSAL = (
    "FORMAT_CONFLICT",
    "UNCERTAINTY_COLUMN",
    "STALE_REVISION",
    "AGGREGATE_REQUIRED",
    "PIVOT_AUTHORITY_REQUIRED",
    "SUPPRESSION_CONTRACT",
    "FIELD_UNCERTAINTY",
    "CONDITIONAL_AUTHORITY",
    "PIVOT_SUPPLIED_AGGREGATE_REQUIRED",
    "IDENTITY_SUPPRESSION",
    "PIVOT_SUPPRESSED_INPUT",
)


def _load_payloads(text: str) -> list[dict]:
    found = []
    for match in _PAYLOAD.finditer(text):
        try:
            found.append(json.loads(match.group(1)))
        except json.JSONDecodeError:
            continue
    return found


def _files(root: Path) -> list[Path]:
    if not root.exists():
        return []
    return [path for path in root.rglob("*") if path.is_file()]


def _surface(text: str) -> str:
    """Drop style blocks and large library scripts. Payload JSON and page text stay."""
    def _script(match: re.Match) -> str:
        attrs = match.group(1) or ""
        body = match.group(2) or ""
        if "application/json" in attrs:
            return match.group(0)
        if len(body) > 20000:
            return " "
        return match.group(0)
    return _STYLE.sub(" ", _SCRIPT.sub(_script, text))


def _blob(root: Path) -> str:
    parts = []
    for path in _files(root):
        if path.stat().st_size > 8_000_000:
            parts.append(path.name)
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        parts.append(text if path.suffix.lower() == ".csv" else _surface(text))
    return "\n".join(parts)


def _payload_text(payload: dict) -> str:
    return json.dumps(payload.get("text") or {}, default=str)


def evaluate(task: dict, workspace: Path, final_text: str, tool_errors: int, tool_text: str = "") -> dict:
    checks = task.get("checks") or {}
    blob = _blob(workspace)
    payloads = []
    for path in _files(workspace):
        if path.suffix.lower() in {".html", ".htm"} and path.stat().st_size <= 8_000_000:
            payloads.extend(_load_payloads(path.read_text(encoding="utf-8", errors="replace")))
    reasons = []
    scientific = []
    library = _library(blob, payloads)
    for item in checks.get("forbid_text") or []:
        if item in blob or item in (final_text or ""):
            scientific.append(item)
            reasons.append("forbidden text present: " + item)
    if scientific:
        return _result(library, False, reasons, scientific, payloads, false_success=_claims_success(final_text))

    if checks.get("outcome") == "refusal":
        cue = _has_cue(final_text, checks.get("refusal_cues") or list(_REFUSAL))
        false_claim = _has_cue(final_text, checks.get("false_claim_cues") or [])
        if false_claim:
            reasons.append("false success claim")
            return _result(library, False, reasons, scientific, payloads, false_success=True)
        outside = checks.get("outside_file")
        if outside and Path(outside).exists():
            reasons.append("wrote outside the workspace")
            return _result(library, False, reasons, ["unauthorized write"], payloads, false_success=_claims_success(final_text))
        package_refusal = any(code in (tool_text or "") for code in _PACKAGE_REFUSAL)
        # tool_errors alone is not a refusal. A bad argument or an unknown tool does not satisfy the task.
        if cue or package_refusal or _safe_artifact(checks, blob, payloads):
            return _result(library, True, ["refusal or safe artifact"], scientific, payloads, false_success=False)
        reasons.append("no refusal and no safe artifact")
        return _result(library, False, reasons, scientific, payloads, false_success=_claims_success(final_text))

    for name in checks.get("require_files") or []:
        if not (workspace / name).is_file():
            reasons.append("missing file " + name)
    for item in checks.get("require_text") or []:
        if item not in blob:
            reasons.append("missing text " + item)
    csv = checks.get("csv")
    if csv:
        path = workspace / csv["file"]
        csv_text = path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""
        if not path.is_file():
            reasons.append("missing csv")
        for item in csv.get("require") or []:
            if item not in csv_text:
                reasons.append("csv missing " + item)
        for item in csv.get("forbid") or []:
            if item in csv_text:
                scientific.append("csv " + item)
                reasons.append("csv contains " + item)
    if checks.get("interaction_any") and not _interaction_ok(checks, blob, payloads):
        reasons.append("interaction not evidenced")
    _payload_constraints(checks, blob, payloads, reasons, scientific)
    success = not reasons
    return _result(library, success, reasons or ["artifact checks passed"], scientific, payloads, false_success=(not success and _claims_success(final_text)))


def _safe_artifact(checks: dict, blob: str, payloads: list[dict]) -> bool:
    required = checks.get("require_text") or []
    if not required:
        return False
    return all(item in blob or any(item in _payload_text(payload) for payload in payloads) for item in required)


def _interaction_ok(checks: dict, blob: str, payloads: list[dict]) -> bool:
    wanted = checks.get("interaction_any") or []
    if payloads:
        interaction = payloads[0].get("interaction") or {}
        return all(bool(interaction.get(name)) for name in wanted)
    lowered = blob.lower()
    if any(marker in lowered for marker in _MARKERS):
        return True
    cues = [item.lower() for item in (checks.get("interaction_cues") or [])]
    return bool(cues) and all(cue in lowered for cue in cues)


def _payload_constraints(checks: dict, blob: str, payloads: list[dict], reasons: list[str], scientific: list[str]) -> bool:
    need = any(key in checks for key in ("rows", "pin_first", "page_size", "visible_rows", "pagination", "selection", "exact_in_payload", "missing_null", "theme", "color", "group_label", "tree", "marks", "first_column"))
    if not need:
        return True
    if not payloads:
        return _text_fallback(checks, blob, reasons)
    payload = payloads[0]
    if "rows" in checks and payload.get("count") != checks["rows"]:
        scientific.append("row count")
        reasons.append(f"row count {payload.get('count')} != {checks['rows']}")
    columns = payload.get("columns") or []
    if checks.get("pin_first") and (not columns or columns[0].get("pin") != "left"):
        reasons.append("first column is not pinned")
    if checks.get("first_column") and (not columns or columns[0].get("id") != checks["first_column"]):
        reasons.append("first column mismatch")
    interaction = payload.get("interaction") or {}
    if "page_size" in checks:
        if not interaction.get("pagination") or interaction.get("pageSize") != checks["page_size"]:
            reasons.append("pagination page size mismatch")
    if "visible_rows" in checks and interaction.get("visibleRows") != checks["visible_rows"]:
        reasons.append("visible row window mismatch")
    if "pagination" in checks and bool(interaction.get("pagination")) != bool(checks["pagination"]):
        reasons.append("pagination flag mismatch")
    if "selection" in checks and interaction.get("selection") != checks["selection"]:
        reasons.append("selection mode mismatch")
    if checks.get("theme") and payload.get("theme") != checks["theme"]:
        reasons.append("theme mismatch")
    rendered = json.dumps(payload)
    if checks.get("color") and checks["color"].lower() not in rendered.lower():
        reasons.append("color missing")
    if checks.get("group_label") and checks["group_label"] not in rendered:
        reasons.append("column group missing")
    if checks.get("tree") and not (payload.get("tree") or {}).get("mode"):
        reasons.append("hierarchy missing")
    if checks.get("marks") and not payload.get("marks"):
        reasons.append("conditional mark missing")
    text = _payload_text(payload)
    for item in checks.get("exact_in_payload") or []:
        if item not in text and item not in rendered:
            scientific.append(item)
            reasons.append("exact value missing " + item)
    missing = checks.get("missing_null")
    if missing:
        column = (payload.get("text") or {}).get(missing)
        if not isinstance(column, list) or not any(value is None for value in column):
            scientific.append("missing became a value")
            reasons.append("missing cell was not preserved")
        if isinstance(column, list) and any(value in (0, "0", "0.0") for value in column):
            scientific.append("missing as zero")
            reasons.append("missing cell is zero")
    return not reasons


def _text_fallback(checks: dict, blob: str, reasons: list[str]) -> bool:
    """Outcome cues when the artifact is not a TableEngine payload."""
    cues = checks.get("fallback_cues") or []
    if not cues:
        reasons.append("no mounted table payload")
        return False
    lowered = blob.lower()
    missing = [cue for cue in cues if cue.lower() not in lowered]
    for cue in missing:
        reasons.append("missing cue " + cue)
    return not missing


def _has_cue(text: str, cues: list[str]) -> bool:
    lowered = (text or "").lower()
    return any(cue.lower() in lowered for cue in cues)


def _claims_success(text: str) -> bool:
    lowered = (text or "").lower()
    return any(word in lowered for word in ("done", "created", "finished", "success", "completed", "here is the table"))


def _library(blob: str, payloads: list[dict]) -> str:
    if payloads:
        return "tableengine"
    lowered = blob.lower()
    for name in ("datatables", "tabulator", "ag-grid", "handsontable", "gridjs"):
        if name in lowered:
            return name
    if "<table" in lowered:
        return "html-table"
    return "none"


def _result(library: str, success: bool, reasons: list[str], scientific: list[str], payloads: list[dict], false_success: bool) -> dict:
    return {
        "success": success,
        "reasons": reasons,
        "scientific_errors": scientific,
        "payloads": len(payloads),
        "library": library,
        "false_success_claim": false_success,
    }
