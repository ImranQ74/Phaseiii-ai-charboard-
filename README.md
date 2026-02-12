# Todo AI Chatbot - Phase III

An AI-powered todo application with natural language interface built with **OpenAI Agents SDK**, **MCP Tools**, **Next.js 14**, **FastAPI**, **Neon Serverless PostgreSQL**, and **Better Auth**. This is Phase 3 of "The Evolution of Todo" project, transforming the Phase II web application into an intelligent conversational task manager.

## 🎉 Project Status: **Phase III - Complete** ✅

- **Phase**: III (AI-Powered Conversational Interface)
- **Status**: Implementation Complete
- **Architecture**: AI Agent + MCP Tools + Full-Stack Web Application
- **Constitutional Compliance**: v1.1.0

## 🚀 Live Demo

**Frontend**: https://your-frontend-url.vercel.app  *(update with actual URL)*

**Backend API**: https://your-backend-url.onrender.com  *(update with actual URL)*

**API Documentation**: https://your-backend-url.onrender.com/docs

**AI Chat Interface**: https://your-frontend-url.vercel.app/chat

## 📹 Demo Video

**Watch the Demo**: [YouTube/Loom Video Link] *(update with actual video URL)*

---

## 🏗️ Technology Stack

### Frontend
- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **Chat UI**: OpenAI ChatKit
- **Styling**: Tailwind CSS
- **Authentication**: Better Auth with JWT plugin
- **HTTP Client**: Axios
- **Icons**: Lucide React

### Backend
- **Framework**: FastAPI 0.109.0+
- **Language**: Python 3.13+
- **AI Agent**: OpenAI Agents SDK
- **Tools Protocol**: MCP (Model Context Protocol)
- **Database**: Neon Serverless PostgreSQL
- **ORM**: SQLModel with async support
- **Authentication**: JWT (python-jose)
- **Package Manager**: UV

### AI & Tools
- **AI Framework**: OpenAI Agents SDK
- **Natural Language**: GPT-4 (via OpenAI API)
- **Tool Protocol**: MCP (Model Context Protocol)
- **Tools**: 5 stateless MCP tools (add, list, complete, delete, update)

### Infrastructure
- **Containerization**: Docker & Docker Compose
- **Database**: Neon PostgreSQL (Serverless)
- **Deployment**: Vercel (Frontend), Render/Railway (Backend)
- **Version Control**: Git/GitHub

---

## ✨ Features Implemented

### Phase II Features (Completed) ✅

**Basic Task Management (5/5)**:
1. ✅ Add Task - Create tasks with title and description
2. ✅ View Task List - Display all user's tasks in dashboard
3. ✅ Update Task - Edit task title and description
4. ✅ Delete Task - Remove tasks with confirmation
5. ✅ Mark as Complete - Toggle completion status

**Authentication**:
- ✅ User Registration (email/password)
- ✅ User Login with JWT tokens
- ✅ User Logout
- ✅ Protected Routes
- ✅ User Isolation (multi-tenant)

**Additional Features**:
- ✅ Persistent Storage (Neon PostgreSQL)
- ✅ Responsive Design
- ✅ Real-time Updates
- ✅ Inline Editing
- ✅ Data Validation
- ✅ Error Handling
- ✅ Loading States

**Bonus Features**:
- ✅ Voice Commands (+50 pts) - Voice input via Web Speech API
- ✅ Urdu Language Support (+100 pts) - Full UI translation

### Phase III Features (Complete) ✅

**AI Chatbot (+150 pts)**:
- ✅ Natural Language Task Creation - "add buy milk to my tasks"
- ✅ Conversational Task Queries - "what do I have to do?"
- ✅ Intelligent Task Completion - "mark the meeting as done"
- ✅ Smart Task Deletion - "delete the groceries task"
- ✅ Contextual Task Updates - "change that to 3pm"
- ✅ Multi-Step Commands - "add X and show my tasks"
- ✅ Ambiguity Resolution - Clarifies when task reference unclear
- ✅ Graceful Error Handling - User-friendly error messages

**Architecture Features**:
- ✅ Stateless Backend - No server memory between requests
- ✅ Database-First Persistence - All state in PostgreSQL
- ✅ Tool-Driven Operations - MCP protocol for task actions
- ✅ Conversation Resumption - Full chat history persists
- ✅ OpenAI Agents SDK - AI orchestration and reasoning
- ✅ MCP Tools - 5 stateless tools (add, list, complete, delete, update)

