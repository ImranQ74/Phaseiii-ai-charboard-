"""MCP tool for creating new tasks."""

from datetime import datetime, timezone
from typing import Any, Dict
from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from src.models.task import Task
from src.models.user import User
from .base import MCPTool


class AddTaskTool(MCPTool):
    """MCP tool for creating a new task.

    Stateless tool that persists task data to PostgreSQL via SQLModel.

    Constitution Principle III: All task creation via MCP tools only.
    """

    @property
    def name(self) -> str:
        return "add_task"

    @property
    def description(self) -> str:
        return "Create a new task for the user with title and optional description"

    async def execute(self, db: AsyncSession, user_id: str, title: str, description: str = "") -> Dict[str, Any]:
        """Create a new task in the database.

        Args:
            db: Database session
            user_id: User's unique identifier (UUID string)
            title: Task title (max 200 characters)
            description: Optional task description (max 1000 characters)

        Returns:
            Dict with task details: id, user_id, title, description, completed, created_at, updated_at

        Raises:
            ValueError: If user_id invalid or title/description exceed length limits
            PermissionError: If user_id doesn't exist in database
        """
        # Validate user_id format
        validated_user_id = self.validate_user_id(user_id)

        # Validate field lengths (Constitution requirement)
        if not title or not title.strip():
            raise ValueError("Task title is required")

        self.validate_string_length(title, 200, "Task title")
        self.validate_string_length(description, 1000, "Task description")

        # Verify user exists (Phase II users table)
        user_result = await db.execute(select(User).where(User.uuid == user_id))
        user = user_result.scalar_one_or_none()
        if not user:
            raise PermissionError(f"User not found: {user_id}")

        # Create task
        now = datetime.now(timezone.utc)
        task = Task(
            uuid=str(uuid4()),
            title=title.strip(),
            description=description.strip() if description else None,
            completed=False,
            user_id=user_id,
            created_at=now,
            updated_at=now
        )

        db.add(task)
        await db.commit()
        await db.refresh(task)

        # Return task data
        return {
            "id": task.uuid,
            "user_id": task.user_id,
            "title": task.title,
            "description": task.description or "",
            "completed": task.completed,
            "created_at": task.created_at.isoformat(),
            "updated_at": task.updated_at.isoformat()
        }
