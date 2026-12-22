# Windows CMD Setup

Install first: Python 3.11+ (3.12 recommended), Git, and Node.js 22.23.4+ or 24.22.1+ (only for the Inspector).

Extract the ZIP, then in Command Prompt:
```bat
cd /d %USERPROFILE%\Downloads\academic-review-mcp
py -3.12 --version
py -3.12 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
pytest -v
```
Adjust the `cd` path if you extracted elsewhere.

## Run over STDIO
```bat
python server.py
```

## Run over HTTP
```bat
set HOST=127.0.0.1
set PORT=8000
set MCP_API_KEY=local-test-key
python server.py --transport http
```
In a second window: `curl http://127.0.0.1:8000/health` returns `{"status":"ok"}`.

## Troubleshooting
| Problem | Fix |
|---|---|
| `py` not found | Reinstall Python from python.org with the launcher, or use `python` |
| `No module named mcp` | Activate `.venv`, reinstall requirements |
| `cannot import name FastMCP` | SDK 2.x is installed: `pip install mcp==1.30.0` |
| STDIO appears frozen | Normal; it is waiting for a client. Ctrl+C |
| Port in use | `set PORT=8001` |
| HTTP 401 | Send header `Authorization: Bearer <your key>` |
| HTTP 421 | Add the host name to `ALLOWED_HOSTS` |
| HTTP 406 | Use an MCP client, not a browser, for `/mcp` |
| Inspector will not start | Check `node -v` meets the version above |