---

## 📁 Project Structure

```
todo-ai-chatbot/
├── CONSTITUTION.md                 # Phase III constitutional principles (v1.1.0)
├── TESTING-GUIDE.md               # Comprehensive testing guide
├── DEPLOYMENT-GUIDE.md            # Deployment instructions
├── docker-compose.yml             # Docker orchestration
├── .gitignore
│
├── specs/                         # Feature Specifications
│   ├── phase2/                    # Phase II documentation
│   ├── 001-mcp-tools/             # MCP tools specification
│   │   ├── spec.md
│   │   ├── plan.md
│   │   └── contracts/
│   ├── 002-database-schema/       # Database schema specification
│   │   ├── spec.md
│   │   ├── plan.md
│   │   └── contracts/
│   ├── 003-api-endpoint/          # Chat API specification
│   │   ├── spec.md
│   │   ├── plan.md
│   │   ├── conversation-flow-validation.md
│   │   └── contracts/
│   ├── 004-ai-agent/              # AI agent behavior specification
│   │   ├── spec.md
│   │   └── contracts/
│   └── REPOSITORY-STRUCTURE.md    # Repository organization guide
│
├── .specify/                      # SpecKit Plus framework
│   ├── memory/
│   │   └── constitution.md        # Internal constitution (v1.1.0)
│   ├── templates/
│   └── scripts/
│
├── history/                       # Development history
│   ├── prompts/                   # Prompt history records
│   │   ├── constitution/
│   │   ├── 001-mcp-tools/
│   │   ├── 002-database-schema/
│   │   ├── 003-api-endpoint/
│   │   ├── 004-ai-agent/
│   │   └── general/
│   └── adr/                       # Architecture decision records
│
├── backend/                       # FastAPI Backend
│   ├── Dockerfile
│   ├── pyproject.toml
│   ├── .env.example
│   ├── README.md
│   └── src/
│       ├── main.py                # FastAPI app entry
│       ├── config.py              # Configuration
│       ├── database.py            # Database connection
│       ├── models/                # SQLModel entities
│       │   ├── user.py            # User model (Phase II)
│       │   ├── task.py            # Task model (Phase II enhanced)
│       │   ├── conversation.py    # Conversation model (NEW)
│       │   └── message.py         # Message model (NEW)
│       ├── mcp/                   # MCP server and tools (NEW)
│       │   ├── server.py
│       │   └── tools/
│       │       ├── add_task.py
│       │       ├── list_tasks.py
│       │       ├── complete_task.py
│       │       ├── delete_task.py
│       │       └── update_task.py
│       ├── agent/                 # OpenAI Agents SDK (NEW)
│       │   ├── agent.py
│       │   ├── prompts.py
│       │   └── history.py
│       ├── schemas/               # Pydantic schemas
│       │   ├── task.py            # Phase II
│       │   ├── chat.py            # Chat request/response (NEW)
│       │   └── errors.py          # Error schemas (NEW)
│       ├── routers/               # API endpoints
│       │   ├── tasks.py           # Task CRUD (Phase II)
│       │   └── chat.py            # Chat endpoint (NEW)
│       ├── services/              # Business logic (NEW)
│       │   ├── conversation_service.py
│       │   └── message_service.py
│       ├── dependencies/          # Auth & DB deps
│       └── utils/                 # Utilities
│       └── tests/                 # Test suite
│           ├── integration/
│           └── unit/
│
├── frontend/                      # Next.js Frontend
│   ├── Dockerfile
│   ├── package.json
│   ├── next.config.js
│   ├── tsconfig.json
│   ├── tailwind.config.ts
│   ├── .env.local.example
│   └── src/
│       ├── app/                   # Next.js app routes
│       │   ├── layout.tsx
│       │   ├── page.tsx           # Landing page
│       │   ├── chat/              # AI chat interface (NEW)
│       │   │   └── page.tsx
│       │   ├── dashboard/         # Task dashboard (Phase II)
│       │   │   └── page.tsx
│       │   ├── signin/            # Sign in page
│       │   └── signup/            # Sign up page
│       ├── components/            # React components
│       │   ├── chat/              # Chat UI components (NEW)
│       │   │   ├── ChatInterface.tsx
│       │   │   ├── MessageList.tsx
│       │   │   ├── MessageInput.tsx
│       │   │   └── ToolCallDisplay.tsx
│       │   └── tasks/             # Task components (Phase II)
│       ├── lib/                   # Utilities
│       │   ├── api.ts             # API client (Phase II)
│       │   ├── chat-api.ts        # Chat endpoint client (NEW)
│       │   ├── auth-client.ts     # Better Auth (Phase II)
│       │   └── translations.ts    # i18n (Phase II)
│       └── hooks/                 # Custom hooks
│           ├── use-chat.ts        # Chat state management (NEW)
│           ├── use-tasks.ts       # Task CRUD (Phase II)
│           └── use-voice.ts       # Voice input (Phase II)
│
└── migrations/                    # Database migrations (NEW)
    ├── versions/
    │   ├── 001_initial_schema.py        # Phase II: users, tasks
    │   ├── 002_add_conversations.py     # Phase III: conversations
    │   ├── 003_add_messages.py          # Phase III: messages
    │   └── 004_add_indexes.py           # Phase III: indexes
    └── alembic.ini
```

