# Todo AI Chatbot - Phase III Constitution

**Version**: 1.1.0 | **Ratified**: 2026-02-09 | **Last Amended**: 2026-02-09

This constitution defines the core principles, architecture requirements, development workflow, and governance for the Todo AI Chatbot Phase III project.

---

## Core Principles

### I. Stateless Backend Architecture (NON-NEGOTIABLE)

The backend server MUST remain stateless at all times. No application state, conversation history, or task data may be stored in server memory between requests. All state MUST be persisted in the database or derived from database queries.

**Rationale**: Statelessness ensures horizontal scalability, restart-safety, and reproducibility. The system must survive server restarts without losing conversation context or task data.

**Enforcement**:
- No global variables holding application state
- No in-memory caches without explicit TTL and invalidation
- Every request must be self-contained with required context
- Conversation state retrieved from database for each request

### II. Database-First Persistence (NON-NEGOTIABLE)

All conversation state and task data MUST be persisted in the database (Neon PostgreSQL via SQLModel). The database is the single source of truth. No ephemeral state may exist outside the database.

**Rationale**: Database-first ensures data durability, consistency across multiple server instances, and enables conversation resumption after system restart.

**Enforcement**:
- Every conversation message stored immediately
- Task operations write to database before responding
- No temporary data structures that aren't backed by database
- Audit logs for all state changes

### III. Tool-Driven Task Operations (NON-NEGOTIABLE)

All task operations (create, read, update, delete, complete) MUST be executed ONLY via MCP (Model Context Protocol) tools. The AI agent MUST NEVER manipulate tasks directly without calling an MCP tool.

**Rationale**: Tool-driven architecture ensures consistent behavior, proper error handling, audit trails, and separation of concerns between reasoning (AI agent) and action (MCP tools).

**Enforcement**:
- Task creation → `add_task` tool call
- Task listing → `list_tasks` tool call
- Task completion → `complete_task` tool call
- Task deletion → `delete_task` tool call
- Task update → `update_task` tool call
- No direct database access from agent logic

### IV. OpenAI Agents SDK Integration (NON-NEGOTIABLE)

The AI agent MUST use OpenAI Agents SDK with MCP tools for all reasoning and action. Agent responses must include natural language interpretation and explicit tool invocation logs.

**Rationale**: The Agents SDK provides structured reasoning, tool orchestration, and conversation management capabilities essential for natural language task management.

**Enforcement**:
- Agent initialized with OpenAI Agents SDK
- Tool definitions registered with agent runtime
- Agent receives full conversation history per request
- Responses include both natural language and tool call logs

### V. Ambiguity Resolution Protocol

When user requests are ambiguous (e.g., "delete the meeting task" without ID), the agent MUST first call `list_tasks` to identify candidates, then ask for clarification or proceed based on context.

**Rationale**: Prevents incorrect operations on wrong tasks and provides better user experience through clarification dialogs.

**Enforcement**:
- Ambiguous references → `list_tasks` first
- Multiple matches → ask user for clarification
- No matches → return friendly error message
- Single unambiguous match → proceed with operation

### VI. Graceful Error Handling

Errors MUST be handled gracefully without exposing internal implementation details. User-facing messages must be friendly, actionable, and non-technical.

**Rationale**: Error messages are part of user experience. Technical stack traces confuse users and expose security vulnerabilities.

**Enforcement**:
- Task not found → "I couldn't find that task. Would you like to see your current tasks?"
- Invalid task ID → "That doesn't look like a valid task reference. Could you describe the task?"
- Empty task list → "You don't have any tasks yet. Would you like to create one?"
- Tool failure → "Something went wrong. Please try again or contact support."

### VII. User Confirmation and Feedback

Every user action MUST result in a clear, friendly confirmation message that explicitly states what was done.

**Rationale**: Confirmation messages build user trust and provide feedback that the system understood the intent correctly.

**Enforcement**:
- Task created → "✅ I've added '[task title]' to your tasks."
- Task completed → "✅ Great! I've marked '[task title]' as complete."
- Task deleted → "✅ I've removed '[task title]' from your list."
- Task updated → "✅ I've updated '[task title]'."

### VIII. Conversation Context Management

Full conversation history MUST be retrieved from the database and provided to the agent for each request. The agent uses this context to understand references (e.g., "delete that", "mark it done") and maintain conversation continuity.

