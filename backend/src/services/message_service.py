"""Service for managing messages.

Constitution Principle II: Database-First Persistence
All messages persist to PostgreSQL immediately.
"""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from src.models.message import Message


class MessageService:
    """Service for message operations.

    Stateless service that manages message creation, retrieval,
    and persistence.
    """

    @staticmethod
    async def create_message(
        db: AsyncSession,
        conversation_id: str,
        role: str,
        content: str,
        tool_calls: Optional[List[Dict[str, Any]]] = None
    ) -> Message:
        """Create and persist a new message.

        Args:
            db: Database session
            conversation_id: Conversation UUID this message belongs to
            role: Message role - "user" or "assistant"
            content: Message text content
            tool_calls: Optional tool invocations (for assistant messages)

        Returns:
            Message: Newly created message

        Constitution Principle II: Database-First Persistence
        Messages persisted before returning.
        """
        # Validate role
        if role not in ["user", "assistant"]:
            raise ValueError(f"Invalid role: {role}. Must be 'user' or 'assistant'")

        message = Message(
            uuid=str(uuid4()),
            conversation_id=conversation_id,
            role=role,
            content=content,
            tool_calls=tool_calls,
            timestamp=datetime.now(timezone.utc)
        )

        db.add(message)
        await db.commit()
        await db.refresh(message)

        return message

    @staticmethod
    async def list_messages(
        db: AsyncSession,
        conversation_id: str,
        limit: int = 50
    ) -> List[Message]:
        """Retrieve messages for a conversation.

        Args:
            db: Database session
            conversation_id: Conversation UUID
            limit: Maximum number of recent messages to retrieve (default 50)

        Returns:
            List[Message]: Messages ordered by timestamp (oldest first)

        Constitution Principle VIII: Conversation Context Management
        Retrieves last N messages for agent context.
        """
        result = await db.execute(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.timestamp.asc())
            .limit(limit)
        )
        messages = result.scalars().all()

        return list(messages)

    @staticmethod
    def format_for_agent(messages: List[Message]) -> List[Dict[str, Any]]:
        """Format messages for OpenAI Agents SDK.

        Args:
            messages: List of Message objects

        Returns:
            List of message dicts with role and content

        Constitution Principle IV: OpenAI Agents SDK Integration
        Formats messages for agent consumption.
        """
        return [
            {
                "role": msg.role,
                "content": msg.content
            }
            for msg in messages
        ]
