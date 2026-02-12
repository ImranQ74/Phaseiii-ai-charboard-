"""MCP (Model Context Protocol) server and tools package.

This package provides stateless MCP tools for task operations and
the MCP server that registers and manages these tools for the AI agent.

Constitution Compliance:
- Principle I: Stateless (no memory between tool invocations)
- Principle II: Database-First (all tools persist to PostgreSQL)
- Principle III: Tool-Driven (all task operations via these tools)
"""

from .server import MCPServer, get_mcp_server, mcp_server
from .tools import (
    AddTaskTool,
    CompleteTaskTool,
    DeleteTaskTool,
    ListTasksTool,
    UpdateTaskTool,
)

__all__ = [
    "MCPServer",
    "get_mcp_server",
    "mcp_server",
    "AddTaskTool",
    "ListTasksTool",
    "CompleteTaskTool",
    "DeleteTaskTool",
    "UpdateTaskTool",
]
