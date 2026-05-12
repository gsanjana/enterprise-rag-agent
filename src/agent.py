import os
import anthropic
import asyncpg
from src.retriever import retrieve
from src.database import log_token_usage

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

SYSTEM_PROMPT = (
    "You are a helpful assistant. Answer the user's question using ONLY the provided context. "
    "If the context doesn't contain the answer, say so honestly. Be concise."
)


async def rag_query(pool: asyncpg.Pool, question: str) -> dict:
    chunks = await retrieve(pool, question)

    context = "\n\n".join(
        f"[{i+1}] (source: {c['source']}, score: {c['score']})\n{c['text']}"
        for i, c in enumerate(chunks)
    )

    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=512,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": f"Context:\n{context}\n\nQuestion: {question}",
            }
        ],
    )

    await log_token_usage(
        pool,
        tokens_in=response.usage.input_tokens,
        tokens_out=response.usage.output_tokens,
    )

    return {
        "answer": response.content[0].text,
        "sources": [{"source": c["source"], "score": c["score"]} for c in chunks],
        "tokens": {
            "input": response.usage.input_tokens,
            "output": response.usage.output_tokens,
        },
    }
