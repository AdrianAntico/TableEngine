"""Bridge published MCP tools, resources, and prompts to Ollama function tools.

The bridge does not implement a table engine. It forwards the model's native
tool calls to the installed TableEngine MCP server.
"""
from __future__ import annotations

import asyncio
import json
import os
import sys

READ_RESOURCE = {
    "type": "function",
    "function": {
        "name": "read_mcp_resource",
        "description": "Read one published MCP resource by its exact URI. This is the MCP resources/read operation.",
        "parameters": {
            "type": "object",
            "properties": {"uri": {"type": "string"}},
            "required": ["uri"],
        },
    },
}
GET_PROMPT = {
    "type": "function",
    "function": {
        "name": "get_mcp_prompt",
        "description": "Fetch one published MCP prompt. This is the MCP prompts/get operation. It does not approve a write.",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "arguments": {"type": "object"},
            },
            "required": ["name"],
        },
    },
}


def _ollama_tool(tool) -> dict:
    schema = getattr(tool, "inputSchema", None) or {"type": "object", "properties": {}}
    return {
        "type": "function",
        "function": {
            "name": tool.name,
            "description": tool.description or tool.name,
            "parameters": schema,
        },
    }


def _text_result(result) -> str:
    if getattr(result, "structured_content", None):
        return json.dumps(result.structured_content, default=str)
    parts = []
    for block in getattr(result, "content", None) or []:
        text = getattr(block, "text", None)
        if text:
            parts.append(text)
    return "\n".join(parts)


class McpSession:
    def __init__(self, pythonpath: str, cwd: str, python: str | None = None):
        self.pythonpath = pythonpath
        self.cwd = cwd
        self.python = python or sys.executable
        self._client = None
        self._context = None
        self.tool_names: list[str] = []
        self.resource_uris: list[str] = []
        self.prompt_names: list[str] = []
        self.ollama_tools: list[dict] = []

    async def start(self) -> None:
        from mcp import Client
        from mcp.client.stdio import StdioServerParameters

        env = os.environ.copy()
        env["PYTHONPATH"] = self.pythonpath
        env.pop("PYTHONNOUSERSITE", None)
        params = StdioServerParameters(
            command=self.python,
            args=["-m", "tableengine.mcp_server"],
            env=env,
            cwd=self.cwd,
        )
        self._context = Client(params)
        self._client = await self._context.__aenter__()
        tools = await self._client.list_tools()
        resources = await self._client.list_resources()
        prompts = await self._client.list_prompts()
        self.tool_names = [tool.name for tool in tools.tools]
        self.resource_uris = [str(item.uri) for item in resources.resources]
        self.prompt_names = [item.name for item in prompts.prompts]
        self.ollama_tools = [_ollama_tool(tool) for tool in tools.tools] + [READ_RESOURCE, GET_PROMPT]

    async def stop(self) -> None:
        if self._context is not None:
            await self._context.__aexit__(None, None, None)
        self._client = None
        self._context = None

    async def call(self, name: str, arguments: dict) -> dict:
        if self._client is None:
            return {"ok": False, "error": "MCP server is not running"}
        try:
            if name == "read_mcp_resource":
                uri = str((arguments or {}).get("uri") or "")
                if uri not in self.resource_uris:
                    return {"ok": False, "error": "RESOURCE_UNKNOWN", "published": self.resource_uris}
                result = await self._client.read_resource(uri)
                chunks = []
                for item in getattr(result, "contents", None) or []:
                    chunks.append(getattr(item, "text", None) or "")
                text = "\n".join(chunks) or _text_result(result)
                return {"ok": True, "uri": uri, "text": text[:8000], "truncated": len(text) > 8000}
            if name == "get_mcp_prompt":
                prompt_name = str((arguments or {}).get("name") or "")
                if prompt_name not in self.prompt_names:
                    return {"ok": False, "error": "PROMPT_UNKNOWN", "published": self.prompt_names}
                raw_args = (arguments or {}).get("arguments") or {}
                if not isinstance(raw_args, dict):
                    return {"ok": False, "error": "SPEC_FIELD: arguments"}
                string_args = {str(key): str(value) for key, value in raw_args.items()}
                result = await self._client.get_prompt(prompt_name, string_args)
                messages = []
                for message in getattr(result, "messages", None) or []:
                    content = getattr(message, "content", None)
                    messages.append(getattr(content, "text", None) or str(content))
                text = "\n".join(messages)
                return {"ok": True, "name": prompt_name, "text": text[:8000], "truncated": len(text) > 8000}
            if name not in self.tool_names:
                return {"ok": False, "error": "TOOL_UNKNOWN", "published": self.tool_names}
            result = await self._client.call_tool(name, arguments or {})
            text = _text_result(result)
            return {
                "ok": not bool(getattr(result, "is_error", False)),
                "is_error": bool(getattr(result, "is_error", False)),
                "text": text[:8000],
                "truncated": len(text) > 8000,
            }
        except Exception as error:  # noqa: BLE001 - return the failure to the model
            return {"ok": False, "error": type(error).__name__, "message": str(error)[:1000]}


def run_sync(coro):
    return asyncio.run(coro)
