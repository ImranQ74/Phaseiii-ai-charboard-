"""MCP tool for marking tasks as complete."""

from datetime import datetime, timezone
from typing import Any, Dict

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from src.models.task import Task
from .base import MCPTool


class CompleteTaskTool(MCPTool):
    """MCP tool for marking a task as complete.

    Stateless tool that updates task completion status in PostgreSQL.

    Constitution Principle III: All task completion via MCP tools only.
    """

    @property
    def name(self) -> str:
        return "complete_task"

    @property
    def description(self) -> str:
        return "Mark a task as completed by setting its completed field to True"

    async def execute(self, db: AsyncSession, user_id: str, task_id: str) -> Dict[str, Any]:
        """Mark a task as complete in the database.

        Args:
            db: Database session
            user_id: User's unique identifier (UUID string)
            task_id: Task's unique identifier (UUID string)

        Returns:
            Dict with updated task details: id, title, description, completed, updated_at

        Raises:
            ValueError: If user_id or task_id invalid format
            PermissionError: If task doesn't belong to user
            LookupError: If task not found
        """
        # Validate IDs
        validated_user_id = self.validate_user_id(user_id)
        validated_task_id = self.validate_task_id(task_id)

        # Find task
        result = await db.execute(select(Task).where(Task.uuid == task_id))
        task = result.scalar_one_or_none()

        if not task:
            raise LookupError(f"Task not found: {task_id}")

        # Verify ownership (Constitution Principle: user isolation)
        if task.user_id != user_id:
            raise PermissionError(f"You do not have permission to modify this task")

        # Update task
        task.completed = True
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