**Rationale**: Natural language requires context. Users expect the AI to remember what was discussed earlier in the conversation.

**Enforcement**:
- Retrieve all messages for current conversation_id from database
- Pass full history to agent with each request
- Store agent responses back to database with message timestamps
- Limit history to reasonable window (e.g., last 50 messages) for performance

### IX. Test-First for Critical Paths

Critical user journeys (task creation, completion, deletion, conversation resumption) MUST have integration tests written before implementation and verified to pass.

**Rationale**: Test-first ensures requirements are clear, prevents regressions, and documents expected behavior.

**Enforcement**:
- Write integration test for feature
- Verify test fails (red)
- Implement feature until test passes (green)
- Refactor if needed while keeping tests green

### X. API-First Design with OpenAPI Documentation

All backend endpoints MUST be documented with OpenAPI specs automatically generated by FastAPI. Frontend and MCP tools consume these documented endpoints.

**Rationale**: API-first ensures contract clarity, enables parallel frontend/backend development, and provides automatic documentation for debugging.

**Enforcement**:
- FastAPI automatic OpenAPI generation enabled
- Request/response models defined with Pydantic
- Endpoints include docstrings and examples
- API docs available at `/docs` endpoint

---

## Architecture Requirements

### Technology Stack Constraints

**Backend**:
- Framework: FastAPI 0.109.0+
- Language: Python 3.13+
- Database: Neon Serverless PostgreSQL
- ORM: SQLModel with async support
- AI Agent: OpenAI Agents SDK
- Protocol: MCP (Model Context Protocol) for tool integration

**Frontend**:
- Framework: Next.js 14 (existing from Phase II)
- Chat Interface: OpenAI ChatKit integration
- Language: TypeScript
- Authentication: Better Auth (existing from Phase II)

**Infrastructure**:
- Stateless server design (horizontal scaling ready)
- Database-backed persistence
- No external state stores (Redis, memcached) unless explicitly justified

### MCP Tool Specifications

Each MCP tool MUST be:
- **Stateless**: No server memory between invocations
- **Idempotent**: Safe to retry without side effects (where applicable)
- **Documented**: Clear input schemas and output formats
- **Error-Handling**: Returns structured errors for agent interpretation

**Required Tools**:
1. `add_task(user_id: str, title: str, description: str) -> Task`
2. `list_tasks(user_id: str, status: Optional[str]) -> List[Task]`
3. `complete_task(user_id: str, task_id: str) -> Task`
4. `delete_task(user_id: str, task_id: str) -> ConfirmationMessage`
5. `update_task(user_id: str, task_id: str, title: Optional[str], description: Optional[str]) -> Task`

### Data Models

**Task Model**:
- `id`: UUID (primary key)
- `user_id`: UUID (foreign key to user)
- `title`: str (required, max 200 chars)
- `description`: str (optional, max 1000 chars)
- `completed`: bool (default False)
- `created_at`: datetime (auto-generated)
- `updated_at`: datetime (auto-updated)

**Conversation Model**:
- `id`: UUID (primary key)
- `user_id`: UUID (foreign key to user)
- `created_at`: datetime (auto-generated)

**Message Model**:
- `id`: UUID (primary key)
- `conversation_id`: UUID (foreign key to conversation)
- `role`: str (enum: "user" | "assistant")
- `content`: str (message text)
- `tool_calls`: JSON (nullable, stores tool invocations)
- `timestamp`: datetime (auto-generated)

---

## Development Workflow

### Agent Development Process

1. **Specification Phase** (`/sp.specify`)
   - Define user scenarios with natural language examples
   - Specify agent behavior rules
   - Document error handling cases

2. **Planning Phase** (`/sp.plan`)
   - Research MCP integration patterns
   - Design tool contracts and schemas
   - Plan database schema for conversation/task storage
   - Identify architectural decisions (document with `/sp.adr` if significant)

3. **Task Breakdown** (`/sp.tasks`)
   - Break work into testable units
   - Separate foundational setup from feature implementation
   - Mark parallel-safe tasks with [P]

4. **Implementation** (`/sp.implement`)
   - Red-Green-Refactor cycle for critical paths
   - Integration tests for tool → database → response flow
   - Agent behavior tests with sample conversations

5. **Validation**
   - Run all tests (`pytest`)
   - Verify conversation resumption after server restart
   - Validate error scenarios return friendly messages
   - Confirm tool calls are logged in responses

