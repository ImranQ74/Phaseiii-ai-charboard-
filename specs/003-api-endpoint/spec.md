# Feature Specification: Stateless Chat API Endpoint

**Feature Branch**: `003-api-endpoint`
**Created**: 2026-02-09
**Status**: Draft
**Input**: User description: "API Specification - Write a precise API specification for a stateless chat endpoint in FastAPI (POST /api/{user_id}/chat) with request/response schemas, conversation lifecycle logic, database read/write sequence, error scenarios, and tool call logging compliant with stateless architecture and MCP-driven execution"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Send Message and Receive AI Response (Priority: P1)

A user needs to send a natural language message to the AI chatbot and receive an intelligent response, with the system managing conversation context, invoking appropriate MCP tools, and persisting all data to the database.

**Why this priority**: This is the core functionality of the entire AI chatbot. Without a working chat endpoint, no user interaction is possible. This is the absolute minimum viable product.

**Independent Test**: Can be fully tested by sending a POST request with a user message, verifying the response contains the AI's reply and any tool calls, then querying the database to confirm the message was persisted with correct conversation_id.

**Acceptance Scenarios**:

1. **Given** a user sends their first message, **When** the endpoint is called, **Then** a new conversation is created, the message is stored, the AI generates a response, and the response is returned with conversation_id
2. **Given** a user sends a follow-up message with conversation_id, **When** the endpoint is called, **Then** the full conversation history is retrieved, the AI generates a contextual response, and both messages are persisted
3. **Given** a user sends a message requiring tool invocation (e.g., "add buy milk to my tasks"), **When** the endpoint processes it, **Then** the AI calls the add_task MCP tool, receives the result, and returns a confirmation message
4. **Given** a user sends a message without conversation_id, **When** the endpoint is called, **Then** the system automatically creates a new conversation and returns the new conversation_id in the response
5. **Given** the server restarts, **When** a user sends a message with an existing conversation_id, **Then** the full conversation history is retrieved from the database and the AI responds with context

---

### User Story 2 - Conversation Context Retrieval (Priority: P1)

The system needs to retrieve full conversation history from the database before invoking the AI agent to ensure the agent has complete context for generating relevant responses.

**Why this priority**: Conversation context is essential for the AI to understand references (e.g., "delete that task", "what did I add earlier?"). Without context retrieval, the chatbot would be stateless in a bad way (forgetting everything).

**Independent Test**: Can be fully tested by creating a conversation with multiple messages in the database, sending a new message referencing previous context, and verifying the AI's response demonstrates understanding of prior messages.

**Acceptance Scenarios**:

1. **Given** a conversation with 5 prior messages, **When** a new message is sent, **Then** all 5 messages are retrieved and passed to the AI agent
2. **Given** a conversation with both user and assistant messages, **When** retrieving history, **Then** messages are ordered chronologically (oldest first)
3. **Given** a conversation with messages containing tool_calls data, **When** retrieving history, **Then** tool_calls JSON is preserved and included in agent context
4. **Given** an invalid conversation_id, **When** attempting to retrieve history, **Then** an error is returned indicating conversation not found
5. **Given** a conversation_id belonging to a different user, **When** attempting to retrieve it, **Then** an error is returned indicating unauthorized access

---

### User Story 3 - Tool Call Execution and Logging (Priority: P1)

The system needs to invoke MCP tools when the AI agent decides they're needed, capture the tool results, include them in the agent's context, and log all tool calls in the assistant's message for auditing and debugging.

**Why this priority**: Tool integration is what makes the chatbot useful for task management. Without tool calls, the AI can only provide conversational responses without taking actions.

**Independent Test**: Can be fully tested by sending a message like "add finish report to my tasks", verifying the add_task tool is called, the task is created in the database, and the assistant's message includes tool_calls JSON with the invocation details.

**Acceptance Scenarios**:

