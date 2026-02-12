# Feature Specification: MCP Tools for Todo AI Chatbot

**Feature Branch**: `001-mcp-tools`
**Created**: 2026-02-09
**Status**: Draft
**Input**: User description: "MCP Tools Specification Prompt - Generate a formal MCP server tool specification for a Todo AI Chatbot with stateless tools persisting data using SQLModel and Neon PostgreSQL"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Task Creation via MCP Tool (Priority: P1)

An AI agent needs to create a new task for a user by calling the MCP `add_task` tool with task details, which persists the task to the database and returns a confirmation.

**Why this priority**: Task creation is the foundational operation for the entire todo system. Without this capability, no other task operations are possible. This is the minimum viable product.

**Independent Test**: Can be fully tested by calling the `add_task` tool directly with a user_id, title, and description, then verifying the task appears in the database and returns the expected Task object.

**Acceptance Scenarios**:

1. **Given** a valid user ID and task details, **When** the agent calls `add_task` with title and description, **Then** a new task is created in the database with a unique ID, timestamps, and completed=False
2. **Given** a valid user ID and only a title (no description), **When** the agent calls `add_task`, **Then** a new task is created with empty description
3. **Given** an invalid user ID, **When** the agent calls `add_task`, **Then** an error is returned indicating the user does not exist
4. **Given** a task title exceeding 200 characters, **When** the agent calls `add_task`, **Then** an error is returned indicating title length violation
5. **Given** a task description exceeding 1000 characters, **When** the agent calls `add_task`, **Then** an error is returned indicating description length violation

---

### User Story 2 - Task Listing via MCP Tool (Priority: P1)

An AI agent needs to retrieve all tasks for a user by calling the MCP `list_tasks` tool, which queries the database and returns a list of tasks optionally filtered by completion status.

**Why this priority**: Task listing is essential for the agent to understand the current state of a user's tasks, answer questions about task status, and resolve ambiguous references (e.g., "delete the meeting task").

**Independent Test**: Can be fully tested by creating several tasks via `add_task`, then calling `list_tasks` with the user_id and verifying all tasks are returned with correct details. Test both filtered (completed/incomplete) and unfiltered queries.

**Acceptance Scenarios**:

1. **Given** a user with multiple tasks, **When** the agent calls `list_tasks` without status filter, **Then** all tasks for that user are returned in creation order (newest first)
2. **Given** a user with both completed and incomplete tasks, **When** the agent calls `list_tasks` with status="completed", **Then** only completed tasks are returned
3. **Given** a user with both completed and incomplete tasks, **When** the agent calls `list_tasks` with status="incomplete", **Then** only incomplete tasks are returned
4. **Given** a user with no tasks, **When** the agent calls `list_tasks`, **Then** an empty list is returned with no error
5. **Given** an invalid user ID, **When** the agent calls `list_tasks`, **Then** an empty list is returned (not an error, as this is a query operation)

---

### User Story 3 - Task Completion via MCP Tool (Priority: P2)

An AI agent needs to mark a task as complete by calling the MCP `complete_task` tool with a task ID, which updates the task's completed status in the database.

**Why this priority**: Marking tasks as complete is a core user action but depends on tasks existing first. It provides immediate value once task creation and listing are working.

**Independent Test**: Can be fully tested by creating a task via `add_task`, then calling `complete_task` with the task ID, and verifying the task's completed field is set to True in the database and the updated task is returned.

**Acceptance Scenarios**:

1. **Given** an incomplete task, **When** the agent calls `complete_task` with the task ID and user ID, **Then** the task's completed field is set to True and updated_at timestamp is refreshed
2. **Given** a task that is already completed, **When** the agent calls `complete_task`, **Then** the task remains completed and updated_at is refreshed (idempotent operation)
3. **Given** an invalid task ID, **When** the agent calls `complete_task`, **Then** an error is returned indicating task not found
4. **Given** a task ID belonging to a different user, **When** the agent calls `complete_task`, **Then** an error is returned indicating unauthorized access

---

### User Story 4 - Task Deletion via MCP Tool (Priority: P3)

An AI agent needs to delete a task by calling the MCP `delete_task` tool with a task ID, which permanently removes the task from the database.

**Why this priority**: Task deletion is important for user experience but not critical for initial functionality. Users can still create and complete tasks without deletion capability.

**Independent Test**: Can be fully tested by creating a task via `add_task`, then calling `delete_task` with the task ID, and verifying the task no longer exists in the database and a confirmation message is returned.

