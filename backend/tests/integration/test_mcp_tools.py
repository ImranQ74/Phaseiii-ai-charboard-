"""Integration tests for MCP tools.

Tests all 5 MCP tools (add_task, list_tasks, complete_task, delete_task, update_task)
to verify they correctly persist data to PostgreSQL and return expected schemas.

Constitution Principle IX: Test-First for Critical Paths
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.mcp.tools import (
    AddTaskTool,
    CompleteTaskTool,
    DeleteTaskTool,
    ListTasksTool,
    UpdateTaskTool,
)


@pytest.mark.asyncio
async def test_add_task_creates_task_in_database(db: AsyncSession, test_user_id):
    """Test add_task tool creates a task in the database.

    T026: Integration test for add_task tool
    """
    tool = AddTaskTool()

    # Execute tool
    result = await tool.execute(
        db=db,
        user_id=test_user_id,
        title="Buy groceries",
        description="Milk, eggs, bread"
    )

    # Verify result schema
    assert "id" in result
    assert result["user_id"] == test_user_id
    assert result["title"] == "Buy groceries"
    assert result["description"] == "Milk, eggs, bread"
    assert result["completed"] == False
    assert "created_at" in result
    assert "updated_at" in result

    # Verify task persisted to database
    list_tool = ListTasksTool()
    tasks = await list_tool.execute(db=db, user_id=test_user_id)
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Buy groceries"


@pytest.mark.asyncio
async def test_add_task_validates_title_length(db: AsyncSession, test_user_id):
    """Test add_task enforces 200 character title limit."""
    tool = AddTaskTool()

    long_title = "A" * 201

    with pytest.raises(ValueError, match="Task title cannot exceed 200 characters"):
        await tool.execute(db=db, user_id=test_user_id, title=long_title)


@pytest.mark.asyncio
async def test_add_task_validates_description_length(db: AsyncSession, test_user_id):
    """Test add_task enforces 1000 character description limit."""
    tool = AddTaskTool()

    long_description = "A" * 1001

    with pytest.raises(ValueError, match="Task description cannot exceed 1000 characters"):
        await tool.execute(db=db, user_id=test_user_id, title="Test", description=long_description)


@pytest.mark.asyncio
async def test_list_tasks_returns_all_user_tasks(db: AsyncSession, test_user_id):
    """Test list_tasks retrieves all tasks for a user.

    T027: Integration test for list_tasks tool
    """
    # Create test tasks
    add_tool = AddTaskTool()
    await add_tool.execute(db=db, user_id=test_user_id, title="Task 1")
    await add_tool.execute(db=db, user_id=test_user_id, title="Task 2")
    await add_tool.execute(db=db, user_id=test_user_id, title="Task 3")

    # List tasks
    list_tool = ListTasksTool()
    tasks = await list_tool.execute(db=db, user_id=test_user_id)

    # Verify all tasks returned
    assert len(tasks) == 3
    titles = [t["title"] for t in tasks]
    assert "Task 1" in titles
    assert "Task 2" in titles
    assert "Task 3" in titles


@pytest.mark.asyncio
async def test_list_tasks_filters_by_status(db: AsyncSession, test_user_id):
    """Test list_tasks filters by completion status."""
    # Create tasks
    add_tool = AddTaskTool()
    task1 = await add_tool.execute(db=db, user_id=test_user_id, title="Complete me")
    await add_tool.execute(db=db, user_id=test_user_id, title="Keep incomplete")

    # Complete first task
    complete_tool = CompleteTaskTool()
    await complete_tool.execute(db=db, user_id=test_user_id, task_id=task1["id"])

    # List incomplete tasks
    list_tool = ListTasksTool()
    incomplete = await list_tool.execute(db=db, user_id=test_user_id, status="incomplete")
    assert len(incomplete) == 1
    assert incomplete[0]["title"] == "Keep incomplete"

    # List completed tasks
    completed = await list_tool.execute(db=db, user_id=test_user_id, status="completed")
    assert len(completed) == 1
    assert completed[0]["title"] == "Complete me"


@pytest.mark.asyncio
async def test_list_tasks_returns_empty_for_no_tasks(db: AsyncSession, test_user_id):
    """Test list_tasks returns empty list when user has no tasks."""
    list_tool = ListTasksTool()
    tasks = await list_tool.execute(db=db, user_id=test_user_id)

    assert tasks == []


@pytest.mark.asyncio
async def test_complete_task_marks_task_as_done(db: AsyncSession, test_user_id):
    """Test complete_task sets task completed field to True.

    T028: Integration test for complete_task tool
    """
    # Create task
    add_tool = AddTaskTool()
    task = await add_tool.execute(db=db, user_id=test_user_id, title="Test task")
    assert task["completed"] == False

    # Complete task
    complete_tool = CompleteTaskTool()
    result = await complete_tool.execute(db=db, user_id=test_user_id, task_id=task["id"])

    # Verify completed
    assert result["completed"] == True
    assert result["id"] == task["id"]
    assert result["title"] == task["title"]


@pytest.mark.asyncio
async def test_complete_task_enforces_user_ownership(db: AsyncSession, test_user_id, another_user_id):
    """Test complete_task prevents completing other user's tasks."""
    # Create task as user 1
    add_tool = AddTaskTool()
    task = await add_tool.execute(db=db, user_id=test_user_id, title="User 1 task")

    # Try to complete as user 2
    complete_tool = CompleteTaskTool()
    with pytest.raises(PermissionError, match="You do not have permission"):
        await complete_tool.execute(db=db, user_id=another_user_id, task_id=task["id"])


