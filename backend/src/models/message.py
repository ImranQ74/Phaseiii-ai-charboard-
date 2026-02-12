"""Message model for storing conversation messages.

Constitution Principle II: Database-First Persistence
All conversation messages persist in PostgreSQL with tool call logs.
"""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from uuid import uuid4

from sqlmodel import Column, Field, SQLModel
from sqlalchemy import JSON


class Message(SQLModel, table=True):
    """Message entity representing a single message in a conversation.

    Messages can be from either the user or the AI assistant. Assistant messages
    include tool_calls JSON for audit trail and debugging.

    Attributes:
        id: Primary key (auto-incrementing integer)
        uuid: Unique identifier (UUID4 string)
        conversation_id: Foreign key referencing the conversation
        role: Message role - either "user" or "assistant"
        content: Message text content
        tool_calls: JSON array of tool invocations (nullable, for assistant messages)
        timestamp: When the message was created
    """

    __tablename__ = "messages"

    id: Optional[int] = Field(default=None, primary_key=True)
    uuid: str = Field(default_factory=lambda: str(uuid4()), unique=True, index=True)
    conversation_id: str = Field(index=True, description="Conversation UUID")
    role: str = Field(max_length=20, description="Message role: user or assistant")
    content: str = Field(description="Message text content")
    tool_calls: Optional[List[Dict[str, Any]]] = Field(
        default=None,
        sa_column=Column(JSON),
        description="Tool invocations (for assistant messages)"
    )
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), index=True)

    def __repr__(self) -> str:
        """String representation of the Message object."""
        return f"<Message(id={self.id}, role='{self.role}', conversation_id='{self.conversation_id}')>"
