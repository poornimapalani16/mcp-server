# Render Deployment

Needs **your** GitHub and Render accounts. Nothing has been deployed for you.

## Steps
1. Push the project to GitHub ([guide](GITHUB_SUBMISSION.md)). `render.yaml` must be at the repository root.
2. Sign in at https://dashboard.render.com and connect your GitHub account, granting access to this repository.
3. Choose **New > Blueprint**, select the repository and apply.
4. Wait for the service to show **Live**.
5. Open the service's **Environment** page and copy `MCP_API_KEY`.

## Manual alternative (New > Web Service)
| Setting | Value |
|---|---|
| Runtime | Python |
| Build command | `pip install -r requirements.txt` |
| Start command | `python server.py --transport http` |
| Health check path | `/health` |
| Instance type | Free |
| `PYTHON_VERSION` | `3.12.10` |
| `MCP_API_KEY` | a long random value: `python -c "import secrets;print(secrets.token_urlsafe(32))"` |

Do not set `PORT` or `HOST`: Render supplies `PORT`, and the server binds to `0.0.0.0`. `RENDER_EXTERNAL_HOSTNAME` is also supplied by Render and is added to the allowed hosts. For a custom domain, set `ALLOWED_HOSTS`.

## Verify (use your real URL and key)
```bat
set URL=https://YOUR-SERVICE.onrender.com
set KEY=YOUR_KEY
curl %URL%/health
curl -i -X POST %URL%/mcp
python scripts\inspector_check.py %URL%/mcp %KEY%
```
Expected: `{"status":"ok"}`, then `401 Unauthorized`, then 7/7 checks passed.

## Notes
- Free instances sleep when idle, so the first request can be slow. Open `/health` before a demo.
- If the build fails, read **Logs**. If health checks fail, check the start command.
- If you delete `MCP_API_KEY`, anyone with the URL can use the server.
- Do not paste confidential documents into a public demo.
