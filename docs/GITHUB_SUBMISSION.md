# GitHub Submission

1. On https://github.com/new create an **empty** repository named `academic-review-mcp` (no README, .gitignore or licence).
2. In CMD, from the project folder, replace the capitalised values:
```bat
git config --global user.name "YOUR NAME"
git config --global user.email "YOUR_EMAIL"
git init
git add .
git status
git commit -m "Add Academic Document Review MCP server"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/academic-review-mcp.git
git push -u origin main
```
Sign in when Git asks. Check that `git status` lists no `.venv` or `.env`.

With GitHub CLI, instead of step 1 and the last two commands:
```bat
gh auth login
gh repo create academic-review-mcp --public --source=. --remote=origin --push
```

Later changes:
```bat
git add .
git commit -m "Describe the change"
git push
```
Submit the repository URL, plus the Render URL once you have verified it. Never submit the API key in the repository.