1. **Given** a user message "add buy milk to my tasks", **When** the AI processes it, **Then** the add_task tool is invoked with correct parameters and the result is included in the response
2. **Given** a user message "show me my tasks", **When** the AI processes it, **Then** the list_tasks tool is invoked and task list is included in the natural language response
3. **Given** a user message "mark the meeting task as done", **When** the AI processes it, **Then** the list_tasks tool is called first (to identify which task), then complete_task is called
4. **Given** multiple tool calls in sequence, **When** the AI executes them, **Then** all tool calls are logged in the assistant message's tool_calls field as a JSON array
5. **Given** a tool call fails, **When** the AI receives the error, **Then** the error is included in the response and the assistant generates a user-friendly error message

---

### User Story 4 - Stateless Request Processing (Priority: P1)

The system needs to process each request independently without relying on server memory, loading all required context from the database and persisting all changes before returning the response.

**Why this priority**: Statelessness is a core architectural principle (Constitution Principle I). Without it, the system cannot scale horizontally or survive server restarts.

**Independent Test**: Can be fully tested by processing a request, restarting the server, processing another request in the same conversation, and verifying the AI has full context and no data is lost.

**Acceptance Scenarios**:

1. **Given** a request is received, **When** processing begins, **Then** no server memory state is used (all data loaded from database)
2. **Given** a request completes, **When** the response is returned, **Then** all conversation state is persisted to the database
3. **Given** the server restarts between requests, **When** a new request arrives, **Then** processing continues normally without errors
4. **Given** multiple concurrent requests for different users, **When** processed simultaneously, **Then** no shared state causes interference
5. **Given** a request fails mid-processing, **When** the same request is retried, **Then** database transactions ensure no partial state is persisted

---

### User Story 5 - Error Handling and User Feedback (Priority: P2)

The system needs to handle error scenarios gracefully (invalid input, tool failures, database errors) and return clear, actionable error messages without exposing implementation details.

**Why this priority**: Error handling is important for user experience but the system can function with basic error responses. Comprehensive error handling improves reliability.

**Independent Test**: Can be fully tested by intentionally triggering various error conditions (missing user_id, invalid conversation_id, tool failure, database unavailable) and verifying appropriate error responses are returned.

**Acceptance Scenarios**:

1. **Given** a request with missing user_id, **When** the endpoint is called, **Then** a 400 Bad Request error is returned with message "User ID is required"
2. **Given** a request with invalid conversation_id format, **When** the endpoint is called, **Then** a 400 Bad Request error is returned with message "Invalid conversation ID format"
3. **Given** a conversation_id that doesn't exist, **When** the endpoint is called, **Then** a 404 Not Found error is returned with message "Conversation not found"
4. **Given** a database connection failure, **When** the endpoint is called, **Then** a 503 Service Unavailable error is returned with message "Service temporarily unavailable"
5. **Given** an MCP tool returns an error, **When** the AI receives it, **Then** the error is included in the response but the assistant message still persists
6. **Given** a request with empty message content, **When** the endpoint is called, **Then** a 400 Bad Request error is returned with message "Message content cannot be empty"

---

### Edge Cases

- What happens when a user sends an extremely long message (>10,000 characters)? System should enforce a maximum content length and return a clear error if exceeded.
- What happens when a conversation has hundreds of messages? System should implement pagination or limit history retrieval to recent N messages (e.g., last 50) for performance.
- What happens when the AI agent times out or takes >30 seconds to respond? System should implement request timeout and return a clear timeout error.
- What happens when concurrent requests try to add messages to the same conversation? Database should use transaction isolation to ensure messages are ordered correctly by timestamp.
- What happens when the OpenAI API is down or rate-limited? System should catch API errors and return a user-friendly error message.
- What happens when tool_calls JSON becomes very large (complex nested tool invocations)? System should handle JSON storage up to reasonable limits (e.g., 10KB per message).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide a POST endpoint at /api/{user_id}/chat accepting JSON request body
- **FR-002**: Request body MUST include message (string, required) and conversation_id (UUID, optional)
- **FR-003**: System MUST validate user_id parameter is a valid UUID format
- **FR-004**: System MUST create a new conversation if conversation_id is not provided or is null
- **FR-005**: System MUST retrieve full conversation history from database if conversation_id is provided
- **FR-006**: System MUST enforce user ownership of conversation (user_id in URL must match conversation.user_id)
- **FR-007**: System MUST persist the user's message to the messages table before invoking the AI agent
- **FR-008**: System MUST pass full conversation history to the OpenAI Agent SDK for context
- **FR-009**: System MUST allow the AI agent to invoke MCP tools (add_task, list_tasks, complete_task, delete_task, update_task)
- **FR-010**: System MUST capture all tool call results and include them in the agent's context
- **FR-011**: System MUST log all tool invocations in the assistant message's tool_calls field as JSON array
- **FR-012**: System MUST persist the assistant's response message to the messages table
- **FR-013**: Response body MUST include conversation_id, message (assistant response), and tool_calls array
- **FR-014**: System MUST return 400 Bad Request for invalid input (missing message, invalid UUID format)
- **FR-015**: System MUST return 404 Not Found for non-existent or unauthorized conversation_id
- **FR-016**: System MUST return 503 Service Unavailable for database connection failures
- **FR-017**: System MUST enforce message content length limit (e.g., 10,000 characters maximum)
- **FR-018**: System MUST process requests without relying on server memory state (fully stateless)
- **FR-019**: System MUST use database transactions to ensure atomicity of message persistence
- **FR-020**: System MUST include request_id in responses for debugging and tracing

