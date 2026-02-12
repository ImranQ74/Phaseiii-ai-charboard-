# Repository Structure: Todo AI Chatbot Phase III

**Date**: 2026-02-09
**Purpose**: Define clean GitHub repository organization for hackathon deliverables
**Compliance**: Aligned with Phase III Constitutional Principles

## Overview

This document defines the repository structure for the Todo AI Chatbot Phase III project, ensuring clear separation of concerns, hackathon deliverable organization, and maintainability.

## Root Directory Structure

```
todo-ai-chatbot/
├── frontend/                  # Next.js 14 + OpenAI ChatKit frontend
├── backend/                   # FastAPI + OpenAI Agents SDK backend
├── specs/                     # Feature specifications and planning docs
├── migrations/                # Database migration scripts (Alembic)
├── .specify/                  # SpecKit Plus templates and scripts
├── history/                   # Prompt history records and ADRs
├── docs/                      # Project documentation
├── .github/                   # GitHub Actions workflows
├── docker-compose.yml         # Local development orchestration
├── .gitignore
├── README.md                  # Project overview and quickstart
├── CONSTITUTION.md            # Project principles (Phase III)
├── SPECIFICATION.md           # High-level system specification
├── DEPLOYMENT-GUIDE.md        # Production deployment instructions
└── TESTING-GUIDE.md           # Testing strategy and execution
```

---

## /frontend - Next.js Frontend

**Purpose**: User-facing web application with chat interface and task dashboard

**Technology**: Next.js 14 (App Router), React 18, TypeScript, OpenAI ChatKit, Better Auth client, Tailwind CSS

**Structure**:
```
frontend/
├── src/
│   ├── app/                   # Next.js 14 App Router
│   │   ├── layout.tsx         # Root layout with auth providers
│   │   ├── page.tsx           # Home/landing page
│   │   ├── chat/              # AI chat interface (NEW - Phase III)
│   │   │   ├── page.tsx       # Chat page with OpenAI ChatKit
│   │   │   └── layout.tsx     # Chat-specific layout
│   │   ├── dashboard/         # Task dashboard (EXISTING - Phase II)
│   │   │   └── page.tsx       # Dashboard with task list
│   │   ├── signin/            # Authentication pages (Phase II)
│   │   │   └── page.tsx
│   │   └── signup/
│   │       └── page.tsx
│   ├── components/            # Reusable React components
│   │   ├── chat/              # Chat-specific components (NEW)
│   │   │   ├── ChatInterface.tsx   # OpenAI ChatKit wrapper
│   │   │   ├── MessageList.tsx     # Message rendering
│   │   │   ├── MessageInput.tsx    # Input with voice support
│   │   │   └── ToolCallDisplay.tsx # Tool call visualization
│   │   ├── tasks/             # Task components (Phase II)
│   │   │   ├── TaskList.tsx
│   │   │   ├── TaskItem.tsx
│   │   │   └── TaskForm.tsx
│   │   ├── ui/                # Shared UI components
│   │   │   ├── Button.tsx
│   │   │   ├── Input.tsx
│   │   │   └── Card.tsx
│   │   └── providers.tsx      # Context providers wrapper
│   ├── lib/                   # Utility libraries and clients
│   │   ├── api.ts             # Base API client (Phase II)
│   │   ├── chat-api.ts        # Chat endpoint client (NEW)
│   │   ├── auth-client.ts     # Better Auth client (Phase II)
│   │   ├── auth-context.tsx   # Auth context provider
│   │   └── translations.ts    # i18n translations (Phase II)
│   ├── hooks/                 # Custom React hooks
│   │   ├── use-chat.ts        # Chat state management (NEW)
│   │   ├── use-tasks.ts       # Task CRUD hooks (Phase II)
│   │   ├── use-voice.ts       # Voice input hook (Phase II)
│   │   └── use-auth.ts        # Auth hook (Phase II)
│   └── styles/
│       └── globals.css        # Tailwind CSS global styles
├── public/                    # Static assets
│   ├── icons/
│   └── images/
├── tests/                     # Frontend tests
│   ├── components/
│   │   └── chat/
│   │       └── ChatInterface.test.tsx
│   └── hooks/
│       └── use-chat.test.ts
├── .env.local.example         # Environment variable template
├── next.config.js             # Next.js configuration
├── tailwind.config.ts         # Tailwind CSS configuration
├── tsconfig.json              # TypeScript configuration
├── package.json               # Dependencies and scripts
└── README.md                  # Frontend-specific docs

```

