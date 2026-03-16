# Exxora — AI Performance Marketing Platform

### Environment

- **Nix flakes**: used for local development. this scopes all dependencies, credentials to the project. refer flake.nix

## Project Overview

Exxora is a multimodal AI-powered performance marketing application built for the **Gemini Live Agent Hackathon (Creative Storyteller category)**. It uses five specialized AI agents orchestrated via Google ADK to take a user from website URL to a complete marketing campaign.

**Pipeline**: URL Input → Brand DNA → Market Research → Campaign Kit (Creative Storyteller) → Campaign Launch → Campaign Monitor

## How to Track Progress

```bash
# View all tasks and their status
git log --oneline --all

# View work on a specific phase
git log --oneline --grep="PHASE-1"
git log --oneline --grep="PHASE-2"

# Browse the plan
cat plan.md

# Check what's changed since last milestone
git diff HEAD~5..HEAD --stat
```

Every subtask in `plan.md` corresponds to a git commit. Use `git log` to track what's been completed.

---

## Code Style Rules

### Python (Backend)

- **Python version**: 3.12+
- **Formatter**: `ruff format` (line length 88)
- **Linter**: `ruff check` with default rules
- **Type hints**: Required on all function signatures. Use `from __future__ import annotations` at top of every file.
- **Imports**: Group as stdlib → third-party → local. One blank line between groups. Use absolute imports.
- **Naming**:
  - `snake_case` for functions, variables, modules
  - `PascalCase` for classes and Pydantic models
  - `UPPER_SNAKE_CASE` for constants
  - Agent names: `brand_dna_agent`, `market_research_agent`, etc.
- **Docstrings**: Google-style docstrings on all public functions and classes. Keep them concise.
- **Async**: Prefer `async def` for I/O-bound operations (crawling, API calls, file storage). Use `def` for pure computation.
- **Error handling**: Let exceptions propagate unless you can meaningfully handle them. Never silently swallow errors.
- **Pydantic**: Use Pydantic v2 models for all structured data (agent inputs/outputs, API request/response schemas).
- **No print statements**: Use `logging` module with structured context.

### TypeScript/React (Frontend)

- **Node version**: 22 LTS
- **Framework**: Next.js 16 with App Router
- **Language**: TypeScript strict mode (`"strict": true`)
- **Styling**: Tailwind CSS v4. No CSS modules, no styled-components.
- **Components**: Functional components only. No class components.
- **Naming**:
  - `PascalCase` for components and types
  - `camelCase` for functions, variables, hooks
  - `kebab-case` for file names (`url-input-form.tsx`)
- **Imports**: Use `@/` path alias for project imports.
- **State**: Use React hooks (`useState`, `useReducer`). No external state libraries unless justified.
- **Data fetching**: Use `fetch` with Next.js caching or React `use()`. No axios.
- **No `any`**: Use proper types. If truly unknown, use `unknown` and narrow.

### General

- **No dead code**: Delete unused imports, variables, functions. Don't comment them out.
- **No TODO comments in committed code**: Track TODOs in `plan.md` or git issues.
- **Env vars**: Never hardcode secrets. Use `.env` files (not committed) and reference via `os.environ` / `process.env`.
- **File length**: If a file exceeds 300 lines, consider splitting it.

---

## Repository Etiquette

### Git Workflow

- **Branch naming**: `phase-{n}/{task-description}` (e.g., `phase-1/scaffold-backend`)
- **Commit messages**: `PHASE-{n}: {subtask description}` (e.g., `PHASE-1: implement brand DNA agent with crawl4ai tools`)
- **One subtask = one commit**: Each subtask in `plan.md` maps to exactly one commit.
- **No force pushes** on `main`.
- **Commits must pass**: Code must be syntactically valid and not break existing functionality.
- **Commit messages**: just use message inside "". no cat << or any other linux command

### File Organization

```
exxora/
├── backend/                    # Python: FastAPI + ADK agents
│   ├── exxora_agents/          # ADK agent definitions (one folder per agent)
│   │   ├── agent.py            # Root SequentialAgent
│   │   ├── brand_dna/
│   │   ├── market_research/
│   │   ├── campaign_kit/       # Creative Storyteller (primary focus)
│   │   ├── campaign_launch/
│   │   ├── campaign_monitor/
│   │   └── shared/             # Shared models, config, storage utils
│   ├── api/                    # Custom FastAPI routes
│   ├── main.py                 # Entry point
│   └── requirements.txt
├── frontend/                   # Next.js 16 + Tailwind CSS v4
│   ├── app/                    # App Router pages
│   ├── components/             # Reusable React components
│   └── lib/                    # API client, types, utilities
├── CLAUDE.md                   # This file
├── plan.md                     # Implementation plan with tasks
├── docker-compose.yml
└── .gitignore
```

