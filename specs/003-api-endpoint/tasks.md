---
description: "Task list for Todo AI Chatbot Phase III system implementation"
---

# Tasks: Todo AI Chatbot Phase III System

**Input**: Design documents from `/specs/001-mcp-tools/`, `/specs/002-database-schema/`, `/specs/003-api-endpoint/`, `/specs/004-ai-agent/`
**Prerequisites**: plan.md (system architecture), spec.md (all 4 features), CONSTITUTION.md (v1.1.0)

**Tests**: Tests are included based on Constitution Principle IX (Test-First for Critical Paths)

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story. This task list integrates 4 feature specifications into a unified implementation plan.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `backend/src/`, `frontend/src/`
- Backend structure: `backend/src/{models,mcp,agent,routers,services,schemas}`
- Frontend structure: `frontend/src/{app,components,lib,hooks}`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and dependency installation

- [x] T001 Verify Phase II codebase (backend, frontend, database) is functional
- [x] T002 [P] Add backend dependencies to backend/pyproject.toml (openai-agents-sdk, mcp-sdk, alembic)
- [x] T003 [P] Add frontend dependencies to frontend/package.json (openai-chatkit)
- [x] T004 Create migrations directory structure with alembic init
- [x] T005 [P] Create backend/src/mcp/ directory for MCP server and tools
- [x] T006 [P] Create backend/src/agent/ directory for OpenAI Agents SDK integration
- [x] T007 [P] Create backend/src/services/ directory for business logic
- [x] T008 [P] Create frontend/src/app/chat/ directory for chat interface
- [x] T009 [P] Create frontend/src/components/chat/ directory for chat components
- [x] T010 [P] Create frontend/src/lib/chat-api.ts file for chat endpoint client
- [x] T011 [P] Create frontend/src/hooks/use-chat.ts file for chat state management

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T012 Create Conversation SQLModel in backend/src/models/conversation.py with fields (id, user_id, created_at)
- [x] T013 Create Message SQLModel in backend/src/models/message.py with fields (id, conversation_id, role, content, tool_calls, timestamp)
- [x] T014 Update Task SQLModel in backend/src/models/task.py to match Phase III schema (verify UUID, timestamps, constraints)
- [x] T015 Create Alembic migration 002_add_conversations.py for conversations table with indexes
- [x] T016 Create Alembic migration 003_add_messages.py for messages table with indexes and CASCADE DELETE
- [x] T017 Create Alembic migration 004_add_indexes.py for performance indexes (user_id, conversation_id, timestamps)
- [x] T018 [P] Create MCP base tool class in backend/src/mcp/tools/base.py with stateless validation
- [x] T019 [P] Create ChatRequest Pydantic schema in backend/src/schemas/chat.py (message, conversation_id)
- [x] T020 [P] Create ChatResponse Pydantic schema in backend/src/schemas/chat.py (conversation_id, message, tool_calls, request_id, timestamp)
- [x] T021 [P] Create ErrorResponse Pydantic schema in backend/src/schemas/errors.py (error code/message/details, request_id, timestamp)
- [x] T022 [P] Create ConversationService in backend/src/services/conversation_service.py with create/get/verify_ownership methods
- [x] T023 [P] Create MessageService in backend/src/services/message_service.py with create/list/persist methods
- [x] T024 Configure backend/.env.example with OPENAI_API_KEY, DATABASE_URL, BETTER_AUTH_SECRET
- [x] T025 Configure frontend/.env.local.example with NEXT_PUBLIC_API_URL, BETTER_AUTH_SECRET

**Checkpoint**: ✅ Foundation ready (migrations pending) - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - MCP Tool Implementation (Priority: P1) 🎯 MVP Core

**Goal**: Implement 5 stateless MCP tools (add_task, list_tasks, complete_task, delete_task, update_task) that persist data to PostgreSQL

**Independent Test**: Call each tool directly with test parameters, verify database writes, and check returned schemas match specifications

### Integration Tests for User Story 1

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [x] T026 [P] [US1] Integration test for add_task tool in backend/tests/integration/test_mcp_tools.py
- [x] T027 [P] [US1] Integration test for list_tasks tool in backend/tests/integration/test_mcp_tools.py
- [x] T028 [P] [US1] Integration test for complete_task tool in backend/tests/integration/test_mcp_tools.py
- [x] T029 [P] [US1] Integration test for delete_task tool in backend/tests/integration/test_mcp_tools.py
- [x] T030 [P] [US1] Integration test for update_task tool in backend/tests/integration/test_mcp_tools.py

