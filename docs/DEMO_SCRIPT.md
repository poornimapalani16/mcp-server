# Two-Minute Demonstration

Before recording: activate `.venv`, open the Inspector connected to the server, and have the sample paper copied.

| Time | Show | Say |
|---|---|---|
| 0:00 | README diagram | "This is an MCP server that reviews academic documents. It is rule-based, not AI. A host connects through a client using JSON-RPC, over STDIO locally or Streamable HTTP remotely." |
| 0:20 | Tool list | "The client discovers three tools and their schemas automatically." |
| 0:35 | `analyze_document` | "For this fictional paper it finds that Literature Review and Discussion are missing." |
| 0:55 | `generate_improvement_suggestions` | "Each gap becomes a prioritised suggestion." |
| 1:15 | `calculate_document_score` | "The score weighs sections seventy, length twenty and citations ten." |
| 1:30 | Empty text | "Invalid input returns a clear error instead of crashing." |
| 1:40 | `pytest` | "Twenty-eight automated tests cover the rules and both transports." |
| 1:50 | `render.yaml` (and `/health` if deployed) | "It is configured for Render with a health check and a generated key. Its limit: it checks structure, not quality." |