### Code Review Requirements

All implementations MUST verify:
- ✅ No stateful globals or in-memory caches
- ✅ All task operations via MCP tools
- ✅ Conversation history stored in database
- ✅ Errors handled gracefully with user-friendly messages
- ✅ Tool calls logged and returned in API responses
- ✅ Agent uses OpenAI Agents SDK
- ✅ Integration tests cover critical paths
- ✅ OpenAPI documentation updated

### Commit Conventions

- `feat:` - New agent capabilities or tools
- `fix:` - Bug fixes in agent behavior or tools
- `refactor:` - Code structure changes without behavior change
- `test:` - Test additions or updates
- `docs:` - Documentation updates (specs, ADRs, README)
- `chore:` - Dependency updates, config changes

---

## Disallowed Behavior

The following practices are explicitly PROHIBITED in all implementations. Violating these rules constitutes non-compliance with the constitution.

### Prohibited Practices

**DO NOT assume task IDs without verification**:
- NEVER assume a task ID exists or belongs to a user without calling list_tasks
- NEVER hard-code or guess task IDs in the agent logic
- ALWAYS verify task existence and ownership before operations
- Example violation: `complete_task(user_id, "some-assumed-id")`
- Correct approach: `list_tasks(user_id) → search for match → complete_task(user_id, verified_id)`

**DO NOT fabricate or synthesize task data**:
- NEVER generate fake tasks to fill empty lists
- NEVER create tasks without explicit user request
- NEVER modify task fields beyond what the user specified
- Example violation: Agent invents sample tasks when list is empty
- Correct approach: Return empty list, suggest user add tasks

**DO NOT bypass MCP tools**:
- NEVER query the database directly from agent code
- NEVER write to the database without calling an MCP tool
- NEVER cache task data in agent memory across requests
- Example violation: `session.query(Task).filter_by(user_id=uid).all()`
- Correct approach: `mcp_server.call_tool("list_tasks", {"user_id": uid})`

**DO NOT store state in global variables or server memory**:
- NEVER use global dictionaries or lists to cache conversation data
- NEVER store user preferences or task lists in server memory
- NEVER rely on instance variables that persist between requests
- Example violation: `CONVERSATION_CACHE = {}` in module scope
- Correct approach: Load all state from database per request

**DO NOT expose internal implementation details in error messages**:
- NEVER show database error stack traces to users
- NEVER expose SQL queries or database schemas in responses
- NEVER reveal internal service names, ports, or infrastructure details
- Example violation: "psycopg2.OperationalError: connection refused on port 5432"
- Correct approach: "Service temporarily unavailable. Please try again."

**DO NOT make destructive operations without confirmation**:
- NEVER bulk delete tasks without explicit user confirmation
- NEVER complete all tasks without verifying user intent
- NEVER modify tasks based on ambiguous references
- Example violation: User says "delete tasks" → agent deletes all tasks
- Correct approach: "Delete all [N] tasks? Please confirm."

**DO NOT hard-code user-specific data or assumptions**:
- NEVER assume user timezone without verification
- NEVER hard-code default task values without user specification
- NEVER assume user's language preference without detection
- Example violation: Automatically adding "UTC" to all task descriptions
- Correct approach: Store times as user provides them, let frontend handle timezone conversion

### Anti-Patterns to Avoid

**Anti-Pattern 1: In-Memory Session State**
```python
# ❌ WRONG: Session state in server memory
class ChatHandler:
    def __init__(self):
        self.conversations = {}  # Violates Principle I

    def handle_message(self, user_id, message):
        if user_id not in self.conversations:
            self.conversations[user_id] = []  # State in memory!
```

```python
# ✅ CORRECT: Load from database
class ChatHandler:
    def handle_message(self, user_id, message, conversation_id):
        # Load history from database each request
        history = db.query(Message).filter_by(
            conversation_id=conversation_id
        ).order_by(Message.timestamp).all()
```

**Anti-Pattern 2: Direct Database Access from Agent**
```python
# ❌ WRONG: Agent queries database directly
def agent_process(message, user_id):
    tasks = session.query(Task).filter_by(user_id=user_id).all()  # Violates Principle III
    return f"You have {len(tasks)} tasks"
```

```python
# ✅ CORRECT: Agent calls MCP tool
def agent_process(message, user_id):
    tool_result = mcp_server.call_tool("list_tasks", {"user_id": user_id})
    return f"You have {len(tool_result)} tasks"
```

