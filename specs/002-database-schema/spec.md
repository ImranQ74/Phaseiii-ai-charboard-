# Feature Specification: Database Schema for Todo AI Chatbot

**Feature Branch**: `002-database-schema`
**Created**: 2026-02-09
**Status**: Draft
**Input**: User description: "Database Specification - Create a database schema specification using SQLModel for a Todo AI Chatbot with models for Task, Conversation, and Message supporting stateless server design, conversation resumption, and multi-user isolation"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Task Data Persistence (Priority: P1)

The system needs to store task information for each user with unique identifiers, task details, completion status, and automatic timestamps, ensuring tasks survive server restarts and support multi-user isolation.

**Why this priority**: Task persistence is the foundation of the entire todo system. Without reliable task storage, no other features can function. This is the absolute minimum viable product.

**Independent Test**: Can be fully tested by creating a task record in the database, restarting the server, and verifying the task still exists with all fields intact and accessible only to the owning user.

**Acceptance Scenarios**:

1. **Given** a user creates a task, **When** the task is saved to the database, **Then** a unique task ID is generated automatically and all fields are persisted
2. **Given** a task exists in the database, **When** the server restarts, **Then** the task remains accessible with all original data intact
3. **Given** multiple users create tasks, **When** querying tasks by user_id, **Then** each user sees only their own tasks
4. **Given** a task is created, **When** the created_at timestamp is checked, **Then** it is automatically set to the current time
5. **Given** a task is updated, **When** the updated_at timestamp is checked, **Then** it is automatically refreshed to the current time
6. **Given** a task with completed=false, **When** the task is marked complete, **Then** the completed field updates to true and the change persists
7. **Given** tasks from different users, **When** filtering by user_id, **Then** no cross-user data leakage occurs

---

### User Story 2 - Conversation Data Persistence (Priority: P1)

The system needs to store conversation metadata for each user to group related messages together, enabling conversation resumption after server restart and supporting multiple concurrent conversations per user.

**Why this priority**: Conversation persistence is essential for the AI chatbot to maintain context. Without conversation records, the AI cannot resume discussions or understand message history.

**Independent Test**: Can be fully tested by creating a conversation record in the database, associating it with a user, restarting the server, and verifying the conversation still exists and can be used to group messages.

**Acceptance Scenarios**:

1. **Given** a user starts a new chat session, **When** a conversation is created, **Then** a unique conversation ID is generated and linked to the user_id
2. **Given** a conversation exists in the database, **When** the server restarts, **Then** the conversation record remains accessible
3. **Given** multiple users have conversations, **When** querying conversations by user_id, **Then** each user sees only their own conversations
4. **Given** a conversation is created, **When** the created_at timestamp is checked, **Then** it is automatically set to the current time
5. **Given** a user has multiple conversations, **When** listing conversations, **Then** all conversations for that user are returned in chronological order

---

### User Story 3 - Message History Persistence (Priority: P1)

The system needs to store all messages (user and AI assistant) within conversations with timestamps, role identification, content, and optional tool call logs, supporting full conversation resumption and context reconstruction.

**Why this priority**: Message history is critical for the AI to understand context and generate relevant responses. Without message persistence, every interaction would be stateless and the AI couldn't reference previous exchanges.

**Independent Test**: Can be fully tested by creating a conversation, adding multiple messages (user and assistant), restarting the server, and verifying all messages are retrieved in correct order with complete content and metadata.

**Acceptance Scenarios**:

1. **Given** a conversation exists, **When** a user message is stored, **Then** the message is saved with role="user", content, and timestamp
2. **Given** a conversation exists, **When** an assistant message is stored, **Then** the message is saved with role="assistant", content, optional tool_calls JSON, and timestamp
3. **Given** messages exist in a conversation, **When** querying messages by conversation_id, **Then** all messages are returned in chronological order (oldest first)
4. **Given** messages exist in the database, **When** the server restarts, **Then** full conversation history is retrievable
5. **Given** multiple conversations with messages, **When** querying messages by conversation_id, **Then** only messages from that specific conversation are returned (no cross-conversation leakage)
6. **Given** a message with tool_calls data, **When** the message is stored and retrieved, **Then** the tool_calls JSON is preserved exactly
7. **Given** messages with Unicode characters and emojis, **When** stored and retrieved, **Then** all characters are preserved correctly

---

### User Story 4 - Efficient Query Performance (Priority: P2)

The system needs to provide fast query performance for common operations like retrieving user tasks, listing conversation messages, and checking task completion status through appropriate database indexes.

**Why this priority**: Query performance directly impacts user experience. While not critical for basic functionality, slow queries will make the system unusable at scale.

**Independent Test**: Can be fully tested by creating thousands of tasks, conversations, and messages, then measuring query performance for common operations (e.g., list all incomplete tasks for a user, retrieve all messages in a conversation).

