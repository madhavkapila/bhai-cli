"""
MCP-Style Tool Definitions for BHAI CoderAgent.

Each tool is defined as a JSON-RPC-style schema that litellm can natively
inject into any provider's tool-calling API (OpenAI, Anthropic, Groq, etc.).
"""

from __future__ import annotations

from bhai_cli.tools.bash import execute_bash
from bhai_cli.tools.search import web_search
from bhai_cli.tools.codebase import codebase_context

# ---------------------------------------------------------------------------
# Tool Registry: JSON schemas for litellm tool_choice
# ---------------------------------------------------------------------------

TOOL_SCHEMAS: list[dict] = [
    {
        "type": "function",
        "function": {
            "name": "execute_bash",
            "description": (
                "Execute a bash command on the user's Ubuntu terminal. "
                "Returns stdout and stderr. ALWAYS requires user confirmation before execution. "
                "Use for: running scripts, installing packages, git operations, docker commands, "
                "file manipulation, and any system-level task."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {
                        "type": "string",
                        "description": "The bash command to execute.",
                    },
                    "timeout": {
                        "type": "integer",
                        "description": "Max seconds to wait for command completion. Default: 30.",
                    },
                },
                "required": ["command"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": (
                "Search the web for real-time information using DuckDuckGo. "
                "Use for: debugging errors, finding documentation, looking up library APIs, "
                "checking latest versions, and any information retrieval task."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search query string.",
                    },
                    "max_results": {
                        "type": "integer",
                        "description": "Maximum number of results to return. Default: 5.",
                    },
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "codebase_context",
            "description": (
                "Recursively scan a local directory to understand the codebase structure. "
                "Returns a tree of files with function/class signatures to prevent context rot. "
                "Use 'include_content=true' only for specific files when full content is needed."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Absolute or relative directory/file path to scan.",
                    },
                    "include_content": {
                        "type": "boolean",
                        "description": "If true, include full file content (use sparingly). Default: false.",
                    },
                    "max_depth": {
                        "type": "integer",
                        "description": "Max directory recursion depth. Default: 4.",
                    },
                },
                "required": ["path"],
            },
        },
    },
]

# ---------------------------------------------------------------------------
# Tool Dispatcher
# ---------------------------------------------------------------------------

TOOL_DISPATCH = {
    "execute_bash": execute_bash,
    "web_search": web_search,
    "codebase_context": codebase_context,
}


async def dispatch_tool(name: str, arguments: dict) -> str:
    """Route a tool call to its implementation and return the string result."""
    handler = TOOL_DISPATCH.get(name)
    if handler is None:
        return f"[ERROR] Unknown tool: {name}"
    try:
        import asyncio
        if asyncio.iscoroutinefunction(handler):
            return await handler(**arguments)
        else:
            return handler(**arguments)
    except Exception as e:
        return f"[ERROR] Tool '{name}' failed: {type(e).__name__}: {e}"