### Implementation for User Story 1

- [x] T031 [P] [US1] Implement add_task tool in backend/src/mcp/tools/add_task.py (create Task via SQLModel, validate lengths, return Task object)
- [x] T032 [P] [US1] Implement list_tasks tool in backend/src/mcp/tools/list_tasks.py (query Tasks with optional status filter, order by created_at desc)
- [x] T033 [P] [US1] Implement complete_task tool in backend/src/mcp/tools/complete_task.py (update Task.completed=True, verify ownership, update timestamps)
- [x] T034 [P] [US1] Implement delete_task tool in backend/src/mcp/tools/delete_task.py (delete Task from DB, verify ownership, return confirmation)
- [x] T035 [P] [US1] Implement update_task tool in backend/src/mcp/tools/update_task.py (update title/description, validate lengths, verify ownership)
- [x] T036 [US1] Create MCP server initialization in backend/src/mcp/server.py (register all 5 tools, export tool registry)
- [x] T037 [US1] Create MCP __init__.py in backend/src/mcp/__init__.py to export server and tools
- [x] T038 [US1] Run all MCP tool integration tests and verify they pass

**Checkpoint**: ✅ All 5 MCP tools functional and tested independently - tools can create, list, complete, delete, and update tasks in database

---

## Phase 4: User Story 2 - OpenAI Agents SDK Integration (Priority: P1)

**Goal**: Integrate OpenAI Agents SDK with MCP tools, implement conversation history management, and enable AI to invoke tools based on natural language

**Independent Test**: Send natural language message to agent, verify agent invokes correct tool(s), and check tool_calls are logged

### Integration Tests for User Story 2

- [x] T039 [P] [US2] Integration test for agent initialization with MCP tools in backend/tests/integration/test_agent.py
- [x] T040 [P] [US2] Integration test for agent processing NL task creation in backend/tests/integration/test_agent.py
- [x] T041 [P] [US2] Integration test for agent processing NL task query in backend/tests/integration/test_agent.py
- [x] T042 [P] [US2] Integration test for agent ambiguity resolution (list_tasks first) in backend/tests/integration/test_agent.py

### Implementation for User Story 2

- [x] T043 [US2] Create agent system prompt in backend/src/agent/prompts.py (define role, capabilities, behavior guidelines from 004-ai-agent spec)
- [x] T044 [US2] Create conversation history formatter in backend/src/agent/history.py (convert Message objects to agent-compatible format)
- [x] T045 [US2] Implement OpenAI Agents SDK initialization in backend/src/agent/agent.py (register MCP tools, configure with system prompt)
- [x] T046 [US2] Implement agent.process_message() method in backend/src/agent/agent.py (accept history + new message, return response + tool_calls)
- [x] T047 [US2] Create agent __init__.py in backend/src/agent/__init__.py to export agent instance
- [x] T048 [US2] Run all agent integration tests and verify agent correctly invokes tools based on NL input

**Checkpoint**: OpenAI agent can interpret natural language, invoke MCP tools, and generate responses with tool_calls log

---

## Phase 5: User Story 3 - Chat API Endpoint (Priority: P1)

**Goal**: Implement POST /api/{user_id}/chat endpoint with 7-step conversation lifecycle (validate → resolve → persist user msg → retrieve history → invoke agent → persist assistant msg → respond)

**Independent Test**: Send POST request to /api/{user_id}/chat, verify response contains conversation_id + message + tool_calls, check database has both messages persisted

### Integration Tests for User Story 3

- [x] T049 [P] [US3] Integration test for chat endpoint with new conversation in backend/tests/integration/test_chat_endpoint.py
- [x] T050 [P] [US3] Integration test for chat endpoint with existing conversation in backend/tests/integration/test_chat_endpoint.py
- [x] T051 [P] [US3] Integration test for chat endpoint with tool invocation in backend/tests/integration/test_chat_endpoint.py
- [x] T052 [P] [US3] Integration test for server restart conversation resumption in backend/tests/integration/test_chat_endpoint.py
- [x] T053 [P] [US3] Integration test for error scenarios (invalid conversation_id, missing message, unauthorized) in backend/tests/integration/test_chat_endpoint.py

### Implementation for User Story 3