**Key Files**:
- `src/app/chat/page.tsx`: Main chat interface using OpenAI ChatKit
- `src/lib/chat-api.ts`: Client for POST /api/{user_id}/chat endpoint
- `src/hooks/use-chat.ts`: React hook managing chat state and API calls
- `src/components/chat/ChatInterface.tsx`: OpenAI ChatKit integration component

**Naming Conventions**:
- React components: PascalCase (e.g., `ChatInterface.tsx`)
- Hooks: camelCase with "use" prefix (e.g., `use-chat.ts`)
- Utilities: camelCase (e.g., `chat-api.ts`)
- Pages: lowercase with hyphens (e.g., `chat/page.tsx`)

**Separation of Concerns**:
- `app/`: Routing and page composition
- `components/`: Reusable UI components (presentational)
- `hooks/`: State management and side effects
- `lib/`: Business logic, API clients, utilities
- `tests/`: Component and integration tests

**Phase II Integration**:
- Existing authentication (Better Auth) remains in `/signin`, `/signup`
- Existing task dashboard remains at `/dashboard`
- New chat interface added at `/chat`
- Shared components (UI, providers) reused across pages

---

## /backend - FastAPI Backend

**Purpose**: Stateless REST API server with AI agent, MCP tools, and database integration

**Technology**: Python 3.13+, FastAPI 0.109.0+, SQLModel, OpenAI Agents SDK, MCP SDK, Neon PostgreSQL

**Structure**:
```
backend/
├── src/
│   ├── models/                # SQLModel database models
│   │   ├── __init__.py        # Export all models
│   │   ├── user.py            # User model (Phase II - existing)
│   │   ├── task.py            # Task model (Phase II enhanced)
│   │   ├── conversation.py    # Conversation model (NEW)
│   │   └── message.py         # Message model (NEW)
│   ├── mcp/                   # MCP server and tools
│   │   ├── __init__.py
│   │   ├── server.py          # MCP server initialization
│   │   ├── config.py          # Tool registry configuration
│   │   └── tools/             # MCP tool implementations
│   │       ├── __init__.py    # Export all tools
│   │       ├── base.py        # Base tool class
│   │       ├── add_task.py    # Add task tool
│   │       ├── list_tasks.py  # List tasks tool
│   │       ├── complete_task.py  # Complete task tool
│   │       ├── delete_task.py    # Delete task tool
│   │       └── update_task.py    # Update task tool
│   ├── agent/                 # OpenAI Agents SDK integration
│   │   ├── __init__.py
│   │   ├── agent.py           # Agent initialization and setup
│   │   ├── prompts.py         # System prompts and instructions
│   │   └── history.py         # Conversation history formatter
│   ├── routers/               # FastAPI route handlers
│   │   ├── __init__.py
│   │   ├── tasks.py           # Task CRUD endpoints (Phase II)
│   │   └── chat.py            # Chat endpoint (NEW)
│   ├── schemas/               # Pydantic request/response models
│   │   ├── __init__.py
│   │   ├── auth.py            # Auth schemas (Phase II)
│   │   ├── task.py            # Task schemas (Phase II)
│   │   ├── chat.py            # Chat request/response (NEW)
│   │   └── errors.py          # Error response schemas (NEW)
│   ├── services/              # Business logic layer
│   │   ├── __init__.py
│   │   ├── conversation_service.py  # Conversation lifecycle
│   │   ├── message_service.py       # Message persistence
│   │   └── task_service.py          # Task operations (Phase II)
│   ├── dependencies/          # FastAPI dependency injection
│   │   ├── __init__.py
│   │   ├── auth.py            # JWT validation (Phase II)
│   │   └── database.py        # DB session management
│   ├── utils/                 # Utility functions
│   │   ├── __init__.py
│   │   ├── jwt.py             # JWT utilities (Phase II)
│   │   └── logging.py         # Logging configuration (NEW)
│   ├── config.py              # Application configuration
│   ├── database.py            # SQLModel engine and session
│   └── main.py                # FastAPI app entry point
├── tests/                     # Backend tests
│   ├── conftest.py            # pytest fixtures and config
│   ├── integration/           # End-to-end integration tests
│   │   ├── test_chat_endpoint.py       # Chat API tests
│   │   ├── test_tool_integration.py    # MCP tool tests
│   │   └── test_conversation_persistence.py
│   └── unit/                  # Unit tests
│       ├── test_mcp_tools.py
│       ├── test_conversation_service.py
│       └── test_agent.py
├── alembic/                   # Database migration management
│   ├── versions/              # Migration scripts
│   │   └── [auto-generated].py
│   ├── env.py                 # Alembic configuration
│   └── alembic.ini
├── scripts/                   # Utility scripts
│   ├── init_db.py             # Database initialization
│   └── seed_data.py           # Test data seeding
├── .env.example               # Environment variable template
├── Dockerfile                 # Container image definition
├── pyproject.toml             # UV package management
├── uv.lock                    # Dependency lock file
└── README.md                  # Backend-specific docs
```

