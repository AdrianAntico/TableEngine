"""Capability coverage, persistence, embedding, and one mounted page."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
import tableengine as te
from tableengine.agent.runner import apply_spec, run_spec
from tableengine.core import TableError

ROOT = Path(__file__).resolve().parents[1]
BROWSER = __import__("runpy").run_path(str(ROOT / "dev/checks/browser_runtime.py"))["browser_executable"]
LEDGER = {
    "columns": {"account": ["Cash", "Fees"], "amount": [12.5, None]},
    "column_kinds": {"account": "character", "amount": "number"},
    "title": "Branch ledger",
    "theme": "journal",
}


def _env() -> dict:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(Path(te.__file__).resolve().parent.parent)
    env.pop("PYTHONSTARTUP", None)
    env.pop("PYTHONINSPECT", None)
    for key in list(env):
        upper = key.upper()
        if any(token in upper for token in ("TOKEN", "SECRET", "PASSWORD", "CREDENTIAL", "API_KEY", "AWS_", "OPENAI", "ANTHROPIC", "GITHUB")):
            env.pop(key, None)
    return env


def test_generated_guide_manifest_and_coverage_matrix_match():
    for script in (
        "dev/tools/render_agent_guide.py",
        "dev/tools/build_agent_manifest.py",
        "dev/tools/render_agent_coverage.py",
    ):
        completed = subprocess.run(
            [sys.executable, script, "--check"],
            cwd=ROOT,
            env=_env(),
            capture_output=True,
            text=True,
            timeout=120,
        )
        assert completed.returncode == 0, script + "\n" + completed.stdout + completed.stderr
    matrix = json.loads((ROOT / "docs" / "AGENT-COVERAGE-MATRIX.json").read_text(encoding="utf-8"))
    assert matrix["totals"]["covered"] == matrix["totals"]["capabilities"]
    assert matrix["totals"]["capabilities"] == len(matrix["capabilities"])
    assert {"save_table", "open_table", "embed_table"} <= set(matrix["mcp_tools"])
    for row in matrix["capabilities"]:
        assert row["status"] == "covered"
        assert row["mcp"] or row["mcp_alternative"]
        assert row["deterministic_test"]
        assert row["documentation"]


def test_style_specification_reaches_the_constructors():
    table = apply_spec({
        "columns": {"rate": [0.1, 0.2]},
        "column_kinds": {"rate": "number"},
        "title": "Rates",
        "title_style": {"fontSize": 24, "color": "#112233"},
        "text_style": {"fontSize": 16},
        "header_style": {"fill": "#F7F1E5"},
        "cell_style": {"row": 1, "column": "rate", "fill": "#FEF3C7"},
        "conditional": {"column": "rate", "comparison": "gt", "value": 0.15, "fill": "#FF6E76"},
        "footnote_style": {"text": "Rates were supplied."},
        "annotation": {"text": "The cutoff was supplied."},
    })
    assert table["presentation"]["TitleStyleParams"]["fontSize"] == 24
    assert len(table["presentation"]["ConditionalStyleParams"]) == 1
    assert table["presentation"]["FootnoteStyleParams"][0]["text"] == "Rates were supplied."
    assert table["presentation"]["AnnotationStyleParams"][0]["text"] == "The cutoff was supplied."
    direct = te.Table(
        __import__("polars").DataFrame({"rate": [0.1, 0.2]}),
        title="Rates",
        TitleStyleParams=te.TitleStyleParams(fontSize=24, color="#112233"),
        ConditionalStyleParams=te.ConditionalStyleParams("rate", "gt", 0.15, fill="#FF6E76"),
    )
    assert table["values_digest"] == direct["values_digest"]
    with pytest.raises(TableError, match="FOOTNOTE_CONFLICT"):
        apply_spec({
            "columns": {"rate": [0.1]},
            "footnotes": ["A"],
            "footnote_style": {"text": "B"},
        })
    with pytest.raises(TableError, match="CONDITIONAL_AUTHORITY"):
        apply_spec({
            "columns": {"rate": [0.1]},
            "conditional": {"column": "rate", "comparison": "significant", "value": 1},
        })
    with pytest.raises(TableError, match="TITLE_CONFLICT"):
        apply_spec({
            "columns": {"rate": [0.1]},
            "title": "Rates",
            "title_style": {"text": "Other"},
        })


def test_save_open_embed_delegate_and_keep_values(tmp_path):
    spec = {
        "columns": {"n": ["9007199254740993", None], "amount": [12.5, None]},
        "column_kinds": {"n": "integer", "amount": "number"},
        "theme": "journal",
    }
    saved = run_spec(spec, "python", mode="save", workspace=tmp_path, filename="kept.json")
    table = apply_spec(spec)
    direct = tmp_path / "direct.json"
    te.Save(table, direct)
    assert Path(saved["path"]).read_bytes() == direct.read_bytes()
    assert saved["body_returned"] is False
    opened = run_spec({}, "python", mode="open", workspace=tmp_path, filename="kept.json")
    assert opened["kind"] == "table"
    assert opened["inspect"]["values_digest"] == saved["inspect"]["values_digest"]
    assert opened["inspect"]["theme"] == "journal"
    assert opened["preview"]["admitted_preview"][0]["n"] == 9007199254740993
    assert opened["preview"]["admitted_preview"][1]["n"] is None
    assert opened["preview"]["admitted_preview"][1]["amount"] is None
    with pytest.raises(TableError, match="FILE_EXISTS"):
        run_spec(spec, "python", mode="save", workspace=tmp_path, filename="kept.json")
    with pytest.raises(TableError, match="TABLE_JSON"):
        run_spec({}, "python", mode="open", workspace=tmp_path, filename="missing.json")
    with pytest.raises(TableError, match="PATH_REFUSED"):
        run_spec(spec, "python", mode="save", workspace=tmp_path, filename="../kept.json")
    (tmp_path / "broken.json").write_text("not-json", encoding="utf-8")
    with pytest.raises(TableError, match="TABLE_JSON"):
        run_spec({}, "python", mode="open", workspace=tmp_path, filename="broken.json")
    theme_path = tmp_path / "theme.json"
    te.Save(te.ThemeParams(name="clinic", extends="journal"), theme_path)
    theme = run_spec({}, "python", mode="open", workspace=tmp_path, filename="theme.json")
    assert theme["kind"] == "theme"
    assert theme["name"] == "clinic"
    assert theme["extends"] == "journal"
    assert theme["body_returned"] is False
    embedded = run_spec(LEDGER, "python", mode="embed", workspace=tmp_path, filename="fragment.html", element_id="ledger")
    fragment = Path(embedded["path"]).read_text(encoding="utf-8")
    expected = te.Render(apply_spec(LEDGER), embed=True, id="ledger")
    assert fragment.rstrip("\n") == expected.rstrip("\n")
    assert not fragment.startswith("<!DOCTYPE")
    assert embedded["embed"] is True
    assert embedded["standalone"] is False
    assert embedded["id"] == "ledger"
    assert embedded["assets"]["version"] == "36.3.0"
    assert embedded["assets"]["enterprise"] is False
    assert Path(embedded["assets"]["script"]).is_file()
    assert "TableEngineGrid" not in json.dumps(embedded)
    assert embedded["bytes"] < 200000
    with pytest.raises(TableError, match="SPEC_FIELD: element_id"):
        run_spec(LEDGER, "python", mode="embed", workspace=tmp_path, filename="other.html", element_id="1bad")
    with pytest.raises(TableError, match="PATH_REFUSED"):
        run_spec(LEDGER, "python", mode="embed", workspace=tmp_path, filename="../fragment.html", element_id="ledger")


def test_r_runner_save_open_and_embed(tmp_path, monkeypatch):
    library = os.environ.get("TABLEENGINE_R_LIBRARY")
    if not library:
        pytest.skip("TABLEENGINE_R_LIBRARY is not set")
    monkeypatch.setenv("TABLEENGINE_R_LIBRARY", library)
    spec = {
        "columns": {"account": ["Cash", "Fees"], "amount": [12.5, None]},
        "column_kinds": {"account": "character", "amount": "number"},
        "theme": "journal",
    }
    saved = run_spec(spec, "r", mode="save", workspace=tmp_path, filename="kept.json")
    assert saved["ok"] is True
    assert saved["language"] == "r"
    assert saved["body_returned"] is False
    opened = run_spec({}, "r", mode="open", workspace=tmp_path, filename="kept.json")
    assert opened["kind"] == "table"
    assert opened["inspect"]["values_digest"] == saved["inspect"]["values_digest"]
    preview = opened["preview"]["admitted_preview"][1]["amount"]
    assert preview is None or (isinstance(preview, float) and preview != preview)
    embedded = run_spec(spec, "r", mode="embed", workspace=tmp_path, filename="fragment.html", element_id="ledger")
    assert embedded["embed"] is True
    assert embedded["standalone"] is False
    assert embedded["id"] == "ledger"
    assert embedded["body_returned"] is False
    fragment = Path(embedded["path"]).read_text(encoding="utf-8")
    assert not fragment.startswith("<!DOCTYPE")
    assert "ledger" in fragment


def _dump(page: Path) -> str:
    try:
        executable = BROWSER()
    except RuntimeError as exc:
        pytest.fail(str(exc))
    profile = page.parent / "chrome-profile"
    completed = subprocess.run(
        [
            str(executable), "--headless=new", "--no-sandbox", "--disable-gpu",
            "--disable-dev-shm-usage", f"--user-data-dir={profile}", "--no-first-run",
            "--virtual-time-budget=8000", "--dump-dom", page.as_uri(),
        ],
        capture_output=True,
        timeout=90,
    )
    text = completed.stdout.decode("utf-8", errors="replace")
    if completed.returncode != 0 or not text.strip():
        detail = completed.stderr.decode("utf-8", errors="replace")[-2000:]
        pytest.fail(f"browser exit {completed.returncode} produced no document\n{detail}")
    return text


def test_rendered_page_mounts(tmp_path):
    rendered = run_spec(LEDGER, "python", mode="render", workspace=tmp_path, filename="preview.html")
    page = Path(rendered["path"])
    assert page.stat().st_size > 1000
    assert rendered["body_returned"] is False
    text = _dump(page)
    assert 'data-te-ready="1"' in text
    assert 'data-renderer="ag-grid-community"' in text
    assert "36.3.0" in text
    assert "TableEngineGrid.mount" in text
    assert "Branch ledger" in text


def test_embed_fragment_mounts_with_grid_assets(tmp_path):
    embedded = run_spec(LEDGER, "python", mode="embed", workspace=tmp_path, filename="fragment.html", element_id="ledger")
    fragment = Path(embedded["path"]).read_text(encoding="utf-8")
    host = tmp_path / "host.html"
    style = Path(embedded["assets"]["style"]).read_text(encoding="utf-8")
    script = Path(embedded["assets"]["script"]).read_text(encoding="utf-8")
    boot = Path(embedded["assets"]["boot"]).read_text(encoding="utf-8")
    host.write_text(
        "<!DOCTYPE html><html><head><meta charset=\"utf-8\"><style>"
        + style
        + "</style></head><body><script>"
        + script
        + "</script><script>"
        + boot
        + "</script>"
        + fragment
        + "</body></html>",
        encoding="utf-8",
        newline="\n",
    )
    text = _dump(host)
    assert 'data-te-ready="1"' in text
    assert "TableEngineGrid.mount" in text
    assert "ledger" in text
    assert "Branch ledger" in text
