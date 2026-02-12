"""Conversation model for grouping related messages.

Constitution Principle II: Database-First Persistence
All conversation metadata persists in PostgreSQL.
"""

from datetime import datetime, timezone
from typing import Optional
from uuid import uuid4

from sqlmodel import Field, SQLModel


class Conversation(SQLModel, table=True):
    """Conversation entity representing a chat session.

    Each conversation belongs to a specific user and groups related messages together.
    Enables conversation resumption after server restart.

    Attributes:
        id: Primary key (auto-incrementing integer)
        uuid: Unique identifier (UUID4 string)
        user_id: Foreign key referencing the user who owns this conversation
        created_at: Timestamp when conversation was created
    """

    __tablename__ = "conversations"

    id: Optional[int] = Field(default=None, primary_key=True)
    uuid: str = Field(default_factory=lambda: str(uuid4()), unique=True, index=True)
    user_id: str = Field(index=True, description="User ID from JWT")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    def __repr__(self) -> str:
        """String representation of the Conversation object."""
        return f"<Conversation(id={self.id}, uuid='{self.uuid}', user_id='{self.user_id}')>"
