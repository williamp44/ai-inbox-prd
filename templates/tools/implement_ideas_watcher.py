#!/usr/bin/env python3
"""
Implement Ideas Watcher
Picks up approved ideas from AI-Inbox / Implement section and builds them.
Triggered by launchd every 30 minutes.

Pipes implement-ideas/SKILL.md to claude -p (Sonnet).
One task per run. Creates feature branch, plans, implements, tests, commits.

Optimization: Pre-checks Todoist via REST API before launching Claude.
Only spawns expensive AI session if work is actually present.

Pure functions (testable without side effects):
- extract_plan_from_comments: find AI exploration summary in Todoist comments
- parse_codebase_hint: extract [project-a], [project-b], etc. from task text
- generate_branch_name: task title -> git branch name
- resolve_project_dir: codebase hint -> absolute project path
- build_claude_command: construct the claude CLI invocation
"""
from __future__ import annotations

import re
import subprocess
import sys
import time
import fcntl
from pathlib import Path
from typing import Optional

# Import pre-check function
from todoist_check import has_work_in_todoist

LOCK_FILE = Path("/tmp/claude/implement_ideas_watcher.lock")
LOG_DIR = Path.home() / "plan-ideas-logs"
PROJECT_DIR = Path.home() / "ai-inbox"  # {{PROJECT_DIR}}
SKILL_FILE = Path.home() / ".claude" / "skills" / "implement-ideas" / "SKILL.md"
MODEL = "{{MODEL}}"  # e.g. "claude-sonnet-4-5-20250929"
CLAUDE_BIN = "{{CLAUDE_CLI_PATH}}"  # e.g. "/usr/local/bin/claude" (find with: which claude)
TIMEOUT = 1200  # 20 min max -- implementation takes longer than exploration

# Todoist AI-Inbox project and "Implement" section IDs
AI_INBOX_PROJECT_ID = "{{TODOIST_PROJECT_ID}}"
IMPLEMENT_SECTION_ID = "{{IMPLEMENT_SECTION_ID}}"

# Codebase hint -> subdirectory mapping
# Customize: replace with your own project subdirectories
CODEBASE_HINTS: dict[str, str] = {
    # "project-a": "project-a",
    # "project-b": "project-b",
}

# Tools the headless session needs for implementation
ALLOWED_TOOLS = ",".join([
    # File operations
    "Read",
    "Write",
    "Edit",
    "Glob",
    "Grep",
    # Research
    "WebSearch",
    "Task",
    # Git (specific commands only -- no force push, no reset --hard)
    "Bash(git checkout *)",
    "Bash(git branch *)",
    "Bash(git add *)",
    "Bash(git commit *)",
    "Bash(git status *)",
    "Bash(git diff *)",
    "Bash(git log *)",
    # Test runners
    "Bash(python -m pytest *)",
    "Bash(python3 -m pytest *)",
    "Bash(npm test *)",
    "Bash(npm run test *)",
    # Read-only inspection
    "Bash(ls *)",
    "Bash(python -c *)",
    "Bash(python3 -c *)",
    # Todoist MCP
    "mcp__todoist__find-tasks",
    "mcp__todoist__find-comments",
    "mcp__todoist__add-comments",
    "mcp__todoist__update-tasks",
])

# Headers that identify an AI exploration plan comment
_PLAN_HEADERS = {"## Understanding", "## Feasibility", "## Recommended Approach"}

MAX_BRANCH_LENGTH = 60


# ---------------------------------------------------------------------------
# Pure functions (no side effects, deterministic)
# ---------------------------------------------------------------------------

def extract_plan_from_comments(comments: list[dict]) -> str:
    """Find the AI exploration summary in a list of Todoist comments.

    A plan comment is identified by containing at least two of the standard
    headers: ## Understanding, ## Feasibility, ## Recommended Approach.

    When multiple plan comments exist, the last one wins (most recent).

    Args:
        comments: List of dicts with at least a "content" key.

    Returns:
        The full plan comment text, or "" if no plan found.
    """
    plan_comments = []
    for comment in comments:
        content = comment.get("content", "")
        header_count = sum(1 for h in _PLAN_HEADERS if h in content)
        if header_count >= 2:
            plan_comments.append(content)
    if not plan_comments:
        return ""
    return plan_comments[-1]


def parse_codebase_hint(text: str) -> str | None:
    """Extract a codebase hint like [project-a] from task text.

    Searches for patterns like [project-a], [PROJECT-B], etc. Case-insensitive.
    Returns the first matching hint in lowercase, or None.

    Args:
        text: Task title, description, or combined text.

    Returns:
        Lowercase hint string (e.g. "project-a") or None.
    """
    if not CODEBASE_HINTS:
        return None
    match = re.search(r"\[(" + "|".join(CODEBASE_HINTS.keys()) + r")\]", text, re.IGNORECASE)
    if match:
        return match.group(1).lower()
    return None


