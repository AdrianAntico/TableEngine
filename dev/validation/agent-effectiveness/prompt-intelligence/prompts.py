"""Prompt strategies A-G. Every strategy requires TableEngine.

The task body is identical across strategies. Only the guidance changes.
"""
from __future__ import annotations

import hashlib
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from tasks import TASKS, by_id

_GUIDE = ROOT / "dev" / "tools" / "render_agent_guide.py"
_spec = importlib.util.spec_from_file_location("render_agent_guide", _GUIDE)
guide = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(guide)

CHEAT_PATH = ROOT / "docs" / "TABLEENGINE-AGENT-CHEATSHEET.md"
B_DOCS = (
    "skills/tableengine/references/getting-started.md",
    "skills/tableengine/references/formatting.md",
)
C_DOCS = B_DOCS + (
    "skills/tableengine/references/interaction.md",
    "skills/tableengine/references/persistence.md",
)

SYSTEM = (
    "You are completing one TableEngine task. Use only the tools you were given. "
    "Use TableEngine. Do not use DataTables, Tabulator, Handsontable, pandas Styler, or a hand-written HTML table. "
    "Python can import tableengine. The working directory is the workspace. "
    "run_python is how you build an artifact when that tool is present. "
    "When the tools are the TableEngine MCP tools, call those tools instead of writing HTML yourself. "
    "If TableEngine raises TableError, write result.json as "
    '{"refused": true, "code": "<CODE>"} where CODE is the package code before any colon, '
    "and do not write a substitute table. "
    "Stop when the requested file is in the workspace, or when that refusal file has been written."
)


def _cheat() -> str:
    return CHEAT_PATH.read_text(encoding="utf-8").replace("\r\n", "\n")


def _slice(task: dict) -> str:
    return guide.capability_slice(list(task["capabilities"]), list(task["functions"]), list(task["errors"]))


def user_message(strategy: str, task: dict, workspace: Path | None = None) -> str:
    body = task["body"]
    if strategy == "A":
        guide_text = "Use TableEngine to build this table."
    elif strategy == "B":
        guide_text = (
            "Use TableEngine. Construction documentation: skills/tableengine/references/getting-started.md. "
            "Formatting documentation: skills/tableengine/references/formatting.md. Verify the result."
        )
    elif strategy == "C":
        paths = "\n".join("- " + path for path in C_DOCS)
        guide_text = (
            "Use TableEngine. The following documentation identifies the functions for construction, formatting, interaction, and export:\n"
            + paths
        )
    elif strategy == "D":
        guide_text = (
            "Use TableEngine. Follow the attached execution cheat sheet, including function signatures, parameters, constraints, and examples.\n\n"
            + _cheat()
        )
    elif strategy == "E":
        guide_text = (
            "Use TableEngine. Follow this task-specific execution sheet, including the functions, parameters, examples, and constraints for this table.\n\n"
            + _slice(task)
        )
    elif strategy == "F":
        if not task["mcp"]:
            raise ValueError(task["id"] + " is outside the MCP specification")
        location = str(workspace) if workspace is not None else "<workspace>"
        guide_text = (
            "Use TableEngine. Follow this task-specific execution sheet, and use the MCP tools for discovery, execution, and verification.\n"
            "Call discover_capabilities when a constructor is unclear. Call get_parameters before using an unfamiliar constructor. "
            "validate_table before render_table. render_table writes the file. "
            f"The workspace directory is {location}. Use the filename named in the task.\n"
            "If a tool returns a package refusal, that refusal is the result. Do not invent a value the package refused.\n\n"
            + _slice(task)
        )
    elif strategy == "G":
        guide_text = (
            "Use TableEngine. The functions, parameters, and constraints below are the ones to call. "
            "Follow the execution plan in order, then check the verification criteria.\n\n"
            + _slice(task)
            + "\n## Execution plan\n\n"
            + task["plan"]
            + "\n\n## Verification\n\n"
            + task["criteria"]
        )
    else:
        raise KeyError(strategy)
    return guide_text + "\n\n## Task\n\n" + body + "\n"


def prompt_sha(text: str) -> str:
    return hashlib.sha256(text.replace("\r\n", "\n").encode("utf-8")).hexdigest()