- [x] T054 [US3] Implement POST /api/{user_id}/chat endpoint in backend/src/routers/chat.py (Step 1: request validation)
- [x] T055 [US3] Implement conversation resolution logic in backend/src/routers/chat.py (Step 2: create new or load existing conversation)
- [x] T056 [US3] Implement user message persistence in backend/src/routers/chat.py (Step 3: persist before AI, commit transaction)
- [x] T057 [US3] Implement conversation history retrieval in backend/src/routers/chat.py (Step 4: query messages, order by timestamp, limit to 50)
- [x] T058 [US3] Implement AI agent invocation in backend/src/routers/chat.py (Step 5: pass history to agent, get response + tool_calls)
- [x] T059 [US3] Implement assistant message persistence in backend/src/routers/chat.py (Step 6: persist with tool_calls JSON, commit)
- [x] T060 [US3] Implement response construction in backend/src/routers/chat.py (Step 7: build JSON response, return 200 OK)
- [x] T061 [US3] Add error handling for all scenarios in backend/src/routers/chat.py (400, 404, 503 errors with ErrorResponse schema)
- [x] T062 [US3] Register chat router in backend/src/main.py with /api prefix
- [x] T063 [US3] Run all chat endpoint integration tests and verify 7-step lifecycle works end-to-end

**Checkpoint**: Chat API endpoint functional - users can send messages, AI responds with tool execution, all state persists, server restart-safe

---

## Phase 6: User Story 4 - Frontend Chat Interface (Priority: P1)

**Goal**: Integrate OpenAI ChatKit into Next.js frontend, connect to chat API endpoint, display messages and tool calls

**Independent Test**: Open /chat in browser, send message, verify AI response appears, check tool calls are displayed, verify conversation persists across page reloads

### Implementation for User Story 4

- [x] T064 [P] [US4] Create chat API client in frontend/src/lib/chat-api.ts (sendMessage function calling POST /api/{user_id}/chat)
- [x] T065 [P] [US4] Create use-chat hook in frontend/src/hooks/use-chat.ts (manage messages state, conversation_id, loading, sendMessage)
- [x] T066 [US4] Create ChatInterface component in frontend/src/components/chat/ChatInterface.tsx (integrate OpenAI ChatKit)
- [x] T067 [P] [US4] Create MessageList component in frontend/src/components/chat/MessageList.tsx (render user + assistant messages)
- [x] T068 [P] [US4] Create MessageInput component in frontend/src/components/chat/MessageInput.tsx (text input with send button)
- [x] T069 [P] [US4] Create ToolCallDisplay component in frontend/src/components/chat/ToolCallDisplay.tsx (render tool invocations)
- [x] T070 [US4] Create chat page in frontend/src/app/chat/page.tsx (use ChatInterface component, auth-protected)
- [x] T071 [US4] Add link to chat interface in frontend/src/app/dashboard/page.tsx (navigation between dashboard and chat)
- [x] T072 [US4] Test chat interface manually (send messages, verify responses, check tool call display, test conversation persistence)

**Checkpoint**: Frontend chat interface functional - users can chat with AI in browser, see responses, view tool calls, conversation persists

---

## Phase 7: User Story 5 - Natural Language Task Creation (Priority: P1)

**Goal**: Agent correctly interprets various natural language phrasings for task creation and extracts title + description

**Independent Test**: Send messages like "add buy milk", "remind me to call John", "I need to finish report" and verify agent creates tasks with correct titles/descriptions

### Implementation for User Story 5

- [x] T073 [P] [US5] Add intent classification logic for CREATE_TASK in backend/src/agent/prompts.py (keywords: "add", "remind me to", "I need to")
- [x] T074 [P] [US5] Add task title extraction rules in backend/src/agent/agent.py (parse natural language, limit to 200 chars)
- [x] T075 [P] [US5] Add task description extraction rules in backend/src/agent/agent.py (parse context clues, limit to 1000 chars)
- [x] T076 [US5] Update system prompt in backend/src/agent/prompts.py with CREATE_TASK examples and response templates
- [x] T077 [US5] Test NL task creation with 10+ variations (verify agent invokes add_task correctly)

**Checkpoint**: Agent understands diverse phrasings for task creation

---

## Phase 8: User Story 6 - Conversational Task Querying (Priority: P1)

**Goal**: Agent understands various ways users ask about tasks and invokes list_tasks with appropriate filters

**Independent Test**: Send queries like "what tasks?", "show incomplete", "what have I completed?" and verify agent calls list_tasks with correct status parameter

