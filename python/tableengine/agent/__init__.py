"""Agent discovery for the installed table API.

Importing this package does not import the optional MCP server.
"""
from .search import agent_manifest, examples, explain_agent_error, parameters, table_discover

__all__ = [
    "agent_manifest",
    "examples",
    "explain_agent_error",
    "parameters",
    "table_discover",
]
