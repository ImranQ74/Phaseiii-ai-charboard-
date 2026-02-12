"""Base class for MCP tools with stateless validation."""

from abc import ABC, abstractmethod
from typing import Any, Dict
from uuid import UUID


class MCPTool(ABC):
    """Base class for all MCP tools.

    All tools must be stateless and persist data using SQLModel + PostgreSQL.
    No tool may store state in memory between invocations.

    Constitution Principle III: Tool-Driven Task Operations
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Tool name for registration."""
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """Tool description for agent."""
        pass

    @abstractmethod
    async def execute(self, **kwargs) -> Dict[str, Any]:
        """Execute the tool with given parameters.

        Args:
            **kwargs: Tool-specific parameters

        Returns:
            Dict[str, Any]: Tool result

        Raises:
            ValueError: For invalid parameters
            PermissionError: For unauthorized access
        """
        pass

    def validate_user_id(self, user_id: str) -> UUID:
        """Validate user_id is a valid UUID.

        Args:
            user_id: User ID string

        Returns:
            UUID: Validated UUID object

        Raises:
            ValueError: If user_id is not a valid UUID
        """
        try:
            return UUID(user_id)
        except (ValueError, AttributeError):
            raise ValueError(f"Invalid user ID format: {user_id}")

    def validate_task_id(self, task_id: str) -> UUID:
        """Validate task_id is a valid UUID.

        Args:
            task_id: Task ID string

        Returns:
            UUID: Validated UUID object

        Raises:
            ValueError: If task_id is not a valid UUID
        """
        try:
            return UUID(task_id)
        except (ValueError, AttributeError):
            raise ValueError(f"Invalid task ID format: {task_id}")

    def validate_string_length(self, value: str, max_length: int, field_name: str):
        """Validate string length.

        Args:
            value: String to validate
            max_length: Maximum allowed length
            field_name: Field name for error message

        Raises:
            ValueError: If string exceeds max_length
        """
        if value and len(value) > max_length:
            raise ValueError(f"{field_name} cannot exceed {max_length} characters")