### Implementation for User Story 6

- [x] T078 [P] [US6] Add intent classification logic for LIST_TASKS in backend/src/agent/prompts.py (keywords: "what tasks", "show my", "what do I have")
- [x] T079 [P] [US6] Add status filter detection in backend/src/agent/agent.py (detect "incomplete", "completed", or all)
- [x] T080 [P] [US6] Add task list formatting in backend/src/agent/agent.py (numbered list, show title + status)
- [x] T081 [US6] Update system prompt with LIST_TASKS examples and empty list handling ("You don't have any tasks yet")
- [x] T082 [US6] Test NL task querying with 10+ variations (verify agent calls list_tasks with correct filters)

**Checkpoint**: Agent understands task queries and formats results clearly

---

## Phase 9: User Story 7 - Ambiguous Task Reference Resolution (Priority: P1)

**Goal**: Agent calls list_tasks first when task reference is ambiguous, handles multiple matches with clarification

**Independent Test**: Create tasks ["meeting with Bob", "meeting with Alice"], send "delete meeting", verify agent asks for clarification

### Implementation for User Story 7

- [x] T083 [P] [US7] Add ambiguity detection logic in backend/src/agent/agent.py (identify references without explicit IDs)
- [x] T084 [P] [US7] Implement list_tasks-first pattern in backend/src/agent/agent.py (call list_tasks before complete/delete/update)
- [x] T085 [P] [US7] Add match search logic in backend/src/agent/agent.py (search task titles for keywords)
- [x] T086 [P] [US7] Add clarification message generation in backend/src/agent/agent.py (list matches, ask "which one?")
- [x] T087 [US7] Update system prompt with ambiguity resolution examples and response templates
- [x] T088 [US7] Test ambiguity resolution with scenarios (0 matches, 1 match, 2+ matches)

**Checkpoint**: Agent resolves ambiguous references safely without guessing

---

## Phase 10: User Story 8 - Multi-Step Tool Chaining (Priority: P2)

**Goal**: Agent handles compound requests requiring multiple tool calls in sequence (e.g., "add X and show tasks")

**Independent Test**: Send "add buy milk and show my tasks", verify agent calls add_task then list_tasks and consolidates response

### Implementation for User Story 8

- [x] T089 [P] [US8] Add compound request detection in backend/src/agent/agent.py (identify "and", multiple intents)
- [x] T090 [P] [US8] Implement sequential tool execution in backend/src/agent/agent.py (chain tool calls, accumulate results)
- [x] T091 [P] [US8] Add response consolidation in backend/src/agent/agent.py (combine multiple tool results into single message)
- [x] T092 [US8] Update system prompt with multi-step examples
- [x] T093 [US8] Test tool chaining with 5+ compound scenarios (verify correct order, all tools execute, consolidated response)

**Checkpoint**: Agent handles compound requests efficiently

---

## Phase 11: User Story 9 - Contextual Conversation Management (Priority: P2)

**Goal**: Agent uses conversation history to resolve pronouns (it, that, this) and understand follow-up questions

**Independent Test**: Multi-turn conversation - "add task X", agent confirms, "change that to Y", verify agent updates correct task

### Implementation for User Story 9

- [x] T094 [P] [US9] Add pronoun resolution logic in backend/src/agent/agent.py (map "it"/"that"/"this" to recent task from history)
- [x] T095 [P] [US9] Add context extraction from history in backend/src/agent/history.py (find recent task mentions, tool results)
- [x] T096 [P] [US9] Add follow-up question handling in backend/src/agent/agent.py (interpret "show them" after "do I have tasks?")
- [x] T097 [US9] Update system prompt with context usage examples
- [x] T098 [US9] Test contextual conversation with 10+ multi-turn scenarios (verify pronoun resolution, follow-ups)

**Checkpoint**: Agent maintains context across conversation turns

---

## Phase 12: User Story 10 - Graceful Error Handling (Priority: P2)

**Goal**: Agent handles tool failures and empty results gracefully with user-friendly messages and helpful suggestions

**Independent Test**: Trigger errors (task not found, empty list, tool failure), verify agent generates helpful, non-technical messages

### Implementation for User Story 10