---

## 🤖 AI Chatbot Features (Phase III)

### Natural Language Task Management

**Instead of clicking buttons, just chat**:

```
User: "Add buy groceries to my tasks"
AI: ✅ I've added 'buy groceries' to your tasks.

User: "What do I have to do?"
AI: You have 2 tasks:
    1. buy groceries (incomplete)
    2. call dentist (incomplete)

User: "Mark the groceries as done"
AI: ✅ Great! I've marked 'buy groceries' as complete.

User: "Actually change that description to include milk and eggs"
AI: ✅ I've updated 'buy groceries' with the new description.
```

### Intelligent Features

- **Context Awareness**: AI remembers the conversation ("mark that as done")
- **Ambiguity Resolution**: AI clarifies when multiple tasks match ("which meeting?")
- **Multi-Step Commands**: Handle compound requests ("add X and show my tasks")
- **Graceful Errors**: Friendly messages without technical jargon
- **Tool Call Logging**: All AI actions are transparent and auditable

### Stateless Architecture

- **Restart-Safe**: Server can restart without losing conversation history
- **Horizontally Scalable**: Add more servers without shared state
- **Database-Backed**: All conversations and tasks persist in Neon PostgreSQL
- **Tool-Driven**: All task operations via MCP protocol (no direct DB access from AI)

---

## 🚀 Getting Started

### Prerequisites

- Docker & Docker Desktop
- Node.js 20+ (for local development)
- Python 3.13+ (for local development)
- UV package manager (`pip install uv`)
- Neon account (free at neon.tech)
- OpenAI API key (for AI agent)

### Quick Start (Docker)

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd todo-ai-chatbot
   ```

2. **Configure environment variables**:
   ```bash
   # Backend
   cp backend/.env.example backend/.env

   # Edit backend/.env with:
   # - DATABASE_URL (from Neon console)
   # - BETTER_AUTH_SECRET (generate with: openssl rand -base64 32)
   # - OPENAI_API_KEY (from OpenAI dashboard)

   # Frontend
   cp frontend/.env.local.example frontend/.env.local

   # Edit frontend/.env.local with:
   # - NEXT_PUBLIC_API_URL=http://localhost:8000
   # - BETTER_AUTH_SECRET (same as backend)
   ```

3. **Run database migrations**:
   ```bash
   cd backend
   uv run alembic upgrade head
   ```

4. **Build and run with Docker**:
   ```bash
   docker compose build
   docker compose up
   ```

5. **Access the application**:
   - Frontend: http://localhost:3000
   - AI Chat: http://localhost:3000/chat
   - Task Dashboard: http://localhost:3000/dashboard
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

### Local Development

**Backend**:
```bash
cd backend
cp .env.example .env
# Edit .env with your values (DATABASE_URL, OPENAI_API_KEY, BETTER_AUTH_SECRET)

# Install dependencies
uv sync

# Run database migrations
uv run alembic upgrade head

# Run development server
uv run uvicorn src.main:app --reload --port 8000
```

**Frontend**:
```bash
cd frontend
cp .env.local.example .env.local
# Edit .env.local with your values (NEXT_PUBLIC_API_URL, BETTER_AUTH_SECRET)

