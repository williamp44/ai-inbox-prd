#!/usr/bin/env python3
"""
Todoist Attachment Fetcher Module

Pure functions for downloading and filtering Todoist file attachments.
Used by plan-ideas workflow to fetch attached PDFs, markdown, images, etc.

Pure functions (testable, no side effects):
- should_download_file: filter by type/size
- download_attachment: fetch file with auth
- fetch_task_attachments: orchestrate fetching all valid attachments
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Optional
from urllib.parse import urlencode

try:
    import requests
except ImportError:
    print("ERROR: requests library not installed. Install with: pip install requests")
    raise

# File size limit: 10MB
MAX_FILE_SIZE = 10 * 1024 * 1024

# Supported file types (MIME types)
SUPPORTED_TYPES = {
    "application/pdf",
    "text/markdown",
    "text/plain",
    "image/png",
    "image/jpeg",
    "image/jpg",
    "image/gif",
    "image/webp",
}

# Todoist REST API base
TODOIST_API_BASE = "https://api.todoist.com/rest/v2"
TIMEOUT_SECONDS = 30


# ---------------------------------------------------------------------------
# Pure functions (no side effects, deterministic)
# ---------------------------------------------------------------------------

def should_download_file(file_attachment: dict) -> bool:
    """Determine if a file attachment should be downloaded.

    Filters by:
    - File type (PDF, markdown, text, images only)
    - File size (max 10MB)

    Args:
        file_attachment: Todoist fileAttachment dict with fileType, fileSize, fileUrl

    Returns:
        True if file should be downloaded, False otherwise.

    Example:
        >>> should_download_file({"fileType": "application/pdf", "fileSize": 746281, "fileUrl": "..."})
        True
        >>> should_download_file({"fileType": "video/mp4", "fileSize": 5000000, "fileUrl": "..."})
        False
    """
    # Validate required fields exist
    if not file_attachment.get("fileType"):
        return False
    if not file_attachment.get("fileSize"):
        return False

    file_type = file_attachment["fileType"]
    file_size = file_attachment["fileSize"]

    # Check file size limit
    if file_size > MAX_FILE_SIZE:
        return False

    # Check if file type is supported
    return file_type in SUPPORTED_TYPES


def get_task_comments(task_id: str, api_token: str) -> list[dict]:
    """Fetch all comments for a task from Todoist API.

    Side-effectful function (makes HTTP request).

    Args:
        task_id: Todoist task ID
        api_token: Todoist API token

    Returns:
        List of comment dicts from API response, or empty list on error.
    """
    url = f"{TODOIST_API_BASE}/comments?task_id={task_id}"
    headers = {"Authorization": f"Bearer {api_token}"}

    try:
        response = requests.get(url, headers=headers, timeout=TIMEOUT_SECONDS)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"ERROR fetching comments for task {task_id}: {e}")
        return []


def download_attachment(
    file_url: str,
    api_token: str,
    dest_path: Path,
) -> bool:
    """Download a file from Todoist with authentication.

    Side-effectful function (makes HTTP request, writes file).

    Args:
        file_url: Todoist file URL (e.g. https://files.todoist.com/...)
        api_token: Todoist API token for auth
        dest_path: Local path to save file

    Returns:
        True if download succeeded, False on error.
    """
    headers = {"Authorization": f"Bearer {api_token}"}

    try:
        response = requests.get(file_url, headers=headers, timeout=TIMEOUT_SECONDS)
        response.raise_for_status()

        # Ensure parent directory exists
        dest_path.parent.mkdir(parents=True, exist_ok=True)

        # Write file
        dest_path.write_bytes(response.content)
        return True

    except Exception as e:
        print(f"ERROR downloading {file_url}: {e}")
        return False


def fetch_task_attachments(
    task_id: str,
    api_token: str,
    dest_dir: Path,
) -> list[Path]:
    """Fetch all valid attachments for a task.

    Orchestrator function:
    1. Fetch task comments from API
    2. Filter attachments by type/size
    3. Download valid attachments to dest_dir
    4. Return list of downloaded file paths

    Args:
        task_id: Todoist task ID
        api_token: Todoist API token
        dest_dir: Directory to save attachments

    Returns:
        List of Paths to successfully downloaded files.
    """
    # Fetch comments
    comments = get_task_comments(task_id, api_token)
    if not comments:
        return []

    # Extract file attachments (API uses camelCase: fileAttachment)
    attachments = []
    for comment in comments:
        if "fileAttachment" in comment:
            attachments.append(comment["fileAttachment"])
        elif "attachment" in comment:
            attachments.append(comment["attachment"])
        elif "file_attachment" in comment:
            attachments.append(comment["file_attachment"])

    # Filter and download
    downloaded = []
    for attachment in attachments:
        if not should_download_file(attachment):
            continue

        file_name = attachment.get("fileName") or attachment.get("file_name", "file")
        file_url = attachment.get("fileUrl") or attachment.get("file_url")

        if not file_url:
            continue

        dest_path = dest_dir / file_name
        if download_attachment(file_url, api_token, dest_path):
            downloaded.append(dest_path)

    return downloaded


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 2:
        print("Usage: python todoist_attachments.py <task_id>")
        sys.exit(1)

    task_id = sys.argv[1]
    api_token = os.getenv("TODOIST_API_TOKEN")

    if not api_token:
        print("ERROR: TODOIST_API_TOKEN environment variable not set")
        sys.exit(1)

    dest_dir = Path("/tmp/claude/attachments") / task_id
    downloaded = fetch_task_attachments(task_id, api_token, dest_dir)

    print(f"Downloaded {len(downloaded)} file(s):")
    for path in downloaded:
        print(f"  - {path}")