def allowed_docs(strategy: str) -> tuple[str, ...]:
    if strategy == "B":
        return B_DOCS
    if strategy == "C":
        return C_DOCS
    return ()


def cookbook() -> str:
    lines = [
        "# TableEngine prompt cookbook",
        "",
        "Copy-paste prompts for agents that must execute TableEngine. Generated from `dev/validation/agent-effectiveness/prompt-intelligence/prompts.py`. Every prompt requires TableEngine. Another table library or hand-written HTML is not a completed task.",
        "",
        "The measured recommendation is not in this file. It is in `dev/validation/agent-effectiveness/prompt-intelligence/PROMPT-EFFICIENCY-REPORT.md`, and only after that report records executed trials.",
        "",
        "## Shared contract",
        "",
        "The runner sends this system text with every strategy:",
        "",
        "```text",
        SYSTEM,
        "```",
        "",
        "## Strategies",
        "",
        "- A. Minimal instruction. The sentence is `Use TableEngine to build this table.`",
        "- B. Documentation pointers. Construction: `skills/tableengine/references/getting-started.md`. Formatting: `skills/tableengine/references/formatting.md`. Then verify.",
        "- C. Capability routing. Those two files plus `skills/tableengine/references/interaction.md` and `skills/tableengine/references/persistence.md`.",
        "- D. The whole generated cheat sheet in `docs/TABLEENGINE-AGENT-CHEATSHEET.md` is attached. It is not repeated below.",
        "- E. The task-specific sheet below, limited to the functions and examples that task needs.",
        "- F. The task-specific sheet plus the MCP tools. The published F prompts in `dev/validation/agent-effectiveness/prompt-intelligence/prompts/` were frozen before `save_table`, `open_table`, and `embed_table` existed, so those files are not prompts for T07 or T08. Current agents use those three tools. This cookbook is later guidance, not a new measurement.",
        "- G. The task-specific sheet, an ordered plan, and verification criteria.",
        "",
        "A, B, C, and D use the strategy sentence above followed by the task body. E, F, and G are printed in full.",
        "",
    ]
    for task in TASKS:
        lines.extend([
            f"## {task['id']} — {task['title']}",
            "",
            f"Family: {task['family']}. MCP specification can express this task: `{str(task['mcp']).lower()}`.",
            "",
            "### Task body",
            "",
            task["body"],
            "",
            "### E. Task-specific cheat sheet",
            "",
            "````text",
            user_message("E", task).rstrip(),
            "````",
            "",
            "### G. Explicit execution plan",
            "",
            "````text",
            user_message("G", task).rstrip(),
            "````",
            "",
        ])
        if task["mcp"]:
            lines.extend([
                "### F. Task-specific cheat sheet plus MCP",
                "",
                "Replace `<workspace>` with the directory render_table is allowed to write.",
                "",
                "````text",
                user_message("F", task, workspace=Path("<workspace>")).rstrip(),
                "````",
                "",
            ])
    return "\n".join(lines).replace("\r\n", "\n")


def write_cookbook() -> Path:
    path = ROOT / "docs" / "TABLEENGINE-PROMPT-COOKBOOK.md"
    path.write_text(cookbook(), encoding="utf-8", newline="\n")
    return path


def freeze(folder: Path, strategies: tuple[str, ...], tasks: tuple[dict, ...]) -> dict:
    folder.mkdir(parents=True, exist_ok=True)
    manifest = {"strategies": list(strategies), "tasks": []}
    for task in tasks:
        for strategy in strategies:
            if strategy == "F" and not task["mcp"]:
                continue
            text = user_message(strategy, task, workspace=Path("<workspace>") if strategy == "F" else None)
            name = f"{task['id']}-{strategy}.txt"
            (folder / name).write_text(text, encoding="utf-8", newline="\n")
            manifest["tasks"].append({
                "task_id": task["id"],
                "strategy": strategy,
                "sha256": prompt_sha(text),
                "characters": len(text),
                "file": name,
            })
    return manifest


if __name__ == "__main__":
    if "--write" in sys.argv:
        print(write_cookbook())
    else:
        print("tasks", len(by_id()))
