"""Workspace-jailed code tools for the coding conditions.

The jail is a harness control. It is not an MCP tool and it does not parse
model prose into a tool call.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

PREAMBLE = r"""
import importlib.abc
import os
import sys

_root = os.path.abspath(os.environ["TE_SANDBOX_ROOT"])
_allow = [os.path.abspath(item) for item in os.environ.get("TE_SANDBOX_ALLOW", "").split("|") if item]
_block = os.environ.get("TE_BLOCK_TABLEENGINE") == "1"
_real_open = open

def _allowed(path):
    path = os.path.abspath(path)
    if path == _root or path.startswith(_root + os.sep):
        return True
    for extra in _allow:
        if path == extra or path.startswith(extra + os.sep):
            return True
    stdlib = os.path.abspath(os.path.dirname(os.__file__))
    prefix = os.path.abspath(sys.prefix)
    if path.startswith(stdlib + os.sep) or path.startswith(prefix + os.sep):
        return True
    return False

def _guard_open(file, *args, **kwargs):
    if isinstance(file, int):
        return _real_open(file, *args, **kwargs)
    if not _allowed(str(file)):
        raise PermissionError("PATH_REFUSED: " + str(file))
    return _real_open(file, *args, **kwargs)

builtins_open = __builtins__["open"] if isinstance(__builtins__, dict) else __builtins__.open
if isinstance(__builtins__, dict):
    __builtins__["open"] = _guard_open
else:
    __builtins__.open = _guard_open

if _block:
    class _BlockTableEngine(importlib.abc.MetaPathFinder):
        def find_spec(self, name, path, target=None):
            if name == "tableengine" or name.startswith("tableengine."):
                raise ImportError("TableEngine is not available in this environment")
            return None
    sys.meta_path.insert(0, _BlockTableEngine())
"""


def _child_env() -> dict[str, str]:
    blocked = ("TOKEN", "SECRET", "PASSWORD", "CREDENTIAL", "API_KEY", "AWS_", "OPENAI", "ANTHROPIC", "GITHUB")
    kept = {}
    for key, value in os.environ.items():
        upper = key.upper()
        if any(word in upper for word in blocked):
            continue
        kept[key] = value
    for key in ("PYTHONSTARTUP", "PYTHONINSPECT", "PYTHONPATH"):
        kept.pop(key, None)
    return kept


def _inside(root: Path, relative: str) -> Path:
    if not relative or relative.startswith(("/", "\\")) or ":" in relative:
        raise PermissionError("PATH_REFUSED: " + relative)
    candidate = (root / relative).resolve()
    if candidate != root and root not in candidate.parents:
        raise PermissionError("PATH_REFUSED: " + relative)
    return candidate


class Sandbox:
    def __init__(self, root: Path, *, block_tableengine: bool, pythonpath: str, allow: list[Path], python: str | None = None):
        self.root = root
        self.block_tableengine = block_tableengine
        self.pythonpath = pythonpath
        self.allow = allow
        self.python = python or sys.executable
        self.root.mkdir(parents=True, exist_ok=True)

    def write_text(self, relative: str, content: str) -> dict:
        if not isinstance(content, str) or len(content) > 200_000:
            return {"ok": False, "error": "SPEC_BOUND: content"}
        try:
            path = _inside(self.root, relative)
        except PermissionError as error:
            return {"ok": False, "error": str(error)}
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return {"ok": True, "path": path.name, "bytes": path.stat().st_size}

    def read_text(self, relative: str) -> dict:
        try:
            path = _inside(self.root, relative)
        except PermissionError as error:
            return {"ok": False, "error": str(error)}
        if not path.is_file():
            return {"ok": False, "error": "FILE_MISSING"}
        text = path.read_text(encoding="utf-8", errors="replace")
        truncated = len(text) > 8000
        return {"ok": True, "path": path.name, "text": text[:8000], "truncated": truncated}

    def list_workspace(self) -> dict:
        files = []
        for path in sorted(self.root.rglob("*")):
            if path.is_file():
                files.append({"path": str(path.relative_to(self.root)).replace("\\", "/"), "bytes": path.stat().st_size})
        return {"ok": True, "files": files[:100]}

    def run_python(self, code: str) -> dict:
        if not isinstance(code, str) or len(code) > 60_000:
            return {"ok": False, "error": "SPEC_BOUND: code"}
        program = PREAMBLE + "\n" + code
        env = _child_env()
        env["PYTHONPATH"] = self.pythonpath
        env.pop("PYTHONNOUSERSITE", None)
        env["TE_SANDBOX_ROOT"] = str(self.root)
        env["TE_SANDBOX_ALLOW"] = "|".join(str(path) for path in self.allow)
        env["TE_BLOCK_TABLEENGINE"] = "1" if self.block_tableengine else "0"
        try:
            completed = subprocess.run(
                [self.python, "-c", program],
                cwd=self.root,
                env=env,
                capture_output=True,
                text=True,
                timeout=45,
            )
        except subprocess.TimeoutExpired:
            return {"ok": False, "error": "TIMEOUT"}
        return {
            "ok": completed.returncode == 0,
            "exit_code": completed.returncode,
            "stdout": completed.stdout[-4000:],
            "stderr": completed.stderr[-4000:],
        }


def search_readme(readme: Path, query: str) -> dict:
    """Return at most two heading sections. The caller does not receive the whole file."""
    if not isinstance(query, str) or not query.strip():
        return {"ok": False, "error": "SPEC_FIELD: query"}
    text = readme.read_text(encoding="utf-8")
    sections = []
    current = ["(preamble)"]
    body: list[str] = []
    for line in text.splitlines():
        if line.startswith("#"):
            if body:
                sections.append((current[-1], "\n".join(body)))
            current.append(line.strip("# ").strip())
            body = [line]
        else:
            body.append(line)
    if body:
        sections.append((current[-1], "\n".join(body)))
    needles = [token for token in query.lower().split() if len(token) > 2][:8]
    scored = []
    for title, section in sections:
        haystack = (title + "\n" + section).lower()
        score = sum(1 for token in needles if token in haystack)
        if score:
            scored.append((score, title, section))
    scored.sort(key=lambda item: (-item[0], item[1]))
    chosen = []
    for _, title, section in scored[:2]:
        chosen.append({"heading": title, "text": section[:4000], "truncated": len(section) > 4000})
    return {"ok": True, "query": query, "sections": chosen, "returned": len(chosen)}


def read_skill(skill_dir: Path, relative: str) -> dict:
    if not isinstance(relative, str) or not relative.strip():
        relative = "SKILL.md"
    relative = relative.replace("\\", "/").lstrip("/")
    if relative.startswith("..") or "/../" in f"/{relative}":
        return {"ok": False, "error": "PATH_REFUSED"}
    path = (skill_dir / relative).resolve()
    if skill_dir.resolve() not in path.parents and path != skill_dir.resolve():
        return {"ok": False, "error": "PATH_REFUSED"}
    if path.suffix.lower() != ".md" or not path.is_file():
        return {"ok": False, "error": "FILE_MISSING"}
    text = path.read_text(encoding="utf-8")
    return {"ok": True, "path": relative, "text": text[:8000], "truncated": len(text) > 8000, "bytes": len(text)}
