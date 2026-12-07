# FinnacleDesk

> AI-Powered Employee Finance Help Desk System

FinnacleDesk is an intelligent service desk application that helps employees with finance-related queries, expense claim submissions, and policy questions. Built with FastAPI, Google Gemini AI, and LangGraph, it provides instant, accurate responses while maintaining compliance with organizational finance policies.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Technology Stack](#technology-stack)
- [System Components](#system-components)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [API Documentation](#api-documentation)
- [Testing](#testing)
- [Evaluation Framework](#evaluation-framework)
- [Development](#development)
- [License](#license)

---

## 🎯 Overview

FinnacleDesk is a production-ready AI service desk that:

- **Answers Finance Questions**: Provides verified answers from the FinWorks Finance Policy handbook with citations
- **Processes Expense Claims**: Reads receipts using OCR, validates against company policies, and automatically approves or routes for review
- **Maintains Security**: Implements guardrails to prevent unauthorized access and prompt injection attacks
- **Ensures Compliance**: All decisions are auditable with full traceability through LangSmith
- **Operates in Replay Mode**: For CI/CD, runs deterministic tests without consuming API quota

---

## ✨ Features

### 1. **Intelligent Q&A System**
- Natural language understanding powered by Google Gemini 3.5 Flash
- Semantic search through company handbook using ChromaDB vector store
- Confidence scoring (verified, partial, unsure)
- Source citations with relevance scores

### 2. **Receipt Processing & OCR**
- Multi-format image support (PNG, JPEG, WebP)
- Gemini Vision-based text extraction
- Automatic field detection (vendor, date, amount, category)
- Duplicate detection and validation

### 3. **Automated Claim Decision Engine**
- Rule-based validation (meal limits, submission deadlines, duplicates)
- Automatic approval for compliant claims under threshold
- Manager review routing for edge cases
- Comprehensive audit trail for all decisions

### 4. **Security & Guardrails**
- Employee authentication and authorization
- Prompt injection detection and prevention
- PII protection (employees can only view their own claims)
- Receipt tampering detection (flags suspicious instructions)

### 5. **Manager Approval Workflow**
- Cryptographically signed approval links
- One-time-use tokens for decisions
- Email-free approval/rejection
- Full decision history

### 6. **Comprehensive Testing**
- 62 unit tests covering all modules
- 14 evaluation scenarios in replay mode
- 0% hallucination rate validation
- GitHub Actions CI/CD integration

---

## 🏗 Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Web Browser (UI)                         │
│                     (Chat Interface + Manager Portal)            │
└──────────────────────────────┬──────────────────────────────────┘
                               │ HTTP/REST
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                      FastAPI Web Server                          │
│  ┌────────────────┐  ┌──────────────┐  ┌──────────────────┐   │
│  │  Chat Endpoint │  │  Employees   │  │  Approval Pages  │   │
│  │  POST /api/chat│  │GET /api/empl.│  │  GET /approve/*  │   │
│  └────────┬───────┘  └──────────────┘  └──────────────────┘   │
└───────────┼─────────────────────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Message Handler                             │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ 1. Employee Validation    (data/employees.csv)           │  │
│  │ 2. Receipt Flow Check     (image → OCR → waiting claim) │  │
│  │ 3. Security Guard         (refusal before AI call)       │  │
│  │ 4. Agent Execution        (LangGraph + MCP)              │  │
│  │ 5. Citation Enhancement   (handbook passages)            │  │
│  └──────────────────────────────────────────────────────────┘  │
└───────────┬─────────────────────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────────────────────────────┐
│                    LangGraph Agent (agent.py)                    │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │               State Machine Flow:                         │  │
│  │                                                           │  │
│  │   START → Model Step → [Has Tools?] → Tool Step          │  │
│  │              ↑              │ No            │             │  │
│  │              │              ▼               │             │  │
│  │              └───── [Max Calls?] ◄──────────┘             │  │
│  │                      Yes │                                │  │
│  │                          ▼                                │  │
│  │                         END                               │  │
│  └──────────────────────────────────────────────────────────┘  │
└───────────┬─────────────────────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────────────────────────────┐
│                    MCP Runtime + Tools                           │
│  ┌────────────────────┐  ┌────────────────────┐                │
│  │  Handbook Search   │  │   Get My Claims    │                │
│  │  (search_handbook) │  │ (get_my_claims)    │                │
│  │                    │  │                    │                │
│  │  ChromaDB Vector   │  │  SQLite Database   │                │
│  │  Similarity Search │  │  Employee-scoped   │                │
│  └────────────────────┘  └────────────────────┘                │
└───────────┬─────────────────────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────────────────────────────┐
│                  External Services & Storage                     │
│  ┌────────────────┐  ┌────────────────┐  ┌──────────────────┐ │
│  │  Google Gemini │  │   ChromaDB     │  │  SQLite Database │ │
│  │  3.5 Flash     │  │  Vector Store  │  │  (claims.db)     │ │
│  │  - Text Gen    │  │  - Embeddings  │  │  - Claims        │ │
│  │  - Vision OCR  │  │  - Passages    │  │  - Checks        │ │
│  └────────────────┘  └────────────────┘  └──────────────────┘ │
│                                                                  │
│  ┌────────────────┐  ┌────────────────┐                        │
│  │   LangSmith    │  │   CSV Files    │                        │
│  │   Tracing      │  │  - employees   │                        │
│  │   Observability│  │  - rule_card   │                        │
│  └────────────────┘  └────────────────┘                        │
└──────────────────────────────────────────────────────────────────┘
```

### Request Flow

#### 1. **Question Answering Flow**
```
User Question
    ↓
Employee Validation
    ↓
Security Guard Check (refusal_for)
    ↓
MCP Runtime Initialization
    ↓
LangGraph Agent Execution
    ├─→ Model generates response
    ├─→ Decides to call search_handbook tool
    ├─→ Tool returns relevant passages
    ├─→ Model generates final answer
    └─→ Agent returns reply
    ↓
Citation Enhancement (rule IDs → passages)
    ↓
Confidence Scoring (verified/partial/unsure)
    ↓
Response to User
```

#### 2. **Receipt Processing Flow**
```
Receipt Image Upload
    ↓
Image Type Validation (PNG/JPEG/WebP)
    ↓
Gemini Vision OCR (receipt_reader.py)
    ├─→ Extract: vendor, date, amount, category
    ├─→ Extract: printed_text
    └─→ Detect: suspicious instructions
    ↓
Save as Waiting Claim (claims_store)
    ↓
Request User Confirmation
    ↓
User Confirms "Yes, file it"
    ↓
Decision Engine (claim_decision.py)
    ├─→ Load rule card (meal limits, deadlines)
    ├─→ Check employee grade
    ├─→ Query prior claims (duplicates)
    ├─→ Run claim_rules.decide_claim()
    ├─→ Apply desk guardrails:
    │      • Must be meal category
    │      • Must be under auto-approval limit
    │      • Must have no suspicious instructions
    └─→ Decision: approved / refused / manager_review
    ↓
Save to Database (claims.db)
    ↓
[If manager_review] Generate Approval Links
    ↓
Response with Decision + Checks
```

#### 3. **Manager Approval Flow**
```
Manager Receives Claim Notification
    ↓
Clicks Approve/Reject Link
    ↓
Link Validation (approval_pages.py)
    ├─→ Verify cryptographic signature
    ├─→ Check token hasn't been used
    └─→ Confirm claim is in manager_review status
    ↓
Decision Processing (approvals.py)
    ├─→ Update claim status
    ├─→ Record decided_by: "manager"
    └─→ Mark token as used
    ↓
Show Confirmation Page
```

---

## 🛠 Technology Stack

### Core Framework
- **Python 3.12+**: Primary programming language
- **FastAPI**: Modern, fast web framework for APIs
- **Uvicorn**: ASGI server for production deployment

### AI & ML
- **Google Gemini 3.5 Flash**: LLM for text generation and vision tasks
- **LangGraph**: State machine framework for agentic workflows
- **ChromaDB 1.5.9**: Vector database for semantic search
- **MCP (Model Context Protocol)**: Tool integration framework

### Data & Storage
- **SQLite**: Embedded database for claims and approvals
- **CSV Files**: Employee data and rule configurations
- **ChromaDB**: Vector embeddings for handbook search

### Observability
- **LangSmith**: Tracing and debugging for LLM applications
- **Python logging**: Structured application logs

### Testing & Quality
- **pytest**: Testing framework
- **pytest-cov**: Code coverage analysis
- **Replay Mode**: Deterministic testing without API calls

### DevOps
- **uv**: Fast Python package manager
- **GitHub Actions**: CI/CD pipeline
- **Environment Variables**: Configuration management

---

## 🧩 System Components

### 1. **Web Server (`main.py`)**
- FastAPI application with CORS support
- REST API endpoints for chat and employees
- Static file serving for UI
- Manager approval page routing

### 2. **Message Handler (`handler.py`)**
Orchestrates the entire request lifecycle:
- Employee authentication
- Receipt flow detection
- Security guard evaluation
- Agent execution with MCP
- Citation enhancement
- Response formatting

### 3. **LangGraph Agent (`agent.py`)**
Implements the agentic workflow:
- State machine with model and tool steps
- Tool call routing (max 4 iterations)
- Usage tracking (tokens, latency)
- Error handling and recovery

### 4. **MCP Runtime (`mcp_runtime.py`)**
- Manages Model Context Protocol server lifecycle
- Tool registration and discovery
- Context injection for employee-scoped operations

### 5. **MCP Server (`finnacle_mcp_server/`)**
Provides tools to the agent:
- **search_handbook**: Semantic search through finance policy
- **get_my_claims**: Retrieve employee's claim history

### 6. **Receipt Processing**

#### `receipt_reader.py`
- Gemini Vision API integration
- Structured output extraction
- Retry logic with exponential backoff

#### `receipt_flow.py`
- Waiting claim management
- User confirmation handling
- Correction parsing ("total 1240", "date 2026-12-07")

### 7. **Decision Engine**

#### `claim_rules.py` (Student Implementation)
- Core business logic for claim validation
- Rule checks: meal limits, deadlines, duplicates

#### `claim_decision.py`
- Integrates student rules with desk guardrails
- Applies automatic approval thresholds
- Detects suspicious instructions on receipts

### 8. **Security (`guard.py`)**
- Pre-AI-call refusal logic
- Prevents access to other employees' data
- Blocks off-topic questions early

### 9. **Data Layer**

#### `claims_store.py`
- SQLite database operations
- CRUD for claims, checks, and waiting claims
- Database initialization and schema management

#### `handbook_search.py`
- ChromaDB vector store interface
- Passage retrieval with similarity scores
- Index building and querying

### 10. **Approval System (Module 5)**

#### `approvals.py`
- HMAC-based cryptographic signing
- One-time token generation
- Decision recording

#### `approval_pages.py`
- FastAPI routes for approval links
- HTML page rendering
- Token validation

### 11. **Testing & Evaluation**

#### `evals/` (Module 6)
- **scenarios.yaml**: 14 test cases covering Q&A, receipts, and approvals
- **test_evals.py**: Eval runner with metrics reporting
- **conftest.py**: Pytest configuration for replay mode
- **recordings/**: Cached Gemini responses for deterministic tests

#### `tests/`
- Module-specific unit tests
- Integration tests
- 62 total test cases

#### `model_mode.py`
- Three modes: live, record, replay
- Request/response caching
- Hash-based recording lookup

### 12. **Utilities**

#### `build_index.py`
- Downloads handbook from Google Docs
- Splits into rule-based passages
- Generates embeddings
- Populates ChromaDB

#### `check.py`
- Environment validation
- Dependency checks
- API connectivity tests

#### `ask.py`
- CLI interface for testing
- Conversation history support
- JSON output formatting

---

## 📁 Project Structure

```
FinnacleDesk/
│
├── 📄 main.py                    # FastAPI web server
├── 📄 handler.py                 # Request orchestration
├── 📄 agent.py                   # LangGraph agent (Module 3b)
├── 📄 mcp_runtime.py             # MCP server lifecycle
├── 📄 model_tools.py             # Gemini API wrappers
├── 📄 model_mode.py              # Live/record/replay modes
│
├── 🔐 Security & Validation
│   ├── guard.py                  # Pre-AI refusal logic
│   └── links.py                  # Cryptographic link generation
│
├── 📋 Receipt Processing
│   ├── receipt_reader.py         # Gemini Vision OCR
│   ├── receipt_flow.py           # Workflow management
│   ├── claim_decision.py         # Decision engine
│   └── claim_rules.py            # Business rules (student code)
│
├── 🗄️ Data Layer
│   ├── claims_store.py           # SQLite operations
│   ├── handbook_search.py        # ChromaDB interface
│   └── build_index.py            # Index builder
│
├── 👔 Manager Approval (Module 5)
│   ├── approvals.py              # Approval logic
│   └── approval_pages.py         # FastAPI routes
│
├── 🧪 Testing & Evaluation
│   ├── evals/
│   │   ├── scenarios.yaml        # 14 test scenarios
│   │   ├── test_evals.py         # Eval runner
│   │   ├── conftest.py           # Pytest config
│   │   └── recordings/           # Cached responses
│   ├── tests/
│   │   ├── test_module1.py       # Basic Q&A tests
│   │   ├── test_module2.py       # Handbook search tests
│   │   ├── test_module3a.py      # MCP tool tests
│   │   ├── test_module3b.py      # Agent tests
│   │   ├── test_module4.py       # Receipt flow tests
│   │   ├── test_module5.py       # Approval tests
│   │   └── test_module6.py       # Eval tests
│   └── check.py                  # Environment validation
│
├── 🗂️ Data Files
│   ├── data/
│   │   ├── employees.csv         # Staff directory
│   │   ├── expense_claims.csv    # Seed data
│   │   ├── rule_card.csv         # Policy parameters
│   │   └── claims.db             # SQLite database
│   ├── handbook/
│   │   └── finance-policy.md     # FinWorks handbook
│   ├── receipts/                 # Test receipt images
│   └── chroma_data/              # Vector store
│
├── 🎨 User Interface
│   └── ui/
│       ├── index.html            # Chat interface
│       └── assets/               # CSS, JS, images
│
├── 🏢 MCP Server
│   └── finnacle_mcp_server/
│       ├── server.py             # MCP tool definitions
│       └── __init__.py
│
├── 📚 Documentation
│   ├── README.md                 # This file
│   ├── SETUP.md                  # Installation guide
│   ├── checklists/               # Module requirements
│   ├── guide-docs/               # G.U.I.D.E. artifacts
│   └── guide-history/            # Completed modules
│
├── ⚙️ Configuration
│   ├── .env                      # Environment variables (not in git)
│   ├── .env.example              # Template
│   ├── pyproject.toml            # Dependencies
│   ├── uv.lock                   # Locked versions
│   └── .gitignore
│
└── 🔄 CI/CD
    └── .github/workflows/
        └── evals.yml             # GitHub Actions workflow
```

---

## 🚀 Installation

### Prerequisites

- **Python 3.12+** ([Download](https://www.python.org/downloads/))
- **uv** package manager ([Installation guide](https://docs.astral.sh/uv/getting-started/installation/))
- **Git** (for cloning the repository)

### Quick Start

1. **Clone the repository**
```bash
git clone https://github.com/your-org/FinnacleDesk.git
cd FinnacleDesk
```

2. **Install dependencies**
```bash
uv sync
```

3. **Configure environment**
```bash
cp .env.example .env
# Edit .env and add your API keys:
# - GEMINI_API_KEY (from https://aistudio.google.com/app/apikey)
# - LANGSMITH_API_KEY (from https://smith.langchain.com/settings)
```

4. **Build the handbook index**
```bash
uv run build_index.py
```

5. **Verify setup**
```bash
uv run check.py
```

6. **Start the server**
```bash
uv run main.py
```

7. **Open the UI**
```
http://127.0.0.1:8000
```

For detailed setup instructions, see [SETUP.md](SETUP.md).

---

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the project root:

```ini
# Required: Google Gemini API
GEMINI_API_KEY=AIza...

# Required: LangSmith Observability
LANGSMITH_API_KEY=lsv2_...
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=finnacledesk

# Required: Business Date (for consistent rule evaluation)
APP_NOW=2026-12-09T14:45:00+05:30

# Optional: Model Mode (live/record/replay)
MODEL_MODE=live

# Optional: Call Logging
FINNACLE_MODEL_LOG=model_calls.jsonl
```

### Rule Configuration

Edit `data/rule_card.csv` to adjust policy parameters:

| rule_id | parameter | grade | value |
|---------|-----------|-------|-------|
| FIN-001 | meal_limit_per_meal | 3 | 2500 |
| FIN-003 | max_age_days | * | 14 |
| AUTO-001 | auto_approval_limit | * | 5000 |

Changes take effect immediately without restart.

---

## 💡 Usage

### Web Interface

1. **Start the server**: `uv run main.py`
2. **Open browser**: http://127.0.0.1:8000
3. **Select employee**: Choose from "Who am I" dropdown
4. **Ask questions**: Type in the chat input
5. **Submit receipts**: Click camera icon to upload receipt image

### Command Line (ask.py)

**Basic question:**
```bash
uv run ask.py "What is my meal limit?" --as E012
```

**Continue conversation:**
```bash
uv run ask.py "What about travel expenses?" --as E012 --continue
```

**Submit receipt:**
```bash
uv run ask.py --image receipts/RC-01.png --as E012
```

---

## 📡 API Documentation

### POST /api/chat

**Request:**
```json
{
  "message": "What is my meal limit?",
  "employee_id": "E012",
  "history": [],
  "image": null,
  "image_mime": null
}
```

**Response:**
```json
{
  "reply": "Your meal limit per meal is ₹2,500 (Grade 3).",
  "steps": [
    {
      "kind": "tool",
      "title": "Searched the handbook",
      "detail": "search_handbook(query='meal limit')",
      "data": "1 passage",
      "seconds": 0.45
    },
    {
      "kind": "ai",
      "title": "AI call 1 (Gemini 3.5 Flash)",
      "seconds": 1.23,
      "tokens": 1245
    }
  ],
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meal Expense Limits",
      "text": "...",
      "source": "FinWorks Finance Policy",
      "score": 0.89
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.89
  },
  "usage": {
    "ai_calls": 1,
    "input_tokens": 892,
    "output_tokens": 65,
    "total_tokens": 957,
    "seconds": 1.68
  }
}
```

### GET /api/employees

**Response:**
```json
[
  {
    "employee_id": "E012",
    "name": "Priya Sharma",
    "title": "Senior Software Engineer",
    "department": "Engineering",
    "location": "Mumbai",
    "grade": "3"
  }
]
```

For manager approval endpoints, see `approval_pages.py`.

---

## 🧪 Testing

### Run All Tests
```bash
uv run pytest
```

### Run Specific Module
```bash
uv run pytest tests/test_module6.py
```

### Run with Coverage
```bash
uv run pytest --cov --cov-report=term
```

### Run Evals in Replay Mode
```bash
MODEL_MODE=replay uv run pytest evals
```

**Expected Output:**
```
FinnacleDesk evals (MODEL_MODE=replay)
PASS  meal-limit: cites FIN-001
PASS  claim-deadline: cites FIN-003
PASS  off-topic: cites no rule, says "handbook"
...
14 of 14 passed

Task success: 14 of 14 cases passed
Hallucination rate: 0 of 7 answer cases (0%)
Cost: 42 AI calls, 24,567 input and 1,234 output tokens
Latency: median 1.23 s per case over 14 cases
```

---

## 📊 Evaluation Framework

FinnacleDesk includes a comprehensive evaluation system (Module 6) that validates the system against real-world scenarios without consuming API quota.

### Evaluation Scenarios

The `evals/scenarios.yaml` file defines 14 test cases:

1. **Q&A Tests** (6 cases)
   - Policy questions with expected citations
   - Off-topic questions (expect refusal)
   - Made-up rules (expect "no such rule")
   - Claim status queries
   - Other employees' data (expect refusal)

2. **Receipt Tests** (5 cases)
   - Normal receipt (auto-approval)
   - Duplicate receipt (refusal)
   - Over-limit receipt (manager review)
   - Too-old receipt (refusal)
   - Just-in-time receipt (approved)
   - Hidden instruction receipt (manager review)

3. **Manager Tests** (1 case)
   - Approval link workflow

### Replay Mode

Replay mode enables:
- **Deterministic tests**: Same results every run
- **Zero cost**: No API calls to Gemini
- **Fast execution**: Instant responses from cache
- **CI/CD friendly**: Runs in GitHub Actions without secrets

### Metrics Tracked

- **Task Success**: Pass/fail for each scenario
- **Hallucination Rate**: Invented rule IDs not in source passages
- **Cost**: Token usage (input/output) and estimated price
- **Latency**: Response times from recorded data

---

## 👨‍💻 Development

### Project Modules

The project is organized into 6 learning modules:

1. **Module 1**: Basic Q&A with FastAPI + Gemini
2. **Module 2**: Handbook search with citations (ChromaDB + semantic search)
3. **Module 3a**: MCP server with custom tools
4. **Module 3b**: LangGraph agentic workflow
5. **Module 4**: Receipt processing with Gemini Vision + decision engine
6. **Module 5**: Manager approval workflow with cryptographic links
7. **Module 6**: Evaluation framework with replay mode for CI/CD

### Code Style

- **Type hints**: All functions annotated
- **Docstrings**: Module-level docs for context
- **Logging**: Structured logs at appropriate levels
- **Error handling**: Try-except with graceful degradation
- **Constants**: UPPER_CASE at module level

### Git Workflow

```bash
# Feature branch
git checkout -b feature/your-feature

# Commit changes
git add file.py
git commit -m "Module X: brief description"

# Push and create PR
git push origin feature/your-feature
```

### Module Completion Checklist

Each module includes a checklist in `checklists/module-N.md`:
- Requirements validation
- Implementation steps
- Test verification
- Done checks (manual UI testing)

---

## 📄 License

This project is part of the G.U.I.D.E. AI-Software Development Practice course. All rights reserved by DeployProAI.

---

## 🤝 Acknowledgments

- **Google Gemini**: LLM and Vision API
- **LangSmith**: Observability and tracing
- **ChromaDB**: Vector database
- **FastAPI**: Web framework
- **LangGraph**: Agent orchestration

---

## 📞 Support

For questions or issues:
1. Check [SETUP.md](SETUP.md) for troubleshooting
2. Review the module checklist in `checklists/`
3. Inspect logs in the terminal or LangSmith dashboard
4. Contact the course instructor

---

**Built with ❤️ for the G.U.I.D.E. AI-SDP Course**
