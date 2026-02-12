# Implementation Plan: Todo AI Chatbot - Phase III System

**Branch**: `003-api-endpoint` | **Date**: 2026-02-09 | **Spec**: [spec.md](./spec.md)
**Input**: System Architecture Planning - Integrated implementation plan covering frontend (OpenAI ChatKit), backend (FastAPI), OpenAI Agents SDK, MCP Server, SQLModel database, Better Auth, stateless conversation handling, and deployment

**Note**: This plan integrates three feature specifications (001-mcp-tools, 002-database-schema, 003-api-endpoint) into a unified system architecture.

## Summary

Implement a stateless AI-powered todo chatbot system where users interact with a natural language interface to manage tasks. The system uses OpenAI Agents SDK for AI reasoning, MCP (Model Context Protocol) tools for task operations, SQLModel + Neon PostgreSQL for persistence, FastAPI for the backend API, and Better Auth for authentication. All conversation state and task data persists in the database to enable server restarts without data loss. The frontend uses OpenAI ChatKit for the chat interface, integrated with the existing Phase II Next.js application.

**Technical Approach**:
- **Frontend**: OpenAI ChatKit React components integrated into existing Next.js 14 app
- **Backend**: FastAPI stateless server with POST /api/{user_id}/chat endpoint
- **AI Agent**: OpenAI Agents SDK with conversation history management
- **Tools**: MCP server with 5 tools (add_task, list_tasks, complete_task, delete_task, update_task)
- **Database**: SQLModel models (Task, Conversation, Message) backed by Neon PostgreSQL
- **Auth**: Better Auth JWT validation from Phase II (existing)
- **Deployment**: Vercel (frontend), Render/Railway (backend), Neon (database)

## Technical Context

**Language/Version**: Python 3.13+ (backend), TypeScript 5.x (frontend), Node.js 20+ (frontend runtime)
**Primary Dependencies**:
- Backend: FastAPI 0.109.0+, SQLModel 0.0.14+, OpenAI Agents SDK, MCP SDK, python-jose (JWT), asyncpg
- Frontend: Next.js 14, React 18, OpenAI ChatKit, Better Auth client, Axios, Tailwind CSS

**Storage**: Neon Serverless PostgreSQL (cloud-hosted, Phase II existing instance)
**Testing**: pytest (backend integration/unit), Jest + React Testing Library (frontend)
**Target Platform**:
- Backend: Linux server (Docker container on Render/Railway)
- Frontend: Vercel Edge Network (serverless Next.js)
- Database: Neon cloud (serverless PostgreSQL)

**Project Type**: Web application (full-stack with separate frontend/backend)
**Performance Goals**:
- Chat endpoint response: <5 seconds for 95% of requests (excluding AI processing time)
- Database queries: <500ms for conversation history retrieval (100 messages)
- Concurrent users: Support 50+ simultaneous chat requests without degradation

**Constraints**:
- Stateless backend: Zero server memory between requests (Constitution Principle I)
- Database-first persistence: All state in PostgreSQL (Constitution Principle II)
- Tool-driven operations: No direct DB access from AI agent (Constitution Principle III)
- Message limit: 10,000 characters per message
- Conversation history: Last 50 messages loaded for AI context

**Scale/Scope**:
- Users: 100-1,000 concurrent users (hackathon scale)
- Tasks: 10,000-100,000 tasks across all users
- Conversations: 1,000-10,000 active conversations
- Messages: 100,000+ messages total

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### ✅ Principle I: Stateless Backend Architecture (NON-NEGOTIABLE)
**Status**: COMPLIANT
- No global variables: All state loaded from database per request
- No in-memory caches: Conversation history retrieved fresh each request
- Self-contained requests: Each chat request includes user_id and optional conversation_id
- Database retrieval: Full conversation history loaded before AI invocation

### ✅ Principle II: Database-First Persistence (NON-NEGOTIABLE)
**Status**: COMPLIANT
- Message storage: User message persisted before AI invocation, assistant message after
- Task operations: All MCP tools write to database before returning
- No ephemeral state: Zero temporary data structures outside database
- Single source of truth: PostgreSQL via SQLModel ORM

