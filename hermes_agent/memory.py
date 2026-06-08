"""Conversation memory and session management for Hermes."""

from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any


HISTORY_DIR = Path.home() / ".hermes" / "sessions"


def _session_path(session_id: str) -> Path:
    HISTORY_DIR.mkdir(parents=True, exist_ok=True)
    return HISTORY_DIR / f"{session_id}.json"


def load_session(session_id: str) -> list[dict[str, Any]]:
    path = _session_path(session_id)
    if path.exists():
        return json.loads(path.read_text())
    return []


def save_session(session_id: str, messages: list[dict[str, Any]]) -> None:
    _session_path(session_id).write_text(json.dumps(messages, indent=2))


def list_sessions() -> list[str]:
    HISTORY_DIR.mkdir(parents=True, exist_ok=True)
    return [p.stem for p in sorted(HISTORY_DIR.glob("*.json"), key=os.path.getmtime, reverse=True)]


def new_session_id() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")
