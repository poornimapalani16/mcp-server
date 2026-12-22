# Testing Report

Date: 22 December 2026. Environment: Linux (Ubuntu 24), mcp 1.30.0, pytest 9.2.0, MCP Inspector 2.20.0 (CLI), Node 22.24.0.

| Check | Result |
|---|---|
| pytest, Python 3.12.3 | 28 passed, 1 warning |
| pytest, Python 3.11.18 | 28 passed, 1 warning |
| Inspector CLI over STDIO | 7/7 passed |
| Inspector CLI over local HTTP with key | 7/7 passed |

The warning: the test client function `streamablehttp_client` is deprecated in favour of `streamable_http_client`. It does not affect the server.

## Coverage of pytest
- Valid complete documents (all three types) and the sample paper.
- Missing, thin and empty sections; heading styles; code blocks; subsections.
- Empty, whitespace, punctuation-only, short, oversized and wrong-type input.
- Real MCP client over STDIO and HTTP: discovery, all tools, invalid arguments to every tool, resource, prompt.
- HTTP: health check, missing and wrong key (401), allowed and disallowed Host (200, 421).

Raw Inspector output: [STDIO](inspector_output_stdio.txt), [HTTP](inspector_output_http.txt).

## Not tested
Windows, the Inspector web interface, Render deployment, GitHub push, load, and accuracy against real graded papers. No screenshots were taken.
