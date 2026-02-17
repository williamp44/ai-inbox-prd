# AI Inbox PRD

An AI-powered idea processing pipeline distributed as a PRD (Product Requirements Document) instead of a package. Clone it, configure it, let AI build it for your environment.

**What it does:** Drop ideas into a Todoist project. Background agents automatically explore feasibility, post summaries, and implement approved tasks — all without you sitting at the keyboard.

## Prerequisites

- [Claude Code CLI](https://docs.anthropic.com/en/docs/claude-code) (authenticated)
- Python 3.8+
- Todoist account (Pro recommended for best experience)
- Todoist MCP server (OAuth via Claude Code)
- macOS (launchd scheduling) — Linux/Windows community contributions welcome

## Quick Start

```bash
git clone https://github.com/williamp44/ai-inbox-prd.git
cd ai-inbox-prd

# Set your Todoist API token
export TODOIST_API_TOKEN=<your-token>

# Run setup interactively (US-000 detects your environment and configures everything)
./scripts/ralphonce.sh ai_inbox sonnet

# Verify setup: no {{VARIABLES}} should remain
grep '{{' PRD_AI_INBOX.md | grep -v TODOIST_API_TOKEN

# Build the rest unattended
./scripts/ralph.sh ai_inbox 20 2 sonnet

# Watch progress
tail -f progress_ai_inbox.txt
```

**Why two steps?** US-000 creates your Todoist project, detects paths, and substitutes all `{{VARIABLES}}` in the PRD. Running it with `ralphonce.sh` lets you catch errors before the unattended build starts.

## What's in the Box

| File | Purpose |
|------|---------|
| `PRD_AI_INBOX.md` | The blueprint — 18 tasks across 4 sprints (~90 min build) |
| `scripts/ralph.sh` | Autonomous execution loop (runs tasks sequentially) |
| `scripts/ralphonce.sh` | Single-task interactive execution |
| `templates/skills/` | Claude Code skill definitions (plan-ideas, implement-ideas) |
| `templates/tools/` | Watcher scripts, launchd plists, Todoist helpers |

## How It Works

The PRD contains step-by-step tasks that an AI agent (Claude Code) executes:

1. **US-000:** Bootstrap — detect environment, create Todoist project, substitute variables
2. **Sprint 1:** Install plan-ideas skill + watcher
3. **Sprint 2:** Install implement-ideas skill + watcher
4. **Sprint 3:** Configure launchd scheduling + end-to-end test
5. **Sprint 4:** Documentation and helpers

Each task includes implementation details, acceptance criteria, and TDD verification.

## Manual Alternative

If you prefer to configure manually instead of using Ralph:

1. Search `PRD_AI_INBOX.md` for `{{VARIABLE}}` placeholders
2. Replace with your values (paths, Todoist IDs, etc.)
3. Follow the tasks in order

## License

MIT
