"""MCP tool for deleting tasks."""

from typing import Any, Dict

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from src.models.task import Task
from .base import MCPTool


class DeleteTaskTool(MCPTool):
    """MCP tool for permanently removing a task.

    Stateless tool that deletes task from PostgreSQL.

    Constitution Principle III: All task deletion via MCP tools only.
    """

    @property
    def name(self) -> str:
        return "delete_task"

    @property
    def description(self) -> str:
        return "Permanently remove a task from the database"

    async def execute(self, db: AsyncSession, user_id: str, task_id: str) -> Dict[str, Any]:
        """Delete a task from the database.

        Args:
            db: Database session
            user_id: User's unique identifier (UUID string)
            task_id: Task's unique identifier (UUID string)

        Returns:
            Dict with confirmation message and deleted task_id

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
            raise PermissionError(f"You do not have permission to delete this task")

        # Delete task
        await db.delete(task)
        await db.commit()

        # Return confirmation
        return {
            "message": "Task deleted successfully",
            "task_id": task_id
        }
