"""Locks the generated agent guide and the TableEngine-only prompt verifier."""
import os
import subprocess
import sys
from pathlib import Path
import tableengine as te

ROOT = Path(__file__).resolve().parents[1]


def _env() -> dict:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(Path(te.__file__).resolve().parent.parent)
    env.pop("PYTHONSTARTUP", None)
    env.pop("PYTHONINSPECT", None)
    return env


def test_agent_guide_matches_the_implementation():
    completed = subprocess.run(
        [sys.executable, "dev/tools/render_agent_guide.py", "--check"],
        cwd=ROOT,
        env=_env(),
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert completed.returncode == 0, completed.stdout + completed.stderr
    sheet = (ROOT / "docs" / "TABLEENGINE-AGENT-CHEATSHEET.md").read_text(encoding="utf-8")
    routes = (ROOT / "docs" / "AGENT-CAPABILITY-ROUTES.md").read_text(encoding="utf-8")
    assert "object at 0x" not in sheet
    assert "def Table" not in sheet
    assert "Table(" in sheet
    assert "TABLEENGINE-AGENT-CHEATSHEET.md" in routes


def test_prompt_verifier_and_cookbook():
    completed = subprocess.run(
        [sys.executable, "dev/validation/agent-effectiveness/prompt-intelligence/runner.py", "selftest"],
        cwd=ROOT,
        env=_env(),
        capture_output=True,
        text=True,
        timeout=180,
    )
    assert completed.returncode == 0, completed.stdout + completed.stderr
    assert "prompt-intelligence verifier ok" in completed.stdout
    assert "prompt strategies ok" in completed.stdout
