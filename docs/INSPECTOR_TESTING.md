# MCP Inspector Testing

Run from the project folder with `.venv` active.

## Automated (Inspector CLI)
```bat
python scripts\inspector_check.py
```
For HTTP, start the server (see Windows setup), then in a second window with `.venv` active:
```bat
python scripts\inspector_check.py http://127.0.0.1:8000/mcp local-test-key
```
Each run writes the real output to `docs\inspector_output_stdio.txt` or `..._http.txt`, replacing the copy supplied.

## Web interface (for screenshots)
```bat
npx -y @modelcontextprotocol/inspector@2.20.0
```
Open the address it prints. Add a server with transport STDIO, command = the full path of `.venv\Scripts\python.exe`, argument = the full path of `server.py`. For HTTP use URL `http://127.0.0.1:8000/mcp` and header `Authorization: Bearer local-test-key`.

The web interface was **not** tested while preparing this project; only the CLI was. Menu labels may differ.

| Step | Expected |
|---|---|
| Connect | Connected |
| List tools | three tools |
| Each tool with `samples\sample_paper.md` pasted as text | structured result; Literature Review and Discussion missing |
| Empty text | error "text is empty" |
| `document_type` = `thesis` (CLI or raw JSON) | validation error |
