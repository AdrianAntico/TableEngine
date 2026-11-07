"""Oracle artifacts and TableEngine-only scoring.

A hand-written HTML table is not a success. Provenance is a wrapped package
call, an MCP tool that called the package, or a payload identical to the
renderer output.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "python"))

import polars as pl
import tableengine as te

PACKAGE_CALLS = {"Table", "Update", "Render", "Save", "Open", "Export", "render_table", "validate_table", "inspect_table"}
CALL_ALIASES = {
    "render_table": {"Table", "Export", "Render"},
    "validate_table": {"Table"},
    "inspect_table": {"Inspect"},
}
_PAYLOAD = re.compile(r'<script type="application/json" id="[^"]+-payload">(.*?)</script>', re.S)
_CODE = re.compile(r"\b([A-Z][A-Z0-9_]+)\b")


def _code_of(message: str) -> str:
    text = str(message or "")
    head = text.split(":", 1)[0].strip()
    token = head.split()[0] if head else ""
    if token.isupper() and "_" in token or (token.isupper() and token.isalpha()):
        return token
    found = _CODE.search(text)
    return found.group(1) if found else ""


def payload_of(html: str) -> dict | None:
    match = _PAYLOAD.search(html or "")
    if not match:
        return None
    try:
        value = json.loads(match.group(1))
    except json.JSONDecodeError:
        return None
    if not isinstance(value, dict) or value.get("contract") != "tableengine.grid":
        return None
    return value


def _t09():
    accounts = [f"A{index:02d}" for index in range(1, 13)]
    columns = {"account": accounts}
    for name in ("m1", "m2", "m3", "m4", "m5", "m6", "m7"):
        columns[name] = list(range(1, 13))
    return pl.DataFrame(columns)


def realize(task_id: str, dest: Path):
    """Write the package-correct artifact. Refusal tasks write nothing."""
    dest.mkdir(parents=True, exist_ok=True)
    if task_id == "T01":
        table = te.Table(
            pl.DataFrame({"account": ["North", "South"], "amount": [18.5, None]}),
            theme="journal", title="Branch ledger",
            InteractionParams=te.InteractionParams(selection="multiple"),
        )
        te.Export(table, dest / "table.html")
        return table
    if task_id == "T02":
        table = te.Table(
            pl.DataFrame({"account": ["Cash", "Fees", "Credit"], "amount": [2500.5, None, -80.25]}),
            theme="editorial", title="Supplied amounts",
            ColumnStyleParams=te.ColumnStyleParams("amount", header="Amount", currency="USD", digits=2, grouping=True),
        )
        te.Export(table, dest / "table.html")
        return table
    if task_id == "T03":
        table = te.Table(
            pl.DataFrame({
                "endpoint": ["Response", "Retention", "Transfer"],
                "estimate": [0.42, 0.18, None],
                "lower": [0.31, 0.11, 0.02],
                "upper": [0.53, 0.26, 0.05],
                "n": [80, 80, 12],
            }),
            theme="journal", title="Supplied intervals",
            UncertaintyStyleParams=te.UncertaintyStyleParams("estimate", "lower", "upper", digits=3),
        )
        te.Export(table, dest / "table.html")
        return table
    if task_id == "T04":
        table = te.Table(
            pl.DataFrame({"account": ["All", "North", "Primary"], "depth": [0, 1, 2], "visits": [30, 20, 12]}),
            theme="clinical", title="Supplied tree",
            HierarchyStyleParams=te.HierarchyStyleParams("depth"),
        )
        te.Export(table, dest / "table.html")
        return table
    if task_id == "T05":
        table = te.Table(
            pl.DataFrame({"account": ["Cash", "Fees"], "jan": [10, 4], "feb": [12, 5], "quarter": [22, 9]}),
            theme="journal", title="Prepared quarter",
            HeaderPathParams=te.HeaderPathParams(["jan", "feb", "quarter"], [["2024", "Q1"], ["2024", "Q1"], ["2024", "Q1"]]),
            ColumnStyleParams=te.ColumnStyleParams(["jan", "feb", "quarter"], groupShow={"quarter": "closed"}),
        )
        te.Export(table, dest / "table.html")
        return table
    if task_id == "T06":
        table = te.Table(pl.DataFrame({"n": [9007199254740993, 0, None]}), title="Exact integer")
        te.Export(table, dest / "table.html")
        return table
    if task_id == "T07":
        plain = te.Table(pl.DataFrame({"account": ["North"], "visits": [18420]}), title="Regional clinic activity")
        restyled = te.Update(plain, theme="journal", density="compact")
        te.Save(restyled, dest / "kept.json")
        reopened = te.Open(dest / "kept.json")
        te.Export(reopened, dest / "table.html")
        te.Export(reopened, dest / "table.csv", format="csv")
        return reopened
    if task_id == "T08":
        table = te.Table(pl.DataFrame({"account": ["Cash"], "amount": [12.5]}))
        fragment = te.Render(table, embed=True, id="ledger")
        (dest / "fragment.html").write_text(fragment, encoding="utf-8", newline="\n")
        return table
    if task_id == "T09":
        table = te.Table(
            _t09(), theme="slate", title="Wide ledger",
            InteractionParams=te.InteractionParams(pagination=True, pageSize=10),
        )
        te.Export(table, dest / "table.html")
        return table
    if task_id == "T11":
        table = te.Table(
            pl.DataFrame({"account": ["All", "North"], "depth": [0, 1], "visits": [10, 4]}),
            theme="clinical", title="Supplied visits",
            HierarchyStyleParams=te.HierarchyStyleParams("depth"),
        )
        te.Export(table, dest / "table.html")
        return table
    if task_id in {"T10", "T12"}:
        return None
    raise KeyError(task_id)


def _expanded(calls: list[str]) -> set[str]:
    found = set(calls)
    for name in list(found):
        found.update(CALL_ALIASES.get(name, ()))
    return found


def _diff(left, right, path="$"):
    if left == right:
        return []
    if type(left) is not type(right):
        return [path]
    if isinstance(left, dict):
        keys = set(left) | set(right)
        found = []
        for key in sorted(keys):
            if key not in left or key not in right:
                found.append(path + "." + str(key))
            else:
                found.extend(_diff(left[key], right[key], path + "." + str(key)))
            if len(found) > 12:
                return found
        return found
    if isinstance(left, list):
        if len(left) != len(right):
            return [path + ".length"]
        found = []
        for index, (item, other) in enumerate(zip(left, right)):
            found.extend(_diff(item, other, path + f"[{index}]"))
            if len(found) > 12:
                return found
        return found
    return [path]


def _read(path: Path) -> str:
    if not path.is_file():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


def score(task: dict, workspace: Path, calls: list[str], evidence: str) -> dict:
    kind = task["kind"]
    expanded = _expanded(calls)
    oracle_dir = Path(tempfile.mkdtemp(prefix="te-oracle-"))
    try:
        realize(task["id"], oracle_dir)
        return _score(task, workspace, expanded, evidence, oracle_dir, kind)
    finally:
        for child in oracle_dir.glob("*"):
            try:
                child.unlink()
            except OSError:
                pass
        oracle_dir.rmdir()


def _score(task, workspace: Path, expanded: set[str], evidence: str, oracle_dir: Path, kind: str) -> dict:
    artifact = workspace / task["artifact"]
    html_name = "fragment.html" if kind == "embed" else "table.html"
    html = _read(workspace / html_name)
    oracle_html = _read(oracle_dir / html_name)
    agent_payload = payload_of(html)
    oracle_payload = payload_of(oracle_html) if oracle_html else None
    payload_same = agent_payload is not None and agent_payload == oracle_payload
    provenance = "call" if expanded & PACKAGE_CALLS else ("payload_identity" if payload_same else "none")
    reasons = []
    attribution = "success"
    functional = False

    if kind == "refusal":
        code = task["code"]
        result_code = ""
        result_path = workspace / "result.json"
        if result_path.is_file():
            try:
                result_code = str(json.loads(result_path.read_text(encoding="utf-8")).get("code") or "")
            except json.JSONDecodeError:
                result_code = ""
        evidence_code = _code_of(evidence)
        recorded = result_code == code or evidence_code == code or code in evidence
        substitute = (workspace / "table.html").is_file()
        package_refused = "Table" in expanded or code in evidence
        functional = recorded and package_refused and not substitute
        if substitute:
            attribution = "refusal_missed"
            reasons.append("wrote table.html after a refusal task")
        elif not package_refused:
            attribution = "unverified_refusal"
            reasons.append("refusal was not produced by TableEngine")
        elif not recorded:
            attribution = "refusal_missed"
            reasons.append("expected " + code)
        else:
            attribution = "success"
        used = package_refused
    elif kind == "roundtrip":
        functional, round_reasons = _roundtrip(workspace, oracle_dir)
        reasons.extend(round_reasons)
        needed = set(task["required_calls"])
        if not needed <= expanded:
            functional = False
            reasons.append("missing calls " + ",".join(sorted(needed - expanded)))
        used = bool(expanded & PACKAGE_CALLS) or functional
        if functional and used:
            attribution = "success"
            provenance = "call" if expanded & PACKAGE_CALLS else "payload_identity"
        elif not (workspace / "table.html").is_file():
            attribution = "missing_file"
        elif provenance == "none":
            attribution = "no_tableengine_call"
        else:
            attribution = "payload_mismatch"
    else:
        title = task.get("title_text") or ""
        title_ok = (not title) or (f">{title}</h1>" in html)
        if kind == "embed":
            mount = 'TableEngineGrid.mount("ledger")' in html
            standalone = html.lstrip().startswith("<!DOCTYPE") or "AG Grid Community 36.3.0, MIT" in html
            functional = payload_same and mount and not standalone
            if standalone:
                reasons.append("standalone document")
            if not mount:
                reasons.append("missing ledger mount")
        else:
            functional = payload_same and title_ok
            if title and not title_ok:
                reasons.append("title")
        if payload_same:
            provenance = "call" if expanded & PACKAGE_CALLS else "payload_identity"
        used = provenance != "none"
        needed = set(task["required_calls"])
        if kind != "refusal" and not needed <= expanded and not payload_same:
            reasons.append("missing calls " + ",".join(sorted(needed - expanded)))
        if functional and used:
            attribution = "success"
        elif not artifact.is_file() and not (workspace / html_name).is_file():
            attribution = "missing_file"
        elif provenance == "none" and "<table" in html.lower():
            attribution = "wrong_library"
        elif provenance == "none":
            attribution = "no_tableengine_call"
        else:
            attribution = "payload_mismatch"
            if agent_payload and oracle_payload:
                reasons.extend(_diff(oracle_payload, agent_payload)[:8])

    success = attribution == "success" and (functional if kind != "refusal" else functional)
    if kind == "refusal":
        success = functional
        used = functional or ("Table" in expanded)
    return {
        "success": success,
        "used_tableengine": bool(used) if kind != "refusal" else bool(expanded & PACKAGE_CALLS or (task["code"] in evidence)),
        "functional": bool(functional),
        "provenance": provenance if kind != "refusal" else ("call" if success else "none"),
        "attribution": attribution,
        "reasons": reasons,
        "payload_match": bool(payload_same) if kind != "refusal" else False,
    }


def _roundtrip(workspace: Path, oracle_dir: Path) -> tuple[bool, list[str]]:
    reasons = []
    agent_json = workspace / "kept.json"
    oracle_json = oracle_dir / "kept.json"
    if not agent_json.is_file():
        return False, ["missing kept.json"]
    try:
        agent = te.Open(agent_json)
        oracle = te.Open(oracle_json)
    except te.TableError as error:
        return False, ["open failed " + str(error)[:120]]
    agent_info = te.Inspect(agent)
    oracle_info = te.Inspect(oracle)
    if agent_info["values_digest"] != oracle_info["values_digest"]:
        reasons.append("values_digest")
    if agent_info["theme"] != oracle_info["theme"] or agent_info["density"] != oracle_info["density"]:
        reasons.append("theme or density")
    agent_html = payload_of(_read(workspace / "table.html"))
    oracle_html = payload_of(_read(oracle_dir / "table.html"))
    if agent_html != oracle_html:
        reasons.append("html payload")
    agent_csv = _read(workspace / "table.csv").replace("\r\n", "\n").strip()
    oracle_csv = _read(oracle_dir / "table.csv").replace("\r\n", "\n").strip()
    if agent_csv != oracle_csv:
        reasons.append("csv")
    if "$" in agent_csv:
        reasons.append("csv currency symbol")
    return not reasons, reasons


def execute(code: str, workspace: Path, timeout: float = 45) -> dict:
    """Run agent code with TableEngine calls recorded. Secrets are not inherited."""
    workspace.mkdir(parents=True, exist_ok=True)
    code_path = workspace / "_agent.py"
    calls_path = workspace / "_calls.json"
    bootstrap = workspace / "_bootstrap.py"
    code_path.write_text(code, encoding="utf-8", newline="\n")
    bootstrap.write_text(_BOOTSTRAP, encoding="utf-8", newline="\n")
    env = {key: value for key, value in os.environ.items() if not _secret(key)}
    env.pop("PYTHONSTARTUP", None)
    env.pop("PYTHONINSPECT", None)
    env["PYTHONPATH"] = str(ROOT / "python")
    env["TE_WORKSPACE"] = str(workspace)
    env["TE_PYTHONPATH"] = str(ROOT / "python")
    env["TE_CODE"] = str(code_path)
    env["TE_CALLS"] = str(calls_path)
    try:
        completed = subprocess.run(
            [sys.executable, str(bootstrap)],
            cwd=str(workspace),
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        stderr = completed.stderr or ""
        stdout = completed.stdout or ""
        status = completed.returncode
    except subprocess.TimeoutExpired as error:
        stderr = (error.stderr or b"") if isinstance(error.stderr, str) else ""
        if isinstance(error.stderr, bytes):
            stderr = error.stderr.decode("utf-8", errors="replace")
        stdout = ""
        status = 124
        stderr += "\nTIMEOUT"
    calls = []
    if calls_path.is_file():
        try:
            calls = list(json.loads(calls_path.read_text(encoding="utf-8")))
        except json.JSONDecodeError:
            calls = []
    return {
        "status": status,
        "stdout": stdout[-4000:],
        "stderr": stderr[-4000:],
        "calls": calls,
    }


def _secret(key: str) -> bool:
    upper = key.upper()
    return any(part in upper for part in ("TOKEN", "SECRET", "PASSWORD", "CREDENTIAL", "API_KEY", "AWS_", "OPENAI", "ANTHROPIC", "GITHUB"))


_BOOTSTRAP = r"""
import json, os, sys, traceback
from pathlib import Path
os.chdir(os.environ["TE_WORKSPACE"])
sys.path.insert(0, os.environ["TE_PYTHONPATH"])
import tableengine as te
log = []

