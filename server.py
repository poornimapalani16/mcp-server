"""Academic Document Review MCP server (STDIO and Streamable HTTP)."""
import argparse
import hmac
import os
from typing import Annotated

import uvicorn
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from pydantic import Field
from starlette.requests import Request
from starlette.responses import JSONResponse

import analyzer
from analyzer import Analysis, DocumentType, Score, Suggestions

Text = Annotated[str, Field(strict=True, description="Full plain-text or Markdown document.")]
Kind = Annotated[DocumentType, Field(description="Which rubric to apply.")]


def allowed_hosts() -> list[str]:
    """Host headers accepted over HTTP (protects against DNS rebinding)."""
    hosts = ["localhost", "localhost:*", "127.0.0.1", "127.0.0.1:*"]
    extra = [os.getenv("RENDER_EXTERNAL_HOSTNAME", ""), *os.getenv("ALLOWED_HOSTS", "").split(",")]
    for host in filter(None, (h.strip() for h in extra)):
        hosts += [host, f"{host}:*"]
    return hosts


mcp = FastMCP(
    "academic-document-review",
    instructions="Rule-based checks of academic documents. Does not use AI.",
    stateless_http=True,
    json_response=True,
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=allowed_hosts(),
        allowed_origins=[o.strip() for o in os.getenv("ALLOWED_ORIGINS", "").split(",") if o.strip()]
        + ["http://localhost:*", "http://127.0.0.1:*"],
    ),
)


@mcp.tool()
def analyze_document(text: Text, document_type: Kind = "research_paper") -> Analysis:
    """Detect required, missing and thin sections, word count and citations."""
    return analyzer.analyze(text, document_type)


@mcp.tool()
def generate_improvement_suggestions(text: Text, document_type: Kind = "research_paper") -> Suggestions:
    """Give prioritised, rule-based suggestions for improving an academic document."""
    return analyzer.suggest(text, document_type)


@mcp.tool()
def calculate_document_score(text: Text, document_type: Kind = "research_paper") -> Score:
    """Score completeness from 0 to 100 (sections 70, length 20, citations 10)."""
    return analyzer.score(text, document_type)


@mcp.resource("rubric://{document_type}")
def rubric(document_type: str) -> str:
    """Required sections and target length for a document type."""
    if document_type not in analyzer.RUBRICS:
        raise ValueError("Unknown document type.")
    sections, target = analyzer.RUBRICS[document_type]
    return f"Sections: {', '.join(sections)}\nTarget words: {target}"


@mcp.prompt()
def review_document(document_type: str = "research_paper") -> str:
    """Reusable instruction for a full review."""
    return (f"Review my {document_type}. Call analyze_document, calculate_document_score "
            "and generate_improvement_suggestions, then summarise the results.")


@mcp.custom_route("/health", methods=["GET"])
async def health(_: Request) -> JSONResponse:
    return JSONResponse({"status": "ok"})


class BearerAuth:
    """Require 'Authorization: Bearer <key>' on every path except /health."""

    def __init__(self, app, key: str):
        self.app, self.expected = app, f"Bearer {key}".encode()

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http" and scope["path"] != "/health":
            given = dict(scope["headers"]).get(b"authorization", b"")
            if not hmac.compare_digest(given, self.expected):
                response = JSONResponse({"error": "unauthorized"}, status_code=401)
                return await response(scope, receive, send)
        await self.app(scope, receive, send)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--transport", choices=["stdio", "http"],
                        default=os.getenv("MCP_TRANSPORT", "stdio"))
    args = parser.parse_args()
    if args.transport == "stdio":
        mcp.run()   # stdout carries JSON-RPC only; never print() here
        return
    app = mcp.streamable_http_app()
    if key := os.getenv("MCP_API_KEY"):
        app = BearerAuth(app, key)
    uvicorn.run(app, host=os.getenv("HOST", "0.0.0.0"), port=int(os.getenv("PORT", "8000")))


if __name__ == "__main__":
    main()
