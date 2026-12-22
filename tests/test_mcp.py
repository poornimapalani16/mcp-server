"""End-to-end tests: a real MCP client talks to the server over both transports."""
import asyncio
import os
import socket
import subprocess
import sys
import time
from contextlib import asynccontextmanager
from pathlib import Path

import httpx
import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.streamable_http import streamablehttp_client

ROOT = Path(__file__).parent.parent
SERVER = str(ROOT / "server.py")
SAMPLE = (ROOT / "samples" / "sample_paper.md").read_text(encoding="utf-8")
TOOLS = {"analyze_document", "generate_improvement_suggestions", "calculate_document_score"}
KEY = "test-only-key"


@pytest.fixture(scope="module")
def http_url():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    env = {**os.environ, "PORT": str(port), "HOST": "127.0.0.1", "MCP_API_KEY": KEY,
           "RENDER_EXTERNAL_HOSTNAME": "demo.onrender.com"}
    process = subprocess.Popen([sys.executable, SERVER, "--transport", "http"], env=env)
    base = f"http://127.0.0.1:{port}"
    try:
        for _ in range(100):
            try:
                httpx.get(base + "/health", trust_env=False)
                break
            except httpx.TransportError:
                time.sleep(0.2)
        yield base
    finally:
        process.terminate()
        process.wait(timeout=10)


@asynccontextmanager
async def session_for(transport, url=None):
    if transport == "stdio":
        context = stdio_client(StdioServerParameters(command=sys.executable, args=[SERVER]))
    else:
        context = streamablehttp_client(url + "/mcp", headers={"Authorization": f"Bearer {KEY}"})
    async with context as streams:
        async with ClientSession(streams[0], streams[1]) as session:
            await session.initialize()
            yield session


async def exercise(session):
    assert {t.name for t in (await session.list_tools()).tools} == TOOLS
    for name in TOOLS:
        result = await session.call_tool(name, {"text": SAMPLE})
        assert not result.isError and result.structuredContent["document_type"] == "research_paper"
    bad = [{"text": ""}, {"text": 123}, {}, {"text": "hi", "document_type": "thesis"}]
    for name in TOOLS:
        for arguments in bad:
            assert (await session.call_tool(name, arguments)).isError, (name, arguments)
    resource = await session.read_resource("rubric://essay")
    assert "Conclusion" in resource.contents[0].text
    assert [p.name for p in (await session.list_prompts()).prompts] == ["review_document"]


@pytest.mark.parametrize("transport", ["stdio", "http"])
def test_protocol(transport, request):
    url = request.getfixturevalue("http_url") if transport == "http" else None

    async def run():
        async with session_for(transport, url) as session:
            await exercise(session)

    asyncio.run(run())


def test_health_and_security(http_url):
    ping = {"jsonrpc": "2.0", "id": 1, "method": "ping"}
    headers = {"Accept": "application/json, text/event-stream", "Authorization": f"Bearer {KEY}"}
    with httpx.Client(base_url=http_url, trust_env=False) as client:
        assert client.get("/health").json() == {"status": "ok"}
        assert client.post("/mcp", json=ping).status_code == 401
        assert client.post("/mcp", json=ping, headers={**headers, "Authorization": "Bearer no"}).status_code == 401
        assert client.post("/mcp", json=ping, headers=headers).status_code == 200
        assert client.post("/mcp", json=ping, headers={**headers, "Host": "demo.onrender.com"}).status_code == 200
        assert client.post("/mcp", json=ping, headers={**headers, "Host": "evil.example"}).status_code == 421
