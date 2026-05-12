Show token usage and cost summary from the database.

Run this shell command:

```bash
curl -s http://localhost:8000/health | python3 -m json.tool
```

Then query the token_usage table via the postgres MCP server:

```sql
SELECT 
  COUNT(*) as total_calls,
  SUM(tokens_in) as total_input_tokens,
  SUM(tokens_out) as total_output_tokens,
  ROUND(SUM(cost_usd)::numeric, 6) as total_cost_usd
FROM token_usage;
```

Display results as a clean summary table.