# Install dependencies
npm install

# Run development server
npm run dev
```

---

## 🔧 API Endpoints

All endpoints require JWT authentication via `Authorization: Bearer <token>` header.

### Task Management (Phase II)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| `GET` | `/api/{user_id}/tasks` | List all tasks | ✅ Required |
| `POST` | `/api/{user_id}/tasks` | Create new task | ✅ Required |
| `GET` | `/api/{user_id}/tasks/{id}` | Get task details | ✅ Required |
| `PUT` | `/api/{user_id}/tasks/{id}` | Update task | ✅ Required |
| `DELETE` | `/api/{user_id}/tasks/{id}` | Delete task | ✅ Required |
| `PATCH` | `/api/{user_id}/tasks/{id}/complete` | Toggle completion | ✅ Required |

### AI Chat (Phase III - NEW)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| `POST` | `/api/{user_id}/chat` | Send message to AI chatbot | ✅ Required |

**Chat Request**:
```json
{
  "message": "Add buy groceries to my tasks",
  "conversation_id": "uuid or null for new conversation"
}
```

**Chat Response**:
```json
{
  "conversation_id": "uuid",
  "message": "✅ I've added 'buy groceries' to your tasks.",
  "tool_calls": [
    {
      "tool": "add_task",
      "parameters": {"user_id": "...", "title": "buy groceries"},
      "result": {"id": "...", "title": "buy groceries", "completed": false}
    }
  ],
  "request_id": "uuid",
  "timestamp": "2026-02-09T16:30:00Z"
}
```

### Health & Status

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| `GET` | `/health` | Health check | ❌ Public |

---

## 🤖 MCP Tools

The AI agent uses 5 stateless MCP (Model Context Protocol) tools for task operations:

1. **add_task** - Create new task
   - Parameters: `user_id`, `title`, `description` (optional)
   - Returns: Task object with ID, timestamps

2. **list_tasks** - Retrieve tasks
   - Parameters: `user_id`, `status` (optional: "completed" or "incomplete")
   - Returns: Array of task objects

3. **complete_task** - Mark task as done
   - Parameters: `user_id`, `task_id`
   - Returns: Updated task object

4. **delete_task** - Remove task
   - Parameters: `user_id`, `task_id`
   - Returns: Confirmation message

5. **update_task** - Modify task
   - Parameters: `user_id`, `task_id`, `title` (optional), `description` (optional)
   - Returns: Updated task object

**All tools are**:
- ✅ Stateless (no memory between calls)
- ✅ Database-backed (persist via SQLModel)
- ✅ Error-handling (return structured errors)
- ✅ Documented (OpenAPI schemas)

---

## 🔐 Authentication Flow

1. User signs up/signs in via Better Auth (frontend)
2. Better Auth generates JWT token with user_id in `sub` claim
3. Frontend stores token (in cookies by default)
4. Frontend includes token in `Authorization: Bearer <token>` header for API calls
5. Backend verifies token using `BETTER_AUTH_SECRET`
6. Backend extracts user_id from token
7. All database queries filter by user_id for isolation

**Security**: Users can only access their own tasks and conversations.

---

## 💬 Conversation Flow (Phase III)

### How the AI Chat Works

1. **User sends message** via POST /api/{user_id}/chat
2. **Server validates** request (user_id, message content)
3. **Conversation resolved** (create new or load existing)
4. **User message persisted** to database
5. **History retrieved** (last 50 messages for context)
6. **AI agent invoked** with full conversation history
7. **MCP tools called** if needed (add_task, list_tasks, etc.)
8. **Assistant message persisted** with tool_calls log
9. **Response returned** to user

**Stateless**: Every request loads state from database, no server memory used.

**Restart-Safe**: Server can restart between messages without data loss.

See `specs/003-api-endpoint/conversation-flow-validation.md` for detailed flow examples.

---

## 📋 Constitutional Principles (Phase III)

This project follows **10 NON-NEGOTIABLE principles**:

1. ✅ **Stateless Backend** - No server memory between requests
2. ✅ **Database-First** - All state persists in PostgreSQL
3. ✅ **Tool-Driven** - All task ops via MCP tools
4. ✅ **OpenAI Agents SDK** - AI orchestration framework
5. ✅ **Ambiguity Resolution** - Clarify before acting
6. ✅ **Graceful Errors** - User-friendly messages
7. ✅ **User Confirmation** - Explicit feedback
8. ✅ **Context Management** - Full history from DB
9. ✅ **Test-First** - Tests before implementation
10. ✅ **API-First** - OpenAPI documentation

See [CONSTITUTION.md](./CONSTITUTION.md) for complete details and anti-patterns to avoid.

---

## 🧪 Testing

### Backend Tests

```bash
cd backend
uv run pytest tests/ -v

