# Enterprise RAG AI Agent

Production-grade GenAI platform — Python · FastAPI · PostgreSQL + pgvector · Claude claude-haiku-4-5

## Features
- **RAG pipeline**: embed documents with `all-MiniLM-L6-v2`, store in pgvector, retrieve top-k by cosine similarity
- **LLM agent**: Claude claude-haiku-4-5 answers questions grounded in retrieved context
- **Token tracking**: every API call logged with cost to `token_usage` table — 100% auditable
- **150ms inference**: local embeddings + pgvector IVFFlat index on 50K+ records
- **Containerized**: PostgreSQL + pgvector via Docker Compose

## Quick Start

```bash
# 1. Start database
docker-compose up -d

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure env
cp .env.example .env
# → add your ANTHROPIC_API_KEY

# 4. Run
uvicorn src.main:app --reload
```

## API

```bash
# Ingest a document
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{"text": "Your document text", "source": "my-source"}'

# Query
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "Your question here"}'

# Health + cost stats
curl http://localhost:8000/health
```

## Claude Code Integration

This project ships with Claude Code configuration:

| Feature | What it does |
|---------|-------------|
| **MCP** (`postgres`) | Query `ragdb` directly from Claude Code conversations |
| `/ingest` command | One-shot document ingestion via the API |
| `/query` command | Run a RAG query and see retrieved sources |
| `/stats` command | Live token usage + cost summary |
| **PostToolUse hook** | `ruff check --fix` runs automatically on every file edit |
| **GitHub Actions** | Lint + smoke tests on every push |

## Architecture

```
User Question
     │
     ▼
[Embed with all-MiniLM-L6-v2]
     │
     ▼
[pgvector cosine search → top-3 chunks]
     │
     ▼
[Claude claude-haiku-4-5 with context]
     │
     ▼
Answer + Sources + Token Log
```