**Acceptance Scenarios**:

1. **Given** 10,000 tasks across 100 users, **When** querying tasks for a single user, **Then** results are returned in under 100 milliseconds
2. **Given** 1,000 messages in a conversation, **When** retrieving all messages for that conversation, **Then** results are returned in under 200 milliseconds
3. **Given** multiple concurrent queries by different users, **When** all queries execute simultaneously, **Then** each query completes within expected time bounds without blocking
4. **Given** tasks with various completion statuses, **When** filtering by user_id and completed status, **Then** the query uses appropriate indexes and returns quickly
5. **Given** conversations with many messages, **When** retrieving messages ordered by timestamp, **Then** the query uses timestamp index and avoids full table scan

---

### User Story 5 - Data Integrity and Constraints (Priority: P2)

The system needs to enforce data integrity rules including foreign key constraints, NOT NULL requirements, and cascade delete behavior to maintain referential integrity and prevent orphaned records.

**Why this priority**: Data integrity prevents bugs and corruption. While the system can function with basic validation, proper constraints catch errors early and maintain database consistency.

**Independent Test**: Can be fully tested by attempting to create invalid records (e.g., task without user_id, message without conversation_id) and verifying the database rejects them; deleting a conversation and verifying messages are cascade deleted.

**Acceptance Scenarios**:

1. **Given** an attempt to create a task without a user_id, **When** the record is inserted, **Then** the database rejects it with a NOT NULL constraint error
2. **Given** an attempt to create a message without a conversation_id, **When** the record is inserted, **Then** the database rejects it with a foreign key constraint error
3. **Given** a conversation with messages, **When** the conversation is deleted, **Then** all associated messages are automatically cascade deleted
4. **Given** an attempt to create a message with an invalid conversation_id, **When** the record is inserted, **Then** the database rejects it with a foreign key constraint error
5. **Given** tasks with required fields (title), **When** attempting to create a task without title, **Then** the database rejects it
6. **Given** field length limits (title 200 chars, description 1000 chars), **When** attempting to exceed limits, **Then** the database enforces constraints

---

### Edge Cases

- What happens when a conversation has thousands of messages? System should handle pagination efficiently using indexed queries with LIMIT and OFFSET.
- What happens when a user is deleted from the Phase II auth system? Tasks and conversations should be cascade deleted or marked as orphaned (decision impacts data retention policy).
- What happens when concurrent updates modify the same task? Database should use row-level locking or optimistic concurrency control to prevent lost updates.
- What happens when tool_calls JSON is malformed? Database should accept any valid JSON; application layer validates structure.
- What happens when timestamps overflow or have timezone issues? Use UTC timestamps consistently; application layer handles timezone conversion.
- What happens when the database reaches storage limits? Query performance degrades; monitoring should alert before limits are reached; consider archiving old conversations.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide a Task table with fields: id (UUID primary key), user_id (UUID foreign key), title (string max 200 chars NOT NULL), description (string max 1000 chars nullable), completed (boolean NOT NULL default false), created_at (timestamp NOT NULL), updated_at (timestamp NOT NULL)
- **FR-002**: System MUST provide a Conversation table with fields: id (UUID primary key), user_id (UUID foreign key NOT NULL), created_at (timestamp NOT NULL)
- **FR-003**: System MUST provide a Message table with fields: id (UUID primary key), conversation_id (UUID foreign key NOT NULL), role (string enum "user"/"assistant" NOT NULL), content (text NOT NULL), tool_calls (JSON nullable), timestamp (timestamp NOT NULL)
- **FR-004**: System MUST create an index on tasks.user_id for fast user task lookups
- **FR-005**: System MUST create an index on tasks.user_id and tasks.completed for filtered task queries
- **FR-006**: System MUST create an index on conversations.user_id for fast user conversation lookups
- **FR-007**: System MUST create an index on messages.conversation_id for fast message retrieval
- **FR-008**: System MUST create an index on messages.conversation_id and messages.timestamp for ordered message retrieval
- **FR-009**: System MUST enforce foreign key constraint from tasks.user_id to users table (assumed from Phase II)
- **FR-010**: System MUST enforce foreign key constraint from conversations.user_id to users table
- **FR-011**: System MUST enforce foreign key constraint from messages.conversation_id to conversations table with CASCADE DELETE
- **FR-012**: System MUST automatically set created_at timestamps to current UTC time on record creation
- **FR-013**: System MUST automatically update updated_at timestamps to current UTC time on record modification (tasks only)
- **FR-014**: System MUST enforce NOT NULL constraints on all required fields
- **FR-015**: System MUST enforce length constraints on task title (200 chars) and description (1000 chars)
- **FR-016**: System MUST use UUID type for all primary and foreign key identifiers
- **FR-017**: System MUST support storing valid JSON in messages.tool_calls field
- **FR-018**: System MUST ensure tasks.user_id and conversations.user_id allow filtering for multi-user isolation
- **FR-019**: System MUST cascade delete messages when a conversation is deleted
- **FR-020**: System MUST use TEXT type for message.content to support long messages without truncation

