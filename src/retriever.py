import asyncpg
from src.embeddings import embed


async def retrieve(pool: asyncpg.Pool, question: str, top_k: int = 3) -> list[dict]:
    vector = embed(question)
    vec_str = "[" + ",".join(str(v) for v in vector) + "]"

    rows = await pool.fetch(
        """
        SELECT text, source, 1 - (embedding <=> $1::vector) AS score
        FROM documents
        ORDER BY embedding <=> $1::vector
        LIMIT $2
        """,
        vec_str,
        top_k,
    )
    return [{"text": r["text"], "source": r["source"], "score": round(r["score"], 4)} for r in rows]