- [x] T099 [P] [US10] Add tool error handling in backend/src/agent/agent.py (catch tool errors, generate user-friendly messages)
- [x] T100 [P] [US10] Add empty result handling in backend/src/agent/agent.py ("You don't have any tasks yet. Add one?")
- [x] T101 [P] [US10] Add no-match handling in backend/src/agent/agent.py ("I couldn't find '[keyword]'. Your tasks: [list]")
- [x] T102 [P] [US10] Add intent unclear handling in backend/src/agent/agent.py ("I'm not sure what you'd like me to do. You can add, show, complete...")
- [x] T103 [US10] Update system prompt with error recovery templates
- [x] T104 [US10] Test error scenarios (verify all error messages are user-friendly, no stack traces)

**Checkpoint**: Agent handles all error scenarios gracefully

---

## Phase 13: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories, deployment configuration, and final validation

- [x] T105 [P] Add logging configuration in backend/src/utils/logging.py (structured logs for debugging)
- [x] T106 [P] Add request_id generation and tracking in backend/src/routers/chat.py (UUID for each request)
- [x] T107 [P] Add CORS configuration in backend/src/main.py (allow frontend origin)
- [x] T108 [P] Add health check endpoint in backend/src/routers/health.py (GET /health returns status)
- [x] T109 [P] Create Dockerfile for backend with Python 3.13+ base image
- [x] T110 [P] Create docker-compose.yml for local development (backend + frontend + postgres optional)
- [x] T111 [P] Update README.md with Phase III quickstart instructions (already done)
- [x] T112 [P] Update DEPLOYMENT-GUIDE.md with Render/Railway backend deployment, OPENAI_API_KEY configuration
- [x] T113 [P] Update TESTING-GUIDE.md with agent testing procedures and conversation flow validation
- [x] T114 [P] Create render.yaml or railway.json deployment configuration for backend
- [x] T115 Run full end-to-end test (signup → login → chat → create task via NL → query → complete → verify in dashboard)
- [x] T116 Run constitution compliance check (verify all 10 principles satisfied in implementation)
- [x] T117 Performance test (verify <5s response time for chat, <500ms DB queries)
- [x] T118 Restart test (restart backend, send message with existing conversation_id, verify history loaded correctly)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phases 3-12)**: All depend on Foundational phase completion
  - US1 (MCP Tools): Can start after Foundational
  - US2 (Agent): Depends on US1 (needs tools to register)
  - US3 (Chat API): Depends on US1 + US2 (needs tools + agent)
  - US4 (Frontend): Depends on US3 (needs working API endpoint)
  - US5-10 (Agent Behavior): Depends on US2 + US3 (needs agent + endpoint)
- **Polish (Phase 13)**: Depends on all desired user stories being complete

### User Story Dependencies

**Core MVP (Must complete in order)**:
1. US1 (MCP Tools) - Foundation for all task operations
2. US2 (Agent) - Needs tools to function
3. US3 (Chat API) - Needs tools + agent
4. US4 (Frontend) - Needs API endpoint

**Agent Enhancements (Can do after MVP)**:
5. US5 (NL Task Creation) - Enhances US2
6. US6 (NL Task Querying) - Enhances US2
7. US7 (Ambiguity Resolution) - Enhances US2
8. US8 (Tool Chaining) - Enhances US2
9. US9 (Context Management) - Enhances US2
10. US10 (Error Handling) - Enhances US2

### Critical Path

```
Setup (T001-T011)
  ↓
Foundational (T012-T025)
  ↓
US1: MCP Tools (T026-T038)
  ↓
US2: OpenAI Agent (T039-T048)
  ↓
US3: Chat API (T049-T063)
  ↓
US4: Frontend (T064-T072)
  ↓
US5-10: Agent Enhancements (T073-T104) [Can be parallel or sequential]
  ↓
Polish (T105-T118)
```

### Parallel Opportunities

**Setup Phase (Phase 1)**:
- All tasks T002-T011 can run in parallel (directory creation, dependency addition)

**Foundational Phase (Phase 2)**:
- T012-T014 (models) can run in parallel
- T015-T017 (migrations) must be sequential (dependencies)
- T018-T023 (schemas, services, base classes) can run in parallel after T012-T014
- T024-T025 (env config) can run in parallel

**US1 (MCP Tools)**:
- T026-T030 (tests) can all run in parallel
- T031-T035 (tool implementations) can all run in parallel after tests written
- T036-T037 (server setup) depends on T031-T035

**US2 (Agent)**:
- T039-T042 (tests) can run in parallel
- T043-T045 (prompts, history, agent) can run in parallel after tests
- T046-T047 (agent methods, exports) depends on T043-T045

