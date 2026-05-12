Run a RAG query against the knowledge base and return the LLM answer.

Run this shell command and show the full response:

```bash
curl -s -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is Claude and who made it?"}' | python3 -m json.tool
```

Show the `answer` field prominently, then the `sources` used for retrieval.