### Key Entities

- **ChatRequest**: Incoming request payload containing message content and optional conversation_id
- **ChatResponse**: Outgoing response containing conversation_id, assistant message, and tool_calls log
- **ConversationContext**: Full message history retrieved from database and passed to AI agent
- **ToolCallLog**: Record of MCP tool invocations with parameters and results
- **ErrorResponse**: Standardized error payload with status code, message, and optional details

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Chat endpoint responds within 5 seconds for 95% of requests (excluding AI processing time)
- **SC-002**: 100% of conversation state persists to database before response is returned (no data loss on server restart)
- **SC-003**: 100% of requests are processed statelessly (no shared memory between requests)
- **SC-004**: Tool calls are successfully logged in 100% of assistant messages that invoke tools
- **SC-005**: Error responses include actionable user-friendly messages without exposing implementation details in 100% of error cases
- **SC-006**: Conversation context retrieval completes within 500ms for conversations with up to 100 messages
- **SC-007**: The endpoint correctly handles at least 50 concurrent requests without data corruption or race conditions
- **SC-008**: 100% of user ownership checks prevent unauthorized access to other users' conversations

## API Specification *(feature-specific)*

### Endpoint Definition

**Method**: POST
**Path**: `/api/{user_id}/chat`
**Description**: Send a message to the AI chatbot and receive a response with optional tool call execution

**Path Parameters**:
- `user_id` (UUID, required): The authenticated user's unique identifier

**Request Headers**:
- `Content-Type: application/json` (required)
- `Authorization: Bearer <token>` (assumed handled by Phase II auth middleware)

---

### Request Schema

**Content-Type**: `application/json`

```json
{
  "message": "string (required, max 10000 chars)",
  "conversation_id": "uuid (optional, nullable)"
}
```

**Fields**:
- `message` (string, required): The user's message content, maximum 10,000 characters
- `conversation_id` (UUID, optional): Existing conversation ID to continue, or null/omitted to start new conversation

**Example Request** (New Conversation):
```json
POST /api/550e8400-e29b-41d4-a716-446655440000/chat

{
  "message": "Add buy groceries to my tasks"
}
```

**Example Request** (Existing Conversation):
```json
POST /api/550e8400-e29b-41d4-a716-446655440000/chat

{
  "message": "What tasks do I have?",
  "conversation_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7"
}
```

---

### Response Schema (Success)

**Status Code**: 200 OK
**Content-Type**: `application/json`

```json
{
  "conversation_id": "uuid",
  "message": "string",
  "tool_calls": [
    {
      "tool": "string",
      "parameters": { "key": "value" },
      "result": { "key": "value" }
    }
  ],
  "request_id": "uuid",
  "timestamp": "ISO 8601 datetime"
}
```

**Fields**:
- `conversation_id` (UUID): The conversation ID (newly created or provided)
- `message` (string): The AI assistant's response message
- `tool_calls` (array): List of MCP tools invoked during this request (empty if none)
- `request_id` (UUID): Unique identifier for this request (for debugging)
- `timestamp` (string): When the response was generated (ISO 8601 UTC)

