# Viva Questions and Answers

1. **What is MCP?** An open protocol connecting AI applications to tools and data.
2. **Host vs client vs server?** The application, its per-server connector, and the capability provider.
3. **Tool vs resource vs prompt?** Action (model-chosen), context (application-chosen), template (user-chosen).
4. **What is JSON-RPC 2.0?** A JSON format for remote calls with requests, responses and notifications.
5. **Why is there no id in a notification?** No response is expected.
6. **STDIO vs Streamable HTTP?** Local child process vs networked HTTP endpoint.
7. **Why not print in a STDIO server?** It corrupts the protocol stream on stdout.
8. **MCP vs REST?** MCP standardises discovery and invocation; REST endpoints differ per service.
9. **MCP vs function calling?** Function calling is how a model requests a call; MCP is how tools are published and executed.
10. **What is FastMCP?** A high-level class that builds tool schemas from type hints and docstrings.
11. **Why not SDK 2.x?** It renames FastMCP to MCPServer; the project requirement was FastMCP.
12. **Is this AI?** No. It uses rules. An AI host may call it.
13. **How is the score calculated?** Sections 70, length 20, citations 10.
14. **How are headings found?** Each line is normalised and compared with known section names.
15. **Main weakness?** It checks structure, not quality; padding can raise the score.
16. **How is input validated?** Pydantic checks types and allowed values; the analyzer rejects empty or oversized text.
17. **Protocol error vs tool error?** A JSON-RPC `error` vs a result with `isError: true`.
18. **How is the server secured?** Bearer key, Host and Origin checks, HTTPS on Render, no file or command access.
19. **What is DNS rebinding?** A malicious website resolves its name to a server's address to reach it through the browser. Host and Origin checks block it.
20. **Why bind to 0.0.0.0 and read PORT?** So Render's router can reach the process.
21. **What does stateless mean here?** No session is stored between HTTP requests.
22. **How did you test it?** pytest for rules and both transports, plus Inspector CLI.