@pytest.mark.asyncio
async def test_complete_task_raises_error_for_nonexistent_task(db: AsyncSession, test_user_id):
    """Test complete_task raises error when task doesn't exist."""
    complete_tool = CompleteTaskTool()

    with pytest.raises(LookupError, match="Task not found"):
        await complete_tool.execute(db=db, user_id=test_user_id, task_id="00000000-0000-0000-0000-000000000000")


@pytest.mark.asyncio
async def test_delete_task_removes_task_from_database(db: AsyncSession, test_user_id):
    """Test delete_task permanently removes a task.

    T029: Integration test for delete_task tool
    """
    # Create task
    add_tool = AddTaskTool()
    task = await add_tool.execute(db=db, user_id=test_user_id, title="Delete me")

    # Delete task
    delete_tool = DeleteTaskTool()
    result = await delete_tool.execute(db=db, user_id=test_user_id, task_id=task["id"])

    assert result["message"] == "Task deleted successfully"
    assert result["task_id"] == task["id"]

    # Verify task no longer exists
    list_tool = ListTasksTool()
    tasks = await list_tool.execute(db=db, user_id=test_user_id)
    assert len(tasks) == 0


@pytest.mark.asyncio
async def test_delete_task_enforces_user_ownership(db: AsyncSession, test_user_id, another_user_id):
    """Test delete_task prevents deleting other user's tasks."""
    # Create task as user 1
    add_tool = AddTaskTool()
    task = await add_tool.execute(db=db, user_id=test_user_id, title="User 1 task")

    # Try to delete as user 2
    delete_tool = DeleteTaskTool()
    with pytest.raises(PermissionError, match="You do not have permission"):
        await delete_tool.execute(db=db, user_id=another_user_id, task_id=task["id"])


@pytest.mark.asyncio
async def test_update_task_modifies_title_and_description(db: AsyncSession, test_user_id):
    """Test update_task updates task fields.

    T030: Integration test for update_task tool
    """
    # Create task
    add_tool = AddTaskTool()
    task = await add_tool.execute(db=db, user_id=test_user_id, title="Original title", description="Original description")

    # Update task
    update_tool = UpdateTaskTool()
    result = await update_tool.execute(
        db=db,
        user_id=test_user_id,
        task_id=task["id"],
        title="Updated title",
        description="Updated description"
    )

    # Verify updates
    assert result["title"] == "Updated title"
    assert result["description"] == "Updated description"
    assert result["id"] == task["id"]


@pytest.mark.asyncio
async def test_update_task_requires_at_least_one_field(db: AsyncSession, test_user_id):
    """Test update_task requires at least title or description."""
    # Create task
    add_tool = AddTaskTool()
    task = await add_tool.execute(db=db, user_id=test_user_id, title="Test")

    # Try to update with no fields
    update_tool = UpdateTaskTool()
    with pytest.raises(ValueError, match="At least one field .* must be provided"):
        await update_tool.execute(db=db, user_id=test_user_id, task_id=task["id"])


@pytest.mark.asyncio
async def test_update_task_enforces_user_ownership(db: AsyncSession, test_user_id, another_user_id):
    """Test update_task prevents updating other user's tasks."""
    # Create task as user 1
    add_tool = AddTaskTool()
    task = await add_tool.execute(db=db, user_id=test_user_id, title="User 1 task")

    # Try to update as user 2
    update_tool = UpdateTaskTool()
    with pytest.raises(PermissionError, match="You do not have permission"):
        await update_tool.execute(db=db, user_id=another_user_id, task_id=task["id"], title="Hacked")


@pytest.mark.asyncio
async def test_mcp_tools_are_stateless(db: AsyncSession, test_user_id):
    """Verify MCP tools don't store state between invocations.

    Constitution Principle I: Stateless Backend Architecture
    """
    # Create task with first tool instance
    add_tool_1 = AddTaskTool()
    task = await add_tool_1.execute(db=db, user_id=test_user_id, title="Stateless test")

    # List tasks with different tool instance
    list_tool = ListTasksTool()
    tasks = await list_tool.execute(db=db, user_id=test_user_id)

    # Verify task found (no state stored in tool instances)
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Stateless test"

    # Complete task with yet another instance
    complete_tool = CompleteTaskTool()
    result = await complete_tool.execute(db=db, user_id=test_user_id, task_id=task["id"])

    assert result["completed"] == True
