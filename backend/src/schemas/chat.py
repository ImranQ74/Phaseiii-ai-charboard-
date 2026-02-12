"""Pydantic schemas for chat endpoint request and response.

Constitution Principle X: API-First Design with OpenAPI Documentation
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class ChatRequest(BaseModel):
    """Request schema for POST /api/{user_id}/chat endpoint.

    Attributes:
        message: User's message content (required, max 10,000 characters)
        conversation_id: Existing conversation UUID or null for new conversation
    """

    message: str = Field(
        ...,
        min_length=1,
        max_length=10000,
        description="User's message content"
    )
    conversation_id: Optional[str] = Field(
        default=None,
        description="Existing conversation ID or null to start new conversation"
    )

    @field_validator('conversation_id')
    @classmethod
    def validate_conversation_id(cls, v):
        """Validate conversation_id is valid UUID format if provided."""
        if v is not None:
            try:
                UUID(v)
            except (ValueError, AttributeError):
                raise ValueError(f"Invalid conversation ID format: {v}")
        return v


class ToolCall(BaseModel):
    """Schema for a single tool invocation.

    Attributes:
        tool: Tool name (add_task, list_tasks, etc.)
        parameters: Tool parameters passed
        result: Tool execution result (if successful)
        error: Error message (if tool failed)
    """

    tool: str = Field(..., description="Tool name")
    parameters: Dict[str, Any] = Field(..., description="Tool parameters")
    result: Optional[Dict[str, Any]] = Field(default=None, description="Tool result")
    error: Optional[str] = Field(default=None, description="Tool error if failed")


class ChatResponse(BaseModel):
    """Response schema for POST /api/{user_id}/chat endpoint.

    Attributes:
        conversation_id: The conversation UUID (newly created or provided)
        message: AI assistant's response text
        tool_calls: List of MCP tools invoked during this request
        request_id: Unique identifier for this request (for debugging)
        timestamp: When the response was generated (ISO 8601 UTC)
    """

    conversation_id: str = Field(..., description="Conversation UUID")
    message: str = Field(..., description="AI assistant's response")
    tool_calls: List[ToolCall] = Field(default_factory=list, description="MCP tools invoked")
    request_id: str = Field(..., description="Unique request identifier")
    timestamp: datetime = Field(..., description="Response generation time (UTC)")

    class Config:
        json_schema_extra = {
            "example": {
                "conversation_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
                "message": "✅ I've added 'buy groceries' to your tasks.",
                "tool_calls": [
                    {
                        "tool": "add_task",
                        "parameters": {
                            "user_id": "550e8400-e29b-41d4-a716-446655440000",
                            "title": "buy groceries",
                            "description": ""
                        },
                        "result": {
                            "id": "3f1e2d4c-8b7a-4e5f-9c3d-1a2b3c4d5e6f",
                            "title": "buy groceries",
                            "completed": False
                        }
                    }
                ],
                "request_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
                "timestamp": "2026-02-09T16:30:01Z"
            }
        }