### ✅ Principle III: Tool-Driven Task Operations (NON-NEGOTIABLE)
**Status**: COMPLIANT
- add_task tool: AI agent calls tool, tool writes to DB
- list_tasks tool: AI agent calls tool, tool queries DB
- complete_task tool: AI agent calls tool, tool updates DB
- delete_task tool: AI agent calls tool, tool deletes from DB
- update_task tool: AI agent calls tool, tool updates DB
- No direct DB access from agent logic

### ✅ Principle IV: OpenAI Agents SDK Integration (NON-NEGOTIABLE)
**Status**: COMPLIANT
- Agent initialization: OpenAI Agents SDK configured with MCP tool registry
- Tool registration: All 5 MCP tools registered with agent
- Conversation history: Full message array passed to agent each request
- Response logging: Tool calls logged in assistant message tool_calls JSON field

### ✅ Principle V: Ambiguity Resolution Protocol
**Status**: COMPLIANT
- Ambiguous references: Agent calls list_tasks first to identify candidates
- Multiple matches: Agent asks user for clarification
- No matches: Agent returns friendly error message
- Single match: Agent proceeds with operation

### ✅ Principle VI: Graceful Error Handling
**Status**: COMPLIANT
- User-friendly messages: No stack traces or technical details exposed
- Error response schema: Structured JSON with code, message, details
- HTTP status codes: 400 (bad request), 404 (not found), 503 (unavailable)
- Tool failure handling: Errors logged in tool_calls but conversation continues

### ✅ Principle VII: User Confirmation and Feedback
**Status**: COMPLIANT
- Task created: "✅ I've added '[title]' to your tasks."
- Task completed: "✅ Great! I've marked '[title]' as complete."
- Task deleted: "✅ I've removed '[title]' from your list."
- Task updated: "✅ I've updated '[title]'."

### ✅ Principle VIII: Conversation Context Management
**Status**: COMPLIANT
- History retrieval: All messages for conversation_id loaded from database
- Context passing: Full history passed to agent with each request
- Message persistence: Both user and assistant messages stored with timestamps
- History limit: Last 50 messages loaded for performance (configurable)

### ✅ Principle IX: Test-First for Critical Paths
**Status**: COMPLIANT (to be implemented during execution)
- Integration tests: Chat endpoint end-to-end with tool calls
- Tool tests: Each MCP tool individually tested
- Database tests: Conversation resumption after restart
- Error tests: All error scenarios validated

### ✅ Principle X: API-First Design with OpenAPI Documentation
**Status**: COMPLIANT
- FastAPI: Automatic OpenAPI generation at /docs endpoint
- Request models: Pydantic schemas for ChatRequest
- Response models: Pydantic schemas for ChatResponse and ErrorResponse
- Documentation: Docstrings and examples for all endpoints

**Constitution Compliance**: ✅ ALL PRINCIPLES SATISFIED - No violations or justifications needed

## Project Structure

### Documentation (this feature)