**Acceptance Scenarios**:

1. **Given** an existing task, **When** the agent calls `delete_task` with the task ID and user ID, **Then** the task is permanently removed from the database and a confirmation message is returned
2. **Given** an invalid task ID, **When** the agent calls `delete_task`, **Then** an error is returned indicating task not found
3. **Given** a task ID belonging to a different user, **When** the agent calls `delete_task`, **Then** an error is returned indicating unauthorized access
4. **Given** a task that was already deleted, **When** the agent calls `delete_task`, **Then** an error is returned indicating task not found (idempotent from user perspective)

---

### User Story 5 - Task Update via MCP Tool (Priority: P3)

An AI agent needs to update a task's title or description by calling the MCP `update_task` tool with a task ID and new values, which updates the task in the database.

**Why this priority**: Task updates provide convenience but are not essential for basic task management. Users can delete and recreate tasks as a workaround if needed.

**Independent Test**: Can be fully tested by creating a task via `add_task`, then calling `update_task` with the task ID and new title/description, and verifying the task's fields are updated in the database and the updated task is returned.

**Acceptance Scenarios**:

1. **Given** an existing task, **When** the agent calls `update_task` with a new title, **Then** the task's title is updated and updated_at timestamp is refreshed
2. **Given** an existing task, **When** the agent calls `update_task` with a new description, **Then** the task's description is updated and updated_at timestamp is refreshed
3. **Given** an existing task, **When** the agent calls `update_task` with both new title and description, **Then** both fields are updated
4. **Given** an existing task, **When** the agent calls `update_task` with neither title nor description, **Then** an error is returned indicating at least one field must be provided
5. **Given** an invalid task ID, **When** the agent calls `update_task`, **Then** an error is returned indicating task not found
6. **Given** a task ID belonging to a different user, **When** the agent calls `update_task`, **Then** an error is returned indicating unauthorized access
7. **Given** a new title exceeding 200 characters, **When** the agent calls `update_task`, **Then** an error is returned indicating title length violation
8. **Given** a new description exceeding 1000 characters, **When** the agent calls `update_task`, **Then** an error is returned indicating description length violation

---

### Edge Cases

- What happens when the database connection is lost during a tool call? System should return a clear error message indicating temporary unavailability and the operation should be retryable.
- What happens when two agents try to update the same task simultaneously? Database should handle concurrent updates with optimistic locking or last-write-wins semantics.
- What happens when a user_id is provided in an unexpected format (e.g., not a valid UUID)? Tool should validate input and return a clear error message.
- What happens when the database reaches connection pool limits? System should queue requests or return a clear error indicating temporary unavailability.
- What happens when a task title or description contains special characters (SQL injection attempts, Unicode, emojis)? Input should be properly sanitized and stored safely using parameterized queries.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide an `add_task` tool that accepts user_id, title, and optional description and creates a new task in the database
- **FR-002**: System MUST provide a `list_tasks` tool that accepts user_id and optional status filter and returns all matching tasks from the database
- **FR-003**: System MUST provide a `complete_task` tool that accepts user_id and task_id and sets the task's completed field to True
- **FR-004**: System MUST provide a `delete_task` tool that accepts user_id and task_id and permanently removes the task from the database
- **FR-005**: System MUST provide an `update_task` tool that accepts user_id, task_id, and optional new title/description and updates the task in the database
- **FR-006**: All tools MUST validate user_id and task_id parameters to prevent unauthorized access to other users' tasks
- **FR-007**: All tools MUST be stateless and not store any data in server memory between invocations
- **FR-008**: All tools MUST persist data using SQLModel ORM with Neon PostgreSQL as the database
- **FR-009**: All tools MUST return structured error messages for invalid inputs, database errors, and authorization failures
- **FR-010**: All tools MUST use the official MCP SDK for tool registration and invocation
- **FR-011**: Task titles MUST be limited to 200 characters maximum
- **FR-012**: Task descriptions MUST be limited to 1000 characters maximum
- **FR-013**: All tools MUST be compatible with OpenAI Agents SDK tool calling format
- **FR-014**: All tools MUST update the task's updated_at timestamp when modifying task data
- **FR-015**: All database operations MUST use parameterized queries to prevent SQL injection
- **FR-016**: Tool responses MUST include sufficient detail for the AI agent to generate user-friendly confirmation messages

### Key Entities

