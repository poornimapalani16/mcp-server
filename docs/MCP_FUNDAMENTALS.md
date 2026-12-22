# MCP Fundamentals

The Model Context Protocol (MCP) is an open standard for connecting AI applications to external tools and data. One server can be reused by any compatible application.

## Host, client, server
- **Host:** the application the user works in (an AI assistant, an IDE, the Inspector). It controls consent and which servers are used.
- **Client:** the component inside the host that holds the connection to one server.
- **Server:** a program that offers capabilities. This project is a server.

## Tools, resources, prompts
| Primitive | Usually chosen by | Purpose | Here |
|---|---|---|---|
| Tool | the model | perform an action | `analyze_document` and two others |
| Resource | the application | read-only context | `rubric://essay` |
| Prompt | the user | reusable template | `review_document` |

## JSON-RPC 2.0
A JSON message format. A request has `jsonrpc`, `id`, `method` and optional `params`. A response has the same `id` with `result` or `error`. A notification has no `id` and gets no response.

```json
{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"calculate_document_score","arguments":{"text":"Abstract: A test."}}}
```
Protocol problems use `error`. A tool that fails returns a normal `result` with `isError: true`, so the model can read the message and correct itself.

## Workflow (2025-11-25 revision, used by SDK 1.x)
```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server
    C->>S: initialize (version, capabilities)
    S-->>C: server capabilities
    C->>S: notifications/initialized
    C->>S: tools/list
    S-->>C: names, descriptions, schemas
    C->>S: tools/call
    S-->>C: structured result or isError
```
The newer 2026-07-28 revision removes this handshake.

## STDIO and Streamable HTTP
| | STDIO | Streamable HTTP |
|---|---|---|
| Where | client starts the server as a local process | server runs on a network |
| Messages | stdin and stdout, one per line | HTTP POST to one endpoint (`/mcp`); replies are JSON or an event stream |
| Clients | one per process | many |
| Care needed | never print logs to stdout | authentication, Host and Origin checks, HTTPS |

This server uses stateless mode with JSON replies, so no session is kept between requests.

## MCP vs REST API
REST is an architectural style: each service designs its own URLs and data, and clients are written for them. MCP fixes the methods (`tools/list`, `tools/call`) so clients discover capabilities at run time. MCP servers often call REST APIs internally.

## MCP vs function calling
Function calling is a model feature: the application describes functions, the model asks for one, the application runs it. MCP standardises how those functions are published, discovered and run across applications. A host typically passes MCP tools to the model through function calling. They complement each other.

## Security
- **Risks:** prompt injection in documents or tool results, malicious tool descriptions, excessive permissions, leaked keys, unauthenticated endpoints, DNS rebinding, oversized input.
- **Good practice:** user consent, least privilege, input validation, trusted servers only, HTTPS, secrets in environment variables.
- **In this project:** size limit and type checks on tool input, no file, network or command access by tools, no document storage, Host and Origin checks, optional bearer key compared in constant time.
- **Gaps:** one shared key is not full OAuth; no rate limiting; no HTTP body limit before parsing.