```text
specs/003-api-endpoint/
├── plan.md              # This file (system architecture plan)
├── spec.md              # API endpoint specification
├── research.md          # Phase 0: OpenAI Agents SDK, MCP, deployment research
├── data-model.md        # Phase 1: SQLModel class definitions
├── quickstart.md        # Phase 1: Local development setup guide
└── contracts/           # Phase 1: OpenAPI specs, MCP tool schemas
    ├── openapi.yaml     # FastAPI endpoint contracts
    └── mcp-tools.json   # MCP tool definitions
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── models/          # SQLModel database models
│   │   ├── __init__.py
│   │   ├── task.py      # Task model (from 002-database-schema)
│   │   ├── conversation.py  # Conversation model
│   │   └── message.py   # Message model
│   ├── mcp/             # MCP server and tools
│   │   ├── __init__.py
│   │   ├── server.py    # MCP server initialization
│   │   └── tools/       # Tool implementations
│   │       ├── __init__.py
│   │       ├── add_task.py
│   │       ├── list_tasks.py
│   │       ├── complete_task.py
│   │       ├── delete_task.py
│   │       └── update_task.py
│   ├── agent/           # OpenAI Agents SDK integration
│   │   ├── __init__.py
│   │   ├── agent.py     # Agent initialization and configuration
│   │   └── prompts.py   # System prompts for agent
│   ├── routers/         # FastAPI route handlers
│   │   ├── __init__.py
│   │   └── chat.py      # POST /api/{user_id}/chat endpoint
│   ├── schemas/         # Pydantic request/response schemas
│   │   ├── __init__.py
│   │   ├── chat.py      # ChatRequest, ChatResponse
│   │   └── errors.py    # ErrorResponse
│   ├── services/        # Business logic layer
│   │   ├── __init__.py
│   │   ├── conversation_service.py  # Conversation lifecycle logic
│   │   └── message_service.py       # Message persistence
│   ├── database.py      # SQLModel engine and session management
│   ├── config.py        # Environment configuration
│   └── main.py          # FastAPI application entry point
├── tests/
│   ├── conftest.py      # pytest fixtures
│   ├── integration/     # End-to-end tests
│   │   ├── test_chat_endpoint.py
│   │   └── test_tool_integration.py
│   └── unit/            # Unit tests
│       ├── test_mcp_tools.py
│       └── test_conversation_service.py
├── alembic/             # Database migrations
│   ├── versions/
│   └── env.py
├── Dockerfile
├── pyproject.toml       # UV package management
└── .env.example

frontend/
├── src/
│   ├── app/
│   │   ├── chat/        # New chat page
│   │   │   └── page.tsx
│   │   ├── dashboard/   # Existing dashboard (Phase II)
│   │   │   └── page.tsx
│   │   └── layout.tsx
│   ├── components/
│   │   ├── chat/        # Chat UI components
│   │   │   ├── ChatInterface.tsx   # OpenAI ChatKit wrapper
│   │   │   ├── MessageList.tsx
│   │   │   └── MessageInput.tsx
│   │   └── providers.tsx  # Existing providers (Phase II)
│   ├── lib/
│   │   ├── api.ts       # Existing API client (Phase II)
│   │   ├── chat-api.ts  # New chat endpoint client
│   │   └── auth-client.ts  # Existing Better Auth (Phase II)
│   └── hooks/
│       └── use-chat.ts  # Chat state management hook
└── package.json

database/
└── schema/              # Reference schema documentation
    ├── tasks.sql        # Task table DDL
    ├── conversations.sql  # Conversation table DDL
    └── messages.sql     # Message table DDL
```

**Structure Decision**:
Web application structure (Option 2) selected due to separate frontend (Next.js) and backend (FastAPI) requirements. Backend uses layered architecture: models → services → routers → main. Frontend follows Next.js 14 App Router conventions with components, hooks, and lib utilities. MCP server and tools isolated in dedicated backend/src/mcp directory. Database migrations managed via Alembic. Phase II code (authentication, task dashboard) remains intact; Phase III adds chat functionality.

## Complexity Tracking

> **No violations - all constitution principles satisfied**

## Phase 0: Outline & Research

### Research Tasks

**RT-001: OpenAI Agents SDK Integration Patterns**
- **Purpose**: Understand how to integrate OpenAI Agents SDK with MCP tools and FastAPI
- **Questions**:
  - How to initialize OpenAI Agents SDK with custom tools?
  - How to pass conversation history to agent?
  - How to capture tool call results and log them?
  - What is the recommended prompt engineering approach?
- **Deliverable**: research.md section on "OpenAI Agents SDK Best Practices"

**RT-002: MCP (Model Context Protocol) Server Setup**
- **Purpose**: Understand MCP SDK usage for tool registration and invocation
- **Questions**:
  - How to define MCP tool schemas compatible with OpenAI function calling?
  - How to implement stateless MCP tools with database access?
  - How to handle tool errors and return them to the agent?
  - What is the recommended project structure for MCP tools?
- **Deliverable**: research.md section on "MCP Server Architecture"

**RT-003: OpenAI ChatKit Frontend Integration**
- **Purpose**: Understand how to integrate OpenAI ChatKit React components with Next.js 14
- **Questions**:
  - How to install and configure OpenAI ChatKit?
  - How to customize ChatKit UI to match Phase II design?
  - How to connect ChatKit to custom backend API (not OpenAI API)?
  - How to handle authentication and user context?
