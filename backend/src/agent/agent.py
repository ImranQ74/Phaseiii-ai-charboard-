"""OpenAI Agent integration for the Todo AI Chatbot.

Uses OpenAI Chat Completions API with function calling to invoke MCP tools.
"""

import json
import logging
from typing import Any, Dict, List, Optional

from openai import AsyncOpenAI
from sqlalchemy.ext.asyncio import AsyncSession

from src.config import get_settings
from src.mcp import MCPServer, get_mcp_server
from src.schemas.chat import ToolCall

from .history import format_messages_for_agent
from .prompts import SYSTEM_PROMPT

logger = logging.getLogger(__name__)

# OpenAI function definitions for the 5 MCP tools
TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "add_task",
            "description": "Create a new task for the user with a title and optional description.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "The task title (max 200 characters)",
                    },
                    "description": {
                        "type": "string",
                        "description": "Optional task description (max 1000 characters)",
                        "default": "",
                    },
                },
                "required": ["title"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_tasks",
            "description": "Retrieve all tasks for the user. Optionally filter by status.",
            "parameters": {
                "type": "object",
                "properties": {
                    "status": {
                        "type": "string",
                        "enum": ["completed", "incomplete"],
                        "description": "Filter by task status. Omit to get all tasks.",
                    },
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "complete_task",
            "description": "Mark a task as completed by its task ID (UUID).",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "string",
                        "description": "The UUID of the task to complete.",
                    },
                },
                "required": ["task_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "delete_task",
            "description": "Permanently delete a task by its task ID (UUID).",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "string",
                        "description": "The UUID of the task to delete.",
                    },
                },
                "required": ["task_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "update_task",
            "description": "Update a task's title and/or description by its task ID (UUID).",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "string",
                        "description": "The UUID of the task to update.",
                    },
                    "title": {
                        "type": "string",
                        "description": "New task title (max 200 characters).",
                    },
                    "description": {
                        "type": "string",
                        "description": "New task description (max 1000 characters).",
                    },
                },
                "required": ["task_id"],
            },
        },
    },
]


class TodoAgent:
    """AI agent that interprets natural language and invokes MCP tools."""

    def __init__(self):
        settings = get_settings()
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.model = settings.openai_model
        self.mcp_server: MCPServer = get_mcp_server()

    async def process_message(
        self,
        user_id: str,
        message: str,
        history: List[Dict[str, Any]],
        db: AsyncSession,
    ) -> Dict[str, Any]:
        """Process a user message through the AI agent.

        Args:
            user_id: The user's ID for tool invocations.
            message: The new user message.
            history: Previous conversation messages in OpenAI format.
            db: Database session for tool execution.

        Returns:
            Dict with 'message' (str) and 'tool_calls' (list of ToolCall dicts).
        """
        tool_calls_log: List[Dict[str, Any]] = []

        # Build messages array: system prompt + history + new message
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        messages.extend(history)
        messages.append({"role": "user", "content": message})

        # Allow up to 5 rounds of tool calls
        max_iterations = 5
        for _ in range(max_iterations):
            try:
                response = await self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    tools=TOOL_DEFINITIONS,
                    tool_choice="auto",
                )
            except Exception as e:
                logger.error(f"OpenAI API error: {e}")
                return {
                    "message": "I'm having trouble processing your request right now. Please try again in a moment.",
                    "tool_calls": tool_calls_log,
                }

            choice = response.choices[0]

            # If the model wants to call tools
            if choice.finish_reason == "tool_calls" and choice.message.tool_calls:
                # Add assistant message with tool calls to conversation
                messages.append(choice.message.model_dump())

                for tool_call in choice.message.tool_calls:
                    fn_name = tool_call.function.name
                    fn_args = json.loads(tool_call.function.arguments)

                    tool_log = ToolCall(
                        tool=fn_name,
                        parameters={"user_id": user_id, **fn_args},
                        result=None,
                        error=None,
                    )

                    try:
                        result = await self.mcp_server.call_tool(
                            tool_name=fn_name,
                            db=db,
                            user_id=user_id,
                            **fn_args,
                        )
                        tool_log.result = result if isinstance(result, dict) else {"data": result}

                        # Add tool result back to messages
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": json.dumps(result, default=str),
                        })
                    except (ValueError, LookupError, PermissionError) as e:
                        error_msg = str(e)
                        tool_log.error = error_msg
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": json.dumps({"error": error_msg}),
                        })
                    except Exception as e:
                        logger.error(f"Tool {fn_name} failed: {e}")
                        error_msg = "Tool execution failed"
                        tool_log.error = error_msg
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": json.dumps({"error": error_msg}),
                        })

                    tool_calls_log.append(tool_log.model_dump())

                # Continue loop to let model generate final response
                continue

            # Model finished — return the text response
            response_text = choice.message.content or ""
            return {
                "message": response_text,
                "tool_calls": tool_calls_log,
            }

        # If we exhausted iterations, return what we have
        return {
            "message": "I've completed the requested actions. Is there anything else you'd like me to do?",
            "tool_calls": tool_calls_log,
        }


# Singleton agent instance
_agent: Optional[TodoAgent] = None


def get_agent() -> TodoAgent:
    """Get or create the singleton TodoAgent instance."""
    global _agent
    if _agent is None:
        _agent = TodoAgent()
    return _agent
