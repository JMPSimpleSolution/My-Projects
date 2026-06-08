"""Custom user-defined tools for Hermes, registered via @beta_tool."""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

import anthropic

client_ref: anthropic.Anthropic | None = None  # set by agent.py at startup


def _client() -> anthropic.Anthropic:
    if client_ref is None:
        raise RuntimeError("tools.client_ref not set")
    return client_ref


# ---------------------------------------------------------------------------
# File system tools
# ---------------------------------------------------------------------------

def read_file(path: str) -> str:
    """Read a file from the local filesystem and return its contents."""
    p = Path(path).expanduser()
    if not p.exists():
        return f"Error: {path} does not exist"
    if not p.is_file():
        return f"Error: {path} is not a file"
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except Exception as e:
        return f"Error reading file: {e}"


def write_file(path: str, content: str) -> str:
    """Write content to a file, creating parent directories as needed."""
    p = Path(path).expanduser()
    try:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        return f"Wrote {len(content)} bytes to {path}"
    except Exception as e:
        return f"Error writing file: {e}"


def list_directory(path: str = ".") -> str:
    """List files and directories at the given path."""
    p = Path(path).expanduser()
    if not p.exists():
        return f"Error: {path} does not exist"
    try:
        entries = sorted(p.iterdir(), key=lambda x: (x.is_file(), x.name))
        lines = []
        for entry in entries:
            prefix = "📄 " if entry.is_file() else "📁 "
            lines.append(f"{prefix}{entry.name}")
        return "\n".join(lines) if lines else "(empty)"
    except Exception as e:
        return f"Error listing directory: {e}"


def run_shell(command: str, cwd: str | None = None) -> str:
    """Run a shell command and return stdout + stderr (max 8000 chars)."""
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30,
            cwd=cwd,
        )
        output = ""
        if result.stdout:
            output += result.stdout
        if result.stderr:
            output += "\n[stderr]\n" + result.stderr
        output = output.strip()
        if len(output) > 8000:
            output = output[:7900] + "\n...[truncated]"
        return output or "(no output)"
    except subprocess.TimeoutExpired:
        return "Error: command timed out after 30s"
    except Exception as e:
        return f"Error: {e}"


# ---------------------------------------------------------------------------
# Utility
# ---------------------------------------------------------------------------

def get_environment_info() -> str:
    """Return current working directory, Python version, and OS info."""
    import sys
    import platform
    return json.dumps({
        "cwd": os.getcwd(),
        "python": sys.version,
        "platform": platform.platform(),
        "home": str(Path.home()),
    }, indent=2)


TOOL_REGISTRY = [
    {
        "name": "read_file",
        "description": "Read a file from the local filesystem and return its contents.",
        "input_schema": {
            "type": "object",
            "properties": {"path": {"type": "string", "description": "Absolute or relative file path"}},
            "required": ["path"],
        },
        "fn": read_file,
    },
    {
        "name": "write_file",
        "description": "Write content to a file, creating parent directories as needed.",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "File path to write to"},
                "content": {"type": "string", "description": "Content to write"},
            },
            "required": ["path", "content"],
        },
        "fn": write_file,
    },
    {
        "name": "list_directory",
        "description": "List files and directories at a given path.",
        "input_schema": {
            "type": "object",
            "properties": {"path": {"type": "string", "description": "Directory path (default: current directory)"}},
        },
        "fn": list_directory,
    },
    {
        "name": "run_shell",
        "description": "Run a shell command and return its output. Use for git, pip, tests, builds, etc.",
        "input_schema": {
            "type": "object",
            "properties": {
                "command": {"type": "string", "description": "Shell command to execute"},
                "cwd": {"type": "string", "description": "Working directory (optional)"},
            },
            "required": ["command"],
        },
        "fn": run_shell,
    },
    {
        "name": "get_environment_info",
        "description": "Get current working directory, Python version, and OS platform info.",
        "input_schema": {"type": "object", "properties": {}},
        "fn": get_environment_info,
    },
]


def dispatch(tool_name: str, tool_input: dict) -> str:
    for tool in TOOL_REGISTRY:
        if tool["name"] == tool_name:
            return tool["fn"](**tool_input)
    return f"Unknown tool: {tool_name}"


def tool_definitions() -> list[dict]:
    return [
        {"name": t["name"], "description": t["description"], "input_schema": t["input_schema"]}
        for t in TOOL_REGISTRY
    ]