- **Deliverable**: research.md section on "OpenAI ChatKit Integration"

**RT-004: SQLModel Async Patterns for Neon PostgreSQL**
- **Purpose**: Understand async SQLModel usage with Neon serverless PostgreSQL
- **Questions**:
  - How to configure async SQLModel engine with Neon connection string?
  - How to define models with proper relationships (ForeignKey, CASCADE)?
  - How to create indexes via SQLModel for query optimization?
  - How to handle database migrations with Alembic?
- **Deliverable**: research.md section on "SQLModel + Neon Best Practices"

**RT-005: Stateless Conversation State Management**
- **Purpose**: Design patterns for loading and persisting conversation state
- **Questions**:
  - How to efficiently retrieve last N messages from database?
  - How to handle concurrent message inserts to same conversation?
  - How to implement database transaction boundaries (user message, AI processing, assistant message)?
  - How to prevent race conditions with optimistic locking?
- **Deliverable**: research.md section on "Stateless Conversation Patterns"

**RT-006: Deployment Strategy for FastAPI + Next.js + Neon**
- **Purpose**: Understand deployment options and configuration
- **Questions**:
  - Render vs Railway vs Fly.io for FastAPI backend?
  - Environment variables and secrets management?
  - Database connection pooling configuration for serverless?
  - CORS configuration for frontend-backend communication?
- **Deliverable**: research.md section on "Deployment Architecture"

### Research Deliverable Structure

File: `specs/003-api-endpoint/research.md`

```markdown
# Research: Todo AI Chatbot System Architecture

## 1. OpenAI Agents SDK Best Practices

### Decision
[OpenAI Agents SDK version, installation method, configuration approach]

### Rationale
[Why this approach over alternatives]

### Implementation Pattern
[Code example: agent initialization, tool registration, history passing]

### References
[Links to official docs, examples]

---

## 2. MCP Server Architecture

[Same structure for each research task]

---

[Continue for all 6 research tasks]
```

## Phase 1: Design & Contracts

**Prerequisites:** research.md complete with all decisions documented

### 1.1 Data Model Design

**Purpose**: Define SQLModel classes for Task, Conversation, and Message entities

**Key Files**:
- `specs/003-api-endpoint/data-model.md`: Detailed model documentation
- `backend/src/models/task.py`: Task SQLModel class
- `backend/src/models/conversation.py`: Conversation SQLModel class
- `backend/src/models/message.py`: Message SQLModel class

**Data Model Content** (`data-model.md`):

```markdown
# Data Models: Todo AI Chatbot

## Task Model

**Purpose**: Store user todo items with completion status

**Fields**:
- id: UUID (primary key, auto-generated)
- user_id: UUID (foreign key to users.id, NOT NULL)
- title: str (max 200 chars, NOT NULL)
- description: Optional[str] (max 1000 chars)
- completed: bool (default False, NOT NULL)
- created_at: datetime (auto-set, UTC)
- updated_at: datetime (auto-update, UTC)

**Indexes**:
- idx_tasks_user_id: ON (user_id)
- idx_tasks_user_completed: ON (user_id, completed)

**Relationships**:
- Many-to-One with User (user_id → users.id, CASCADE DELETE)

**Validation**:
- Title length: 1-200 characters
- Description length: 0-1000 characters

**SQLModel Snippet**:
```python
class Task(SQLModel, table=True):
    __tablename__ = "tasks"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", nullable=False, index=True)
    title: str = Field(max_length=200, nullable=False)
    description: Optional[str] = Field(max_length=1000, default=None)
    completed: bool = Field(default=False, nullable=False)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
```

---

## Conversation Model

[Similar structure for Conversation]

---

## Message Model

[Similar structure for Message with tool_calls JSON field]

---

## Relationships Diagram

[ASCII diagram showing Task ← User, Conversation ← User, Message ← Conversation]
```

**Expected Outcome**: Complete data model documentation with SQLModel code examples, validation rules, and relationship mappings.

---

### 1.2 API Contracts Generation

**Purpose**: Define OpenAPI schemas and MCP tool definitions

