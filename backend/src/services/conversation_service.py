"""Service for managing conversation lifecycle.

Constitution Principle I: Stateless Backend Architecture
All conversation state loaded from database per request.
"""

from datetime import datetime, timezone
from typing import Optional
from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from src.models.conversation import Conversation


class ConversationService:
    """Service for conversation operations.

    Stateless service that manages conversation creation, retrieval,
    and ownership verification.
    """

    @staticmethod
    async def create_conversation(db: AsyncSession, user_id: str) -> Conversation:
        """Create a new conversation for the user.

        Args:
            db: Database session
            user_id: User's unique identifier

        Returns:
            Conversation: Newly created conversation

        Constitution Principle II: Database-First Persistence
        """
        conversation = Conversation(
            uuid=str(uuid4()),
            user_id=user_id,
            created_at=datetime.now(timezone.utc)
        )

        db.add(conversation)
        await db.commit()
        await db.refresh(conversation)

        return conversation

    @staticmethod
    async def get_conversation(
        db: AsyncSession,
        conversation_id: str,
        user_id: str
    ) -> Optional[Conversation]:
        """Retrieve a conversation by ID.

        Args:
            db: Database session
            conversation_id: Conversation's unique identifier
            user_id: User's unique identifier (for ownership verification)

        Returns:
            Conversation if found and user owns it, None otherwise

        Raises:
            PermissionError: If conversation exists but belongs to different user
        """
        result = await db.execute(
            select(Conversation).where(Conversation.uuid == conversation_id)
        )
        conversation = result.scalar_one_or_none()

        if conversation is None:
            return None

        # Verify ownership (Constitution Principle: user isolation)
        if conversation.user_id != user_id:
            raise PermissionError(
                f"You do not have permission to access this conversation"
            )

        return conversation

    @staticmethod
    async def verify_ownership(
        db: AsyncSession,
        conversation_id: str,
        user_id: str
    ) -> bool:
        """Verify a conversation belongs to the user.

        Args:
            db: Database session
            conversation_id: Conversation's unique identifier
            user_id: User's unique identifier

        Returns:
            bool: True if user owns conversation, False otherwise
        """
        result = await db.execute(
            select(Conversation).where(
                Conversation.uuid == conversation_id,
                Conversation.user_id == user_id
            )
        )
        conversation = result.scalar_one_or_none()

        return conversation is not None
