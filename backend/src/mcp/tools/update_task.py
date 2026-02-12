"""MCP tool for updating task details."""

from datetime import datetime, timezone
from typing import Any, Dict, Optional

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from src.models.task import Task
from .base import MCPTool


class UpdateTaskTool(MCPTool):
    """MCP tool for updating a task's title or description.

    Stateless tool that updates task data in PostgreSQL.

    Constitution Principle III: All task updates via MCP tools only.
    """

    @property
    def name(self) -> str:
        return "update_task"

    @property
    def description(self) -> str:
        return "Update a task's title and/or description"

    async def execute(
        self,
        db: AsyncSession,
        user_id: str,
        task_id: str,
        title: Optional[str] = None,
        description: Optional[str] = None
    ) -> Dict[str, Any]:
        """Update a task in the database.

        Args:
            db: Database session
            user_id: User's unique identifier (UUID string)
            task_id: Task's unique identifier (UUID string)
            title: Optional new title (max 200 characters)
            description: Optional new description (max 1000 characters)

        Returns:
            Dict with updated task details

        Raises:
            ValueError: If IDs invalid or no fields provided or lengths exceeded
            PermissionError: If task doesn't belong to user
            LookupError: If task not found
        """
        # Validate IDs
        validated_user_id = self.validate_user_id(user_id)
        validated_task_id = self.validate_task_id(task_id)

        # At least one field must be provided
        if title is None and description is None:
            raise ValueError("At least one field (title or description) must be provided")

        # Validate field lengths if provided
        if title is not None:
            if not title.strip():
                raise ValueError("Task title cannot be empty")
            self.validate_string_length(title, 200, "Task title")

        if description is not None:
            self.validate_string_length(description, 1000, "Task description")

        # Find task
        result = await db.execute(select(Task).where(Task.uuid == task_id))
        task = result.scalar_one_or_none()

        if not task:
            raise LookupError(f"Task not found: {task_id}")

        # Verify ownership
        if task.user_id != user_id:
            raise PermissionError(f"You do not have permission to modify this task")

        # Update fields
        if title is not None:
            task.title = title.strip()
        if description is not None:
            task.description = description.strip() if description else None

        task.updated_at = datetime.now(timezone.utc)

        await db.commit()
        await db.refresh(task)

        # Return updated task
        return {
            "id": task.uuid,
            "user_id": task.user_id,
            "title": task.title,
            "description": task.description or "",
            "completed": task.completed,
            "created_at": task.created_at.isoformat(),
            "updated_at": task.updated_at.isoformat()
        }
