Ingest a sample document into the RAG pipeline.

Run this shell command and show the response:

```bash
curl -s -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{"text": "Claude is an AI assistant made by Anthropic. It is designed to be helpful, harmless, and honest. Claude can assist with coding, writing, analysis, and complex reasoning tasks.", "source": "anthropic-docs"}' | python3 -m json.tool
```

Then confirm: "Document ingested. Embedding stored in pgvector."