**Key Files**:
- `src/main.py`: FastAPI application with all routers registered
- `src/routers/chat.py`: POST /api/{user_id}/chat endpoint implementation
- `src/agent/agent.py`: OpenAI Agents SDK initialization with MCP tools
- `src/mcp/server.py`: MCP server setup and tool registration
- `src/services/conversation_service.py`: Conversation lifecycle logic (7-step process)
- `src/models/conversation.py`, `src/models/message.py`: New database models

**Naming Conventions**:
- Python modules: snake_case (e.g., `conversation_service.py`)
- Classes: PascalCase (e.g., `ConversationService`)
- Functions: snake_case (e.g., `get_conversation_history`)
- Constants: UPPER_SNAKE_CASE (e.g., `MAX_MESSAGE_LENGTH`)

**Separation of Concerns**:
- `models/`: Database schema (SQLModel tables)
- `schemas/`: API contracts (Pydantic request/response)
- `routers/`: HTTP endpoint handlers (thin, delegate to services)
- `services/`: Business logic (conversation lifecycle, tool invocation)
- `mcp/`: Tool implementations (stateless, database-backed)
- `agent/`: AI agent logic (OpenAI SDK, prompts, history)
- `dependencies/`: Reusable dependency injection (auth, DB session)

**Phase II Integration**:
- Existing `/api/tasks` endpoints remain unchanged
- Existing authentication dependencies reused
- New `/api/{user_id}/chat` endpoint added
- Task model enhanced (but backward compatible)

---

## /specs - Feature Specifications

**Purpose**: Specification-driven development artifacts (SpecKit Plus)

**Structure**:
```
specs/
├── phase2/                    # Phase II documentation (EXISTING)
│   ├── implementation-plan.md
│   └── section1-backend-fastapi-sqlmodel.md
├── 001-mcp-tools/             # MCP tools specification
│   ├── spec.md                # Feature specification
│   ├── plan.md                # Implementation plan
│   ├── research.md            # Phase 0 research
│   ├── data-model.md          # Phase 1 data models
│   ├── quickstart.md          # Phase 1 setup guide
│   ├── contracts/             # Phase 1 contracts
│   │   └── mcp-tools.json     # Tool schemas
│   └── checklists/
│       └── requirements.md    # Spec validation checklist
├── 002-database-schema/       # Database schema specification
│   ├── spec.md
│   ├── plan.md
│   ├── research.md
│   ├── data-model.md
│   ├── contracts/
│   │   └── schema.sql         # SQL DDL
│   └── checklists/
│       └── requirements.md
├── 003-api-endpoint/          # Chat API endpoint specification
│   ├── spec.md
│   ├── plan.md                # System architecture plan
│   ├── research.md
│   ├── data-model.md
│   ├── quickstart.md
│   ├── contracts/
│   │   └── openapi.yaml       # OpenAPI spec
│   └── checklists/
│       └── requirements.md
├── REPOSITORY-STRUCTURE.md    # This file
└── README.md                  # Specs directory overview
```

**Key Files**:
- `001-mcp-tools/spec.md`: MCP tools feature specification (user stories, requirements, tool contracts)
- `002-database-schema/spec.md`: Database schema specification (tables, fields, indexes, relationships)
- `003-api-endpoint/spec.md`: Chat API endpoint specification (request/response, lifecycle, errors)
- `003-api-endpoint/plan.md`: System implementation plan (architecture, phases, research)
- `*/contracts/`: Formal API contracts (OpenAPI YAML, MCP JSON, SQL DDL)

