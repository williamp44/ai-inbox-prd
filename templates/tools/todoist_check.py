#!/usr/bin/env python3
"""
Todoist Pre-Check Module

Pure functions for checking Todoist sections without spawning a full AI session.
Used by watcher scripts to avoid expensive Claude invocations when no work exists.

Pure functions (testable, no side effects):
- build_api_url: construct REST API URL for task query
- parse_task_count: extract task count from JSON response
- has_work_in_todoist: orchestrate API check with error handling
"""
from __future__ import annotations

import os
import sys
from typing import Optional
from urllib.parse import urlencode

try:
    import requests
except ImportError:
    print("ERROR: requests library not installed. Install with: pip install requests", file=sys.stderr)
    sys.exit(1)


# Todoist REST API base URL
TODOIST_API_BASE = "https://api.todoist.com/api/v1"
TIMEOUT_SECONDS = 10  # Network timeout for API calls


# ---------------------------------------------------------------------------
# Pure functions (no side effects, deterministic)
# ---------------------------------------------------------------------------

def build_api_url(project_id: str, section_id: str) -> str:
    """Construct Todoist REST API URL for querying tasks in a section.

    Args:
        project_id: Todoist project ID (e.g. "abc123")
        section_id: Todoist section ID (e.g. "def456")

    Returns:
        Full REST API URL with query parameters.

    Example:
        >>> build_api_url("proj123", "sect456")
        'https://api.todoist.com/api/v1/tasks?project_id=proj123&section_id=sect456'
    """
    params = urlencode({"project_id": project_id, "section_id": section_id})
    return f"{TODOIST_API_BASE}/tasks?{params}"


def parse_task_count(json_response) -> int:
    """Extract task count from Todoist API response.

    API v1 returns {"results": [...], "next_cursor": ...} (dict).
    API v2 (deprecated) returned a bare list [...].
    Handles both formats.

    Args:
        json_response: Parsed JSON response from /tasks endpoint.

    Returns:
        Number of tasks in the response (0 if empty or unrecognized).

    Example:
        >>> parse_task_count({"results": [{"id": "1"}], "next_cursor": None})
        1
        >>> parse_task_count({"results": [], "next_cursor": None})
        0
    """
    if isinstance(json_response, list):
        return len(json_response)
    if isinstance(json_response, dict) and "results" in json_response:
        results = json_response["results"]
        return len(results) if isinstance(results, list) else 0
    return 0


# ---------------------------------------------------------------------------
# Side-effectful function (HTTP request, error handling)
# ---------------------------------------------------------------------------

def has_work_in_todoist(
    project_id: str,
    section_id: str,
    api_token: Optional[str] = None,
    log_fn=None,
) -> bool:
    """Check if Todoist section has any tasks (quick REST API check).

    Makes a single HTTP GET request to Todoist REST API.

    Error handling:
    - Network errors, timeouts, invalid responses → log and return False
    - This allows watcher to skip this cycle and retry next poll
    - False positives (saying "no work" when work exists) are acceptable
      because the next poll will catch it

    Args:
        project_id: Todoist project ID
        section_id: Todoist section ID
        api_token: Todoist API token (if None, reads from TODOIST_API_TOKEN env var)
        log_fn: Optional logging function (defaults to print)

    Returns:
        True if section has tasks, False if empty OR if error occurred.
    """
    if log_fn is None:
        log_fn = print

    # Get API token from environment if not provided
    if api_token is None:
        api_token = os.getenv("TODOIST_API_TOKEN")
        if not api_token:
            log_fn("ERROR: TODOIST_API_TOKEN environment variable not set")
            return False

    # Build request
    url = build_api_url(project_id, section_id)
    headers = {"Authorization": f"Bearer {api_token}"}

    try:
        # Make API request with timeout
        response = requests.get(url, headers=headers, timeout=TIMEOUT_SECONDS)
        response.raise_for_status()  # Raise on 4xx/5xx

        # Parse response
        tasks = response.json()
        count = parse_task_count(tasks)

        if count > 0:
            log_fn(f"Work found: {count} task(s) in section {section_id}")
            return True
        else:
            # Empty section - no work to do
            return False

    except requests.exceptions.Timeout:
        log_fn(f"ERROR: Todoist API timeout after {TIMEOUT_SECONDS}s. Skipping this cycle.")
        return False

    except requests.exceptions.ConnectionError as e:
        log_fn(f"ERROR: Network connection failed ({e}). Skipping this cycle.")
        return False

    except requests.exceptions.HTTPError as e:
        log_fn(f"ERROR: Todoist API returned {e.response.status_code}. Skipping this cycle.")
        return False

    except (ValueError, KeyError) as e:
        log_fn(f"ERROR: Failed to parse Todoist API response ({e}). Skipping this cycle.")
        return False

    except Exception as e:
        log_fn(f"ERROR: Unexpected error checking Todoist ({e}). Skipping this cycle.")
        return False


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python todoist_check.py <project_id> <section_id>")
        sys.exit(1)

    project_id = sys.argv[1]
    section_id = sys.argv[2]

    has_work = has_work_in_todoist(project_id, section_id)
    if has_work:
        print("Work found")
        sys.exit(0)
    else:
        print("No work")
        sys.exit(1)
