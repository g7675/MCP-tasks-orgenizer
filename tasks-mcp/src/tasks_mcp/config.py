"""All settings live here."""
import os
from pathlib import Path

MAX_RESULTS = 50
PREVIEW_CHARS = 200


def tasks_dir() -> Path:
    if os.environ.get("TASKS_DIR"):
        return Path(os.environ["TASKS_DIR"])
    onedrive = os.environ.get("OneDrive")  # Windows may keep the Desktop here
    if onedrive and (Path(onedrive) / "Desktop").is_dir():
        return Path(onedrive) / "Desktop" / "TASKS"
    return Path.home() / "Desktop" / "TASKS"
