#!/usr/bin/env python3
"""
Plan Ideas Watcher
Runs plan-ideas workflow on a schedule via claude CLI headless mode.
Triggered by launchd every 15 minutes.

Skills aren't available in -p mode, so we inline the SKILL.md as the prompt.
MCP tools (Todoist) ARE available since they're project-configured.

Optimization: Pre-checks Todoist via REST API before launching Claude.
Only spawns expensive AI session if work is actually present.
"""
import subprocess
import sys
import time
import fcntl
from pathlib import Path

# Import pre-check function
from todoist_check import has_work_in_todoist

LOCK_FILE = Path("/tmp/claude/plan_ideas_watcher.lock")
LOG_DIR = Path.home() / "plan-ideas-logs"
PROJECT_DIR = Path.home() / "ai-inbox"  # {{PROJECT_DIR}}
SKILL_FILE = Path.home() / ".claude" / "skills" / "plan-ideas" / "SKILL.md"
MODEL = "{{MODEL}}"  # e.g. "claude-sonnet-4-5-20250929"
CLAUDE_BIN = "{{CLAUDE_CLI_PATH}}"  # e.g. "/usr/local/bin/claude" (find with: which claude)

# Todoist AI-Inbox project and "New" section IDs
AI_INBOX_PROJECT_ID = "{{TODOIST_PROJECT_ID}}"
NEW_SECTION_ID = "{{NEW_SECTION_ID}}"  # "New" section — tasks for AI to process

# Tools the headless session needs
ALLOWED_TOOLS = ",".join([
    "Read",
    "Write",
    "Bash",  # Added for attachment fetching
    "Glob",
    "Grep",
    "WebSearch",
    "Task",
    "mcp__todoist__find-tasks",
    "mcp__todoist__find-comments",
    "mcp__todoist__add-comments",
    "mcp__todoist__update-tasks",
])


def log(msg: str) -> None:
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {msg}", flush=True)


def acquire_lock() -> object:
    """Prevent overlapping runs. Returns lock file handle or None."""
    LOCK_FILE.parent.mkdir(parents=True, exist_ok=True)
    lock_fh = open(LOCK_FILE, "w")
    try:
        fcntl.flock(lock_fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        lock_fh.write(str(time.time()))
        lock_fh.flush()
        return lock_fh
    except BlockingIOError:
        lock_fh.close()
        return None


def release_lock(lock_fh: object) -> None:
    if lock_fh:
        fcntl.flock(lock_fh, fcntl.LOCK_UN)
        lock_fh.close()
        LOCK_FILE.unlink(missing_ok=True)


def load_skill_prompt() -> str:
    """Read SKILL.md and return as the prompt."""
    if not SKILL_FILE.exists():
        raise FileNotFoundError(f"Skill file not found: {SKILL_FILE}")
    return SKILL_FILE.read_text()


def run_plan_ideas() -> int:
    """Invoke claude CLI with plan-ideas prompt via stdin pipe. Returns exit code."""
    prompt = load_skill_prompt()

    cmd = [
        CLAUDE_BIN,
        "-p", "-",
        "--model", MODEL,
        "--allowedTools", ALLOWED_TOOLS,
        "--output-format", "text",
        "--verbose",
    ]
    log(f"Running claude -p with plan-ideas skill ({len(prompt)} chars)")
    log(f"Model: {MODEL}")
    log(f"Working directory: {PROJECT_DIR}")

    result = subprocess.run(
        cmd,
        cwd=PROJECT_DIR,
        input=prompt,
        capture_output=True,
        text=True,
        timeout=600,  # 10 min max per run
    )

    if result.stdout:
        log(f"STDOUT:\n{result.stdout[-2000:]}")
    if result.stderr:
        log(f"STDERR:\n{result.stderr[-1000:]}")
    log(f"Exit code: {result.returncode}")
    return result.returncode


def main() -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    log("Plan Ideas Watcher starting - checking for work...")

    lock_fh = acquire_lock()
    if not lock_fh:
        log("Another instance is running. Exiting.")
        sys.exit(0)

    try:
        # Pre-check: Does Todoist AI-Inbox "New" section have any tasks?
        # If not, skip the expensive Claude session entirely.
        if not has_work_in_todoist(AI_INBOX_PROJECT_ID, NEW_SECTION_ID, log_fn=log):
            log("No work found in AI-Inbox / New section. Skipping Claude session.")
            return

        log("Work found! Launching Claude AI session...")
        exit_code = run_plan_ideas()
        log(f"Completed with exit code {exit_code}")
    except subprocess.TimeoutExpired:
        log("ERROR: Claude timed out after 600s")
    except FileNotFoundError as e:
        log(f"ERROR: {e}")
    except Exception as e:
        log(f"ERROR: {e}")
    finally:
        release_lock(lock_fh)

    log("Plan Ideas Watcher done")


if __name__ == "__main__":
    main()