**Example Response** (With Tool Call):
```json
{
  "conversation_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "message": "✅ I've added 'buy groceries' to your tasks.",
  "tool_calls": [
    {
      "tool": "add_task",
      "parameters": {
        "user_id": "550e8400-e29b-41d4-a716-446655440000",
        "title": "buy groceries",
        "description": ""
      },
      "result": {
        "id": "3f1e2d4c-8b7a-4e5f-9c3d-1a2b3c4d5e6f",
        "title": "buy groceries",
        "completed": false,
        "created_at": "2026-02-09T16:30:00Z"
      }
    }
  ],
  "request_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "timestamp": "2026-02-09T16:30:01Z"
}
```

**Example Response** (No Tool Call):
```json
{
  "conversation_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "message": "Hello! I'm your AI task assistant. I can help you manage your todo list. What would you like to do?",
  "tool_calls": [],
  "request_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
  "timestamp": "2026-02-09T16:25:00Z"
}
```

---

### Response Schema (Error)

**Status Codes**: 400, 404, 500, 503
**Content-Type**: `application/json`

```json
{
  "error": {
    "code": "string",
    "message": "string",
    "details": "string (optional)"
  },
  "request_id": "uuid",
  "timestamp": "ISO 8601 datetime"
}
```

**Error Codes**:
- `INVALID_USER_ID`: user_id is not a valid UUID format
- `MISSING_MESSAGE`: message field is required
- `MESSAGE_TOO_LONG`: message exceeds 10,000 character limit
- `INVALID_CONVERSATION_ID`: conversation_id is not a valid UUID format
- `CONVERSATION_NOT_FOUND`: conversation_id does not exist
- `UNAUTHORIZED_CONVERSATION`: conversation does not belong to this user
- `DATABASE_ERROR`: Database connection or query failed
- `AI_AGENT_ERROR`: OpenAI Agent SDK error occurred
- `TOOL_EXECUTION_ERROR`: MCP tool invocation failed (included in response but not as error)
- `SERVICE_UNAVAILABLE`: Temporary service unavailability

**Example Error Response** (400 Bad Request):
```json
{
  "error": {
    "code": "MISSING_MESSAGE",
    "message": "Message content is required",
    "details": "The 'message' field cannot be empty or missing"
  },
  "request_id": "c3d4e5f6-a7b8-9012-cdef-123456789012",
  "timestamp": "2026-02-09T16:35:00Z"
}
```

**Example Error Response** (404 Not Found):
```json
{
  "error": {
    "code": "CONVERSATION_NOT_FOUND",
    "message": "Conversation not found",
    "details": "No conversation exists with ID 7c9e6679-7425-40de-944b-e07fc1f90ae7 for this user"
  },
  "request_id": "d4e5f6a7-b8c9-0123-def1-234567890123",
  "timestamp": "2026-02-09T16:40:00Z"
}
```

---

### Conversation Lifecycle Logic

**Step 1: Request Validation**
1. Validate `user_id` path parameter is valid UUID format
2. Validate request body has `message` field (non-empty, ≤10,000 chars)
3. If `conversation_id` provided, validate it's a valid UUID format
4. Return 400 Bad Request if validation fails

**Step 2: Conversation Resolution**
1. If `conversation_id` is null/omitted:
   - Create new Conversation record with `user_id` and `created_at`
   - Store `conversation_id` for subsequent steps
2. If `conversation_id` is provided:
   - Query Conversation table for record with matching `id`
   - Verify `conversation.user_id` matches `user_id` from path
   - Return 404 Not Found if conversation doesn't exist
   - Return 403 Forbidden if user_id doesn't match

**Step 3: Message Persistence (User Message)**
1. Create Message record with:
   - `conversation_id`: from Step 2
   - `role`: "user"
   - `content`: from request body
   - `tool_calls`: null
   - `timestamp`: current UTC time
2. Commit to database before proceeding

**Step 4: Conversation History Retrieval**
1. Query Messages table for all messages with matching `conversation_id`
2. Order by `timestamp ASC` (oldest first)
3. Format messages for AI agent context:
   - Include role, content, and tool_calls for each message
   - Limit to recent N messages if conversation is very long (e.g., last 50)

