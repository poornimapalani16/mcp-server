# Academic Document Review MCP Server

A Python MCP server that checks academic documents for missing sections, suggests improvements and scores completeness from 0 to 100.

**Live server:** https://academic-review-mcp.onrender.com
**Health check:** https://academic-review-mcp.onrender.com/health
**MCP endpoint:** `https://academic-review-mcp.onrender.com/mcp` (requires an API key)

> The free Render instance sleeps when idle, so the first request can take 50 seconds or more.

The analysis is **rule-based**. The server does not use AI or machine learning.

## Features

| Tool | What it does |
|---|---|
| `analyze_document` | Finds present, missing and thin sections; counts words and citations |
| `generate_improvement_suggestions` | Lists fixes by priority |
| `calculate_document_score` | Scores sections (70), length (20) and citations (10) |

Supported document types: `research_paper` (default), `project_report` and `essay`.
Also provided: the `rubric://{document_type}` resource and the `review_document` prompt.

## Tech stack
Python, MCP Python SDK 1.30.0 (FastMCP), JSON-RPC 2.0, STDIO and Streamable HTTP, pytest, MCP Inspector, Render.

## Architecture
```mermaid
flowchart LR
    H[MCP Host] --> C[MCP Client]
    C -- STDIO --> S[FastMCP server]
    C -- Streamable HTTP --> A[Auth and Host checks] --> S
    S --> R[Rules engine]
```

## Run locally (Windows CMD)
```bat
git clone https://github.com/poornimapalani16/mcp-server.git
cd mcp-server
python -m venv .venv
.venv\Scripts\activate.bat
pip install -r requirements-dev.txt
pytest -v
python server.py
```
`python server.py` waits silently for an MCP client. Press Ctrl+C to stop.

## Test with MCP Inspector
Local:
```bat
python scripts\inspector_check.py
```
Live server (replace `YOUR_KEY`; never commit the real key):
```bat
python scripts\inspector_check.py https://academic-review-mcp.onrender.com/mcp YOUR_KEY
```

## Example input
```json
{"text": "Abstract: This study tests spaced revision [1].", "document_type": "essay"}
```

## Limitations
- Recognises English section headings only.
- Does not judge accuracy, writing quality, originality or plagiarism.
- Padding a document with extra text can raise its score.
- Accepts text only; extract PDF or Word content first.

## Documentation
- [MCP fundamentals](docs/MCP_FUNDAMENTALS.md)
- [Windows setup](docs/WINDOWS_SETUP.md)
- [Inspector testing](docs/INSPECTOR_TESTING.md)
- [Render deployment](docs/RENDER_DEPLOYMENT.md)
- [GitHub submission](docs/GITHUB_SUBMISSION.md)
- [Testing report](docs/TESTING_REPORT.md)
- [Viva questions](docs/VIVA.md)
- [Demo script](docs/DEMO_SCRIPT.md)
- [Screenshots](screenshots/)

## References
- [Model Context Protocol](https://modelcontextprotocol.io)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [MCP Inspector](https://github.com/modelcontextprotocol/inspector)
- [Render Blueprint reference](https://render.com/docs/blueprint-spec)