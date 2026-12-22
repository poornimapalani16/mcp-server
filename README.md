# Academic Document Review MCP Server

A Python MCP server that checks academic documents for required sections, suggests improvements and calculates a completeness score.

**It does not use AI or machine learning.** All analysis is rule-based. The assignment title says "AI-Powered": an AI application (the MCP host) can call these tools, but the tools themselves are deterministic rules.

## Architecture
```mermaid
flowchart LR
    U[User] --> H[MCP Host<br/>AI app or Inspector]
    H --> C[MCP Client]
    C -- "JSON-RPC 2.0: STDIO" --> S
    C -- "JSON-RPC 2.0: Streamable HTTP /mcp" --> A[Auth and Host checks] --> S[FastMCP server<br/>server.py]
    S --> T[3 tools, 1 resource, 1 prompt] --> R[Rules engine<br/>analyzer.py]
```

## Tools
All take `text` (required, up to 100,000 characters) and `document_type` (`research_paper` default, `project_report`, `essay`).

| Tool | Returns |
|---|---|
| `analyze_document` | word count, sections, missing and thin sections, citation and reference counts |
| `generate_improvement_suggestions` | prioritised suggestions (high, medium, low) |
| `calculate_document_score` | score 0-100, rating and breakdown |

Also: resource `rubric://{document_type}` and prompt `review_document`.

## Example
Arguments:
```json
{"text": "Abstract: This study tests spaced revision [1].", "document_type": "essay"}
```
Run it in the Inspector to see the structured result. Invalid input returns a result with `isError: true` and a message.

## Rules
- A heading is a Markdown (`#`), numbered, bold or plain line matching a known name, or `Name: text`.
- Very short document: under 150 words. Thin section: under 30 words (References excluded).
- Score: sections 70 (thin counts half; References without entries counts half), length 20 (target 1500 words, essay 600), in-text citations 5, reference entries 5.
- Rating: 85+ Excellent, 70+ Good, 50+ Needs improvement, else Incomplete.

## Limitations
- English headings only; unusual headings are reported as missing.
- No judgement of correctness, writing quality, originality or plagiarism. Padding text can raise the score.
- Citation detection covers `[1]` and `(Author, 2024)` styles. Citations are not matched to references.
- A subheading that is itself a known name (such as "Analysis") starts a new section.
- Text input only. Extract PDF or Word text first.
- The rubrics are this project's own choices, not an academic standard.

## Quick start (Windows CMD)
```bat
py -3.12 -m venv .venv
.venv\Scripts\activate.bat
pip install -r requirements-dev.txt
pytest
python server.py
```
`python server.py` waits silently for an MCP client on STDIO. Press Ctrl+C to stop.

## Guides
- [MCP fundamentals](docs/MCP_FUNDAMENTALS.md)
- [Windows setup and troubleshooting](docs/WINDOWS_SETUP.md)
- [Inspector testing](docs/INSPECTOR_TESTING.md)
- [Render deployment](docs/RENDER_DEPLOYMENT.md)
- [GitHub submission](docs/GITHUB_SUBMISSION.md)
- [Testing report](docs/TESTING_REPORT.md)
- [Viva questions](docs/VIVA.md)
- [Demo script](docs/DEMO_SCRIPT.md)

## Why SDK 1.30.0
SDK 2.x is the newest stable line (2.4.0 when checked on 22 December 2026) but renames `FastMCP` to `MCPServer`. This project needs FastMCP, so it pins 1.30.0 from the 1.x maintenance line. Do not upgrade to 2.x without changing the code. SDK 1.x does not implement the 2026-07-28 protocol revision.

## References
- https://modelcontextprotocol.io
- https://github.com/modelcontextprotocol/python-sdk
- https://github.com/modelcontextprotocol/inspector
- https://www.jsonrpc.org/specification
- https://render.com/docs/blueprint-spec
- https://render.com/docs/python-version
- https://render.com/docs/health-checks