**Anti-Pattern 3: Exposing Technical Errors**
```python
# ❌ WRONG: Exposing stack trace
except DatabaseError as e:
    return {"error": str(e)}  # Violates Principle VI
```

```python
# ✅ CORRECT: User-friendly error
except DatabaseError as e:
    logger.error(f"Database error: {e}")  # Log for debugging
    return {"error": "Service temporarily unavailable. Please try again."}
```

**Anti-Pattern 4: Assuming Task References**
```python
# ❌ WRONG: Assuming task without verification
def complete_task_by_name(user_id, task_name):
    # Assumes first matching task is correct - Violates Principle V
    task = session.query(Task).filter(Task.title.contains(task_name)).first()
    task.completed = True
```

```python
# ✅ CORRECT: Verify with list_tasks first
def complete_task_by_name(user_id, task_name):
    # Call list_tasks to find matches
    tasks = mcp_server.call_tool("list_tasks", {"user_id": user_id})
    matches = [t for t in tasks if task_name.lower() in t["title"].lower()]

    if len(matches) == 0:
        return "I couldn't find a task with that name"
    elif len(matches) > 1:
        return "Which task? I found: " + format_task_list(matches)
    else:
        return mcp_server.call_tool("complete_task", {
            "user_id": user_id,
            "task_id": matches[0]["id"]
        })
```

---

## Architecture Requirements

### Technology Stack Constraints

**Backend**:
- Framework: FastAPI 0.109.0+
- Language: Python 3.13+
- Database: Neon Serverless PostgreSQL
- ORM: SQLModel with async support
- AI Agent: OpenAI Agents SDK
- Protocol: MCP (Model Context Protocol) for tool integration

**Frontend**:
- Framework: Next.js 14 (existing from Phase II)
- Chat Interface: OpenAI ChatKit integration
- Language: TypeScript
- Authentication: Better Auth (existing from Phase II)

**Infrastructure**:
- Stateless server design (horizontal scaling ready)
- Database-backed persistence
- No external state stores (Redis, memcached) unless explicitly justified

### MCP Tool Specifications

Each MCP tool MUST be:
- **Stateless**: No server memory between invocations
- **Idempotent**: Safe to retry without side effects (where applicable)
- **Documented**: Clear input schemas and output formats
- **Error-Handling**: Returns structured errors for agent interpretation

**Required Tools**:
1. `add_task(user_id: str, title: str, description: str) -> Task`
2. `list_tasks(user_id: str, status: Optional[str]) -> List[Task]`
3. `complete_task(user_id: str, task_id: str) -> Task`
4. `delete_task(user_id: str, task_id: str) -> ConfirmationMessage`
5. `update_task(user_id: str, task_id: str, title: Optional[str], description: Optional[str]) -> Task`

### Data Models

**Task Model**:
- `id`: UUID (primary key)
- `user_id`: UUID (foreign key to user)
- `title`: str (required, max 200 chars)
- `description`: str (optional, max 1000 chars)
- `completed`: bool (default False)
- `created_at`: datetime (auto-generated)
- `updated_at`: datetime (auto-updated)

**Conversation Model**:
- `id`: UUID (primary key)
- `user_id`: UUID (foreign key to user)
- `created_at`: datetime (auto-generated)

**Message Model**:
- `id`: UUID (primary key)
- `conversation_id`: UUID (foreign key to conversation)
- `role`: str (enum: "user" | "assistant")
- `content`: str (message text)
- `tool_calls`: JSON (nullable, stores tool invocations)
- `timestamp`: datetime (auto-generated)

---

## Development Workflow

### Agent Development Process

1. **Specification Phase** (`/sp.specify`)
   - Define user scenarios with natural language examples
   - Specify agent behavior rules
   - Document error handling cases

2. **Planning Phase** (`/sp.plan`)
   - Research MCP integration patterns
   - Design tool contracts and schemas
   - Plan database schema for conversation/task storage
   - Identify architectural decisions (document with `/sp.adr` if significant)

3. **Task Breakdown** (`/sp.tasks`)
   - Break work into testable units
   - Separate foundational setup from feature implementation
   - Mark parallel-safe tasks with [P]

4. **Implementation** (`/sp.implement`)
   - Red-Green-Refactor cycle for critical paths
   - Integration tests for tool → database → response flow
   - Agent behavior tests with sample conversations

