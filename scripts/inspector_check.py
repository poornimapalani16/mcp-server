"""Run MCP Inspector (CLI mode) against the server and record the real output.

Usage: python scripts/inspector_check.py             (STDIO)
       python scripts/inspector_check.py URL [KEY]   (Streamable HTTP, URL ends in /mcp)
"""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
npx = shutil.which("npx") or sys.exit("npx not found. Install Node.js first.")
if len(sys.argv) > 1:
    target, label = [sys.argv[1], "--transport", "http"], "http"
    if len(sys.argv) > 2:
        target += ["--header", f"Authorization: Bearer {sys.argv[2]}"]
else:
    target, label = [sys.executable, str(ROOT / "server.py")], "stdio"

text = "text=Abstract: This study tests spaced revision [1]."
# (description, inspector arguments, whether an error is expected)
cases = [("connect and discover tools", ["--method", "tools/list"], False)]
for tool in ("analyze_document", "generate_improvement_suggestions", "calculate_document_score"):
    call = ["--method", "tools/call", "--tool-name", tool]
    cases.append((f"run {tool}", call + ["--tool-arg", text], False))
call = ["--method", "tools/call", "--tool-name", "analyze_document"]
cases += [
    ("reject empty text", call + ["--tool-arg", "text=   "], True),
    ("reject missing argument", call, True),
    ("reject unknown document type", call + ["--tool-arg", text, "document_type=thesis"], True),
]

log, passed = [], 0
for description, arguments, expect_error in cases:
    run = subprocess.run([npx, "-y", "@modelcontextprotocol/inspector@2.20.0", "--cli", *target, *arguments],
                         capture_output=True, text=True, encoding="utf-8", timeout=180)
    output = run.stdout + run.stderr
    failed = run.returncode != 0 or '"isError": true' in output
    ok = failed == expect_error and (not expect_error or "rror" in output)
    passed += ok
    log.append(f"=== {'PASS' if ok else 'FAIL'}: {description} (exit {run.returncode}) ===\n{output.strip()}\n")
    print(log[-1].splitlines()[0])

summary = f"{passed}/{len(cases)} Inspector checks passed over {label}."
print(summary)
(ROOT / "docs" / f"inspector_output_{label}.txt").write_text(summary + "\n\n" + "\n".join(log), encoding="utf-8")
sys.exit(0 if passed == len(cases) else 1)