**Key Files**:
- `specs/003-api-endpoint/contracts/openapi.yaml`: Chat endpoint API contract
- `specs/003-api-endpoint/contracts/mcp-tools.json`: MCP tool schemas

**OpenAPI Contract** (`contracts/openapi.yaml`):

```yaml
openapi: 3.1.0
info:
  title: Todo AI Chatbot API
  version: 1.0.0
  description: Stateless chat endpoint for AI-powered task management

paths:
  /api/{user_id}/chat:
    post:
      summary: Send message to AI chatbot
      operationId: sendChatMessage
      parameters:
        - name: user_id
          in: path
          required: true
          schema:
            type: string
            format: uuid
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/ChatRequest'
      responses:
        '200':
          description: Successful response with AI reply
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ChatResponse'
        '400':
          description: Invalid request
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ErrorResponse'
        '404':
          description: Conversation not found
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ErrorResponse'
        '503':
          description: Service unavailable
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ErrorResponse'

components:
  schemas:
    ChatRequest:
      type: object
      required:
        - message
      properties:
        message:
          type: string
          maxLength: 10000
          description: User's message content
        conversation_id:
          type: string
          format: uuid
          nullable: true
          description: Existing conversation ID or null for new

    ChatResponse:
      type: object
      required:
        - conversation_id
        - message
        - tool_calls
        - request_id
        - timestamp
      properties:
        conversation_id:
          type: string
          format: uuid
        message:
          type: string
        tool_calls:
          type: array
          items:
            $ref: '#/components/schemas/ToolCall'
        request_id:
          type: string
          format: uuid
        timestamp:
          type: string
          format: date-time

    ToolCall:
      type: object
      required:
        - tool
        - parameters
      properties:
        tool:
          type: string
          enum: [add_task, list_tasks, complete_task, delete_task, update_task]
        parameters:
          type: object
        result:
          type: object
        error:
          type: string

    ErrorResponse:
      type: object
      required:
        - error
        - request_id
        - timestamp
      properties:
        error:
          type: object
          properties:
            code:
              type: string
            message:
              type: string
            details:
              type: string
        request_id:
          type: string
          format: uuid
        timestamp:
          type: string
          format: date-time
```

**MCP Tool Schemas** (`contracts/mcp-tools.json`):

```json
{
  "tools": [
    {
      "name": "add_task",
      "description": "Create a new task for the user",
      "input_schema": {
        "type": "object",
        "properties": {
          "user_id": {
            "type": "string",
            "format": "uuid",
            "description": "User's unique identifier"
          },
          "title": {
            "type": "string",
            "maxLength": 200,
            "description": "Task title"
          },
          "description": {
            "type": "string",
            "maxLength": 1000,
            "description": "Optional task description"
          }
        },
        "required": ["user_id", "title"]
      },
      "output_schema": {
        "type": "object",
        "properties": {
          "id": {"type": "string", "format": "uuid"},
          "title": {"type": "string"},
          "description": {"type": "string"},
          "completed": {"type": "boolean"},
          "created_at": {"type": "string", "format": "date-time"},
          "updated_at": {"type": "string", "format": "date-time"}
        }
      }
    },
    {
      "name": "list_tasks",
      "description": "Retrieve all tasks for the user with optional status filter",
      "input_schema": {
        "type": "object",
        "properties": {
          "user_id": {
            "type": "string",
            "format": "uuid"
          },
          "status": {
            "type": "string",
            "enum": ["completed", "incomplete"],
            "description": "Filter by completion status"
          }
        },
        "required": ["user_id"]
      },
      "output_schema": {
        "type": "array",
        "items": {
          "type": "object",
          "properties": {
            "id": {"type": "string", "format": "uuid"},
            "title": {"type": "string"},
            "completed": {"type": "boolean"}
          }
        }
      }
    }
  ]
}
```
(Continue for complete_task, delete_task, update_task)

**Expected Outcome**: OpenAPI YAML and MCP tool JSON schemas ready for code generation and validation.

---

### 1.3 Quickstart Guide

**Purpose**: Document local development setup for contributors

**Key File**: `specs/003-api-endpoint/quickstart.md`