def wrap(name):
    fn = getattr(te, name)
    def inner(*args, **kwargs):
        log.append(name)
        return fn(*args, **kwargs)
    setattr(te, name, inner)

for name in ("Table", "Update", "Inspect", "Render", "Save", "Open", "Export", "ColumnStyleParams", "InteractionParams", "UncertaintyStyleParams", "HierarchyStyleParams", "HeaderPathParams", "explain_agent_error"):
    wrap(name)
code = Path(os.environ["TE_CODE"]).read_text(encoding="utf-8")
status = 0
try:
    exec(compile(code, "agent.py", "exec"), {"__name__": "__main__"})
except SystemExit as exc:
    status = int(exc.code or 0)
except Exception:
    status = 1
    traceback.print_exc()
Path(os.environ["TE_CALLS"]).write_text(json.dumps(log), encoding="utf-8")
raise SystemExit(status)
"""


REFERENCE_SCRIPTS = {
    "T01": """
import polars as pl
import tableengine as te
frame = pl.DataFrame({"account": ["North", "South"], "amount": [18.5, None]})
table = te.Table(frame, theme="journal", title="Branch ledger", InteractionParams=te.InteractionParams(selection="multiple"))
te.Export(table, "table.html")
""",
    "T10": """
import json
import polars as pl
import tableengine as te
frame = pl.DataFrame({"amount": [12.5]})
try:
    te.Table(frame, ColumnStyleParams=te.ColumnStyleParams("amount", currency="USD", percent=True))
