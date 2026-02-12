"""Conversation history formatter for the AI agent."""

from typing import Any, Dict, List

from src.models.message import Message


def format_messages_for_agent(messages: List[Message]) -> List[Dict[str, Any]]:
    """Convert Message objects to OpenAI chat completion format.

    Args:
        messages: List of Message objects from the database.

    Returns:
        List of dicts with 'role' and 'content' keys compatible with OpenAI API.
    """
    formatted = []
    for msg in messages:
        formatted.append({
            "role": msg.role,
            "content": msg.content,
        })
    return formatted