**US3 (Chat API)**:
- T049-T053 (tests) can run in parallel
- T054-T060 (endpoint steps) must be sequential (building on each other)
- T061-T062 (error handling, registration) can run after T054-T060

**US4 (Frontend)**:
- T064-T065 (API client, hook) can run in parallel
- T066-T069 (components) can run in parallel after T064-T065
- T070-T071 (page, navigation) depends on T066-T069

**US5-10 (Agent Enhancements)**:
- Each user story's tasks can run in parallel within that story
- Different user stories (US5, US6, US7...) can be implemented in parallel by different team members

**Polish Phase**:
- T105-T114 (all polish tasks) can run in parallel
- T115-T118 (validation tests) must run sequentially after T105-T114

---

## Implementation Strategy

### MVP First (Minimum Viable Product)

**Complete these in order for working AI chatbot**:

1. **Phase 1**: Setup (T001-T011) - 11 tasks
2. **Phase 2**: Foundational (T012-T025) - 14 tasks
3. **Phase 3**: US1 - MCP Tools (T026-T038) - 13 tasks
4. **Phase 4**: US2 - Agent (T039-T048) - 10 tasks
5. **Phase 5**: US3 - Chat API (T049-T063) - 15 tasks
6. **Phase 6**: US4 - Frontend (T064-T072) - 9 tasks

**MVP Deliverable**: Users can chat with AI, create/list/complete/delete/update tasks via natural language, conversation persists across restarts

**Total MVP Tasks**: 72 tasks

### Incremental Delivery

**Stage 1 - Backend MVP** (Phases 1-5):
- Setup + Foundational + MCP Tools + Agent + Chat API
- Test: API endpoint works, AI responds, tools execute
- **63 tasks**

**Stage 2 - Full System MVP** (Add Phase 6):
- Add frontend chat interface
- Test: Users can chat in browser
- **+9 tasks = 72 total**

**Stage 3 - Enhanced Agent** (Add Phases 7-12):
- Improve NL understanding, ambiguity resolution, context, errors
- Test: Agent handles edge cases and complex conversations
- **+32 tasks = 104 total**

**Stage 4 - Production Ready** (Add Phase 13):
- Logging, deployment config, full validation
- Test: Deploy to production, verify all constitutional principles
- **+14 tasks = 118 total**

### Parallel Team Strategy

With multiple developers:

1. **Team completes Phases 1-2 together** (Setup + Foundational)
2. **Once Foundational done**:
   - Developer A: US1 (MCP Tools) + US2 (Agent)
   - Developer B: US3 (Chat API)
   - Developer C: US4 (Frontend)
3. **Once MVP done (US1-4)**:
   - Developer A: US5 (NL Creation) + US6 (NL Querying)
   - Developer B: US7 (Ambiguity) + US8 (Chaining)
   - Developer C: US9 (Context) + US10 (Errors)
4. **Polish Phase**: Team together

---

## Notes

- Tests are included based on Constitution Principle IX (Test-First for Critical Paths)
- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing (Red-Green-Refactor)
- Commit after each logical group of tasks
- Stop at any checkpoint to validate story independently
- MVP (US1-4) delivers working AI chatbot (72 tasks)
- Agent enhancements (US5-10) improve intelligence (32 tasks)
- Polish phase (13) adds production readiness (14 tasks)
- **Total: 118 tasks**

## Task Count Summary

- **Phase 1 (Setup)**: 11 tasks
- **Phase 2 (Foundational)**: 14 tasks
- **Phase 3 (US1 - MCP Tools)**: 13 tasks
- **Phase 4 (US2 - Agent SDK)**: 10 tasks
- **Phase 5 (US3 - Chat API)**: 15 tasks
- **Phase 6 (US4 - Frontend)**: 9 tasks
- **Phase 7 (US5 - NL Creation)**: 5 tasks
- **Phase 8 (US6 - NL Querying)**: 5 tasks
- **Phase 9 (US7 - Ambiguity)**: 6 tasks
- **Phase 10 (US8 - Tool Chaining)**: 5 tasks
- **Phase 11 (US9 - Context)**: 5 tasks
- **Phase 12 (US10 - Error Handling)**: 6 tasks
- **Phase 13 (Polish)**: 14 tasks

**Total: 118 tasks**

**MVP (Phases 1-6)**: 72 tasks
**Agent Enhancements (Phases 7-12)**: 32 tasks
**Polish (Phase 13)**: 14 tasks