### Key Entities

- **Task**: Represents a user's todo item with title, description, completion status, and timestamps. Belongs to a single user. Includes auto-generated UUID, created/updated timestamps, and completed flag.
- **Conversation**: Represents a chat session between user and AI assistant. Groups related messages together. Belongs to a single user. Includes auto-generated UUID and created timestamp.
- **Message**: Represents a single message in a conversation (either from user or assistant). Includes message content, role indicator, optional tool call logs, and timestamp. Belongs to a single conversation with CASCADE DELETE.
- **User**: Represents a user account (existing from Phase II). Tasks and conversations link to users via user_id foreign keys. Assumed to have UUID primary key.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: All data persists across server restarts with 100% data retention (no data loss)
- **SC-002**: Task queries filtered by user_id return results in under 100 milliseconds for datasets with up to 10,000 tasks
- **SC-003**: Message retrieval for conversations with up to 1,000 messages completes in under 200 milliseconds
- **SC-004**: 100% of database operations enforce multi-user isolation (users cannot access other users' data through database queries)
- **SC-005**: Foreign key constraints prevent 100% of invalid data insertions (orphaned records, invalid references)
- **SC-006**: Timestamps are consistent with UTC timezone across all records with zero timezone-related bugs
- **SC-007**: Database schema supports at least 100,000 tasks, 10,000 conversations, and 100,000 messages without performance degradation
- **SC-008**: All indexed queries show measurable performance improvement (at least 10x faster) compared to full table scans

## Database Schema Specifications *(feature-specific)*

### Table 1: tasks

**Purpose**: Store user todo items with completion status and timestamps.

**Fields**:
- `id` (UUID, PRIMARY KEY): Unique identifier for the task, auto-generated
- `user_id` (UUID, NOT NULL, FOREIGN KEY → users.id): References the user who owns this task
- `title` (VARCHAR(200), NOT NULL): Task title, maximum 200 characters
- `description` (VARCHAR(1000), NULLABLE): Optional task description, maximum 1000 characters
- `completed` (BOOLEAN, NOT NULL, DEFAULT false): Task completion status
- `created_at` (TIMESTAMP, NOT NULL, DEFAULT CURRENT_TIMESTAMP): When the task was created (UTC)
- `updated_at` (TIMESTAMP, NOT NULL, DEFAULT CURRENT_TIMESTAMP, ON UPDATE CURRENT_TIMESTAMP): When the task was last modified (UTC)

**Indexes**:
- Primary index on `id` (auto-created)
- Index on `user_id` for user task lookups: `idx_tasks_user_id`
- Composite index on `(user_id, completed)` for filtered queries: `idx_tasks_user_completed`
- Index on `created_at` for chronological sorting: `idx_tasks_created_at`

**Constraints**:
- PRIMARY KEY on `id`
- FOREIGN KEY `user_id` REFERENCES `users(id)` ON DELETE CASCADE
- NOT NULL constraints on `id`, `user_id`, `title`, `completed`, `created_at`, `updated_at`
- CHECK constraint on `LENGTH(title) <= 200`
- CHECK constraint on `LENGTH(description) <= 1000`

**Relationships**:
- Many-to-One with users table (many tasks belong to one user)

---

### Table 2: conversations

**Purpose**: Store conversation metadata grouping related messages.

**Fields**:
- `id` (UUID, PRIMARY KEY): Unique identifier for the conversation, auto-generated
- `user_id` (UUID, NOT NULL, FOREIGN KEY → users.id): References the user who owns this conversation
- `created_at` (TIMESTAMP, NOT NULL, DEFAULT CURRENT_TIMESTAMP): When the conversation was started (UTC)

**Indexes**:
- Primary index on `id` (auto-created)
- Index on `user_id` for user conversation lookups: `idx_conversations_user_id`
- Index on `created_at` for chronological sorting: `idx_conversations_created_at`

**Constraints**:
- PRIMARY KEY on `id`
- FOREIGN KEY `user_id` REFERENCES `users(id)` ON DELETE CASCADE
- NOT NULL constraints on `id`, `user_id`, `created_at`

**Relationships**:
- Many-to-One with users table (many conversations belong to one user)
- One-to-Many with messages table (one conversation has many messages)

---

### Table 3: messages

**Purpose**: Store individual messages within conversations with role, content, and tool call logs.

**Fields**:
- `id` (UUID, PRIMARY KEY): Unique identifier for the message, auto-generated
- `conversation_id` (UUID, NOT NULL, FOREIGN KEY → conversations.id): References the conversation this message belongs to
- `role` (VARCHAR(20), NOT NULL): Message role, either "user" or "assistant"
- `content` (TEXT, NOT NULL): Message text content, supports long messages
- `tool_calls` (JSON, NULLABLE): Optional JSON array of tool invocations made by the assistant
- `timestamp` (TIMESTAMP, NOT NULL, DEFAULT CURRENT_TIMESTAMP): When the message was created (UTC)

**Indexes**:
- Primary index on `id` (auto-created)
- Index on `conversation_id` for message retrieval: `idx_messages_conversation_id`
- Composite index on `(conversation_id, timestamp)` for ordered retrieval: `idx_messages_conversation_timestamp`

**Constraints**:
- PRIMARY KEY on `id`
- FOREIGN KEY `conversation_id` REFERENCES `conversations(id)` ON DELETE CASCADE
- NOT NULL constraints on `id`, `conversation_id`, `role`, `content`, `timestamp`
- CHECK constraint on `role IN ('user', 'assistant')`

**Relationships**:
- Many-to-One with conversations table (many messages belong to one conversation)
- CASCADE DELETE: When a conversation is deleted, all its messages are automatically deleted

---

### Timestamp Handling

**Strategy**: Use UTC timestamps consistently across all tables.

**Created Timestamps**:
- `tasks.created_at`: Set automatically to current UTC time on INSERT
- `conversations.created_at`: Set automatically to current UTC time on INSERT
- `messages.timestamp`: Set automatically to current UTC time on INSERT

**Updated Timestamps**:
- `tasks.updated_at`: Set automatically to current UTC time on INSERT and UPDATE
- Conversations and messages do not have updated_at fields (immutable after creation)

**Application Layer Responsibilities**:
- Convert UTC timestamps to user's local timezone for display
- Send timestamps to database in UTC format
- Store all timestamps without timezone offset (UTC assumed)

---

### Example Queries

**Query 1: Get all incomplete tasks for a user**
```sql
SELECT * FROM tasks
WHERE user_id = ? AND completed = false
ORDER BY created_at DESC;
-- Uses idx_tasks_user_completed composite index
```

**Query 2: Get all messages in a conversation (ordered)**
```sql
SELECT * FROM messages
WHERE conversation_id = ?
ORDER BY timestamp ASC;
-- Uses idx_messages_conversation_timestamp composite index
```

**Query 3: Get all conversations for a user**
```sql
SELECT * FROM conversations
WHERE user_id = ?
ORDER BY created_at DESC;
-- Uses idx_conversations_user_id index
```

**Query 4: Mark task as complete**
```sql
UPDATE tasks
SET completed = true, updated_at = CURRENT_TIMESTAMP
WHERE id = ? AND user_id = ?;
-- User_id check enforces multi-user isolation
```

## Assumptions

- The users table from Phase II authentication system exists with UUID primary key (id field)
- The database supports UUID generation (either via database function or application layer)
- The database supports JSON data type for storing tool_calls (PostgreSQL/MySQL/SQLite 3.38+)
- ON UPDATE CURRENT_TIMESTAMP behavior is supported (or equivalent trigger mechanism)
- CASCADE DELETE is supported for foreign key constraints
- CHECK constraints are supported for validation
- Application layer will handle UUID generation if database does not support auto-generation
- Concurrent access uses database row-level locking or optimistic concurrency control
- Database connection pooling is configured at the application/MCP server level
- Index maintenance (vacuuming, statistics updates) is handled by database configuration
- Data retention policy for old conversations/messages will be determined later (currently unlimited retention)

## Dependencies

- **Phase II Authentication System**: Provides the users table with UUID primary keys
- **Database Engine**: PostgreSQL (Neon), MySQL, or SQLite with UUID and JSON support
- **SQLModel ORM**: Python library for defining models and generating migrations
- **Database Migrations Tool**: Alembic (SQLModel default) or equivalent for schema versioning

## Out of Scope

- Database backup and recovery procedures (infrastructure concern)
- Data archiving and retention policies (future enhancement)
- Full-text search on task titles/descriptions (future enhancement)
- Database replication and sharding (scalability concern for later)
- Soft delete functionality (current design uses hard deletes)
- Audit logging of database changes (future security enhancement)
- Data encryption at rest (infrastructure/compliance concern)
- Database performance monitoring and alerting (operations concern)
- Migration strategy from Phase II schema (assumes clean Phase III start)
- Message threading or reply references (current design is linear conversation)
- Attachment storage for messages (future enhancement)
- Task categories, tags, or hierarchies (future enhancement)