**Step 5: AI Agent Invocation**
1. Initialize OpenAI Agent SDK with MCP tool registry
2. Pass full conversation history from Step 4
3. Agent processes the conversation and decides on actions:
   - Generate natural language response
   - Invoke MCP tools if needed (add_task, list_tasks, etc.)
   - Receive tool results and incorporate into response
4. Agent returns final response text and tool_calls array

**Step 6: Message Persistence (Assistant Message)**
1. Create Message record with:
   - `conversation_id`: from Step 2
   - `role`: "assistant"
   - `content`: AI response text from Step 5
   - `tool_calls`: JSON array of tool invocations from Step 5
   - `timestamp`: current UTC time
2. Commit to database before returning response

**Step 7: Response Construction**
1. Build response JSON with:
   - `conversation_id`: from Step 2
   - `message`: AI response from Step 5
   - `tool_calls`: from Step 5
   - `request_id`: newly generated UUID
   - `timestamp`: current UTC time
2. Return 200 OK with response body

---

### Database Read/Write Sequence

**Read Operations** (in order):
1. Query Conversation by `id` and `user_id` (if conversation_id provided)
2. Query Messages by `conversation_id` ordered by `timestamp ASC`

**Write Operations** (in order):
1. INSERT Conversation (if new conversation)
2. INSERT Message (user message) with role="user"
3. INSERT Message (assistant message) with role="assistant", tool_calls

**Transaction Boundaries**:
- User message insert in separate transaction (committed before AI invocation)
- Assistant message insert in separate transaction (committed before response)
- Rationale: If AI invocation fails, user message is still saved; user can retry

**Indexing for Performance**:
- Conversation lookup uses primary key index on conversations.id
- Message retrieval uses composite index on (conversation_id, timestamp)
- User ownership check uses index on conversations.user_id

---

### Error Scenarios

**Scenario 1: Invalid User ID**
- **Trigger**: user_id path parameter is not valid UUID
- **Response**: 400 Bad Request
- **Error Code**: INVALID_USER_ID
- **Message**: "User ID must be a valid UUID"

**Scenario 2: Missing Message**
- **Trigger**: message field is empty, null, or missing
- **Response**: 400 Bad Request
- **Error Code**: MISSING_MESSAGE
- **Message**: "Message content is required"

**Scenario 3: Message Too Long**
- **Trigger**: message content exceeds 10,000 characters
- **Response**: 400 Bad Request
- **Error Code**: MESSAGE_TOO_LONG
- **Message**: "Message cannot exceed 10,000 characters"

**Scenario 4: Invalid Conversation ID**
- **Trigger**: conversation_id is provided but not valid UUID format
- **Response**: 400 Bad Request
- **Error Code**: INVALID_CONVERSATION_ID
- **Message**: "Conversation ID must be a valid UUID"

**Scenario 5: Conversation Not Found**
- **Trigger**: conversation_id doesn't exist in database
- **Response**: 404 Not Found
- **Error Code**: CONVERSATION_NOT_FOUND
- **Message**: "Conversation not found"

**Scenario 6: Unauthorized Conversation Access**
- **Trigger**: conversation.user_id doesn't match user_id from path
- **Response**: 403 Forbidden
- **Error Code**: UNAUTHORIZED_CONVERSATION
- **Message**: "You do not have permission to access this conversation"

**Scenario 7: Database Connection Failure**
- **Trigger**: Database is unreachable or connection pool exhausted
- **Response**: 503 Service Unavailable
- **Error Code**: DATABASE_ERROR
- **Message**: "Service temporarily unavailable. Please try again."

**Scenario 8: AI Agent Timeout**
- **Trigger**: OpenAI Agent SDK takes >30 seconds to respond
- **Response**: 504 Gateway Timeout
- **Error Code**: AI_AGENT_ERROR
- **Message**: "Request timed out. Please try again with a simpler message."

**Scenario 9: Tool Execution Failure**
- **Trigger**: MCP tool returns error (e.g., task not found)
- **Response**: 200 OK (not an error; tool failure is part of conversation)
- **Behavior**: AI agent receives tool error, generates user-friendly explanation, includes failed tool call in tool_calls array with error field

---

### Tool Call Logging

