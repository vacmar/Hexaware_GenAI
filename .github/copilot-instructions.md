Never access `.env`; use `.env.example` only.

## Project coding style (`lc-qb-agent`)

Follow the existing architecture and naming used in this repository.

### 1) Layered structure and responsibilities

- Keep request validation in `app/routes/*` using Pydantic request models.
- Keep orchestration/business logic in `app/services/*` classes.
- Keep agent orchestration in `app/agent/*` (`build_*_agent`, `run_*_agent`).
- Keep pure tool logic in `app/tools/*` with focused single-purpose functions.
- Keep DB persistence in `app/db/repository.py` (insert/update/query only).

### 2) API and route conventions

- Use `APIRouter()` per route module.
- Use async route handlers (`async def`).
- Keep route handlers thin: validate request model, call service, return result.
- Maintain versioned prefixes via `app/main.py` (`/api/v1/...`).

### 3) Python style conventions

- Use Python 3.11+ typing (`Literal`, `Optional`, `list[dict]`, etc.).
- Use Pydantic `BaseModel` for request/response schemas.
- Keep function and variable names in `snake_case`; classes in `PascalCase`.
- Prefer explicit imports from local modules (avoid wildcard imports).
- Keep changes minimal and consistent with existing file style.

### 4) Agent and tool conventions

- Default model is `gpt-4o-mini` unless a file explicitly requires otherwise.
- Use structured outputs with Pydantic models for tool/agent outputs.
- Build prompts from templates in `app/agent/prompts.py`.
- Enforce deterministic constraints (e.g., middleware/tool limits) when already used.

### 5) Database conventions

- Use SQLAlchemy session from `SessionLocal`.
- Persist generated question payloads via repository functions.
- Store normalized dictionaries from model outputs before DB insert.

### 6) Logging and error handling (match current repo style)

- Use clear runtime traces that identify layer context (ROUTES / SERVICE / AGENT / TOOL / REPOSITORY).
- Keep exception handling simple and local to the layer where it occurs.

### 7) Scope guardrails

- Do not add extra frameworks, folders, or abstractions unless requested.
- Do not rewrite existing architecture patterns.
- Keep endpoint contracts and response keys backward-compatible unless explicitly asked to change.

### 8) Reference-first implementation

When implementing or modifying evaluation flows, align with documents under `reference/`, especially:

- `reference/rest-api-architecture.md`
- `reference/ARCHITECTURE_DIAGRAM.md`
- `reference/EVALUATION_AGENT_IMPLEMENTATION.md`
- `reference/EVALUATION_AGENT_API.md`

Treat existing source code behavior as the final source of truth when docs and code differ.
