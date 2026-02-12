"""MCP tool for listing user tasks."""

from typing import Any, Dict, List, Optional

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from src.models.task import Task
from .base import MCPTool


class ListTasksTool(MCPTool):
    """MCP tool for retrieving user's tasks.

    Stateless tool that queries tasks from PostgreSQL via SQLModel.

    Constitution Principle III: All task retrieval via MCP tools only.
    """

    @property
    def name(self) -> str:
        return "list_tasks"

    @property
    def description(self) -> str:
        return "Retrieve all tasks for the user with optional status filter (completed/incomplete)"

    async def execute(self, db: AsyncSession, user_id: str, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """Retrieve tasks from the database.

        Args:
            db: Database session
            user_id: User's unique identifier (UUID string)
            status: Optional filter - "completed", "incomplete", or None for all tasks

        Returns:
            List of task dictionaries with id, title, description, completed, created_at

        Raises:
            ValueError: If user_id invalid or status is not valid value
        """
        # Validate user_id format
        validated_user_id = self.validate_user_id(user_id)

        # Validate status parameter
        if status and status not in ["completed", "incomplete"]:
            raise ValueError(f"Status must be 'completed', 'incomplete', or omitted. Got: {status}")

        # Build query
        query = select(Task).where(Task.user_id == user_id)

        if status == "completed":
            query = query.where(Task.completed == True)
        elif status == "incomplete":
            query = query.where(Task.completed == False)

        # Order by creation time (newest first)
        query = query.order_by(Task.created_at.desc())

        # Execute query
        result = await db.execute(query)
        tasks = result.scalars().all()

        # Return task list
        return [
            {
                "id": task.uuid,
                "user_id": task.user_id,
                "title": task.title,
                "description": task.description or "",
                "completed": task.completed,
                "created_at": task.created_at.isoformat(),
                "updated_at": task.updated_at.isoformat()
            }
            for task in tasks
        ]