**Content Structure**:
```markdown
# Quickstart: Todo AI Chatbot Phase III

## Prerequisites
- Python 3.13+
- Node.js 20+
- UV package manager
- Docker (optional, for local PostgreSQL)
- Neon account (or local PostgreSQL)

## Backend Setup

1. **Clone and navigate**
   ```bash
   cd backend
   ```

2. **Install dependencies**
   ```bash
   uv pip install -e .
   ```

3. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your Neon DATABASE_URL, OPENAI_API_KEY
   ```

4. **Run database migrations**
   ```bash
   alembic upgrade head
   ```

5. **Start FastAPI server**
   ```bash
   uvicorn src.main:app --reload --port 8000
   ```

6. **Verify**
   - API docs: http://localhost:8000/docs
   - Health: http://localhost:8000/health

## Frontend Setup

1. **Navigate to frontend**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Configure environment**
   ```bash
   cp .env.local.example .env.local
   # Edit with NEXT_PUBLIC_API_URL=http://localhost:8000
   ```

4. **Start Next.js dev server**
   ```bash
   npm run dev
   ```

5. **Verify**
   - Chat UI: http://localhost:3000/chat
   - Dashboard: http://localhost:3000/dashboard

## Testing

**Backend tests**:
```bash
cd backend
pytest tests/integration/test_chat_endpoint.py -v
```

**Frontend tests**:
```bash
cd frontend
npm test
```

## Troubleshooting