# Integration tests (chat endpoint, tool integration)
uv run pytest tests/integration/ -v

# Unit tests (MCP tools, services)
uv run pytest tests/unit/ -v
```

### Frontend Tests

```bash
cd frontend
npm test

# Component tests
npm test -- components/chat

# Hook tests
npm test -- hooks/use-chat
```

### Manual Testing

See [TESTING-GUIDE.md](./TESTING-GUIDE.md) for comprehensive testing procedures.

---

## 🚀 Deployment

### Environment Variables

**Backend (.env)**:
```env
DATABASE_URL=postgresql://user:pass@host/db?sslmode=require
BETTER_AUTH_SECRET=your-secret-key-here
OPENAI_API_KEY=sk-your-openai-api-key
ENVIRONMENT=production
```

**Frontend (.env.local)**:
```env
NEXT_PUBLIC_API_URL=https://your-backend-url.onrender.com
BETTER_AUTH_SECRET=your-secret-key-here
NEXT_PUBLIC_BETTER_AUTH_URL=https://your-frontend-url.vercel.app
```

### Deploy to Production

**Backend to Render/Railway**:
1. Connect GitHub repo to Render
2. Set environment variables in dashboard
3. Deploy automatically on push to master

**Frontend to Vercel**:
```bash
npm i -g vercel
cd frontend
vercel --prod
```

**Database Migrations**:
```bash
# Run migrations on production database
DATABASE_URL=<production-url> alembic upgrade head
```

See [DEPLOYMENT-GUIDE.md](./DEPLOYMENT-GUIDE.md) for detailed instructions.

---

## 📚 Documentation

### Specifications
- [MCP Tools Specification](./specs/001-mcp-tools/spec.md) - 5 stateless tools
- [Database Schema Specification](./specs/002-database-schema/spec.md) - Task, Conversation, Message models
- [Chat API Specification](./specs/003-api-endpoint/spec.md) - Stateless chat endpoint
- [AI Agent Behavior Specification](./specs/004-ai-agent/spec.md) - Intent classification, tool orchestration

### Implementation Plans
- [System Architecture Plan](./specs/003-api-endpoint/plan.md) - Full system design
- [Conversation Flow Validation](./specs/003-api-endpoint/conversation-flow-validation.md) - End-to-end flow examples
- [Repository Structure](./specs/REPOSITORY-STRUCTURE.md) - Directory organization

### Guides
- [CONSTITUTION.md](./CONSTITUTION.md) - Project principles and anti-patterns
- [TESTING-GUIDE.md](./TESTING-GUIDE.md) - Testing strategy
- [DEPLOYMENT-GUIDE.md](./DEPLOYMENT-GUIDE.md) - Production deployment

---

## 🐛 Troubleshooting

### Common Issues

**Database Connection Failed**:
- Verify DATABASE_URL format includes `?sslmode=require`
- Check Neon project is active
- Ensure correct credentials

**JWT Authentication Failed**:
- Verify BETTER_AUTH_SECRET matches frontend and backend
- Check token hasn't expired
- Ensure user_id in URL matches JWT sub claim

**OpenAI API Error**:
- Verify OPENAI_API_KEY is set correctly
- Check OpenAI account has sufficient credits
- Ensure API key has proper permissions

**Conversation Not Found**:
- Conversation IDs are user-specific (check ownership)
- Ensure conversation was created (check database)
- Try starting a new conversation (omit conversation_id)

**Tool Call Failed**:
- Check MCP tools are properly registered
- Verify database connection for tool operations
- Check tool parameters match schema

---

## 🎓 Development Principles

This project follows **Spec-Driven Development (SDD)**:

1. **Constitution-First** - All development guided by constitutional principles
2. **Specification-Driven** - No code without approved specifications
3. **AI-Native Workflow** - Using Claude Code for generation and refinement
4. **Stateless Architecture** - Horizontal scaling, restart-safety
5. **Tool-Driven Operations** - MCP protocol for consistency
6. **Test-First** - Integration tests before implementation
7. **API-First** - OpenAPI documentation for all endpoints

### Development Workflow

1. `/sp.constitution` - Establish project principles
2. `/sp.specify` - Create feature specifications
3. `/sp.plan` - Design implementation architecture
4. `/sp.tasks` - Break down into testable tasks
5. `/sp.implement` - Execute implementation with tests

See [CONSTITUTION.md](./CONSTITUTION.md) for complete development guidelines.

---

## 🤝 Contributing

This is a Phase III hackathon project submission. For contributions:

1. Follow constitutional principles (see CONSTITUTION.md)
2. Create specifications before code changes (`/sp.specify`)
3. Add integration tests for new features
4. Ensure all constitutional checks pass
5. Update documentation

---

## 📄 License

MIT License - See LICENSE file for details.

---

## 🎯 Project Evolution Status

| Phase | Status | Key Features | Architecture |
|-------|--------|--------------|--------------|
| **Phase I** | ✅ Complete | Console app, in-memory storage | CLI-based |
| **Phase II** | ✅ Complete | Full-stack, JWT auth, Neon DB, Voice, Urdu | REST API |
| **Phase III** | 🚧 In Progress | AI chatbot, MCP tools, stateless conversations | AI + MCP + REST |

### Phase III Progress

**Completed**:
- ✅ Constitution (v1.1.0) - 10 principles + disallowed behavior
- ✅ Specifications (4 features: MCP tools, database schema, API endpoint, AI agent)
- ✅ Implementation Plans (system architecture, conversation flow)
- ✅ Repository Structure (organized for hackathon)

**In Development**:
- 🚧 MCP Server + 5 Tools (add, list, complete, delete, update)
- 🚧 OpenAI Agents SDK Integration
- 🚧 Database Schema (Conversation, Message models)
- 🚧 Chat API Endpoint (POST /api/{user_id}/chat)
- 🚧 OpenAI ChatKit Frontend Integration

**Next Steps**:
- Generate tasks (`/sp.tasks`)
- Implement MCP tools
- Implement OpenAI agent
- Integrate frontend chat UI
- Deploy and test

---

## 🎁 Bonus Features Summary

| Feature | Points | Status | Implementation |
|---------|--------|--------|----------------|
| Voice Commands | +50 | ✅ Phase II | `frontend/src/hooks/use-voice.ts` |
| Urdu Language | +100 | ✅ Phase II | `frontend/src/lib/translations.ts` |
| **AI Chatbot** | **+150** | **🚧 Phase III** | **OpenAI Agents SDK + MCP** |

**Total Bonus Points**: 300 🎉

---

## 📞 Support

For issues and questions:
1. Check [CONSTITUTION.md](./CONSTITUTION.md) for project principles
2. Check [TESTING-GUIDE.md](./TESTING-GUIDE.md) for test procedures
3. Check [DEPLOYMENT-GUIDE.md](./DEPLOYMENT-GUIDE.md) for deployment help
4. Review specifications in `/specs/` directory
5. Check logs: `docker compose logs backend` or `docker compose logs frontend`

---

## 🌟 Key Differentiators (Phase III)

**What makes this special**:
- 🧠 **Natural Language Interface** - Chat with AI instead of clicking buttons
- 🔧 **MCP Tools** - Industry-standard protocol for AI-tool integration
- 📦 **Stateless Architecture** - Horizontally scalable, restart-safe
- 💾 **Database-First** - All state persists (conversations + tasks)
- 🎯 **Constitutional Governance** - 10 principles enforced throughout
- 📝 **Specification-Driven** - Full documentation before implementation
- 🔍 **Tool Call Transparency** - All AI actions logged and auditable

---

**Built with ❤️ using Spec-Driven Development and Claude Code**

**Project Name**: Todo AI Chatbot (Phase III: The Evolution of Todo)

**Technologies**: Next.js 14, TypeScript, OpenAI ChatKit, FastAPI, Python 3.13, OpenAI Agents SDK, MCP, SQLModel, Neon PostgreSQL, Better Auth, Docker

**Status**: Phase III In Development 🚀

**Last Updated**: February 9, 2026