**Format**: JSON array stored in messages.tool_calls field

**Structure**:
```json
[
  {
    "tool": "string (tool name)",
    "parameters": {
      "param1": "value1",
      "param2": "value2"
    },
    "result": {
      "field1": "value1",
      "field2": "value2"
    },
    "error": "string (optional, only if tool failed)"
  }
]
```

**Examples**:

**Successful Tool Call**:
```json
[
  {
    "tool": "add_task",
    "parameters": {
      "user_id": "550e8400-e29b-41d4-a716-446655440000",
      "title": "Buy groceries",
      "description": "Milk, eggs, bread"
    },
    "result": {
      "id": "3f1e2d4c-8b7a-4e5f-9c3d-1a2b3c4d5e6f",
      "title": "Buy groceries",
      "completed": false,
      "created_at": "2026-02-09T16:30:00Z"
    }
  }
]
```

**Multiple Tool Calls**:
```json
[
  {
    "tool": "list_tasks",
    "parameters": {
      "user_id": "550e8400-e29b-41d4-a716-446655440000",
      "status": "incomplete"
    },
    "result": [
      {
        "id": "3f1e2d4c-8b7a-4e5f-9c3d-1a2b3c4d5e6f",
        "title": "Buy groceries",
        "completed": false
      }
    ]
  },
  {
    "tool": "complete_task",
    "parameters": {
      "user_id": "550e8400-e29b-41d4-a716-446655440000",
      "task_id": "3f1e2d4c-8b7a-4e5f-9c3d-1a2b3c4d5e6f"
    },
    "result": {
      "id": "3f1e2d4c-8b7a-4e5f-9c3d-1a2b3c4d5e6f",
      "title": "Buy groceries",
      "completed": true,
      "updated_at": "2026-02-09T16:35:00Z"
    }
  }
]
```

**Failed Tool Call**:
```json
[
  {
    "tool": "complete_task",
    "parameters": {
      "user_id": "550e8400-e29b-41d4-a716-446655440000",
      "task_id": "invalid-uuid"
    },
    "error": "Task not found"
  }
]
```

**Logging Requirements**:
- All tool calls MUST be logged in chronological order
- Parameters MUST include all arguments passed to the tool
- Results MUST include full response from tool (or error message if failed)
- Tool calls MUST persist even if the AI generates an error response
- Tool calls MUST be included in both database (messages.tool_calls) and API response (tool_calls array)

## Assumptions

- Phase II authentication middleware validates the JWT token and ensures user_id is authenticated before request reaches this endpoint
- OpenAI Agent SDK is configured with MCP tool registry at application startup
- Database connection pool is configured with sufficient connections for concurrent requests
- AI agent response time averages 2-5 seconds but can spike to 30 seconds under load
- Message content limit of 10,000 characters is sufficient for typical user messages
- Conversation history limit of 50 recent messages provides sufficient context without performance issues
- Tool call results are reasonably sized (<5KB per tool call) and don't cause JSON storage issues
- Database transactions ensure atomicity; no manual rollback logic needed
- Request timeouts are configured at infrastructure level (e.g., 60 seconds)
- The OpenAI Agents SDK handles tool invocation errors gracefully and returns them as part of the conversation

## Dependencies

- **Phase II Authentication System**: Provides JWT validation and user_id extraction
- **OpenAI Agents SDK**: AI agent framework for processing messages and invoking tools
- **MCP Tools (Feature 001)**: add_task, list_tasks, complete_task, delete_task, update_task
- **Database Schema (Feature 002)**: Conversation and Message tables with indexes
- **FastAPI Framework**: HTTP request/response handling and OpenAPI documentation
- **Pydantic**: Request/response validation and serialization

## Out of Scope

- Streaming responses (current design returns complete response at once)
- Message editing or deletion (immutable conversation history)
- Conversation deletion or archiving (future feature)
- Message reactions or emoji responses (future feature)
- File upload or attachment support (future feature)
- Multi-language AI responses (English only initially)
- Custom AI model selection (uses default OpenAI model)
- Rate limiting per user (handled at infrastructure level)
- Detailed analytics or usage tracking (future feature)
- WebSocket or real-time connections (REST-only)
- Batch message processing (one message per request)
