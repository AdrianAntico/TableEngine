"""Optional local MCP server. Importing tableengine does not import this module.

    python -m tableengine.mcp_server
"""
from __future__ import annotations

import json

def _guidance(error: Exception) -> str:
    from tableengine import explain_agent_error

    return json.dumps({
        "ok": False,
        "message": str(error),
        "guidance": explain_agent_error(str(error)),
    }, default=str)


def _compact_manifest() -> dict:
    from tableengine.agent.search import agent_manifest

    manifest = agent_manifest()
    capabilities = []
    for item in manifest["capabilities"]:
        kept = {key: value for key, value in item.items() if key not in {"python", "r"}}
        capabilities.append(kept)
    return {
        "contract": manifest["contract"],
        "package_version": manifest["package_version"],
        "themes": manifest["themes"],
        "scientific": manifest["scientific"],
        "limitations": manifest["limitations"],
        "capabilities": capabilities,
    }


def build_server():
    """Construct the stdio server. Requires the optional mcp package."""
    try:
        from mcp.server import MCPServer
        from mcp.server.mcpserver.exceptions import ToolError
        from mcp.types import ToolAnnotations
    except ImportError as error:
        raise ImportError("TableEngine MCP is optional. Install it with: pip install 'tableengine[agent]'") from error

    from tableengine import explain_agent_error, table_discover
    from tableengine.agent.search import agent_manifest, examples, parameters
    from tableengine.agent.runner import run_spec
    from tableengine.core import TableError

    read_only = ToolAnnotations(read_only_hint=True, open_world_hint=False)
    preview = ToolAnnotations(read_only_hint=False, destructive_hint=False, idempotent_hint=False, open_world_hint=False)
    mcp = MCPServer(
        "TableEngine",
        instructions=(
            "Local tools for an installed TableEngine. They call the package. "
            "They do not estimate, aggregate, or approve a proposal. "
            "Choose language python or r. A Python result is not an R result."
        ),
    )

    def refuse(error: Exception):
        raise ToolError(_guidance(error)) from error

    @mcp.tool(annotations=read_only)
    def discover_capabilities(task: str, limit: int = 5) -> dict:
        """Find TableEngine workflows for a task. Returns public functions and constructors."""
        try:
            found = table_discover(task, limit=limit)
        except TableError as error:
            refuse(error)
        return {
            "query": found["query"],
            "matches": found["matches"],
            "example_id": None if not found["example"] else found["example"]["id"],
        }

    @mcp.tool(annotations=read_only)
    def get_parameters(constructor: str) -> dict:
        """Arguments, defaults, and the constructor summary."""
        found = parameters()["constructors"]
        if constructor not in found:
            refuse(TableError("SPEC_FIELD: " + constructor))
        return {"constructor": constructor, **found[constructor]}

    @mcp.tool(annotations=read_only)
    def get_example(example_id: str, language: str = "python") -> dict:
        """One runnable installed example in python or r."""
        if language not in {"python", "r"}:
            refuse(TableError("SPEC_FIELD: language"))
        found = examples()["examples"]
        if example_id in found:
            body = found[example_id][language]
        else:
            # Discovery exposes the maintained inline capability example. Both
            # these IDs and indexed complete programs are retrievable.
            from tableengine.agent.search import agent_manifest
            capability = next((c for c in agent_manifest()["capabilities"] if c["id"] == example_id), None)
            if capability is None or not isinstance(capability.get(language), str):
                refuse(TableError("EXAMPLE_UNKNOWN: " + example_id))
            body = capability[language]
        truncated = len(body) > 12000
        return {
            "id": example_id,
            "language": language,
            "body": body[:12000],
            "truncated": truncated,
        }

    @mcp.tool(annotations=read_only)
    def validate_table(spec: dict, language: str = "python") -> dict:
        """Admit a typed table specification. No file is written and no cells are returned."""
        try:
            if len(json.dumps(spec)) > 256000:
                raise TableError("SPEC_BOUND: specification")
            result = run_spec(spec, language, mode="validate")
        except (TableError, OSError, TimeoutError) as error:
            refuse(error)
        return result

    @mcp.tool(annotations=read_only)
    def inspect_table(spec: dict, language: str = "python") -> dict:
        """Return counts, types, and at most five admitted values."""
        try:
            if len(json.dumps(spec)) > 256000:
                raise TableError("SPEC_BOUND: specification")
            return run_spec(spec, language, mode="inspect")
        except (TableError, OSError, TimeoutError) as error:
            refuse(error)

    @mcp.tool(annotations=preview)
    def render_table(spec: dict, filename: str, workspace: str, language: str = "python", overwrite: bool = False) -> dict:
        """Write one html or csv preview inside the named workspace. spec is required: an object with columns and column_kinds. filename is a single file name such as table.html. Discover the fields before rendering when they are not already known. The response contains the path and Inspect, not the document."""
        try:
            if len(json.dumps(spec)) > 256000:
                raise TableError("SPEC_BOUND: specification")
            return run_spec(spec, language, mode="render", workspace=workspace, filename=filename, overwrite=overwrite)
        except (TableError, OSError, TimeoutError) as error:
            refuse(error)

    @mcp.tool(annotations=preview)
    def save_table(spec: dict, filename: str, workspace: str, language: str = "python", overwrite: bool = False) -> dict:
        """Write one canonical JSON file by calling Save. filename is a single .json name in the workspace. The response is the path and Inspect, not the document."""
        try:
            if len(json.dumps(spec)) > 256000:
                raise TableError("SPEC_BOUND: specification")
            return run_spec(spec, language, mode="save", workspace=workspace, filename=filename, overwrite=overwrite)
        except (TableError, OSError, TimeoutError) as error:
            refuse(error)

    @mcp.tool(annotations=read_only)
    def open_table(filename: str, workspace: str, language: str = "python") -> dict:
        """Open one .json file inside the workspace by calling Open. Returns Inspect and at most five admitted values, or the theme name. The document body is not returned."""
        try:
            return run_spec({}, language, mode="open", workspace=workspace, filename=filename)
        except (TableError, OSError, TimeoutError) as error:
            refuse(error)

    @mcp.tool(annotations=preview)
    def embed_table(spec: dict, filename: str, workspace: str, element_id: str = "te-grid", language: str = "python", overwrite: bool = False) -> dict:
        """Write one embed fragment by calling Render with embed true. filename is a single .html name. The response includes grid_assets paths, not the fragment and not the AG Grid source."""
        try:
            if len(json.dumps(spec)) > 256000:
                raise TableError("SPEC_BOUND: specification")
            return run_spec(spec, language, mode="embed", workspace=workspace, filename=filename, overwrite=overwrite, element_id=element_id)
        except (TableError, OSError, TimeoutError) as error:
            refuse(error)

    @mcp.tool(annotations=read_only)
    def explain_error(message: str) -> dict:
        """Map a real TableEngine error to guidance. Unknown codes stay unknown."""
        return explain_agent_error(message)

    @mcp.resource("tableengine://capabilities", mime_type="application/json")
    def capabilities_resource() -> str:
        """Capability catalog without embedded example programs."""
        return json.dumps(_compact_manifest())

    @mcp.resource("tableengine://defaults", mime_type="application/json")
    def defaults_resource() -> str:
        """Package defaults and resolved interaction defaults."""
        manifest = agent_manifest()
        return json.dumps({
            "defaults": manifest["defaults"],
            "interaction_defaults": manifest["interaction_defaults"],
        })

    @mcp.resource("tableengine://themes", mime_type="application/json")
    def themes_resource() -> str:
        """The 32 catalog theme names."""
        return json.dumps(agent_manifest()["themes"])

    @mcp.resource("tableengine://constructors", mime_type="application/json")
    def constructors_resource() -> str:
        """Constructor names. Call get_parameters for one signature."""
        return json.dumps(sorted(parameters()["constructors"]))

    @mcp.resource("tableengine://examples", mime_type="application/json")
    def examples_resource() -> str:
        """Example ids. Call get_example for one program."""
        return json.dumps(sorted(examples()["examples"]))

    @mcp.resource("tableengine://contracts/scientific", mime_type="application/json")
    def scientific_resource() -> str:
        """Scientific contracts the table layer does not invent."""
        return json.dumps(agent_manifest()["scientific"])

    @mcp.resource("tableengine://limitations", mime_type="application/json")
    def limitations_resource() -> str:
        """Stated product limitations."""
        return json.dumps(agent_manifest()["limitations"])

    @mcp.prompt()
    def create_analytical_table(task: str) -> str:
        """Ask for a table without inventing a calculation."""
        return (
            "Call discover_capabilities for the task, then get_parameters for each constructor. "
            "Use the caller's prepared data. Do not aggregate, infer currency, or estimate an interval. "
            "validate_table before render_table, save_table, or embed_table. "
            "Those tools write only a named file in the workspace the user gave. "
            "Task: " + task
        )

    @mcp.prompt()
    def customize_existing_table(change: str) -> str:
        """Change presentation without replacing admitted values."""
        return (
            "Use discover_capabilities and get_parameters. Change only the requested presentation. "
            "An omitted argument stays. None resets that one property. "
            "Do not replace the frame unless the user supplied new data. Change: " + change
        )

    @mcp.prompt()
    def diagnose_failed_specification(message: str) -> str:
        """Explain a refusal without turning it into a success."""
        return (
            "Call explain_error with the package message. Keep the refusal. "
            "Do not invent a value that the package refused. Message: " + message
        )

    @mcp.prompt()
    def prepare_embedded_table(host: str) -> str:
        """Prepare a fragment for a host that loads grid assets once."""
        return (
            "Call embed_table. It writes Render with embed true and returns grid_assets paths. "
            "The fragment does not inline AG Grid. The host loads those assets once. "
            "Do not modify the host package. Host: " + host
        )

    return mcp


def main() -> None:
    try:
        server = build_server()
    except ImportError as error:
        raise SystemExit(str(error))
    server.run("stdio")


if __name__ == "__main__":
    main()