**Naming Conventions**:
- Feature folders: `###-feature-name` (e.g., `001-mcp-tools`)
- Specs: `spec.md` (user stories, requirements, success criteria)
- Plans: `plan.md` (implementation phases, research, design)
- Research: `research.md` (decisions, rationale, alternatives)
- Data models: `data-model.md` (entity definitions, relationships)
- Contracts: `contracts/` subdirectory with schema files

**Separation of Concerns**:
- Each feature has isolated directory
- Specifications (what/why) separate from plans (how/when)
- Contracts formalize interfaces between components
- Checklists validate specification quality

**Hackathon Deliverable Mapping**:
- `spec.md` files → Feature requirements documentation
- `plan.md` files → Architecture and design documentation
- `contracts/` → API specifications for integration
- `data-model.md` → Database design documentation

---

## /migrations - Database Migrations

**Purpose**: Version-controlled database schema changes (Alembic)

**Structure**:
```
migrations/
├── versions/                  # Migration scripts (auto-generated)
│   ├── 001_initial_schema.py         # Phase II: users, tasks tables
│   ├── 002_add_conversations.py      # Phase III: conversations table
│   ├── 003_add_messages.py           # Phase III: messages table
│   └── 004_add_indexes.py            # Phase III: performance indexes
├── env.py                     # Alembic environment configuration
├── script.py.mako             # Migration template
├── alembic.ini                # Alembic configuration file
└── README.md                  # Migration guide
```

**Key Files**:
- `versions/*.py`: Timestamped migration scripts
- `env.py`: Database connection and migration context
- `alembic.ini`: Configuration (database URL, migration path)

**Naming Conventions**:
- Migration files: `###_descriptive_name.py` (e.g., `002_add_conversations.py`)
- Revision IDs: Auto-generated by Alembic (hex strings)
- Upgrade functions: `def upgrade()` (apply changes)
- Downgrade functions: `def downgrade()` (revert changes)

**Separation of Concerns**:
- Migration scripts separate from application code
- Each migration is atomic and reversible
- Clear upgrade/downgrade paths for rollback

**Phase II → Phase III Migration Path**:
1. `001_initial_schema.py`: users, tasks (Phase II existing)
2. `002_add_conversations.py`: conversations table (NEW)
3. `003_add_messages.py`: messages table with tool_calls JSON (NEW)
4. `004_add_indexes.py`: Performance indexes on user_id, conversation_id, timestamps (NEW)

**Usage**:
```bash
# Create new migration
alembic revision --autogenerate -m "add conversations table"

# Apply migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1

# View migration history
alembic history
```

---

## Additional Directories

### /.specify - SpecKit Plus Framework

**Purpose**: Specification-driven development templates and scripts

**Structure**:
```
.specify/
├── memory/
│   └── constitution.md        # Project constitution (10 principles)
├── templates/
│   ├── spec-template.md       # Feature specification template
│   ├── plan-template.md       # Implementation plan template
│   ├── tasks-template.md      # Task breakdown template
│   ├── phr-template.prompt.md # Prompt history record template
│   └── adr-template.md        # Architecture decision record template
└── scripts/
    ├── bash/
    │   └── create-phr.sh      # PHR creation script
    └── powershell/
        ├── create-new-feature.ps1
        ├── setup-plan.ps1
        └── update-agent-context.ps1
```

**Purpose**: Framework for specification-driven development, constitution enforcement, and prompt history tracking.

---

### /history - Development History

**Purpose**: Prompt history records (PHRs) and architecture decision records (ADRs)

**Structure**:
```
history/
├── prompts/                   # Prompt history records
│   ├── constitution/
│   │   └── 0001-todo-ai-chatbot-phase-iii.constitution.prompt.md
│   ├── 001-mcp-tools/
│   │   └── 0001-mcp-tools-specification.spec.prompt.md
│   ├── 002-database-schema/
│   │   └── 0001-database-schema-specification.spec.prompt.md
│   ├── 003-api-endpoint/
│   │   ├── 0001-api-endpoint-specification.spec.prompt.md
│   │   └── 0002-system-implementation-plan.plan.prompt.md
│   └── general/
│       ├── 0001-push-to-remote.misc.prompt.md
│       └── [other general prompts]
└── adr/                       # Architecture decision records
    └── [to be created during implementation]
```