- **Task**: Represents a user's todo item with title, description, completion status, and timestamps. Links to a specific user via user_id foreign key. Includes auto-generated UUID primary key, created_at and updated_at timestamps.
- **User**: Represents a user account (assumed to exist from Phase II authentication system). Tasks are scoped to individual users via user_id foreign key relationship.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: All five MCP tools (`add_task`, `list_tasks`, `complete_task`, `delete_task`, `update_task`) can be invoked successfully by an AI agent and return expected results
- **SC-002**: Task operations complete within 500 milliseconds for 95% of requests under normal load conditions
- **SC-003**: All tool operations correctly persist data to the database and survive server restarts without data loss
- **SC-004**: 100% of task operations enforce user isolation (users cannot access or modify other users' tasks)
- **SC-005**: All edge cases and error scenarios return clear, actionable error messages without exposing implementation details
- **SC-006**: Tool integration tests demonstrate complete CRUD (Create, Read, Update, Delete) task lifecycle
- **SC-007**: The MCP server remains stateless and can be horizontally scaled without shared memory requirements
- **SC-008**: All database queries use parameterized statements with zero SQL injection vulnerabilities detected by security scanning

## Tool Specifications *(feature-specific)*

### Tool 1: add_task

**Purpose**: Create a new task for a user and persist it to the database.

**Parameters**:
- `user_id` (string, required): UUID of the user creating the task
- `title` (string, required): Task title, maximum 200 characters
- `description` (string, optional): Task description, maximum 1000 characters

**Return Schema**:
```json
{
  "id": "uuid",
  "user_id": "uuid",
  "title": "string",
  "description": "string",
  "completed": false,
  "created_at": "ISO 8601 datetime",
  "updated_at": "ISO 8601 datetime"
}
```

**Error Cases**:
- Invalid or missing user_id: "User not found or invalid user ID"
- Missing title: "Task title is required"
- Title exceeds 200 characters: "Task title cannot exceed 200 characters"
- Description exceeds 1000 characters: "Task description cannot exceed 1000 characters"
- Database connection error: "Unable to save task. Please try again."

**Example Input**:
```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "title": "Buy groceries",
  "description": "Milk, eggs, bread, and butter"
}
```

**Example Output**:
```json
{
  "id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "title": "Buy groceries",
  "description": "Milk, eggs, bread, and butter",
  "completed": false,
  "created_at": "2026-02-09T14:30:00Z",
  "updated_at": "2026-02-09T14:30:00Z"
}
```

---

### Tool 2: list_tasks

**Purpose**: Retrieve all tasks for a user, optionally filtered by completion status.

**Parameters**:
- `user_id` (string, required): UUID of the user whose tasks to retrieve
- `status` (string, optional): Filter by status - "completed", "incomplete", or omit for all tasks

**Return Schema**:
```json
[
  {
    "id": "uuid",
    "user_id": "uuid",
    "title": "string",
    "description": "string",
    "completed": boolean,
    "created_at": "ISO 8601 datetime",
    "updated_at": "ISO 8601 datetime"
  }
]
```

**Error Cases**:
- Invalid user_id format: "Invalid user ID format"
- Invalid status parameter: "Status must be 'completed', 'incomplete', or omitted"
- Database connection error: "Unable to retrieve tasks. Please try again."

**Example Input**:
```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "incomplete"
}
```

**Example Output**:
```json
[
  {
    "id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
    "user_id": "550e8400-e29b-41d4-a716-446655440000",
    "title": "Buy groceries",
    "description": "Milk, eggs, bread, and butter",
    "completed": false,
    "created_at": "2026-02-09T14:30:00Z",
    "updated_at": "2026-02-09T14:30:00Z"
  },
  {
    "id": "3f1e2d4c-8b7a-4e5f-9c3d-1a2b3c4d5e6f",
    "user_id": "550e8400-e29b-41d4-a716-446655440000",
    "title": "Call dentist",
    "description": "",
    "completed": false,
    "created_at": "2026-02-09T15:00:00Z",
    "updated_at": "2026-02-09T15:00:00Z"
  }
]
```

---

### Tool 3: complete_task

**Purpose**: Mark a task as completed by setting its completed field to True.

**Parameters**:
- `user_id` (string, required): UUID of the user who owns the task
- `task_id` (string, required): UUID of the task to complete

**Return Schema**:
```json
{
  "id": "uuid",
  "user_id": "uuid",
  "title": "string",
  "description": "string",
  "completed": true,
  "created_at": "ISO 8601 datetime",
  "updated_at": "ISO 8601 datetime"
}
```

**Error Cases**:
- Invalid task_id: "Task not found"
- Task belongs to different user: "You do not have permission to modify this task"
- Invalid user_id format: "Invalid user ID format"
- Database connection error: "Unable to update task. Please try again."

**Example Input**:
```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "task_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7"
}
```

**Example Output**:
```json
{
  "id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "title": "Buy groceries",
  "description": "Milk, eggs, bread, and butter",
  "completed": true,
  "created_at": "2026-02-09T14:30:00Z",
  "updated_at": "2026-02-09T16:45:00Z"
}
```

---

### Tool 4: delete_task

**Purpose**: Permanently remove a task from the database.

**Parameters**:
- `user_id` (string, required): UUID of the user who owns the task
- `task_id` (string, required): UUID of the task to delete

**Return Schema**:
```json
{
  "message": "Task deleted successfully",
  "task_id": "uuid"
}
```

**Error Cases**:
- Invalid task_id: "Task not found"
- Task belongs to different user: "You do not have permission to delete this task"
- Invalid user_id format: "Invalid user ID format"
- Database connection error: "Unable to delete task. Please try again."

**Example Input**:
```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "task_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7"
}
```

**Example Output**:
```json
{
  "message": "Task deleted successfully",
  "task_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7"
}
```

---

### Tool 5: update_task

**Purpose**: Update a task's title and/or description.

**Parameters**:
- `user_id` (string, required): UUID of the user who owns the task
- `task_id` (string, required): UUID of the task to update
- `title` (string, optional): New task title, maximum 200 characters
- `description` (string, optional): New task description, maximum 1000 characters

**Return Schema**:
```json
{
  "id": "uuid",
  "user_id": "uuid",
  "title": "string",
  "description": "string",
  "completed": boolean,
  "created_at": "ISO 8601 datetime",
  "updated_at": "ISO 8601 datetime"
}
```

**Error Cases**:
- Invalid task_id: "Task not found"
- Task belongs to different user: "You do not have permission to modify this task"
- Neither title nor description provided: "At least one field (title or description) must be provided"
- Title exceeds 200 characters: "Task title cannot exceed 200 characters"
- Description exceeds 1000 characters: "Task description cannot exceed 1000 characters"
- Invalid user_id format: "Invalid user ID format"
- Database connection error: "Unable to update task. Please try again."

**Example Input**:
```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "task_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "title": "Buy groceries at Whole Foods",
  "description": "Milk, eggs, bread, butter, and cheese"
}
```

**Example Output**:
```json
{
  "id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "title": "Buy groceries at Whole Foods",
  "description": "Milk, eggs, bread, butter, and cheese",
  "completed": false,
  "created_at": "2026-02-09T14:30:00Z",
  "updated_at": "2026-02-09T17:15:00Z"
}
```

## Assumptions

- User authentication and user_id validation is handled by the existing Phase II authentication system; MCP tools receive valid user_id values from authenticated requests
- Database schema for tasks already exists or will be created during MCP server initialization using SQLModel migrations
- Neon PostgreSQL connection string is provided via environment variables
- The MCP server will handle database connection pooling and error recovery
- Task IDs are generated as UUIDs by the database or ORM layer
- Timestamps (created_at, updated_at) are managed automatically by the database or ORM
- The OpenAI Agents SDK will handle tool call formatting and response parsing according to MCP protocol specifications
- Concurrent access to the same task will use database transaction isolation to prevent race conditions
- The MCP server will implement proper input validation and sanitization before database operations

## Dependencies

- **Phase II Authentication System**: Provides user_id values and ensures only authenticated users can access tools
- **Neon PostgreSQL Database**: Must be provisioned and accessible with appropriate connection credentials
- **Official MCP SDK**: Required for tool registration and protocol compliance
- **SQLModel ORM**: Required for database schema definition and query execution
- **OpenAI Agents SDK**: AI agent framework that will invoke these MCP tools

## Out of Scope

- User authentication and session management (handled by Phase II system)
- Frontend UI for task management (existing Phase II frontend continues to work)
- AI agent conversation logic and natural language understanding (separate component)
- Real-time task notifications or webhooks
- Task sharing or collaboration features
- Task categories, tags, or advanced organization features
- Task due dates, reminders, or scheduling
- Task priority levels or ordering
- Bulk task operations (delete all, complete all, etc.)
- Task search or filtering beyond completion status
- Conversation history storage (separate MCP tools or database tables)
