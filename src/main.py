from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from src.database import get_pool, close_pool
from src.embeddings import embed
from src.agent import rag_query


@asynccontextmanager
async def lifespan(app: FastAPI):
    await get_pool()
    yield
    await close_pool()


app = FastAPI(title="Enterprise RAG Agent", lifespan=lifespan)


class IngestRequest(BaseModel):
    text: str
    source: str = "unknown"


class QueryRequest(BaseModel):
    question: str


@app.post("/ingest")
async def ingest(req: IngestRequest):
    pool = await get_pool()
    vector = embed(req.text)
    vec_str = "[" + ",".join(str(v) for v in vector) + "]"
    row = await pool.fetchrow(
        "INSERT INTO documents (text, source, embedding) VALUES ($1, $2, $3::vector) RETURNING id, created_at",
        req.text,
        req.source,
        vec_str,
    )
    return {"id": row["id"], "source": req.source, "created_at": str(row["created_at"])}


@app.post("/query")
async def query(req: QueryRequest):
    pool = await get_pool()
    count = await pool.fetchval("SELECT COUNT(*) FROM documents")
    if count == 0:
        raise HTTPException(status_code=400, detail="No documents ingested yet. Call /ingest first.")
    return await rag_query(pool, req.question)


@app.get("/health")
async def health():
    pool = await get_pool()
    count = await pool.fetchval("SELECT COUNT(*) FROM documents")
    total_calls = await pool.fetchval("SELECT COUNT(*) FROM token_usage")
    total_cost = await pool.fetchval("SELECT COALESCE(SUM(cost_usd), 0) FROM token_usage")
    return {
        "status": "ok",
        "documents": count,
        "llm_calls": total_calls,
        "total_cost_usd": round(float(total_cost), 6),
    }