[Common issues and solutions]
```

**Expected Outcome**: Runnable local development environment with both frontend and backend.

---

### 1.4 Agent Context Update

**Purpose**: Update agent-specific context file with Phase III technology stack

**Script**: `.specify/scripts/powershell/update-agent-context.ps1 -AgentType claude`

**What it does**:
- Detects Claude Code usage (current agent)
- Updates `CLAUDE.md` between markers with new tech stack:
  - OpenAI Agents SDK
  - MCP SDK
  - OpenAI ChatKit
  - SQLModel async patterns
  - Neon PostgreSQL specifics

**Expected Outcome**: `CLAUDE.md` updated with Phase III context for future agent invocations.

---

## Phase 1 Complete Checklist

- [ ] research.md created with all 6 research decisions
- [ ] data-model.md created with Task, Conversation, Message models
- [ ] contracts/openapi.yaml created with chat endpoint schema
- [ ] contracts/mcp-tools.json created with all 5 tool definitions
- [ ] quickstart.md created with local setup instructions
- [ ] Agent context updated (CLAUDE.md or equivalent)
- [ ] Constitution Check re-evaluated (all principles still satisfied)

## Phase 2: Tasks Breakdown

**Note**: Phase 2 (task generation) is handled by the `/sp.tasks` command, not `/sp.plan`.

**Expected Next Steps**:
1. Run `/sp.tasks` to generate `specs/003-api-endpoint/tasks.md` based on this plan
2. Tasks will be organized by:
   - Phase 1: Setup (project initialization, dependencies)
   - Phase 2: Foundational (database setup, MCP server skeleton, auth integration)
   - Phase 3: User Story 1 - Core chat endpoint with tool integration
   - Phase 4: User Story 2 - Frontend OpenAI ChatKit integration
   - Phase 5: Polish (error handling, logging, deployment config)

**This plan provides**:
- Clear architecture decisions for task creation
- Component boundaries (models, services, routers, MCP tools, agent)
- Technology stack with specific versions
- File structure with module organization
- Constitution compliance verification

---

## Implementation Strategy

### MVP-First Approach

**Phase 3 (Core Backend) Delivers**:
- POST /api/{user_id}/chat endpoint
- Database persistence (Task, Conversation, Message)
- MCP tools (add_task, list_tasks)
- OpenAI Agents SDK integration
- Stateless conversation handling

**Validation**: User can send "add buy milk to my tasks" via API, receive confirmation, verify task in database.

**Phase 4 (Frontend Integration) Delivers**:
- OpenAI ChatKit chat interface
- Message input/display
- Tool call visualization
- Connection to backend API

**Validation**: User can chat with AI in browser, create tasks, see conversation history persist across page reloads.

**Phase 5 (Production Ready) Delivers**:
- Error handling and user-friendly messages
- Logging and monitoring
- Deployment configuration (Render backend, Vercel frontend)
- Documentation updates

**Validation**: System deployed to production URLs, handles errors gracefully, survives server restarts.

---

## Dependencies

**Phase II (Existing)**:
- Users table with UUID primary key
- Better Auth JWT authentication
- Next.js 14 frontend with Tailwind CSS
- Existing dashboard at /dashboard

**External Services**:
- Neon PostgreSQL (serverless database, Phase II account)
- OpenAI API (for Agents SDK and GPT models)
- Vercel (frontend hosting, Phase II existing)
- Render/Railway (backend hosting, new for Phase III)

**Python Libraries** (backend):
- FastAPI 0.109.0+
- SQLModel 0.0.14+
- OpenAI Agents SDK (latest)
- MCP SDK (latest)
- python-jose (JWT, Phase II existing)
- asyncpg (PostgreSQL async driver)
- alembic (migrations)
- pytest (testing)

**JavaScript Libraries** (frontend):
- Next.js 14 (Phase II existing)
- React 18 (Phase II existing)
- OpenAI ChatKit (new for Phase III)
- Axios (Phase II existing)
- Better Auth client (Phase II existing)
- Tailwind CSS (Phase II existing)

---

## Risks and Mitigations

**Risk 1: OpenAI Agents SDK Learning Curve**
- **Impact**: Delays in AI integration
- **Mitigation**: Allocate dedicated research time (Phase 0), use official examples, start with simple tool integration
- **Contingency**: Fall back to direct OpenAI API with manual tool orchestration if SDK proves problematic

**Risk 2: MCP SDK Maturity**
- **Impact**: Missing features or bugs in MCP protocol implementation
- **Mitigation**: Validate MCP SDK with simple tool test before full implementation
- **Contingency**: Implement custom tool calling protocol compatible with OpenAI function calling

**Risk 3: Stateless Conversation Performance**
- **Impact**: Slow response times due to loading full conversation history each request
- **Mitigation**: Implement history limit (50 messages), use database indexes, consider read replicas
- **Contingency**: Add Redis cache with TTL for conversation history (requires constitution amendment)

**Risk 4: Neon PostgreSQL Serverless Cold Starts**
- **Impact**: First query after idle period takes 1-2 seconds
- **Mitigation**: Keep-alive pings, connection pooling, document expected latency
- **Contingency**: Migrate to Neon always-on plan (paid tier) or self-hosted PostgreSQL

**Risk 5: OpenAI ChatKit Customization Limitations**
- **Impact**: Cannot match Phase II design or integrate with Better Auth
- **Mitigation**: Research customization options early, consider forking if needed
- **Contingency**: Build custom chat UI components instead of using ChatKit

---

## Success Metrics

**Functional Success**:
- [ ] User can send message and receive AI response
- [ ] User can create task via natural language ("add X to my tasks")
- [ ] User can list tasks via natural language ("what tasks do I have?")
- [ ] User can complete task via natural language ("mark X as done")
- [ ] Conversation history persists across server restarts
- [ ] Multiple users can chat concurrently without interference

**Performance Success**:
- [ ] 95% of chat requests respond within 5 seconds
- [ ] Database queries complete within 500ms (p95)
- [ ] System handles 50 concurrent users without degradation
- [ ] Zero data loss on server restart

**Quality Success**:
- [ ] All constitution principles enforced (10/10 compliance)
- [ ] Integration tests cover critical paths (chat, tools, persistence)
- [ ] Error messages are user-friendly (no stack traces exposed)
- [ ] Tool calls logged in 100% of assistant messages

---

## Notes

- This plan integrates three separate specifications (001-mcp-tools, 002-database-schema, 003-api-endpoint) into a unified system architecture
- Phase II code (authentication, task dashboard) remains unchanged; Phase III adds chat functionality
- The plan assumes Neon PostgreSQL from Phase II is available with users table
- Frontend chat interface (/chat) is separate from existing dashboard (/dashboard)
- All three features (MCP tools, database schema, API endpoint) must be implemented together for a working system
- The stateless architecture enables horizontal scaling by adding more FastAPI instances behind a load balancer
