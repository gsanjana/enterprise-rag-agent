# Enterprise RAG AI Agent

Production-grade GenAI platform with FastAPI, PostgreSQL + pgvector, and Claude.

## Stack
- **API**: FastAPI + uvicorn
- **DB**: PostgreSQL 16 + pgvector (via Docker)
- **Embeddings**: sentence-transformers `all-MiniLM-L6-v2` (384-dim, local)
- **LLM**: Claude claude-haiku-4-5 via Anthropic SDK
- **Lint**: ruff (auto-runs via hook on every file save)

## Quick Start
```bash
docker-compose up -d          # start PostgreSQL + pgvector
pip install -r requirements.txt
cp .env.example .env          # add ANTHROPIC_API_KEY
uvicorn src.main:app --reload
```

## Endpoints
| Method | Path | Description |
|--------|------|-------------|
| POST | `/ingest` | Embed + store a document chunk |
| POST | `/query` | RAG query → Claude answer |
| GET | `/health` | DB status + record count |

## Claude Code Features

### MCP
`@modelcontextprotocol/server-postgres` is wired up — query the live DB directly from any Claude Code conversation:
```
mcp: postgres → query ragdb
```

### Custom Commands
- `/ingest` — ingest a sample document via the API
- `/query` — run a RAG query via the API
- `/stats` — print token usage + cost summary from DB

### Hooks
`PostToolUse` on Edit/Write → `ruff check --fix` runs automatically after every code change.

### GitHub Actions
CI on every push: lint → smoke tests.

## Token Tracking
Every Claude API call is logged to `token_usage` table with `tokens_in`, `tokens_out`, `cost_usd`.
Query live: `SELECT * FROM token_usage ORDER BY created_at DESC LIMIT 10;`