5. **Validation**
   - Run all tests (`pytest`)
   - Verify conversation resumption after server restart
   - Validate error scenarios return friendly messages
   - Confirm tool calls are logged in responses

### Code Review Requirements

All implementations MUST verify:
- ✅ No stateful globals or in-memory caches
- ✅ All task operations via MCP tools
- ✅ Conversation history stored in database
- ✅ Errors handled gracefully with user-friendly messages
- ✅ Tool calls logged and returned in API responses
- ✅ Agent uses OpenAI Agents SDK
- ✅ Integration tests cover critical paths
- ✅ OpenAPI documentation updated

### Commit Conventions

- `feat:` - New agent capabilities or tools
- `fix:` - Bug fixes in agent behavior or tools
- `refactor:` - Code structure changes without behavior change
- `test:` - Test additions or updates
- `docs:` - Documentation updates (specs, ADRs, README)
- `chore:` - Dependency updates, config changes

---

## Disallowed Behavior

The following practices are explicitly PROHIBITED in all implementations. Violating these rules constitutes non-compliance with the constitution.

### Prohibited Practices

**DO NOT assume task IDs without verification**:
- NEVER assume a task ID exists or belongs to a user without calling list_tasks
- NEVER hard-code or guess task IDs in the agent logic
- ALWAYS verify task existence and ownership before operations

**DO NOT fabricate or synthesize task data**:
- NEVER generate fake tasks to fill empty lists
- NEVER create tasks without explicit user request
- NEVER modify task fields beyond what the user specified

**DO NOT bypass MCP tools**:
- NEVER query the database directly from agent code
- NEVER write to the database without calling an MCP tool
- NEVER cache task data in agent memory across requests

**DO NOT store state in global variables or server memory**:
- NEVER use global dictionaries or lists to cache conversation data
- NEVER store user preferences or task lists in server memory
- NEVER rely on instance variables that persist between requests

**DO NOT expose internal implementation details in error messages**:
- NEVER show database error stack traces to users
- NEVER expose SQL queries or database schemas in responses
- NEVER reveal internal service names, ports, or infrastructure details

**DO NOT make destructive operations without confirmation**:
- NEVER bulk delete tasks without explicit user confirmation
- NEVER complete all tasks without verifying user intent
- NEVER modify tasks based on ambiguous references

**DO NOT hard-code user-specific data or assumptions**:
- NEVER assume user timezone without verification
- NEVER hard-code default task values without user specification
- NEVER assume user's language preference without detection

---

## Governance

### Amendment Procedure

1. **Proposal**: Document proposed change with rationale in issue or ADR
2. **Review**: Team review (minimum 1 reviewer if solo, 2+ if team)
3. **Approval**: Explicit approval required before amendment
4. **Update**: Increment constitution version (see versioning policy)
5. **Propagation**: Update dependent templates and docs
6. **Migration**: Create migration plan if principles affect existing code

### Versioning Policy

Constitution follows semantic versioning `MAJOR.MINOR.PATCH`:

- **MAJOR**: Backward-incompatible principle removals or redefinitions
- **MINOR**: New principle/section added or materially expanded guidance
- **PATCH**: Clarifications, wording fixes, non-semantic refinements

### Compliance Reviews

- **Pre-PR**: Author self-reviews against constitution checklist
- **Code Review**: Reviewer verifies constitution compliance
- **Quarterly Audit**: Review all principles for relevance and adherence
- **Post-Incident**: Constitution review if incident relates to principle violation

### Principle Hierarchy

When principles conflict (rare), priority order:

1. **Stateless Backend** (enables scalability)
2. **Database-First Persistence** (ensures durability)
3. **Tool-Driven Task Operations** (ensures consistency)
4. All other principles follow

Conflicts should be documented in an ADR with chosen resolution and rationale.

### Living Document

This constitution is a living document. Principles evolve as the project matures. Regular review ensures principles remain relevant, enforceable, and aligned with project goals.

---

## Related Documentation

- **Specifications**: `/specs/` - Feature specifications (001-004)
- **Implementation Plans**: `/specs/*/plan.md` - Architecture and design
- **Templates**: `.specify/templates/` - SpecKit Plus templates
- **History**: `history/prompts/` - Development history and ADRs
- **Repository Structure**: `specs/REPOSITORY-STRUCTURE.md`