**Purpose**: Track AI-assisted development sessions, architectural decisions, and learning for continuous improvement.

---

### /docs - Project Documentation

**Purpose**: High-level project documentation and guides

**Structure**:
```
docs/
├── architecture/
│   ├── system-overview.md     # High-level architecture diagram
│   ├── data-flow.md           # Data flow between components
│   └── deployment.md          # Deployment architecture
├── api/
│   ├── chat-endpoint.md       # Chat API documentation
│   └── task-endpoints.md      # Task API documentation (Phase II)
├── guides/
│   ├── local-development.md   # Local setup guide
│   ├── testing.md             # Testing strategy and execution
│   └── deployment.md          # Production deployment guide
└── diagrams/
    ├── architecture.png       # System architecture diagram
    └── database-schema.png    # ER diagram
```

**Purpose**: Human-readable documentation for developers, reviewers, and judges.

---

### /.github - GitHub Configuration

**Purpose**: CI/CD workflows and GitHub-specific configuration

**Structure**:
```
.github/
├── workflows/
│   ├── backend-tests.yml      # Backend pytest workflow
│   ├── frontend-tests.yml     # Frontend Jest workflow
│   ├── lint.yml               # Code quality checks
│   └── deploy-preview.yml     # Deploy to staging on PR
├── ISSUE_TEMPLATE/
│   ├── bug_report.md
│   └── feature_request.md
└── PULL_REQUEST_TEMPLATE.md
```

**Purpose**: Automate testing, linting, and deployment; standardize issue/PR templates.

---

## Root-Level Files

### README.md

**Purpose**: Project overview, quickstart, and navigation hub

**Content**:
```markdown
# Todo AI Chatbot - Phase III

AI-powered todo management with natural language interface using OpenAI Agents SDK and MCP tools.

## Features
- Natural language task management
- Stateless conversation handling
- Multi-user support with Better Auth
- Tool-driven architecture (MCP)
- Database-first persistence (Neon PostgreSQL)

## Quick Start
[Link to detailed setup in /docs/guides/local-development.md]

## Project Structure
- `/frontend` - Next.js 14 + OpenAI ChatKit
- `/backend` - FastAPI + OpenAI Agents SDK
- `/specs` - Feature specifications
- `/migrations` - Database migrations

## Documentation
- [System Architecture](/docs/architecture/system-overview.md)
- [API Documentation](/docs/api/chat-endpoint.md)
- [Deployment Guide](/docs/guides/deployment.md)

## Hackathon Deliverables
- Live Demo: [URL]
- Demo Video: [URL]
- Presentation: [URL]
```

---

### CONSTITUTION.md

**Purpose**: Project principles and architectural constraints (Phase III)

**Content**: Copy of `.specify/memory/constitution.md` for visibility

**Location**: Root directory (symlink or copy)

---

### SPECIFICATION.md

**Purpose**: High-level system specification consolidating all feature specs

**Content**:
```markdown
# System Specification: Todo AI Chatbot Phase III

## Overview
[System purpose, users, value proposition]

## Core Features
1. Natural Language Task Management (001-mcp-tools)
2. Stateless Conversation Handling (002-database-schema)
3. AI Chat Interface (003-api-endpoint)

## Architecture
[System components, data flow, technology stack]

## Constitutional Principles
[10 principles from constitution]

## Feature Specifications
- [MCP Tools](/specs/001-mcp-tools/spec.md)
- [Database Schema](/specs/002-database-schema/spec.md)
- [Chat API Endpoint](/specs/003-api-endpoint/spec.md)
```

---

### DEPLOYMENT-GUIDE.md

**Purpose**: Production deployment instructions

**Content**: Vercel (frontend), Render/Railway (backend), Neon (database) setup

---

### TESTING-GUIDE.md

**Purpose**: Testing strategy and execution instructions

**Content**: Backend pytest, frontend Jest, integration tests, manual testing checklist

---

### docker-compose.yml

**Purpose**: Local development environment orchestration

**Services**:
- `backend`: FastAPI server
- `frontend`: Next.js dev server
- `postgres`: Local PostgreSQL (alternative to Neon for local dev)

---

## Naming Conventions Summary

### Directories
- Lowercase with hyphens: `frontend`, `backend`, `specs`, `migrations`
- Feature directories: `###-feature-name` (e.g., `001-mcp-tools`)