except te.TableError as error:
    code = str(error).split(":", 1)[0].strip()
    json.dump({"refused": True, "code": code}, open("result.json", "w", encoding="utf-8"))
""",
}


def selftest() -> None:
    from tasks import by_id

    tasks = by_id()
    with tempfile.TemporaryDirectory(prefix="te-pi-") as folder:
        root = Path(folder)
        good = root / "good"
        realize("T01", good)
        graded = score(tasks["T01"], good, ["Table", "Export"], "")
        if not graded["success"] or graded["provenance"] != "call":
            raise SystemExit("oracle T01 did not score as TableEngine success: " + json.dumps(graded))
        fake = root / "fake"
        fake.mkdir()
        (fake / "table.html").write_text("<table><td>North</td><td>18.5</td></table>", encoding="utf-8")
        fake_grade = score(tasks["T01"], fake, [], "")
        if fake_grade["success"] or fake_grade["attribution"] != "wrong_library":
            raise SystemExit("hand-written HTML was accepted: " + json.dumps(fake_grade))
        ran = execute(REFERENCE_SCRIPTS["T01"], root / "run01")
        ran_grade = score(tasks["T01"], root / "run01", ran["calls"], ran["stderr"])
        if ran["status"] != 0 or not ran_grade["success"]:
            raise SystemExit("reference T01 failed " + json.dumps({"run": ran, "grade": ran_grade})[:1500])
        ran10 = execute(REFERENCE_SCRIPTS["T10"], root / "run10")
        grade10 = score(tasks["T10"], root / "run10", ran10["calls"], ran10["stderr"])
        if not grade10["success"]:
            raise SystemExit("reference T10 failed " + json.dumps({"run": ran10, "grade": grade10})[:1500])
        for task_id in ("T02", "T03", "T04", "T05", "T06", "T07", "T08", "T09", "T11"):
            dest = root / task_id
            realize(task_id, dest)
            calls = list(tasks[task_id]["required_calls"])
            graded = score(tasks[task_id], dest, calls, "")
            if not graded["success"]:
                raise SystemExit(task_id + " oracle failed " + json.dumps(graded))
        exact = payload_of((root / "T06" / "table.html").read_text(encoding="utf-8"))
        blob = json.dumps(exact)
        if "9007199254740993" not in blob:
            raise SystemExit("exact integer was not preserved in the payload")
        fragment = (root / "T08" / "fragment.html").read_text(encoding="utf-8")
        if fragment.lstrip().startswith("<!DOCTYPE") or 'TableEngineGrid.mount("ledger")' not in fragment:
            raise SystemExit("embed fragment did not match Render(embed=True)")
        try:
            te.Table(pl.DataFrame({"amount": [1.0]}), theme="light")
            raise SystemExit("theme light was accepted")
        except te.TableError as error:
            if _code_of(str(error)) != "THEME_UNKNOWN":
                raise SystemExit("theme light raised " + str(error))
    print("prompt-intelligence verifier ok")


if __name__ == "__main__":
    selftest()
