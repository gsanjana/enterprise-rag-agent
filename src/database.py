import os
import asyncpg
from dotenv import load_dotenv

load_dotenv()

_pool: asyncpg.Pool | None = None

SCHEMA = """
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS documents (
    id SERIAL PRIMARY KEY,
    text TEXT NOT NULL,
    source TEXT NOT NULL,
    embedding vector(384),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS token_usage (
    id SERIAL PRIMARY KEY,
    tokens_in INTEGER NOT NULL,
    tokens_out INTEGER NOT NULL,
    cost_usd FLOAT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS docs_embedding_idx
    ON documents USING ivfflat (embedding vector_cosine_ops) WITH (lists = 10);
"""

# claude-haiku-4-5 pricing per token (as of 2024)
COST_PER_INPUT_TOKEN = 0.00000025
COST_PER_OUTPUT_TOKEN = 0.00000125


async def get_pool() -> asyncpg.Pool:
    global _pool
    if _pool is None:
        _pool = await asyncpg.create_pool(
            os.getenv("DATABASE_URL", "postgresql://raguser:ragpass@localhost:5432/ragdb"),
            min_size=2,
            max_size=10,
        )
        async with _pool.acquire() as conn:
            await conn.execute(SCHEMA)
    return _pool


async def close_pool():
    global _pool
    if _pool:
        await _pool.close()
        _pool = None


async def log_token_usage(pool: asyncpg.Pool, tokens_in: int, tokens_out: int):
    cost = tokens_in * COST_PER_INPUT_TOKEN + tokens_out * COST_PER_OUTPUT_TOKEN
    await pool.execute(
        "INSERT INTO token_usage (tokens_in, tokens_out, cost_usd) VALUES ($1, $2, $3)",
        tokens_in,
        tokens_out,
        cost,
    )