### Adding New Agents

1. Create a new folder under `backend/exxora_agents/{agent_name}/`
2. Add `__init__.py`, `agent.py`, and `tools.py`
3. Define the agent as an `LlmAgent` with appropriate model, instruction, tools, and `output_key`
4. Register it in the root `SequentialAgent` in `backend/exxora_agents/agent.py`
5. Use `{previous_output_key}` placeholder syntax in instructions to read previous agent outputs

### Adding New Tools

1. Define tools as plain Python functions (sync or async) in the agent's `tools.py`
2. Use typed parameters and return `dict` — the LLM reads the function signature and docstring
3. For tools that save files/images, accept `tool_context: ToolContext` as first parameter
4. Register the tool in the agent's `tools=[]` list

---

## Architectural Decisions

### ADR-1: SequentialAgent over LlmAgent Coordinator

The 5-agent pipeline runs in a fixed order. Using `SequentialAgent` avoids wasting LLM tokens on routing decisions and eliminates routing errors. The pipeline order is always: Brand DNA → Market Research → Campaign Kit → Launch → Monitor.

### ADR-2: ADK Session State for Inter-Agent Communication

Agents pass data via `output_key` stored in shared session state. Each agent reads from previous agents' keys using `{key_name}` placeholder syntax in instructions. This is the ADK-native pattern — no custom pub/sub or message queues needed.

### ADR-3: Firestore over PostgreSQL

Firestore requires no schema migrations, scales automatically, and has a generous free tier. For the hackathon timeline, speed of development outweighs relational query power. Can migrate to PostgreSQL later.

### ADR-4: Mock-First Ad Platform Integration

All ad platform tools (Google Ads, Meta, LinkedIn, X) are built with correct API schemas but return simulated responses behind a `EXXORA_MOCK_ADS=true` toggle. This avoids blocking on platform approval processes that take days/weeks.

### ADR-5: Gemini Flash with Interleaved Output for Campaign Kit

Agent 3 uses `gemini-2.5-flash-image` with `response_modalities=["TEXT", "IMAGE"]` to generate text and images in a single call. This is the Creative Storyteller hackathon differentiator.

### ADR-6: Veo Video Generation as Optional Enhancement

Veo has 11s-6min latency per video. We generate at most 1-2 videos and treat video as a non-blocking enhancement. If video gen is too slow during demo, show pre-generated content.

### ADR-7: GCS Artifacts for Binary Assets

All generated images and videos are stored via ADK's artifact system backed by GCS. The frontend retrieves them via signed URLs. No binary blobs in the database.

---

## Key Package Versions

| Package | Version | Purpose |
|---------|---------|---------|
| google-adk | 1.26.0 | Agent orchestration framework |
| google-genai | 1.56.0 | Gemini API SDK |
| crawl4ai | 0.8.0 | Web crawling and content extraction |
| fastapi | 0.135.1 | HTTP API framework |
| uvicorn | 0.34.0+ | ASGI server |
| pydantic | 2.10+ | Data validation |
| next | 16.1.0 | React framework |
| tailwindcss | 4.2.1 | CSS utility framework |
| typescript | 5.7+ | Type-safe JavaScript |

---

## Environment Variables

```bash
# Required
GOOGLE_API_KEY=           # Gemini API key from ai.google.dev
GOOGLE_CLOUD_PROJECT=     # GCP project ID

# Optional (for production)
GCS_BUCKET=exxora-assets  # GCS bucket for generated assets
EXXORA_MOCK_ADS=true      # Set to false to use real ad platform APIs
FIRESTORE_DATABASE=       # Firestore database ID (default: "(default)")

# Ad Platform APIs (when EXXORA_MOCK_ADS=false)
META_ACCESS_TOKEN=
GOOGLE_ADS_DEVELOPER_TOKEN=
LINKEDIN_ACCESS_TOKEN=
X_BEARER_TOKEN=
```

---

## Running the Project

```bash
# Backend (development)
cd backend
pip install -r requirements.txt
crawl4ai-setup  # Install Playwright browsers
adk web --port 8000  # ADK dev UI at http://localhost:8000

# Frontend (development)
cd frontend
npm install
npm run dev  # Next.js at http://localhost:3000

# Full stack (Docker)
docker-compose up --build
```