### Files
- Specifications: `spec.md`, `plan.md`, `research.md`
- Documentation: lowercase-with-hyphens (e.g., `deployment-guide.md`)
- Python: `snake_case.py` (e.g., `conversation_service.py`)
- TypeScript/React: `PascalCase.tsx` for components, `camelCase.ts` for utilities

### Code
- Python classes: `PascalCase` (e.g., `ConversationService`)
- Python functions: `snake_case` (e.g., `get_conversation_history`)
- TypeScript components: `PascalCase` (e.g., `ChatInterface`)
- TypeScript functions: `camelCase` (e.g., `sendChatMessage`)
- Constants: `UPPER_SNAKE_CASE` (e.g., `MAX_MESSAGE_LENGTH`)

---

## Hackathon Deliverable Mapping

### Required Deliverables

**1. Live Demo URL**
- Frontend: `https://[project-name].vercel.app`
- Backend API: `https://[project-name].onrender.com`
- API Docs: `https://[project-name].onrender.com/docs`

**2. GitHub Repository**
- Repository: Clean structure following this document
- README.md: Overview, quickstart, links
- Documentation: All guides in `/docs`

**3. Demo Video**
- Script: `/docs/demo-script.md`
- Recording: Linked in README.md
- Duration: 3-5 minutes

**4. Presentation**
- Slides: `/docs/presentation.pdf`
- Architecture diagrams: `/docs/diagrams/`

### Bonus Features Documentation

**Voice Commands (+50 pts)**
- Implementation: `frontend/src/hooks/use-voice.ts` (Phase II existing)
- Documentation: `/docs/features/voice-commands.md`

**Urdu Language Support (+100 pts)**
- Implementation: `frontend/src/lib/translations.ts` (Phase II existing)
- Documentation: `/docs/features/internationalization.md`

**AI Chatbot (+150 pts)**
- Implementation: `backend/src/agent/` + `backend/src/mcp/` (Phase III NEW)
- Documentation: `/specs/003-api-endpoint/spec.md`, `/docs/features/ai-chatbot.md`

---

## Separation of Concerns Principles

### Frontend
- **Presentation**: React components (`components/`)
- **State**: React hooks (`hooks/`)
- **Business Logic**: API clients (`lib/`)
- **Routing**: Next.js pages (`app/`)

### Backend
- **Data**: SQLModel models (`models/`)
- **HTTP**: FastAPI routers (`routers/`)
- **Business Logic**: Services (`services/`)
- **AI**: Agent and tools (`agent/`, `mcp/`)
- **Validation**: Pydantic schemas (`schemas/`)

### Specifications
- **What/Why**: Feature specs (`spec.md`)
- **How/When**: Implementation plans (`plan.md`)
- **Research**: Decisions and rationale (`research.md`)
- **Contracts**: Formal interfaces (`contracts/`)

### Database
- **Schema**: SQLModel models (`backend/src/models/`)
- **Migrations**: Alembic scripts (`migrations/versions/`)
- **Seed Data**: Test data scripts (`backend/scripts/`)

---

## Git Workflow

### Branch Strategy
- `master`: Production-ready code
- `001-mcp-tools`: MCP tools feature branch
- `002-database-schema`: Database schema feature branch
- `003-api-endpoint`: API endpoint feature branch (current)

### Commit Conventions
- `feat:` - New features
- `fix:` - Bug fixes
- `docs:` - Documentation updates
- `refactor:` - Code restructuring
- `test:` - Test additions
- `chore:` - Dependency updates, config

### Pull Request Process
1. Create feature branch from `master`
2. Implement feature following this structure
3. Add tests (backend: pytest, frontend: Jest)
4. Update documentation in `/docs`
5. Create PR with description linking to spec
6. Pass CI checks (tests, linting)
7. Merge to `master` after review

---

## Summary

This repository structure ensures:

✅ **Clear Separation**: Frontend, backend, specs, migrations isolated
✅ **Hackathon Ready**: Deliverables (demo, docs, video) organized
✅ **Constitutional Compliance**: Structure supports stateless, tool-driven, database-first architecture
✅ **Maintainability**: Consistent naming, clear concerns, documented decisions
✅ **Scalability**: Modular components, clean interfaces, version-controlled migrations

The structure balances Phase II existing code with Phase III additions, maintaining backward compatibility while enabling new AI chatbot functionality.
