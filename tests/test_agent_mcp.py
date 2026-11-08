"""In-process and stdio checks for the optional MCP server."""
import asyncio
import json
import os
import sys
from pathlib import Path
import tableengine as te

import pytest

pytest.importorskip("mcp")
from mcp import Client
from mcp.client.stdio import StdioServerParameters

from tableengine.mcp_server import build_server

ROOT = Path(__file__).resolve().parents[1]
TOOLS = {
    "discover_capabilities", "get_parameters", "get_example", "validate_table",
    "render_table", "inspect_table", "save_table", "open_table", "embed_table",
    "explain_error",
}


def _payload(result):
    if result.structured_content:
        return result.structured_content
    text = result.content[0].text
    start = text.find("{")
    if start < 0:
        raise AssertionError(text[:300])
    return json.loads(text[start:])


def test_mcp_tools_resources_and_a_real_refusal(tmp_path):
    async def run():
        async with Client(build_server()) as client:
            tools = await client.list_tools()
            assert {tool.name for tool in tools.tools} == TOOLS
            resources = await client.list_resources()
            uris = {str(item.uri) for item in resources.resources}
            assert "tableengine://contracts/scientific" in uris
            assert "tableengine://limitations" in uris
            prompts = await client.list_prompts()
            assert {item.name for item in prompts.prompts} == {
                "create_analytical_table", "customize_existing_table",
                "diagnose_failed_specification", "prepare_embedded_table",
            }
            found = _payload(await client.call_tool("discover_capabilities", {"task": "freeze the identifier column"}))
            assert found["matches"][0]["id"] == "table.pin"
            params = _payload(await client.call_tool("get_parameters", {"constructor": "InteractionParams"}))
            assert "editable" in {item["name"] for item in params["parameters"]}
            example = _payload(await client.call_tool("get_example", {"example_id": "11_financial", "language": "python"}))
            assert "ColumnStyleParams" in example["body"]
            assert example["truncated"] is False
            refused = await client.call_tool("validate_table", {"spec": {
                "columns": {"amount": [1.5]},
                "column_style": [{"column": "amount", "currency": "USD", "percent": True}],
            }, "language": "python"})
            assert refused.is_error is True
            assert "FORMAT_CONFLICT" in refused.content[0].text
            admitted = _payload(await client.call_tool("inspect_table", {"spec": {
                "columns": {"account": ["Cash", "Fees"], "amount": [12.5, None]},
                "column_kinds": {"account": "character", "amount": "number"},
            }, "language": "python"}))
            assert admitted["inspect"]["nrow"] == 2
            assert admitted["preview"]["admitted_preview"][1]["amount"] is None
            assert admitted["preview"]["truncated"] is False
            rendered = _payload(await client.call_tool("render_table", {
                "spec": {"columns": {"account": ["Cash"], "amount": [12.5]}},
                "filename": "preview.html",
                "workspace": str(tmp_path),
                "language": "python",
            }))
            assert rendered["body_returned"] is False
            assert "DOCTYPE" not in json.dumps(rendered)
            assert Path(rendered["path"]).is_file()
            assert rendered["bytes"] > 1000
            explained = _payload(await client.call_tool("explain_error", {"message": "THEME_UNKNOWN"}))
            assert explained["known"] is True
            outside = await client.call_tool("render_table", {
                "spec": {"columns": {"amount": [1]}},
                "filename": "../escape.html",
                "workspace": str(tmp_path),
                "language": "python",
            })
            assert outside.is_error is True
            assert "PATH_REFUSED" in outside.content[0].text
            saved = _payload(await client.call_tool("save_table", {
                "spec": {"columns": {"account": ["Cash", "Fees"], "amount": [12.5, None]}, "column_kinds": {"account": "character", "amount": "number"}, "theme": "journal"},
                "filename": "kept.json",
                "workspace": str(tmp_path),
                "language": "python",
            }))
            assert saved["body_returned"] is False
            assert "columns" not in saved
            opened = _payload(await client.call_tool("open_table", {
                "filename": "kept.json",
                "workspace": str(tmp_path),
                "language": "python",
            }))
            assert opened["kind"] == "table"
            assert opened["inspect"]["values_digest"] == saved["inspect"]["values_digest"]
            assert opened["preview"]["admitted_preview"][1]["amount"] is None
            embedded = _payload(await client.call_tool("embed_table", {
                "spec": {"columns": {"account": ["Cash"], "amount": [12.5]}},
                "filename": "fragment.html",
                "workspace": str(tmp_path),
                "element_id": "ledger",
                "language": "python",
            }))
            assert embedded["embed"] is True
            assert embedded["standalone"] is False
            assert embedded["id"] == "ledger"
            assert embedded["body_returned"] is False
            assert embedded["assets"]["enterprise"] is False
            assert "TableEngineGrid" not in json.dumps(embedded)
            fragment = Path(embedded["path"]).read_text(encoding="utf-8")
            assert not fragment.startswith("<!DOCTYPE")
            assert "ledger" in fragment

    asyncio.run(run())


def test_mcp_stdio_subprocess_lists_tools():
    env = os.environ.copy()
    env["PYTHONPATH"] = str(Path(te.__file__).resolve().parent.parent)

    async def run():
        params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "tableengine.mcp_server"],
            env=env,
            cwd=str(ROOT),
        )
        async with Client(params) as client:
            tools = await client.list_tools()
            assert {tool.name for tool in tools.tools} == TOOLS
            found = _payload(await client.call_tool("discover_capabilities", {"task": "disable editing"}))
            assert found["matches"][0]["id"] == "table.interaction"

    asyncio.run(run())
