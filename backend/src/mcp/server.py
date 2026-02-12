"""MCP server initialization and tool registry.

This module provides the MCP server with all registered tools for the AI agent.

Constitution Principle III: Tool-Driven Task Operations
All task operations must go through these registered MCP tools.
"""

from typing import Dict, List

from sqlalchemy.ext.asyncio import AsyncSession

from .tools import (
    AddTaskTool,
    CompleteTaskTool,
    DeleteTaskTool,
    ListTasksTool,
    UpdateTaskTool,
)


class MCPServer:
    """MCP server managing tool registry and execution.

    Stateless server that registers all MCP tools and provides
    a unified interface for the AI agent to invoke tools.
    """

    def __init__(self):
        """Initialize MCP server with all tools."""
        self.tools = {
            "add_task": AddTaskTool(),
            "list_tasks": ListTasksTool(),
            "complete_task": CompleteTaskTool(),
            "delete_task": DeleteTaskTool(),
            "update_task": UpdateTaskTool(),
        }

    def get_tool_schemas(self) -> List[Dict]:
        """Get tool schemas for OpenAI Agents SDK registration.

        Returns:
            List of tool schema dicts with name and description

        Usage:
            Pass to OpenAI Agents SDK during agent initialization
        """
        return [
            {
                "name": tool.name,
                "description": tool.description,
            }
            for tool in self.tools.values()
        ]

    async def call_tool(self, tool_name: str, db: AsyncSession, **parameters) -> Dict:
        """Execute a tool by name with given parameters.

        Args:
            tool_name: Name of the tool to execute
            db: Database session
            **parameters: Tool-specific parameters

        Returns:
            Dict with tool execution result

        Raises:
            ValueError: If tool_name not found
            Various exceptions: From tool execution (ValueError, PermissionError, LookupError)
        """
        if tool_name not in self.tools:
            raise ValueError(f"Unknown tool: {tool_name}. Available tools: {list(self.tools.keys())}")

        tool = self.tools[tool_name]
        return await tool.execute(db=db, **parameters)


# Global MCP server instance
mcp_server = MCPServer()


def get_mcp_server() -> MCPServer:
    """Get the global MCP server instance.

    Returns:
        MCPServer: Global server instance with all tools registered
    """
    return mcp_server