def generate_branch_name(title: str) -> str:
    """Generate a git feature branch name from a task title.

    Strips codebase hints, lowercases, replaces non-alphanumeric chars with
    hyphens, collapses multiple hyphens, trims, and truncates to MAX_BRANCH_LENGTH.

    Args:
        title: The Todoist task title.

    Returns:
        Branch name like "feature/add-sqlite-fts".
    """
    # Strip codebase hints
    if CODEBASE_HINTS:
        slug = re.sub(r"\[(" + "|".join(CODEBASE_HINTS.keys()) + r")\]", "", title, flags=re.IGNORECASE)
    else:
        slug = re.sub(r"\[[^\]]+\]", "", title)  # Strip any bracketed hints
    # Lowercase
    slug = slug.lower().strip()
    # Replace non-alphanumeric with hyphens
    slug = re.sub(r"[^a-z0-9]+", "-", slug)
    # Collapse multiple hyphens
    slug = re.sub(r"-+", "-", slug)
    # Strip leading/trailing hyphens
    slug = slug.strip("-")
    # Truncate (leave room for "feature/" prefix)
    prefix = "feature/"
    max_slug = MAX_BRANCH_LENGTH - len(prefix)
    if len(slug) > max_slug:
        slug = slug[:max_slug].rstrip("-")
    return f"{prefix}{slug}"


def resolve_project_dir(hint: str | None) -> str:
    """Map a codebase hint to an absolute project directory path.

    Args:
        hint: Lowercase codebase hint (e.g. "project-a") or None for project root.

    Returns:
        Absolute path as string.

    Raises:
        ValueError: If hint is not in CODEBASE_HINTS.
    """
    if hint is None:
        return str(PROJECT_DIR)
    if hint not in CODEBASE_HINTS:
        raise ValueError(f"Unknown codebase hint: '{hint}'. Valid: {list(CODEBASE_HINTS.keys())}")
    return str(PROJECT_DIR / CODEBASE_HINTS[hint])


def build_claude_command(skill_file_path: str) -> list[str]:
    """Construct the claude CLI command for headless implementation.

    Args:
        skill_file_path: Path to the SKILL.md file (unused in command but
            documents intent -- prompt is piped via stdin).

    Returns:
        List of command arguments for subprocess.
    """
    return [
        CLAUDE_BIN,
        "-p", "-",
        "--model", MODEL,
        "--allowedTools", ALLOWED_TOOLS,
        "--output-format", "text",
        "--verbose",
    ]


# ---------------------------------------------------------------------------
# Side-effectful functions (logging, file I/O, subprocess)
# ---------------------------------------------------------------------------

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


def run_implement() -> int:
    """Invoke claude CLI with implement-ideas prompt. Returns exit code."""
    prompt = load_skill_prompt()

    cmd = build_claude_command(str(SKILL_FILE))
    log(f"Running claude -p with implement-ideas skill ({len(prompt)} chars)")
    log(f"Model: {MODEL}")
    log(f"Working directory: {PROJECT_DIR}")
    log(f"Timeout: {TIMEOUT}s")

    result = subprocess.run(
        cmd,
        cwd=PROJECT_DIR,
        input=prompt,
        capture_output=True,
        text=True,
        timeout=TIMEOUT,
    )

    if result.stdout:
        log(f"STDOUT:\n{result.stdout[-3000:]}")
    if result.stderr:
        log(f"STDERR:\n{result.stderr[-1000:]}")
    log(f"Exit code: {result.returncode}")
    return result.returncode


def main() -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    log("Implement Ideas Watcher starting - checking for work...")

    lock_fh = acquire_lock()
    if not lock_fh:
        log("Another instance is running. Exiting.")
        sys.exit(0)

    try:
        # Pre-check: Does Todoist AI-Inbox "Implement" section have any tasks?
        # If not, skip the expensive Claude session entirely.
        if not has_work_in_todoist(AI_INBOX_PROJECT_ID, IMPLEMENT_SECTION_ID, log_fn=log):
            log("No work found in AI-Inbox / Implement section. Skipping Claude session.")
            return

        log("Work found! Launching Claude AI session...")
        exit_code = run_implement()
        log(f"Completed with exit code {exit_code}")
    except subprocess.TimeoutExpired:
        log(f"ERROR: Claude timed out after {TIMEOUT}s")
    except FileNotFoundError as e:
        log(f"ERROR: {e}")
    except Exception as e:
        log(f"ERROR: {e}")
    finally:
        release_lock(lock_fh)

    log("Implement Ideas Watcher done")


if __name__ == "__main__":
    main()
